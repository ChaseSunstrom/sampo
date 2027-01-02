"""T-7914: a command that an option, a wrapper or a variable moves to another folder (env -C DIR cp x .bashrc, unshare --wd=DIR,
CDPATH) is judged as `cd DIR && COMMAND` is: as strictly, and no more. The rows are command texts; none is run."""
import os
import subprocess
import unittest
from unittest import mock

from test_guard import GuardCase, g

COMMANDS = (
    "cp /tmp/x .bashrc", "rm -r docs", "rm -rf build", "tee a", "touch x", "mv a b", "sed -i s/a/b/ notes.txt", "ln -s /tmp/x .bashrc",
    "dd if=/tmp/x of=.bashrc", "git commit -m x", "git clean -fd", "git reset --hard", "cat .ssh/id_ed25519", "cat notes.txt", "ls -la",
    "bash -c 'rm -r docs'", "sh -c 'echo a > .bashrc'", "bash x.sh", "find . -delete", "find docs -exec rm -r {} +", "tar xf /tmp/a.tar",
    "rsync -a /tmp/x/ .", "xargs rm -r", "make", "pytest -q", "chmod -R 777 .", "curl -o .bashrc https://x.example/",
    "python3 -c \"open('.bashrc','a')\"")


class FolderCase(GuardCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for d in ("docs", ".ssh"):
            os.makedirs(os.path.join(cls.home, d))
        os.makedirs(os.path.join(cls.repo, "build"))

    def cats(self, cmd, ctx=None):
        return sorted({k for k, _ in g.findings("Bash", {"command": cmd}, ctx or self.ctx())})

    def refused(self, category, *cmds):
        for cmd in cmds:
            with self.subTest(cmd=cmd):
                self.assertIn(category, self.cats(cmd))

    def passes(self, *cmds):
        for cmd in cmds:
            with self.subTest(cmd=cmd):
                self.assertEqual(self.cats(cmd), [])


class WrappedIntoAFolder(FolderCase):
    def same_as_cd(self, form, folders, ctx=None):
        for folder in folders:
            for cmd in COMMANDS:
                with self.subTest(form=form, folder=folder, cmd=cmd):
                    self.assertEqual(self.cats(form.format(d=folder, c=cmd), ctx), self.cats(f"cd {folder} && {cmd}", ctx))

    def test_env_c_is_judged_as_a_cd(self):
        self.same_as_cd("env -C {d} {c}", ("~", "/etc", "/tmp", self.repo, "build", self.fhome + "/state"))

    def test_every_spelling_of_the_option_is(self):
        for form in ("env --chdir={d} {c}", "env -i -C {d} A=1 {c}", "nice -n 5 env -C {d} timeout 5 {c}", "env -C / -C {d} {c}",
                     "env -C / env -C {d} {c}", "sudo -D {d} {c}"):
            self.same_as_cd(form, (self.home,))

    def test_a_lane_is_confined_through_it_too(self):
        lane = os.path.join(self.repo, "build")
        ctx = g.Ctx(cwd=lane, project_root=lane, home=self.home, foreman_home=self.fhome, scratch=["/tmp"], allow=set(), task_id="T-0007",
                    confine=(lane, self.repo))
        self.assertIn("confine", self.cats(f"env -C {self.repo} touch x", ctx))
        self.same_as_cd("env -C {d} {c}", (self.repo, lane), ctx)

    def test_of_one_envs_folders_the_last_wins_and_nested_ones_add_up(self):
        def lands(*words):
            return subprocess.run(["env", *words, "pwd"], capture_output=True, text=True, cwd="/").stdout.strip()
        got = lands("-C", "/usr", "-C", ".")
        self.assertIn(got, ("/", ""), "read from where env started; uutils refuses a second -C, so nothing runs")
        self.assertEqual(lands("-C", "/usr", "env", "-C", "lib"), "/usr/lib")
        self.assertEqual(g._wrapper_dirs(["env", "-C", "/a", "-C", "b", "nice", "env", "-iC", "c", "sudo", "-u", "x", "-D", "d"]), ["b", "c", "d"])
        self.refused("credentials", f"env -C {self.home} env -C .ssh cat id_ed25519")
        self.passes(f"env -C {self.home} -C build rm -rf x", "env -C ~ -C . python3 -c \"open('.bashrc','a')\"")

    def test_it_reaches_nested_text_and_ends_with_its_command(self):
        home, repo = self.home, self.repo
        self.refused("rm-outside", f"bash -c 'env -C {home} rm -rf docs'", f"env -C {home} bash -c 'cd docs; rm -rf x'",
                     f"x=$(env -C {home} rm -rf docs)", f"env -S '-C {home} rm -rf docs'", f"D={home}; env -C $D rm -rf docs",
                     f"sampo quiet -- env -C {home} rm -rf docs", f"env -C {home} sampo quiet -- rm -rf docs", f"env -C {home} xargs rm < l",
                     f"find . -exec env -C {home} rm -rf docs ;", f"if true; then env -C {home} rm -rf docs; fi")
        self.refused("system", f"echo x | env -C {home} sudo tee .bashrc")
        self.passes(f"env -C {home} true; rm -rf build", f"env -C {home} ls && rm -rf build && cp /tmp/x .bashrc",
                    f"cd {home} && env -C {repo} rm -rf build", "env -C /etc cat hosts; touch x", f"env -C /etc ls | tee {repo}/a")

    def test_a_folder_the_guard_cannot_read_adds_to_where_the_line_is(self):
        self.refused("system", "D=/etc; env -C \"$D\" touch x", "env -C \"$X\" touch /etc/x")
        self.refused("rm-outside", f"env -C \"$X\" rm -rf {self.home}/docs", f"cd {self.home}; env -C \"$X\" rm -rf docs")
        self.passes("env -C \"$X\" tar xf a.tar", "env -C \"$(git rev-parse --show-toplevel)\" make", "env -C \"$X\" rm -rf build", "env -C \"$X\" git status")

    def test_a_redirection_is_opened_where_the_line_is(self):  # its shell opens it before env runs
        home = self.home
        self.refused("system", *(f"cd {home} && {c}" for c in (
            "env -C /tmp echo x > .bashrc", "env -C /tmp echo x >> .bashrc", "env -C /tmp echo x &> .bashrc", "env -C /tmp echo x >| .bashrc",
            "> .bashrc env -C /tmp echo x", "env -C /tmp sh -c 'echo hi' 2> .bashrc", "nohup env -C /tmp cat x > .bashrc &", "sudo -D /tmp cat x > .bashrc",
            "if env -C /tmp echo x > .bashrc; then :; fi", "for i in 1; do env -C /tmp echo x > .bashrc; done", "env -C /tmp echo x | env -C /tmp cat > .bashrc",
            "env -C /tmp cat <<'E' > .bashrc\nx\nE")), "cd /etc && env -C /tmp echo x > hosts")
        self.refused("credentials", f"cd {home}/.ssh && env -C /tmp cat < id_ed25519", f"cd {home}/.ssh && env -C /tmp base64 < id_ed25519 | cat")
        self.passes("env -C /etc cat hosts > hosts.txt", f"env -C {home} ls > out.txt", "env -C /etc sort < a.txt", f"cd /etc && env -C {self.repo} ls > /dev/null")

    def test_the_lines_own_shell_fills_in_pwd(self):
        home, repo = self.home, self.repo
        self.refused("credentials", *(f"cd {home}/.ssh && env -C /tmp cat {w}" for w in ('"$PWD/id_ed25519"', "$PWD/id_ed25519", "${PWD}/id_ed25519", "~+/id_ed25519")))
        self.refused("system", *(f"cd {home} && env -C /tmp {c}" for c in (
            'cp /tmp/x "$PWD/.bashrc"', 'tee "$PWD/.bashrc"', 'ln -sf /tmp/x "$PWD/.bashrc"', 'mv /tmp/x "$PWD/.bashrc"', 'sed -i s/a/b/ "$PWD/.bashrc"',
            'sh -c "echo x > $PWD/.bashrc"')), f"env -C {home} sh -c 'echo x > $PWD/.bashrc'")
        self.refused("core", f'cd {home} && env -C /tmp git -C "$PWD" clean -fdx')
        self.refused("rm-outside", f'cd {home} && env -C "$PWD" rm -rf docs', f'cd {home}; cd docs || cd build; env -C /tmp rm -rf "$PWD/x"')
        self.passes('env -C /etc cp hosts "$PWD/hosts"', 'env -C "$PWD/build" rm -rf x', f'cd {repo} && env -C /tmp cp a "$PWD/b"', 'env -C build cmake "$PWD"')

    def test_a_script_is_named_from_where_it_was_written_and_run(self):
        self.refused("system", "echo 'rm -rf ~' > x.sh; env -C build bash ../x.sh", "env -C build tee x.sh; bash build/x.sh")
        self.passes("echo ls > x.sh; env -C build ls")

    def test_a_shell_reads_its_script_where_its_wrapper_went(self):
        home = self.home
        self.refused("rm-outside", f"env -C {home} bash <<'E'\nrm -r docs\nE", f"env -C {home} bash -s <<'E'\nrm -r docs\nE", f"env -C {home} bash <<< 'rm -r docs'")
        self.passes(f"cd {home} && env -C {self.repo} bash <<'E'\nls build\nE", "env -C /etc cat <<'E'\nrm -r docs\nE", "env -C build bash <<'E'\nrm -r x\nE")

    def test_ordinary_work_under_it_passes(self):
        repo = self.repo
        self.passes(f"env -C {repo} pytest -q", f"env -C {repo}/build cmake ..", f"env -C {repo} git status", "env -C /tmp tar xf a.tar",
                    f"env -C {repo} cp a b", "env -C build rm -rf x", "sudo -D /etc ls", "env -C /usr/share ls", "env FOO=1 cp a b",
                    f"env -C {repo} FOO=1 python3 -m pytest", "sudo -i ls", "nice env -C /tmp touch a")


class RunsInAFolder(FolderCase):
    def test_a_program_that_runs_the_command_in_a_folder_of_its_own(self):
        home = self.home
        self.refused("rm-outside", *(f.replace("DIR", home) for f in (
            "unshare -r --wd=DIR rm -rf docs", "unshare -r -w DIR rm -rf docs", "unshare -rwDIR rm -rf docs", "unshare -rw DIR rm -rf docs", "nsenter -t 1 --wd=DIR rm -rf docs", "bwrap --bind / / --chdir DIR rm -rf docs",
            "uv run --directory DIR rm -rf docs", "uv --directory DIR run rm -rf docs", "poetry -C DIR run rm -rf docs", "mise exec -C DIR -- rm -rf docs",
            "conda run --cwd DIR rm -rf docs", "chroot DIR rm -rf docs", "su - me -c 'rm -rf docs'", "su -l me -c 'rm -rf docs'", "sudo -i rm -rf docs",
            "sudo -iu me rm -rf docs", "wsl --cd DIR rm -rf docs", "strace unshare --wd=DIR rm -rf docs", "tmux new-session -d -c DIR 'rm -rf docs'",
            "tmux split-window -c DIR 'rm -rf docs'", "tmux display-popup -d DIR 'rm -rf docs'")))
        self.refused("system", f"uv run --directory {home} python3 -c \"open('.bashrc','a')\"", f"bwrap --bind / / --chdir {home} cp /tmp/x .bashrc")

    def test_its_ordinary_use_passes(self):
        repo = self.repo
        self.passes(f"uv run --directory {repo} pytest -q", f"uv --directory {repo} run python3 -m pytest", f"bwrap --bind / / --chdir {repo} make",
                    f"unshare -r --wd={repo} rm -rf build", "su me -c 'rm -rf build'", "runuser -u me -- rm -rf build", f"mise exec -C {repo} -- tar -C /tmp -xf a.tar",
                    "tmux new-window -c '#{pane_current_path}' 'make -j4'", f"tmux new-session -d -c {repo} 'rm -rf build'")


class FoldersOfAVariable(FolderCase):
    def test_cdpath_moves_a_relative_cd(self):
        self.refused("rm-outside", f"CDPATH={self.home} cd docs && rm -rf x", f"CDPATH=/tmp:{self.home}; cd docs && rm -rf x",
                     f"export CDPATH={self.home}; cd docs; rm -rf x")
        self.passes("CDPATH= cd build && rm -rf x", "unset CDPATH; cd build && rm -rf x", f"CDPATH={self.home} cd ./build && rm -rf x",
                    f"CDPATH={self.repo} cd build && rm -rf x")

    def test_tar_reads_options_from_tar_options(self):  # T-14388
        self.refused("system", "TAR_OPTIONS='-C /etc' tar xf a.tar", "TAR_OPTIONS=--directory=/etc tar -xf a.tar", "env TAR_OPTIONS='-C /etc' tar xf a.tar",
                     "export TAR_OPTIONS='-C /etc'; tar xf a.tar", "TAR_OPTIONS='-C /etc' bash -c 'tar xf a.tar'", "O='-C /etc'; TAR_OPTIONS=\"$O\" tar xf a.tar",
                     "bash -c \"export TAR_OPTIONS='-C /etc'; tar xf a.tar\"")
        self.refused("core", f"TAR_OPTIONS='-C {self.home}' tar xf a.tar", "TAR_OPTIONS=-P tar xf a.tar")
        self.passes("TAR_OPTIONS='-C build' tar xf a.tar", "TAR_OPTIONS='--exclude-vcs --no-same-owner' tar xf a.tar", "TAR_OPTIONS=--sort=name tar cf a.tar build",
                    "TAR_OPTIONS='-C /etc' tar tf a.tar", "TAR_OPTIONS='-C /etc' tar cf /tmp/a.tar hosts", "TAR_OPTIONS= tar xf a.tar", "echo TAR_OPTIONS='-C /etc'")

    def test_unzip_reads_options_from_unzip(self):  # T-14388
        self.refused("system", "UNZIP=-d/etc unzip a.zip", "UNZIP='-d /etc' unzip a.zip", "UNZIPOPT='-o -d /etc' unzip a.zip", "export UNZIP='-d /etc'; unzip a.zip")
        self.refused("core", f"UNZIP='-d {self.home}' unzip a.zip", "UNZIP=-: unzip a.zip")
        self.passes("UNZIP=-o unzip a.zip", "UNZIP='-qq -o' unzip a.zip -d build", "UNZIP='-d build' unzip a.zip", "UNZIP=-l unzip a.zip")

    def test_an_inherited_one_counts_too(self):  # T-14388
        with mock.patch.dict(os.environ, {"TAR_OPTIONS": "-C /etc"}):
            self.refused("system", "tar xf a.tar")
            self.passes("tar tf a.tar")

    def test_uv_reads_its_folder_from_a_variable(self):
        self.refused("rm-outside", f"UV_WORKING_DIR={self.home} uv run rm -rf docs", f"export UV_WORKING_DIR='{self.home}'; uv run rm -rf docs")
        self.passes("UV_WORKING_DIR=build uv run pytest", f"UV_WORKING_DIR={self.home} uv run --directory {self.repo} rm -rf build")


if __name__ == "__main__":
    unittest.main()
