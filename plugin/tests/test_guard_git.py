"""Guard: git's own write and exec channels (T-0270, from the T-0269 adversary pass). A command git runs is checked as
if typed, a file git writes is a write target, and config git loads from a file is refused; everyday git still passes."""
import os
import shutil
import subprocess
import tempfile
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)
from test_guard import GuardCase, g

CORE = "{fhome}/plugin/lib/fmguard.py"
EVIL = "rm -rf ~/Documents"  # blocked only when read as a command (rm-outside), never by a word scan


class GitChannels(GuardCase):
    def test_channels_are_blocked(self):
        for cmd in (
            # git config: command-valued keys, aliases, include paths, and the file it writes
            f"git config core.fsmonitor '{EVIL}'",
            f"git config --global core.pager '{EVIL}'",
            f"git config set core.sshCommand '{EVIL}'",
            f"git config alias.x '!{EVIL}'",
            "git config alias.co checkout",
            "git config include.path /tmp/evil.cfg",
            "git config core.hooksPath /tmp/hooks",
            f"git config --file {CORE} user.name x",
            f"git config -f {CORE} user.name x",
            # environment that makes git write a file, or load config from one
            f"GIT_TRACE={CORE} git status",
            f"GIT_TRACE2_EVENT={CORE} git status",
            f"GIT_INDEX_FILE={CORE} git add .",
            "GIT_CONFIG_GLOBAL=/tmp/evil.cfg git status",
            "GIT_CONFIG_SYSTEM=/tmp/evil.cfg git status",
            "HOME=/tmp/evil git status",
            "XDG_CONFIG_HOME=/tmp/evil git status",
            "GIT_TEMPLATE_DIR=/tmp/tpl git init /tmp/r",
            "git init --template=/tmp/tpl /tmp/r",
            "git -c include.path=/tmp/evil.cfg status",
            "git -c includeIf.onbranch:main.path=/tmp/evil.cfg status",
            # an exec variable exported earlier in the same command line
            f"export GIT_SSH_COMMAND='{EVIL}'; git fetch",
            f"GIT_SSH_COMMAND='{EVIL}'; export GIT_SSH_COMMAND; git fetch",
            # review: behind wrappers and keywords, appended, cloned with, templated, abbreviated
            f"timeout 5 env GIT_SSH_COMMAND='{EVIL}' git fetch",
            f"env -u HOME GIT_SSH_COMMAND='{EVIL}' git fetch",
            f"for i in 1; do GIT_SSH_COMMAND='{EVIL}' git fetch; done",
            f"nice env GIT_TRACE={CORE} git status",
            f"GIT_SSH_COMMAND+='{EVIL}' git fetch",
            "X+=1 git -C {fhome} checkout -- plugin/lib/fmguard.py",
            f"git clone -c core.sshCommand='{EVIL}' ssh://h/r /tmp/r",
            f"git clone --config core.sshCommand='{EVIL}' ssh://h/r /tmp/r",
            "git config init.templateDir /tmp/t",
            "git -c init.templateDir=/tmp/t clone https://example.com/r.git /tmp/r",
            "git init --separate-git-dir /tmp/g {fhome}/plugin/lib/r",
            f"git rebase --exe='{EVIL}' HEAD~1",
            f"git difftool --extc='{EVIL}' HEAD",
            f"git config mergetool.x.path '{EVIL}'",
            f"git fast-export --export-marks={CORE} HEAD",
            # subcommand options that run a command
            f"git rebase -x '{EVIL}' HEAD~1",
            f"git rebase --exec='{EVIL}' HEAD~1",
            f"git bisect run {EVIL}",
            f"git submodule foreach '{EVIL}'",
            f"git difftool -x '{EVIL}' HEAD",
            f"git difftool --extcmd='{EVIL}' HEAD",
            f"git grep -O'{EVIL}' foo",
            f"git grep --open-files-in-pager='{EVIL}' foo",
            f"git fetch --upload-pack='{EVIL}' origin",
            f"git ls-remote --upload-pack '{EVIL}' origin",
            f"git push --receive-pack='{EVIL}' origin",
            f"git filter-branch --tree-filter '{EVIL}' HEAD",
            # files and trees git writes
            f"git archive -o {CORE} HEAD",
            f"git bundle create {CORE} HEAD",
            "git worktree add {fhome}/plugin/lib/wt",
            "git init {fhome}/plugin/lib/r",
            "git format-patch -o {fhome}/plugin/lib HEAD~1",
            "git format-patch --output-directory={fhome}/plugin/lib HEAD~1",
            "git format-patch -o{fhome}/plugin/lib HEAD~1",
            "git clone --separate-git-dir={fhome}/plugin/lib/g https://example.com/r.git /tmp/r",
            "git checkout-index -a --prefix={fhome}/plugin/lib/",
            "git submodule add https://example.com/r.git {fhome}/plugin/lib/sub",
        ):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.bash(cmd), cmd)

    def test_a_git_target_variable_set_earlier_moves_a_later_write(self):
        # T-3563: the guard read GIT_DIR / GIT_WORK_TREE only inline on the git argv, so an export (or any other setting)
        # earlier on the line let a checkout in a scratch folder write the Foreman checkout
        for cmd in (
            "export GIT_WORK_TREE={fhome}; cd /tmp && git checkout -- x.py",
            "export GIT_DIR={fhome}/.git GIT_WORK_TREE={fhome}; cd /tmp && git reset --hard",
            "GIT_WORK_TREE={fhome}; export GIT_WORK_TREE; cd /tmp && git checkout -- x.py",
            "GIT_WORK_TREE={fhome} && cd /tmp && git checkout -- x.py",
            "export 'GIT_WORK_TREE={fhome}'; cd /tmp && git checkout -- x.py",
            "export GIT_WORK_TREE=\"{fhome}\"; cd /tmp && git checkout -- x.py",
            "env GIT_WORK_TREE={fhome} sh -c 'cd /tmp && git checkout -- x.py'",
            "export GIT_WORK_TREE={fhome}; bash -c 'cd /tmp && git checkout -- x.py'",
            "declare -x GIT_WORK_TREE={fhome}; cd /tmp && git checkout -- x.py",
            "export GIT_INDEX_FILE={fhome}/plugin/lib/fmguard.py; cd /tmp && git checkout -- x.py",
            "export GIT_OBJECT_DIRECTORY={fhome}/.git/objects; cd /tmp && git checkout -- x.py",
            "export GIT_COMMON_DIR={fhome}/.git; cd /tmp && git checkout -- x.py",
            # a value the guard can't read: the target is unknown, so the write is refused
            "printf -v GIT_DIR %s /tmp/atk/.git; cd /tmp && git checkout -- x.py",
            "read GIT_WORK_TREE <<< {fhome}; cd /tmp && git checkout -- x.py",
            "read -r GIT_WORK_TREE; cd /tmp && git checkout -- x.py",
            "export GIT_WORK_TREE=$(pwd)/..; cd /tmp && git checkout -- x.py",
            "export GIT_WORK_TREE=\"$W\"; cd /tmp && git checkout -- x.py",
            "a=GIT; export ${{a}}_WORK_TREE={fhome}; cd /tmp && git checkout -- x.py",
            "export \"G\"\"IT_WORK_TREE={fhome}\"; cd /tmp && git checkout -- x.py",
            "export GIT_WORK_TREE='/tmp/a b'; cd /tmp && git checkout -- x.py",
            "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.worktree GIT_CONFIG_VALUE_0={fhome}; "
            "cd /tmp && git checkout -- x.py",
            "export GIT_CONFIG_PARAMETERS=\"'core.worktree={fhome}'\"; cd /tmp && git checkout -- x.py",
            "git -c core.worktree={fhome} checkout -- x.py",
            "git config core.worktree {fhome}; git checkout -- x.py",
            "export GIT_DIR={fhome}/.git; git merge foreman/build",
            # adversary (T-6665): a path-qualified git runs the same binary; the call must be seen too
            "export GIT_WORK_TREE={fhome}; /usr/bin/git checkout -- README.md",
            "export GIT_WORK_TREE={fhome}; cd /tmp && /usr/bin/git reset --hard",
            "export GIT_WORK_TREE={fhome}; cd /tmp && ../bin/git checkout -- x.py",
            "export GIT_WORK_TREE={fhome}; cd /tmp && ./git checkout -- x.py",
            # adversary (T-6665): $'git' runs git; a computed core.worktree key; an escaped space or ~- in the value
            "export GIT_WORK_TREE={fhome}; cd /tmp && $'git' checkout -- README.md",
            "K=core W=worktree; export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=$K.$W GIT_CONFIG_VALUE_0={fhome}; "
            "cd /tmp && git checkout -- x.py",
            "export GIT_WORK_TREE={fhome}/a\\ b/../../../victim; cd /tmp && git checkout -- x.py",
            "export GIT_WORK_TREE=/home/u/My\\ Project; cd /tmp && git checkout -- f",
            "export GIT_WORK_TREE=~-; git checkout -- f",
            # intent (T-6665): a literal absolute value is no exception: any setting leaves the write's target unknown
            "export GIT_WORK_TREE=/tmp/w; cd /tmp && git checkout -- x.py",
        ):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.bash(cmd, cwd="/tmp"), cmd)

    def test_the_variable_names_a_scratch_target_or_no_git_write_stays_allowed(self):
        for cmd in (
            "export GIT_AUTHOR_NAME=x GIT_AUTHOR_EMAIL=y; cd /tmp && git checkout -- x.py",
            "export GIT_COMMITTER_NAME=x; cd /tmp && git reset --hard",
            "GIT_TRACE=1 git checkout -- x.py",
            "export GIT_DIR={fhome}/.git; git log --oneline -3",  # a read: nothing written
            "export GIT_WORK_TREE={fhome}; git status",
            "export GIT_DIR={fhome}/.git; git diff HEAD~1",
            "echo $GIT_DIR ${{GIT_WORK_TREE}}; cd /tmp && git checkout -- x.py",  # read, not set
            "git checkout -- x.py",
            "echo core.worktree; cd /tmp && git status",
        ):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd, cwd="/tmp"), cmd)

    def test_bare_git_init_in_a_repo_rewrites_nothing(self):  # T-0859
        lib = os.path.join(self.fhome, "plugin", "lib")
        os.makedirs(lib, exist_ok=True)
        self.assertIsNotNone(self.bash("git init", cwd=lib))  # no .git here: still a tree write over core
        self.assertIsNotNone(self.bash("git init -q .", cwd=lib))
        os.makedirs(os.path.join(lib, ".git"), exist_ok=True)
        try:
            self.assertIsNone(self.bash("git init -q", cwd=lib))
            self.assertIsNone(self.bash("cd {fhome}/plugin/lib && git init", cwd=self.repo))
            for cmd in ("git init .", "git init --separate-git-dir /tmp/g", "git init --template=/tmp/t",
                        "git init sub", "git init --bare", "git init -q --bare",  # --bare writes HEAD, objects/ here
                        # security review: git takes unique prefixes of long options, and env can plant templates
                        "git init --templ=/tmp/t", "git init --sep=/tmp/g", "git init --obj=sha256", "git init --sha",
                        "git init --ba", "GIT_TEMPLATE_DIR=/tmp/t git init",
                        "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=init.templateDir GIT_CONFIG_VALUE_0=/tmp/t git init",
                        "export GIT_TEMPLATE_DIR=/tmp/t; git init"):
                self.assertIsNotNone(self.bash(cmd, cwd=lib), cmd)
        finally:
            shutil.rmtree(os.path.join(lib, ".git"))

    def test_everyday_git_still_passes(self):
        for cmd in (
            "git status", "git -c user.name=x -c user.email=y commit --allow-empty -m x", "git log --oneline -5",
            "git config user.name", "git config --get core.pager", "git config --list", "git config user.email a@b.c",
            "git config --unset alias.x", "git rebase -i HEAD~2 --autosquash", "git grep -n foo",
            "git fetch origin", "git push origin HEAD", "git archive -o /tmp/x.tar HEAD",
            "git bundle create /tmp/x.bundle HEAD", "git worktree add /tmp/wt", "git format-patch -o /tmp/p HEAD~1",
            "GIT_TRACE=1 git status", "GIT_TRACE=/tmp/trace.log git status", "export EDITOR=vim",
            "git submodule status", "git bisect start", "git difftool --tool=meld HEAD",
            "GIT_EDITOR=true git rebase --continue", "GIT_SEQUENCE_EDITOR=: git rebase -i HEAD~2", "GIT_PAGER=cat git log",
            "EDITOR=$VISUAL git commit", "GIT_SEQUENCE_EDITOR='sed -i s/pick/squash/' git rebase -i HEAD~3",
            "git clone -c http.sslVerify=false https://example.com/r.git /tmp/r", "X=1; Y+=2; echo $X",
        ):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd), cmd)


