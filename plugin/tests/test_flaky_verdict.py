"""T-4488: a gate that fails once and then passes is "flaky" only when its failing tests are green when run alone, twice
(the brief's second alone run), and the verdict says so ("green alone 2 of 2, load L") and is logged on the lane's
ledger. A second alone red is a failure; the whole gate is not rerun for a red whose names are known.
run.py's override_prefixes() says so on stderr when core.py's TEST_OVERRIDES can't be read."""
import contextlib
import io
import json
import os
import tempfile
import unittest

from helpers import ForemanTestCase

SLOW = {"FOREMAN_SLOW_GATE": "0"}  # the alone reruns are for a slow gate only (T-1678): every gate counts as slow here

# each run of this module appends one line to a counter file; the first run (the whole gate) fails, later ones pass
FLAKY = '''import os, unittest

COUNT = {count!r}
FAIL_ON = {fail_on!r}


class T(unittest.TestCase):
    def test_it(self):
        n = len(open(COUNT).read().split()) if os.path.exists(COUNT) else 0
        with open(COUNT, "a") as f:
            f.write("x\\n")
        self.assertNotIn(n, FAIL_ON, "red on run %d" % n)
'''


class FlakyVerdict(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.count = os.path.join(self.tmp, "runs")

    def write_module(self, fail_on):
        with open(os.path.join(self.repo, "flaky_test.py"), "w") as f:
            f.write(FLAKY.format(count=self.count, fail_on=fail_on))

    def runs(self):
        if not os.path.exists(self.count):
            return 0
        with open(self.count) as f:
            return len(f.read().split())

    def test_rerun_alone_only_twice_then_green_is_flaky_with_the_verdict_logged(self):
        from sampo import core as c
        self.fm("init")
        self.write_module(fail_on=(0,))
        self.fm("check", "add", "python3 -m unittest -q flaky_test")
        out = self.fm("check", check=False, env=SLOW).stdout
        # the whole gate (1 run of the test), then the failing test's name rerun twice: the narrow form keeps the
        # module argument (T-1678 shape), so each alone rerun runs the test once by module and once by name
        self.assertEqual(self.runs(), 5)
        self.assertIn("green alone 2 of 2", out)
        self.assertIn("load ", out)
        verdicts = [e for e in c.ledger_tail(c.find_project(self.repo), 200) if e.get("event") == "flaky_verdict"]
        self.assertEqual(len(verdicts), 1)
        self.assertIn("green alone 2 of 2", json.dumps(verdicts[0]["data"]))

    def flakes(self, *names):
        """One full check for each name (a class, or a whole FAIL line): the whole gate fails on that test alone, and passes
        whatever is named to it."""
        with open(os.path.join(self.repo, "run.py"), "w") as f:
            f.write("import sys\nif sys.argv[1:]:\n    print('Ran 1 test\\n\\nOK')\n    sys.exit(0)\n"
                    f"name = open({self.count!r}).read()\n"
                    "print(name if ' ' in name else f'FAIL: test_x ({name}.test_x)')\n"
                    "print('Ran 9 tests\\n\\nFAILED (failures=1)')\nsys.exit(1)\n")
        self.fm("init")
        self.fm("check", "add", "python3 run.py")
        out = []
        for name in names:
            with open(self.count, "w") as f:
                f.write(name)
            out.append(self.fm("check", "--fresh", env=SLOW, check=False))
        return out

    def test_three_tests_that_each_failed_once_are_three_flakes_not_one_race(self):
        # T-14727: the count was the gate's, so on a suite of 38,000 tests any third flake within 20 checks was a failure
        self.assertEqual([p.returncode for p in self.flakes("a.A", "b.B", "c.C", "d.D")], [0, 0, 0, 0])

    def test_the_same_test_failing_first_a_third_time_is_a_failure(self):
        runs = self.flakes("a.A", "b.B", "a.A", "a.A")
        self.assertEqual([p.returncode for p in runs], [0, 0, 0, 1], runs[-1].stdout)
        self.assertIn("flaky again", runs[-1].stdout)
        from sampo import core as c
        verdicts = [e for e in c.ledger_tail(c.find_project(self.repo), 200) if e["event"] == "flaky_verdict"]
        self.assertEqual(len(verdicts), 4, "the run it failed counts too, or the race passes again once the first two are old")

    def test_a_class_and_its_method_are_the_same_test(self):  # T-14727, review
        runs = self.flakes("a.A", "ERROR: setUpClass (a.A)", "a.A")
        self.assertEqual([p.returncode for p in runs], [0, 0, 1], runs[-1].stdout)
        self.assertEqual(self.flakes("a.AB", "a.ABC")[-1].returncode, 0, "a longer name is another class")

    def test_a_module_the_gate_itself_names_is_no_test_that_failed(self):  # T-14727, review
        from sampo import cli, core as c
        self.fm("init")
        p, gate = c.find_project(self.repo), "python3 -m unittest test_calc"
        for name in ("test_calc.T.test_a", "test_calc.T.test_b"):
            c.log_event(p, "flaky_verdict", data={"gate": gate, "alone": f"{gate} {name}"})
        self.assertEqual([cli._flaky_count(p, gate, [f"test_calc.T.test_{x}"]) for x in "abc"], [1, 1, 0])

    def test_a_race_that_hits_another_test_each_time_is_a_failure_from_the_sixth(self):  # T-14727, review
        runs = self.flakes(*(f"{x}.T" for x in "abcdef"))
        self.assertEqual([p.returncode for p in runs], [0, 0, 0, 0, 0, 1], runs[-1].stdout)
        self.assertIn("6 of the last 20", runs[-1].stdout)

    def test_rerun_alone_only_second_alone_red_is_a_failure(self):
        self.fm("init")
        # run 0 is the whole gate; runs 1-2 are the first alone rerun (module, then name), green; 3 is the second: red
        self.write_module(fail_on=(0, 3))
        self.fm("check", "add", "python3 -m unittest -q flaky_test")
        res = self.fm("check", check=False, env=SLOW)
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(self.runs(), 5)
        self.assertNotIn("green alone 2 of 2", res.stdout)

    def test_a_fast_gate_red_is_rerun_whole_not_alone(self):
        # T-4488 review: the alone rerun is for slow gates only; a fast gate's red reruns the whole gate once
        self.fm("init")
        self.write_module(fail_on=(0,))
        self.fm("check", "add", "python3 -m unittest -q flaky_test")
        out = self.fm("check", check=False).stdout
        self.assertEqual(self.runs(), 2, "the whole gate, then the whole gate once more: no alone reruns")
        self.assertIn("failed, then passed on a rerun", out)
        self.assertNotIn("green alone", out)

    def test_a_flaky_gate_prints_the_first_runs_count_and_names_the_retried_tests(self):
        # T-14706: the module has 3 tests; the alone rerun is module + name, so the retry's own count is 4 ("Ran 4 tests").
        # The summary must stay the first run's "Ran 3 tests", and the note must name the retried test
        self.fm("init")
        with open(os.path.join(self.repo, "flaky_test.py"), "w") as f:
            f.write(FLAKY.format(count=self.count, fail_on=(0,)) + "\n\nclass Pad(unittest.TestCase):\n"
                    "    def test_a(self):\n        pass\n\n    def test_b(self):\n        pass\n")
        self.fm("check", "add", "python3 -m unittest -q flaky_test")
        out = self.fm("check", check=False, env=SLOW).stdout
        self.assertIn("Ran 3 tests", out, "the first run's own count line is the summary")
        self.assertNotIn("Ran 4 tests", out, "the retry's count replaced the whole run's")
        self.assertIn("green alone 2 of 2", out)
        self.assertRegex(out, r"flaky: its 1 failing test\(s\) flaky_test\.T\.test_it green alone", "the note names the retried test")


class OverridePrefixes(unittest.TestCase):
    """T-4488: run.py's override_prefixes() says so on stderr when core.py's TEST_OVERRIDES can't be read, instead of
    returning () silently (the test-env scrub then keeps no names)."""

    def setUp(self):
        import run as runner
        self.runner = runner
        self.saved = (runner.HERE, runner._OVERRIDES)
        self.addCleanup(self.restore)

    def restore(self):
        self.runner.HERE, self.runner._OVERRIDES = self.saved

    def probe(self, here):
        self.runner.HERE, self.runner._OVERRIDES = here, None
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            got = self.runner.override_prefixes()
        return got, err.getvalue()

    def test_override_prefixes_warns_when_core_py_is_missing(self):
        with tempfile.TemporaryDirectory() as d:
            got, err = self.probe(os.path.join(d, "tests"))
        self.assertEqual(got, ())
        self.assertIn("core.py unreadable", err)
        self.assertIn("not scrubbed", err)

    def test_override_prefixes_warns_when_the_line_changes_shape(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "tests"))
            os.makedirs(os.path.join(d, "lib", "sampo"))
            with open(os.path.join(d, "lib", "sampo", "core.py"), "w") as f:
                f.write("TEST_OVERRIDES = [\"FM_STALL\"]\n")  # a list, not the tuple the runner reads
            got, err = self.probe(os.path.join(d, "tests"))
        self.assertEqual(got, ())
        self.assertIn("no TEST_OVERRIDES line matches", err)

    def test_override_prefixes_is_silent_and_reads_the_names_when_core_py_is_right(self):
        got, err = self.probe(self.runner.HERE)
        self.assertIn("FM_STALL", got)
        self.assertEqual(err, "")
