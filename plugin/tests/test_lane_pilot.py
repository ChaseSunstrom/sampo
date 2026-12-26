"""T-8288: a pilot's authority is its session-bound brief window, never an environment token."""
# map-links: plugin/lib/sampo/pilotsig.py plugin/lib/sampo/lanepilot.py plugin/lib/sampo/hooks.py
import os
from unittest import mock

from test_lanepilot import PilotCase

from sampo import core as c
from sampo import hooks, lanepilot, pilotsig


class PilotWindow(PilotCase):
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.b = c.find_brief(self.p, self.tid)
        self.lane_project = c.find_project(self.b.meta["lane"])
        self.b.meta["status"] = "done"
        c.save_brief(self.p, self.b)

    def gate(self, sid):
        with mock.patch.dict(os.environ, {"FOREMAN_DRIVE_TASK": self.tid}):
            return hooks._drive_lane_brief(self.lane_project, {"session_id": sid})

    def test_fix_token_only_the_current_session_can_use_or_close_its_window(self):
        self.assertIsNone(self.gate("waiting"))
        self.assertTrue(pilotsig.fix_window(self.p, self.tid, "waiting", 600))
        self.assertTrue(pilotsig.fix_window(self.p, self.tid, "replacement", 600))
        pilotsig.fix_window(self.p, self.tid, only="waiting")
        self.assertIsNone(self.gate("waiting"))
        self.assertIsNone(self.gate(""))
        brief = self.gate("replacement")
        self.assertEqual(brief.id, self.tid)
        self.assertNotIn("replacement", brief.meta[c.FIX_WINDOW])
        self.assertTrue(pilotsig.fix_window(self.p, self.tid, only="replacement"))
        self.assertIsNone(self.gate("replacement"))

    def test_fix_token_fix_round_uses_then_closes_its_window_on_error(self):
        seen = []

        def session(argv, cwd, env, pre=None):
            sid = argv[argv.index("--session-id") + 1]
            seen.append(sid)
            self.assertEqual(self.gate(sid).id, self.tid)
            raise OSError("fixture failure")

        with mock.patch.object(lanepilot, "_fix_mode", return_value="dontAsk"), \
                mock.patch.object(lanepilot, "_run_claude", side_effect=session):
            result = lanepilot.fix_round(self.p, self.b, ["F1 MEDIUM a.py:3 the check fails"], 1)
        self.assertIn("fixture failure", result)
        self.assertIsNone(self.gate(seen[0]))

    def test_fix_token_an_unrecordable_window_starts_no_session(self):
        with mock.patch.object(pilotsig, "fix_window", return_value=False), \
                mock.patch.object(lanepilot, "_fix_mode", return_value="dontAsk"), \
                mock.patch.object(lanepilot, "_run_claude") as session:
            result = lanepilot.fix_round(self.p, self.b, ["F1 MEDIUM a.py:3 the check fails"], 1)
        self.assertIn("fix window", result)
        session.assert_not_called()

    def test_fix_status_only_reviewable_lanes_and_runner_blocks_are_admitted(self):
        self.assertTrue(pilotsig.fix_window(self.p, self.tid, "review", 600))
        b = c.find_brief(self.p, self.tid)
        for status, reason, allowed in (
                ("done", "", True), ("planned", "", True), ("deferred", "", True), ("captured", "", True),
                ("blocked", "fm run: recovery cap", True), ("blocked", "owner paused work", False),
                ("dropped", "", False), ("unknown", "", False)):
            with self.subTest(status=status, reason=reason):
                b.meta["status"] = status
                if reason:
                    b.append_log("blocked: " + reason)
                c.save_brief(self.p, b)
                self.assertEqual(self.gate("review") is not None, allowed)
                self.assertIsNone(self.gate("different-session"))
