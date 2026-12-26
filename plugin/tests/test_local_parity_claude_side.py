"""T-8005. Preserve the reference builder's measurements separately from the local build."""
# map-links: plugin/lib/sampo/shadow.py
import json
import os
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest import mock

from helpers import LIB  # noqa: F401
from sampo import budget, core as c, shadow


class LocalParityClaudeSide(unittest.TestCase):
    tip = "1234567890abcdef" * 2 + "12345678"

    def setUp(self):
        self.p = SimpleNamespace(slug="project")
        self.b = SimpleNamespace(id="T-1", meta={"lane_started": c.iso(1000), "builder_returned": c.iso(1090)})

    def event(self, claude=None):
        return shadow.event_data("T-1", "S/FIX", "local", True, "ok", 12, 500, .25,
                                 claude_pass=False, claude=claude)

    def test_only_this_build_and_reviewed_tip_count(self):
        receipt = {"project": self.p.slug, "task": self.b.id, "ts": c.iso(1089), "role": "builder",
                   "session_hash": "a" * 24, "model": "claude-sonnet-4-5",
                   "use": {"input": 100, "output": 20, "cache_read": 50, "cache_write": 4}}
        other = dict(receipt, session_hash="b" * 24)
        rows = [receipt, receipt, dict(other, role="rival"), dict(other, project="another"),
                dict(other, task="T-2"), dict(other, ts=c.iso(999)), dict(other, ts=c.iso(1101)),
                dict(other, model="local"), dict(other, model="claude-haiku", use={"input": 1, "output": 2})]

        def review(lens, verdict, tip=self.tip, task="T-1", ts=1098):
            return {"event": "pilot_lens", "ts": c.iso(ts), "task": task,
                    "data": {"lens": lens, "verdict": verdict, "tip": tip[:12]}}

        events = [review("intent", "ok"), review("edge", "changes needed"), review("edge", "ok"),
                  review("intent", "changes needed", tip="f" * 40), review("intent", "changes needed", task="T-2"),
                  review("edge", "changes needed", ts=1101), review("adversary", "ok", ts=999)]
        with mock.patch.object(budget, "ledger", return_value=rows), mock.patch.object(c, "ledger_events", return_value=events):
            row = self.event(shadow.claude_side(self.p, self.b, self.tip, 1100))
        self.assertEqual(row["claude_wall_s"], 90)
        self.assertEqual(row["claude_tokens"], 123)
        self.assertEqual(row["claude_equiv_tokens"], 221)
        self.assertEqual(row["claude_review"], "edge: ok, intent: ok")
        self.assertEqual((row["wall_s"], row["tokens"], row["review"]), (12, 500, "ok"))
        self.assertFalse(row["claude_pass"])
        self.assertTrue(row["graded"])

    def test_a_missing_measurement_is_unknown_and_a_reversed_clock_is_not_a_zero_duration(self):
        self.b.meta["builder_returned"] = c.iso(999)
        with mock.patch.object(budget, "ledger", return_value=[]), mock.patch.object(c, "ledger_events", return_value=[]):
            row = self.event(shadow.claude_side(self.p, self.b, self.tip, 1100))
        for key in ("claude_wall_s", "claude_tokens", "claude_equiv_tokens", "claude_review"):
            self.assertIsNone(row[key])
            self.assertIsNone(self.event()[key])

    def test_projectless_comparison_needs_no_ledger(self):
        self.b.meta = {}
        with mock.patch.object(c, "ledger_events") as events, mock.patch.object(budget, "ledger") as spend:
            row = self.event(shadow.claude_side(None, self.b, self.tip, 1100))
        self.assertIsNone(row["claude_review"])
        events.assert_not_called()
        spend.assert_not_called()

    def test_tagged_receipt_and_pilot_verdict_survive_a_ledger_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"FOREMAN_STATE": tmp}):
            self.p.dir = os.path.join(tmp, "projects", self.p.slug)
            self.b.meta["lane_started"] = c.iso(time.time() - 45)
            envelope = {"type": "result", "modelUsage": {"claude-sonnet": {}},
                        "usage": {"input_tokens": 10, "output_tokens": 4, "cache_creation_input_tokens": 8,
                                  "cache_creation": {"ephemeral_1h_input_tokens": 4}}}
            child = budget.child_fields(json.dumps(envelope), self.b.id, "builder")
            budget.record("run.build", .01, project=self.p.slug, child=child)
            self.b.meta["builder_returned"] = c.now()
            c.log_event(self.p, "pilot_lens", task=self.b.id,
                        data={"tip": self.tip[:12], "lens": "edge", "verdict": "changes needed"})
            side = shadow.claude_side(self.p, self.b, self.tip, time.time())
            self.assertEqual((side["tokens"], side["equiv_tokens"], side["review"]), (14, 43, "edge: changes needed"))

    def test_unreadable_records_do_not_lose_the_grade_or_wall_time(self):
        with mock.patch.object(budget, "ledger", side_effect=OSError), mock.patch.object(c, "ledger_events", side_effect=OSError):
            row = self.event(shadow.claude_side(self.p, self.b, self.tip, 1100))
        self.assertEqual(row["claude_wall_s"], 90)
        self.assertTrue(row["graded"])
        self.assertIsNone(row["claude_tokens"])
        self.assertIsNone(row["claude_review"])
