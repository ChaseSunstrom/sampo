"""Generation inputs stay independently readable, and only summary signals reach a tower."""
import os
from unittest import mock

import test_kalevala
from helpers import ForemanTestCase, read_text
from sampo import core as c, kalevala as k, measure, rune, scorecard


class GenerationCase(ForemanTestCase):
    project = test_kalevala.KalevalaGen.project
    grade = test_kalevala.KalevalaGen.grade

    def setUp(self):
        super().setUp()
        self.fm("init")
        path = os.path.join(self.tmp, "gen0.md")
        c.write_atomic(path, "root charter\n")
        self.fm("genesis", "init", "--file", path)
        self.fm("kalevala", "start")
        self.p = self.project()

    def file(self, *parts):
        return read_text(os.path.join(k.home(self.p), *parts))


class Inputs(GenerationCase):
    def pair(self, done, plain):
        for agent, closed in (("foreman", done), ("plain", plain)):
            goals = [{"id": "secret-goal", "answered": True, "true_done": closed, "regressions": []}]
            rune.exam_line(self.p, {"tier": "long", "agent": agent, "run": f"pair-{agent}-{closed}",
                                    "model": "sonnet", "at": c.now(), "goals": goals, "scenarios": 1,
                                    "true_done": int(closed), "regressions": 0})

    def test_whole_path_even_when_held_out_is_unreadable(self):
        def compute(p):
            with c.lock(p.dir, timeout=.1):
                return [{"name": "latency", "value": latency, "bar": 4, "ok": latency <= 4, "detail": "secret-goal"},
                        {"name": "sample-age", "value": age, "bar": 5, "ok": None if age is None else age <= 5,
                         "detail": "secret-goal"},
                        {"name": "passed", "value": 0, "bar": 2, "ok": True}]

        self.pair(False, True)
        latency, age = 6, None
        with mock.patch.object(scorecard, "compute", compute), mock.patch.object(rune, "scorecard", side_effect=ValueError):
            res = k.gen(self.p)
            start = k.load(self.p)["gens"]["1"]["inputs"]
            self.assertEqual(start["direction"], [{"name": "latency", "value": 6, "bar": 4, "ok": False},
                                                  {"name": "sample-age", "value": None, "bar": 5, "ok": None},
                                                  {"name": "passed", "value": 0, "bar": 2, "ok": True}])
            setup = self.file("gen-1", "setup.md")
            self.assertIn("latency: 6 (bar 4, past bar)", setup)
            self.assertIn("sample-age: unread (bar 5, unread)", setup)
            self.assertIn("passed: 0 (bar 2, ok)", setup)
            self.assertNotIn("secret-goal", setup)
            self.assertEqual(start["long"]["state"], "behind")
            self.assertEqual(start["measures"]["long-horizon-lead"]["value"], -1)
            for name in measure.MEASURES:
                self.assertIn(name, start["measures"])
                self.assertIn(name, setup)
            self.assertTrue(res["set"])
            for name in res["set"]:
                pack = read_text(k._caps_path(self.p, name))
                self.assertIn("latency", pack)
                self.assertIn("long-horizon: behind", pack)
                self.assertNotIn("secret-goal", pack)
                self.assertNotIn("passed", pack)
                self.assertNotIn("sample-age", pack)
                self.grade(name, "new", ["a"])
            self.pair(True, False)
            latency, age = 3, 2
            k.select(self.p, 1)
        gen = k.load(self.p)["gens"]["1"]
        self.assertEqual(gen["inputs_after"]["long"]["state"], "ahead")
        self.assertEqual(gen["inputs_change"]["direction"]["sample-age"], {"before": None, "after": 2})
        self.assertEqual(gen["inputs_change"]["measures"]["long-horizon-lead"], {"before": -1, "after": 1})
        for text in (self.file("gen-1", "select.md"), self.file("lineage.md")):
            self.assertIn("latency: 6 -> 3", text)
            self.assertIn("sample-age: unread -> 2", text)
            self.assertIn("long-horizon: behind -> ahead", text)
            self.assertIn("long-horizon-lead: -1 -> 1", text)

    def test_one_snapshot_shares_tail_reads_and_the_next_sees_new_data(self):
        names = ("accept-to-live", "accept-to-pushed", "pipeline-in-use",
                 "steward-ms", "steward-heldout", "scorecard-past-bar")
        readers = {name: measure.MEASURES[name] for name in names}
        with mock.patch.object(measure, "MEASURES", readers), mock.patch.object(scorecard, "compute", return_value=[]), \
                mock.patch.object(measure, "_line_count", wraps=measure._line_count) as count, \
                mock.patch.object(c, "ledger_tail", wraps=c.ledger_tail) as tail:
            before = k._inputs(self.p)["measures"]
            self.assertEqual((count.call_count, tail.call_count), (1, 3))
            c.log_event(self.p, "scorecard_tick", data={"at": c.clock().timestamp(), "past": ["a", "b", "c"]})
            count.reset_mock()
            tail.reset_mock()
            after = k._inputs(self.p)["measures"]
            self.assertEqual((count.call_count, tail.call_count), (1, 3))
            self.assertIsNone(before["scorecard-past-bar"]["value"])
            self.assertEqual(after["scorecard-past-bar"]["value"], 3)
            for name in names:
                single = measure.summary(self.p, name, window_days=7)
                if single["value"] is None and not single["note"]:
                    single["note"] = "no samples in 7 days"
                self.assertEqual(after[name], single)

    def test_append_between_readers_cannot_push_the_oldest_tick_out_of_view(self):
        import json
        from types import SimpleNamespace
        # This synthetic ledger contains one useful event followed by two unrelated ones.
        p = SimpleNamespace(dir=self.tmp)
        path = os.path.join(p.dir, "ledger.jsonl")
        now, shared = c.clock().timestamp(), {}
        with open(path, "w") as rows:
            rows.write(json.dumps({"event": "scorecard_tick", "data": {"at": now - 1, "past": ["a"]}}) + "\n")
            rows.write("{}\n")
        measure.summary(p, "accept-to-live", 7, now, snapshot=shared)
        with open(path, "a") as rows:
            rows.write("{}\n")
        got = measure.summary(p, "scorecard-past-bar", 7, now, snapshot=shared)
        self.assertEqual(got["value"], 1)
        self.assertEqual(got, measure.summary(p, "scorecard-past-bar", 7, now))

    def test_failed_readers_are_local_and_keep_their_notes(self):
        def summary(p, name, window_days, *, now, snapshot):
            self.assertEqual(window_days, 7)
            if name == "broken":
                raise OSError("missing")
            return {"value": None, "note": "no samples"}

        with mock.patch.object(scorecard, "compute", side_effect=ValueError("no direction")), \
                mock.patch.object(measure, "MEASURES", {"broken": None, "empty": None}), \
                mock.patch.object(measure, "summary", summary):
            k.gen(self.p)
        inputs = k.load(self.p)["gens"]["1"]["inputs"]
        self.assertIn("no direction", inputs["direction_error"])
        self.assertIsNone(inputs["measures"]["broken"]["value"])
        self.assertIn("missing", inputs["measures"]["broken"]["note"])
        self.assertIn("no samples", inputs["measures"]["empty"]["note"])
        self.assertIn("broken: unread", self.file("gen-1", "setup.md"))
