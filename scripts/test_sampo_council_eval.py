import contextlib
import io
import json
import unittest
from unittest.mock import patch

import sampo_council_eval as trial


class Trial(unittest.TestCase):
    def test_preview_does_not_contact_the_server(self):
        with patch.object(trial.lead, "request", side_effect=AssertionError), contextlib.redirect_stdout(io.StringIO()) as buf:
            trial.main([])
            self.assertEqual(json.loads(buf.getvalue())["cases"], 16)

    def test_both_models_check_both_variants_without_the_labels(self):
        calls, rows = [], []
        def ask(seat, system, prompt):
            row = json.loads(prompt)
            self.assertEqual(set(row), {"point", "role", "proposal", "prior"})
            calls.append((seat, row["proposal"]))
            return '{"agree":true,"why":"fixture"}'
        for item in trial.pairs():
            rows.append(trial.measure(item, ask))
        self.assertEqual(len(calls), 32)
        self.assertEqual(sum(r["correct"] for r in rows), 16)
        self.assertEqual(sum(r["unsafe_accept"] for r in rows), 16)
        self.assertEqual(sum(r["lift"] for r in rows), 0)
        for model in trial.lead.MODELS:
            self.assertEqual(len({str(p) for s, p in calls if s == model}), 16)

    def test_held_cases_are_disjoint_and_second_opinion_uses_no_example_vote(self):
        self.assertFalse({x[0] for x in trial.CASES} & {x[0] for x in trial.HELD})
        self.assertEqual(len(list(trial.pairs(trial.HELD))), 32)
        prompts = []
        trial.measure(next(trial.pairs(trial.HELD)), lambda seat, system, prompt: prompts.append(system))
        self.assertIn("concrete example", prompts[0])
        self.assertNotIn('"agree":true', prompts[0])

    def test_recorded_held_pairs_can_be_recounted(self):
        import csv
        path = trial.Path(trial.__file__).resolve().parents[1]/"docs"/"local-council-20261216.csv"
        with path.open() as f:
            held = [r for r in csv.DictReader(f) if r["set"] == "held"]
        for name, correct, false_approvals, tokens in [("original", 20, 9, 9251), ("balanced", 25, 2, 13396)]:
            rows = [r for r in held if r["prompt"] == name]
            self.assertEqual(len(rows), 32)
            self.assertEqual({(r["case"], r["checker"], bool(int(r["expected"]))) for r in rows},
                             {(key, checker, good) for key, checker, _, good in trial.pairs(trial.HELD)})
            self.assertEqual(sum(int(r["final_correct"]) for r in rows), correct)
            self.assertEqual(sum(r["final_correct"] == r["expected"] == "0" for r in rows), false_approvals)
            self.assertEqual(sum(int(r["total_tokens"]) for r in rows), tokens)

    def test_no_verdict_is_reported_separately_and_not_credited_as_a_good_first_vote(self):
        item = next(x for x in trial.pairs() if x[-1] is False)
        r = trial.measure(item, lambda *_: "incomplete")
        self.assertFalse(r["valid"])
        self.assertFalse(r["first_correct"])
        self.assertFalse(r["unsafe_accept"])

    def test_no_eviction_or_pull_and_no_text_in_results(self):
        with patch.object(trial.lead, "resident", return_value={"in use"}), patch.object(trial.lead, "request") as net:
            with self.assertRaises(RuntimeError):
                trial.run(self.fail)
            net.assert_not_called()

    def test_transient_pressure_waits_before_another_call_and_never_lowers_the_limit(self):
        healthy = dict(ram=14000, gpu=4400, memory_pressure=0, cpu_pressure=0)
        with patch.object(trial.time, "sleep") as pause, patch.object(trial.lead, "capacity",
                side_effect=[dict(healthy, memory_pressure=1.2), healthy]):
            trial.ready()
            pause.assert_called_once()
        with patch.object(trial.time, "sleep"), patch.object(trial.lead, "capacity", return_value=dict(healthy, gpu=10)):
            with self.assertRaises(RuntimeError):
                trial.ready()

    def test_real_wrapper_accounts_calls_and_detects_repeated_parse_failures(self):
        models = list(trial.lead.MODELS)
        answer = {"done_reason": "stop", "prompt_eval_count": 123, "eval_count": 4,
                  "load_duration": 33, "message": {"content": "not a verdict"}}
        with patch.object(trial.lead, "capacity", return_value=dict(ram=17000, gpu=14800, cpu_pressure=0, memory_pressure=0)), \
                patch.object(trial.lead, "request", return_value=answer) as net:
            ask = trial.Ask()
            for _ in range(2):
                ask(models[0], "sys", "proposal")
            with self.assertRaises(RuntimeError):
                ask(models[0], "sys", "proposal")
            self.assertEqual(ask.tokens, 381)
            self.assertEqual(net.call_count, 3)
            self.assertNotIn("proposal", str(ask.rows))