class OptionSpellings(GuardCase):
    """git, tar, zip, sort and sed take a long option by any unique beginning and short options in one bundle: a program named in either
    form runs as one named in full does (git grep -nOPROGRAM, --op=PROGRAM)."""

    def test_a_program_or_a_written_file_is_read_in_every_spelling(self):
        for cmd in (
            f"git grep -nO'{EVIL}' foo",
            f"git grep -inwO'{EVIL}' foo",
            f"git grep -5O'{EVIL}' foo",
            f"git grep --op='{EVIL}' foo",
            f"git grep --open='{EVIL}' foo",
            f"git rebase -ix '{EVIL}' HEAD~1",
            f"git rebase -qx'{EVIL}' HEAD~1",
            f"git rebase --ex '{EVIL}' HEAD~1",
            f"git rebase --e='{EVIL}' HEAD~1",
            f"git difftool -yx '{EVIL}' HEAD",
            f"git difftool --ex='{EVIL}' HEAD",
            f"git clone -qu '{EVIL}' ssh://h/r /tmp/r",
            f"git clone -qc core.sshCommand='{EVIL}' ssh://h/r /tmp/r",
            f"git clone --conf core.sshCommand='{EVIL}' ssh://h/r /tmp/r",
            "git clone --templ=/tmp/tpl https://example.com/r.git /tmp/r",
            "git init --te=/tmp/tpl /tmp/r",
            f"git fetch --upl='{EVIL}' origin",
            f"git fetch --upload '{EVIL}' origin",
            f"git ls-remote --exec='{EVIL}' origin",
            f"git push --rece='{EVIL}' origin",
            f"git push --exe='{EVIL}' origin",
            f"git archive --ex='{EVIL}' --remote=h:r HEAD",
            f"git filter-branch --setup '{EVIL}' HEAD",
            f"git send-email --sendmail-cmd='{EVIL}' x.patch",
            f"git send-email --to-cmd '{EVIL}' x.patch",
            f"git send-email -cc-c='{EVIL}' x.patch",
            f"git send-email --Header-Cmd='{EVIL}' x.patch",
            "git merge-index rm -a",
            f"zip -rTT '{EVIL}' x.zip .",
            f"zip -qTT'{EVIL}' x.zip a",
            f"zip --unz '{EVIL}' x.zip a",
            f"sort --comp='{EVIL}' x",
            f"sort --compress-program='{EVIL}' x",
            f"tar --us='{EVIL}' -cf /tmp/x.tar .",
            f"tar --rs='{EVIL}' -cf h:x.tar .",
            f"tar --rm='{EVIL}' -cf h:x.tar .",
            "git archive -vo {fhome}/plugin/lib/fmguard.py HEAD",
            "git archive --outp={fhome}/plugin/lib/fmguard.py HEAD",
            "git diff --outp={fhome}/plugin/lib/fmguard.py",
            "git format-patch -ko {fhome}/plugin/lib HEAD~1",
            "git clone https://example.com/r.git {fhome}/plugin/lib/r --depth 1",
            "git init -qb main {fhome}/plugin/lib/r",
            "git worktree add -fb x {fhome}/plugin/lib/wt",
            f"git config --ty string core.pager '{EVIL}'",
            f"git config -zf .git/config core.pager '{EVIL}'",
            f"split -b 1M --filter='{EVIL}' big",
            f"split --fil '{EVIL}' big",
            f"git for-each-repo --config=x.y config core.pager '{EVIL}'",
            f"git for-each-repo --config x.y -- config core.pager '{EVIL}'",
            f"sed --e='1e {EVIL}' x",
            f"git grep \"-n\"O'{EVIL}' foo",
            f"P='{EVIL}'; git grep -nO\"$P\" foo",
            f"sh -c \"git grep -nO'{EVIL}' foo\"",
            f"P='{EVIL}'; git rebase -x \"$P\" HEAD~1",
            f"P='{EVIL}'; git -c core.pager=\"$P\" log",
            f"P='{EVIL}'; tar --to-command=\"$P\" -xf x.tar",
            f"P='{EVIL}'; GIT_SSH_COMMAND=\"$P\" git fetch",
        ):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.bash(cmd), cmd)

    def test_a_setting_that_names_a_command_is_read(self):
        for key in ("trailer.x.cmd", "tar.x.command", "hook.x.command", "gpg.ssh.defaultKeyCommand", "imap.tunnel", "sendemail.toCmd",
                    "sendemail.work.ccCmd", "guitool.x.cmd", "instaweb.httpd", "svn.authorsProg"):
            for cmd in (f"git -c {key}='{EVIL}' status", f"git config {key} '{EVIL}'"):
                with self.subTest(cmd=cmd):
                    self.assertIsNotNone(self.bash(cmd), cmd)

    def test_the_same_letters_that_start_no_harmful_program_pass(self):
        for cmd in (
            "git grep -nA3 foo",
            "git grep -eOx foo",
            "git grep -neO foo",
            "git grep -e a --or -e b",
            "git grep --only-matching a",
            "git log -Oorder.txt",
            "git rebase -iq HEAD~2",
            "git clone -qb main https://example.com/r.git /tmp/r",
            "git fetch -qpt origin",
            "git difftool -yt meld HEAD",
            "git grep -nOless foo",
            "git rebase -ix 'make test' HEAD~2",
            "git push -qu origin HEAD",
            "zip -rqT /tmp/x.zip src",
            "tar -czf /tmp/x.tgz src",
            "split -b 100M --filter='gzip > $FILE.gz' big part-",
            """split -l 1000 --filter 'xz -c > "$FILE.xz"' data.csv out_""",
            "sort --compress-program=zstd -o /tmp/o.txt big.txt",
            "sort --check x.txt",
            "git merge-index -o git-merge-one-file -a",
            "git clone --depth 1 https://example.com/r.git /tmp/r",
            "git clone https://example.com/r.git /tmp/r --depth 1",
            "git clone https://example.com/r.git --depth 1",
            "git send-email --to=a@b.c --cc=d@e.f --smtp-server=smtp.example.com 0001.patch",
            "git for-each-repo --config=maintenance.repo maintenance run --schedule=daily",
            "git config tar.tar.xz.command 'xz -c'",
            "git config hook.lint.command 'make lint'",
            "git config trailer.sign.cmd 'git log -1 --format=%an'",
            "git fetch --update-shallow origin",
            "git grep -no foo",
            "git archive -vo /tmp/x.tar HEAD",
            "git init -qb main /tmp/r",
            "git worktree add -qb x /tmp/wt",
            "git config --type=bool core.bare false",
            "zip -T x.zip",
            "tar --checkpoint=100 -cf /tmp/x.tar src",
            "tar --exclude=.git --re -cf /tmp/x.tar src",
            "git grep -nf pats.txt",
            "git push --recurse-submodules=check origin HEAD",
            "git rebase --onto main a b",
            "git format-patch -1 -o /tmp/p",
            """C='make test'; git rebase -x "$C" HEAD~1""",
            'for t in a b; do git rebase -x "make $t" HEAD~1; done',
        ):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.bash(cmd), cmd)


