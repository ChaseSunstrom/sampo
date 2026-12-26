"""T-3645: an acceptance criterion whose run.py command names a test module that never existed (T-2878: test_louhi_smith)
failed every merge train's re-run as a plain red. Now the command is known broken before it runs: the brief's
verify_gaps names it (its evidence is inconclusive, as a unittest command that names no test is), and the train's
criterion check says "no such test" instead of an exit code."""
# map-links: plugin/lib/sampo/core.py, plugin/lib/sampo/train.py
import os
import shutil
import tempfile
import types
import unittest
from unittest import mock

import helpers  # noqa: F401 (puts plugin/lib on the path)
from sampo import core as c
from sampo import train


class NoSuchTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="fm-nst-")
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "plugin", "tests"))
        with open(os.path.join(self.root, "plugin", "tests", "test_real.py"), "w") as f:
            f.write("import unittest\n\n\nclass Real(unittest.TestCase):\n    def test_one(self):\n        pass\n")

    def brief(self, *cmds):
        return types.SimpleNamespace(id="T-1", verify_cmds=lambda: list(enumerate(cmds, 1)), meta={})

    def test_a_run_py_command_naming_no_test_module_is_a_verify_gap(self):
        gaps = c.verify_gaps(self.brief("python3 plugin/tests/run.py test_louhi_smith"), self.root)
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn("test_louhi_smith", gaps[0])
        self.assertIn("no such test", gaps[0])

    def test_a_command_naming_a_real_module_and_test_is_no_gap(self):
        self.assertEqual(c.verify_gaps(self.brief("python3 plugin/tests/run.py test_real -k test_one"), self.root), [])

    def test_planner_checks_whole_test_names_without_searching_other_modules(self):
        import run
        prefix = "python3 plugin/tests/run.py "
        tid = "test_real.Real.test_one"
        for name in ("test_real", "test_real.Real", "test_real.Real.", tid, "test_re", "test_one",
                     "test_real.Real.test_o", "Real", "one"):
            with self.subTest(name=name):
                self.assertEqual(not c._run_py_misses(prefix + name, self.root), run._named(name, tid))
        with mock.patch.object(c, "_test_ids", wraps=c._test_ids) as read:
            self.assertTrue(c._run_py_misses(prefix + "test_missing -k wrong", self.root))
        self.assertNotIn("test_real", [args[1] for args, _ in read.call_args_list])

    def test_the_train_says_no_such_test_instead_of_an_exit_code(self):
        b = self.brief("python3 plugin/tests/run.py test_louhi_smith")
        with mock.patch.object(train.subprocess, "Popen") as popen:
            red = train._criteria_red(b, self.root)
        popen.assert_not_called()  # nothing to run: the command is broken
        self.assertEqual(len(red), 1)
        self.assertEqual(red[0][0], 1)
        self.assertIn("no such test", red[0][2])
        self.assertIn("test_louhi_smith", red[0][2])

    def test_missing_module_detection_is_exact_and_only_for_plain_commands(self):
        check = "python3 plugin/tests/run.py "
        self.assertTrue(c.no_such_tests(check + "test_re", self.root))
        self.assertTrue(c.no_such_tests(check + "test_real test_absent.C -k test_method", self.root))
        for selector in ("test_real.Inherited.test_dynamic", "Real", "test_real -k test_absent", "-p test_absent",
                         "test_absent && true", "test_absent --other", "test_$name", "test_real -k test_real"):
            self.assertEqual(c.no_such_tests(check + selector, self.root), [], selector)


class ModuleFilter(unittest.TestCase):
    """T-4342: a criterion's -k filter that is part of the test module's own name selects every test in it
    (run.py test_big_turn -k turn ran all 13), so the criterion proves the module, not what it names: a warning at
    criterion add."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="fm-mf-")
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "plugin", "tests"))
        with open(os.path.join(self.root, "plugin", "tests", "test_big_turn.py"), "w") as f:
            f.write("import unittest\n\n\nclass Turn(unittest.TestCase):\n    def test_a(self):\n        pass\n"
                    "    def test_edge(self):\n        pass\n")

    def test_a_filter_inside_the_module_name_warns_that_it_selects_every_test(self):
        got = c.module_filter_notes("python3 plugin/tests/run.py test_big_turn -k turn", self.root)
        self.assertEqual(len(got), 1, got)
        self.assertIn("-k turn", got[0])
        self.assertIn("test_big_turn", got[0])
        self.assertIn("selects every test", got[0])

    def test_a_filter_that_names_a_test_is_quiet(self):
        self.assertEqual(c.module_filter_notes("python3 plugin/tests/run.py test_big_turn -k test_edge", self.root), [])

    def test_the_warning_is_no_lint_problem_so_no_evidence_is_refused_for_it(self):
        got = c.lint_verify("python3 plugin/tests/run.py test_big_turn -k turn", self.root)
        self.assertEqual([p for p in got if "module name" in p], [])

    def test_dotted_or_compound_commands_do_not_get_a_whole_module_note(self):
        for words in ("test_big_turn.Turn -k turn", "test_big_turn -k turn | grep PASS"):
            self.assertEqual(c.module_filter_notes("python3 plugin/tests/run.py " + words, self.root), [])
