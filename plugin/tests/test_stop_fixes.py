"""T-5070 (child of T-4313): every loop-fault stop reason in localruns.RULES names a fix that has a test. The fix text
names the test modules that guard it (test_<name>.py, under plugin/tests); each must exist, and together they must
exercise every --flag the fix names (a guard that only exists proves nothing). The one loop fault whose fix is not
built yet is listed by key, so a new unguarded loop fault fails here, and a stop no rule knows is listed as unclassified."""
import ast
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import localruns  # noqa: E402

TESTS = os.path.dirname(os.path.abspath(__file__))
GUARD = re.compile(r"\btest_\w+\.py\b")
FLAG = re.compile(r"--[a-z][a-z-]+")
NOT_BUILT = {"empty"}  # loop faults whose fix is marked "not built yet": no test can guard them until it is built


def loop_rules():
    return [r for r in localruns.RULES if r[2] == localruns.LOOP]


def fix_of(key):
    return next(r[4] for r in localruns.RULES if r[0] == key)


def source_strings(text, name="guard"):
    """The string literals of a module's source, docstrings excluded: a flag in a comment or a docstring is not a test."""
    tree = ast.parse(text, filename=name)
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body \
                and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
            docs.add(id(node.body[0].value))
    return [n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs]


def uses_flag(names, flag):
    """True when a guard module passes the flag in a string literal (the flag as a whole word, not a prefix)."""
    pat = re.compile(re.escape(flag) + r"(?![a-z-])")
    for name in names:
        with open(os.path.join(TESTS, name), encoding="utf-8") as f:
            if any(pat.search(s) for s in source_strings(f.read(), name)):
                return True
    return False


class LoopFixesNameATest(unittest.TestCase):
    def test_there_are_loop_faults_to_check(self):
        self.assertGreaterEqual(len(loop_rules()), 2)

    def test_every_loop_fault_fix_names_an_existing_test_module(self):
        for key, _pat, _kind, _what, fix in loop_rules():
            if key in NOT_BUILT:
                continue
            names = GUARD.findall(fix)
            self.assertTrue(names, f"{key}: its fix names no test module: {fix}")
            for name in names:
                self.assertTrue(os.path.isfile(os.path.join(TESTS, name)),
                                f"{key}: its fix names {name}, which does not exist under plugin/tests")

    def test_every_flag_a_loop_fault_fix_names_is_exercised_by_its_guard(self):
        for key, _pat, _kind, _what, fix in loop_rules():
            if key in NOT_BUILT:
                continue
            names = GUARD.findall(fix)
            for flag in sorted(set(FLAG.findall(fix))):
                self.assertTrue(uses_flag(names, flag), f"{key}: its guard never passes {flag}, the flag its fix names")

    def test_the_deadline_stop_is_guarded_by_a_test_that_runs_the_deadline(self):
        names = GUARD.findall(fix_of("time-limit-forced"))
        self.assertTrue(uses_flag(names, "--deadline"))
        self.assertTrue(uses_flag(names, "--resume"), "the stop's fix says --resume carries on: a guard must test that too")

    def test_the_not_built_loop_faults_are_exactly_the_listed_ones(self):
        not_built = {key for key, _p, _k, _w, fix in loop_rules() if "not built yet" in fix}
        self.assertEqual(not_built, NOT_BUILT, "a loop fault without a test must say 'not built yet' and be listed here")

    def test_a_not_built_loop_fault_names_the_guard_it_will_need(self):
        for key in NOT_BUILT:
            self.assertTrue(GUARD.findall(fix_of(key)), f"{key}: a fix not built yet still names the guard module it needs")

    def test_a_flag_in_a_comment_or_docstring_does_not_pass_as_a_guard(self):
        text = '"""--resume in a docstring"""\n# --max-steps in a comment\nx = "--deadline in a string"\n'
        strings = source_strings(text)
        self.assertEqual(strings, ["--deadline in a string"])


class UnknownStopIsUnclassified(unittest.TestCase):
    def test_an_unknown_stop_reason_is_classified_unclassified(self):
        text = "stopped: the disk filled up before the step was done"
        self.assertEqual(localruns.classify_stop(text)["key"], localruns.UNCLASSIFIED)
        s = localruns.score([{"arm": "qwen", "task": "t1", "passed": False, "stop": text}])
        self.assertEqual([u["stop"] for u in s["unclassified"]], [text])

    def test_the_report_lists_an_unknown_stop_reason_unclassified(self):
        text = "stopped: the disk filled up before the step was done"
        report = localruns.render(localruns.score([{"arm": "qwen", "task": "t1", "passed": False, "stop": text}]))
        self.assertIn("Unclassified stop reasons", report)
        self.assertIn(text, report)


if __name__ == "__main__":
    unittest.main()
