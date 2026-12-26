"""T-3567: a small model's plan whose only flaw is an enum word the harness can read without doubt (type PERF or SEC,
a tier written m or Medium: mimo-v2.6:9b ended 27-30 of 44 exam scenarios with no valid plan) is mapped by fit_plan
before check_plan reads it. None and words that name nothing stay refused; an M plan missing its M fields is asked
once (the form rescue), not again."""
import argparse
import os
import unittest
from unittest import mock

from test_code import CodeCase, M_PLAN, PLAN

from sampo import smith


class Aliases(CodeCase):
    def run_(self):
        run = smith.Run(argparse.Namespace(), self.repo, os.path.join(self.tmp, "code"))
        run.guard = lambda tool, args: None
        return run

    def fitted(self, **over):
        v, note = smith.fit_plan(self.run_(), dict(PLAN, **over))
        return v, note

    def test_perf_and_sec_map_to_their_types_and_pass_check_plan(self):
        for word, want in (("PERF", "PERFORMANCE"), ("SEC", "SECURITY"), ("perf", "PERFORMANCE"),
                           (" Security ", "SECURITY"), ("fix", "FIX"), ("Feature", "FEATURE")):
            v, note = self.fitted(type=word)
            self.assertEqual(v["type"], want, word)
            self.assertIsNone(smith.check_plan(v), word)
            self.assertIn(want, note or "", word)

    def test_a_tier_written_m_or_medium_passes(self):
        for word, want in (("m", "M"), ("Medium", "M"), ("medium", "M"), ("s", "S"), ("Small", "S"), (" S ", "S")):
            v, _ = smith.fit_plan(self.run_(), dict(M_PLAN, tier=word))
            self.assertEqual(v["tier"], want, word)
            self.assertIsNone(smith.check_plan(v), word)

    def test_none_and_unknown_words_stay_refused(self):
        for bad in (None, "", "STUFF", "PERFS", "S E C", 7, ["PERF"]):
            v, note = self.fitted(type=bad)
            self.assertIn("type must be one of", smith.check_plan(v) or "", repr(bad))
            self.assertIsNone(note, repr(bad))
        for bad in (None, "XL", "large", "L", "", 3):
            v, _ = self.fitted(tier=bad)
            self.assertIn("tier must be S or M", smith.check_plan(v) or "", repr(bad))

    def test_a_plan_already_right_is_returned_as_it_is(self):
        v, note = smith.fit_plan(self.run_(), PLAN)
        self.assertIs(v, PLAN)
        self.assertIsNone(note)

    def test_the_reply_is_never_changed_in_place(self):
        src = dict(PLAN, type="PERF", tier="m")
        v, _ = smith.fit_plan(self.run_(), src)
        self.assertEqual((src["type"], src["tier"]), ("PERF", "m"))
        self.assertEqual((v["type"], v["tier"]), ("PERFORMANCE", "M"))

    def test_normalization_does_not_bypass_the_change_or_tier_gate(self):
        plan, _ = self.fitted(type="research")
        self.assertTrue(smith.check_plan(plan, change="fix"))
        plan, _ = self.fitted(type="perf", tier="medium")
        self.assertTrue(smith.check_plan(plan))
        plan, _ = self.fitted(type="ſec")
        self.assertIn("type must be", smith.check_plan(plan))

    def test_an_answer_is_left_alone(self):
        ans = {"answer": "yes", "tier": "m"}
        self.assertIs(smith.fit_plan(self.run_(), ans)[0], ans)

    def test_a_non_object_reply_is_left_alone(self):
        self.assertEqual(smith.fit_plan(self.run_(), None), (None, None))
        self.assertEqual(smith.fit_plan(self.run_(), ["PERF"]), (["PERF"], None))


class Slot(CodeCase):
    """The ladder: an alias plan is taken on the first reply with no repair; a Medium plan with no readings is asked
    one targeted question, once."""

    def go(self, replies):
        run = smith.Run(argparse.Namespace(), self.repo, os.path.join(self.tmp, "code"))
        run.guard = lambda tool, args: None
        sent = []

        def ask(run_, profile, messages, what, **kw):
            sent.append(messages[-1]["content"])
            return {"text": replies[len(sent) - 1], "tool_calls": []}
        with mock.patch.object(smith, "_ask", ask):
            v = smith.slot(run, {"name": "x"}, [{"role": "user", "content": "go"}], smith.check_plan, "plan")
        return v, sent

    def test_perf_with_a_tier_in_words_takes_the_first_reply_without_a_repair(self):
        import json
        v, sent = self.go([json.dumps(dict(PLAN, type="PERF", tier="Small"))])
        self.assertEqual((v["type"], v["tier"]), ("PERFORMANCE", "S"))
        self.assertEqual(len(sent), 1)

    def test_a_medium_plan_without_readings_is_asked_once_for_them(self):
        import json
        bare = dict(PLAN, tier="Medium", type="SEC", steps=M_PLAN["steps"])  # T-8920: its step names the file
        fix = {"readings": M_PLAN["readings"], "options": M_PLAN["options"], "choice": 1, "confidence": 85,
               "why": "the failing test names the operator"}
        v, sent = self.go([json.dumps(bare)] * 3 + [json.dumps(fix)])
        self.assertEqual((v["type"], v["tier"]), ("SECURITY", "M"))
        self.assertEqual(len(sent), 4, "three tries at the plan (the repairs) and one targeted question")
        self.assertEqual(sum("form lacks" in s for s in sent), 1, "the missing M field is asked once")
        self.assertFalse(any("tier must be" in s for s in sent), "the tier word is never sent back as a flaw")


if __name__ == "__main__":
    unittest.main()
