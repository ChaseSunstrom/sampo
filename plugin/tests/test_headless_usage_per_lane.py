"""T-6071. All four kinds of child can share one landing without any child transcript."""
# map-links: plugin/lib/sampo/cost.py, plugin/lib/sampo/budget.py
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from test_cost import LaneCostBase
from sampo import budget, core as c, cost


class HeadlessUsagePerLane(LaneCostBase):
    def test_worktree_builder_replies_match_the_logged_launch_and_count_copies_once(self):
        tid = "T-0001"
        sid = "abcdef10-1234-4321-9876-000000000001"
        key = budget.session_hash(sid)
        self.ev(0, "lane_new", tid)
        self.ev(1, "run_lane", tid, {"session_hash": key})
        self.ev(2, "run_session", tid, {"session_hash": key, "exit": 0, "tokens": 8888})
        self.ev(3, "lane_landed", tid, {"tasks": [tid]})
        self.merge("Merge T-0001: runner", 3)
        lane = self.folder + "-lanes-" + tid
        os.makedirs(lane)
        rows = [dict(self.reply("turn1", 13, 120, 8, 4, "claude-sonnet", self.at(1.5)), sessionId=sid)] * 2
        for folder in (self.folder, lane):
            self.write(os.path.join(folder, sid + ".jsonl"), rows)
        report = self.fm_json("cost", "--vs-native", env={"CLAUDE_CONFIG_DIR": self.cfg})
        self.assertEqual(set(report["lanes"][tid]), {"builder"})
        self.assertEqual(report["lanes"][tid]["builder"]["tokens"],
                         dict(input=13, output=4, cache_read=120, cache_write=8))
        self.assertNotIn(sid, json.dumps(report))
        self.assertNotIn(key, json.dumps(report))

    def test_a_landed_lane_with_only_headless_receipts(self):
        tid = "T-0001"
        self.ev(0, "lane_new", tid)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": c.iso(self.at(1))}):
            for i, (role, price) in enumerate([("rival", .08), ("fixer", .15)], 1):
                result = json.dumps({"type": "result", "session_id": f"abcdef10-1234-4321-9876-{i:012d}",
                                     "total_cost_usd": price, "usage": {"input_tokens": i, "output_tokens": 1}})
                child = budget.child_fields(result, tid, role, "sonnet")
                budget.record(role, price, project=self.p.slug, child=child)
            budget.record("card-fill", 0, project=self.p.slug, child={
                "task": tid, "role": "card-fill", "local": True, "model": "local", "use": {"input": 3}})
        self.ev(2, "review_cost", tid, {"model": "haiku", "usd": .02, "input": 4})
        self.ev(3, "lane_landed", tid, {"tasks": [tid]})
        self.merge("Merge T-0001: all roles", 3)
        report = self.fm_json("cost", "--vs-native", env={"CLAUDE_CONFIG_DIR": self.cfg})
        shares = report["lanes"][tid]
        self.assertEqual({role: (r["tokens"]["input"], r["usd"]) for role, r in shares.items()},
                         {"rival": (1, .08), "fixer": (2, .15), "card": (3, 0), "reviewer": (4, .02)})
        self.assertAlmostEqual(report["lane_usd_median"], .25)


