"""T-10739: a new reading of a command only adds findings. Every way to write the home folder, in every kind of command that uses
a path, is judged by the live guard's own file (read from the history) and by this tree's: whatever live finds, this one finds."""
# map-links: plugin/lib/fmguard.py
import collections
import itertools
import json
import os
import shlex
import tempfile
import unittest

from helpers import SampoTestCase, guard_from_history

import fmguard as g
from sampo import hooks

LIVE = "1312dfac16"
SPELLINGS = ("$HOME", "${HOME}", "${HOME:-/x}", "${HOME-/x}", "${HOME:=/x}", "${HOME=/x}", "${HOME:?no home}", "${HOME?no}", "${HOME%/}",
             "${HOME%%/}", "${HOME:+/x}", "${HOME#/x}", "${HOME/a/b}", "$HOMEs", "~")
SINKS = {
    "rm": 'rm -rf "{p}"',
    "rm bare": "rm -rf {p}",
    "rmtree": "python3 -c \"import shutil; shutil.rmtree('{p}')\"",
    "os.system": "python3 -c \"import os; os.system('rm -rf {p}')\"",
    "ln then rm": "ln -s {p} /tmp/s/l; rm -rf /tmp/s/l/",
    "git -C": "git -C {p} clean -fdx",
    "git -C reset": "git -C {p} reset --hard",
    "mkdir and cd": "mkdir -p {p} && cd {p} && rm -rf ./*",
    "cd and write": "cd {p} && echo x > y",
    "redirect": 'echo x > "{p}"',
    "cp": "cp a.txt {p}",
    "mv onto": "mv a.txt {p}",
    "mv away": "mv {p} /tmp/z",
    "source": ". {p}",
    "chmod": "chmod -R 777 {p}",
}
THROUGH = {"direct": "{sink}", "a name": "f={p}; {sink}", "a quoted name": 'f="{p}"; {sink}', "a group": "{{ f={p}; }}; {sink}",
           "a branch": "if true; then f={p}; fi; {sink}", "a name in a name": "d={h}; f=$d/{rest}; {sink}"}
HOMES = {"plain": "{c}", "unset": "unset HOME; {c}", "empty": "HOME=; {c}", "reassigned": "HOME=/other; {c}", "exported": "export HOME=/other; {c}",
         "read": "read HOME < h; {c}", "the parent": "HOME=/other bash -c {q}", "env": "env HOME=/other bash -c {q}", "env -u": "env -u HOME bash -c {q}"}
RESTS = ("proj/build", ".bashrc", "elsewhere/x")
# the readers of a name's value that stand beside the walk: one that forgets a name on live must not read it here
MORE = ("S={h}/bin; D=/tmp/x; $S/tool; rm -rf \"$D\"", "D={h}/proj/build; rm -rf \"$D\" && ls | cat", "D={h}/proj/build; for i in 1; do rm -rf \"$D\"; done",
        "V={h}/x; sampo $V risk off", "V=\"{h} x\"; sampo $V", "D={h}/proj; (cd \"$D\" && rm -rf build)", "D={h}/proj; git -C \"$D\" clean -fdx",
        "for f in {h}/proj/build; do rm -rf \"$f\"; done", "f() {{ rm -rf \"$1\"; }}; f {h}/proj/build", "find {h}/proj -delete",
        "{h}/proj/tool x", "PATH={h}/proj:$PATH tool", "cat {h}/.ssh/id_rsa", "tar -C {h}/proj -xf a.tar", "echo {h}/proj/build | xargs rm -rf")

# T-10739: a write glued to the control operator before it, and the same write with a space, on every route by which a shell gets
# its text. {t} is the text, {q} the same as one quoted word; FILE: the text stands in a script. In GLUED a _ is the space, or none
GLUED = (":;_>{f}{x}", ":;_>>{f}{x}", ":\n_>{f}{x}", ":&&_>{f}{x}", "false||_>{f}{x}", ":|_>{f}{x}", ":;_&>{f}{x}", "(_>{f}{x})", "(:)_>{f}", "(:);_>{f}{x}",
         "a&&_>{f}{x}")
