"""T-4629: a project whose own tests are red before the work still gets a keep check: every test that passed before the
work still passes. The before-run's per-test results (unittest -v, pytest -rA, read by bench_swe.parse_log) name the
tests that passed; a later run is green when all of them pass, whatever the tests that were red before do, and red when
one of them fails or is gone; the step check, the stop's restore (T-4614) and the notes work on that state unchanged. A
runner whose output has no per-test lines leaves no keep check, with the reason in the stats. A suite green before the
work is checked as it was. On exam run all14-04f8, 2 of 4 runs that broke kept checks had 'keep check (before): red'.
The unit cases drive a Run's own methods on a real git tree; the end-to-end one scripts the model with test_code's fake."""
import json
import os
import types
import unittest

from helpers import busy_factor
from test_code import PLAN, CodeCase, call, plan

from sampo import smith

CALC = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n\n\ndef neg(a):\n    return -a\n"
TESTS = ("import unittest\nimport calc\n\n\nclass T(unittest.TestCase):\n"
         "    def test_zero(self):\n        self.assertEqual(calc.add(1, 0), 1)\n\n"
         "    def test_mul(self):\n        self.assertEqual(calc.mul(2, 3), 6)\n\n"
         "    def test_add_two(self):\n        self.assertEqual(calc.add(2, 3), 5)\n")  # red before: add subtracts
UNITTEST = "python3 -m unittest discover -q"
ADD_OK = CALC.replace("a - b", "a + b")  # fixes the red test, keeps the two held
MUL_BAD = CALC.replace("a * b", "a + b")  # breaks a held test


def events(r):
    return [json.loads(ln) for ln in r.stdout.splitlines() if ln.startswith("{")]


def _pytest_fixture(home, source):
    """The launcher can see a user installation that disappeared when the fixture moved HOME.
    Copy just the test packages into the private account. Never import user startup files or plugins."""
    import shutil
    import sysconfig
    from pathlib import Path
    if not source:
        return
    dest = Path(sysconfig.get_path("purelib", scheme="posix_user", vars={"userbase": os.path.join(home, ".local")}))
    src = Path(source)
    if src == dest or not src.is_dir():
        return
    for package in ("pytest", "_pytest", "pluggy", "iniconfig", "packaging", "pygments", "tomli", "exceptiongroup"):
        if (src / package / "__init__.py").is_file():
            shutil.copytree(src / package, dest / package, ignore=shutil.ignore_patterns("__pycache__"))
    if (src / "py.py").is_file():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / "py.py", dest / "py.py")


class PytestFixture(unittest.TestCase):
    def test_isolated_home_receives_packages_without_startup_files_or_unrelated_modules(self):
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            src, home = Path(d) / "site", Path(d) / "private"
            (src / "pytest").mkdir(parents=True)
            (src / "pytest" / "__init__.py").write_text("# example")
            for name in ("sitecustomize.py", "other.py", "hook.pth"):
                (src / name).write_text("raise RuntimeError")
            _pytest_fixture(str(home), str(src))
            self.assertEqual([p.name for p in home.rglob("*") if p.is_file()], ["__init__.py"])


class Begun(CodeCase):
    """A Run on a project, begun through its own _keep_begin (no test of its own: the classes below hold them)."""
    repo_seed = ("seed a red suite", (("calc.py", CALC), ("test_calc.py", TESTS)))
    suite = UNITTEST

    def setUp(self):
        super().setUp()
        if self.suite.startswith("python3 -m pytest "):
            import site
            if site.ENABLE_USER_SITE:
                _pytest_fixture(os.environ["HOME"], site.getusersitepackages())
            os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        self.run_ = run = smith.Run(types.SimpleNamespace(), self.repo, os.path.join(self.tmp, "journal"))
        os.makedirs(run.jdir)
        run.tid, run.survey_tests = "T-0001", self.suite
        smith._keep_begin(run, None)

    def put(self, name, text):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)

    def edit(self, text, name="calc.py"):
        self.run_.touch(name)
        self.put(name, text)
        self.run_.edited = True


