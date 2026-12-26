"""T-5221. File the report without fabricating a model comparison or extending the deadline."""
# map-links: plugin/lib/sampo/smaller.py
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import helpers
from sampo import core as c, smaller as s, models as m
from test_smaller_pick import graded

START = "2026-01-01T00:00:00Z"
END = "2026-01-15T00:00:00Z"


class Report(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        state = Path(tmp.name, "state")
        state.mkdir()
        self.p = SimpleNamespace(root=tmp.name, dir=str(state), slug="test")
        self.note = state / "research/smaller-report.md"
        self.box = state / "research/models/smaller.json"
        self.gap = Path(tmp.name, "research/gap.jsonl")
        self.gap.parent.mkdir()
        self.gap.write_text(json.dumps(graded("base", 10, 2)) + "\n" + json.dumps(graded("actor", 9, 8)) + "\n")
        clock = mock.patch.object(c, "now", return_value=START)
        self.now = clock.start()
        self.addCleanup(clock.stop)
        ledger = mock.patch.object(c, "log_event")
        self.log = ledger.start()
        self.addCleanup(ledger.stop)

    def test_common_cases_only_and_final_blockers_do_not_fill_in_numbers(self):
        one = s.report(self.p, actor="actor", base="base", blockers=["pick=T-5219", "squeeze=T-5220"])
        self.assertEqual(one["missing"], ["pick", "squeeze"])
        self.assertFalse(one["ok"])
        a = one["actor"]
        self.assertEqual((a["n"], a["wins"], a["losses"], a["p"]), (9, 6, 0, .03125))
        self.assertAlmostEqual(a["lift_points"], 100 * 6 / 9)
        self.assertFalse(one["final"])
        self.assertEqual(self.log.call_args.args, (self.p, "smaller_report"))
        self.assertEqual(self.log.call_args.kwargs["data"]["actor"]["n"], 9)
        self.assertEqual(json.loads(self.box.read_text())["start"], START)
        self.now.return_value = END
        two = s.report(self.p)
        self.assertTrue(two["ok"] and two["final"])
        self.assertIsNone(two["pick"])
        self.assertEqual(two["squeeze"], [])
        for word in ("final", "T-5219", "T-5220", "sampo smaller pick", "sampo smaller squeeze", "wins", "losses"):
            self.assertIn(word, self.note.read_text())
        with self.assertRaises(ValueError):
            s.report(self.p, days=30)
        self.assertEqual(self.log.call_count, 2)

    def test_unpaired_actor_remains_missing_even_after_box_ends(self):
        for row in (dict(graded("actor", 1, 0), answered=["other"]), graded("actor", 10, 10, "s8-999")):
            self.gap.write_text(json.dumps(row) + "\n" + json.dumps(graded("base", 10, 2)) + "\n")
            result = s.report(self.p, actor="actor", base="base", days=1)
            self.assertIsNone(result["actor"])
            self.assertIn("sampo exam run", self.note.read_text())
            self.now.return_value = END
            self.assertFalse(s.report(self.p)["ok"])

    def test_invalid_inputs_no_overwrite_or_hidden_failure(self):
        for opts in [dict(blockers=["pick=unknown"]), dict(blockers=["other=T-1234"]),
                     dict(actor="base", base="base"), dict(days=0), dict(days=-1)]:
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                s.report(self.p, **opts)
        self.assertFalse(self.box.exists())
        self.box.parent.mkdir(parents=True, exist_ok=True)
        self.box.write_text("{")
        with self.assertRaises(ValueError):
            s.report(self.p)
        self.assertEqual(self.box.read_text(), "{")
        self.assertFalse(self.note.exists())
        self.log.assert_not_called()

    def test_malformed_compression_or_an_unrelated_record_is_not_a_number(self):
        for row in (dict(hits=5, base="base", n=7), dict(profile="other", run="unknown", hits=0)):
            s._append(self.p, "squeeze.jsonl", row)
        self.assertIn("squeeze", s.report(self.p)["missing"])

    def test_serve_pick_squeeze_and_report_with_a_real_loopback_transport(self):
        import test_models
        reply = {"message": {"content": "ok"}, "eval_count": 12, "eval_duration": 1000000000}
        tags = {"models": [{"name": n, "size": 100} for n in ("base", "draft")]}
        server = test_models.Fake([(200, x, None) for x in
                                   (tags, tags, reply, tags, tags, tags, reply, tags)])
        self.addCleanup(server.close)
        profiles = {k: dict(name=k, model=k, base_url=server.url, kind="openai") for k in ("base", "draft")}
        for patch in (mock.patch.object(m, "configured", return_value=(None, profiles)),
                      mock.patch.object(m, "resolve", side_effect=profiles.__getitem__),
                      mock.patch.object(m, "_gpu_file", return_value=str(Path(self.p.dir, "gpu.json"))),
                      mock.patch.object(m, "local_off", return_value=False), mock.patch.object(m, "refuse_here"),
                      mock.patch.object(s, "_capacity", return_value=999)):
            patch.start()
            self.addCleanup(patch.stop)
        m._tags.cache_clear()
        self.addCleanup(m._tags.cache_clear)
        self.assertEqual(s.serve(self.p, ["base"])[0]["status"], "served")
        self.assertEqual(s.pick(self.p)["best"]["profile"], "base")
        def runner(p, run, agent, **kw):
            return dict(run=run, model=kw["model"], answered={"holdout": sorted(kw["ids"])},
                        closed={"holdout": ["h-1", "h-3", "h-4"]})
        s.squeeze(self.p, "base", named=["draft"], runner=runner)
        result = s.report(self.p, actor="actor", base="base")
        self.assertTrue(result["ok"])
        self.assertEqual(result["squeeze"][0]["wins"], 2)
        self.assertEqual(result["pick"]["passed"], 2)
        self.assertIn("draft", self.note.read_text())
        self.assertNotIn("not-yet", self.note.read_text())
        self.assertFalse(Path(self.p.root, "research/models").exists())
        self.assertEqual(sum(r[0] == "POST" for r in server.seen), 2)


class Command(helpers.ForemanTestCase):
    def test_check_needs_numbers_inside_then_accepts_named_blockers_at_expiry(self):
        self.fm("init")
        args = ["smaller", "report", "--check", "--json"]
        first = self.fm(*args, "--days", "2", "--blocker", "actor=T-2971", "--blocker", "pick=T-5219", check=False)
        self.assertEqual(first.returncode, 1, first.stderr)
        self.assertFalse(json.loads(first.stdout)["final"])
        p = c.find_project(self.repo)
        box = Path(p.dir, "research/models/smaller.json")
        box.write_text(json.dumps(dict(json.loads(box.read_text()), start="2020-01-01T00:00:00Z")))
        self.assertEqual(self.fm(*args, check=False).returncode, 1)
        self.assertTrue(json.loads(self.fm(*args, "--blocker", "squeeze=T-5220").stdout)["final"])
        self.assertIn("final", self.fm("research", "show", "smaller-report").stdout)
        self.assertEqual(len(list(c.ledger_events(p, kinds={"smaller_report"}))), 3)
