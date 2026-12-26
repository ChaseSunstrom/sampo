"""Shadow triage scores each lead with one load, without increasing the model queue."""
# map-links: plugin/lib/sampo/find.py, plugin/lib/sampo/models.py, plugin/lib/sampo/steward_head.py
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, find, models, steward_exam as exam, steward_head as head


class Triage(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.rows = [(("orphan untested" if i % 2 else "duplicate parser error"),
                      ("noise" if i % 2 else "real"), f"2026-11-{i + 1:02d}", self.p.slug) for i in range(20)]
        self.classes = head.HEADS["lead-triage"]
        head.save(self.p, "lead-triage", head.train(self.rows, self.classes))

    def shadow(self):
        return [json.loads(line) for line in Path(self.p.dir, models.SHADOW).read_text().splitlines()]

    def test_same_finder_different_outcomes_beat_the_one_precision_rule(self):
        p = self.p
        for i, (text, label, stamp, _) in enumerate(self.rows, 1):
            tid = f"T-{i:04}"
            b = c.Brief.new(tid, text, "FIX", "S", status="done" if label == "real" else "dropped")
            b.meta.update(finder="same", updated=stamp)
            c.save_brief(p, b, touch=False)
        from sampo import outcomes
        with mock.patch.object(outcomes, "outcomes", return_value={}):
            rows = head.rows(p, "lead-triage")
            prec = find.precision(p)
        self.assertEqual(len(rows), 20)
        rule = "noise" if prec["same"] < find.FLOOR else "real"
        result = head.evaluate(rows, self.classes, rule=rule, bar=.8)
        self.assertEqual(result["test"], 4)
        self.assertGreater(result["model"], result["rule"])

    def test_find_rank_keeps_the_rules_order_and_records_both_answers(self):
        root = Path(self.tmp, "source")
        root.mkdir()
        (root / "app.py").write_text("def orphan(x):\n    return x\n")
        (root / "test_app.py").write_text("def test_example():\n    assert True\n")
        result = self.fm("find", str(root), "--rank", "--json", check=False)
        self.assertEqual(result.returncode, 1, result.stderr)
        lead, = json.loads(result.stdout)["findings"]
        self.assertNotIn("held", lead)
        self.assertEqual(lead["steward"]["choice"], "noise")
        row, = self.shadow()
        self.assertEqual((row["path"], row["steward"]), ("real", lead["steward"]))
        self.assertEqual(set(row["steward"]), {"choice", "p", "ms"})

    def test_one_load_for_many_rows_and_the_same_bounded_shadow_queue(self):
        found = [dict(kind="untested", symbol="orphan", file="app.py", line=n, says="test") for n in range(45)]
        with mock.patch.object(head, "load", wraps=head.load) as read:
            find._triage(self.p, found)
            read.assert_called_once()
        self.assertEqual([f["steward"]["choice"] for f in found], ["noise"] * 45)
        self.assertEqual(len(self.shadow()), 20)

    def test_a_live_steward_holds_its_noise_leads_last_and_none_is_dropped(self):  # T-5122
        found = [dict(kind="untested", symbol="orphan", file="app.py", line=n, says="test") for n in (1, 2, 3)]
        calls = {":1 ": {"choice": "real", "p": .5, "ms": 1}, ":2 ": {"choice": "noise", "p": .95, "ms": 1},
                 ":3 ": {"choice": "noise", "p": .5, "ms": 1}}  # the last is noise under the bar: not held
        guess = lambda model, text: next(v for k, v in calls.items() if k in text)  # noqa: E731
        with mock.patch.object(head, "guess", side_effect=guess), mock.patch.object(models, "live", return_value=True):
            with mock.patch.object(exam, "beats_rule", return_value=False):  # T-4315: a decision alone is no win
                find._triage(self.p, found)
            self.assertFalse(any(f.get("held") for f in found))
            Path(self.p.dir, "shadow.jsonl").unlink()
            with mock.patch.object(exam, "beats_rule", return_value=True):
                find._triage(self.p, found)
        self.assertEqual([f["line"] for f in found], [1, 3, 2])  # the held lead goes last, nothing is dropped
        self.assertEqual([f.get("held") for f in found], [None, None, "steward noise"])
        self.assertEqual(len(self.shadow()), 3)  # the shadow rows are written as before, with the held lead as noise

    def test_the_exam_scores_the_head_against_the_finders_own_precision(self):  # T-4315
        # one finder is always wrong and muted by the rule, the other files real leads and duplicates the head can tell apart
        for i in range(120):
            text, fd, real = (("orphan untested", "loud", False) if i % 3 == 0 else ("parser error", "keen", True) if i % 3 == 1
                              else ("duplicate legend", "keen", False))
            tid = c.next_id(self.p)
            b = c.Brief.new(tid, f"{text} {i}", "FIX", "S", status="done" if real else "dropped")
            at = f"2026-11-{i // 5 + 1:02d}T{i % 5 + 1:02d}:00:00Z"
            b.meta.update(finder=fd, updated=at, created=at)
            c.save_brief(self.p, b, touch=False)
        from sampo import outcomes
        with mock.patch.object(outcomes, "outcomes", return_value={}):
            row = exam.examine(self.p)["heads"]["lead-triage"]
        self.assertEqual((row["baseline"], row["test"]), ("finder precision", 24))
        self.assertAlmostEqual(row["rule"], 2 / 3)  # the muted finder's third is right, the duplicates pass for real
        self.assertEqual(row["heldout"], 1)
        self.assertTrue(exam.beats_rule(self.p, "lead-triage"))

        def says(**change):
            with mock.patch.object(exam, "recent", return_value={"data": {"heads": {"lead-triage": dict(row, **change)}}}):
                return exam.beats_rule(self.p, "lead-triage")
        self.assertTrue(says())
        for change in ({"baseline": "training majority"}, {"test": exam.MIN_TEST - 1}, {"answered": 0}, {"heldout": row["rule"]},
                       {"heldout": None}, {"rule": True}):
            with self.subTest(change=change):
                self.assertFalse(says(**change))
        with mock.patch.object(exam, "recent", return_value={}):
            self.assertFalse(exam.beats_rule(self.p, "lead-triage"))

    def test_without_a_live_steward_order_and_holds_are_unchanged(self):  # T-5122
        found = [dict(kind="untested", symbol="orphan", file="app.py", line=n, says="test") for n in (1, 2)]
        guess = lambda model, text: {"choice": "noise", "p": .95, "ms": 1}  # noqa: E731
        with mock.patch.object(head, "guess", side_effect=guess), mock.patch.object(models, "live", return_value=False):
            find._triage(self.p, found)
        self.assertEqual([f["line"] for f in found], [1, 2])
        self.assertFalse(any(f.get("held") for f in found))

    def test_unreadable_weights_do_not_cost_the_rule_its_row(self):
        with mock.patch.object(head, "load", side_effect=OSError):
            models.shadow(self.p, "dedupe", "parser", "different")
        row, = self.shadow()
        self.assertEqual((row["path"], row["steward"]), ("different", None))
