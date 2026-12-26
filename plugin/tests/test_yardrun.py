"""T-5205: pinned comparisons, with only the external benchmark calls replaced by stand-ins."""
import contextlib
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, yardrun as y, yardstick


class YardFixture(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.local = dict(name="tester", model="custom", kind="openai", base_url="http://127.0.0.1:9876")
        self.claude = dict(name="reference", model="claude-sonnet", kind="anthropic", key_env="TEST_KEY",
                           base_url="https://api.anthropic.com")
        self.patch(y.models, "resolve", lambda model, purpose: self.local if model == "tester" else self.claude)
        self.gate = self.patch(y.models, "claude_gate")
        self.patch(y.models, "_key").return_value = "fixture-only"
        self.patch(y.models, "flag_off").return_value = False
        self.patch(y.budget, "usage_high").return_value = False
        self.patch(y.budget, "estimate").return_value = 1
        self.budget = self.patch(y.budget, "check")
        self.patch(y, "_catalog", lambda s: (None, [dict(instance_id="one", repo="repo")]) if s == "swe"
                   else ("test-tasks", [dict(id="two", category="db")]))
        self.ids = [f"T-{i:04}" for i in range(4)]
        self.goals = self.patch(y, "_goals", lambda p, r: (self.ids, "digest"))
        self.patch(y.long, "replica", lambda p, r, ids: contextlib.nullcontext(p))
        self.replay = self.patch(y.long, "run")
        self.patch(y.long, "grade", lambda p, r, a: dict(model="tester" if a == "smith" else "claude-sonnet",
                   agent=a, run=r, goals=[dict(id=i, true_done=True) for i in self.ids]))
        self.swe = self.patch(y.bench_swe, "run", self.solve)
        self.tb = self.patch(y.benchtb, "run_bench", lambda model, folder, out, **kw: dict(model=model,
                             tasks=[dict(id="two", category="db", harness="sampo", passed=True)]))

    def patch(self, obj, name, fn=None):
        return self.stack.enter_context(mock.patch.object(obj, name, side_effect=fn))

    def solve(self, model, **kw):
        return dict(model=model, results=[dict(instance_id="one", repo="repo", model=model,
                                               harness="sampo", resolved=model == "reference")])

    def command(self, *args, rc=0):
        import io
        from sampo import cli
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["-p", self.p.slug, "bench", "yardstick", *args, "--json"]), rc, err.getvalue())
        return json.loads(out.getvalue()) if out.getvalue() else err.getvalue()


