"""Offline Steward exams use actual held-out outcomes and leave all decisions and weights alone."""
# map-links: plugin/lib/sampo/steward_exam.py, plugin/lib/sampo/steward_head.py, plugin/lib/sampo/cli.py
import json
import os
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, models, steward_base, steward_exam as exam, steward_head as head


class Exam(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def plant(self, p, month=1):
        task_dir = Path(p.dir, "tasks")
        task_dir.mkdir(exist_ok=True, parents=True)
        with Path(p.dir, "ledger.jsonl").open("a") as f:
            for i in range(1, 21):
                tid = f"T-{i:04d}"
                typ, text = ("FIX", "repair the broken parser") if i % 2 else ("FEATURE", "add export option")
                b = c.Brief.new(tid, text, typ, "S", status="done")
                (task_dir / (tid + ".md")).write_text(b.render())
                f.write(json.dumps(dict(event="task_done", task=tid, ts=f"2026-{month:02d}-{i:02d}T10:00:00Z",
                                        data=dict(type=typ, changed=1))) + "\n")

    def test_local_time_split_logs_counts_and_timings_without_training_or_adopting(self):
        self.plant(self.p)
        data = json.loads(self.fm("steward", "exam", "--json").stdout)
        self.assertEqual(set(data["heads"]), set(head.HEADS))
        score = data["heads"]["intake-type"]
        self.assertEqual((score["train"], score["test"], score["answered"]), (16, 4, 4))
        self.assertEqual((score["heldout"], score["rule"]), (1, .5))
        self.assertGreaterEqual(score["p50_ms"], 0)
        self.assertNotIn("loo", score)
        self.assertIsNone(data["heads"]["dedupe"]["heldout"])
        self.assertNotIn("parser", json.dumps(data))
        self.assertEqual(c.ledger_events(self.p, ["steward_exam"])[-1]["data"], data)
        self.assertIsNone(head.load(self.p, "intake-type"))
        self.assertFalse(models.live(self.p, "steward-intake-type"))

    def test_the_dedupe_head_is_scored_against_the_title_rule_on_kept_captures(self):  # T-4315
        rows, facts = [], {}
        for n in range(1, 21):
            kept = n % 2
            a, b = ("guard misses evasions in remote family", "guard misses evasions in shell family") if kept else \
                ("parser drops the last line", "last line lost by parser at the end")
            text = f"{a} {n} || {b} {n}"
            rows.append((text, "different" if kept else "same", f"2026-11-{n:02}T11:00:00Z", "here"))
            facts[text] = (a, b)
        score = exam._score("dedupe", rows, facts)
        self.assertEqual((score["baseline"], score["test"], score["heldout"]), ("title rule", 4, 1))
        self.assertEqual(score["rule"], 0, "the rule said same to each kept pair and nothing to the reworded one")

    def test_a_capture_kept_against_the_rule_is_a_different_pair(self):  # T-4315
        from sampo import steward_labels as labels
        c.append_line(os.path.join(self.p.dir, "shadow.jsonl"), "".join(json.dumps(r) + "\n" for r in (
            {"use": "dedupe", "path": "different", "at": "2026-11-17T02:18:24Z", "input": "fix the door || fix the doors"},
            {"use": "dedupe", "path": "same", "at": "2026-11-18T02:18:24Z", "input": "a || b"},
            {"use": "lead-triage", "path": "different", "at": "2026-11-18T02:18:24Z", "input": "a || b"})).rstrip("\n"))
        self.assertEqual(labels.rows(self.p, "dedupe"),
                         [("fix the door || fix the doors", "different", "2026-11-17T02:18:24Z", self.p.slug)])

    def test_one_outcome_cannot_earn_a_perfect_majority_score(self):
        rows = [("parser || parser", "same", f"2026-11-{n:02}T11:00:00Z", "here") for n in range(1, 21)]
        score = exam._score("dedupe", rows)
        self.assertEqual((score["rows"], score["test"]), (20, 4))
        self.assertIsNotNone(score["p50_ms"])
        self.assertGreater(score["answered"], 0)
        self.assertIsNone(score["heldout"])
        self.assertIn("one label", score["reason"])
        self.assertIsNone(score["rule"])

    def test_a_one_label_training_prefix_is_not_fixed_by_later_examples(self):
        rows = [("parser || parser", "same", f"2026-11-{n:02}T11:00:00Z", "here") for n in range(1, 21)]
        rows[-1] = ("parser || chart", "different", rows[-1][2], "here")
        self.assertIsNone(exam._score("dedupe", rows)["heldout"])
        rows[0] = ("parser || chart", "different", rows[0][2], "here")
        self.assertIsNotNone(exam._score("dedupe", rows)["heldout"])

    def test_tied_times_never_leak_the_holdout_into_training(self):
        rows = [("parser", "FIX", "2026-11-01T12:30:00Z", "here")] * 20
        result = exam._score("intake-type", rows)
        self.assertEqual(result["test"], 0)
        self.assertIsNone(result["heldout"])

    def test_explicit_shared_uses_kept_fixture_histories_and_never_writes_to_them(self):
        projects = []
        for month in range(1, 4):
            p = c._project(f"fixture{month}", str(Path(self.tmp, f"project{month}")))
            self.plant(p, month)
            projects.append((p, p.root))
        def state():
            return {path: path.stat().st_mtime_ns for p, _ in projects for path in Path(p.dir).rglob("*")}
        before = state()
        with mock.patch.object(steward_base, "kept", return_value=projects) as kept:
            data = exam.examine(self.p, shared=True)
        kept.assert_called_once()
        self.assertEqual(before, state())
        report = data["heads"]["intake-type"]
        self.assertEqual(report["loo"]["projects"], 3)
        self.assertEqual(report["loo"]["baseline"], "path")
        self.assertEqual(report["cold"], dict(test=40, model=1, rule=.5))
        self.assertNotIn("fixture1", json.dumps(data))
        self.assertNotIn("parser", Path(c.bench_path(self.p)).read_text())
        self.assertFalse(models.live(self.p, "steward-intake-type"))

    def test_adopt_writes_a_live_row_only_for_the_head_that_wins(self):  # T-6684: one planted winner, one loser
        from unittest import mock
        data = dict(run="m20261216-123456789", heads={name: {} for name in exam.INTAKE})

        def approve(p, name, model, decision, d):
            return name == "intake-type" and decision == f"model-live: steward-{name}: exam {d['run']}"
        c.log_event(self.p, "steward_exam", data=data)  # as examine() records it: the run a live row cites (T-13961)
        with mock.patch.object(head, "load", return_value={"m": 1}), mock.patch.object(exam, "approved", side_effect=approve):
            self.assertEqual(exam.adopt(self.p, data), ["intake-type"])
        self.assertTrue(models.live(self.p, "steward-intake-type"))
        self.assertFalse(models.live(self.p, "steward-intake-tier"))
        self.assertEqual([text for _, text in models.live_decisions(self.p)],
                         ["model-live: steward-intake-type: exam m20261216-123456789"])

    def test_a_steward_row_in_a_loo_run_is_scored_but_never_adopted_by_louhi(self):  # T-4109
        from unittest import mock
        from sampo import louhi
        run = "m20261216-123456789"
        row = dict(arm="loo", run=run, backend="steward", use="intake-type", project="pooled", projects=3, adopt=True,
                   delta=.2, delta_lb=.2, thr=.8, baseline="path", intake=louhi.INTAKE_INPUT)
        with mock.patch.object(louhi, "_run_rows", side_effect=lambda p, r, order: [row]):
            self.assertEqual(louhi.adopt_models(self.p, run), {})
        self.assertFalse(models.live(self.p, "intake-type"))

    def test_adopt_needs_the_shared_exam(self):
        from types import SimpleNamespace
        from sampo import cli
        with self.assertRaises(cli.UsageError):
            exam.cmd_steward(SimpleNamespace(adopt=True, shared=False))