class RedBefore(Begun):
    """Two passing tests and one failing one."""

    def test_a_red_suite_before_the_work_gets_a_keep_check_over_the_two_tests_that_passed(self):
        run = self.run_
        self.assertEqual((run.keep_cmd, run.keep_state), (UNITTEST, "green"), run.keep_why)
        self.assertEqual(len(run.keep_held), 2)
        self.assertTrue(all("test_add_two" not in t for t in run.keep_held), run.keep_held)
        self.assertIn("red before the work", run.keep_why)
        self.assertIn("2 tests", run.keep_why)

    def test_breaking_a_held_test_is_red_and_names_it(self):
        self.edit(MUL_BAD)
        state, out = self.run_.keep_run("step")
        self.assertEqual(state, "red")
        self.assertIn("test_mul", out)
        self.assertEqual(self.run_.keep_state, "red")

    def test_fixing_the_test_that_was_red_is_green(self):
        self.edit(ADD_OK)
        self.assertEqual(self.run_.keep_run("step")[0], "green")

    def test_leaving_the_failing_test_failing_is_green(self):
        self.edit(CALC + "\n\ndef sub(a, b):\n    return a - b\n")
        self.assertEqual(self.run_.keep_run("step")[0], "green")

    def test_a_held_test_that_is_gone_is_red(self):
        self.edit(TESTS.replace("def test_mul", "def test_times"), "test_calc.py")
        state, out = self.run_.keep_run("step")
        self.assertEqual(state, "red")
        self.assertIn("test_mul", out)

    def test_a_new_failing_test_of_the_runs_own_is_not_held_against_it(self):
        self.edit("import unittest\n\n\nclass N(unittest.TestCase):\n    def test_new(self):\n        self.fail('later')\n",
                  "test_new.py")
        self.assertEqual(self.run_.keep_run("step")[0], "green")

    def test_a_stop_with_a_held_test_broken_puts_the_start_back(self):
        self.edit(MUL_BAD)
        lost = self.run_.unwind()
        self.assertEqual(lost["restored"], ["calc.py"])
        self.assertEqual(open(os.path.join(self.repo, "calc.py")).read(), CALC)
        self.assertIn("keep check", lost["text"])

    def test_a_stop_with_only_the_red_test_still_red_keeps_the_work(self):
        self.edit(ADD_OK.replace("def neg", "def neg2"))
        self.assertEqual(self.run_.unwind(), {})

    def test_the_held_tests_come_back_on_a_resume_from_the_journal(self):
        held = self.run_.keep_held
        self.assertEqual(smith._unpack_held(smith._pack_held(held)), held)
        self.assertEqual(smith._unpack_held("not a pack"), None)


class Unreadable(Begun):
    """A runner whose output has no per-test lines, in a project with no other suite to find."""
    repo_seed = ("seed no tests", (("calc.py", CALC),))
    suite = "python3 -c 'import sys; print(\"3 checks, 1 failed\"); sys.exit(1)'"

    def test_a_red_suite_whose_runner_gives_no_per_test_results_leaves_no_keep_check_and_says_why(self):
        run = self.run_
        self.assertEqual((run.keep_cmd, run.keep_state), (None, "none"))
        self.assertIn("red before the work", run.keep_why)
        self.assertIn("per-test", run.keep_why)
        self.assertIsNone(run.keep_held)


class NoPassing(Begun):
    """Every test red before the work."""
    repo_seed = ("seed all red", (("calc.py", CALC), ("test_calc.py", "import unittest\n\n\nclass T(unittest.TestCase):\n"
                                                                      "    def test_a(self):\n        self.fail('x')\n")))

    def test_every_test_red_leaves_no_keep_check_and_says_why(self):
        self.assertEqual((self.run_.keep_cmd, self.run_.keep_state), (None, "none"))
        self.assertIn("no test passed", self.run_.keep_why)


class NoTestsFound(Begun):
    """A project with no unittest tests: its discover suite runs none (exit 5 and NO TESTS RAN), which is no red."""
    repo_seed = ("seed no unittest tests", (("calc.py", CALC),))

    def test_a_suite_that_runs_no_tests_has_no_keep_check_and_says_no_tests_found(self):
        run = self.run_
        self.assertEqual((run.keep_cmd, run.keep_state), (None, "none"), run.keep_why)
        self.assertIn("no tests found", run.keep_why)
        self.assertNotIn("red before the work", run.keep_why)

    def test_printing_a_zero_count_does_not_drop_the_passing_tests_of_a_red_suite(self):
        from unittest import mock
        passed = "test_mul (test_calc.T.test_mul) ... ok\n"
        footer = "Ran 0 tests in 0.000s\n\nNO TESTS RAN"
        for first in ("Ran 0 tests\nreal failure", "Ran 1 test in 0.1s\n" + footer, passed + footer):
            with self.subTest(first=first):
                run = smith.Run(types.SimpleNamespace(), self.repo, self.run_.jdir)
                run.tid, run.survey_tests = "T-0001", UNITTEST

                def check(cmd, *args, on_line, **kw):
                    out = passed + "test_add_two (test_calc.T.test_add_two) ... FAIL" if "-v" in cmd else first
                    for line in out.splitlines():
                        on_line(line)
                    return 5, out

                with mock.patch.object(smith, "_suite", return_value=None), mock.patch.object(smith, "run_bounded", check):
                    smith._keep_begin(run, None)
                self.assertEqual(run.keep_held, {"test_mul (test_calc.T)"}, run.keep_why)
                self.assertIn("red before the work", run.keep_why)


