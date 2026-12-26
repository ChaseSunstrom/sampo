"""A tower plan belongs to the Kalevala driver from its very first write."""
import json
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import big, cli, core as c, kalevala as k, kalevala_giant as giant


class GiantRun(GenerationCase):
    def test_generation_expands_once_and_keeps_the_session_queue_accurate(self):
        self.grade("memory", "opening", ["a"])
        res = json.loads(self.fm("kalevala", "gen", "--json").stdout)
        parent = c.find_brief(self.p, res["giant"])
        self.assertEqual(parent.meta["driver"], "kalevala")
        self.assertIn("kalevala step", parent.steps()[0].text)
        self.assertIn("kalevala select 1", parent.steps()[0].text)
        self.assertEqual(len(big.kids_of(self.p, parent)), len(res["set"]))
        kids = giant.expand(self.p, 1)
        self.assertEqual(set(kids), set(res["set"]))
        for name, tid in kids.items():
            b = c.find_brief(self.p, tid)
            self.assertEqual(b.meta["driver"], "kalevala")
            self.assertEqual(b.meta["tower"], name)
            self.assertEqual(b.meta["tower_run"], "opening" if name == "memory" else "none")
            self.assertIn("kalevala step", b.steps()[0].text)
        self.assertEqual(len(c.load_briefs(self.p)), 4)
        self.assertIsNone(c.next_for(self.p, checks=False)[0])
        regular = cli._create(self.p, "normal work", "FEATURE", "S", "planned")
        briefs = c.load_briefs(self.p)
        self.assertEqual([b.id for b in c.order_queue(briefs)[0]], [regular.id])
        self.assertEqual(c.prompt_state(self.p, briefs)["queue"], [regular.id])
        self.assertEqual(c.next_for(self.p, checks=False)[0].id, regular.id)

    def test_retry_after_expansion_failure_keeps_opening_run_and_parent(self):
        self.grade("memory", "opening", ["a"])
        with mock.patch.object(big, "task_expand", side_effect=OSError("interrupted")):
            res = k.gen(self.p)
        self.assertTrue(res["giant"])
        self.assertIn("interrupted", c.find_brief(self.p, res["giant"]).section("Log"))
        self.grade("memory", "new", ["b"])
        kids = giant.expand(self.p, 1)
        self.assertEqual(c.find_brief(self.p, kids["memory"]).meta["tower_run"], "opening")

    def test_step_requires_new_run_and_does_not_inflate_closes(self):
        self.grade("memory", "before", ["a"])
        res = k.gen(self.p)
        kids = res["milestones"]
        k.pause(self.p, "waiting on resources", "efficiency")
        self.grade("memory", "before", ["a"])
        old = k.load(self.p)
        k.step(self.p, k=1, dry_run=True)
        self.assertEqual(k.load(self.p), old)
        self.assertEqual(c.find_brief(self.p, kids["efficiency"]).status, "planned")
        k.step(self.p, k=1, runner=lambda *a: 0)
        blocked = c.find_brief(self.p, kids["efficiency"])
        self.assertEqual(blocked.status, "blocked")
        self.assertIn("waiting on resources", blocked.section("Log"))
        self.assertEqual(c.find_brief(self.p, kids["memory"]).status, "planned")
        k.resume(self.p, "efficiency")
        self.grade("memory", "after", ["b", "c"])
        k.step(self.p, k=1, runner=lambda *a: 0)
        self.assertEqual(c.find_brief(self.p, kids["efficiency"]).status, "planned")
        landed = c.find_brief(self.p, kids["memory"])
        self.assertEqual(landed.status, "done")
        self.assertIn("after", landed.section("Log"))
        self.assertIn("2 closed", landed.section("Log"))
        self.assertEqual(giant.advance(self.p, k.watch(self.p)["towers"]), [])
        rows = list(c.ledger_events(self.p, ["kalevala_milestone"]))
        self.assertEqual(sum(e["data"]["status"] == "done" for e in rows), 1)
        self.assertFalse(list(c.ledger_events(self.p, ["task_done"])))

    def test_round_repairs_expansion_and_blocks_a_stalled_tower(self):
        with mock.patch.object(big, "task_expand", side_effect=OSError("interrupted")):
            res = k.gen(self.p)
        rows = k.watch(self.p)["towers"]
        rows[0]["state"] = "stalled"
        with mock.patch.object(k, "watch", return_value={"towers": rows}), mock.patch.object(k, "_decide", return_value={}):
            k.step(self.p, k=1, runner=lambda *a: 0)
        parent = c.find_brief(self.p, res["giant"])
        kids = big.kids_of(self.p, parent)
        self.assertEqual(len(kids), 3)
        stalled = c.find_brief(self.p, kids["t1"][0])
        self.assertEqual(stalled.status, "blocked")
        self.assertIn("stalled", stalled.section("Log"))
