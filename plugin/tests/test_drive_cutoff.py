"""T-10756: the drive's Stop hook names a queued task as a lane only when `sampo lane brief` would take it: hooks.lanes_free
reads the weekly usage cutoff (lanes.weekly_cutoff_hold, the one function lanes._launch_holds reads too), so a Stop during a
land with the cutoff holding says it waits on the land and names no 'Start T-N' (2026-12-04: T-8613, T-8640, T-10234 each
turn ended in a lane the brief then refused)."""
# map-links: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/budget.py
import json
import os
import subprocess
import time
from unittest import mock

from test_hooks import HookCase, parse

from sampo import budget as bud
from sampo import core as c
from sampo import hooks
from sampo import lanes as slanes


class CutoffHold(HookCase):
    """lanes_free and the brief's own gate read one cutoff."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = self.project()

    def free(self, week, rate, p90=90.0):
        with mock.patch.object(bud, "weekly_rate", return_value=rate), \
                mock.patch.object(bud, "rate_limits", return_value={"seven_day": week}), \
                mock.patch.object(slanes, "brief_to_merge_p90", return_value=(p90, 20)), \
                mock.patch.object(c, "host_strain", return_value=False):
            return hooks.lanes_free([], self.p)

    def test_a_cutoff_that_would_refuse_a_new_lane_leaves_no_lane_free(self):
        self.assertFalse(self.free(97.0, 1.8), "100 min to the cap, under the 90 min p90 plus 30")

    def test_a_far_cap_leaves_the_lane_free(self):
        self.assertTrue(self.free(40.0, 0.1))

    def test_an_unknown_rate_or_reading_never_holds(self):
        self.assertTrue(self.free(97.0, None))
        self.assertTrue(self.free(None, 1.8))

    def test_the_hook_and_the_brief_read_one_function(self):
        with mock.patch.object(bud, "weekly_rate", return_value=1.8), \
                mock.patch.object(bud, "rate_limits", return_value={"seven_day": 97.0}), \
                mock.patch.object(slanes, "brief_to_merge_p90", return_value=(90.0, 20)):
            hold = slanes.weekly_cutoff_hold(self.p, "normal", None)
            self.assertIsNotNone(hold)
            left, rate, p90, n = hold
            self.assertAlmostEqual(left, 3 / 1.8)
            self.assertEqual((rate, p90, n), (1.8, 90.0, 20))
            self.assertIsNone(slanes.weekly_cutoff_hold(self.p, "urgent", None), "urgent work passes")
            self.assertIsNone(slanes.weekly_cutoff_hold(self.p, "normal", "lane/x"), "a resume passes")

    def test_a_lane_free_read_without_a_weekly_reading_scans_no_ledger_and_runs_no_process(self):
        def boom(*a, **k):
            raise AssertionError("the hook path scanned the ledger or ran a process")
        with mock.patch.object(bud, "weekly_rate", return_value=None), \
                mock.patch.object(bud, "rate_limits", return_value={}), \
                mock.patch.object(c, "ledger_events", boom), mock.patch.object(c, "host_strain", return_value=False), \
                mock.patch.object(subprocess, "run", boom), mock.patch.object(subprocess, "Popen", boom), \
                mock.patch.object(subprocess, "check_output", boom):
            self.assertIsNone(slanes.weekly_cutoff_hold(self.p, "normal", None))
            self.assertTrue(hooks.lanes_free([], self.p))

    def test_an_unreadable_reading_never_holds(self):
        with mock.patch.object(bud, "weekly_rate", side_effect=OSError("gone")), \
                mock.patch.object(c, "host_strain", return_value=False):
            self.assertTrue(hooks.lanes_free([], self.p))


class DriveDuringLandWithCutoff(HookCase):
    """A Stop during a land: with the cutoff holding the wait on the land is the whole reason; clear, the lane is named."""

    def stop(self, msg="Waiting on the land."):
        return parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg,
                                        "session_id": "sess-1"})) or {}

    def said(self, out):
        return (out.get("reason") or "") + " " + (out.get("systemMessage") or "")

    def usage(self, week, rate):
        """A week at `week` % that burns `rate` %/h: a snapshot the statusline wrote and the two samples of the last hour."""
        now = time.time()
        d = os.path.join(self.home, "state", "sessions")
        os.makedirs(d, exist_ok=True)
        resets = int(now + 86400)
        with open(os.path.join(d, "snap.json"), "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": week, "resets_at": resets}}}, f)
        with open(os.path.join(self.home, "state", "usage-samples.jsonl"), "w") as f:
            for ts, used in ((now - 3600, week - rate), (now, week)):
                f.write(json.dumps({"ts": round(ts, 1), "used": used, "resets": resets}) + "\n")

    def train(self):
        return c.lock(os.path.join(self.project().dir, "train"))

    def test_the_weekly_stop_never_spends_a_turn_starting_another_queued_feature(self):
        self.fm("init")
        first = self.task("Rewrite the parser", type_="FEATURE", tier="M", focus=False)
        self.task("Rewrite the UI", type_="FEATURE", tier="L", focus=False)
        self.usage(95.0, 1.8)
        for _ in range(2):
            reply = self.stop("Ready.")
            self.assertNotIn("decision", reply)
            self.assertIn("weekly usage 95%", self.said(reply))
            self.assertIn("reset", self.said(reply))
            self.assertNotIn(first, self.said(reply))
        self.usage(10.0, 0.1)
        self.assertIn(first, self.said(self.stop("Ready.")))

    def test_a_weekly_hold_names_a_landed_close_once_without_offering_another_start(self):
        self.fm("init")
        free = self.task("New feature", type_="FEATURE", focus=False)
        merged = self.task("Landed work", focus=False)
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m",
                        f"{merged}: delivered in a batch"], check=True, capture_output=True)
        self.usage(95.0, 1.8)
        first = self.said(self.stop("Ready."))
        self.assertIn(merged, first)
        self.assertIn("lane land --merged", first)
        self.assertNotIn(free, first)
        self.assertNotIn("decision", self.stop("Ready."))

    def test_an_explicit_weekly_opt_out_still_allows_the_drive(self):
        self.fm("init")
        tid = self.task("Explicit project setting", focus=False)
        c.update_meta(self.project(), pace_drops=False)
        self.usage(95.0, 1.8)
        self.assertIn(tid, self.said(self.stop("Ready.")))

    def test_the_cutoff_holding_names_no_lane_and_waits_on_the_land(self):
        self.fm("init")
        small = self.task("Small fix", focus=False)
        self.usage(97.0, 1.8)  # 100 min to the cap: the brief would refuse
        with self.train():
            text = self.said(self.stop())
        self.assertNotIn("Start", text)
        self.assertNotIn(small, text)
        self.assertNotIn("lane brief", text)
        self.assertIn("train holds the checkout", text)

    def test_the_cutoff_clear_the_lane_is_still_named(self):
        self.fm("init")
        small = self.task("Small fix", focus=False)
        self.usage(40.0, 0.1)
        with self.train():
            text = self.said(self.stop())
        self.assertIn(f"sampo lane brief {small}", text)