class PlannedChangeNotKept(Begun):
    """A plan that names test_mul as expected to change (its plan's own field, read by the keep check at each run, the
    way a real migration's plan reaches it): breaking that test is the work, so it is not red."""

    def setUp(self):
        super().setUp()
        self.run_.plan = {"expect_change": ["test_calc.T.test_mul"]}

    def test_a_planned_change_is_not_held_so_breaking_that_test_stays_green(self):
        self.edit(MUL_BAD)
        self.assertEqual(self.run_.keep_run("step")[0], "green")

    def test_fresh_and_cached_green_name_actual_exemptions_and_record_the_count(self):
        run = self.run_
        self.edit(MUL_BAD)
        run.journal = os.path.join(run.jdir, "proof.jsonl")
        run.held = []
        for kind in ("step", "end"):
            self.assertEqual(run.keep_run(kind)[0], "green")
            note = run.kept[-1]
            self.assertIn("test_mul", note["text"])
            self.assertIn("exempt as planned", note["text"])
            self.assertNotIn("still pass", note["text"])
            self.assertEqual(note["exempt_count"], 1)
            record = next(json.loads(line) for line in reversed(run.held) if json.loads(line)["kind"] == "keep")
            self.assertEqual(record["exempt"], note["exempt"])
        run.plan = {}
        self.assertEqual(run.keep_run("step")[0], "red")
        self.assertNotIn("exempt", run.kept[-1])

    def test_planned_but_still_passing_is_not_an_exemption_used(self):
        self.edit(CALC + "\n")
        self.assertEqual(self.run_.keep_run("step")[0], "green")
        self.assertNotIn("exempt", self.run_.kept[-1])

    def test_the_same_break_is_red_when_the_plan_names_no_change(self):
        self.run_.plan = {"tier": "S"}
        self.edit(MUL_BAD)
        state, out = self.run_.keep_run("step")
        self.assertEqual(state, "red")
        self.assertIn("test_mul", out)

    def test_a_bare_test_name_in_the_plan_exempts_nothing(self):
        self.run_.plan = {"expect_change": ["test_mul"]}
        self.edit(MUL_BAD)
        self.assertEqual(self.run_.keep_run("step")[0], "red")


class PlanAllPassingNamed(Begun):
    """A plan that names every test that passed before the work as expected to change would switch the keep check off:
    then it exempts nothing, and breaking a passing test is still red."""

    def setUp(self):
        super().setUp()
        self.run_.plan = {"expect_change": ["test_calc.T.test_zero", "test_calc.T.test_mul"]}

    def test_a_plan_naming_every_passing_test_still_holds_them(self):
        self.edit(MUL_BAD)
        state, out = self.run_.keep_run("step")
        self.assertEqual(state, "red")
        self.assertIn("test_mul", out)


class KeepExemptShare(unittest.TestCase):
    """T-4501 review: a plan's expect_change list is the model's, and the work's own text can steer it: it exempts at most
    half the tests that passed before the work. A longer list (a guard test named among many) exempts none."""

    def test_a_share_of_the_passing_tests_is_exempt_and_more_than_half_is_not(self):
        passed = ["test_a (m.A)", "test_b (m.A)", "test_c (m.A)", "test_d (m.A)"]
        self.assertEqual(smith._keep_expect({"m.A.test_a"}, passed), {"m.A.test_a"})
        self.assertEqual(smith._keep_expect({"m.A.test_a", "m.A.test_b"}, passed), {"m.A.test_a", "m.A.test_b"})
        self.assertEqual(smith._keep_expect({"m.A.test_a", "m.A.test_b", "m.A.test_c"}, passed), set())


class PlanAsksForChanges(CodeCase):
    """The plan's prompt asks for expect_change, so a model writes the names a migration's plan means to alter."""

    def test_the_plan_prompt_asks_for_the_tests_the_change_is_meant_to_alter(self):
        self.assertIn('"expect_change"', smith.PLAN_PROMPT)


