import math
import unittest
from unittest.mock import patch

from helpers import ForemanTestCase
from sampo import intakebench as bench

m = bench.model


class Intake(unittest.TestCase):
    def test_abstention_preserves_rules_and_counts_majority_separately(self):
        with patch.object(bench, "split", return_value=([([], "FIX", "M")], [], [("T-2", "short", "FIX", "M")])), \
                patch.object(m, "train", return_value={}):
            measured = bench.measure([None, None])
        self.assertEqual(measured["joint"]["rules"], 0)
        self.assertEqual(measured["joint"]["assisted"], 0)
        self.assertEqual(measured["joint"]["majority_fallback"], 1)
        self.assertEqual(measured["joint"]["unconditional"], 0)

    def test_shared_features_ignore_tags_and_task_digits(self):
        self.assertEqual(m.words("FEATURE S: words #1234"), m.words("FIX: words #2029"))
        self.assertEqual(m.words(""), [])
        self.assertEqual(m.words("z"*600 + " carry"), m.words("z"*600))
        a = m.features(["jump", "rope"])
        self.assertNotEqual(a, m.features(["rope", "jump"]))
        self.assertTrue(all(0 <= i <= m.DIM for i, x in a))

    def test_grouped_holdout_never_uses_normalized_copies(self):
        rows = [("T-1", "FIX S: hello world #12", "FIX", "S"), ("T-2", "Hello world", "FEATURE", "M"),
                ("T-3", "another request", "FEATURE", "M"), ("T-4", "another request", "FIX", "S")]
        with patch.object(bench.louhi, "holdout", side_effect=lambda key: key == "T-1"):
            train, cal, test = bench.split(rows)
            self.assertEqual(test, rows[:1])
            self.assertEqual(sorted((len(train), len(cal))), [0, 2])
            self.assertEqual(bench.split(rows, newest=True)[2], rows[-1:])
            with self.assertRaises(ValueError):
                bench.split(rows+rows[:1])

    def test_no_support_and_invalid_threshold_do_not_force_an_answer(self):
        with self.assertRaises(ValueError):
            m.train([], [])
        rows = [([(1, 1.)], "FIX", "S")]*40
        self.assertEqual(m.train(rows, rows), {})
        self.assertEqual(m.predict({}, ""), {})
        with self.assertRaises(ValueError):
            m.predict({}, "help", math.nan)

    def test_two_heads_share_one_pass_and_abstain_without_lowering_the_bar(self):
        rows = [(m.features(m.words("broken widget")), "FIX", "S"),
                (m.features(m.words("build a ship")), "FEATURE", "L")]*24
        heads = m.train(rows, rows)
        with patch.object(m, "features", wraps=m.features) as make:
            preds = m.predict(heads, "broken widget")
            self.assertEqual(make.call_count, 1)
        self.assertEqual([preds[k]["choice"] for k in m.HEADS], ["FIX", "S"])
        self.assertIsNone(m.predict(heads, "broken widget", bar=1.)["type"]["choice"])
        self.assertEqual(m.predict(heads, "123"), {})
        self.assertAlmostEqual(sum(m.probabilities([1000., -1000.], 1.)), 1.)
        self.assertTrue(all(h["temp"] in m.TEMPERATURES for h in heads.values()))


class IntakeExam(ForemanTestCase):
    def test_cpu_exam_never_adopts_or_exports_raw_requests(self):
        import json
        from pathlib import Path
        self.fm("init")
        p = bench.c.find_project(self.repo)
        root = Path(p.dir) / "tasks"
        root.mkdir(exist_ok=True)
        for i in range(420):
            kind, size = ("FIX", "S") if i % 2 else ("FEATURE", "M")
            text = "broken widget" if i % 2 else "build new ship"
            word = chr(97+i//26) + chr(97+i % 26)
            (root / f"T-{i+1:04d}-example.md").write_text(
                f"---\nid: T-{i+1:04d}\nstatus: done\ntype: {kind}\ntier: {size}\n---\n"
                f"# sample\n\n## Raw request\n\n> {kind}: heldouttext {text} {word}\n")
        result = self.fm("exam", "models", "--cpu-intake", "--json").stdout
        self.assertNotIn("heldouttext", result)
        a, b = json.loads(result)["cpu_intake"]
        self.assertEqual(a["total"], 420)
        self.assertEqual(a["test"], b["test"])
        self.assertGreater(a["joint"]["assisted"], a["joint"]["rules"])
        self.assertFalse(Path(bench.c.bench_path(p)).exists())
        r = self.fm("exam", "models", "--cpu-intake", "--adopt", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("read-only", r.stderr + r.stdout)
