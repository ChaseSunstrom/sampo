#!/usr/bin/env python3
# T-7910: a brief whose verify is `sampo smoke` in a repo with no smoke target can never pass there (T-3731, T-3739 closed
# with 'nothing to check yet'): the plan gate refuses it at brief time and names a command that runs, instead.
import json

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import core as c


class SmokeStep(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def gaps(self, ac, root=True, step="show it"):
        args = ["task", "new", "Show the page", "--type", "FEATURE", "--tier", "S", "--ac", ac, "--step", step]
        tid = json.loads(self.fm(*args, "--json").stdout)["id"]
        b = c.find_brief(self.p, tid)
        return c.plan_gaps(b, c.effective_autonomy(self.p), self.repo if root else None)

    def test_a_smoke_verify_with_no_target_is_refused_at_brief_time(self):
        gaps = self.gaps("the page loads :: sampo smoke")
        self.assertTrue(any("criterion 1" in g and "no smoke target" in g for g in gaps), gaps)
        self.assertTrue(any("fm smoke set web" in g for g in gaps), gaps)  # the fix named, not only the refusal

    def test_fm_smoke_is_judged_the_same_way(self):
        self.assertTrue(any("no smoke target" in g for g in self.gaps("the page loads :: fm smoke")))

    def test_a_smoke_verify_with_a_target_is_no_gap(self):
        self.fm("smoke", "set", "cmd", "true")
        self.assertEqual([g for g in self.gaps("the page loads :: sampo smoke") if "smoke" in g], [])

    def test_a_runnable_verify_is_no_gap(self):
        self.assertEqual([g for g in self.gaps("the page loads :: true") if "smoke" in g], [])

    def test_a_step_that_runs_sampo_smoke_with_no_target_is_refused_too(self):
        # T-7910: the brief carries the smoke step itself, not only its verify
        gaps = self.gaps("the page loads :: true", step="sampo smoke")
        self.assertTrue(any("step 1" in g and "no smoke target" in g for g in gaps), gaps)

    def test_a_step_that_is_prose_is_no_gap(self):
        self.assertEqual([g for g in self.gaps("the page loads :: true", step="open the page") if "smoke" in g], [])

    def test_without_a_root_nothing_is_judged(self):
        # no project to read a target from: the gate says nothing rather than guessing one
        self.assertEqual([g for g in self.gaps("the page loads :: sampo smoke", root=False) if "smoke" in g], [])


if __name__ == "__main__":
    import unittest
    unittest.main()
