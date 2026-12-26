"""A stale grade or an edited contract cannot supply fresh evidence to the driver."""
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import core as c, kalevala, kalevala_giant as giant


class Close(GenerationCase):
    def test_all_blocked_without_fresh_evidence_never_completes(self):
        self.grade("memory", "old", ["x"])
        plan = kalevala.gen(self.p)
        for tower in plan["set"]:
            kalevala.pause(self.p, "held", tower)
        result = kalevala.step(self.p, k=1, runner=lambda *a: 0)
        self.assertIn("new graded", result["select_error"])
        self.assertNotIn("verdict", kalevala.load(self.p)["gens"]["1"])
        self.assertEqual(c.find_brief(self.p, plan["giant"]).status, "planned")

    def test_edited_criteria_are_never_silently_signed_off(self):
        plan = kalevala.gen(self.p)
        b = c.find_brief(self.p, plan["milestones"]["memory"])
        b.set_section("Acceptance criteria", "- [ ] user changed the contract\n")
        c.save_brief(self.p, b)
        self.grade("memory", "new", ["x"])
        with self.assertRaisesRegex(ValueError, "generated plan"):
            giant.advance(self.p, kalevala.watch(self.p)["towers"])
        self.assertEqual(c.find_brief(self.p, b.id).status, "planned")
        self.assertFalse(list(c.ledger_events(self.p, ["kalevala_milestone"])))

    def test_edited_parent_preserves_the_open_milestones(self):
        plan = kalevala.gen(self.p)
        parent = c.find_brief(self.p, plan["giant"])
        parent.add_ac("manual approval", None)
        c.save_brief(self.p, parent)
        for tower in plan["set"]:
            self.grade(tower, "fresh", ["x"])
        with self.assertRaisesRegex(ValueError, "generated plan"):
            kalevala.select(self.p, 1)
        self.assertEqual({b.status for b in c.load_briefs(self.p)}, {"planned"})

    def test_resume_after_final_brief_save_but_before_event(self):
        plan = kalevala.gen(self.p)
        for tower in plan["set"]:
            self.grade(tower, "new", ["s"])
        log = c.log_event

        def interrupt(p, kind, *a, **kw):
            if kind == "kalevala_landed":
                raise OSError("power cut")
            return log(p, kind, *a, **kw)

        with mock.patch.object(c, "log_event", side_effect=interrupt):
            with self.assertRaises(OSError):
                kalevala.select(self.p, 1)
        self.assertEqual(c.find_brief(self.p, plan["giant"]).status, "done")
        self.assertFalse(list(c.ledger_events(self.p, ["kalevala_landed"])))
        for _ in range(2):
            kalevala.select(self.p, 1)
        self.assertEqual(len(list(c.ledger_events(self.p, ["kalevala_landed"]))), 1)