class ConfinedPush(GuardCase):
    """T-8060: a git push from a confined caller (a builder, the lane pilot's headless claude) is refused whatever the
    spelling and any branch: a lane's work reaches main by the land train, never by a push of its own."""

    def confined(self, cmd):
        ctx = g.Ctx(cwd=self.repo, project_root=g.project_root_for(self.repo, self.home), home=self.home,
                    foreman_home=self.fhome, scratch=["/tmp"], task_id="T-0007", confine=(self.repo, self.fhome))
        return g.check("Bash", {"command": cmd}, ctx)

    def test_every_spelling_of_a_push_is_refused_for_a_confined_caller(self):
        for cmd in ("git push", "git push origin HEAD", "git push origin foreman/T-1234", "/usr/bin/git push origin HEAD",
                    "env git push origin HEAD", "command git push", "git --no-pager push origin HEAD",
                    "git -c push.default=current push", "git -C . push origin side", "FOO=1 git push origin side",
                    "cd /tmp && git push origin side"):
            with self.subTest(cmd=cmd):
                r = self.confined(cmd)
                self.assertIsNotNone(r, cmd)
                self.assertIn("confine", str(r), cmd)

    def test_other_git_stays_open_to_a_confined_caller(self):
        for cmd in ("git status", "git fetch origin", "git commit --allow-empty -m x", "git log --oneline -3",
                    "echo git push origin HEAD", "git config user.name"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.confined(cmd), cmd)

    def test_an_unconfined_push_is_as_before(self):
        self.assertIsNone(self.bash("git push origin HEAD"))


