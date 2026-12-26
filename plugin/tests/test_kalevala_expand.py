"""Recover a real partially written GIANT with no duplicate children or transient offers."""
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import big, core as c, kalevala, kalevala_giant as giant


class Recovery(GenerationCase):
    def test_interrupt_after_first_milestone_before_parent_record(self):
        original = giant.milestone
        made = []

        def interrupt(*args):
            b = original(*args)
            made.append(b.id)
            raise OSError("interrupted before parent record")

        with mock.patch.object(giant, "milestone", side_effect=interrupt):
            plan = kalevala.gen(self.p)
        self.assertIn("expand_error", plan)
        self.assertEqual(c.order_queue(c.load_briefs(self.p))[0], [])
        self.assertEqual(len(made), 1)
        self.grade("memory", "arrived", ["s"])
        kalevala.step(self.p, k=1, runner=lambda *a: 0)
        parent = c.find_brief(self.p, plan["giant"])
        rows = big.kids_of(self.p, parent)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows["t1"][0], made[0])
        self.assertEqual(c.find_brief(self.p, rows["t2"][0]).status, "done")
        self.assertEqual(len(c.load_briefs(self.p)), 4)
        self.assertIsNone(c.next_for(self.p, checks=False)[0])