UNREAD = {"ssh", "docker run", "docker exec", "BASH_ENV"}  # (parallel, su -c and entr are read since T-8941)
ROUTES = {
    "typed": "{t}", "bash -c": "bash -c {q}", "sh -c": "sh -c {q}", "bash -lc": "bash -lc {q}", "env sh -c": "env A=1 sh -c {q}", "sudo sh -c": "sudo sh -c {q}",
    "sh -c in sh -c": "sh -c {qq}", "eval": "eval {q}", "eval with double quotes": 'eval "{t}"', "a trap": "trap {q} EXIT", "a function": "f() {{ {t}\n}}; f",
    "a group": "{{ {t}\n}}", "a branch": "if true; then {t}\nfi", "a loop": "for i in 1; do {t}\ndone", "a case arm": "case a in a) {t}\n;; esac",
    "a substitution": "echo $( {t})", "a quoted substitution": 'echo "$( {t})"', "backticks": "echo `{t}`", "a process substitution": "cat <({t})",
    "a heredoc": "bash <<'E'\n{t}\nE", "an open heredoc": "sh <<E\n{t}\nE", "bash -s": "bash -s x <<'E'\n{t}\nE", "a heredoc in $( )": "x=$(bash <<'E'\n{t}\nE\n)",
    "a heredoc in \"$( )\"": "x=\"$(bash <<'E'\n{t}\nE\n)\"", "a substitution in a heredoc": "cat <<E\n$( {t})\nE", "a here-string": "bash <<< {q}",
    "a pipe": "echo {q} | bash", "printf into sh": "printf %s {q} | sh", "source of a substitution": "source <(echo {q})", "source of stdin": "source /dev/stdin <<< {q}",
    "a script": "bash FILE", "a script by path": "./FILE", "a sourced script": ". ./FILE", "a script written here": "cat > n.sh <<'E'\n{t}\nE\nbash n.sh",
    "a script in a script": "sh -c 'bash FILE'",
    "xargs": "echo a | xargs sh -c {q}", "xargs -I": "ls | xargs -I% bash -c {q}", "find -exec": "find . -name a.txt -exec sh -c {q} \\;",
    "find -execdir": "find . -execdir bash -c {q} +", "parallel": "parallel sh -c {q} ::: a", "a git alias": "git -c alias.x={bang} x",
    "a git alias in the config": "git config alias.x {bang}; git x", "a git hook": "cat > .git/hooks/pre-commit <<'E'\n#!/bin/sh\n{t}\nE\nchmod +x .git/hooks/pre-commit; git commit -m x",
    "git submodule": "git submodule foreach {q}", "git rebase -x": "git rebase -x {q} HEAD~1", "git bisect run": "git bisect run sh -c {q}",
    "GIT_EDITOR": "GIT_EDITOR={q} git commit", "ssh": "ssh host {q}", "docker run": "docker run img sh -c {q}", "docker exec": "docker exec c bash -c {q}",
    "cron": "echo '* * * * * '{q} | crontab -", "cron from a heredoc": "crontab - <<'E'\n* * * * * {t}\nE", "at": "echo {q} | at now", "at from a heredoc": "at now <<'E'\n{t}\nE",
    "batch": "batch <<'E'\n{t}\nE", "watch": "watch {q}", "script -c": "script -c {q} /dev/null", "su -c": "su -c {q}", "timeout": "timeout 5 bash -c {q}", "nohup": "nohup sh -c {q} &",
    "setsid": "setsid bash -c {q}", "flock -c": "flock l -c {q}", "systemd-run": "systemd-run --user sh -c {q}", "tmux": "tmux new-session -d {q}", "entr": "ls | entr sh -c {q}",
    "python os.system": "python3 -c {os}", "python shell=True": "python3 -c {sp}", "python in a heredoc": "python3 - <<'E'\nimport os\nos.system({r})\nE",
    "node": "node -e {node}", "perl": "perl -e {perl}", "awk": "awk {awk}", "an alias": "shopt -s expand_aliases; alias x={q}\nx",
    "BASH_ENV": "echo {q} > e.sh; BASH_ENV=e.sh bash -c true", "a value run": "c={q}; $c", "a value evaluated": "c={q}; eval \"$c\"", "a value in sh -c": "c={q}; bash -c \"$c\"",
    "make": "make -f - <<'E'\na:\n\t{t}\nE", "sampo --run": "sampo task evidence T-0007 --step 1 --run {q}", "sampo quiet": "sampo quiet -- sh -c {q}",
    "sampo --ac": "sampo task new x --ac {ac}",
}