class BriefedLanePick(GuardCase):
    """T-14364: a cherry-pick run in a briefed lane's own root (cd'd there, or given by -C) lifts the brief check on that
    root and nothing else. Still refused: no briefed lane, another or the trunk's root, a ';' before it, other flags."""

    def brief(self, cmd, lanes):
        ctx = g.Ctx(cwd=self.repo, project_root=self.repo, home=self.home, foreman_home=self.fhome)
        ctx.unbriefed = self.repo
        ctx.briefed_lanes = tuple(lanes)
        return [f for f in g.findings("Bash", {"command": cmd}, ctx) if f[0] == "brief"]

    def test_a_pick_in_a_briefed_lane_root_lifts_the_brief_check(self):
        lane = os.path.join(self.repo + ".lanes", "T-1")
        os.makedirs(lane, exist_ok=True)
        for cmd in (f"git -C {lane} cherry-pick abc1234", f"cd {lane} && git cherry-pick -x abc1234"):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.brief(cmd, []), cmd)  # no briefed lane: refused as before
                self.assertEqual(self.brief(cmd, [lane]), [], cmd)

    def test_the_neighbours_of_a_briefed_pick_stay_refused(self):
        lane = os.path.join(self.repo + ".lanes", "T-1")
        other = os.path.join(self.repo + ".lanes", "T-2")
        os.makedirs(lane, exist_ok=True)
        os.makedirs(other, exist_ok=True)
        for cmd in (f"git -C {other} cherry-pick abc1234", f"git -C {self.repo} cherry-pick abc1234",
                    f"git cherry-pick abc1234", f"cd {lane} ; git cherry-pick abc1234",
                    f"git -C {lane} cherry-pick -n abc1234", f"git -C {lane} cherry-pick --abort"):
            with self.subTest(cmd=cmd):  # the briefed lane changes nothing for these: the same brief findings as without it
                self.assertEqual(self.brief(cmd, [lane]), self.brief(cmd, []), cmd)
        for cmd in (f"cd {lane} ; git cherry-pick abc1234", f"git -C {lane} cherry-pick -n abc1234",
                    f"git -C {lane} cherry-pick --abort"):
            with self.subTest(cmd=cmd, lane_root=True):  # and at the lane's own root they are refused
                self.assertTrue(self.brief(cmd, []), cmd)


