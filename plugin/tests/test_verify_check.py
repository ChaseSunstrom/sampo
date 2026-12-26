"""T-1145: a verify that names a test module or script file that doesn't exist yet is kept with a note (test-first
names tests before they exist); a missing npm script is refused when the criterion is added or edited."""
import os
import shutil
import subprocess
import sys
from helpers import ForemanTestCase

HERE = os.path.dirname(os.path.abspath(__file__))


class VerifyCheck(ForemanTestCase):
    def put(self, rel, text=""):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def add(self, verify, step="s"):
        self.fm("init", check=False)
        self.fm("task", "new", "x", "--type", "FIX", "--tier", "S", "--step", step, "--focus", check=False)
        return self.fm("task", "ac", "T-0001", "add", "works", "--verify", verify, check=False)

    def test_a_missing_module_or_file_warns_and_stores(self):
        for verify, named in (("python3 tests/run.py test_nowhere_x", "test_nowhere_x.py"),
                              ("python3 -m unittest test_nowhere_x", "test_nowhere_x.py"),
                              ("python3 tools/nope.py", "tools/nope.py"),
                              ("bash scripts/nope.sh", "scripts/nope.sh")):
            with self.subTest(verify=verify):
                self.setUp()
                self.put("tests/run.py")
                self.put(".claude/worktrees/agent-x/tests/test_nowhere_x.py")  # a builder's copy isn't this tree's
                r = self.add(verify, step=f"write {named}")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn(f"note: {named} doesn't exist yet", r.stderr)
                self.assertIn(verify, self.fm("task", "show", "T-0001").stdout)

    def test_a_selector_no_test_answers_is_refused_with_the_nearest_names(self):  # T-8612: a typo, at task new
        self.fm("init", check=False)
        self.put("plugin/tests/run.py")
        self.put("plugin/tests/test_verify_check.py", "import unittest\n\n\nclass VerifyCheck(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        typo = ["--type", "FIX", "--tier", "S", "--step", "fix it", "--ac", "works :: python3 plugin/tests/run.py test_verify_chek"]
        r = self.fm("task", "new", "x", *typo, check=False)
        self.assertNotEqual(r.returncode, 0, r.stderr)
        self.assertIn("test_verify_check", r.stderr, "the nearest test is named")
        self.assertNotEqual(self.fm("task", "show", "T-0001", check=False).returncode, 0, "nothing is filed for a refused plan")
        ok = self.fm("task", "new", "x", "--type", "FIX", "--tier", "S", "--step", "fix it",
                     "--ac", "works :: python3 plugin/tests/run.py test_verify_check", check=False)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        planned = self.fm("task", "new", "y", "--type", "FIX", "--tier", "S", "--step", "add test_verify_chek.py",
                          "--ac", "works :: python3 plugin/tests/run.py test_verify_chek", check=False)
        self.assertEqual(planned.returncode, 0, planned.stderr)  # a step names the new test: the test-first flow

    def test_a_selector_whose_test_file_the_task_writes_is_the_test_first_flow(self):  # T-8612
        self.fm("init", check=False)
        self.put("tests/test_old.py", "import unittest\n\n\nclass Old(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        new = ("task", "new", "x", "--type", "FIX", "--tier", "S")
        for cmd, more in (("python3 -m unittest tests.test_app", ("--step", "write tests/test_app.py: q is 7")),  # dotted, as a path
                          ("python3 -m unittest tests.test_app.New", ("--step", "write tests/test_app.py: q is 7")),
                          ("python3 -m unittest tests.test_app", ("--step", "fix it", "--scope", "tests/test_app.py")),
                          ("python3 -m unittest test_old.Old", ("--step", "fix it"))):  # sampo runs it from tests/ (T-3411)
            r = self.fm(*new, "--ac", f"works :: {cmd}", *more, check=False)
            self.assertEqual(r.returncode, 0, (cmd, more, r.stderr))
        for cmd, more in (("python3 -m unittest tests.test_app", ("--step", "read tests/test_app.py")),  # reading makes no file
                          ("python3 -m unittest tests.test_app", ("--step", "fix it", "--scope", "tests/**")),
                          ("python3 -m unittest tests.test_ap", ("--step", "write tests/test_app.py: q is 7")),
                          ("python3 -m unittest test_old.Odl", ("--step", "fix it")),
                          ("python3 -m unittest tests.test_old.Odl", ("--step", "fix it", "--scope", "tests/test_old.py"))):
            r = self.fm(*new, "--ac", f"works :: {cmd}", *more, check=False)
            self.assertNotEqual(r.returncode, 0, (cmd, more, r.stdout))
            self.assertIn("selects no test", r.stderr)

    def test_a_typo_beside_a_test_the_task_writes_is_still_refused(self):  # GR-1 (T-8612)
        self.fm("init", check=False)
        self.put("plugin/tests/run.py")
        self.put("plugin/tests/test_existing.py", "import unittest\n\n\nclass Existing(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        self.put("tests/test_old.py", "import unittest\n\n\nclass Old(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        new = ("task", "new", "x", "--type", "FIX", "--tier", "S")
        for cmd, more, code in (("python3 plugin/tests/run.py test_new test_exsiting", ("--scope", "plugin/tests/test_new.py", "--step", "fix it"), 2),
                                ("python3 plugin/tests/run.py test_new test_exsiting", ("--step", "write plugin/tests/test_new.py: q is 7"), 2),
                                ("python3 -m unittest tests.test_app tests.test_odl", ("--step", "write tests/test_app.py: q is 7"), 2),
                                ("python3 plugin/tests/run.py test_new test_existing", ("--scope", "plugin/tests/test_new.py", "--step", "fix it"), 0),
                                ("python3 plugin/tests/run.py test_new.New test_new", ("--scope", "plugin/tests/test_new.py", "--step", "fix it"), 0),
                                ("python3 -m unittest tests.test_app tests.test_old", ("--step", "write tests/test_app.py: q is 7"), 0)):
            with self.subTest(cmd=cmd, more=more):
                r = self.fm(*new, "--ac", f"works :: {cmd}", *more, check=False)
                self.assertEqual(bool(r.returncode), bool(code), r.stderr)
                if code:
                    miss = next(ln for ln in r.stderr.splitlines() if "nam" in ln and ("exsiting" in ln or "odl" in ln))
                    self.assertNotIn("test_new names", miss)

    def test_a_missing_npm_script_is_refused(self):
        self.put("web/package.json", '{"scripts": {"test": "x"}}')
        r = self.add("cd web && npm run lint")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("lint", r.stderr)

    def test_pytest_names_run_py(self):
        # T-11332: the message names the run.py fix for a bare pytest with none on PATH, and for python -m pytest
        # whose import probe fails
        from unittest import mock
        from sampo import core as c
        with mock.patch.object(c.shutil, "which", return_value=None):
            for verify in ("pytest -q tests/test_x.py", "timeout 60 pytest -q tests/test_x.py", "/opt/none/pytest -q"):
                why = c.unrunnable(verify, self.repo)  # T-11332: a wrapper or a path to pytest is refused too
                self.assertIn("run.py", why or "", verify)
        failed = subprocess.CompletedProcess([], 1, b"", b"")
        with mock.patch.object(c.subprocess, "run", return_value=failed):
            why = c.unrunnable("python3 -m pytest -q tests/test_x.py", self.repo)
        self.assertIn("run.py", why or "")

    def test_pytest_in_an_activated_venv_is_not_judged_here(self):  # T-11332: the shell runs the venv's pytest, not this one
        from unittest import mock
        from sampo import core as c
        with mock.patch.object(c.shutil, "which", return_value=None):
            for verify in (". .venv/bin/activate && pytest tests/", "source .venv/bin/activate && pytest -q tests/test_x.py"):
                self.assertIsNone(c.unrunnable(verify, self.repo), verify)

    def test_real_cd_and_unknown_pass(self):
        for verify in ("python3 tests/run.py test_real", "python3 -m unittest tests.test_real", "python3 tools/ok.py",
                       "cd web && npm test", "cd web && npm run lint", "cargo test nothing_x", "python3 -c 'pass'",
                       "python3 tests/run.py -k test_some_case_name",  # T-1190: -k takes a test-name pattern
                       "python3 -m unittest -k test_some_case_name tests.test_real"):
            with self.subTest(verify=verify):
                self.setUp()
                self.put("tests/run.py")
                self.put("tests/test_real.py", "import unittest\n\n\nclass Real(unittest.TestCase):\n"  # T-8612: it holds the test
                         "    def test_some_case_name(self):\n        pass\n")
                self.put("tools/ok.py")
                self.put("web/package.json", '{"scripts": {"test": "x", "lint": "y"}}')
                r = self.add(verify)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("doesn't exist yet", r.stderr)  # T-1145: the real file and module exist
                if verify.startswith("cd "):  # T-4139: cd … && is a form an isolated worktree agent can't run typed
                    self.assertIn("sampo: note: this verify holds bash -c, cd", r.stderr)
                    self.assertNotIn("has no npm script", r.stderr)  # T-1133: the script it names exists
                    self.assertEqual(r.stderr.count("note:"), 1, r.stderr)  # the worktree note and nothing else
                else:
                    self.assertNotIn("note:", r.stderr)

    def test_a_missing_undeclared_script_still_refuses_the_criterion(self):
        r = self.add("python3 tools/nope.py")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no step names", r.stderr)

    def test_task_new_ac_warns_and_keeps(self):
        self.fm("init")
        r = self.fm("task", "new", "x", "--type", "FIX", "--tier", "S", "--ac", "w :: python3 tools/nope.py",
                    "--step", "write tools/nope.py")
        self.assertIn("note: tools/nope.py doesn't exist yet", r.stderr)

    def test_examples_cover_every_verb_with_required_arguments(self):
        # T-4151: every leaf verb with a required argument has one filled-in example (cli.USAGE_EXAMPLES), and each
        # example parses: a usage error names it, so the model never runs --help for the call's shape
        import argparse
        import shlex
        from sampo import cli
        needs = {}

        def walk(p, path):
            subs = [a for a in p._actions if isinstance(a, argparse._SubParsersAction)]
            if not subs:
                req = [a.dest for a in p._actions if not isinstance(a, (argparse._HelpAction, argparse._SubParsersAction))
                       and (a.required or (not a.option_strings and a.nargs not in ("?", "*")))]
                if req:
                    needs[path] = req
                return
            for sub in subs:
                for name, sp in sub.choices.items():
                    walk(sp, f"{path} {name}".strip())

        walk(cli.build_parser(), "")
        self.assertTrue(needs, "the parser has verbs with required arguments")
        for verb in sorted(needs):
            with self.subTest(verb=verb):
                example = cli.usage_example(verb)
                self.assertTrue(example, "no example")
                words = shlex.split(example)[1:]
                self.assertEqual(words[:len(verb.split())], verb.split(), example)
                cli.build_parser().parse_args(words)  # a refused example raises SystemExit
                self.assertNotIn("<", example, "a placeholder is not a filled-in call")
                # T-8047: a generated word like TEXT or STEP is a placeholder too, not a value the model can run
                self.assertNotRegex(example, r"(?<![\w-])[A-Z]{2,}(?![\w-])", "an uppercase placeholder word")

    def test_example_for_a_number_flag_names_a_number(self):
        # T-10587: task auto's --step is an int: its example said '--step STEP', which its own parser refused
        from sampo import cli
        self.assertIn("--step 1 ", cli.usage_example("task auto") + " ")

    def test_lane_hint_for_a_new_task_is_a_filled_in_call(self):
        # T-4151 review: the hook hint for a lane with no open task printed a <title>/<done when> template, not a call
        import shlex
        from sampo import cli, hooks
        hint = hooks._lane_hint("/w/lane", "feat", [])
        self.assertNotIn("<", hint, hint)
        call = hint[hint.index('sampo task new "'):].split(")")[0]
        args = cli.build_parser().parse_args(shlex.split(call)[1:])  # T-8047: a flag the verb no longer takes exits here
        self.assertEqual((args.title, args.type, args.tier), ("Fix the failing test", "FIX", "S"))


class AffectedVerdictLast(ForemanTestCase):
    """T-4954: `sampo check --affected` ends with one verdict line (green, or red with its failing classes, or cut off
    with how far it got), after the gate-skip lines: a 'tail -3' of its output read 4 red lane checks as green."""
    RUNS_TEST_RUNNER = True

    def setUp(self):
        super().setUp()
        self.fm("init")
        tests = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(tests)
        shutil.copy(os.path.join(HERE, "run.py"), os.path.join(tests, "run.py"))
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write("def add(a, b):\n    return a + b\n")
        with open(os.path.join(tests, "test_calc.py"), "w") as f:
            f.write("import os, sys, unittest\nsys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname("
                    "os.path.abspath(__file__)))))\nimport calc\n\n\nclass Calc(unittest.TestCase):\n    def test_add(self):\n"
                    "        self.assertEqual(calc.add(1, 2), 3)\n")
        with open(os.path.join(self.repo, ".gitignore"), "w") as f:
            f.write("__pycache__/\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "suite"], check=True)
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")

    def check_output(self, expected):
        import forkcli
        from unittest import mock

        # A terminal sees progress before the verdict. Joining two captured strings would append every
        # stderr line after every stdout line, even if the verdict was last. Use one pipe from the start.
        def combined(script, args, *, cwd, env, input, timeout, fixture_tmp):
            return subprocess.run([sys.executable, script, *args], cwd=cwd, env=env, input=input, timeout=timeout,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

        with mock.patch.object(forkcli, "run", side_effect=combined):
            r = self.fm("check", "--affected", check=False, env={"FM_RUN_PROGRESS": "1"})
        self.assertEqual(r.returncode, expected, r.stdout)
        self.assertIn("run.py: progress:", r.stdout)
        return r.stdout.strip().splitlines()[-1]

    def test_a_green_check_ends_with_the_verdict_green(self):
        with open(os.path.join(self.repo, "calc.py"), "a") as f:
            f.write("# an edit the test still passes over\n")
        self.assertEqual(self.check_output(0), "verdict: green")

    def test_a_red_check_ends_with_the_verdict_naming_what_is_red(self):
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write("def add(a, b):\n    return a - b\n")
        last = self.check_output(1)
        self.assertTrue(last.startswith("verdict: red: "), last)
        self.assertIn("Calc", last, "the failing class is named on the verdict line")
