"""T-5208. Scripted ballots and outcomes. No endpoint or task execution."""
# map-links: plugin/lib/sampo/council.py
import json
import unittest
from unittest.mock import patch

from helpers import SampoTestCase
from sampo import core, council as cc, outcomes


def reply(vote, why="specific grounds"):
    return json.dumps(dict(agree=vote, why=why))


class Council(unittest.TestCase):
    def trial(self, replies, point="plan", **kw):
        self.calls = []
        def ask(seat, system, prompt):
            self.calls.append((seat, prompt))
            return replies[len(self.calls)-1]
        return cc.check(point, "a", "b", ask, "test input", **kw)

    def test_seats_prefer_planner_no_self_check(self):
        self.assertEqual(cc.seats("s", "b", "e", "t"), ("s", "b", "t"))
        self.assertEqual(cc.seats("s", "s", "e", "s"), ("s", "e", None))
        self.assertEqual(cc.seats("s", None, None, "t"), ("s", "t", None))
        self.assertEqual(cc.seats("s", "s", None, None), ("s", None, None))

    def test_direct_agreement_never_replays_or_reads_the_ledger(self):
        d = self.trial([reply(True)], tie="t", record=lambda: self.fail("unnecessary ledger scan"))
        self.assertEqual(d["decision"], "agree")
        self.assertFalse(d["split"])
        self.assertEqual(len(self.calls), 1)

    def test_objection_rebuttal_recheck_then_tie(self):
        d = self.trial([reply(False, "missing proof"), reply(True, "see test"), reply(False), reply(True)], tie="t")
        self.assertIn("missing proof", self.calls[1][1])
        self.assertIn("see test", self.calls[2][1])
        self.assertEqual([s for s, _ in self.calls], ["b", "a", "b", "t"])
        self.assertTrue(d["split"])
        self.assertEqual(d["decider"], "t")
        self.assertEqual(d["decision"], "agree")

    def test_proved_advantage_or_cautious_fallback(self):
        for n, expect in ((4, "proof"), (5, "agree")):
            record = {"a": dict(right=n, proved=n), "b": dict(right=2, proved=5)}
            d = self.trial([reply(False), reply(True), reply(False)], "done", record=record)
            self.assertEqual(d["decision"], expect)
        for point, expect in (("plan", "revise"), ("done", "proof"), ("step", "refuse")):
            d = self.trial([reply(False), reply(True), reply(False)], point)
            self.assertEqual(d["decision"], expect)
        d = self.trial([reply(False), reply(True), reply(False), reply(True)], "step", tie="t")
        self.assertEqual(d["decision"], "refuse", "only the checker can clear this command")

    def test_invalid_and_duplicate_verdicts_never_mean_yes(self):
        for bad in ("no", "[]", "{}", reply(1), reply(True, ""), reply(True, "a\nb"),
                    '{"agree":false,"why":"x","agree":true}', "x"+reply(True)):
            d = self.trial([bad], "step")
            self.assertEqual(d["decision"], "refuse")
            self.assertIsNone(d["turns"][0]["agree"])

    def test_author_withdrawal_stops_and_recheck_can_clear(self):
        d = self.trial([reply(False), reply(False)], "step")
        self.assertEqual(d["decision"], "refuse")
        self.assertFalse(d["split"])
        self.assertEqual(self.trial([reply(False), reply(True), reply(True)], "step")["decision"], "agree")


class Ledger(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = core.find_project(self.repo)

    def test_cli_empty_then_split_report_text_and_json(self):
        self.assertEqual(self.fm("council").stdout.strip(), "No council checks recorded.")
        replies = [reply(False), reply(True), reply(False)]
        cc.log(self.p, "r", "T-0001", cc.check("done", "a", "b", lambda *_: replies.pop(0), "private"))
        report = json.loads(self.fm("council", "--json").stdout)
        self.assertEqual(report, dict(checks={"done": 1}, decisions={"proof": 1}, objections=1, splits=1, record={}))
        self.assertIn("done 1", self.fm("council").stdout)
        with patch.object(outcomes, "outcomes", return_value={"T-0001": {"fate": "reverted"}}):
            self.assertEqual(cc.report(self.p)["record"]["b"], dict(proved=1, right=1))

    def test_credit_last_valid_vote_once_per_closed_task_ignore_unknowns_and_other_points(self):
        votes = [reply(False), reply(True), reply(False)]
        d = cc.check("done", "a", "b", lambda *_: votes.pop(0), "private source input")
        for i in range(5):
            cc.log(self.p, str(i), f"T-{max(1, i):04}", d)
        cc.log(self.p, "plan", "T-0002", dict(d, point="plan"))
        rows = core.ledger_events(self.p, ("council",))
        self.assertEqual(len(list(rows)), 6)
        self.assertNotIn("private source input", str(core.ledger_events(self.p, ("council",))))
        with patch.object(outcomes, "outcomes", return_value={"T-0001": {"fate": "held"},
                          "T-0002": {"fate": "reverted"}, "T-0003": {"fate": "unknown"}}):
            self.assertEqual(cc.record(self.p), {"a": {"proved": 2, "right": 1}, "b": {"proved": 2, "right": 1}})
