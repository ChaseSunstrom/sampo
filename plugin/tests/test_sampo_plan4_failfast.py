"""T-7288: a failing middle call stops `sampo plan4` with a nonzero exit, and no later call runs: the steps and the log stay as
they were, and the sections the chain would have set after the failure stay empty."""
import json
import unittest

import helpers  # noqa: F401
from helpers import ForemanTestCase
from sampo import core as c


class FailFast(ForemanTestCase):
    def new_task(self):
        r = self.fm("task", "new", "Plan4 failfast fixture", "--type", "FIX", "--tier", "S", "--raw", "failfast",
                    "--ac", "alpha works :: python3 -c 'print(1)'", "--step", "do it", "--json")
        return json.loads(r.stdout)["id"]

    def test_a_failing_middle_call_stops_the_chain(self):
        tid = self.new_task()
        # the chain runs criterion 1's edit, then criterion 9's (there is none: it fails), then the rest
        r = self.fm("plan4", tid, "--verify", "1=python3 -c 'print(1)'", "--verify", "9=python3 -c 'print(9)'",
                    "--section", "Approach=Option A: use what exists. Choice A (80%).",
                    "--step", "must not run", "--log", "must not be logged", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual([s.text for s in b.steps()], ["do it"])
        self.assertNotIn("must not be logged", b.section("Log"))
        self.assertEqual(b.section("Approach").strip(), "", "a section after the failure was set")

    def test_a_malformed_flag_runs_no_call_at_all(self):
        """Checked before the first call: a bad N=CMD, a verify with no =, or an empty log line runs nothing."""
        tid = self.new_task()
        for bad in (["--verify", "x=python3 -c 'print(1)'", "--step", "must not run"],
                    ["--verify", "1", "--step", "must not run"],
                    ["--step", "must not run", "--log", ""]):
            with self.subTest(args=bad):
                r = self.fm("plan4", tid, *bad, check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                b = c.find_brief(c.find_project(self.repo), tid)
                self.assertEqual([s.text for s in b.steps()], ["do it"])

    def test_the_failure_is_named_with_the_call_that_failed(self):
        tid = self.new_task()
        r = self.fm("plan4", tid, "--verify", "9=python3 -c 'print(9)'", "--step", "must not run", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("plan4", r.stdout + r.stderr)
        self.assertIn("9", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
