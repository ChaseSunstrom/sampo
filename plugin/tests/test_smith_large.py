"""Offline tests for the two-turn local worker and its trace replay."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from helpers import PLUGIN

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_large as runner  # noqa: E402


def answer(code, reason="stop"):
    return dict(reply=code, input_tokens=22, output_tokens=3, reason=reason)


def edit(body):
    return f"@@ file pkg/x.py\n{body}\n@@ end"


class TwoTurns(unittest.TestCase):
    def setUp(self):
        self.source = {"pkg/x.py": "original\n"}
        self.task = dict(name="other", message="fix this", hidden="tests/private.py", tests="private")

    def solve(self, replies, checks, public=""):
        self.events = []
        self.ask = mock.Mock(side_effect=replies)
        self.verify = mock.Mock(side_effect=checks)
        return runner.solve("req", self.source, {}, public, self.ask, self.events.append, self.verify)

    def test_fixed_case_order_and_model_identity(self):
        oss = runner.plan("gpt-oss:20b", "a")
        gemma = runner.plan("gemma4:12b", "b")
        self.assertEqual(oss["cases"], gemma["cases"])
        pairs = [[name, mode] for name, mode, _ in runner.compact.matrix("six", None)]
        self.assertEqual(oss["cases"], pairs + [[n, "request"] for n in runner.extra.NAMES])
        self.assertEqual(len(oss["cases"]), 14)
        with mock.patch.object(runner.tasks, "local_id", return_value="wrong"), \
                mock.patch.object(runner.http.client, "HTTPConnection") as http:
            with self.assertRaisesRegex(ValueError, "model changed"):
                runner.generate(oss, [], 3)
            http.assert_not_called()

    def test_inference_permission_is_per_invocation(self):
        argv = ["runner", "--model", "gpt-oss:20b", "--evidence", "unused"]
        with mock.patch.object(sys, "argv", argv), mock.patch("sys.stderr"), \
                mock.patch.object(runner.tasks.models, "local_off", return_value=True), \
                mock.patch.object(runner.tasks, "local_id") as lookup, self.assertRaises(SystemExit):
            try:
                runner.main()
            finally:
                lookup.assert_not_called()

    def test_a_pass_with_public_example_stops_after_one_reply(self):
        source, status = self.solve([answer(edit("done"))], [(True, "ok")], public="visible example")
        self.assertEqual((status, source["pkg/x.py"]), ("verified", "done\n"))
        self.assertEqual(self.ask.call_count, 1)

    def test_repairs_use_visible_failure_and_never_execute_truncated_replies(self):
        for reply in [answer(edit("bad")), answer(edit("bad"), reason="length")]:
            with self.subTest(reason=reply["reason"]):
                truncated = reply["reason"] == "length"
                checks = ([] if truncated else [(False, "AssertionError: wrong")]) + [(True, "ok")]
                source, status = self.solve([reply, answer(edit("ok"))], checks)
                self.assertEqual(self.verify.call_count, len(checks))
                self.assertEqual(source["pkg/x.py"], "ok\n")
                self.assertEqual(status, "verified")
                self.assertEqual(self.ask.call_count, 2)
                text = self.ask.call_args.args[0][-1]["content"]
                self.assertIn("truncated" if truncated else "wrong", text)

    def test_regression_only_review_protects_the_passing_snapshot(self):
        for review in [answer("ACCEPT"), answer("prose"), answer(edit("regressed"))]:
            source, status = self.solve([answer(edit("candidate")), review], [(True, ""), (False, "error")])
            self.assertEqual(source["pkg/x.py"], "candidate\n")
            self.assertEqual(status, "verified")
            self.assertIn("Only existing regression", self.ask.call_args.args[0][-1]["content"])

    def test_errors_do_not_earn_credit(self):
        for error, terminal in [(TimeoutError(), "timeout"), (OSError("unavailable"), "model_error")]:
            _, status = self.solve([answer(edit("candidate")), error], [(True, "")])
            self.assertEqual(status, terminal)
            self.assertEqual(self.events[-1]["event"], "error")

    def test_hidden_failure_counts_and_replay_detects_a_changed_prompt_without_inference(self):
        cfg = runner.plan("gpt-oss:20b", "a")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(runner.tasks, "check", side_effect=[True, False] * 2):
            path = Path(tmp) / "run"
            args = (path, cfg, self.task, "request", self.source, {})
            with mock.patch.object(runner, "generate", side_effect=[answer(edit("candidate")), answer("ACCEPT")]), \
                    mock.patch.object(runner.tasks.callcards, "_spawn", return_value=dict(
                        jail=None, rc=0, over=False, timed_out=False, out="passed 1\n", err="")):
                row = runner.run_case(*args, replay=False)
            self.assertEqual((row["calls"], row["input_tokens"], row["passed"]), (2, 44, False))
            with mock.patch.object(runner, "generate") as generate, \
                    mock.patch.object(runner.tasks, "verify", return_value=(True, "ok")):
                self.assertEqual(runner.run_case(*args, replay=True), row)
                log = path / "events.jsonl"
                messages = [json.loads(line) for line in log.read_text().splitlines()]
                messages[0]["messages"][1]["content"] = "different"
                log.write_text("".join(json.dumps(item) + "\n" for item in messages))
                with self.assertRaisesRegex(ValueError, "trace or source changed"):
                    runner.run_case(*args, replay=True)
                generate.assert_not_called()

    def test_all_reported_calls_and_failed_edits_count(self):
        report = runner.read(Path(runner.__file__).with_name("smith_large_results.json"))
        for model, thinking in runner.MODELS.items():
            with self.subTest(model=model):
                run = report["models"][model]
                self.assertEqual(run["think"], thinking)
                plan = runner.plan(model, run["local_id"])
                for key, cases in [("six", plan["cases"][:6]), ("eight", plan["cases"][6:])]:
                    batch = run[key]
                    rows = batch["attempts"]
                    self.assertEqual([[r["task"], r["mode"]] for r in rows], cases)
                    self.assertEqual(batch["summary"], runner.summary(rows))
                    first = batch["first_reply_audit"]
                    self.assertEqual(batch["first_reply_summary"], runner.summary(first))
                    self.assertEqual(batch["patch_summary"], runner.summary(batch["patch_audit"]))
                    self.assertEqual(batch["patch_summary"]["tokens"], batch["first_reply_summary"]["tokens"])
                    self.assertEqual(len(batch["patch_audit"]), len(rows))
                    for row, initial in zip(rows, first, strict=True):
                        self.assertEqual(row["local_id"], run["local_id"])
                        self.assertEqual(row["model"], model)
                        self.assertLessEqual(row["calls"], 2)
                        self.assertLessEqual(initial["calls"], 1)
                        for k in ("input_tokens", "output_tokens", "calls"):
                            self.assertLessEqual(initial[k], row[k])
                        for score in (row, initial):
                            self.assertFalse({"messages", "detail", "reply", "source"} & score.keys())
                            if score["passed"]:
                                self.assertTrue(score["regressions"] and score["held_out"] and score.get("example", True))
                                self.assertTrue(score.get("changed", True))

    def test_patch_blocks_require_unique_line_anchors_and_keep_unmentioned_context(self):
        from smith_patch import decode
        old = {"pkg/x.py": "start\nx\ny\nz\nend\n"}
        text = edit("@@\n x\n-y\n+Y\n@@\n z\n+next") + "\n@@ file pkg/new.py\n+a\n+b\n@@ end"
        result, patch = decode(old, text)
        self.assertTrue(patch)
        self.assertEqual(result, {"pkg/x.py": "start\nx\nY\nz\nnext\nend\n", "pkg/new.py": "a\nb\n"})
        self.assertEqual(decode(old, edit("changed")), ({"pkg/x.py": "changed\n"}, False))

    def test_incomplete_or_unanchored_patches_cannot_partly_apply(self):
        from smith_patch import decode
        old = {"pkg/x.py": "x\ny\nx\n"}
        for body in ["@@\n-x\n+new", "@@\n-no\n+yes", "@@\n+y", "@@\n-y\n+Y\n@@\n-y\n+Y", "@@\n y\ninvalid"]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                decode(old, edit(body))
        ok = edit("@@\n-y\n+Y")
        for bad in [ok + "\n" + ok, ok[:-3], ok + "\n@@ file tests/new.py\n+q\n@@ end",
                    ok + "\n@@ file pkg/a.py\n+one\nunfinished\n@@ end", ok + "\nprose"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                decode(old, bad)
        self.assertEqual(old, {"pkg/x.py": "x\ny\nx\n"})

    def test_patch_reader_rejects_truncation_before_calling_the_grader(self):
        from smith_patch import first
        with mock.patch.object(runner, "grade") as grade:
            score = first(answer(edit("@@\n-original\n+changed"), reason="length"),
                          self.task, self.source, {}, "request", True)
            self.assertFalse(score["passed"])
            self.assertEqual(score["terminal"], "format")
            grade.assert_not_called()

    def test_pair_uses_only_visible_checks_and_charges_both_draws(self):
        import smith_sample as sampling
        miss = dict(terminal="verified", passed=False, calls=1, input_tokens=7, output_tokens=3)
        hit = dict(miss, passed=True)
        score = sampling.pair(miss, hit)
        self.assertEqual((score["selected"], score["passed"], score["calls"]), (1, False, 2))
        self.assertEqual(score["input_tokens"] + score["output_tokens"], 20)
        score = sampling.pair(dict(miss, terminal="failed"), hit)
        self.assertEqual((score["selected"], score["passed"]), (2, True))
        late = sampling.pair(hit, dict(miss, terminal="timeout"))
        self.assertTrue(late["passed"])
        self.assertIsNone(sampling.pair_summary([late])["tokens_per_pass"])

    def test_fresh_temperature_has_the_same_case_order_and_no_new_inference_on_replay(self):
        import smith_sample as sampling
        original = runner.plan(sampling.MODEL, "a")
        fresh = sampling.settings("a")
        self.assertEqual(fresh["cases"], original["cases"])
        self.assertEqual((fresh["temperature"], fresh["calls"]), (0.35, 1))
        with mock.patch.object(runner, "generate") as gen, mock.patch.object(sampling, "read", return_value={}):
            with self.assertRaisesRegex(ValueError, "original run changed"):
                sampling.run(Path("resample"), fresh, previous=Path("original"))
            gen.assert_not_called()

    def test_fresh_and_paired_scores_match_the_published_rows(self):
        import smith_sample as sampling
        report = runner.read(Path(runner.__file__).with_name("smith_large_results.json"))
        for key in ("six", "eight"):
            original = report["models"][sampling.MODEL][key]
            fresh = report["resample"][key]
            rows = fresh["attempts"]
            self.assertEqual(fresh["summary"], runner.summary(rows))
            pairs = [sampling.pair(a, b) for a, b in zip(original["patch_audit"], rows, strict=True)]
            self.assertEqual(pairs, fresh["pairs"])
            self.assertEqual(sampling.pair_summary(pairs), fresh["pair_summary"])
            self.assertEqual(fresh["pair_summary"]["tokens"],
                             original["patch_summary"]["tokens"] + fresh["summary"]["tokens"])
            self.assertEqual([(r["task"], r["mode"]) for r in rows],
                             [(r["task"], r["mode"]) for r in original["attempts"]])

    def test_probe_selection_declines_all_or_returns_first_public_success(self):
        import smith_probes as probes
        items = [answer(edit("a")), answer(edit("b"))]
        with mock.patch.object(runner, "grade") as grader, \
                mock.patch.object(runner.tasks, "check", side_effect=[False, False, False, True, True]):
            self.assertEqual(probes.choose(self.source, {}, items), (0, None))
            self.assertEqual(probes.choose(self.source, {}, items), (2, {"pkg/x.py": "b\n"}))
            self.assertEqual(probes.choose(self.source, {}, items), (1, {"pkg/x.py": "a\n"}))
            grader.assert_not_called()
        self.assertEqual(probes.checks("names"), {})
        for task in probes.PROBES:
            code, = probes.checks(task).values()
            compile(code, task, "exec")

    def test_probe_totals_include_abstentions_at_full_cost(self):
        report = runner.read(Path(runner.__file__).with_name("smith_large_results.json"))
        for key in ("six", "eight"):
            fresh = report["resample"][key]
            batch = report["probes"][key]
            self.assertEqual(batch["summary"], runner.summary(batch["attempts"]))
            original = report["models"]["gpt-oss:20b"][key]["patch_audit"]
            for i, (row, pair) in enumerate(zip(batch["attempts"], fresh["pairs"], strict=True)):
                second = fresh["attempts"][i]
                self.assertEqual((row["task"], row["mode"]), (second["task"], second["mode"]))
                for k in ("calls", "input_tokens", "output_tokens"):
                    self.assertEqual(row[k], pair[k])
                index = row["selected"]
                self.assertIn(index, (0, 1, 2))
                self.assertEqual(row["terminal"], "verified" if index else "abstain")
                selected = [None, original[i], second][index]
                self.assertEqual(row["passed"], bool(selected and selected["passed"]))

    def test_prior_probe_comparison_includes_every_public_pass(self):
        import smith_probes as probes
        bench = Path(runner.__file__).parent
        record = runner.read(bench / "smith_large_results.json")
        early = runner.read(bench / "smith_compact_results.json")
        first = record["models"]["gpt-oss:20b"]
        self.assertEqual(set(record["prior"]), {"qwen", "mimo", "single", "repair", "original"})
        for key, rows in record["prior"].items():
            if key == "original":
                scores = first["six"]["patch_audit"] + first["eight"]["patch_audit"]
            else:
                scores = early[key].get("first_reply_audit", early[key]["attempts"])
            expected = [(i, s["passed"]) for i, s in enumerate(scores, 1) if s["terminal"] == "verified"]
            self.assertEqual([(r["index"], r["held_out"]) for r in rows], expected)
            for row in rows:
                self.assertEqual(row["probe"] is not None, row["task"] in probes.PROBES)

    def test_fallback_never_uses_hidden_failures_to_force_a_retry(self):
        from smith_cascade import select
        first = dict(task="t", public=True, passed=False, input_tokens=50, output_tokens=8)
        second = dict(first, passed=True, input_tokens=59)
        result = select(first, second)
        self.assertEqual((result["calls"], result["selected"], result["passed"]), (1, 1, False))
        result = select(dict(first, public=False), second)
        self.assertEqual((result["calls"], result["selected"], result["passed"]), (2, 2, True))
        self.assertEqual(result["input_tokens"] + result["output_tokens"], 125)

    def test_all_model_orders_match_the_charged_first_replies(self):
        import hashlib
        import smith_cascade as cascade
        import smith_patch as patch
        record = runner.read(Path(runner.__file__).with_name("smith_large_results.json"))
        both = record["fallback"]
        self.assertEqual(both["strict"]["reader_sha256"],
                         hashlib.sha256(Path(patch.__file__).read_bytes()).hexdigest())
        for key in ("strict", "native"):
            group = both[key]
            for model, rows in group["candidates"].items():
                self.assertEqual([r["task"] for r in rows], list(runner.extra.NAMES))
                if model != "original":
                    self.assertEqual(rows, both["strict"]["candidates"][model])
            orders = cascade.compare(group["candidates"])
            self.assertEqual(group["orders"], {k: v["summary"] for k, v in orders.items()})

    def test_independent_native_replay_uses_the_same_first_call_costs(self):
        report = runner.read(Path(runner.__file__).with_name("smith_large_results.json"))
        native = report["fallback"]["native"]
        for key, group in [("six", slice(6)), ("eight", slice(6, None))]:
            low = report["models"]["gpt-oss:20b"][key]["patch_audit"]
            fresh = report["resample"][key]["attempts"]
            replies = native["six"] if key == "six" else native["candidates"]["original"]
            for source, regraded in ((low, replies), (fresh, native["fresh"][group])):
                for before, after in zip(source, regraded, strict=True):
                    for k in ("input_tokens", "output_tokens"):
                        self.assertEqual(before[k], after[k])
                    if after["passed"]:
                        self.assertTrue(after["public"])
                    if after["public"]:
                        self.assertTrue(after["visible"])

    def test_candidates_are_graded_independently_after_selection(self):
        record = runner.read(Path(runner.__file__).with_name("smith_large_results.json"))
        for group in record["fallback"].values():
            rows = group["six"] + group["fresh"]
            for replies in group["candidates"].values():
                rows.extend(replies)
            for row in rows:
                self.assertEqual(row["held_out"] is not None, row["visible"])
                self.assertEqual(row["passed"], row["public"] and row["held_out"])
                if row["public"]:
                    self.assertTrue(row["visible"])
