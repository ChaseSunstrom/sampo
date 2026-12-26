"""T-1554: fm new web in a new folder makes a project born proven (its own check is its gate, and passes); fm codemod
previews a rewrite as a diff and writes it only with --apply; fm dev --once runs the affected tests."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from helpers import PLUGIN, ForemanTestCase, read_text


class Born(ForemanTestCase):
    def env(self):
        # The scaffold creates a second repo, outside the fixture's configured
        # repo. Its first commit must work without a host identity or gitconfig.
        return {"PATH": os.path.join(PLUGIN, "bin") + os.pathsep + os.environ["PATH"],
                "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid"}

    def test_fm_new_web_in_a_new_folder_is_born_proven(self):
        demo = os.path.join(self.tmp, "demo")
        got = json.loads(self.fm("new", "web", demo, "--json", env=self.env(), cwd=self.tmp).stdout)
        self.assertTrue(got["green"], got["born"])
        self.assertEqual([s["step"] for s in got["born"]], ["git init", "fm init", "its check as the gate",
                                                            "first commit", "fm check"])
        commit = subprocess.check_output(["git", "-C", demo, "log", "-1", "--format=%s%n%an <%ae>%n%cn <%ce>"],
                                         text=True)
        self.assertEqual(commit.splitlines(), ["Born from fm new web", "Fixture <fixture@example.invalid>",
                                               "Fixture <fixture@example.invalid>"])
        p = self.fm("check", cwd=demo, env=self.env(), check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_its_steps_run_with_the_load_gate_off_and_the_rest_of_the_env_kept(self):
        # T-2834: on a loaded host the born fm check waited up to 600 s on wait_for_load; a fresh scaffold's few tests
        # are not a gate competing for the machine
        from sampo import new
        seen = []
        ran = lambda argv, **kw: seen.append((argv, kw.get("env"))) or subprocess.CompletedProcess(argv, 0)  # noqa: E731
        with mock.patch.dict(os.environ, {"FOREMAN_HOST": "load=99,cpus=1", "T2834_KEPT": "1"}), \
                mock.patch("subprocess.run", ran):
            new.born(self.tmp, "web")
        check = [env for argv, env in seen if argv[-1] == "check"]
        self.assertEqual(len(check), 1, seen)
        self.assertEqual(check[0]["FOREMAN_LOAD_GATE"], "0")
        self.assertEqual(check[0]["T2834_KEPT"], "1")

    def test_an_existing_folder_only_gets_the_file(self):
        here = os.path.join(self.tmp, "here")
        os.makedirs(here)
        got = json.loads(self.fm("new", "web", here, "--json", env=self.env(), cwd=self.tmp).stdout)
        self.assertEqual(got["born"], [])
        self.assertFalse(os.path.exists(os.path.join(here, ".git")))


class BuildWhatIsMissing(ForemanTestCase):
    """T-2278: fm new tool NAME (a stdlib script and the test that fails until it works) and fm new skill NAME."""
    def new(self, *a, check=True):
        return self.fm("new", *a, "--json", env={"PATH": os.path.join(PLUGIN, "bin") + os.pathsep + os.environ["PATH"]},
                       cwd=self.tmp, check=check)

    def test_a_tool_lands_with_a_test_that_fails_and_passes_its_check(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(d)
        got = json.loads(self.new("tool", "shout", d).stdout)
        tool, test = os.path.join(d, "tools", "shout.py"), os.path.join(d, "tests", "test_shout.py")
        self.assertEqual(sorted(got["wrote"]), sorted([tool, test]))
        self.assertIn("argparse", read_text(tool))
        self.assertNotIn("__NAME__", read_text(tool) + read_text(test))
        h = subprocess.run([sys.executable, tool, "--help"], capture_output=True, text=True)
        self.assertEqual((h.returncode, "usage:" in h.stdout), (0, True))
        self.assertEqual(subprocess.run([sys.executable, tool], capture_output=True).returncode, 2)  # bad usage
        red = subprocess.run([sys.executable, test], capture_output=True, text=True)
        self.assertNotEqual(red.returncode, 0, "the test fails until the tool does its job")
        ok = self.new("check", tool, "--run", check=False)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

    def test_a_tool_that_ignores_help_fails_its_check(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(d)
        self.new("tool", "shout", d)
        tool = os.path.join(d, "tools", "shout.py")
        with open(tool, "w") as f:
            f.write("# fm new tool\nprint('hi')\n")
        p = self.new("check", tool, "--run", check=False)
        self.assertEqual(p.returncode, 1, p.stdout)

    def test_the_checked_tool_runs_sandboxed_without_our_secrets(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(d)
        self.new("tool", "shout", d)
        tool = os.path.join(d, "tools", "shout.py")
        with open(tool, "w") as f:
            f.write("# fm new tool\nimport argparse, os, sys\n"
                    "if os.environ.get('T2278_SECRET') or os.path.expanduser('~') != os.getcwd():\n    sys.exit(7)\n"
                    "argparse.ArgumentParser(prog='x').parse_args()\n")
        env = {"PATH": os.path.join(PLUGIN, "bin") + os.pathsep + os.environ["PATH"], "T2278_SECRET": "hunter2"}
        p = self.fm("new", "check", tool, "--run", "--json", env=env, cwd=self.tmp, check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_a_half_written_tool_is_undone_whole(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(d)
        with open(os.path.join(d, "tests"), "w") as f:  # a file where the test's folder should be
            f.write("x")
        p = self.new("tool", "foo", d, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(d, "tools", "foo.py")), "nothing of ours is left")

    def test_a_symlinked_folder_and_a_stdlib_name_are_refused(self):
        d, out = os.path.join(self.tmp, "proj"), os.path.join(self.tmp, "outside")
        os.makedirs(d)
        os.makedirs(out)
        os.symlink(out, os.path.join(d, "tools"))
        self.assertNotEqual(self.new("tool", "foo", d, check=False).returncode, 0)
        os.symlink(out, os.path.join(d, ".claude"))
        self.assertNotEqual(self.new("skill", "foo", d, check=False).returncode, 0)
        self.assertEqual(os.listdir(out), [], "nothing written through a link")
        for bad in ("json", "os", "sys"):
            self.assertNotEqual(self.new("tool", bad, self.tmp, check=False).returncode, 0, bad)

    def test_the_hint_says_run_and_the_description_is_quoted(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(d)
        p = self.fm("new", "tool", "shout", d, env={"PATH": os.path.join(PLUGIN, "bin") + os.pathsep + os.environ["PATH"]},
                    cwd=self.tmp)
        self.assertIn("fm new check --run ", p.stdout)
        self.new("skill", "tidy", d)
        text = read_text(os.path.join(d, ".claude", "skills", "tidy", "SKILL.md"))
        self.assertIn('description: "Use whenever ', text)

    def test_a_skill_lands_in_the_listing_format_and_passes_its_check(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(d)
        got = json.loads(self.new("skill", "tidy-logs", d).stdout)
        path = os.path.join(d, ".claude", "skills", "tidy-logs", "SKILL.md")
        self.assertEqual(got["wrote"], [path])
        text = read_text(path)
        desc = json.loads(next(x for x in text.splitlines() if x.startswith("description: "))[len("description: "):])
        self.assertTrue(desc.startswith("Use whenever "))
        self.assertLessEqual(len(desc), 125)
        self.assertEqual(self.new("check", path, check=False).returncode, 0)
        with open(path, "w") as f:
            f.write("---\nname: tidy-logs\ndescription: Tidies logs.\n---\nbody\n")
        self.assertEqual(self.new("check", path, check=False).returncode, 1)

    def test_neither_overwrites_and_a_bad_name_is_refused(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(d)
        for kind in ("tool", "skill"):
            self.new(kind, "demo", d)
            again = self.new(kind, "demo", d, check=False)
            self.assertNotEqual(again.returncode, 0)
            self.assertIn("exists", again.stdout + again.stderr)
        os.unlink(os.path.join(d, "tests", "test_demo.py"))  # half there: the other file is still not overwritten
        with open(os.path.join(d, "tools", "demo.py"), "w") as f:
            f.write("mine\n")
        self.assertNotEqual(self.new("tool", "demo", d, check=False).returncode, 0)
        self.assertEqual(read_text(os.path.join(d, "tools", "demo.py")), "mine\n")
        self.assertFalse(os.path.exists(os.path.join(d, "tests", "test_demo.py")), "nothing written on a refusal")
        for kind, bad in (("tool", "../x"), ("tool", "Bad Name"), ("tool", "a-b"), ("tool", "1x"), ("tool", ""),
                          ("skill", "../x"), ("skill", "A"), ("skill", "a_b"), ("skill", "-x"), ("skill", "x" * 40)):
            with self.subTest(kind=kind, name=bad):
                self.assertNotEqual(self.new(kind, bad, d, check=False).returncode, 0)
        self.assertEqual(sorted(os.listdir(os.path.join(d, "tools"))), ["demo.py"])


class Codemod(ForemanTestCase):
    def setUp(self):
        super().setUp()
        for rel, text in (("a.py", "def old_name():\n    pass\n\n\nold_name()\nnot_old_name_x = 1\n"),
                          ("docs/b.txt", "old_name in the docs\n")):
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        with open(os.path.join(self.repo, "blob.dat"), "wb") as f:
            f.write(b"old_name\0binary")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "files"], check=True)

    def test_rename_previews_a_diff_then_applies_it(self):
        before = read_text(os.path.join(self.repo, "a.py"))
        out = self.fm("codemod", "rename", "old_name", "new_name", cwd=self.repo).stdout
        self.assertIn("-def old_name():", out)
        self.assertIn("+def new_name():", out)
        self.assertIn("3 replacement(s) in 2 file(s): nothing written", out)
        self.assertEqual(read_text(os.path.join(self.repo, "a.py")), before, "a preview writes nothing")
        got = json.loads(self.fm("codemod", "rename", "old_name", "new_name", "--apply", "--json", cwd=self.repo).stdout)
        self.assertEqual((got["replacements"], got["applied"]), (3, True))
        a = read_text(os.path.join(self.repo, "a.py"))
        self.assertIn("new_name()\n", a)
        self.assertIn("not_old_name_x = 1", a, "a whole word only")
        with open(os.path.join(self.repo, "blob.dat"), "rb") as f:
            self.assertEqual(f.read(), b"old_name\0binary", "a binary file is never rewritten")

    def test_sub_takes_a_regex_and_paths_narrow_it(self):
        self.fm("codemod", "sub", r"old_(\w+)", r"new_\1", "a.py", "--apply", cwd=self.repo)
        self.assertIn("not_new_name_x", read_text(os.path.join(self.repo, "a.py")))
        self.assertEqual(read_text(os.path.join(self.repo, "docs", "b.txt")), "old_name in the docs\n")
        for bad in (["sub", "(", "x"], ["rename", "a.b", "c"], ["rename", "x"]):
            p = self.fm("codemod", *bad, cwd=self.repo, check=False)
            self.assertNotEqual(p.returncode, 0, bad)

    def _py(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)) or self.repo, exist_ok=True)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", rel], check=True)

    def test_codemod_rename_is_symbol_aware_for_python(self):  # T-5625: def, import, calls and attributes; not text
        self._py("m.py", "from lib import old_name as alias_x\n"
                         "def old_name(x):\n"
                         "    return x\n"
                         "s = 'old_name in a string'  # old_name in a comment\n"
                         "old_name(1)\n"
                         "obj.old_name(2)\n"
                         "old_name_more = 3\n"
                         "def other(old_name=4):\n"
                         "    return old_name\n")
        self.fm("codemod", "rename", "old_name", "new_name", "--apply", cwd=self.repo)
        got = read_text(os.path.join(self.repo, "m.py"))
        self.assertIn("def new_name(x):", got)
        self.assertIn("new_name(1)", got)
        self.assertIn("obj.new_name(2)", got)
        self.assertIn("'old_name in a string'", got, "a string is never renamed")
        self.assertIn("# old_name in a comment", got, "a comment is never renamed")
        self.assertIn("old_name_more = 3", got, "a longer identifier is not renamed")
        self.assertIn("from lib import new_name as alias_x", got, "the import is renamed")

    def test_codemod_rename_leaves_a_file_that_binds_the_name_by_import_or_global_alone(self):  # T-6814 review: edge HIGH
        # an `import old_name` binds the name too, and a `global old_name` names it with no position: renaming the
        # uses alone would leave a dangling name, so the file is refused (named) and kept as it was
        self._py("imp.py", "import old_name\nold_name.run()\n")
        self._py("glo.py", "old_name = 1\ndef f():\n    global old_name\n    old_name = 2\n")
        self._py("asx.py", "import json as old_name\nold_name.dumps(1)\n")
        before = {r: read_text(os.path.join(self.repo, r)) for r in ("imp.py", "glo.py")}
        p = self.fm("codemod", "rename", "old_name", "new_name", "--apply", cwd=self.repo, check=False)
        self.assertEqual({r: read_text(os.path.join(self.repo, r)) for r in before}, before)
        self.assertIn("imp.py", p.stdout + p.stderr, "a refused file is named, not silently skipped")
        self.assertIn("glo.py", p.stdout + p.stderr)
        self.assertIn("json as new_name", read_text(os.path.join(self.repo, "asx.py")),
                      "an import alias is a binding the rename can place, so it is renamed")

    def test_codemod_rename_places_an_except_as_name(self):  # T-6814 review: edge HIGH
        self._py("exc.py", "try:\n    pass\nexcept ValueError as old_name:\n    print(old_name)\n")
        self.fm("codemod", "rename", "old_name", "new_name", "--apply", cwd=self.repo)
        got = read_text(os.path.join(self.repo, "exc.py"))
        self.assertIn("except ValueError as new_name:", got)
        self.assertIn("print(new_name)", got)

    def test_codemod_rename_says_nothing_to_change_when_no_name_matches(self):  # T-6814 review: edge LOW
        out = self.fm("codemod", "rename", "no_such_name", "other_name", cwd=self.repo).stdout
        self.assertIn("0 replacement(s) in 0 file(s): nothing to change", out)
        self.assertNotIn("--apply writes them", out, "there is nothing for --apply to write")

    def test_codemod_rename_restores_every_file_when_the_check_is_red(self):  # T-5625
        self._py("a.py", "def old_name():\n    pass\n")
        self._py("b.py", "from a import old_name\nold_name()\n")
        before = {r: read_text(os.path.join(self.repo, r)) for r in ("a.py", "b.py")}
        p = self.fm("codemod", "rename", "old_name", "new_name", "--apply", "--check",
                    f"{sys.executable} -c 'import sys; sys.exit(1)'", cwd=self.repo, check=False)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("restored", p.stdout + p.stderr)
        self.assertEqual({r: read_text(os.path.join(self.repo, r)) for r in before}, before,
                         "a red check leaves every file as it was")

    def test_codemod_rename_keeps_the_files_when_the_check_is_green(self):  # T-5625
        self._py("a.py", "def old_name():\n    pass\n")
        p = self.fm("codemod", "rename", "old_name", "new_name", "--apply", "--check",
                    f"{sys.executable} -c 'pass'", cwd=self.repo, check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("def new_name():", read_text(os.path.join(self.repo, "a.py")))

    def test_codemod_preview_caps_the_diff_at_forty_lines_and_counts_files(self):  # T-5625
        for i in range(30):
            self._py(f"f{i:02d}.py", "old_name()\n" * 6)
        out = self.fm("codemod", "rename", "old_name", "new_name", cwd=self.repo).stdout.splitlines()
        body, summary = out[:-1], out[-1]
        self.assertLessEqual(len(body), 41, "40 diff lines in all, and one line saying how many were left out")
        self.assertIn("more diff line", body[-1])
        self.assertIn("32 file(s)", summary, "the 30 files and the two setUp files")


class Dev(ForemanTestCase):
    def test_once_runs_the_affected_check_and_returns_its_code(self):
        self.fm("init")
        want = self.fm("check", "--affected", check=False).returncode
        self.assertEqual(self.fm("dev", "--once", check=False).returncode, want)


class RenameBindings(unittest.TestCase):  # T-6814 review: edge MEDIUM: a name a match, a type parameter or a mapping rest binds is refused
    def setUp(self):
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
        from sampo import smithmod  # noqa: E402
        self.sm = smithmod

    def test_a_match_capture_star_or_mapping_rest_named_old_is_refused_not_half_renamed(self):
        if sys.version_info < (3, 10):
            self.skipTest("match statements need Python 3.10")
        for src in ("def f(cmd):\n    match cmd:\n        case old_name:\n            return old_name\n",
                    "def f(cmd):\n    match cmd:\n        case [*old_name]:\n            return old_name\n",
                    "def f(d):\n    match d:\n        case {'k': 1, **old_name}:\n            return old_name\n"):
            self.assertIsNone(self.sm.rename_python(src, "old_name", "new_name"), src)

    def test_a_type_parameter_named_old_is_refused_not_half_renamed(self):
        if sys.version_info < (3, 12):
            self.skipTest("type parameter syntax needs Python 3.12")
        for src in ("def f[old_name](x):\n    return x\n", "class K[old_name]:\n    pass\n",
                    "type T[old_name] = list[old_name]\n"):
            self.assertIsNone(self.sm.rename_python(src, "old_name", "new_name"), src)


class CheckTimeout(unittest.TestCase):  # T-6814 review: adversary HIGH: a timed-out codemod check leaves no process of its own
    def test_a_check_that_times_out_takes_the_processes_it_started_with_it(self):
        if not os.path.isdir("/proc"):
            self.skipTest("reads the process state from /proc")
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
        from sampo import smithmod  # noqa: E402
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        pidfile = os.path.join(d, "pid")
        cmd = f"sh -c 'sleep 300 & echo $! > {pidfile}; sleep 300'"
        with mock.patch.object(smithmod, "CHECK_TIMEOUT", 2):
            code, _ = smithmod._run_check(cmd, d)
        self.assertNotEqual(code, 0, "a check that times out is red")
        with open(pidfile) as f:
            pid = int(f.read().strip())
        state = "running"
        for _ in range(50):  # the child is signalled, then reaped by its parent or init: a zombie counts as gone
            try:
                with open(f"/proc/{pid}/stat") as f:
                    state = f.read().rsplit(")", 1)[1].split()[0]
            except OSError:
                state = "gone"
            if state in ("Z", "gone"):
                break
            time.sleep(0.1)
        self.assertIn(state, ("Z", "gone"), "the grandchild sleep is killed with the check, not left running")
