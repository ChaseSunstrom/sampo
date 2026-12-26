import unittest
from unittest.mock import patch

import sampo_feedback_eval as trial
import test_sampo_local_eval as helpers


class Feedback(unittest.TestCase):
    def test_probes_are_separate_and_correctly_graded(self):
        for key in trial.EXTRA:
            case = trial.local.RECOVERY[key]
            with self.subTest(key=key):
                inputs = [args for args, expected in case.checks]
                for args, expected in trial.public(key):
                    self.assertNotIn(args, inputs)
                passing = set(range(len(trial.public(key))))
                ref = helpers.RecoveryComparison.references[key]
                self.assertEqual(trial.check(key, ref), passing)
                green = trial.check(key, case.source)
                self.assertNotIn(0, green)
                text = trial.feedback(key, case.source, green)
                self.assertIn(trial.local._example(trial.public(key)[0]), text)
                for example in case.checks:
                    self.assertNotIn(trial.local._example(example), text)

    def test_public_checks_run_in_one_batch_with_the_same_grades(self):
        import subprocess
        for key in trial.EXTRA:
            case = trial.local.RECOVERY[key]
            expected = {i for i, probe in enumerate(trial.public(key))
                        if trial.local.score(case._replace(checks=(probe,)), case.source) == 1}
            with patch.object(subprocess, "run", wraps=subprocess.run) as runner:
                self.assertEqual(trial.check(key, case.source), expected)
                self.assertEqual(runner.call_count, 1)
        with self.assertRaisesRegex(RuntimeError, "syntax"):
            trial.check("proof", "def repair(")

    def test_one_pass_contract_has_only_public_examples_and_no_retry(self):
        model = next(iter(trial.lead.MODELS))
        plan = trial.preview(model, contract=True)
        self.assertNotEqual(plan["digest"], trial.preview(model)["digest"])
        self.assertEqual(plan["max_calls"], 5)
        self.assertEqual(plan["retries"], 0)
        tags = dict(models=[dict(name=model, digest=trial.lead.MODELS[model])])
        rows = []
        controls = [trial.local.CONTROL.source] + [trial.local.RECOVERY[name].source for name in trial.EXTRA]
        with patch.object(trial.lead, "capacity", return_value=dict(ram=20000, gpu=16000, cpu_pressure=0, memory_pressure=0)), \
                patch.object(trial.lead, "resident", side_effect=[set(), set()] + [{model}]*9), \
                patch.object(trial.lead, "request", return_value=tags), \
                patch.object(trial.local, "ask", side_effect=[(s, 1, 12, 4, "stop") for s in controls]) as ask:
            trial.run(model, rows.append, contract=True)
        self.assertEqual(ask.call_count, 5)
        for call, name in zip(ask.call_args_list[1:], trial.EXTRA):
            case, prompt = trial.local.RECOVERY[name], call.args[2]
            self.assertIn(case.source.splitlines()[0], prompt)
            self.assertNotIn(case.source, prompt)
            for example in trial.public(name):
                self.assertIn(trial.local._example(example), prompt)
            for hidden in case.checks:
                self.assertNotIn(trial.local._example(hidden), prompt)
        self.assertEqual(rows[-1], dict(complete=True, tokens=80))

    def test_one_retry_only_and_no_hidden_selection_or_public_regression(self):
        model = next(iter(trial.lead.MODELS))
        tags = dict(models=[dict(name=model, digest=trial.lead.MODELS[model])])
        rows = []
        # First retry adds a public pass but loses an old one. Second passes all public
        # probes despite scoring worse on hidden checks. Last two need no second turn.
        full = set(range(5))
        outcomes = [{1}, {0, 2}, {0}, full, full, full]
        with patch.object(trial.lead, "capacity", return_value=dict(ram=20000, gpu=16000, cpu_pressure=0, memory_pressure=0)), \
                patch.object(trial.lead, "resident", side_effect=[set(), set()] + [{model}]*13), \
                patch.object(trial.lead, "request", return_value=tags), \
                patch.object(trial.local, "ask", return_value=("draft", 1, 12, 4, "stop")) as ask, \
                patch.object(trial, "check", side_effect=outcomes), \
                patch.object(trial.local, "score", side_effect=[len(trial.local.CONTROL.checks)]*2 + [2, 6, 5, 4, 6, 6]):
            trial.run(model, rows.append)
        self.assertEqual(ask.call_count, 7)
        self.assertEqual([r["after"] for r in rows if "after" in r], [2, 4, 6, 6])
        self.assertEqual(rows[-1], dict(complete=True, tokens=112))

    def test_stopped_submissions_leave_usage_without_generated_text(self):
        model = next(iter(trial.lead.MODELS))
        tags = dict(models=[dict(name=model, digest=trial.lead.MODELS[model])])
        for output, reason, error in ((4, "length", "truncated"), (4, "stop", "syntax"),
                                      (None, "untrusted", "invalid usage")):
            rows = []
            with self.subTest(error=error), patch.object(trial.lead, "capacity", return_value=dict(
                    ram=20000, gpu=16000, cpu_pressure=0, memory_pressure=0)), \
                    patch.object(trial.lead, "resident", side_effect=[set(), set()] + [{model}]*3), \
                    patch.object(trial.lead, "request", return_value=tags), \
                    patch.object(trial.local, "ask", side_effect=[
                        (trial.local.CONTROL.source, 1, 13, 4, "stop"),
                        ("def repair( # untrusted", 1, 12, output, reason)]) as ask:
                with self.assertRaisesRegex(RuntimeError, error):
                    trial.run(model, rows.append)
                self.assertEqual(ask.call_count, 2)
                receipts = [r for r in rows if "call" in r]
                self.assertEqual([r["call"] for r in receipts], [1, 2])
                self.assertEqual(receipts[-1]["stage"], "draft")
                self.assertEqual(receipts[-1]["case"], "target")
                self.assertEqual(receipts[-1]["tokens"], 29 + (output or 0))
                self.assertEqual(receipts[-1]["usage_complete"], output is not None)
                self.assertNotIn("untrusted", str(rows))

    def test_preview_and_busy_host_never_call_model(self):
        model = next(iter(trial.lead.MODELS))
        with patch.object(trial.local, "ask") as ask, patch.object(trial.lead, "resident", return_value={model}):
            self.assertEqual(trial.preview(model)["max_calls"], 9)
            with self.assertRaisesRegex(RuntimeError, "busy"):
                trial.run(model, lambda item: None)
            ask.assert_not_called()
