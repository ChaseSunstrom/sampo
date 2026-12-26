"""T-7289: a step that fails stops `sampo close4` with a nonzero exit, and no later call is made: a focus that fails never
proves, and a proof that fails never finishes."""
import unittest

import helpers  # noqa: F401 (puts plugin/lib on sys.path)
from sampo import close4


def failing_at(index, code=1):
    """A runner whose call number `index` (0-based) exits `code`; every other call exits 0; calls are recorded."""
    calls = []

    def runner(argv):
        calls.append(argv)
        return code if len(calls) - 1 == index else 0

    return runner, calls


class FailFast(unittest.TestCase):
    def test_a_failed_proof_stops_the_chain(self):
        runner, calls = failing_at(1)  # focus ok, prove fails
        rc, failed = close4.run_chain(close4.chain("T-1", "python3 x", ["--audit", "a"]), runner)
        self.assertEqual(rc, 1)
        self.assertEqual(failed[:2], ["task", "prove"])
        self.assertEqual(len(calls), 2)

    def test_a_failed_focus_stops_before_anything_else(self):
        runner, calls = failing_at(0, code=3)
        rc, failed = close4.run_chain(close4.chain("T-1", "python3 x", []), runner)
        self.assertEqual(rc, 3)
        self.assertEqual(failed, ["focus", "T-1"])
        self.assertEqual(len(calls), 1)

    def test_a_failed_finish_is_the_last_call_and_its_status_is_kept(self):
        runner, calls = failing_at(2, code=4)  # focus, prove ok; finish refused
        rc, failed = close4.run_chain(close4.chain("T-1", "python3 x", ["--audit", "a"]), runner)
        self.assertEqual(rc, 4)
        self.assertEqual(failed[:2], ["task", "finish"])
        self.assertEqual(len(calls), 3)  # no task show after a refused finish


if __name__ == "__main__":
    unittest.main()
