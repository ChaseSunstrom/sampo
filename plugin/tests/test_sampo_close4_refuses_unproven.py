"""T-7289: `sampo close4` never runs `sampo task finish` when `sampo task prove` fails: the close stops at the proof with
its exit status, and the finish call is not made."""
import unittest

import os
import re

from helpers import ForemanTestCase
from sampo import close4


class RefusesUnproven(unittest.TestCase):
    def test_finish_is_never_called_when_prove_fails(self):
        calls = []

        def runner(argv):
            calls.append(argv)
            return 2 if argv[:2] == ["task", "prove"] else 0  # prove.py: 2 means not proven

        rc, failed = close4.run_chain(close4.chain("T-1", "python3 plugin/tests/run.py test_x", ["--audit", "a"]), runner)
        self.assertEqual(rc, 2)
        self.assertEqual(failed[:2], ["task", "prove"])
        self.assertFalse(any(argv[:2] == ["task", "finish"] for argv in calls))

    def test_a_red_prove_with_a_zero_status_is_still_not_a_finish(self):
        # the chain's own gate: finish follows prove only on prove's exit 0, whatever the output says
        calls = []

        def runner(argv):
            calls.append(argv)
            return 1 if argv[:2] == ["task", "prove"] else 0

        rc, _ = close4.run_chain(close4.chain("T-1", "python3 plugin/tests/run.py test_x", []), runner)
        self.assertNotEqual(rc, 0)
        self.assertNotIn(["task", "finish", "T-1"], [argv[:3] for argv in calls])


class WholeClose(ForemanTestCase):  # T-14039: evidence, review and finish in one call, in that order
    def test_the_steps_run_in_order_and_a_failed_review_stops_before_the_finish(self):
        steps = close4.chain("T-1", "true", ["--audit", "a"], steps=[1, 2], review=True)
        self.assertEqual([" ".join(s[:2]) for s in steps], ["focus T-1", "task evidence", "task evidence", "task prove", "audit run",
                                                           "task finish", "task show"])
        calls = []
        rc, failed = close4.run_chain(steps, lambda argv: calls.append(argv) or int(argv[:2] == ["audit", "run"]))
        self.assertEqual((rc, failed), (1, ["audit", "run", "T-1"]))
        self.assertNotIn(["task", "finish"], [a[:2] for a in calls])

    def test_the_verb_takes_the_steps_and_the_review(self):
        self.fm("init")
        out = self.fm("close4", "T-0001", "--run", "true", "--step", "1", "--review", "--dry-run", "--", "--audit", "a read").stdout
        self.assertEqual([line.split(" --")[0] for line in out.splitlines()],
                         ["sampo focus T-0001", "sampo task evidence T-0001", "sampo task prove T-0001", "sampo audit run T-0001",
                          "sampo task finish T-0001", "sampo task show T-0001"])


class RefusesUnprovenCli(ForemanTestCase):
    """The real sampo: a red proof stops the close with its exit status, and the task is not marked done."""

    def test_a_red_proof_leaves_the_task_open(self):
        self.fm("init")
        made = self.fm("task", "new", "close me", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        tid = re.search(r"T-\d{4}", made.stdout).group(0)
        out = self.fm("close4", tid, "--run", "false", "--", "--audit", "a read", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("stopped at", out.stderr)
        self.assertNotIn("task finish", out.stderr)
        paths = [os.path.join(d, f) for root in (self.repo, self.home) for d, _, fs in os.walk(root)
                 for f in fs if f.startswith(tid + "-")]
        self.assertTrue(paths)
        for p in paths:
            with open(p, encoding="utf-8") as f:
                self.assertNotIn("status: done", f.read())


if __name__ == "__main__":
    unittest.main()
