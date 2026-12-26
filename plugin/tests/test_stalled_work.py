"""T-5231. A single actionable warning per live, quiet session or task and per period of silence."""
# map-links: plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/steward_stall.py
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import bus, core as c, lanes, selfcheck as sc, steward_stall as ss


real_watch = ss.stalled


def row(name, *, silence=3600, last=100, usual=60):
    return dict(id=name, kind_of="task" if name.startswith("T-") else "session",
                silent_s=silence, usual_s=usual, basis="history" if usual is not None else "default",
                threshold_s=1800, last_event="evidence", last_ts=c.iso(last))


def brief(name, proc="live", status="active", **meta):
    return SimpleNamespace(id=name, status=status, meta=dict(builder_proc=proc, builder=c.iso(1), **meta))


class StalledWork(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.rows = []
        self.briefs = []
        self.warn = mock.Mock()
        self.launch = mock.Mock()
        self.now = 1800000000
        self.lane_stalls = mock.Mock(return_value={"T-0003": 80})
        for patch in (mock.patch.object(ss, "stalled", return_value=self.rows),
                      mock.patch.object(ss, "live_session", side_effect=lambda sid: sid != "closed"),
                      mock.patch.object(lanes, "stalled", self.lane_stalls),
                      mock.patch.object(bus, "proc_state", side_effect=lambda rec: "alive" if rec == "live" else rec)):
            patch.start()
            self.addCleanup(patch.stop)

    def check(self):
        return sc.stalled_work(self.p, self.briefs, self.now)

    def act(self):
        sc.act(self.p, self.briefs, self.now, checks=(sc.stalled_work,), spawn=self.launch, tell=self.warn)
        self.now += 60

    def test_only_live_current_rows_with_one_recovery_each(self):
        self.rows.extend([row("session-a"), row("T-0001"), row("T-0002", usual=None),
                          row("closed"), row("recent", silence=1800), row("T-0003"), row("T-0004"),
                          row("T-0005"), row("T-0006"), row("T-0007"), row("T-0008"), row("T-0009")])
        self.briefs.extend([brief("T-0001", lane="here"), brief("T-0002", status="verifying"),
                            brief("T-0003", lane="there"), brief("T-0004", proc=None),
                            brief("T-0005", status="done"), brief("T-0006", proc="stopped"),
                            brief("T-0007", proc="unknown"), brief("T-0008", builder_returned=c.iso(80))])
        self.assertIn(sc.stalled_work, sc.CHECKS)
        hit = self.check()
        self.assertTrue(hit.tell)
        self.assertIsNone(hit.action)
        for text in ("session-a", "message", "3600s", "usual 60s", "threshold 1800s", "sampo lane recover T-0001",
                     "sampo task block T-0002", "usual unknown"):
            self.assertIn(text, hit)
        for ident in ("closed", "recent", *(f"T-{n:04d}" for n in range(3, 10))):
            self.assertNotIn(ident, hit)
        self.lane_stalls.assert_called_once()
        self.assertGreater(ss.stalled.call_args.args[1].top, ss.TAIL_LEDGER, "no row is cut before the filters")

    def test_duplicate_rows_or_increasing_silence_do_not_mask_new_or_reopened_stalls(self):
        self.rows.extend([row("first"), row("first")])
        self.act()
        self.rows[0]["silent_s"] += 60
        self.act()
        self.warn.assert_called_once()
        self.rows.append(row("second", last=80))
        self.act()
        self.assertEqual(self.warn.call_count, 2)
        self.assertIn("second", self.warn.call_args.args[1])
        self.assertNotIn("first", self.warn.call_args.args[1])
        self.rows[:] = [row("first", last=130)]
        self.act()
        self.assertEqual(self.warn.call_count, 3)
        self.launch.assert_not_called()
        self.lane_stalls.assert_not_called()
        self.assertEqual(len(list(c.ledger_events(self.p, ("self_tell",)))), 3)

    def test_a_relaunch_does_not_inherit_the_old_workers_long_silence(self):
        resumed = brief("T-0001", lane="here")
        resumed.meta["builder"] = c.iso(self.now - 10)
        self.rows.append(row("T-0001", last=self.now - 3600))
        self.briefs.append(resumed)
        self.assertIsNone(self.check())
        self.lane_stalls.assert_not_called()

    def test_a_temporary_lane_alert_or_missing_marker_does_not_repeat_the_same_stall(self):
        self.rows.extend([row("T-0001", last=self.now - 3600), row("session-b", last=self.now - 3600)])
        self.briefs.append(brief("T-0001", lane="here"))
        self.act()
        self.assertEqual(self.warn.call_count, 2)
        self.lane_stalls.return_value = {"T-0001": 65}
        with mock.patch.object(ss, "live_session", return_value=False):
            self.act()
        self.lane_stalls.return_value = {}
        self.act()
        self.assertEqual(self.warn.call_count, 2)
        self.rows[0]["last_ts"] = c.iso(self.now - 3100)
        self.act()
        self.assertEqual(self.warn.call_count, 3)

    def test_watch_reuses_briefs_and_excludes_parked_even_when_newer_than_the_brief(self):
        args = SimpleNamespace(top=25, task_states={"T-0001": "active", "T-0002": "active"})
        last = c.clock().timestamp() - 7200
        rows = {("task", "T-0001"): [(last, "resume_park")], ("task", "T-0002"): [(last, "evidence")],
                ("task", "T-0003"): [(last, "evidence")]}
        with mock.patch.object(ss, "streams", return_value=rows), mock.patch.object(c, "_task_paths") as scan:
            self.assertEqual([r["id"] for r in real_watch(self.p, args)], ["T-0002"])
        scan.assert_not_called()

    def test_nothing_live_no_alert_or_lane_walk(self):
        self.assertIsNone(self.check())
        self.rows.extend([row("closed"), row("T-0001")])
        self.briefs.append(brief("T-0001", proc="stopped"))
        self.assertIsNone(self.check())
        self.act()
        self.lane_stalls.assert_not_called()
        self.warn.assert_not_called()
        self.launch.assert_not_called()