class HeadlessSessionShares(unittest.TestCase):
    sid = "abcdef10-1234-4321-9876-000000000001"
    tid = "T-0001"

    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.p = SimpleNamespace(slug="fixture", dir=tmp, root=tmp)
        self.folder = Path(tmp, "projects", "fixture-lanes-T-0001")
        self.folder.mkdir(parents=True)
        self.start, self.when, self.stop, self.end = [c.iso(t) for t in (1000, 1020, 1040, 1060)]
        self.events = [dict(event="lane_new", task=self.tid, ts=self.start)]
        self.rows = []
        self.enterContext(mock.patch.object(cost, "_since", return_value=self.start[:19]))
        self.enterContext(mock.patch.object(cost, "_trunk_merges", return_value=[[([self.tid], self.end[:19])]]))
        self.enterContext(mock.patch.object(cost, "project_folders", return_value=[str(self.folder)]))
        self.enterContext(mock.patch.object(c, "ledger_events", return_value=self.events))
        self.enterContext(mock.patch.object(budget, "ledger", return_value=self.rows))

    def reply(self, mid, n, **kw):
        e = dict(type="assistant", timestamp=self.when, sessionId=self.sid,
                 message=dict(id=mid, model="claude-sonnet", usage=dict(input_tokens=n, output_tokens=1)))
        with (self.folder / (self.sid + ".jsonl")).open("a") as f:
            f.write(json.dumps(dict(e, **kw)) + "\n")

    def test_a_diagnostic_before_the_review_result_keeps_the_same_tokens_as_spend(self):
        from sampo import ideas
        raw = "diagnostic\n" + json.dumps({
            "type": "result", "result": "ok", "total_cost_usd": .02,
            "usage": {"input_tokens": 4, "output_tokens": 3,
                      "cache_read_input_tokens": 2, "cache_creation_input_tokens": 1}})
        _, price = budget.result(raw)
        receipt = budget.child_fields(raw, self.tid, "reviewer")
        self.assertEqual(receipt["use"], dict(input=4, output=3, cache_read=2, cache_write=1))
        self.assertEqual(ideas._cache_tokens(raw), (2, 1))
        noise = 'diagnostic\n{"usage":{"input_tokens":333,"cache_read_input_tokens":99}}'
        self.assertEqual(ideas._cache_tokens(noise), (0, 0))
        self.assertEqual(ideas._usage_row(noise, None)["input"], 0)
        mixed = raw + "\n" + noise
        self.assertEqual(ideas._usage_row(mixed, price)["input"], 4)
        self.assertEqual(budget.child_fields(mixed, self.tid, "reviewer"), receipt)
        data = dict(ideas._usage_row(raw, price), model="haiku")
        self.events.append(dict(event="review_cost", task=self.tid, ts=self.stop, data=data))
        share = cost.priced_lanes(cost.per_lane(self.p, 7))[self.tid]["reviewer"]
        self.assertEqual((share["tokens"], share["usd"]), (receipt["use"], .02))

    def test_empty_fixer_receipt_recovers_only_its_own_turns_without_guessing_dollars(self):
        self.rows.append(dict(project=self.p.slug, task=self.tid, role="fixer", ts=self.stop,
                              session_hash=budget.session_hash(self.sid), use={"input": 0}, usd=None))
        self.reply("first", 2)
        self.reply("first", 7)
        self.reply("second", 11)
        self.reply("after", 100, timestamp=self.end)
        self.reply("side", 200, isSidechain=True)
        self.reply("other", 300, sessionId=self.sid[:-1] + "2")
        report = cost.per_lane(self.p, 7)
        role = cost.priced_lanes(report)[self.tid]["fixer"]
        self.assertEqual((role["tokens"]["input"], role["tokens"]["output"]), (18, 2))
        self.assertIsNone(role["usd"])
        self.assertEqual(report["fix"][self.tid]["runs"], 1)
        self.assertEqual(report["lead_overhead"]["input"], 300)
        self.rows[0].update(use={"input": 13}, usd=.15)
        role = cost.priced_lanes(cost.per_lane(self.p, 7))[self.tid]["fixer"]
        self.assertEqual((role["tokens"]["input"], role["usd"]), (13, .15))

    def builder_events(self, launch="run_lane"):
        key = budget.session_hash(self.sid)
        return [dict(event=kind, task=self.tid, ts=at, data={"session_hash": key})
                for kind, at in ((launch, self.start), ("run_session", self.stop))]

    def test_launched_builder_turns_count_once_separately_from_a_nested_reviewer(self):
        self.events.extend(self.builder_events())
        self.reply("first", 2)
        self.reply("first", 7)
        self.reply("second", 11)
        self.reply("side", 100, isSidechain=True)
        reviewer = self.folder / "subagents" / "agent-peer.jsonl"
        reviewer.parent.mkdir()
        reviewer.write_text(json.dumps(dict(type="assistant", timestamp=self.when, sessionId=self.sid, isSidechain=True,
                                           message=dict(id="side", model="claude-haiku", usage={"input_tokens": 100}))))
        self.events.append(dict(event="subagent", ts=self.stop, task=self.tid,
                                data=dict(agent_type="sampo:reviewer", agent_id="peer", transcript=str(reviewer))))
        # The envelope may already contain the peer. It is never another set of turns.
        self.rows.append(dict(project=self.p.slug, task=self.tid, role="builder", ts=self.stop,
                              session_hash=budget.session_hash(self.sid), use={"input": 118}, usd=1.25))
        report = cost.per_lane(self.p, 7)
        self.assertEqual(report["lead_overhead"]["input"], 0)
        self.assertIsNone(report["lead_turns_per_lane"])
        roles = report["lanes"][self.tid]
        self.assertEqual(set(roles), {"builder", "reviewer"})
        self.assertEqual((roles["builder"]["turns"], roles["builder"]["input"], roles["builder"]["output"]), (2, 18, 2))
        priced = cost.priced_lanes(report)[self.tid]
        self.assertEqual(priced["builder"]["tokens"]["input"], 18)
        self.assertEqual(priced["reviewer"]["tokens"]["input"], 100)

    def test_serial_session_only_moves_its_exact_messages_from_the_lead(self):
        self.events.extend(self.builder_events("run_serial"))
        key = budget.session_hash(self.sid)
        rows = [(ts, {"input_tokens": n}, "claude-sonnet", {self.tid}, sid) for ts, n, sid in
                [(self.when, 11, key), (self.when, 13, "b" * 24), (self.end, 17, key)]]
        report = cost.per_lane(self.p, 7, lead_replies=rows)
        roles = report["lanes"][self.tid]
        self.assertEqual(roles["lead"]["input"], 30)
        self.assertEqual(roles["builder"]["input"], 11)
        self.assertEqual(report["lead_turns_per_lane"], 2)

    def test_no_session_guess_from_a_lane_name_or_an_unmatched_receipt(self):
        launch, stop = self.builder_events()
        self.reply("first", 11)
        self.rows.append(dict(project=self.p.slug, task=self.tid, role="builder", ts=self.stop,
                              session_hash=budget.session_hash(self.sid), use={"input": 9800}, usd=.52))
        for pair in ([], [launch], [stop], [stop, launch], [launch, launch, stop], [launch, stop, stop],
                     [launch, dict(stop, task="T-0022")], [launch, dict(stop, data=dict(stop["data"], session_mismatch=True))],
                     [dict(launch, ts=self.stop), dict(stop, ts=self.when)], [launch, dict(stop, ts="bad")]):
            with self.subTest(pair=pair):
                self.events[1:] = pair
                report = cost.per_lane(self.p, 7)
                self.assertNotIn("builder", report["lanes"].get(self.tid, {}))

    def test_a_session_filename_does_not_override_an_invalid_owner_or_clock(self):
        self.events.extend(self.builder_events())
        self.reply("a", 3)
        self.reply("b", 7, sessionId="corrupt")
        self.reply("c", 13, timestamp=self.when[:19] + "+02:00")
        self.reply("d", 17, timestamp=self.when[:19] + ".broken")
        self.reply("e", 19, timestamp=self.stop[:19] + ".522Z")
        roles = cost.per_lane(self.p, 7)["lanes"][self.tid]
        self.assertEqual(roles["builder"]["input"], 22)

    def test_no_worker_claim_or_lead_credit_for_turns_without_a_message_id(self):
        self.events.extend(self.builder_events())
        self.reply(None, 47)
        self.reply(["malformed"], 50, timestamp=self.stop)
        self.reply("real", 5)
        report = cost.per_lane(self.p, 7)
        self.assertEqual(report["lanes"][self.tid]["builder"]["input"], 5)
        self.assertEqual(report["lead_overhead"]["input"], 0)
        self.events[1:] = []
        self.rows.append(dict(project=self.p.slug, task=self.tid, role="fixer", ts=self.stop,
                              session_hash=budget.session_hash(self.sid), use={"input": 0}, usd=None))
        report = cost.per_lane(self.p, 7)
        self.assertEqual(report["lanes"][self.tid]["fixer"]["input"], 5)
        self.assertEqual(report["lead_overhead"]["input"], 0)
        self.rows.clear()
        # Untagged lead histories still use their existing path and time fallback.
        self.assertEqual(cost.per_lane(self.p, 7)["lead_overhead"]["input"], 102)
