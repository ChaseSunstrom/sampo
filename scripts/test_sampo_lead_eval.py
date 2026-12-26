import contextlib
import io
import json
from unittest import TestCase, mock

import sampo_lead_eval as bench


GOOD = dict(ram=18000, gpu=12900, cpu_pressure=1, memory_pressure=0)


class LeadTrial(TestCase):
    def test_preview_and_mismatched_digest_never_acquire_resources(self):
        with mock.patch.object(bench, "run") as trial, contextlib.redirect_stdout(io.StringIO()) as buf:
            bench.main([])
            self.assertEqual(json.loads(buf.getvalue())["preview"]["max_calls"], 50)
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                bench.main(["--execute", "no"])
            trial.assert_not_called()

    def test_capacity_guard_reserves_the_display_and_spare_memory(self):
        bench.admit(GOOD, sum(bench.NEEDED))
        for override in (dict(ram=8191), dict(gpu=11599), dict(memory_pressure=1.1), dict(cpu_pressure=26)):
            with self.assertRaises(RuntimeError):
                bench.admit({**GOOD, **override}, sum(bench.NEEDED))

    def test_evaluation_never_uses_a_busy_or_unrecognized_model(self):
        with mock.patch.object(bench, "resident", return_value={"another"}), mock.patch.object(bench, "infer") as ask:
            with self.assertRaises(RuntimeError):
                bench.run(None)
            ask.assert_not_called()
        with mock.patch.object(bench, "request", return_value=dict(models=[])), mock.patch.object(bench, "infer") as ask:
            with self.assertRaises(RuntimeError):
                bench.run(None)
            ask.assert_not_called()

    def test_only_registered_actions_with_positive_usage_count_and_no_raw_reply_in_the_log(self):
        valid = dict(done_reason="stop", prompt_eval_count=15, eval_count=5, load_duration=1)
        name = next(iter(bench.MODELS))
        for text in ('{}', '{"action":"launch","other":"anything"}', '{"action":"unknown"}'):
            with mock.patch.object(bench, "request", return_value=dict(valid, message={"content":text})):
                with self.assertRaises(RuntimeError):
                    bench.infer(name, bench.CONTROL)
        with mock.patch.object(bench, "request", return_value=dict(valid, message={"content":'{"action":"wait"}'})):
            row = bench.infer(name, bench.CONTROL)
            self.assertTrue(row["correct"])
            self.assertNotIn("message", row)

    def trial(self, fail=False, single=None):
        self.rows, loaded = [], set()
        def ask(name, case):
            loaded.add(name)
            return dict(model=name, case=case[0], prompt=2, output=2, correct=not fail)
        tags = [dict(name=n, digest=d) for n,d in bench.MODELS.items()]
        with mock.patch.object(bench, "resident", side_effect=lambda: loaded.copy()), \
                mock.patch.object(bench, "capacity", return_value=GOOD), \
                mock.patch.object(bench, "request", return_value=dict(models=tags)), \
                mock.patch.object(bench, "infer", side_effect=ask):
            bench.run(self.rows.append, single)

    def test_single_resident_comparison_pairs_distinct_cases_with_no_extra_load(self):
        for model in bench.MODELS:
            self.assertNotEqual(bench.plan(model)["digest"], bench.plan()["digest"])
            self.assertEqual(bench.plan(model)["max_calls"], 25)
            self.trial(single=model)
            self.assertEqual(self.rows[-1], dict(complete=True, tokens=100))
            for phase in ("serial", "parallel"):
                rows = [r for r in self.rows if r.get("phase") == phase]
                self.assertEqual(len(rows), 6)
                self.assertEqual({(r["model"], r["case"]) for p in rows for r in p["results"]},
                                 {(model, c[0]) for c in bench.CASES})

    def test_every_case_is_paired_and_control_failure_aborts(self):
        with self.assertRaises(RuntimeError):
            self.trial(True)
        self.assertEqual(len(self.rows), 1)
        self.trial()
        self.assertEqual(self.rows[-1], dict(complete=True, tokens=200))
        for mode in ("parallel", "serial"):
            rows = [r for r in self.rows if r.get("phase") == mode]
            self.assertEqual(len(rows), len(bench.CASES))
            self.assertEqual({(r["model"], r["case"]) for p in rows for r in p["results"]},
                             {(m, c[0]) for m in bench.MODELS for c in bench.CASES})
        self.assertEqual([r["phase"] for r in self.rows[2:6]], ["serial", "parallel", "parallel", "serial"])
