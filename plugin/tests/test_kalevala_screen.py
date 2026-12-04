"""T-5333 (slice of T-4339, Depth): cheap screening first. halving keeps the top share at each cheaper rung and only the
promising few reach the full run, ties in a stable order; rates reads the measured cost of a graded pair per rung and marks
a rung with no rows as a default; project gives per level the Claude spend, local GPU hours and wall time, the Claude spend
falling level over level and the total under twice the level 1 budget."""
# map-links: plugin/lib/sampo/kalevala_screen.py
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import kalevala_levels as kl  # noqa: E402
from sampo import kalevala_screen as ks  # noqa: E402
from sampo import levelcache as lc  # noqa: E402


class Halving(unittest.TestCase):
    def test_top_keeps_the_best_share_and_at_least_one(self):
        scores = {"a": 1.0, "b": 3.0, "c": 2.0, "d": 0.0}
        self.assertEqual(ks.top(scores, 0.5), ["b", "c"])
        self.assertEqual(ks.top(scores, 0.01), ["b"], "a share that rounds to none still keeps the best")
        self.assertEqual(ks.top(scores, 1), ["b", "c", "a", "d"])

    def test_a_tie_keeps_the_order_the_candidates_came_in(self):
        scores = {"x": 2.0, "y": 2.0, "z": 2.0, "w": 1.0}
        self.assertEqual(ks.top(scores, 0.5), ["x", "y"])
        self.assertEqual(ks.top(dict(reversed(list(scores.items()))), 0.5), ["z", "y"])

    def test_an_unscored_or_nan_candidate_never_survives(self):
        scores = {"a": None, "b": float("nan"), "c": 1.0, "d": True, "e": "9"}
        self.assertEqual(ks.top(scores, 1), ["c"])

    def test_only_the_promising_few_reach_the_full_rung(self):
        cheap = {f"s{i}": float(i) for i in range(8)}
        full = {n: 1.0 for n in cheap}
        got = ks.halving([cheap, full], 0.25)
        self.assertEqual(got[0], ["s7", "s6"])
        self.assertEqual(got[1], ["s7"], "the full rung is graded only for the survivors and halves again")
        self.assertEqual(len(got), 2)

    def test_a_later_rung_ignores_names_the_cheap_rung_dropped(self):
        got = ks.halving([{"a": 1, "b": 2}, {"a": 99, "b": 1, "c": 100}], 0.5)
        self.assertEqual(got, [["b"], ["b"]])

    def test_bad_keep_or_rungs_are_refused(self):
        for keep in (0, -1, 1.5, True, float("nan"), "0.5"):
            with self.subTest(keep=keep), self.assertRaises(ValueError):
                ks.top({"a": 1}, keep)
        with self.assertRaises(ValueError):
            ks.halving([], 0.5)
        with self.assertRaises(ValueError):
            ks.halving([{"a": 1}, "no"], 0.5)


class Rates(unittest.TestCase):
    def test_a_rung_with_no_rows_is_the_default_and_says_so(self):
        got = ks.rates([])
        self.assertEqual(set(got), set(ks.RUNGS))
        for r in ks.RUNGS:
            self.assertTrue(got[r]["default"])
            self.assertEqual({k: got[r][k] for k in ("claude", "local", "wall")}, ks.DEFAULTS[r])

    def test_the_rate_is_the_total_per_graded_pair(self):
        rows = [{"rung": "screen", "pairs": 4, "claude": 0, "local": 80, "wall": 100},
                {"rung": "screen", "pairs": 4, "claude": 0, "local": 40, "wall": 60},
                {"rung": "full", "pairs": 2, "claude": 1.5, "local": 0, "wall": 600}]
        got = ks.rates(rows)
        self.assertEqual(got["screen"], {"claude": 0.0, "local": 15.0, "wall": 20.0, "pairs": 8, "default": False})
        self.assertEqual(got["full"], {"claude": 0.75, "local": 0.0, "wall": 300.0, "pairs": 2, "default": False})

    def test_a_cache_row_is_one_pair(self):
        got = ks.rates([{"rung": "full", "claude": 0.4, "local": 1, "wall": 10}, {"rung": "full", "claude": 0.6, "local": 3, "wall": 30}])
        self.assertEqual(got["full"]["pairs"], 2)
        self.assertAlmostEqual(got["full"]["claude"], 0.5)
        self.assertEqual(got["full"]["wall"], 20.0)

    def test_rows_that_are_not_measures_are_skipped_not_trusted(self):
        rows = [{"rung": "full", "pairs": 0, "claude": 5, "wall": 1}, {"rung": "nope", "pairs": 1, "claude": 5},
                {"rung": "full", "pairs": 1, "claude": float("inf")}, {"rung": "full", "pairs": 1, "claude": -3},
                {"rung": "full", "pairs": True, "claude": 1}, "junk", None, {"rung": "full", "pairs": 1, "claude": "7"}]
        got = ks.rates(rows)
        self.assertTrue(got["full"]["default"], "no usable row: the default stands")
        self.assertEqual(got["full"]["claude"], ks.DEFAULTS["full"]["claude"])


