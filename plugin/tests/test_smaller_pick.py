"""T-5219. Choose using measured speed and graded holdout outcomes together."""
# map-links: plugin/lib/sampo/smaller.py
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

import helpers  # noqa: F401
from sampo import models, smaller


def served(name, speed=50, status="served"):
    return dict(profile=name, model=name, status=status, source="ollama", generation_tps=speed, size=150)


def graded(name, n, hits, run="s8-001"):
    return dict(profile=name, run=run, answered=[f"h-{i}" for i in range(n)],
                closed=[f"h-{i}" for i in range(hits)], n=n, **{"pass": 100})


class Pick(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = SimpleNamespace(root=tmp.name, dir=tmp.name)
        self.dir = Path(tmp.name, "research", "models")

    def run_pick(self, measurements, grades):
        for row in measurements:
            smaller._append(self.p, "serve.jsonl", row)
        self.dir.parent.joinpath("gap.jsonl").write_text("".join(json.dumps(r) + "\n" for r in grades))
        return smaller.pick(self.p, floor=20)

    def test_rank_uses_outcomes_and_filters_before_choosing(self):
        report = self.run_pick([served("too-slow", 12), served("fast", 95), served("winner", 28),
                                served("new"), served("giant", status="cannot-serve")],
                               [graded("too-slow", 10, 10), graded("fast", 10, 2), graded("winner", 10, 8),
                                graded("giant", 10, 10)])
        self.assertEqual([r["profile"] for r in report["ranked"]], ["winner", "fast"])
        self.assertAlmostEqual(report["best"]["wilson"], models.wilson_lower(8, 10), places=5)
        self.assertIn("sampo exam run", report["unscored"]["new"])
        self.assertIn("--model new", report["unscored"]["new"])
        self.assertTrue(report["paired"])
        self.assertEqual(json.loads((self.dir / "serve-pick.json").read_text()), report)

    def test_unpaired_different_runs_are_named_and_ties_use_larger_sample(self):
        report = self.run_pick([served("a"), served("b")],
                               [graded("a", 2, 1, "s8-011"), graded("b", 8, 4, "s8-012")])
        self.assertEqual(report["best"]["profile"], "b")
        self.assertFalse(report["paired"])
        self.assertIn("unpaired", report["comparison"])
        for run in ("s8-011", "s8-012"):
            self.assertIn(run, report["comparison"])

    def test_disjoint_cohorts_are_unpaired_even_when_run_name_matches(self):
        report = self.run_pick([served("a"), served("b")], [graded("a", 3, 2), dict(graded("b", 1, 0), answered=["x"])])
        self.assertFalse(report["paired"])

    def test_newer_failure_does_not_leave_a_stale_winner_or_count_bad_rows(self):
        report = self.run_pick([served("duplicate"), served("bad"), served("ok"), served("ok", status="error"),
                                served("empty", speed=None), served("missing")],
                               [dict(graded("duplicate", 2, 1), answered=["x", "x"]),
                                graded("bad", 3, 4), graded("ok", 2, 2), graded("empty", 4, 3)])
        self.assertIsNone(report["best"])
        self.assertEqual(set(report["unscored"]), {"duplicate", "bad", "missing"})

    def test_eight_token_floor_and_common_scenarios_for_paired_sign_test(self):
        self.run_pick([served("a", 8), served("b", 9)], [graded("a", 6, 6), graded("b", 7, 0)])
        report = smaller.pick(self.p)
        self.assertEqual(report["best"]["profile"], "a")
        pair = report["pair"]
        self.assertEqual((pair["n"], pair["wins"], pair["losses"], pair["p"]), (6, 6, 0, .03125))
        self.assertIn("6 common", report["comparison"])

    def test_invalid_speed_floor_is_refused(self):
        for n in (-1, float("nan"), float("inf"), True):
            with self.subTest(n=n), self.assertRaises(ValueError):
                smaller.pick(self.p, floor=n)


class PickCommand(helpers.ForemanTestCase):
    def test_command_reports_the_winner_and_does_not_modify_local_defaults(self):
        self.fm("init")
        from sampo import core
        p = core.find_project(self.repo)
        Path(self.repo, "research").mkdir(exist_ok=True)
        smaller._append(p, "serve.jsonl", served("tested"))
        Path(p.root, "research/gap.jsonl").write_text(json.dumps(graded("tested", 7, 5)) + "\n")
        self.assertFalse(Path(p.root, "research/models").exists())
        self.assertTrue(Path(p.dir, "research/models/serve.jsonl").is_file())
        before = Path(p.root, "research/gap.jsonl").read_bytes()
        report = json.loads(self.fm("smaller", "pick", "--floor", "50", "--json").stdout)
        self.assertEqual(report["best"]["passed"], 5)
        self.assertEqual(Path(p.root, "research/gap.jsonl").read_bytes(), before)
        self.assertFalse(Path(p.root, "models.json").exists())
        self.assertEqual(self.fm("smaller", "pick", "--floor", "51", check=False).returncode, 1)
