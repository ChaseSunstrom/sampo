import os
import unittest
from unittest import mock

from sampo_local_eval import EXERCISES, REPRO, ask, prompt, repro_prompt, score


@unittest.skipUnless(os.path.exists("/usr/bin/bwrap"), "requires local evaluator sandbox")
class LocalRepairs(unittest.TestCase):
    def test_starting_functions_are_red_in_each_mode_and_repro_is_independent(self):
        for name, case in EXERCISES.items():
            with self.subTest(name=name):
                self.assertIn(score(case, case.source), range(len(case.checks)))
                self.assertNotIn(REPRO[name][0], [args for args, _ in case.checks])
                self.assertEqual(score(case._replace(checks=(REPRO[name],)), case.source), 0)
                self.assertNotIn("assert repair(", prompt(case, True))
                self.assertIn("assert repair(", repro_prompt(name))

    def test_one_fence_and_redundant_math_import_are_accepted(self):
        case = EXERCISES["deadline"]
        solution = """import math
def repair(base, secs, limit, ceiling):
    try:
        valid = type(limit) in (int, float) and math.isfinite(limit) and limit > 0
    except OverflowError:
        valid = False
    return float(max(base, min(2 * max(secs, limit if valid else secs), ceiling)))"""
        self.assertEqual(score(case, f"```python\n{solution}\n```\nSummary"), len(case.checks))
        self.assertEqual(score(case, solution.replace("limit, ceiling", "limit, other")), -1)
        self.assertEqual(score(case, f"```{solution}```\n```{solution}```"), -1)

    def test_errors_cannot_pass_null_or_nested_numeric_answers(self):
        case = EXERCISES["cut"]._replace(checks=((["a", "b"], None), (["b", "c"], [{"n": 1}])))
        self.assertEqual(score(case, "def repair(code, out): return 1/0"), 0)
        self.assertEqual(score(case, "def repair(code, out): return [{'n': True}]"), 0)
        self.assertEqual(score(case, "def repair(code, out): return [{'n': 1.0}]"), 1)
        self.assertEqual(score(case, "def repair(code, out): return None"), 1)

    def test_submission_rejections_are_distinct_from_host_failures(self):
        import sampo_local_eval as m
        case = EXERCISES["cut"]
        self.assertEqual(m.assess(case, "```a``` ```b```"), (None, "format"))
        self.assertEqual(m.assess(case, "def repair("), (None, "syntax"))
        self.assertEqual(m.assess(case, "def repair(): pass"), (None, "rejected"))
        with mock.patch.object(m.subprocess, "run", side_effect=OSError):
            self.assertEqual(m.assess(case, case.source), (None, "sandbox"))
            self.assertEqual(score(case, case.source), -1)

    def test_invalid_or_unbounded_submissions_fail_closed(self):
        case = EXERCISES["cut"]
        for body in ("import os", "while True: pass"):
            self.assertEqual(score(case, "def repair(code, out):\n    " + body), -1)
        self.assertEqual(score(case, "def repair(code, out): return 1"), 0)


class LocalOnly(unittest.TestCase):
    @mock.patch("http.client.HTTPConnection")
    def test_http_error_is_local_and_response_text_is_not_logged(self, connect):
        client = connect.return_value
        client.getresponse.return_value.status = 503
        with self.assertRaisesRegex(RuntimeError, "HTTP 503"):
            ask(12000, "model", "example", False)
        connect.assert_called_once_with("127.0.0.1", 12000, timeout=90)
        client.close.assert_called_once()
        client.getresponse.return_value.read.assert_not_called()


