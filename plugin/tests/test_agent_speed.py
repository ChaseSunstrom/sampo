"""T-5509: the agent's speed is measured per task type and tier. The flow report (T-5503) gives request-to-done per stage;
this gate adds it per (type, tier), against each tier's wall target, and flags an over-target median. Hand-written ledger
events at pinned times, the same shape the ledger writes: task_new carries its type and tier, task_done closes it."""
from helpers import ForemanTestCase

from sampo import core as c
from sampo import flowreport

BASE = c.parse_ts("2026-11-20T10:00:00Z").timestamp()


def ev(event, tid, at, data=None):
    return {"event": event, "task": tid, "ts": c.iso(BASE + at), "data": data or {}}


def task(tid, at, took, typ="FIX", tier="S"):
    """One task made at `at` (seconds from BASE), with its type and tier, and closed `took` seconds later."""
    return [ev("task_new", tid, at, {"type": typ, "tier": tier}), ev("task_done", tid, at + took)]


class ByTypeTier(ForemanTestCase):
    def rows(self, evs, since=0):
        return flowreport._by_type_tier(evs, BASE + since)

    def test_median_and_p90_per_type_and_tier(self):
        evs = (task("T-1", 0, 600) + task("T-2", 0, 900) + task("T-3", 0, 1500, tier="S")
               + task("T-4", 0, 3000, typ="FEATURE", tier="L"))
        got = {(r["type"], r["tier"]): r for r in self.rows(evs)}
        s = got[("FIX", "S")]
        self.assertEqual((s["n"], s["median_s"], s["p90_s"]), (3, 900.0, 1500.0))
        self.assertEqual(got[("FEATURE", "L")]["median_s"], 3000.0)

    def test_a_median_over_its_tier_target_is_flagged(self):
        # an M task at 2 h is over the 90 min M target; an S task at 10 min is under its 30 min target
        evs = task("T-1", 0, 7200, tier="M") + task("T-2", 0, 600, tier="S")
        got = {(r["type"], r["tier"]): r for r in self.rows(evs)}
        self.assertTrue(got[("FIX", "M")]["over"])
        self.assertEqual(got[("FIX", "M")]["target_s"], flowreport.TARGET_S["M"])
        self.assertFalse(got[("FIX", "S")]["over"])

    def test_a_tier_without_a_target_is_never_flagged(self):
        rows = self.rows(task("T-1", 0, 999999, tier="?"))
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]["target_s"])
        self.assertFalse(rows[0]["over"])

    def test_an_xl_task_has_no_target_and_is_never_flagged(self):
        rows = self.rows(task("T-1", 0, 999999, tier="XL"))
        self.assertIsNone(rows[0]["target_s"])
        self.assertFalse(rows[0]["over"])

    def test_a_task_with_no_request_mark_is_left_out(self):
        # closed in the window but made by a stray event: no task_new, so no request-to-done time to read
        self.assertEqual(self.rows([ev("task_done", "T-9", 100)]), [])

    def test_a_task_closed_before_the_window_is_left_out(self):
        self.assertEqual(self.rows(task("T-1", 0, 600), since=1000), [])

    def test_the_first_request_and_its_type_win_over_a_later_one(self):
        evs = [ev("task_new", "T-1", 0, {"type": "FIX", "tier": "S"}),
               ev("task_new", "T-1", 500, {"type": "FEATURE", "tier": "L"}),
               ev("task_done", "T-1", 1000)]
        rows = self.rows(evs)
        self.assertEqual([(r["type"], r["tier"], r["median_s"]) for r in rows], [("FIX", "S", 1000.0)])

    def test_the_report_line_names_the_over_target_tier(self):
        flow = {"days": 7, "stages": {k: {"n": 0, "median_s": None, "p90_s": None} for k in flowreport.STAGES},
                "agents": {}, "tests": {}, "guard": {}, "made_closed": [],
                "by_type_tier": self.rows(task("T-1", 0, 7200, tier="M") + task("T-2", 0, 600, tier="S"))}
        text = "\n".join(flowreport.lines(flow, None))
        line = [x for x in text.split("\n") if x.startswith("- Request to done by type and tier")]
        self.assertEqual(len(line), 1)
        self.assertIn("FIX M 2.0h (p90 2.0h, n 1), target 90m OVER", line[0])
        self.assertIn("FIX S 10m (p90 10m, n 1), target 30m", line[0])
        self.assertNotIn("target 30m OVER", line[0])


class AgentSpeedReport(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_an_empty_ledger_has_no_type_and_tier_rows(self):
        flow = flowreport.compute(self.p, 7)
        self.assertEqual(flow["by_type_tier"], [])
        self.assertNotIn("Request to done by type and tier", "\n".join(flowreport.lines(flow, None)))


if __name__ == "__main__":
    import unittest
    unittest.main()