class Project(unittest.TestCase):
    def rows(self, depth, base=60.0, frac=0.5, rates=None):
        return ks.project(depth, base, frac, rates if rates is not None else ks.rates([]))

    def test_depth_four_gives_a_row_per_level_with_the_three_numbers(self):
        rows = self.rows(4)
        self.assertEqual([r["level"] for r in rows], [1, 2, 3, 4])
        for r in rows:
            self.assertEqual({"level", "claude", "local_hours", "wall", "pairs", "budget", "default"} - set(r), set())
            self.assertGreaterEqual(r["claude"], 0)
            self.assertGreaterEqual(r["local_hours"], 0)
            self.assertGreaterEqual(r["wall"], 0)

    def test_claude_spend_falls_level_over_level(self):
        rows = self.rows(4)
        spend = [r["claude"] for r in rows]
        self.assertTrue(all(a > b for a, b in zip(spend, spend[1:])), spend)

    def test_the_total_is_under_twice_the_level_one_budget_at_any_depth(self):
        for depth in (1, 2, 3, 4, 8, 16):
            for frac in (0.1, 0.5):
                rows = self.rows(depth, base=100.0, frac=frac)
                self.assertLess(sum(r["claude"] for r in rows), 2 * 100.0, (depth, frac))

    def test_a_level_never_spends_past_its_budget_share(self):
        for r in self.rows(4, base=7.0):
            self.assertLessEqual(r["claude"], r["budget"] + 1e-9)
            self.assertAlmostEqual(r["budget"], lc.budget(r["level"] - 1, 7.0, 0.5))

    def test_a_wall_time_never_passes_the_levels_cap(self):
        for r in self.rows(5, base=1e6, rates=ks.rates([{"rung": "full", "pairs": 1, "claude": 0.01, "local": 0, "wall": 99999}])):
            self.assertLessEqual(r["wall"], kl.cap(r["level"]))

    def test_the_local_stage_costs_gpu_hours_and_no_claude(self):
        rates = ks.rates([{"rung": "screen", "pairs": 1, "claude": 0, "local": 3600, "wall": 10},
                          {"rung": "full", "pairs": 1, "claude": 1.0, "local": 0, "wall": 10}])
        r = self.rows(1, base=100.0, rates=rates)[0]
        self.assertGreater(r["local_hours"], 0)
        self.assertAlmostEqual(r["local_hours"], r["pairs"]["screen"] * 1.0)
        self.assertAlmostEqual(r["claude"], r["pairs"]["full"] * 1.0)

    def test_the_marker_says_when_a_rate_is_a_default(self):
        self.assertTrue(all(r["default"] for r in self.rows(3)))
        measured = ks.rates([{"rung": "screen", "pairs": 1, "local": 1, "wall": 1}, {"rung": "full", "pairs": 1, "claude": 1, "wall": 1}])
        self.assertFalse(any(r["default"] for r in self.rows(3, rates=measured)))

    def test_bad_arguments_are_refused(self):
        for bad in ((0, 60, 0.5), (4, -1, 0.5), (4, 60, 0.9), (4, 60, 0), (True, 60, 0.5), (99, 60, 0.5), (4, float("nan"), 0.5)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ks.project(bad[0], bad[1], bad[2], ks.rates([]))
        self.assertFalse(math.isnan(sum(r["claude"] for r in self.rows(4, base=0.0))))


if __name__ == "__main__":
    unittest.main()
