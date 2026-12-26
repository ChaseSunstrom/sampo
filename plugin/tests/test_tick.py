"""T-5827, T-5828. Recover stopped work and group manual close instructions."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/pilotsig.py
import os
import unittest
from pathlib import Path
from unittest import mock

import helpers  # noqa: F401 (adds plugin/lib)
from test_lanepilot_trigger import PilotCase as TriggerPilotCase, TID

from sampo import core as c
from sampo import lanes, pilotsig


class UncommittedRecovery(TriggerPilotCase):
    """A stale builder stop cannot grant the pilot a lane another worker holds."""

    def setUp(self):
        super().setUp()
        lane = self.park(kind="refused")
        self.work = Path(lane, "unfinished.txt")
        self.work.write_text("pending edit", encoding="utf-8")
        b = c.find_brief(self.p, TID)
        b.meta.update(builder=c.now(), builder_proc="old")
        for key in ("lane_stop", "lane_stop_tip", "builder_returned"):
            b.meta.pop(key, None)
        c.save_brief(self.p, b)
        self.state = {"old": "stopped"}
        self.enterContext(mock.patch("sampo.bus.proc_state", side_effect=self.state.get))
        self.enterContext(mock.patch.object(lanes, "_usage_wall", return_value=None))
        self.enterContext(mock.patch.object(pilotsig, "claude_found", return_value=True))
        self.start = self.enterContext(mock.patch.object(pilotsig, "_start", return_value=mock.Mock(pid=os.getpid())))
        self.background()

    def worker(self, state):
        b = c.find_brief(self.p, TID)
        b.meta["worker_proc"] = "replacement"
        self.state["replacement"] = state
        c.save_brief(self.p, b)

    def test_a_stopped_builder_is_recovered_once_its_replacement_worker_has_stopped(self):
        self.assertEqual(lanes.stop_causes(self.p)[TID][0], "uncommitted")
        for state in ("alive", "unknown"):
            self.worker(state)
            self.assertEqual(pilotsig.tick(self.p), [], state)
            self.start.assert_not_called()
            self.assertFalse(self.meta("pilot_pid"))
        self.worker("stopped")
        self.assertEqual(pilotsig.tick(self.p), [os.getpid()])
        self.assertEqual(pilotsig.tick(self.p), [])
        self.start.assert_called_once()
        self.assertEqual(self.start.call_args.args[0][-3:], ["sampo.pilotsig", TID, "resolve"])
        self.assertEqual(self.work.read_text(encoding="utf-8"), "pending edit")

    def test_recovery_reads_never_relaunch_a_stopped_uncommitted_builder(self):
        self.assertEqual(lanes.stop_causes(self.p)[TID][0], "uncommitted")
        lanes._recovery_line(self.p, c.load_briefs(self.p), True)
        lanes.recovery_line(self.p, c.load_briefs(self.p), False)
        self.start.assert_not_called()
        self.assertFalse(self.meta("pilot_pid"))

    def test_a_detached_pilot_yields_before_planning_for_a_lane_now_owned_by_a_worker(self):
        self.claim(os.getpid())
        self.worker("unknown")
        with mock.patch.object(pilotsig, "plan", side_effect=AssertionError("the worker owns this lane")):
            self.assertEqual(pilotsig.resolve_run(self.p, TID)["outcome"], "none")
        self.assertFalse(self.meta("pilot_pid"))
        self.assertFalse(self.meta("resolves"))

    def takeover(self):
        original = pilotsig.plan

        def plan(p, b):
            result = original(p, b)
            self.assertEqual(result[2], "uncommitted")
            self.worker("alive")
            return result

        return mock.patch.object(pilotsig, "plan", side_effect=plan)

    def test_a_new_worker_wins_the_race_between_the_plan_and_the_pilot_claim(self):
        with self.takeover() as plan:
            self.assertEqual(pilotsig.tick(self.p), [])
        plan.assert_called_once()
        self.start.assert_not_called()
        self.assertFalse(self.meta("pilot_pid"))

    def test_a_new_worker_before_the_detached_try_costs_no_attempt(self):
        self.claim(os.getpid())
        with self.takeover() as plan, mock.patch.object(pilotsig, "_headless", side_effect=AssertionError("second builder")):
            self.assertEqual(pilotsig.resolve_run(self.p, TID)["outcome"], "none")
        plan.assert_called_once()
        self.assertFalse(self.meta("pilot_pid"))
        self.assertFalse(self.meta("resolves"))
        self.start.assert_not_called()


class HandCloseGrouping(unittest.TestCase):
    """T-6821 step 4 (T-5828): the hand-close leftovers print one group line per reason, with the count, the ids and the
    command that clears them (filled for the first id), then the per-lane lines. Built by T-5516 (train._hand_close_lines);
    pinned here so the grouping cannot quietly fall back to one line per lane."""

    def lines(self, left):
        from sampo import train
        return train._hand_close_lines(left)

    def test_lanes_with_the_same_reason_group_under_one_line_with_the_clearing_command(self):
        out = self.lines([("T-0001", "no audit recorded"), ("T-0002", "no audit recorded")])
        self.assertEqual(out[0], "  hand close group (2) no audit recorded: T-0001, T-0002 (clear with: "
                                 'sampo task audit T-0001 <lens> "<what you checked>" "<result>", once for each id)')

    def test_an_unknown_reason_groups_by_its_text_with_shas_and_ids_blanked(self):
        out = self.lines([("T-0005", "merge conflict at abc1234 in T-0005"),
                          ("T-0009", "merge conflict at def5678 in T-0009")])
        groups = [ln for ln in out if ln.startswith("  hand close group")]
        self.assertEqual(len(groups), 1, out)
        self.assertIn("(2) merge conflict at <sha> in <id>: T-0005, T-0009", groups[0])
        self.assertIn("sampo focus T-0005; sampo task finish T-0005", groups[0])

    def test_the_per_lane_lines_follow_the_group_lines(self):
        out = self.lines([("T-0001", "no audit recorded"), ("T-0002", "audits predate the lane tip")])
        self.assertEqual([ln.split(":")[0] for ln in out[:2]],
                         ["  hand close group (1) no audit recorded", "  hand close group (1) audits predate the lane tip"])
        self.assertEqual(out[2:], ["  hand close T-0001: no audit recorded (then sampo focus T-0001; sampo task finish T-0001)",
                                   "  hand close T-0002: audits predate the lane tip (then sampo focus T-0002; sampo task finish T-0002)"])


if __name__ == "__main__":
    unittest.main()