class RegisteredComparison(unittest.TestCase):
    def setUp(self):
        import sampo_local_eval as evaluation
        from pathlib import Path
        self.evaluation = evaluation
        self.plan = Path(evaluation.__file__).resolve().parents[1] / "docs" / "local-eval-plan.json"
        self.spec, self.digest = evaluation.read_plan(self.plan)

    @mock.patch("sampo_local_eval.ask")
    @mock.patch("sampo_local_eval.score")
    def test_no_plan_no_calls_and_a_preview_never_runs_the_model(self, grade, ask_model):
        import contextlib
        import io
        import json
        out = io.StringIO()
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(out):
            with self.assertRaises(SystemExit):
                self.evaluation.main(["--execute", "any"])
            self.evaluation.main(["--plan", str(self.plan), "--dry-run"])
        preview = json.loads(out.getvalue())
        self.assertEqual(preview["plan"], self.digest)
        self.assertEqual(preview["calls"], 0)
        for key in ("arms", "stop", "bars", "decoys"):
            self.assertEqual(preview["preview"][key], self.spec[key])
        grade.assert_not_called()
        ask_model.assert_not_called()

    @mock.patch("sampo_local_eval.ask")
    def test_changes_after_preview_and_wrong_endpoints_fail_before_inference(self, ask_model):
        import contextlib
        import io
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            for digest, port in (("changed", self.spec["port"]), (self.digest, 1)):
                with self.assertRaises(SystemExit):
                    self.evaluation.main(["--plan", str(self.plan), "--execute", digest, "--port", str(port)])
        ask_model.assert_not_called()

    def test_required_bars_and_decoy_cannot_be_skipped(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.json"
            for changes in ({"bars": {}}, {"pilot": ["spend"]}, {"decoys": []}, {"stop": {}},
                            {"arms": self.spec["arms"][:1] * 2}, {"remaining": ["spend", "cut"]}):
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    path.write_text(json.dumps(dict(self.spec, **changes)))
                    self.evaluation.read_plan(path)

    def trial(self, fail=None):
        module = self.evaluation
        self.rows = []

        def grade(case, code):
            if code == EXERCISES["spend"].source:
                return 1
            if code == "stub" and ((fail == "decoy" and case is module.CONTROL) or
                                   (fail == "pilot" and case is not module.CONTROL)):
                return 0
            return len(case.checks)

        with mock.patch.object(module, "score", side_effect=grade), mock.patch.object(
                module, "ask", return_value=("stub", 1, 10, 3, "length" if fail == "cut" else "stop")) as ask_model:
            self.calls = ask_model
            module.compare(self.spec, self.digest, self.rows.append)

    def test_three_paired_items_precede_any_remaining_call_and_never_repeat(self):
        self.trial()
        self.assertEqual(self.calls.call_count, 10)
        self.assertEqual(self.rows[6]["pilot_passed"], True)
        self.assertEqual(self.rows[-1]["repairs"], [4, 4])
        self.assertEqual(self.rows[-1]["tokens"], [65, 65])
        self.assertEqual(len({(r["mode"], r["case"]) for r in self.rows if "case" in r}), 10)

    def test_failed_pilot_or_budget_cannot_start_the_remaining_cases(self):
        for reason, count in (("pilot", 6), ("decoy", 5), ("cut", 1), ("tokens", 1)):
            with self.subTest(reason=reason):
                if reason == "tokens":
                    self.spec["stop"]["max_tokens"] = 12
                with self.assertRaises(RuntimeError):
                    self.trial(reason)
                self.assertEqual(self.calls.call_count, count)
                self.assertFalse(any(r.get("pilot_passed") for r in self.rows))

    @unittest.skipUnless(os.path.exists("/usr/bin/bwrap"), "requires local evaluator sandbox")
    def test_correct_control_and_actual_loopback_preview(self):
        case = self.evaluation.CONTROL
        self.assertEqual(score(case, case.source), len(case.checks))


class RecoveryComparison(unittest.TestCase):
    references = {
        "journal": """def repair(names, task):
    return [n for n in names if re.fullmatch(r'T-[0-9]+[.]jsonl', n) and (not task or n == task + '.jsonl')]""",
        "waiting": """def repair(fix, states, landed):
    return bool(fix and fix in states and states[fix] not in ('done', 'dropped') and fix not in landed)""",
        "target": """def repair(current, proposed):
    def target(p):
        return (p.get('endpoint') or '').rstrip('/'), p.get('model')
    return bool(proposed) and target(current) != target(proposed)""",
        "streak": """def repair(results):
    last = None
    streak = 0
    for row in results:
        if row != last:
            streak = (streak + 1 if last and row[1] == last[1] else 1) if row[1] else 0
        last = row
    return min(3, streak)""",
        "workers": """def repair(rows, live):
    return sorted({r['task'] for r in rows if 'task' in r and 'pid' in r and r.get('start') is not None
                   and r['start'] == live.get(str(r['pid']))})""",
        "proof": """def repair(events):
    verified, done = set(), set()
    for task, event in events:
        if event in ('edit', 'failed'):
            verified.discard(task)
            done.discard(task)
        if event == 'verified':
            verified.add(task)
        if event == 'done' and task in verified:
            done.add(task)
    return len(done)""",
    }

    @unittest.skipUnless(os.path.exists("/usr/bin/bwrap"), "requires local evaluator sandbox")
    def test_recovery_examples_and_independent_hidden_checks(self):
        import sampo_local_eval as m
        self.assertEqual(self.references.keys(), m.RECOVERY.keys())
        for key, case in m.RECOVERY.items():
            with self.subTest(key=key):
                red, green = m.RECOVERY_RED[key], m.RECOVERY_GREEN[key]
                self.assertNotEqual(red[0], green[0])
                self.assertEqual(len(case.checks), 6)
                self.assertIn(score(case, case.source), range(len(case.checks)))
                self.assertEqual(score(case._replace(checks=(red,)), case.source), 0)
                self.assertEqual(score(case._replace(checks=(green,)), case.source), 1)
                both = case._replace(checks=(red, green) + case.checks)
                self.assertEqual(score(both, self.references[key]), len(both.checks))
                plain = repro_prompt(key)
                extra = repro_prompt(key, preserve=True)
                self.assertEqual(extra.replace("Keep this passing: assert " + m._example(green) + "\n", ""), plain)
                self.assertNotIn(m._example(green), plain)
                for hidden in case.checks:
                    self.assertNotIn(hidden[0], (red[0], green[0]))
                    self.assertNotIn(m._example(hidden), extra)

    def test_recovery_protocol_rejects_old_modes_and_case_lists(self):
        import json
        import tempfile
        from pathlib import Path
        import sampo_local_eval as m
        old = Path(m.__file__).resolve().parents[1] / "docs" / "local-eval-plan.json"
        spec, _ = m.read_plan(old)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.json"
            spec["version"] = 2
            path.write_text(json.dumps(spec))
            with self.assertRaisesRegex(ValueError, "invalid prompt mode"):
                m.read_plan(path)
            spec["arms"][0]["mode"] = "preserve"
            path.write_text(json.dumps(spec))
            with self.assertRaisesRegex(ValueError, "pilot two"):
                m.read_plan(path)

    def test_registered_recovery_runs_change_only_the_passing_example(self):
        from pathlib import Path
        import sampo_local_eval as m
        for size in ("4b", "9b"):
            plan = Path(m.__file__).resolve().parents[1] / "docs" / f"local-recovery-{size}-plan.json"
            spec, digest = m.read_plan(plan)
            answers = []
            def grade(case, source):
                return 1 if case is EXERCISES["spend"] else len(case.checks)
            with mock.patch.object(m, "score", side_effect=grade), mock.patch.object(
                    m, "ask", return_value=("stub", 0.1, 11, 2, "stop")) as ask_model:
                m.compare(spec, digest, answers.append)
            self.assertEqual(answers[-1]["repairs"], [6, 6])
            self.assertEqual(ask_model.call_count, 14)
            for row, call in zip((r for r in answers if "case" in r), ask_model.call_args_list):
                self.assertEqual(call.args[1], f"qwen3.5:{size}")
                self.assertEqual("Keep this passing" in call.args[2], row["mode"] == "preserve" and not row["decoy"])
