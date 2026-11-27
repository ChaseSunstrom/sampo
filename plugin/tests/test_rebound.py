"""T-5989: a lint for a local name that a function rebinds after a closure (a nested def or lambda) reads it. The closure
reads whatever the name holds when it runs, so the later rebinding changes what it reads: the T-5984 shape, where
train._land_trains' `mine` was rebound over the one a waiting closure read, so the land stopped waiting for the checks
it started. Each lane was green alone: only the reading of the whole function shows it."""
import unittest

from helpers import ForemanTestCase  # noqa: F401 — puts plugin/lib on the path, as the other modules do
from sampo import rebound

FLAGGED = ("def land(xs):\n    mine = xs[0]\n    def wait():\n        return mine\n    mine = xs[1]\n    return wait\n")
LAMBDA = "def land(xs):\n    k = 1\n    f = lambda: k\n    k = 2\n    return f\n"
QUIET = "def land(xs):\n    mine = xs[0]\n    def wait():\n        return mine\n    return wait\n"  # never rebound
NOT_READ = "def land(xs):\n    mine = xs[0]\n    mine = xs[1]\n    return mine\n"  # rebound, but no closure reads it
SHADOWED = "def land(xs):\n    mine = 1\n    def wait(mine):\n        return mine\n    mine = 2\n    return wait\n"  # the closure's own name
BEFORE = "def land(xs):\n    mine = xs[0]\n    mine = xs[1]\n    def wait():\n        return mine\n    return wait\n"  # rebound first


class ReboundClosureRead(unittest.TestCase):
    def test_a_name_rebound_after_a_nested_def_reads_it_is_flagged(self):
        got = rebound.flagged(FLAGGED)
        self.assertEqual([name for name, *_ in got], ["mine"], got)
        name, closure_line, rebound_line = got[0][:3]
        self.assertEqual((closure_line, rebound_line), (3, 5), got)

    def test_a_name_rebound_after_a_lambda_reads_it_is_flagged(self):
        self.assertEqual([name for name, *_ in rebound.flagged(LAMBDA)], ["k"])

    def test_a_closure_reading_a_name_that_is_never_rebound_is_not_flagged(self):
        self.assertEqual(rebound.flagged(QUIET), [])

    def test_a_rebound_name_no_closure_reads_is_not_flagged(self):
        self.assertEqual(rebound.flagged(NOT_READ), [])

    def test_a_name_rebound_only_before_the_closure_is_not_flagged(self):
        self.assertEqual(rebound.flagged(BEFORE), [])

    def test_the_closures_own_parameter_of_the_same_name_is_not_flagged(self):
        self.assertEqual(rebound.flagged(SHADOWED), [])

    def test_scan_reports_the_file_and_the_line_of_the_closure(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "land.py")
            with open(path, "w") as f:
                f.write(FLAGGED)
            got = rebound.scan([path])
        self.assertEqual(len(got), 1, got)
        self.assertIn("land.py:3", got[0])
        self.assertIn("mine", got[0])

    def test_scan_names_a_file_with_a_nul_byte_and_goes_on_to_the_rest(self):  # review: ValueError aborted the scan
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            bad, good = os.path.join(d, "bad.py"), os.path.join(d, "land.py")
            with open(bad, "wb") as f:
                f.write(b"x = 1\x00\n")
            with open(good, "w") as f:
                f.write(FLAGGED)
            got = rebound.scan([bad, good])
        self.assertTrue(any(line.startswith(bad) and "cannot be read" in line for line in got), got)
        self.assertTrue(any("land.py:3" in line for line in got), got)


if __name__ == "__main__":
    unittest.main()
