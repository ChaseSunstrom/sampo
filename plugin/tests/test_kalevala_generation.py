"""A generation closes once with real per-tower grades and a recoverable record of what landed."""
import os
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import core as c, kalevala as k, kalevala_giant as giant, kalevala_landed as landed, measure


class Generation(GenerationCase):
    def events(self):
        return list(c.ledger_events(self.p, ["kalevala_landed"]))

    def test_floor_is_read_only_when_refusing_and_paused_or_stalled_towers_do_not_hold_it(self):
        r = k.gen(self.p)
        self.grade("memory", "graded", ["a"])
        old = k.load(self.p)
        before = {b.id: c.brief_revision(b.path) for b in c.load_briefs(self.p)}
        with self.assertRaises(ValueError) as exc:
            k.select(self.p, 1)
        self.assertIn("0.33", str(exc.exception))
        for name in ("efficiency", "problem-solving"):
            self.assertIn(r["milestones"][name], str(exc.exception))
        self.assertEqual(k.load(self.p), old)
        self.assertEqual(before, {b.id: c.brief_revision(b.path) for b in c.load_briefs(self.p)})
        for f in ("review.md", "select.md"):
            self.assertFalse(os.path.exists(os.path.join(k.home(self.p), "gen-1", f)))
        k.pause(self.p, "hold", "efficiency")
        rows = k.watch(self.p)["towers"]
        next(x for x in rows if x["name"] == "problem-solving")["state"] = "stalled"
        with mock.patch.object(k, "watch", return_value={"towers": rows}):
            k.select(self.p, 1)
        self.assertAlmostEqual(self.events()[0]["data"]["share"], 1/3)

    def test_step_then_select_recovers_a_cutoff_close_and_reports_the_actual_fraction(self):
        r = k.gen(self.p)
        for tower in ("memory", "efficiency"):
            self.grade(tower, "fresh", ["goal"])
        k.step(self.p, k=1, runner=lambda *a: 0)
        self.assertFalse(self.events())
        with mock.patch.object(landed, "close", side_effect=OSError("power lost")):
            with self.assertRaises(OSError):
                k.select(self.p, 1)
        g = k.load(self.p)["gens"]["1"]
        self.assertEqual(g["verdict"], "baseline")
        self.assertAlmostEqual(g["landed_share"], 2/3)
        self.assertIn("memory: done", self.file("gen-1", "review.md"))
        k.select(self.p, 1)
        k.select(self.p, 1)
        parent = c.find_brief(self.p, r["giant"])
        self.assertEqual(parent.status, "done")
        self.assertIn("baseline", parent.section("Log"))
        self.assertIn("memory", parent.section("Landed"))
        dropped = c.find_brief(self.p, r["milestones"]["problem-solving"])
        self.assertEqual(dropped.status, "dropped")
        self.assertIn("selected", dropped.section("Log"))
        self.assertEqual(len(self.events()), 1)
        self.assertEqual(self.events()[0]["data"]["landed"], 2)
        self.assertFalse(list(c.ledger_events(self.p, ["task_done"])))
        self.assertEqual(measure.summary(self.p, "generation-landed-share")["value"], .67)
        for bar, rc in [("0.6", 0), ("0.7", 1)]:
            self.assertEqual(self.fm("measure", "generation-landed-share", "--min", bar, check=False).returncode, rc)

    def test_automatic_select_records_refusal_and_recovers_when_a_grade_arrives(self):
        r = k.gen(self.p)
        for tower in r["set"]:
            k.pause(self.p, "pause", tower)
        result = k.step(self.p, k=1, runner=lambda *a: 0)
        self.assertIn("graded exam line", result["select_error"])
        self.assertIn("graded exam line", k.load(self.p)["steps"][-1]["select_error"])
        self.assertFalse(self.events())
        self.grade("efficiency", "late", [])
        self.assertEqual(k.step(self.p, k=1, runner=lambda *a: 0)["selected"]["gen"], 1)
        self.assertEqual(len(self.events()), 1)

    def test_no_giant_never_changes_a_task(self):
        with mock.patch.object(giant, "giant_task", side_effect=OSError("disk")):
            k.gen(self.p)
        self.grade("memory", "fresh", ["a"])
        self.assertEqual(k.select(self.p, 1)["verdict"], "baseline")
        self.assertFalse(self.events())
        self.assertFalse(c.load_briefs(self.p))