class YardRun(YardFixture):
    def test_cli_dispatch_exact_suite_and_guard_rejections(self):
        data = self.command("pin", "--swe", "1", "--tbench", "1", "--replay", "l001")
        self.assertEqual(data["swe"], ["one"])
        result = self.command("run", "--arm", "local", "--model", "tester", "--suites", "swe")
        self.assertEqual(list(result["results"]), ["swe"])
        self.tb.assert_not_called()
        self.replay.assert_not_called()
        with mock.patch.object(c, "panicked", return_value=True):
            self.command("run", "--arm", "local", "--model", "tester", rc=2)
        self.swe.assert_called_once()
        bad = self.fm("bench", "yardstick", "run", "--arm", "wrong", check=False)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("claude", bad.stderr)

    def test_unavailable_models_are_not_a_green_run(self):
        self.command("pin", "--swe", "1")
        self.gate.side_effect = y.models.ModelError("private endpoint")
        result = self.command("run", "--arm", "claude", "--model", "reference", rc=1)
        self.assertIn("unavailable", result["skipped"]["swe"])
        self.swe.assert_not_called()

    def test_pin_once_both_arms_and_newest_only(self):
        data = y.pin(self.p, 1, 1, "l001")
        self.assertEqual((data["swe"], data["tbench"]), (["one"], ["two"]))
        with mock.patch.object(y.bench_swe, "pick", side_effect=AssertionError("picked again")):
            first = y.run(self.p, "local", "tester")
            self.assertIsNone(first["gap"]["all"]["gap"])
            other = y.run(self.p, "claude", "reference", final=True)
        self.gate.assert_called_once()
        self.budget.assert_called_once()
        for call in self.swe.call_args_list:
            self.assertEqual(call.kwargs["ids"], ["one"])
            self.assertEqual(call.kwargs["harnesses"], ("sampo",))
        for call in self.tb.call_args_list:
            self.assertEqual(call.kwargs["only"], ["two"])
        self.assertEqual([call.args[2] for call in self.replay.call_args_list], ["smith", "foreman"])
        self.assertEqual(self.replay.call_args.kwargs["limit"], 4)
        self.assertEqual(other["models"], dict(local="tester", claude="reference"))
        self.assertEqual(other["gap"]["all"]["paired"], 6)
        self.assertAlmostEqual(other["gap"]["all"]["gap"], 1 / 6)
        self.swe.side_effect = lambda **kwargs: dict(model="tester", results=[
            dict(instance_id="one", repo="repo", model="tester", harness="sampo", resolved=True)])
        latest = y.run(self.p, "local", "tester", ["swe"])
        self.assertEqual(latest["gap"]["all"]["paired"], 1)
        self.assertEqual(latest["gap"]["all"]["gap"], 0)
        saved = c.tail_jsonl(yardstick.ledger_path())[-1]
        self.assertEqual(saved["gap"], latest["gap"])
        self.assertEqual(saved["set"], data["key"])
        self.assertTrue(saved["paired"])
        self.swe.side_effect = self.solve
        y.pin(self.p, 1)
        self.assertEqual(y.run(self.p, "claude", "reference")["gap"]["all"]["paired"], 0)

    def test_failed_pin_pause_budget_and_wrong_arm_start_nothing(self):
        y.pin(self.p, 1)
        path = Path(y._path("yardstick-set.json"))
        before = path.read_bytes()
        with self.assertRaises(ValueError):
            y.pin(self.p, 2)
        self.assertEqual(path.read_bytes(), before)
        with mock.patch.object(c, "panicked", return_value=True), self.assertRaises(c.PolicyError):
            y.run(self.p, "local", "tester")
        self.budget.side_effect = y.budget.BudgetError("private budget context")
        for arm, model in (("claude", "reference"), ("local", "reference"), ("claude", "tester")):
            self.assertIn("swe", y.run(self.p, arm, model)["skipped"])
        for option in (dict(price=[1, 1]), dict(key_env="SECRET"), dict(cli_fallback=True)):
            with mock.patch.dict(self.local, option):
                self.assertIn("swe", y.run(self.p, "local", "tester")["skipped"])
        self.swe.assert_not_called()
        self.assertNotIn("private budget context", Path(y._path("yardstick-runs.jsonl")).read_text())

    def test_unavailable_suite_and_unrequested_session_are_not_losses(self):
        y.pin(self.p, 1, 1, "l001")
        self.tb.side_effect = y.benchtb.Stop("docker not ready")
        result = y.run(self.p, "claude", "reference")
        self.assertIn("docker", result["skipped"]["tbench"])
        self.assertIn("--final", result["skipped"]["replay"])
        self.replay.assert_not_called()
        self.assertNotIn("tbench:db", result["gap"])
        self.assertEqual(result["gap"]["all"]["paired"], 0)
        self.assertEqual(json.loads(Path(y._path("yardstick-runs.jsonl")).read_text())["skipped"], result["skipped"])

    def test_failed_or_malformed_latest_arm_cannot_refresh_a_previous_gap(self):
        y.pin(self.p, 1)
        y.run(self.p, "claude", "reference")
        initial = y.run(self.p, "local", "tester")
        self.assertEqual(initial["gap"]["all"]["paired"], 1)
        ledger = Path(yardstick.ledger_path())
        before = ledger.read_bytes()
        self.gate.side_effect = y.models.ModelError("private endpoint")
        unavailable = y.run(self.p, "claude", "reference")
        self.assertIsNone(unavailable["model"])
        path = y._path("yardstick-runs.jsonl")
        for results in (None, {"unknown": {}}, {"swe": {"one": []}},
                        {"swe": {"one": {"kind": "repo", "passed": "true"}}}):
            if results is not None:
                c.append_line(path, json.dumps(dict(unavailable, model="reference", results=results)))
            current = y.run(self.p, "local", "tester")
            self.assertEqual(current["models"], {"local": "tester"})
            self.assertEqual(current["gap"]["all"]["paired"], 0)
            self.assertIsNone(current["gap"]["all"]["gap"])
            self.assertEqual(ledger.read_bytes(), before)
