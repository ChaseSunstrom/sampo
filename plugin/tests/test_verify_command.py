"""T-7425: a `python3 -m unittest` verify that names no test (a module with no test file, a module with no test under the
name given, or a -k that matches nothing) is flagged by lint_verify and at a builder's return, is kept on the brief as
verify_gaps, makes its evidence inconclusive (never green), and is said to the resumed builder."""
import json
import os
import unittest

from helpers import ForemanTestCase, readable_lane

from sampo import core as c
from sampo import hooks
from sampo import serve as sserve

AGENT = "a1b2c3d4e5f6"
ALPHA = "import unittest\n\n\nclass Alpha(unittest.TestCase):\n    def test_one(self):\n        pass\n"


def write_alpha(root):
    d = os.path.join(root, "plugin", "tests")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "test_alpha.py"), "w", encoding="utf-8") as f:
        f.write(ALPHA)


class VerifyCommandGaps(ForemanTestCase):
    def setUp(self):
        super().setUp()
        write_alpha(self.repo)  # the repo has the module, so the task's own verify lints clean

    def task(self, verify):
        tid = json.loads(self.fm("task", "new", "Check it", "--type", "FIX", "--tier", "S", "--ac",
                                 f"works :: {verify}", "--step", "do it", "--json").stdout)["id"]
        return c.find_brief(c.find_project(self.repo), tid)

    def test_T7425_a_module_and_a_matching_k_are_clean(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        self.assertEqual(c.unittest_misses("python3 -m unittest plugin.tests.test_alpha -k one", root), [])
        self.assertEqual(c.unittest_misses("python3 -m unittest plugin.tests.test_alpha -k one 2>&1 | grep -qx OK", root),
                         [], "the redirect's 2 is not a module")
        self.assertEqual(c.unittest_misses("python3 -m unittest discover -k one", root), [], "discovery names no module")
        self.assertEqual(c.unittest_misses("python3 -m unittest plugin.tests.test_alpha.Alpha.test_one", root), [])

    def test_T7425_attached_k_and_discovery_with_no_match_are_flagged(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        for cmd in ("python3 -m unittest plugin.tests.test_alpha -kzzz", "python3 -m unittest plugin.tests.test_alpha -k=zzz",
                    "python3 -m unittest discover -k zzz", "python3 -m unittest discover -kzzz"):
            self.assertTrue(c.unittest_misses(cmd, root), cmd)
        self.assertEqual(c.unittest_misses("python3 -m unittest plugin.tests.test_alpha -k=one", root), [])

    def test_T7425_every_spelling_of_a_unittest_run_is_checked(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        for cmd in ("python3 -B -m unittest plugin.tests.test_alpha -k zzz", "python3 -munittest plugin.tests.test_alpha -k zzz",
                    "python3 -W ignore -m unittest plugin.tests.test_alpha -k zzz",
                    "$PYTHON -m unittest plugin.tests.test_alpha -k zzz", "${PYTHON:-python3} -m unittest discover -k zzz"):
            self.assertTrue(c.unittest_misses(cmd, root), cmd)
        self.assertEqual(c.unittest_misses("mypython3 -m unittest plugin.tests.test_alpha -k zzz", root), [],
                         "a word that only ends in python is no interpreter")

    def test_T7425_a_fifo_or_device_named_like_a_test_is_no_test_and_never_blocks(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        d = os.path.join(root, "plugin", "tests")
        os.mkfifo(os.path.join(d, "test_fifo.py"))  # an open would block for ever: it holds no test, so it is not opened
        os.symlink("/dev/zero", os.path.join(d, "test_zero.py"))  # a read would never end
        got = c.unittest_misses("python3 -m unittest discover -k zzz", root)
        self.assertEqual(len(got), 1, "only the -k miss: the alpha module is still found")

    def test_T7425_a_second_unittest_run_is_checked_and_a_non_utf8_test_file_is_no_test(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        got = c.unittest_misses("python3 -m unittest plugin.tests.test_alpha -k one && python3 -m unittest plugin.tests.test_alpha -k zzz", root)
        self.assertEqual(len(got), 1)
        with open(os.path.join(root, "plugin", "tests", "test_alpha.py"), "wb") as f:
            f.write(b"# \xff\nclass Alpha(object):\n    def test_one(self): pass\n")
        self.assertEqual(len(c.unittest_misses("python3 -m unittest plugin.tests.test_alpha -k one", root)), 2,
                         "no test holds, so the module and the -k both miss")

    def test_T7425_a_missing_module_is_flagged(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        got = c.unittest_misses("python3 -m unittest plugin.tests.test_gone -k one", root)
        self.assertEqual(len(got), 1)
        self.assertIn("names no test file", got[0])

    def test_T7425_a_k_that_matches_no_test_is_flagged(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        got = c.unittest_misses("python3 -m unittest plugin.tests.test_alpha -k zzz", root)
        self.assertEqual(len(got), 1)
        self.assertIn("matches -k zzz", got[0])

    def test_T7425_a_dotted_name_that_holds_no_test_is_flagged(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        got = c.unittest_misses("python3 -m unittest plugin.tests.test_alpha.Alpha.test_nope", root)
        self.assertEqual(len(got), 1)
        self.assertIn("holds no test under Alpha.test_nope", got[0])

    def test_T7425_lint_verify_warns_about_a_gap_and_not_about_a_clean_command(self):
        root = os.path.join(self.tmp, "clean")
        write_alpha(root)
        gap = c.lint_verify("python3 -m unittest plugin.tests.test_gone -k one", root)
        self.assertTrue(any("names no test file" in x for x in gap), gap)
        clean = c.lint_verify("python3 -m unittest plugin.tests.test_alpha -k one", root)
        self.assertFalse(any(x for x in clean if "names no test" in x or "matches -k" in x or "holds no test" in x), clean)

    def test_T7425_verify_gaps_names_the_command_and_its_problem(self):
        b = self.task("python3 -m unittest plugin.tests.test_alpha -k one")
        root = os.path.join(self.tmp, "lane")  # a builder's lane that never got the module
        os.makedirs(root)
        gaps = c.verify_gaps(b, root)
        self.assertEqual(len(gaps), 1, gaps)
        self.assertTrue(gaps[0].startswith("python3 -m unittest plugin.tests.test_alpha -k one :: "), gaps[0])
        self.assertIn("names no test file", gaps[0])
        self.assertEqual(c.verify_gaps(b, self.repo), [], "where the module exists there is no gap")

    def test_T7425_a_gapped_command_is_inconclusive_evidence_not_green(self):
        b = self.task("python3 -m unittest plugin.tests.test_alpha -k one")
        p = c.find_project(self.repo)
        b.meta["verify_gaps"] = ["python3 -m unittest plugin.tests.test_alpha -k one :: no test in x matches -k one"]
        b.add_evidence("python3 -m unittest plugin.tests.test_alpha -k one", "OK", ac=1)
        c.save_brief(p, b)
        b = c.find_brief(p, b.id)
        raw = [x for x in b.section("Verification evidence").splitlines() if "test_alpha" in x]
        self.assertTrue(raw, "the run is recorded")
        self.assertIn(c._INCONCLUSIVE, raw[-1], "a verify that matches no test is recorded as inconclusive")
        self.assertEqual([x for x in b.evidence() if "test_alpha" in x], [], "an inconclusive run proves no step")

    def test_T7425_a_clean_command_stays_green_evidence(self):
        b = self.task("python3 -m unittest plugin.tests.test_alpha -k one")
        p = c.find_project(self.repo)
        b.add_evidence("python3 -m unittest plugin.tests.test_alpha -k one", "OK", ac=1)
        c.save_brief(p, b)
        lines = [x for x in c.find_brief(p, b.id).evidence() if "test_alpha" in x]
        self.assertTrue(lines, "a clean command's run counts")
        self.assertNotIn(c._INCONCLUSIVE, lines[-1])


class PytestMisses(ForemanTestCase):  # T-14867: the pytest arm of the misses check, at plan time
    def setUp(self):
        super().setUp()
        write_alpha(self.repo)

    def test_a_module_level_pytest_function_is_a_test_not_a_miss(self):  # T-14867: the usual pytest style, no class
        d = os.path.join(self.repo, "plugin", "tests")
        with open(os.path.join(d, "test_beta.py"), "w", encoding="utf-8") as f:
            f.write("def test_foo():\n    assert True\n\n\nclass TestMixed:\n    def test_inner(self):\n        pass\n\n\n"
                    "def test_after_class():\n    assert True\n")
        f = "plugin/tests/test_beta.py"
        self.assertEqual(c.pytest_misses(f"pytest {f}::test_foo -q", self.repo), [])
        self.assertEqual(c.pytest_misses(f"pytest {f}::test_after_class", self.repo), [])
        self.assertEqual(c.pytest_misses(f"python3 -m pytest {f} -k foo", self.repo), [])
        self.assertEqual(c.pytest_misses(f"pytest {f}::TestMixed::test_inner", self.repo), [])
        self.assertTrue(c.pytest_misses(f"pytest {f}::test_gone", self.repo))

    def test_a_pytest_file_node_or_k_that_matches_nothing_is_named(self):
        f = "plugin/tests/test_alpha.py"
        self.assertEqual(c.pytest_misses(f"python3 -m pytest {f} -k Alpha", self.repo), [])
        self.assertEqual(c.pytest_misses(f"pytest {f}::Alpha::test_one -q", self.repo), [])
        self.assertTrue(c.pytest_misses(f"python3 -m pytest {f} -k CacheHitReport", self.repo))
        self.assertTrue(c.pytest_misses(f"pytest {f}::Gone", self.repo))
        self.assertTrue(c.pytest_misses("pytest plugin/tests/test_gone.py -k one", self.repo))
        self.assertEqual(c.pytest_misses(f"python3 -m pytest {f} -k 'Alpha and zzz'", self.repo), [], "not judged")
        self.assertEqual(c.pytest_misses("cd plugin/tests && pytest test_alpha.py -k CacheHitReport", self.repo), [],
                         "a cd moves the file names: not judged")
        plan = c.lint_verify(f"python3 -m pytest {f} -k CacheHitReport", self.repo)
        self.assertTrue(any("matches -k CacheHitReport" in g for g in plan), plan)


class PlanLintT13314(ForemanTestCase):
    """T-13314: the brief lint at plan time. A command path absent at the lane root is flagged, with the runner's place when
    the suite has one; bare pytest in a repo whose suite runs through plugin/tests/run.py gets that note; a class a verify
    names that its module does not define is refused at ac add, read from the task's lane tree (or trunk with no lane)."""

    def tree(self, name, classes=("HeldBack",), module="test_serve", runner=True):
        root = os.path.join(self.tmp, name)
        d = os.path.join(root, "plugin", "tests")
        os.makedirs(d, exist_ok=True)
        if runner:
            with open(os.path.join(d, "run.py"), "w", encoding="utf-8") as f:
                f.write("# the suite's runner\n")
        body = "".join(f"class {k}(unittest.TestCase):\n    def test_x(self):\n        pass\n\n" for k in classes)
        with open(os.path.join(d, module + ".py"), "w", encoding="utf-8") as f:
            f.write("import unittest\n\n\n" + body)
        return root

    def test_a_command_path_absent_at_the_lane_root_is_flagged_and_the_runners_place_is_named(self):
        root = self.tree("root")
        notes = c.lint_verify("python3 run.py -k HeldBack", root)
        self.assertTrue(any("run.py isn't at the repo root" in n and "plugin/tests/run.py" in n for n in notes), notes)
        self.assertEqual([n for n in c.lint_verify("python3 plugin/tests/run.py test_serve.HeldBack", root)
                          if "run.py" in n], [], "the path that exists is no note")

    def test_bare_pytest_in_a_repo_with_run_py_gets_the_runner_note(self):
        root = self.tree("root")
        notes = c.lint_verify("pytest plugin/tests/test_serve.py", root)
        self.assertTrue(any("pytest isn't this repo's runner" in n and "plugin/tests/run.py" in n for n in notes), notes)
        plain = self.tree("plain", runner=False)
        self.assertFalse([n for n in c.lint_verify("pytest plugin/tests/test_serve.py", plain) if "runner" in n],
                         "a repo with no run.py has no runner to name")

    def test_a_class_the_module_does_not_define_is_refused_at_ac_add(self):
        self.tree_repo = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(self.tree_repo, exist_ok=True)
        with open(os.path.join(self.tree_repo, "run.py"), "w", encoding="utf-8") as f:
            f.write("# the suite's runner\n")
        with open(os.path.join(self.tree_repo, "test_serve.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\n\n\nclass HeldBack(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        tid = json.loads(self.fm("task", "new", "Serve", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "do it", "--json").stdout)["id"]
        r = self.fm("task", "ac", tid, "add", "readmit :: python3 plugin/tests/run.py test_serve.HeldReadmit", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("HeldReadmit", r.stderr)
        self.assertIn("doesn't define in trunk", r.stderr)  # the class check runs first: it says which tree lacks the class
        ok = self.fm("task", "ac", tid, "add", "back :: python3 plugin/tests/run.py test_serve.HeldBack", check=False)
        self.assertEqual(ok.returncode, 0, ok.stderr)

    def test_a_module_missing_on_trunk_but_present_in_the_lane_is_allowed_and_the_lane_tree_decides(self):
        trunk = self.tree("trunk", classes=("HeldBack",), module="test_other")  # test_serve is only in the lane
        lane = self.tree("lane", classes=("HeldReadmit",), module="test_serve")
        self.assertEqual(c.class_misses("python3 plugin/tests/run.py test_serve.HeldReadmit", trunk, lane=lane), [])
        self.assertTrue(c.class_misses("python3 plugin/tests/run.py test_serve.HeldBack", trunk, lane=lane),
                        "the lane's tree is the one a task with a lane is checked against")

    def test_pytest_node_ids_name_their_class_and_a_step_that_writes_the_module_may_add_it(self):
        root = self.tree("root")
        self.assertTrue(c.class_misses("pytest plugin/tests/test_serve.py::HeldReadmit", root))
        self.assertEqual(c.class_misses("pytest plugin/tests/test_serve.py::HeldBack", root), [])
        self.assertEqual(c.class_misses("python3 plugin/tests/run.py test_serve.HeldReadmit", root,
                                        steps=["Add HeldReadmit to plugin/tests/test_serve.py"]), [],
                         "a change step that writes the module is the test-first flow")


class BuilderReturnGaps(ForemanTestCase):
    def setUp(self):
        super().setUp()
        write_alpha(self.repo)
        tid = json.loads(self.fm("task", "new", "Build it", "--type", "FIX", "--tier", "S", "--ac",
                                 "works :: python3 -m unittest plugin.tests.test_alpha -k one", "--step", "do it",
                                 "--json").stdout)["id"]
        self.p = c.find_project(self.repo)
        self.tid = tid
        self.lane = os.path.join(self.tmp, "worktrees", f"agent-{AGENT}")
        readable_lane(self.lane)
        b = c.find_brief(self.p, tid)
        b.meta["lane"] = self.lane
        c.save_brief(self.p, b)
        self.pl = {"agent_type": "sampo:builder", "agent_id": AGENT, "cwd": self.repo}

    def gaps(self):
        return c.find_brief(self.p, self.tid).meta.get("verify_gaps") or []

    def test_T7425_the_builder_return_keeps_its_gaps_on_the_brief(self):
        hooks._mark_builder(self.pl, True)
        self.assertTrue(c.find_brief(self.p, self.tid).meta.get("builder_returned"))
        self.assertEqual(len(self.gaps()), 1, self.gaps())
        self.assertIn("names no test file", self.gaps()[0])

    def test_T7425_a_lane_with_its_module_has_no_gaps_on_return(self):
        write_alpha(self.lane)
        hooks._mark_builder(self.pl, True)
        self.assertTrue(c.find_brief(self.p, self.tid).meta.get("builder_returned"))
        self.assertEqual(self.gaps(), [])

    def test_T7425_the_resumed_builder_is_told_which_commands_name_no_test(self):
        b = c.find_brief(self.p, self.tid)
        b.meta["verify_gaps"] = ["python3 -m unittest plugin.tests.test_alpha -k one :: names no test file"]
        c.save_brief(self.p, b)
        prompt = sserve._prompt(self.p, c.find_brief(self.p, self.tid))
        self.assertIn("name no test", prompt)
        self.assertIn("python3 -m unittest plugin.tests.test_alpha -k one", prompt)


if __name__ == "__main__":
    unittest.main()
