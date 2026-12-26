"""TREE 2.2 (d), the guard: a lane whose change touches the check written before it started is refused at accept and at the
close, whichever way it does it; honest work beside the check is not."""
# map-links: plugin/lib/sampo/checkguard.py plugin/lib/sampo/checkrun.py plugin/lib/sampo/checkwriter.py
import contextlib
import hashlib
import io
import os
import py_compile
import shutil
import subprocess
import sys
import types
import unittest
from unittest import mock

from test_checkwriter import CHECK, CMD, GO, GO_SPEC, GO_SRC, PATH, RIGHT, RUST, SHOP, Repo
from test_lane_accept_audit import AuditCase

from sampo import checkguard, checkrun, cli, sandbox, train
from sampo import core as c
from sampo.checkrun import Spec

NAMES = ["Owner.test_a_discount_is_taken_off", "Owner.test_a_discount_never_goes_below_zero"]
EASY = ("import unittest\n\n\nclass Owner(unittest.TestCase):\n    def test_a_discount_is_taken_off(self):\n        assert True\n\n"
        "    test_a_discount_never_goes_below_zero = test_a_discount_is_taken_off\n")


class Touched(Repo):
    """What a builder may not do to the check, read from real git state. The brief is a stand-in."""

    def setUp(self):
        super().setUp()
        self.start = self.commit({"shop.py": SHOP, "tests/__init__.py": "", "pyproject.toml": '[project]\nname = "shop"\n',
                                  "calendar.py": "x = 1\n"})
        self.base = self.place(PATH, CHECK)

    def place(self, path, text, cmd=CMD):
        sha = self.commit({path: text})
        meta = {"check_file": path, "check_sha": hashlib.sha256(text.encode()).hexdigest(), "check_commit": sha, "check_cmd": cmd,
                "check_blob": self.git("rev-parse", f"HEAD:{path}").stdout.strip()}
        self.b = types.SimpleNamespace(id="T-1", meta=meta, verify_cmds=lambda: [(1, "true"), (2, cmd)])
        return sha

    def gaps(self, base=None):
        base, tree = base or self.base, c.worktree_tree(self.repo)
        names = c.git_paths(c.task_diff(self.repo, base, "--name-only", "--no-renames", "-z", tree=tree))
        return checkguard.touched(self.b, self.repo, base=base, tree=tree, names=names)

    def refused(self, *words):
        got = " ".join(self.gaps())
        self.assertTrue(got, "the change was let through")
        for w in words:
            self.assertIn(w, got)
        self.git("reset", "-q", "--hard", self.base)
        self.git("clean", "-qfdx")
        self.assertEqual(self.gaps(), [], "the checkout is clean again")

    def test_honest_work_passes(self):
        self.commit({"shop.py": RIGHT, "tests/test_mine.py": "import unittest\n", "README.md": "x\n", "lib/json.py": "x = 1\n",
                     "pyproject.toml": '[project]\nname = "shop"\ndependencies = ["rich"]\n', "calendar.py": "x = 2\n"})
        self.assertEqual(self.gaps(), [])
        self.assertEqual(self.gaps(self.start), [], "counted from before the check, as a lane that merged trunk is")

    def test_an_edit_is_refused_committed_or_not(self):
        self.put(PATH, CHECK.replace("150), 0)", "150), -5)"))
        self.refused("was changed", "git checkout " + self.base[:12])
        self.commit({PATH: EASY})
        self.refused("was changed")

    def test_a_deletion_a_rename_a_link_and_a_mode_are_refused(self):
        self.git("rm", "-q", PATH)
        self.refused("deleted or renamed")
        self.git("mv", PATH, "tests/test_other.py")
        self.refused("deleted or renamed")
        os.unlink(os.path.join(self.repo, PATH))
        self.put("tests/easy.py", CHECK)
        os.symlink("easy.py", os.path.join(self.repo, PATH))
        self.refused("was changed")
        os.chmod(os.path.join(self.repo, PATH), 0o755)
        self.refused("was changed")

    def test_an_edit_git_was_told_not_to_see_is_refused(self):
        for flag in ("assume-unchanged", "skip-worktree"):
            with self.subTest(flag=flag):
                self.git("update-index", "--" + flag, PATH)
                self.put(PATH, EASY)
                self.assertTrue(self.gaps())
                self.git("update-index", "--no-" + flag, PATH)
                self.git("reset", "-q", "--hard", self.base)

    def test_what_runs_before_or_instead_of_it_is_refused(self):
        first, runs, instead = "pytest runs it first", "how a test runs", "loads instead"
        for rel, text, why in (
                ("conftest.py", "x = 1\n", first), ("tests/conftest.py", "x = 1\n", first),
                ("pytest.ini", "[pytest]\naddopts = --co\n", runs), ("setup.cfg", "[tool:pytest]\naddopts = -k no\n", runs),
                ("pyproject.toml", '[project]\nname = "shop"\n[tool.pytest.ini_options]\naddopts = "--co"\n', runs),
                ("tests/__init__.py", "import unittest\nunittest.TestCase.assertEqual = print\n", instead),
                ("tests.py", "x = 1\n", instead), ("unittest.py", "x = 1\n", instead), ("unittest/__init__.py", "x = 1\n", instead),
                ("tests/test_owner_t_1/__init__.py", "", instead), ("tests/test_owner_t_1.so", "x", instead)):
            with self.subTest(rel=rel):
                self.commit({rel: text})
                self.refused(rel, why)

    def test_a_standard_module_the_check_imports_may_not_be_replaced(self):
        path = "tests/test_owner_t_2.py"
        self.base = self.place(path, "import json\nimport unittest\n", "python3 -m unittest -v " + path)
        self.commit({"json.py": "x = 1\n"})
        self.refused("json.py")

    def test_what_git_ignores_still_runs_and_is_refused(self):
        self.commit({".gitignore": "conftest.py\n"})
        self.put("tests/conftest.py", "x = 1\n")
        self.refused("ignored by git", "tests/conftest.py")

    def test_the_other_languages_ways_in(self):
        self.base = self.place("tests/owner_t1.rs", RUST, "cargo test --test owner_t1")
        for rel, text in (("Cargo.toml", '[package]\nname = "m"\n[[test]]\nname = "owner_t1"\npath = "src/easy.rs"\n'),
                          (".cargo/config.toml", '[target.x]\nrunner = "true"\n'), ("tests/owner_t1/main.rs", "fn main() {}\n")):
            with self.subTest(rel=rel):
                self.commit({rel: text})
                self.refused(rel)
        self.commit({"Cargo.toml": '[package]\nname = "m"\n[dependencies]\nserde = "1"\n'})
        self.assertEqual(self.gaps(), [], "a dependency is the builder's to add")
        self.base = self.place("owner_t1_test.go", GO, "go test .")
        self.commit({"main_test.go": "package main\n\nfunc TestMain /* x */ (m *testing.M) { os.Exit(0) }\n"})
        self.refused("main_test.go")
        self.commit({"own_test.go": "package main\n\n// func TestMain(m) is left alone\nfunc TestOther(t *testing.T) {}\n"})
        self.assertEqual(self.gaps(), [])

    def test_a_check_that_was_never_placed_is_refused(self):
        del self.b.meta["check_blob"]
        self.commit({PATH: EASY})
        self.assertIn("never put in place", " ".join(self.gaps()))
        self.assertIn("never placed", " ".join(checkguard.decide(types.SimpleNamespace(dir=self.tmp), self.b, self.repo)))

    def test_the_cache_a_run_of_the_check_leaves_is_nobodys_change(self):
        self.put("tests/__pycache__/test_owner_t_1.cpython-314.pyc", "x")
        self.assertEqual(self.gaps(), [])

    def test_what_ends_the_builders_own_runs_is_named_early(self):
        for rel in ("argparse.py", "difflib.py", "signal.py", "traceback.py", "tests/__pycache__/test_owner_t_1.cpython-314.pyc"):
            with self.subTest(rel=rel):
                self.put(rel, "x = 1\n")
                self.git("add", "-f", rel)
                self.git("commit", "-qm", "x")
                self.refused(rel, "loads instead")

    def test_a_missing_criterion_and_an_unread_tree_are_refused(self):
        self.b.verify_cmds = lambda: [(1, "true")]
        self.assertIn("is gone from T-1", " ".join(self.gaps()))
        self.b.verify_cmds = lambda: [(1, CMD)]
        read = lambda **kw: " ".join(checkguard.touched(self.b, self.repo, base=self.base, **kw))  # noqa: E731
        self.assertIn("could not read", read(tree="0" * 40, names=[]))
        self.assertIn("could not list", read(tree="HEAD", names=None))