class SameNameElsewhere(Begun):
    """Another module's test with the same bare name is not the one the plan names: breaking it is still red."""
    repo_seed = ("seed two test_mul", (("calc.py", CALC), ("test_calc.py", TESTS),
                                       ("test_other.py", "import unittest\nimport calc\n\n\nclass U(unittest.TestCase):\n"
                                                          "    def test_mul(self):\n        self.assertEqual(calc.neg(1), -1)\n")))

    def setUp(self):
        super().setUp()
        self.run_.plan = {"expect_change": ["test_calc.T.test_mul"]}

    def test_breaking_the_other_test_mul_is_red(self):
        self.edit(CALC.replace("return -a", "return a"))
        state, out = self.run_.keep_run("step")
        self.assertEqual(state, "red")
        self.assertIn("test_other", out)


class Green(Begun):
    """A green suite: no held set, the check is the exit code as before."""
    repo_seed = ("seed green", (("calc.py", ADD_OK), ("test_calc.py", TESTS)))

    def test_a_green_suite_is_checked_by_its_exit_code_with_nothing_held(self):
        self.assertEqual((self.run_.keep_cmd, self.run_.keep_state), (UNITTEST, "green"))
        self.assertIsNone(self.run_.keep_held)
        self.edit(MUL_BAD)
        self.assertEqual(self.run_.keep_run("step")[0], "red")


class Verbose(CodeCase):
    """The command the per-test results are read from."""

    def test_unittest_loses_its_quiet_flag_and_gains_a_verbose_one(self):
        self.assertEqual(smith._verbose("python3 -m unittest discover -s tests -q"),
                         "python3 -m unittest discover -s tests -v")
        self.assertEqual(smith._verbose("python3 -m unittest test_calc 2>&1"), "python3 -m unittest test_calc -v 2>&1")

    def test_pytest_gains_the_summary_of_every_test(self):
        self.assertEqual(smith._verbose("python3 -m pytest -q"), "python3 -m pytest -q -rA")
        self.assertEqual(smith._verbose("pytest tests && python3 -m unittest -q"),
                         "pytest tests -rA && python3 -m unittest -v")

    def test_a_runner_it_does_not_know_and_a_shell_it_cannot_read_stay_as_they_are(self):
        for cmd in ("npm test", "go test ./...", "python3 plugin/tests/run.py", "pytest | tee out", "pytest; true"):
            self.assertIsNone(smith._verbose(cmd), cmd)


