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