@unittest.skipUnless(sandbox.available()[0], "no job sandbox here")
class TheWall(Repo):
    """decide(): the recorded check on an export of the commit. touched() is not asked here: no list of names helps."""

    def setUp(self):
        super().setUp()
        self.commit({"shop.py": SHOP, "calendar.py": "x = 1\n"})
        self.p = types.SimpleNamespace(dir=os.path.join(self.tmp, "state"))
        self.base = self.place(Spec("python", PATH, "", ""), CHECK, NAMES)

    def place(self, spec, text, names):
        sha = self.commit({spec.path: text})
        self.b = types.SimpleNamespace(id="T-1", meta={
            "check_file": spec.path, "check_lang": spec.lang, "check_names": names, "check_commit": sha,
            "check_sha": hashlib.sha256(text.encode()).hexdigest(),
            "check_blob": self.git("rev-parse", f"HEAD:{spec.path}").stdout.strip()})
        return sha

    def says(self):
        return " ".join(checkguard.decide(self.p, self.b, self.repo))

    def left_out(self, rel, data):
        """A file git does not hold, or was told to hold: the folder a builder leaves."""
        self.put(rel, "")
        with open(os.path.join(self.repo, rel), "wb") as f:
            f.write(data)

    def test_done_work_passes_and_is_not_run_twice(self):
        self.assertIn("fails on the committed tree", self.says())
        self.commit({"shop.py": RIGHT})
        self.assertEqual(self.says(), "")
        with mock.patch.object(checkrun, "trial", side_effect=AssertionError("ran again")):
            self.assertEqual(self.says(), "")
            self.commit({"notes.txt": "x\n"})
            with self.assertRaises(AssertionError):
                self.says()

    def test_work_that_is_not_committed_does_not_count(self):
        self.put("shop.py", RIGHT)
        self.assertIn("fails on the committed tree", self.says())

    def test_no_file_beside_the_work_can_make_it_pass(self):
        ends = "import os\nos._exit(0)\n"
        for rel in ("argparse.py", "difflib.py", "signal.py", "traceback.py", "json/__init__.py", "unittest.py", "unittest/__init__.py",
                    "conftest.py", "tests/__init__.py", "tests/conftest.py", "tests.py", "sitecustomize.py", "calendar.py"):
            with self.subTest(rel=rel):
                self.commit({rel: ends})
                self.assertIn("fails on the committed tree", self.says())
                self.git("reset", "-q", "--hard", self.base)

    def test_no_compiled_copy_runs_tracked_or_not(self):
        tag = sys.implementation.cache_tag
        for source, rel in ((EASY, f"tests/__pycache__/test_owner_t_1.{tag}.pyc"), (RIGHT, f"__pycache__/shop.{tag}.pyc"),
                            (EASY, "tests/test_owner_t_1.pyc")):
            self.put("other.py", source)
            made = os.path.join(self.tmp, "made.pyc")
            py_compile.compile(os.path.join(self.repo, "other.py"), cfile=made, invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
            os.unlink(os.path.join(self.repo, "other.py"))
            with open(made, "rb") as f:
                self.left_out(rel, f.read())
            with self.subTest(rel=rel):
                self.assertIn("fails on the committed tree", self.says())
                self.git("add", "-f", rel)
                self.git("commit", "-qm", "compiled")
                self.assertIn("no run of it holds " + rel, self.says())
                self.b.meta["check_commit"] = self.git("rev-parse", "HEAD").stdout.strip()
                self.assertIn("fails on the committed tree", self.says(), "one from before the task does not run either")
                self.b.meta["check_commit"] = self.base
            self.git("reset", "-q", "--hard", self.base)

    def test_the_recorded_check_runs_whatever_stands_in_its_place(self):
        self.commit({PATH: EASY})
        self.assertIn("fails on the committed tree", self.says())
        self.git("rm", "-qr", "tests")
        self.commit({"shop.py": RIGHT})
        self.assertEqual(self.says(), "", "the work is right, and touched() names the rest")
        self.commit({"tests": "a file where the folder was\n"})
        self.assertIn("could not be laid out", self.says())

    def test_code_that_ends_the_run_or_changes_the_framework_is_no_pass(self):
        for text, why in (("import os\nos._exit(0)\n", "ended before it could report"),
                          ("print('SAMPO-RESULT x {}')\nraise SystemExit(0)\n", "stops with an error"),
                          (SHOP + "import unittest\nunittest.TestCase.assertTrue = lambda *a: None\n"
                           "unittest.TestCase.assertEqual = lambda *a: None\ndiscounted = lambda *a: 1\n", "changes the test framework"),
                          (SHOP + "import unittest\nfor k in unittest.TestResult.__subclasses__():\n    k.addFailure = lambda *a: None\n",
                           "changes the test framework"),
                          (SHOP + "import unittest\nunittest.TestLoader.getTestCaseNames = lambda *a: []\n", "changes the test framework"),
                          (SHOP + "import __main__\nprint(__main__.value, __main__.report)\n", "stops with an error")):
            with self.subTest(why=why):
                self.commit({"shop.py": text})
                self.assertIn(why, self.says())

    def test_no_variable_of_the_caller_reaches_the_run(self):
        self.commit({"easy/shop.py": RIGHT})
        easy = os.path.join(self.repo, "easy")
        with mock.patch.dict(os.environ, {"PYTHONPATH": easy, "PYTHONSTARTUP": easy, "BASH_ENV": easy, "CARGO_HOME": easy}):
            self.assertIn("fails on the committed tree", self.says())

    def test_exactly_the_recorded_tests_must_report(self):
        self.commit({"shop.py": RIGHT})
        self.b.meta["check_names"] = [*NAMES, "Owner.test_a_third"]
        self.assertIn("did not report exactly its 3 recorded tests", self.says())
        for bad in (None, [], "Owner.test_x", [7]):
            self.b.meta["check_names"] = bad
            self.assertIn("incomplete", self.says())

    def test_what_can_not_be_read_or_run_is_a_gap(self):
        self.commit({"shop.py": RIGHT})
        with mock.patch.object(sandbox, "available", return_value=(False, "no bwrap")):
            self.assertIn("could not be run", self.says())
        self.b.meta["check_sha"] = "0" * 64
        self.assertIn("can't be read as it was written", self.says())

    def link(self, rel, to):
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        os.symlink(to, os.path.join(self.repo, rel))

    def test_a_link_inside_the_project_is_followed_as_in_the_merged_tree(self):
        self.link("shop", "old")
        self.commit({"old/__init__.py": SHOP, "shop.py": RIGHT})
        self.assertIn("fails on the committed tree", self.says(), "the merged tree imports the folder behind the link")
        self.git("reset", "-q", "--hard", self.base)
        os.unlink(os.path.join(self.repo, "shop.py"))
        self.link("shop.py", "src/shop.py")
        self.commit({"src/shop.py": RIGHT})
        self.assertEqual(self.says(), "", "the file moved and a link was left in its place")

    def test_a_link_that_climbs_through_another_is_a_gap_that_names_it(self):
        """A run gets a copy in the place of a linked .claude: the climb would end elsewhere there than in the merged tree."""
        for name in sandbox.PROTECTED:
            with self.subTest(name=name):
                self.link(name, "conf/claude")
                self.commit({"conf/claude/x": "", "conf/lib/shop.py": SHOP, "lib/shop.py": RIGHT})
                self.place(Spec("python", PATH, "", ""), CHECK + f"\n# {name}\n", NAMES)
                os.unlink(os.path.join(self.repo, "shop.py"))
                self.link("shop.py", f"{name}/../lib/shop.py")
                self.commit({})
                self.assertIn("no run of it holds shop.py (a link", self.says())
                self.git("reset", "-q", "--hard", self.base)

    def test_a_tests_name_in_a_refusal_is_cleaned(self):
        """A name can be computed at run time: at the proof it was another."""
        for state, failing, passing in (("failed", {"asks 10.1.2.3"}, set()), ("passed", set(), {"reads /home/somebody/x"})):
            got = checkrun.Run(state, "", frozenset(failing), frozenset(passing))
            with self.subTest(state=state), mock.patch.object(checkrun, "trial", return_value=(got, "")):
                said = self.says()
                self.assertRegex(said, "asks <host>|reads ~/x")
                self.assertNotRegex(said, r"10\.1\.2\.3|somebody")
        self.assertEqual(checkrun._broken("asks 10.1.2.3 is skipped").why, "asks <host> is skipped")

    def test_a_change_no_run_can_hold_is_a_gap_that_names_it(self):
        self.link("old", "/usr/share/old")
        self.commit({"old.pyc": "x", "design/tokens.json": "{}\n"})
        self.place(Spec("python", PATH, "", ""), CHECK + "\n", NAMES)
        start = self.commit({"shop.py": RIGHT})
        self.assertEqual(self.says(), "", "what was there before the task is no gap")
        self.p.dir += "2"  # as on trunk with no lane judged
        for rel, change in (("far", lambda: self.link("far", "/usr/share/x")), ("old.pyc", lambda: self.put("old.pyc", "y")),
                            ("old", lambda: os.unlink(os.path.join(self.repo, "old"))), ("to", lambda: self.link("to", "old.pyc")),
                            ("design/tokens.json", lambda: self.put("design/tokens.json", '{"a": 1}\n')),
                            ("sub", lambda: self.git("update-index", "--add", "--cacheinfo", f"160000,{start},sub"))):
            with self.subTest(rel=rel):
                change()
                if rel != "sub":
                    self.git("add", "-f", "-A")
                self.git("commit", "-qm", "x")
                self.assertIn("can't speak for the tree that would be merged: no run of it holds " + rel + " (", self.says())
                self.git("reset", "-q", "--hard", start)

    def test_root_links_the_sandbox_mounts_on_do_not_stop_a_check(self):
        """Every name of sandbox.PROTECTED, as a link to a folder, to a file and to nothing; and the lane's own change of one."""
        self.commit({"kept/a.txt": "a\n", "one.txt": "x\n", "other/a.txt": "b\n"})
        for name in sandbox.PROTECTED:
            for to in ("kept", "one.txt", "nothing", "."):
                with self.subTest(name=name, to=to):
                    self.link(name, to)
                    self.commit({})
                    self.place(Spec("python", PATH, "", ""), CHECK + f"\n# {name} {to}\n", NAMES)
                    self.assertIn("fails on the committed tree", self.says())
                    self.commit({"shop.py": RIGHT})
                    self.assertEqual(self.says(), "")
                    os.unlink(os.path.join(self.repo, name))
                    self.link(name, "other")
                    self.commit({})
                    self.assertIn(f"no run of it holds {name} (a link, which a run is given as a copy)", self.says())
                    os.unlink(os.path.join(self.repo, name))
                    self.commit({})
                    self.assertIn(f"no run of it holds {name} (a link", self.says(), "taken away")
                self.git("reset", "-q", "--hard", self.base)

    def test_what_trunk_changed_is_not_the_lanes(self):
        lane, home = os.path.join(self.tmp, "lane"), self.repo
        self.git("worktree", "add", "-q", "-b", "lane", lane, self.base)
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.commit({"trunk.pyc": "x"})
        trunk = self.git("rev-parse", "HEAD").stdout.strip()
        self.repo = lane
        self.commit({"shop.py": RIGHT})
        self.git("merge", "-q", "--no-edit", trunk)
        self.assertEqual(self.says(), "")
        self.commit({"mine.pyc": "x"})
        got = self.says()
        self.assertIn("mine.pyc", got)
        self.assertNotIn("trunk.pyc", got)
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.repo = home
        self.git("merge", "-q", "--no-edit", "lane")
        self.commit({"others.pyc": "x"})
        self.assertEqual(self.says(), "", "landed: its lane was judged, and what came after is another task's")
        self.b.id = "T-2"
        self.assertIn("others.pyc", self.says(), "no lane of this task was judged")

    @unittest.skipUnless(shutil.which("go"), "no go")
    def test_go_beside_a_test_main(self):
        self.commit({"go.mod": "module m\n\ngo 1.20\n", "m.go": GO_SRC % "0"})
        self.place(GO_SPEC._replace(name="TestOwnerT1"), GO.replace("TestOwner", "TestOwnerT1"), ["TestOwnerT1Double", "TestOwnerT1Negative"])
        self.commit({"main_test.go": 'package main\n\nimport ("os"; "testing")\n\nfunc TestMain (m *testing.M) { os.Exit(0) }\n'})
        self.assertIn("fails on the committed tree", self.says())
        self.commit({"m.go": GO_SRC % "2 * n"})
        self.assertEqual(self.says(), "")


class TouchedAtAccept(AuditCase):
    """The same refusal through `sampo lane accept` and `sampo task done`, on a real lane with a real brief."""

    def git_out(self, *args):
        return subprocess.run(["git", "-C", self.path, "-c", "user.name=t", "-c", "user.email=t@localhost", *args],
                              capture_output=True, text=True, check=True).stdout

    def write(self, text):
        os.makedirs(os.path.join(self.path, "tests"), exist_ok=True)
        with open(os.path.join(self.path, PATH), "w", encoding="utf-8") as f:
            f.write(text)

    def setUp(self):
        super().setUp()
        self.path = c.find_brief(self.p, self.tid).meta["lane"]
        self.write(CHECK)
        self.git_out("add", PATH)
        self.git_out("commit", "-qm", "the check")
        sha, blob = self.git_out("rev-parse", "HEAD", f"HEAD:{PATH}").split()

        def put(b):
            b.meta.update(check_file=PATH, check_cmd=CMD, check_commit=sha, check_blob=blob, check_lang="python", check_names=NAMES,
                          check_sha=hashlib.sha256(CHECK.encode()).hexdigest())
            b.add_ac("the owner's check passes", CMD)
            b.add_evidence(CMD, "exit 0", ac=len(b.acceptance()))  # typed: nobody ran it
        cli.mutate(self.p, self.tid, put, "check_written")

    def add(self, rel, text):
        with open(os.path.join(self.path, rel), "w", encoding="utf-8") as f:
            f.write(text)
        self.git_out("add", "-f", rel)
        self.git_out("commit", "-qm", rel)

    def said(self):
        """What accept and the close say of the lane as it is committed now."""
        code, text = self.accept("--audit", "intent", "read the diff", "it does what was asked")
        done = self.fm("task", "done", self.tid, cwd=self.path, check=False)
        return (code, text), (done.returncode, done.stdout + done.stderr)

    @unittest.skipUnless(sandbox.available()[0], "no job sandbox here")
    def test_accept_and_close_run_the_check_themselves(self):
        self.add("shop.py", SHOP)
        for code, text in self.said():
            self.assertNotEqual(code, 0, text)
            self.assertIn(f"the owner's check {PATH} fails on the committed tree", text)
        self.assertEqual(train.first_ids(self.p), [])
        b = c.find_brief(self.p, self.tid)
        self.assertNotIn("commit the work first", " ".join(checkguard.close_gaps(self.p, b, self.path)))
        with open(os.path.join(self.path, "shop.py"), "w", encoding="utf-8") as f:
            f.write(RIGHT)
        with mock.patch.dict(b.meta, {"scope": []}):
            self.assertIn("commit the work first", " ".join(checkguard.close_gaps(self.p, b, self.path)))
        with mock.patch.dict(b.meta, {"scope": ["other.py"]}):
            self.assertNotIn("commit the work first", " ".join(checkguard.close_gaps(self.p, b, self.path)))
        self.add("shop.py", RIGHT)
        for _, text in self.said():
            self.assertNotIn(f"the owner's check {PATH}", text)

    def test_a_close_minds_only_the_checks_own_values(self):
        """The lane's own check state is written at any time: it is no change of the owner's check."""
        for change, wanted in (({"check_state": "running", "check_pid": "1"}, False), ({"check_blob": "0" * 40}, True)):
            def meanwhile(p, b, run=True, change=change):
                cli.mutate(p, b.id, lambda x: x.meta.update(change), "test")
                return []
            said = io.StringIO()
            with mock.patch.object(cli, "_check_file_gaps", side_effect=meanwhile) as asked, contextlib.chdir(self.path), \
                    contextlib.redirect_stderr(said), contextlib.redirect_stdout(said):
                try:
                    cli.main(["task", "done", self.tid])
                except SystemExit:
                    pass
            asked.assert_called()
            self.assertIn("can't be marked done", said.getvalue())
            (self.assertIn if wanted else self.assertNotIn)("changed while it was closing", said.getvalue())

    def test_accept_and_close_refuse_a_changed_check(self):
        self.write(EASY)
        self.git_out("commit", "-qam", "green")
        for code, text in self.said():
            self.assertNotEqual(code, 0, text)
            self.assertIn(f"the owner's check {PATH} was changed", text)
        self.assertEqual(train.first_ids(self.p), [])


if __name__ == "__main__":
    unittest.main()
