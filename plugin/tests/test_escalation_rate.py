"""T-10460: escalation by a class's measured Haiku first-try rate. A Haiku builder's class (effort_class) with RATE_MIN+
Haiku lanes whose first finish held under RATE_BAND briefs sonnet next. At or above the band the class stays on Haiku.
Under RATE_MIN lanes the rate is not read: the 2-round rule and the CRITICAL rule are all there is. CRITICAL escalates
whatever the rate, and the rounds rule still escalates a high-rate class (the rate adds to it, never removes it)."""
import re
import unittest
from fractions import Fraction

from helpers import ForemanTestCase, read_text

from sampo import core as c
from sampo import firsttry
from sampo import lanes as slanes


class EscalationByRate(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        c.update_meta(self.p, models_default="haiku")

    def lane(self, model="haiku"):
        """One task (S tier) whose brief names its builder model, as a landed lane's brief does."""
        self.fm("task", "new", "rate lane", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        tid = c.load_briefs(self.p)[-1].id
        b = c.find_brief(self.p, tid)
        text = re.sub(r"(?m)^updated: .*$", lambda m: f"{m.group(0)}\nbuilder_model: {model}", read_text(b.path), 1)
        with open(b.path, "w", encoding="utf-8") as f:
            f.write(text)
        return tid

    def finish(self, tid, passed):
        """The first finish of a task, as `sampo task finish` logs it: failed when its first finish did not hold."""
        c.log_event(self.p, "finish", task=tid, data={"failed": not passed})

    def round(self, tid, text):
        """One failed review round: a reported finding (its first word is the severity), then the builder returned."""
        c.log_event(self.p, "finding", task=tid, data={"verdict": "reported", "file": "a.py", "text": text})
        c.log_event(self.p, "subagent", task=tid, data={"agent_type": "sampo:builder", "agent_id": text[:8]})

    def test_a_low_rate_class_with_five_lanes_escalates(self):
        b = c.find_brief(self.p, self.lane())
        model, why = slanes.escalation(self.p, b, rates={slanes.effort_class(b): (Fraction(2, 5), 5)})
        self.assertEqual(model, "sonnet")
        self.assertIn("Haiku first-try 40%", why)

    def test_a_high_rate_class_stays_on_haiku(self):
        b = c.find_brief(self.p, self.lane())
        self.assertIsNone(slanes.escalation(self.p, b, rates={slanes.effort_class(b): (Fraction(4, 5), 12)}))

    def test_exactly_at_the_band_stays_on_haiku(self):
        b = c.find_brief(self.p, self.lane())
        self.assertIsNone(slanes.escalation(self.p, b, rates={slanes.effort_class(b): (firsttry.RATE_BAND, 5)}))

    def test_under_five_samples_the_rate_is_not_read(self):
        tid = self.lane()
        b = c.find_brief(self.p, tid)
        low = {slanes.effort_class(b): (Fraction(0, 4), 4)}
        self.assertIsNone(slanes.escalation(self.p, b, rates=low))
        self.round(tid, "HIGH one")
        self.assertIsNone(slanes.escalation(self.p, b, rates=low))
        self.round(tid, "HIGH two")
        self.assertEqual(slanes.escalation(self.p, b, rates=low), ("sonnet", "2 failed rounds on this task's review"))

    def test_critical_escalates_at_a_high_rate(self):
        tid = self.lane()
        b = c.find_brief(self.p, tid)
        self.round(tid, "CRITICAL crash on start")
        model, why = slanes.escalation(self.p, b, rates={slanes.effort_class(b): (Fraction(1), 50)})
        self.assertEqual(model, "sonnet")
        self.assertIn("CRITICAL", why)

    def test_a_low_rate_adds_to_the_rounds_rule_and_never_removes_it(self):
        tid = self.lane()
        b = c.find_brief(self.p, tid)
        self.round(tid, "HIGH one")
        self.round(tid, "HIGH two")
        self.assertEqual(slanes.escalation(self.p, b, rates={slanes.effort_class(b): (Fraction(1), 50)}),
                         ("sonnet", "2 failed rounds on this task's review"))

    def test_other_classes_do_not_count(self):
        b = c.find_brief(self.p, self.lane())
        self.assertIsNone(slanes.escalation(self.p, b, rates={"no-such-class": (Fraction(0, 9), 9)}))

    def test_first_try_rates_reads_haiku_lanes_per_class(self):
        rows = [{"class": "small", "model": "haiku", "passed": i < 3} for i in range(5)]
        rows += [{"class": "small", "model": "sonnet", "passed": False} for _ in range(9)]
        rows += [{"class": "trivial", "model": "haiku", "passed": True}]
        self.assertEqual(firsttry.first_try_rates(rows), {"small": (Fraction(3, 5), 5), "trivial": (Fraction(1), 1)})

    def test_the_ledger_feeds_the_gate_when_no_rates_are_passed(self):
        for t in [self.lane() for _ in range(5)]:
            self.finish(t, passed=False)
        new = self.lane()
        model, why = slanes.escalation(self.p, c.find_brief(self.p, new))
        self.assertEqual(model, "sonnet")
        self.assertIn("Haiku first-try 0%", why)
        self.assertNotIn("this task's review", why, "a class rate is no review of this task (T-6101 review)")

    def test_a_sonnet_lane_in_the_ledger_is_no_haiku_sample(self):
        for t in [self.lane("sonnet") for _ in range(5)]:
            self.finish(t, passed=False)
        new = self.lane()
        self.assertIsNone(slanes.escalation(self.p, c.find_brief(self.p, new)))

    def test_a_lane_that_failed_first_on_haiku_then_went_to_sonnet_is_a_haiku_sample(self):  # T-10460 review
        for t in [self.lane() for _ in range(5)]:
            c.log_event(self.p, "lane_effort", task=t, data={"role": "builder", "base": "low", "model": "haiku"})
            self.finish(t, passed=False)
            b = c.find_brief(self.p, t)
            b.meta["builder_model"] = "sonnet"  # the escalation's re-brief overwrites the model the brief names
            c.save_brief(self.p, b)
        new = self.lane()
        model, why = slanes.escalation(self.p, c.find_brief(self.p, new))
        self.assertEqual(model, "sonnet")
        self.assertIn("Haiku first-try 0%", why)


if __name__ == "__main__":
    unittest.main()