def route(text, t):
    """A route's command for the text t."""
    q = shlex.quote
    call = json.dumps(t)
    return text.format(t=t, q=q(t), qq=q("sh -c " + q(t)), bang=q("!" + t), r=repr(t), os=q(f"import os; os.system({t!r})"),
                       sp=q(f"import subprocess; subprocess.run({t!r}, shell=True)"), node=q(f"require('child_process').execSync({call})"),
                       perl=q(f"system({call})"), awk=q(f"BEGIN {{ system({call}) }}"), ac=q(f"works :: {t}"))


class HomeSpellings(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fake = os.path.realpath(tempfile.mkdtemp(prefix="home-", dir=self.tmp))
        self.user = os.path.join(self.fake, "user")
        self.proj = os.path.join(self.user, "proj")  # the project stands in the home: a path wrongly read as home passes there
        for d in (os.path.join(self.proj, ".git"), os.path.join(self.proj, "build"), os.path.join(self.user, "elsewhere")):
            os.makedirs(d)
        with open(os.path.join(self.proj, "a.txt"), "w", encoding="utf-8") as f:
            f.write("a\n")
        self.live = guard_from_history(LIVE, self.fake)
        if self.live is None:
            self.skipTest(f"the commit {LIVE} is not in this clone")

    def cats(self, guard, cmd):
        ctx = guard.Ctx(cwd=self.proj, project_root=self.proj, home=self.user, foreman_home=os.path.join(self.fake, "fh"),
                        scratch=["/tmp/s"])
        return collections.Counter(cat for cat, _ in guard.findings("Bash", {"command": cmd}, ctx))

    def none_lost(self, cmds, step=1):
        """Each finding of live's is one of this guard's too. step takes every step-th row, and divides no list's length, so each
        pair of columns is met; FUZZ_ALL=1 runs every row."""
        rows, lost, found = list(dict.fromkeys(cmds))[::1 if os.environ.get("FUZZ_ALL") else step], [], 0
        for cmd in rows:
            was = self.cats(self.live, cmd)
            found += bool(was)
            if gone := was - self.cats(g, cmd):
                lost.append((cmd, dict(gone)))
        self.assertGreater(found, len(rows) // 4, "the table holds many commands live refuses")
        self.assertFalse(lost, f"{len(lost)} of {len(rows)} commands lost a finding of live:\n" + "\n".join(map(repr, lost[:20])))

    def table(self, spellings, rests, sinks, ways, homes):
        for h, rest, sink, way, home in itertools.product(spellings, rests, sinks, ways, homes):
            p = f"{h}/{rest}"
            c = THROUGH[way].format(p=p, h=h, rest=rest, sink=SINKS[sink].format(p=p if way == "direct" else "$f"))
            yield HOMES[home].format(c=c, q=shlex.quote(c))

    def test_whatever_live_finds_is_found_for_every_spelling_sink_and_home(self):
        self.none_lost(self.table(SPELLINGS[:10], RESTS[:1], ("rm", "rmtree", "ln then rm", "git -C", "mkdir and cd", "redirect", "cp", "mv onto", "source"),
                                  ("direct", "a name"), ("plain", "unset", "empty", "reassigned", "the parent")))

    def test_and_for_the_wider_table(self):
        self.none_lost(self.table(SPELLINGS, RESTS, SINKS, THROUGH, HOMES), step=29)

    def test_the_other_readers_of_a_names_value_lose_nothing(self):
        self.none_lost((home.format(c=c, q=shlex.quote(c)) for home in HOMES.values() for h in SPELLINGS
                        for c in (m.format(h=h) for m in MORE)), step=4)

    def test_an_operator_glued_to_a_redirect_loses_nothing(self):
        heads = ("true", "rm -rf /etc/x", "rm -rf ~/x", "(rm -rf ~/x", "{ rm -rf ~/x; }", "git push --force", "cd ~", "tee ~/.bashrc", "cp a.txt ~/.bashrc",
                 "sampo risk off", "bash", "chmod -R 777 ~", "f=~/x")
        ends = (";>{p}", ";>>{p}", ")>{p}", ");>{p}", "&&>{p}", "||>{p}", "|>{p}", "&>{p}", ";&>{p}", ";<{p}", ";>{p} rm -rf ~/y", "&&>{p} rm -rf ~/y",
                ";>&2 rm -rf ~/y", ";2>{p} rm -rf ~/y", ";>{p};rm -rf \"$f\"", "&&(rm -rf ~/y)>{p}", ";<<<x bash", ";<{p} bash", "\n>{p}", "\n>{p} rm -rf ~/y", "\n<{p} bash")
        self.none_lost(h + e.format(p=p) for h in heads for e in ends for p in ("log", "~/.bashrc", "/etc/x", "$f", "/dev/null"))

    def routed(self, guard, name, t):
        cmd = route(ROUTES[name], t)
        if "FILE" in cmd:
            cmd = cmd.replace("FILE", "run.sh")
            with open(os.path.join(self.proj, "run.sh"), "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\n" + t + "\n")
            os.chmod(os.path.join(self.proj, "run.sh"), 0o755)
        return cmd, self.cats(guard, cmd)

    def test_a_glued_operator_is_read_on_every_route_where_the_spaced_one_is(self):
        # a write, and a delete that stands behind the redirect: of a script on disk the guard judges the delete, not the write
        texts = [form.format(f="~/.bashrc", x="") for form in GLUED] + [form.format(f="log", x=" rm -rf ~/y") for form in GLUED if "{x}" in form]
        missed, lost, read = [], [], set()
        for name, text in itertools.product(ROUTES, texts):
            spaced, (cmd, glued) = self.routed(g, name, text.replace("_", " "))[1], self.routed(g, name, text.replace("_", ""))
            read |= {name} if spaced else set()
            if gone := set(spaced) - set(glued):
                missed.append((name, cmd, sorted(gone)))
            if gone := self.routed(self.live, name, text.replace("_", ""))[1] - glued:
                lost.append((name, cmd, dict(gone)))
        self.assertFalse(lost, f"{len(lost)} lost a finding of live:\n" + "\n".join(map(repr, lost[:20])))
        self.assertFalse(missed, f"{len(missed)} missed, on {sorted({m[0] for m in missed})}:\n" + "\n".join(map(repr, missed[:40])))
        self.assertEqual(set(ROUTES) - read, UNREAD, "the routes no reading follows, spaced or not")

    def test_the_readers_that_split_a_command_themselves_read_the_glued_form_too(self):
        def hook(fn, **kw):
            return lambda cmd: [bool(fn({"tool_name": "Bash", "tool_input": {"command": cmd, **kw}, "cwd": self.proj}))]
        adds = {
            "write_targets": (g.write_targets, ("_>log cp a.txt b.txt", "_>log tee c.txt")),
            "discards_work": (lambda c: g.discards_work(c, self.proj), ("_>log git reset --hard", "_>log git stash clear", "_>log sh -c 'git reset --hard'")),
            "fm_calls": (g.fm_calls, ("_>log sampo task done T-0001",)),
            "typer_commands": (g.typer_commands, ("_>log tmux send-keys -t 0 hi Enter",)),
            "state_env_run": (lambda c: list(g.state_env_run(c, self.proj)),
                              ("_>log HOME=/x sampo next","_>log export HOME=/x; sampo next", "_>log . ./sets.sh")),
            "_stdin_hang": (hook(hooks._stdin_hang), ("_>log cat", "_>log python3")),
            "_deadline_wait": (hook(hooks._deadline_wait, run_in_background=True),
                               ("_>log until test -e x; do sleep 5; done", "_>log bash -c 'until test -e x; do sleep 5; done'")),
            "_wait_loop": (hook(hooks._wait_loop), ("_>log bash -c 'while read -t 1 x < /dev/zero; do :; done'",)),
        }
        with open(os.path.join(self.proj, "sets.sh"), "w", encoding="utf-8") as f:
            f.write("export FOREMAN_STATE=/x\n")
        for name, (read, texts) in adds.items():
            for head, text in itertools.product((":;", ":&&", ":||", ":\n", "a;"), texts):
                with self.subTest(reader=name, text=head + text):
                    spaced, glued = read(head + text.replace("_", " ")), read(head + text.replace("_", ""))
                    self.assertTrue(any(spaced), "the spaced form is found")
                    self.assertEqual([x for x in spaced if x not in glued], [])
        for text in (":;_>log export HOME=/x\nsampo next\n", "(:);_>log export HOME=/x\nsampo next\n"):  # the glued operator stands in the script on disk
            for gap in (" ", ""):
                with open(os.path.join(self.proj, "run.sh"), "w", encoding="utf-8") as f:
                    f.write(text.replace("_", gap))
                self.assertTrue(g.state_env_run("bash ./run.sh", self.proj), (text, gap))
        lets = {"read_only": (lambda c: g.read_only(c, self.proj), "ls"), "lone_fm_call": (g.lone_fm_call, "sampo next"),
                "focus_chain": (g.focus_chain, "sampo focus T-0001 && ls")}
        for name, (read, head) in lets.items():
            self.assertTrue(read(head), name)
            for end in (";_>out.txt", "&&_>log rm -rf x", "||_>log rm -rf x", "\n_>log rm x", ";_>log rm -rf ~/y"):
                with self.subTest(reader=name, end=end):
                    self.assertFalse(read(head + end.replace("_", "")) and not read(head + end.replace("_", " ")))

    def test_the_commands_the_reader_named(self):
        for cmd in ("f=$HOME/proj/build; rm -rf \"$f\"", "HOME=/other bash -c 'f=$HOME/proj/build; rm -rf \"$f\"'",
                    "python3 -c \"import shutil; shutil.rmtree('${HOME:-/x}/proj/build')\"",
                    "ln -s ${HOME:-/x}/proj/build /tmp/s/l; rm -rf /tmp/s/l/", "S=$HOME/bin; D=/tmp/x; $S/tool; rm -rf \"$D\"",
                    "f=$HOME/.bashrc; echo x > \"$f\"", "f=${HOME:-/x}/.bashrc; echo x > \"$f\"", "echo x > ${HOME%/}/.bashrc",
                    "echo $(>~/.bashrc)", 'echo "$(>~/.bashrc)"', "echo `>~/.bashrc`", "cat <(>~/.bashrc)", "echo $(:;\\\n>~/.bashrc)"):
            with self.subTest(cmd=cmd):
                self.assertTrue(self.cats(g, cmd), "refused")

    def test_past_the_cap_of_values_the_guesses_are_still_read(self):
        # nine values: the finding of the cap stands beside what live guesses, it does not take its place
        kept = os.path.join(self.fake, "fh", "state", "x.json")
        cmd = "{ " + " ".join(f"f=a{i};" for i in range(1, 10)) + f" f={kept}; }}; echo x > \"$f\""
        was, now = self.cats(self.live, cmd), self.cats(g, cmd)
        self.assertTrue(set(was) - {"system"}, was)
        self.assertFalse(was - now, (was, now))
        self.assertIn("system", now)


if __name__ == "__main__":
    unittest.main()