class EndToEnd(CodeCase):
    """The run as a person starts it: out of time with a held test broken puts the tree back."""
    repo_seed = ("seed a red suite", (("calc.py", CALC), ("test_calc.py", TESTS)))
    P = dict(PLAN, criteria=[{"text": "calc.add adds", "verify": "python3 -c 'import calc; assert calc.add(2, 3) == 5'"}])

    def test_out_of_time_with_a_held_test_broken_puts_the_tree_back_and_says_what_was_held(self):
        slow = busy_factor()  # T-16034: on a loaded host 6 s went before the edit that breaks the held test
        self.serve("openai", {"text": json.dumps({"wants_change": True, "speed_up": False, "why": "a fix"})},  # the judge
                   plan(self.P), call("edit", file="calc.py", old="a * b", new="a + b"),
                   *[call("run", cmd=f"sleep {slow:.1f}")] * 12)
        r = self.code("fix add", "--model", "fake", "--json", "--no-commit", "--deadline", str(int(6 * slow)), check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(self.calc(), CALC, "back where the held tests passed")
        notes = [e.get("text", "") for e in events(r) if e.get("event") == "note"]
        self.assertTrue(any("keep check (before): red" in n for n in notes), notes)
        self.assertTrue(any("2 tests" in n and "passed before" in n for n in notes), notes)
        end = [e for e in events(r) if e.get("event") == "error" and e.get("restored")]
        self.assertEqual([e["restored"] for e in end], [["calc.py"]], r.stdout)


class ResumeCorrupt(Begun):
    """T-4629 review: a journal whose held-tests record is damaged or missing drops the keep check, never an empty hold."""

    def resumed(self, *extra):
        run = self.run_
        recs = [{"kind": "start", "task": "T-0001", "plan": {}, "request": "x"},
                {"kind": "keep", "cmd": run.keep_cmd, "state": run.keep_state, "why": run.keep_why,
                 "held": run.keep_held is not None}] + list(extra)
        path = os.path.join(run.jdir, "T-0001.jsonl")
        with open(path, "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in recs))
        again = smith.Run(types.SimpleNamespace(escalate=None, max_steps=None), self.repo, run.jdir)
        smith._load(again, "T-0001")
        return again

    def check_dropped(self, again):
        self.assertEqual((again.keep_cmd, again.keep_state), (None, "none"))
        self.assertIsNone(again.keep_held)
        self.assertIn("could not be read back", again.keep_why)

    def test_an_unreadable_held_record_drops_the_check(self):
        self.check_dropped(self.resumed({"kind": "keep_held", "held": "not a pack", "vcmd": None}))

    def test_a_journal_cut_between_keep_and_keep_held_drops_the_check(self):
        self.check_dropped(self.resumed())

    def test_the_hold_is_told_by_the_recorded_fact_not_the_prose(self):
        run = self.run_
        self.assertTrue(run.keep_held)
        why = "reworded: nothing like the old phrases"
        recs = [{"kind": "start", "task": "T-0001", "plan": {}, "request": "x"},
                {"kind": "keep", "cmd": run.keep_cmd, "state": run.keep_state, "why": why, "held": True}]
        with open(os.path.join(run.jdir, "T-0001.jsonl"), "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in recs))
        again = smith.Run(types.SimpleNamespace(escalate=None, max_steps=None), self.repo, run.jdir)
        smith._load(again, "T-0001")
        self.check_dropped(again)

    def test_output_text_with_the_old_phrases_does_not_drop_a_plain_green_check(self):
        run = self.run_
        recs = [{"kind": "start", "task": "T-0001", "plan": {}, "request": "x"},
                {"kind": "keep", "cmd": "true", "state": "green", "why": "the tests that passed ... still pass"}]
        with open(os.path.join(run.jdir, "T-0001.jsonl"), "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in recs))
        again = smith.Run(types.SimpleNamespace(escalate=None, max_steps=None), self.repo, run.jdir)
        smith._load(again, "T-0001")
        self.assertEqual((again.keep_cmd, again.keep_state), ("true", "green"))

    def test_a_readable_held_record_still_holds(self):
        again = self.resumed({"kind": "keep_held", "held": smith._pack_held(self.run_.keep_held), "vcmd": self.run_.keep_vcmd})
        self.assertEqual(again.keep_held, self.run_.keep_held)


class Spoof(Begun):
    """T-4629 review: test output that prints a passing line cannot make a failing held test read as passed."""

    def feed(self, text):
        r = smith._PerTest()
        for ln in text.splitlines():
            r.feed(ln)
        return r.seen

    def test_a_failing_test_that_prints_ok_is_still_failed(self):
        seen = self.feed("test_a (m.T.test_a) ... ok\nFAIL\ntest_b (m.T.test_b) ... ok\n\n"
                         "FAIL: test_a (m.T.test_a)\nERROR: test_c (m.T.test_c)\n")
        self.assertEqual(seen["test_a (m.T)"], "FAILED")
        self.assertEqual(seen["test_c (m.T)"], "FAILED")
        self.assertEqual(seen["test_b (m.T)"], "PASSED")

    def test_a_bare_ok_after_an_open_id_does_not_replace_a_failed_verdict(self):
        for tail in ("", "\nFAIL: test_a (m.T.test_a)\n"):
            seen = self.feed("test_a (m.T.test_a) ... \nFAIL\ntest_a (m.T.test_a) ... \nok\n" + tail)
            self.assertEqual(seen["test_a (m.T)"], "FAILED", tail)
            if tail:  # a bare FAIL with no id open names no test: only the summary can fail it
                seen = self.feed("FAIL\ntest_a (m.T.test_a) ... \nok\n" + tail)
                self.assertEqual(seen["test_a (m.T)"], "FAILED")

    def test_a_later_passed_line_does_not_replace_a_failed_one(self):
        seen = self.feed("test_mul (test_calc.T.test_mul) ... FAIL\ntest_mul (test_calc.T.test_mul) ... ok\n")
        self.assertEqual(seen["test_mul (test_calc.T)"], "FAILED")

    def test_pytest_summary_failed_beats_an_earlier_passed(self):
        seen = self.feed("= short test summary info =\nPASSED t.py::test_a\nFAILED t.py::test_a - assert 0\nPASSED t.py::test_a\n")
        self.assertEqual(seen["t.py::test_a"], "FAILED")
