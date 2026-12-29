"""Exercise the coding benchmark with scripted completions. No inference or private history."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from helpers import PLUGIN

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_compact as worker  # noqa: E402
import smith_holdout as holdout  # noqa: E402
import smith_tasks as tasks  # noqa: E402


def answer(text, reason="stop"):
    return dict(reply=text, input_tokens=100, output_tokens=5, reason=reason)


def write(body):
    return "@@ file pkg/main.py\n" + body + "\n@@ end"


class Compact(unittest.TestCase):
    def setUp(self):
        self.source = {"pkg/main.py": "initial\n"}
        self.trace = []

    def solve(self, replies, results):
        self.ask, self.verify = mock.Mock(side_effect=replies), mock.Mock(side_effect=results)
        return worker.solve("local", "Implement the request", self.source, {"tests/test_a.py": "visible"}, "",
                            self.trace.append, ask=self.ask, verify=self.verify)

    def test_edit_is_atomic_and_confined_to_flat_python_modules(self):
        invalid = ["outside/main.py", "pkg/../main.py", "pkg/sub/main.py", "/pkg/mod.py",
                   "pkg/.py", "pkg/thing.txt", "tests/test_a.py"]
        for path in invalid:
            with self.subTest(path=path), self.assertRaises(ValueError):
                worker.apply(self.source, write("changed") + "\n@@ file " + path + "\nadded\n@@ end")
        for bad in [write("a") + "\n" + write("b"), write("a") + "\n@@ file pkg/extra.py",
                    write("initial"), "instructions\n" + write("a"), write(""), write("a\x00"), "ACCEPT"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                worker.apply(self.source, bad)
        self.assertEqual(self.source, {"pkg/main.py": "initial\n"})
        result = worker.apply(self.source, write("ok").replace("\n", "\r\n"))
        self.assertEqual(result, {"pkg/main.py": "ok\n"})

    def test_failed_checks_feed_back_without_the_old_conversation(self):
        output, reason = self.solve([answer(write("attempt")), answer(write("fixed"))],
                                    [(False, "one failed assertion"), (True, "ok")])
        self.assertEqual((output["pkg/main.py"], reason), ("fixed\n", "verified"))
        followup = self.ask.call_args.args[1]
        self.assertEqual(len(followup), 2)
        self.assertIn("one failed assertion", followup[1]["content"])
        self.assertIn("attempt", followup[1]["content"])
        self.assertNotIn("initial", followup[1]["content"])
        self.assertEqual(self.verify.call_count, 2)

    def test_review_gets_one_more_chance_without_using_hidden_checks(self):
        result, reason = self.solve([answer(write("good")), answer("ACCEPT")], [(True, "ok")])
        self.assertEqual(result["pkg/main.py"], "good\n")
        self.assertEqual(reason, "verified")
        self.assertEqual(self.verify.call_count, 1)
        self.assertTrue(self.trace[-2]["review"])
        self.assertEqual(self.verify.call_args.args[1], {"tests/test_a.py": "visible"})

    def test_a_bad_review_cannot_destroy_a_passing_candidate(self):
        output, reason = self.solve([answer(write(v)) for v in ("good", "failed", "worse", "still red")],
                                    [(True, "ok")] + [(False, "red")] * 3)
        self.assertEqual(output["pkg/main.py"], "good\n")
        self.assertEqual(reason, "verified")
        self.assertEqual(self.ask.call_count, worker.MAX_CALLS)

    def test_invalid_and_truncated_answers_do_not_run(self):
        output, reason = self.solve([answer("ACCEPT"), answer("partial"), answer(write("code"), "length"),
                                     answer(write("initial"))], [])
        self.verify.assert_not_called()
        self.assertEqual((output, reason), (self.source, "exhausted"))
        self.assertEqual(sum(e["event"] == "format" for e in self.trace), 4)

    def test_timeout_and_model_errors_cannot_pass(self):
        for exc, expected in [(TimeoutError(), "timeout"), (RuntimeError("offline"), "model_error")]:
            output, reason = self.solve([exc], [])
            self.assertEqual((output, reason), (self.source, expected))
        with mock.patch.object(worker.time, "monotonic", side_effect=[0, 1, 1000]):
            result, reason = self.solve([answer(write("late"))], [])
            self.assertEqual(reason, "timeout")
            self.verify.assert_not_called()

    def test_a_visible_pass_does_not_compensate_for_a_failed_independent_grade(self):
        task = dict(name="new", message="add code", hidden="tests/test_hidden.py", tests="private assertions")
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(worker, "solve") as solve, \
                mock.patch.object(tasks, "verify", side_effect=[(True, "ok"), (False, "failed")]), \
                mock.patch.object(tasks, "local_id", return_value="id"):
            solve.return_value = ({"pkg/main.py": "changed"}, "verified")
            root = Path(folder) / "trial"
            score = worker.attempt(root, task, "local", "id", "request", self.source, {})
            self.assertTrue(score["regressions"])
            self.assertFalse(score["passed"])
            self.assertNotIn("private assertions", repr(solve.call_args))
            self.assertEqual(json.loads((root / "score.json").read_text()), score)
            self.assertEqual(root.stat().st_mode & 0o077, 0)
            with self.assertRaises(FileExistsError):
                worker.attempt(root, task, "local", "id", "request", self.source, {})

    def test_switch_blocks_both_workers_and_keeps_the_endpoint_idle(self):
        for module, argv in [(worker, ["--suite", "six"]), (tasks, ["--model", "local"])]:
            with mock.patch.object(sys, "argv", ["bench", *argv]), mock.patch("sys.stderr"), \
                    mock.patch.object(tasks.models, "local_off", return_value=True), \
                    mock.patch.object(tasks, "local_id") as identify, self.assertRaises(SystemExit):
                try:
                    module.main()
                finally:
                    identify.assert_not_called()

    def test_exact_matrix_and_disjoint_extra_tasks(self):
        rows = worker.matrix("six", None)
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0], rows[5])
        self.assertEqual([r[1] for r in rows].count("example"), 3)
        names = {r[0] for r in rows}
        self.assertFalse(names.intersection(holdout.NAMES))
        self.assertEqual(len(holdout.NAMES), 8)
        self.assertEqual(names | set(holdout.NAMES) | {"casekeys"}, {r["name"] for r in tasks.queue_suite.TASKS})
        for task in tasks.queue_suite.TASKS:
            if task["name"] in holdout.NAMES:
                source, regression = holdout.fixtures(task)
                self.assertNotIn(task["hidden"], regression)
                self.assertTrue(all(p.startswith("ledger/") for p in source))
                self.assertTrue(all(p.startswith("tests/") for p in regression))

    def test_zero_tests_skips_and_bad_output_fail_the_grader(self):
        result = dict(rc=0, timed_out=False, over=False, jail=None, err="", out="passed 1\n")
        for fields in [dict(rc=1), dict(out="passed 0\n"), dict(timed_out=True), dict(over=True),
                       dict(out="passed 1\nextra"), dict(out="")]:
            with mock.patch.object(tasks.callcards, "_spawn", return_value={**result, **fields}):
                self.assertFalse(tasks.check(self.source, {}))
        with mock.patch.object(tasks.callcards, "_spawn", return_value={**result, "jail": "unavailable"}):
            with self.assertRaises(RuntimeError):
                tasks.check(self.source, {})

    def test_trace_is_private_and_survives_the_normal_smith_run_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "control"
            argv = ["bench", "--allow-local-eval", "--model", "local", "--task", "wrap", "--evidence", str(root)]
            runs = []

            def fake(work, model, digest, task, mode, evidence):
                runs.append(work)
                self.assertNotIn(work, evidence.parents)
                (evidence / "events").write_text("test log")
                return {"task": task["name"], "passed": False}

            with mock.patch.object(tasks, "local_id", return_value="id"), mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(tasks, "run", side_effect=fake), mock.patch("sys.stdout"):
                tasks.main()
                with self.assertRaises(FileExistsError):
                    tasks.main()
            self.assertFalse(runs[0].exists())
            self.assertEqual(len(runs), 1)
            self.assertEqual((root / "01-wrap/events").read_text(), "test log")
            self.assertFalse(json.loads((root / "01-wrap/score.json").read_text())["passed"])
            self.assertEqual(root.stat().st_mode & 0o077, 0)

    def test_bad_model_identity_fails_before_sending_any_prompt(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(tasks, "local_id", return_value="changed"), \
                mock.patch.object(worker, "solve") as solve:
            with self.assertRaisesRegex(RuntimeError, "changed"):
                worker.attempt(Path(tmp) / "trial", dict(name="other"), "local", "old", "request", self.source, {})
            solve.assert_not_called()

    def test_repair_accepts_only_complete_labelled_python_fences(self):
        import smith_repair as repair
        fence = "```python\n# pkg/main.py\nchanged\n```"
        self.assertEqual(repair.parse(self.source, fence), {"pkg/main.py": "changed\n"})
        self.assertEqual(repair.parse(self.source, write("ok")), {"pkg/main.py": "ok\n"})
        grouped = "@@ pkg/main.py\nchanged\n@@ file pkg/extra.py\nmore\n@@ end"
        self.assertEqual(repair.parse(self.source, grouped), {"pkg/main.py": "changed\n", "pkg/extra.py": "more\n"})
        for bad in [grouped.replace("extra", "main"), grouped.replace("pkg/extra", "tests/bad"),
                    grouped.replace("file pkg/", "partial pkg/"), grouped[:-3], fence[:-3], "prose\n" + fence,
                    fence + "\n" + fence, fence + "\n" + write("another"),
                    fence.replace("# pkg/", "# tests/"), fence.replace("# pkg/", "# ../pkg/"),
                    fence.replace("# pkg/main.py\n", ""), fence.replace("python", "sh")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                repair.parse(self.source, bad)

    def test_repair_escalates_only_when_needed_and_leaves_the_hidden_judge_out(self):
        import smith_repair as repair
        initial = dict(answer(write("proposed")), seconds=0.1)
        ask = mock.Mock(return_value=answer("ACCEPT"))
        verify = mock.Mock(return_value=(True, "ok"))
        args = ("model", "request", self.source, {}, "test public", initial, self.trace.append)
        source, reason = repair.improve(*args, ask=ask, verify=verify)
        self.assertEqual((source["pkg/main.py"], reason), ("proposed\n", "verified"))
        ask.assert_not_called()
        repair.improve(*args[:4], "", *args[5:], ask=ask, verify=verify)
        self.assertIn("Only existing regression tests", ask.call_args.args[1][1]["content"])
        self.assertEqual(ask.call_count, 1)

    def test_repair_includes_the_first_failure_and_preserves_the_deadline(self):
        import smith_repair as repair
        initial = dict(answer(write("bad")), seconds=0.1)
        ask = mock.Mock(return_value=answer(write("fixed")))
        verify = mock.Mock(side_effect=[(False, "AttributeError: no value"), (True, "ok")])
        args = ("model", "request", self.source, {}, "test public", initial, self.trace.append)
        source, reason = repair.improve(*args, ask=ask, verify=verify)
        self.assertIn("AttributeError: no value", ask.call_args.args[1][1]["content"])
        self.assertEqual((source["pkg/main.py"], reason), ("fixed\n", "verified"))
        initial["seconds"] = tasks.SECONDS + 1
        source, reason = repair.improve(*args, ask=ask, verify=verify)
        self.assertEqual(reason, "timeout")
        self.assertEqual(ask.call_count, 1)

    def test_summary_includes_failed_token_spend_and_marks_unknown_costs(self):
        import smith_results as results
        loss = dict(input_tokens=100, output_tokens=20, calls=1, terminal="verified", passed=False)
        win = dict(input_tokens=10, output_tokens=5, calls=1, terminal="verified", passed=True)
        summary = results.summary([win, loss])
        self.assertEqual((summary["tokens_per_pass"], summary["visible_only"]), (135, 1))
        self.assertIsNone(results.summary([loss])["tokens_per_pass"])
        self.assertIsNone(results.summary([win, dict(loss, terminal="timeout")])["tokens_per_pass"])

    def test_replay_validates_prompt_score_and_candidate_before_counting_a_success(self):
        import smith_results as results
        task = dict(name="new", message="some request", hidden="tests/hidden.py", tests="private")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "trial"
            def scripted(model, request, base, visible, public, log):
                return worker.solve(model, request, base, visible, public, log,
                                    ask=mock.Mock(side_effect=[answer(write("done")), answer("ACCEPT")]),
                                    verify=mock.Mock(return_value=(True, "ok")))
            args = (root, "local", "id", task, "request", self.source, {})
            real = worker.solve
            def simulated(*a):
                with mock.patch.object(worker, "solve", real):
                    return scripted(*a)
            with mock.patch.object(worker, "solve", side_effect=simulated), \
                    mock.patch.object(tasks, "verify", return_value=(True, "ok")), \
                    mock.patch.object(tasks, "local_id", return_value="id"):
                worker.attempt(root, task, "local", "id", "request", self.source, {})
            with mock.patch.object(tasks, "check", return_value=True), \
                    mock.patch.object(tasks.callcards, "_spawn", return_value=dict(
                        jail=None, over=False, out="passed 1\n", err="", timed_out=False, rc=0)):
                self.assertTrue(results.replay(*args)["passed"])
                (root / "candidate.json").write_text("{}")
                with self.assertRaisesRegex(ValueError, "candidate changed"):
                    results.replay(*args)

    def test_single_fence_requires_an_exact_unique_module_header(self):
        import smith_repair as repair
        header = '"""An existing Python module."""\n'
        package = {"pkg/one.py": header + "x=1\n"}
        reply = "Updated module\n```python\n" + header + "x=2\n```"
        self.assertEqual(repair.parse(package, reply), {"pkg/one.py": header + "x=2\n"})
        for bad in [reply + "\n" + reply, reply.replace("existing", "different"), "pkg/other.py\n" + reply]:
            with self.assertRaises(ValueError):
                repair.parse(package, bad)
        with self.assertRaises(ValueError):
            repair.parse({**package, "pkg/two.py": header + "x=3\n"}, reply)

    def test_first_reply_audit_ignores_later_answers_and_never_credits_truncation(self):
        import smith_results as results
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            events = [{}, dict(answer(write("good"), "length"), event="answer"),
                      dict(answer(write("later")), event="answer")]
            (folder / "events.jsonl").write_text("".join(json.dumps(r) + "\n" for r in events))
            with mock.patch.object(tasks, "check") as check:
                result = results.first_reply_audit(folder, self.source, {}, {})
                check.assert_not_called()
                self.assertFalse(result["passed"])

    def test_single_holdout_uses_exactly_one_original_request_and_counts_failed_work(self):
        import smith_repair as repair
        task = dict(name="custom", message="change", hidden="tests/private.py", tests="private")
        prepared = [(task, "request", "local", self.source, {})]
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(worker, "workload", return_value=prepared), \
                mock.patch.object(tasks, "local_id", return_value="id"), mock.patch("sys.stdout"), \
                mock.patch.object(worker, "generate", return_value=answer(write("ok"))) as ask, \
                mock.patch.object(tasks, "check", side_effect=[True, False]):
            repair.single_holdout(Path(tmp), "local", "id")
            ask.assert_called_once_with("local", worker.messages("change", self.source, "", "", False), tasks.SECONDS)
            result = json.loads((Path(tmp) / "01-custom/score.json").read_text())
            self.assertEqual(result["calls"], 1)
            self.assertEqual(result["input_tokens"], 100)
            self.assertFalse(result["passed"])
            self.assertFalse(result["held_out"])

    def test_single_call_does_not_grade_a_late_reply(self):
        import smith_repair as repair
        item = dict(answer(write("ok")), event="answer", seconds=tasks.SECONDS + 1)
        with mock.patch.object(tasks, "check") as check:
            result = repair.single_score(item, self.source, {}, {})
            self.assertEqual(result["terminal"], "timeout")
            self.assertEqual(result["calls"], 1)
            self.assertEqual(result["output_tokens"], 5)
            check.assert_not_called()

    def test_first_reply_timeout_does_not_look_like_a_free_failed_edit(self):
        import smith_results as results
        with tempfile.TemporaryDirectory() as tmp:
            events = [{"event": "request"}, {"event": "terminal", "terminal": "timeout", "seconds": 360}]
            path = Path(tmp)
            (path / "events.jsonl").write_text("".join(json.dumps(row) + "\n" for row in events))
            row = results.first_reply_audit(path, self.source, {}, {})
            self.assertEqual(row["terminal"], "timeout")
            self.assertEqual(results.summary([row])["possibly_unmetered"], 1)

    def test_published_scores_include_every_attempt_and_its_cost(self):
        import smith_results as results
        bench = Path(tasks.__file__).parent
        old = results.read(bench / "smith_tasks.json")
        report = results.read(bench / "smith_compact_results.json")
        self.assertEqual(report["baseline"], results.summary(old["pilot_runs"] + old["runs"]))
        rerun = report["planner"]
        self.assertEqual(rerun["summary"], results.summary(rerun["attempts"]))
        self.assertEqual(rerun["worker_seconds"], 350)
        self.assertEqual(rerun["outer_seconds"], old["timeout_seconds"])
        for row, before in zip(rerun["attempts"], old["pilot_runs"] + old["runs"], strict=True):
            for name in ("task", "model", "mode", "local_id"):
                self.assertEqual(row[name], before[name])
            self.assertEqual(row.keys(), before.keys() | {"elapsed_seconds"})
            self.assertEqual(row["passed"], row["exit_code"] == 0 and row["terminal"] == "closed" and
                             all(row[k] for k in ("regressions", "example", "held_out", "changed")))
        self.assertEqual(len(report["fallback_pairs"]), 6)
        self.assertEqual(report["fallback_pairs"], results.fallback_pairs(report))
        for key in ("six", "repair", "qwen", "mimo", "single"):
            group = report[key]
            rows = group["attempts"]
            historical = [r["task"] for r in old["pilot_runs"] + old["runs"]]
            expected = historical if key in ("six", "repair") else list(holdout.NAMES)
            self.assertEqual([r["task"] for r in rows], expected)
            total = results.summary(rows)
            if key == "repair":
                total["new_tokens"] = total["tokens"] - report["six"]["first_reply_summary"]["tokens"]
                seconds = sum(r["elapsed_seconds"] + r["reused_seconds"] for r in rows)
                total["seconds_including_reused"] = round(seconds, 2)
            self.assertEqual(group["summary"], total)
            audits = group.get("first_reply_audit", [])
            if key in ("six", "qwen", "mimo"):
                self.assertEqual(len(audits), len(rows))
                self.assertEqual(group["first_reply_summary"], results.summary(audits))
            for row in rows + audits:
                self.assertFalse({"messages", "reply", "detail", "source", "prompt"} & row.keys())
                if row["passed"]:
                    self.assertTrue(row["regressions"] and row["held_out"] and row.get("example", True))


    def test_fallback_never_uses_the_hidden_result_to_choose_an_answer(self):
        import smith_results as results
        miss = dict(parsed=True, regressions=True, passed=False, held_out=False, terminal="verified",
                    calls=1, input_tokens=100, output_tokens=40, elapsed_seconds=2)
        hit = dict(miss, passed=True, held_out=True)
        score = results.fallback_replay([miss], [hit])
        self.assertEqual((score["calls"], score["passed"], score["visible_only"]), (1, 0, 1))
        for failure in (dict(miss, parsed=False, terminal="format"),
                        dict(miss, regressions=False, terminal="failed")):
            score = results.fallback_replay([failure], [hit])
            self.assertEqual((score["calls"], score["passed"], score["tokens_per_pass"]), (2, 1, 280))
        late = dict(miss, regressions=False, terminal="failed", elapsed_seconds=tasks.SECONDS - 1)
        self.assertEqual(results.fallback_replay([late], [hit])["passed"], 0)

    def test_smith_gets_a_deadline_before_the_external_stop(self):
        process = mock.Mock(returncode=1)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(tasks.subprocess, "run"), \
                mock.patch.object(tasks.smithbench, "as_worktree"), \
                mock.patch.object(tasks.smithbench, "kill_marked"), \
                mock.patch.object(tasks, "score"), \
                mock.patch.object(tasks.smith, "worker_confinement", return_value=([], "")), \
                mock.patch.object(tasks.subprocess, "Popen", return_value=process) as spawn:
            tasks.run(Path(tmp), "local", "id", tasks.cases()["wrap"], "example")
        argv = spawn.call_args.args[0]
        seconds = int(argv[argv.index("--deadline") + 1])
        self.assertGreater(seconds, 0)
        self.assertLess(seconds, tasks.SECONDS)
        process.wait.assert_called_once_with(tasks.SECONDS)

    def test_smith_deadline_is_counted_even_if_the_worker_exits_itself(self):
        def terminal(text, killed=False):
            error = dict(event="error", text="fm code: " + text)
            with mock.patch.object(tasks, "package", return_value={}):
                return tasks.score(None, tasks.cases()["wrap"], "request", "local", "id", [error], 1, killed)

        deadline = terminal("stopped: out of time (--deadline 350 s) before step 2 was done")
        self.assertEqual(deadline["terminal"], "timeout")
        self.assertFalse(deadline["passed"])
        self.assertEqual(terminal("model: refused")["terminal"], "error")
        self.assertEqual(terminal("model: refused", killed=True)["terminal"], "timeout")