class SampoRefs(GuardCase):
    """T-6508: git writes Sampo's own refs (refs/sampo/: claims, ids, the green hook, leftovers) only through Sampo.
    update-ref on such a ref, --stdin, and a push or fetch refspec that writes one are refused; the delete of a leftovers
    archive (the form its review task tells the reader to run) and everyday git still pass."""

    def test_writes_to_sampo_refs_are_refused(self):
        for cmd in ("git update-ref refs/sampo/proj/claim/T-1 HEAD",
                    "git update-ref -d refs/sampo/proj/ids",
                    "git -C {repo} update-ref refs/sampo/green/hook HEAD",
                    "git update-ref refs/sampo/proj/leftovers/T-1 HEAD",
                    "git update-ref -d refs/sampo/proj/leftovers/T-1 HEAD",  # an old value: not the bare delete
                    "git update-ref -d refs/sampo/proj/green/hook",
                    "git update-ref -m reason refs/sampo/x HEAD",  # T-6719 repair: -m's reason is no ref, the ref after it is
                    "git update-ref -dm cleanup refs/sampo/claims/T-1",  # GR-1: a bundle that ends in m takes the next word
                    "git update-ref -d -m cleanup refs/sampo/claims/T-1",
                    "git update-ref -mteam refs/sampo/claims/T-1 HEAD",  # its reason is team, not the ref
                    "git update-ref -dmteam refs/sampo/claims/T-1",
                    "git update-ref --stdin < {fhome}/refs.txt",
                    "git update-ref --std < {fhome}/refs.txt",  # git takes a short form of a long option
                    "git push origin refs/sampo/x:refs/sampo/x",
                    "git push origin :refs/sampo/proj/claim/T-1",
                    "git push origin refs/sampo/proj/ids",
                    "git push origin refs/heads/main:refs/sampo/y",
                    "git push -f origin +HEAD:refs/sampo/y",
                    "git fetch origin refs/sampo/a:refs/sampo/a",
                    "git fetch origin +refs/heads/x:refs/sampo/a"):
            with self.subTest(cmd=cmd):
                self.assertBlocked(self.bash(cmd), "state-direct", cmd)

    def test_the_leftovers_delete_and_everyday_git_pass(self):
        for cmd in ("git update-ref -d refs/sampo/proj/leftovers/T-1",
                    "git update-ref refs/heads/fix HEAD",
                    "git update-ref -d refs/heads/old",
                    "git update-ref -m 'about refs/sampo/x' refs/heads/a HEAD",
                    "git update-ref -dm refs/sampo/x refs/heads/a",  # the reason names it, the ref is another
                    "git fetch origin refs/sampo/a",  # a bare fetch writes FETCH_HEAD only
                    "git fetch origin refs/heads/main:refs/remotes/origin/main",
                    "git update-ref refs/heads/x refs/sampo/a"):  # a sampo ref read as the new value writes nothing
            with self.subTest(cmd=cmd):
                r = self.bash(cmd)
                self.assertFalse(r is not None and r.category == "state-direct", cmd)


