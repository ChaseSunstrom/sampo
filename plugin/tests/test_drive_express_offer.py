"""T-4310. The drive names an actual admissible lane without inventing a queue refusal."""
# map-links: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py
import os
from unittest import mock

from test_hooks import HookCase, parse
from sampo import core as c
from sampo import hooks


class DriveExpressOffer(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.ordinary = self.task("An older ordinary job", focus=False)
        self.fix = self.task("Avoid duplicate reads", type_="PERFORMANCE", focus=False)
        self.p = self.project()
        for tid in (self.ordinary, self.fix):
            self.fm("task", "set", tid, "--section", "Plan review", "--text", "verdict: pass")
        self.waiting = self.task("A returned lane", focus=False)
        b = c.find_brief(self.p, self.waiting)
        b.meta.update(builder=c.now(), builder_returned=c.now())
        c.save_brief(self.p, b)
        self.env = {"SAMPO_UNMERGED_MAX": "1"}

    def test_actual_stop_during_land_names_the_express_builder(self):
        with c.lock(os.path.join(self.p.dir, "train")):
            data = parse(self.hook("Stop", {"stop_hook_active": False, "session_id": "sess-1",
                                            "last_assistant_message": "Waiting on the land."}, env=self.env)) or {}
        text = (data.get("reason") or "") + " " + (data.get("systemMessage") or "")
        self.assertIn(f"sampo lane brief {self.fix}", text)
        self.assertNotIn(f"lane brief {self.ordinary}", text)

    def test_queue_choice_and_instruction_share_one_capacity_read_and_no_false_refusal(self):
        briefs = c.load_briefs(self.p)
        by = {b.id: b for b in briefs}
        state = {"queue": [c.brief_summary(by[i]) for i in (self.ordinary, self.fix)], "inbox": []}
        from sampo import lanes
        with (mock.patch.dict(os.environ, self.env),
              mock.patch.object(lanes, "_slots", wraps=lanes._slots) as slots,
              mock.patch.object(c, "finished_lanes", wraps=c.finished_lanes) as reads):
            chosen = hooks._side_work(state, briefs, {"id": None}, True, [], self.p, lane_only=True)
        self.assertEqual(chosen["id"], self.fix)
        slots.assert_called_once_with(self.p, briefs)
        reads.assert_not_called()  # T-14325: the only builder already returned. No tree read is needed.
        self.assertIn(f"sampo lane brief {self.fix}", chosen["how"])
        self.assertFalse(c.ledger_tail(self.p, 20, ["lane_refused"]))

    def test_already_integrated_work_holds_neither_queue_nor_slot(self):
        b = c.find_brief(self.p, self.waiting)
        b.meta["lane_stop"] = f"integrated {c.now()} batch"
        c.save_brief(self.p, b)
        with mock.patch.dict(os.environ, self.env):
            self.assertIsNone(hooks.lanes_free_why(c.load_briefs(self.p), self.p))
