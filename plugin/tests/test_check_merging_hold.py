"""T-9631: the affected-check hold (train._lane_hold -> train._unchecked) must hold a reviewed lane that has no passing
affected run at its tip, through the real `sampo lane land` path. LandCase.lane records a clean affected run for every
lane unless `checked=False`, so the hold's own test passes checked=False; the control lane keeps the stub and must land.
A test that breaks the affected-check hold goes red."""
# map-links: plugin/lib/sampo/train.py
import os

from test_lane_land import OLD, LandCase


class MergingHold(LandCase):
    def test_a_reviewed_lane_with_no_affected_run_is_held_and_nothing_lands(self):
        tid = self.lane(1, "a.txt", when=OLD, checked=False)  # reviewed at its tip, no affected run on record
        self.audited(tid)
        self.returned(tid, "Lane 1")
        r = self.land(check=False)
        out = r.stdout + r.stderr
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")), out)
        self.assertIn("held: no passing affected check at its tip", out)
        self.assertEqual(self.gate_runs(), 0, "a held lane costs no gate run")

    def test_a_clean_affected_run_at_the_tip_lets_the_same_lane_land(self):  # control: the stub is on, so this is green
        tid = self.lane(1, "a.txt", when=OLD)
        self.audited(tid)
        self.returned(tid, "Lane 1")
        self.land()
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), "the lane with a clean run lands")