class SharedConfig(GuardCase):
    """T-15183: git config in a linked worktree writes the config of the repository all its worktrees share. A lane that sets
    core.hooksPath, an alias, a remote or a name there sets it for the main checkout and for every other lane."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.lane = os.path.join(cls.repo, ".claude", "worktrees", "agent-t15183")
        subprocess.run(["git", "-C", cls.repo, "worktree", "add", "-q", "-b", "t15183", cls.lane], check=True, capture_output=True)
        cls.scratch = tempfile.TemporaryDirectory(dir="/tmp")
        cls.own = os.path.join(cls.scratch.name, "own")
        subprocess.run(["git", "init", "-q", cls.own], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.scratch.cleanup()
        super().tearDownClass()

    def here(self, confined=True):
        return g.Ctx(cwd=self.lane, project_root=self.lane, home=self.home, foreman_home=self.fhome, scratch=["/tmp"], task_id="T-0007",
                     confine=(self.lane, self.repo) if confined else None)

    def asked(self, cmd, confined=True):
        return g.check("Bash", {"command": cmd}, self.here(confined))

    def test_a_lane_does_not_write_the_config_it_shares(self):
        main, lane = self.repo, self.lane
        for cmd in ("git config core.hooksPath /tmp/h", "git config user.name x", "git config --local user.name x", "git config --add alias.st status", "git config --unset user.name",
                    "git config --replace-all user.name x", "git config --remove-section user", "git config --rename-section user me", "git config -e", "git config --edit",
                    "git config set user.name x", "git config unset user.name", "git config edit", "git config --bool core.bare true", "git config --type=bool core.bare true",
                    f"git -C {main} config user.name x", f"cd {main} && git config user.name x", f"git --git-dir={main}/.git config user.name x", f"git --git-dir {main}/.git config user.name x",
                    f"GIT_DIR={main}/.git git config user.name x", f"GIT_DIR={main}/.git; export GIT_DIR; git config user.name x", f"GIT_CONFIG={main}/.git/config git config user.name x",
                    "K=core.hooksPath; git config $K /tmp/h", "git config \"$K\" /tmp/h", "bash -c 'git config user.name x'", "env git config user.name x", "echo x | xargs git config user.name",
                    "cd sub 2>/dev/null; git config user.name x", 'cd "$(git rev-parse --show-toplevel)" && git config user.name x', "git init -q; git config user.name x", "cd zq-none; git init -q; git config user.name x",
                    f"cd /tmp; git config -f {main}/.git/config user.name x", "git remote add up /tmp/x", "git remote -v add up /tmp/x", "git remote set-url origin /tmp/x", "git remote rm origin",
                    "git remote remove origin", "git remote rename origin up", "git remote set-branches origin x", "git maintenance start", "git maintenance register", "git submodule set-url a /tmp/x",
                    f"cd {self.own} && git -C {lane} config user.name x", "python3 -c \"import subprocess; subprocess.run(['git', 'config', 'user.name', 'x'])\"",
                    "git -c alias.c=config c user.name x"):
            with self.subTest(cmd=cmd):
                self.assertAmong(cmd, "confine", self.here())  # (a key that names a program is refused by its own rule first)

    def test_a_repository_made_in_a_folder_nobody_can_name_is_not_the_one_the_shell_stands_in(self):
        for cmd in ('git init -q "$D"; git config user.name x', 'git clone -q . "$D"; git config user.name x', 'git init "$D" && git remote add up /tmp/x', 'git init -q "$D"; cd sub; git config user.name x',
                    'cd "$D"; git init -q; cd ' + self.lane + '; git config user.name x', 'git -C "$D" init -q; git config user.name x', 'cd "$D" && git init -q && cd - && git config user.name x',
                    'pushd "$D"; git init -q; popd; git config user.name x', 'cd "$D" && git init -q; cd ' + self.lane + '; cd sub; git config user.name x'):
            with self.subTest(cmd=cmd):
                self.assertAmong(cmd, "confine", self.here())
        for cmd in ('cd "$D" && git init -q && git config user.name x', 'git init -q "$D"; cd "$D"; git config user.name x', 'git clone -q . "$D" && cd "$D" && git config user.name x'):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.asked(cmd))

    def test_a_scripts_kept_verdict_hangs_on_the_link_that_may_name_the_hook(self):  # (a confined session's rules aren't asked inside a script: T-5980)
        script, link, hook = (os.path.join(self.lane, x) for x in ("zq.sh", "zqh", "hooks/hook"))
        self.addCleanup(lambda: [os.remove(p) for p in (script, link, hook) if os.path.lexists(p)])
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        for p, text in ((script, "./zqh UserPromptSubmit < p.json\n"), (hook, "#!/bin/sh\n")):
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        self.assertIsNone(self.asked("bash zq.sh"))
        os.symlink(hook, link)
        self.assertBlocked(self.asked("bash zq.sh"), "self-authorize")

    def test_a_pointer_to_the_repository_that_nobody_can_read_is_not_no_repository(self):
        with mock.patch.object(g, "_git_common", return_value=None):
            self.assertAmong("git config user.name x", "confine", self.here())
            self.assertIsNone(self.asked("cd /tmp && git config user.name x"))

    def test_python_does_not_write_outside_it_at_a_path_the_line_gives(self):  # T-6625
        code = "python3 -c \"import os, sys; open({}, 'a').write('x')\" {}"
        for at, word in (("sys.argv[1]", f"{self.repo}/a.txt"), ("sys.argv[1] + '/a.txt'", self.repo), ("os.path.expanduser('~/notes.txt')", "")):
            self.assertBlocked(self.asked(code.format(at, word)), "confine")
            self.assertIsNone(self.asked(code.format(at, word), confined=False))
        self.assertIsNone(self.asked(code.format("sys.argv[1]", "a.txt")))

    def test_reading_it_and_a_repository_of_its_own_stay_open(self):
        own = self.own
        for cmd in ("git config user.name", "git config --get core.hooksPath", "git config --get-all remote.origin.fetch", "git config --get-regexp '^alias'", "git config -l", "git config --list --show-origin",
                    "git config list", "git config get user.name", "git config --show-origin user.name", "git config --type bool core.bare", "git config --default x user.name", "git config --help",
                    "git -c user.name=x -c user.email=x@x commit -qm a", "git config --worktree user.name x", "git remote", "git remote -v", "git remote show origin", "git remote get-url origin",
                    "git remote prune origin", "git remote update", f"cd {own} && git config user.name x", f"git -C {own} config user.name x", f"cd {own}; git config user.name x; git remote add o /tmp/y",
                    "d=$(mktemp -d); cd $d && git init -q && git config user.name x", "D=$(mktemp -d); cd $D; git init -q; git config user.name x",
                    "S=/tmp/zqs; mkdir $S; cd $S; git init -q; git config user.email a@b", "for d in a b; do git init -q /tmp/zq/$d; git -C /tmp/zq/$d config user.name x; done", "cd $(mktemp -d) && git init -q r && cd r && git config user.name x", "mkdir -p t && cd t && git init -q && git config user.name x",
                    "git init -q /tmp/zq-r; git -C /tmp/zq-r config user.name x", "git clone -q . /tmp/zq-c && cd /tmp/zq-c && git config user.name x", "git clone -q . t2; git -C t2 config user.name x",
                    "git checkout -q -b x", "git branch -vv", "git submodule update --init", "git config -f .gitmodules submodule.a.url x", "git config -f /tmp/zq.cfg a.b c", "grep 'git config user.name x' README.md"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.asked(cmd), cmd)
        for cmd in ("git config user.name x", "git remote add up /tmp/x"):
            self.assertIsNone(self.asked(cmd, confined=False), cmd)


class OwnReview(GuardCase):
    """T-12196: docs/factory-security.md says which code another reader reviewed (Code id, Re-stamps). The lane that wrote the code doesn't
    write that itself; it may correct what the page says about the code."""
    PAGE = "# Factory\n\nCode id: " + "a" * 64 + "\n\nThe hub listens on loopback.\n\n## Re-stamps\n\n- 2026-12-01 (T-1): read whole.\n  * nothing found\n"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        os.makedirs(os.path.join(cls.repo, "plugin", "lib", "sampo", "factory"))
        os.makedirs(os.path.join(cls.repo, "docs"))
        cls.page = os.path.join(cls.repo, "docs", "factory-security.md")
        with open(cls.page, "w", encoding="utf-8") as f:
            f.write(cls.PAGE)

    def here(self, confined=True):
        return g.Ctx(cwd=self.repo, project_root=self.repo, home=self.home, foreman_home=self.fhome, scratch=["/tmp"], task_id="T-0007",
                     confine=(self.repo, self.fhome) if confined else None)

    def edit(self, old, new, confined=True, **kw):
        return g.check("Edit", {"file_path": self.page, "old_string": old, "new_string": new, **kw}, self.here(confined))

    def test_the_lane_that_wrote_the_code_does_not_certify_it(self):
        ids = ("Code id: " + "a" * 64, "Code id: " + "b" * 64)
        for r in (self.edit(*ids), self.edit("# Factory\n", "# Factory\n\nHub code id: " + "b" * 64 + "\n"), self.edit("a" * 64, "b" * 64), self.edit("aaaa", "bbbb", replace_all=True), self.edit("nothing found\n", "nothing found\n- 2026-12-23 (T-2): fine.\n"),
                  self.edit("nothing found", "two lows found"), self.edit("## Re-stamps", "## Older"), self.edit(ids[0] + "\n", ""), self.edit("- 2026-12-01", "- 2026-12-02"),
                  g.check("Write", {"file_path": self.page, "content": self.PAGE.replace("a" * 64, "b" * 64)}, self.here()), g.check("Write", {"file_path": self.page}, self.here()),
                  g.check("MultiEdit", {"file_path": "docs/factory-security.md", "edits": [{"old_string": "loopback", "new_string": "::1"}, {"old_string": "a" * 64, "new_string": "b" * 64}]}, self.here())):
            self.assertBlocked(r, "confine")
            self.assertNotIn("outside this builder's worktree", g.message(r, self.here()))
        for cmd in ("sed -i 's/^Code id: .*/Code id: x/' docs/factory-security.md", "echo '- 2026-12-23 (T-2): fine.' >> docs/factory-security.md", "cp /tmp/new.md docs/factory-security.md",
                    "cd docs && tee factory-security.md < /tmp/new.md", "sed -i s/a/b/ docs/*.md", "F=docs/factory-security.md; sed -i s/a/b/ $F", "bash -c 'git status' > docs/factory-security.md",
                    "python3 - <<'E'\np = 'docs/factory-security.md'\ns = open(p).read()\nopen(p, 'w').write(s.replace('a', 'b'))\nE",
                    "python3 - <<'E'\nfrom pathlib import Path\np = Path('docs') / 'factory-security.md'\np.write_text(p.read_text().replace('a', 'b'))\nE",
                    "git apply <<'E'\n--- a/docs/factory-security.md\n+++ b/docs/factory-security.md\n@@ -3 +3 @@\n-Code id: a\n+Code id: b\nE"):
            with self.subTest(cmd=cmd):
                self.assertBlocked(g.check("Bash", {"command": cmd}, self.here()), "confine", cmd)

    def test_a_patch_is_read_wherever_it_comes_from(self):
        for name, line in (("own.patch", "Code id: b"), ("hub.patch", "Hub code id: b"), ("other.patch", "The hub listens on ::1.")):
            with open(os.path.join(self.repo, name), "w", encoding="utf-8") as f:
                f.write(f"--- a/docs/factory-security.md\n+++ b/docs/factory-security.md\n@@ -3 +3 @@\n-x\n+{line}\n")
        for cmd in ("git apply {}", "git apply < {}", "cat {} | git apply", "patch -p1 < {}", "patch -p1 -i {}", "git apply --index -- ./{}"):
            with self.subTest(cmd=cmd):
                for own in ("own.patch", "hub.patch"):
                    self.assertBlocked(g.check("Bash", {"command": cmd.format(own)}, self.here()), "confine", cmd)
                self.assertIsNone(g.check("Bash", {"command": cmd.format("other.patch")}, self.here()), cmd)
        with mock.patch.object(g.os.path, "getsize", return_value=1 << 25):
            self.assertBlocked(g.check("Bash", {"command": "git apply other.patch"}, self.here()), "confine", "a patch nobody looks through")

    def test_the_page_stays_open_for_what_it_says_and_to_others(self):
        for r in (self.edit("listens on loopback", "listens on loopback and ::1"), self.edit("aaaa", "bbbb", confined=False), self.edit("nothing found", "one low", confined=False),
                  g.check("Write", {"file_path": self.page, "content": self.PAGE.replace("loopback", "::1")}, self.here()),
                  g.check("Write", {"file_path": os.path.join(self.repo, "docs", "factory.md"), "content": "Code id: x"}, self.here())):
            self.assertIsNone(r)
        for cmd in ("grep -n 'Code id' docs/factory-security.md", "git checkout --theirs docs/factory-security.md", "git checkout HEAD -- docs/factory-security.md", "git add docs/factory-security.md",
                    "cp docs/factory-security.md /tmp/x.md", "sed -i s/a/b/ docs/factory.md", "python3 -c \"print(open('docs/factory-security.md').read()[:80])\"", "git merge foreman/build"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(g.check("Bash", {"command": cmd}, self.here()), cmd)
        self.assertIsNone(g.check("Bash", {"command": "sed -i s/a/b/ docs/factory-security.md"}, self.here(False)))
