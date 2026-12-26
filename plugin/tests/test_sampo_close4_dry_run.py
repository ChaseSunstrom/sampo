"""T-7289: `sampo close4 ID --run CMD --dry-run` prints the chain it would run (focus, task prove, task finish, task show)
with the finish flags after `--`, and writes nothing: the task's file is byte-for-byte what it was, and it stays open."""
import os
import re

from helpers import ForemanTestCase


class DryRun(ForemanTestCase):
    def test_dry_run_prints_the_chain_and_writes_nothing(self):
        self.fm("init")
        made = self.fm("task", "new", "close me", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        tid = re.search(r"T-\d{4}", made.stdout).group(0)
        paths = [os.path.join(d, f) for root in (self.repo, self.home) for d, _, fs in os.walk(root)
                 for f in fs if f.startswith(tid + "-")]  # the task's own file, wherever this build keeps it
        self.assertTrue(paths, "no file for the task to compare")
        before = {p: open(p, "rb").read() for p in paths}
        out = self.fm("close4", tid, "--run", "python3 plugin/tests/run.py test_x", "--dry-run",
                      "--", "--audit", "a read of the change")
        self.assertIn("focus " + tid, out.stdout)
        self.assertIn(f"task prove {tid} --run", out.stdout)
        self.assertIn(f"task finish {tid} --audit", out.stdout)
        for p in paths:  # no focus, prove or finish was written: the task's file did not change
            self.assertEqual(open(p, "rb").read(), before[p])


if __name__ == "__main__":
    import unittest
    unittest.main()
