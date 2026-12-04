"""Levels (T-5041, slice of T-4339): one generic level type that selects among the setups below it, behind a signal
floor. A unit is a setup id with its per-scenario graded results (None = still open, never counted); a level picks
the best setup by mean closed score, or says 'not enough signal' under the floor. stack(rungs) is depth N: the same
Level nested N times in one loop, no per-depth code. All pure: placeholders only, no paths, hosts or clock."""
# map-links: plugin/lib/sampo/levels.py
import unittest

import helpers  # noqa: F401  puts plugin/lib on sys.path
from sampo import levels as lv


def unit(name, **scores):
    return lv.Unit(name, scores)


class Select(unittest.TestCase):
    def test_best_by_mean_of_closed_scenarios(self):
        a = unit("setup_a", s1=1.0, s2=0.0)  # mean 0.5
        b = unit("setup_b", s1=0.6, s2=0.6)  # mean 0.6
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 2), "setup_b")

    def test_open_scenarios_do_not_count_toward_the_mean_or_the_floor(self):
        a = unit("a", s1=1.0, s2=1.0, s3=None)  # open: mean 1.0 over 2 closed
        b = unit("b", s1=0.5, s2=0.5, s3=None)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 2), "a")
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 3), lv.NOT_ENOUGH_SIGNAL)

    def test_below_floor_is_not_enough_signal(self):
        a = unit("a", s1=0.1, s2=0.1)
        b = unit("b", s1=0.9, s2=0.9)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 3), lv.NOT_ENOUGH_SIGNAL)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 2), "b")
        self.assertEqual(lv.NOT_ENOUGH_SIGNAL, "not enough signal")

    def test_floor_is_inclusive(self):
        a = unit("a", s1=1.0, s2=1.0, s3=1.0)
        b = unit("b", s1=0.0, s2=0.0, s3=0.0)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 3), "a")
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 4), lv.NOT_ENOUGH_SIGNAL)

    def test_one_unit_over_the_floor_is_chosen_over_the_thin_ones(self):
        # only a clears the floor of 3: the verdict is for when no setup does, not for when one does
        a = unit("a", s1=1.0, s2=1.0, s3=1.0)
        b = unit("b", s1=0.0)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 3), "a")
        self.assertEqual(lv.select(lv.Level(1, (unit("c", s1=1.0),)), 3), lv.NOT_ENOUGH_SIGNAL)

    def test_under_floor_unit_never_wins_even_with_the_best_score(self):
        a = unit("a", s1=0.5, s2=0.5, s3=0.5)
        b = unit("b", s1=0.4, s2=0.4, s3=0.4)
        thin = unit("thin", s1=1.0)
        self.assertEqual(lv.select(lv.Level(1, (a, b, thin)), 3), "a")

    def test_exact_tie_for_best_is_not_enough_signal(self):
        a = unit("a", s1=0.5, s2=0.5, s3=0.5)
        b = unit("b", s1=0.5, s2=0.5, s3=0.5)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 3), lv.NOT_ENOUGH_SIGNAL)

    def test_same_code_at_every_depth_of_a_single_level(self):
        for k in (1, 2, 5, 9):
            lv_k = lv.Level(k, (unit("x", s1=0.1, s2=0.1), unit("y", s1=0.2, s2=0.2)))
            self.assertEqual(lv.select(lv_k, 2), "y")

    def test_empty_level_and_bad_floor(self):
        self.assertEqual(lv.select(lv.Level(1, ()), 3), lv.NOT_ENOUGH_SIGNAL)
        a = unit("a", s1=1.0, s2=1.0)
        b = unit("b", s1=0.0, s2=0.0)
        for bad in (0, -1, True, 1.5, "3"):
            with self.assertRaises(ValueError):
                lv.select(lv.Level(1, (a, b)), bad)


class Units(unittest.TestCase):
    def test_a_unit_cannot_be_named_like_the_verdict_or_blank(self):
        for bad in (lv.NOT_ENOUGH_SIGNAL, "", 3):
            with self.assertRaises(ValueError):
                lv.Unit(bad, {"s1": 1.0})

    def test_scores_must_be_finite_numbers_or_open(self):
        for bad in (float("nan"), float("inf"), True, "0.5", [0.5], 10 ** 400):
            with self.assertRaises(ValueError):
                lv.Unit("a", {"s1": bad})
        self.assertIsNone(lv.Unit("a", {"s1": None}).scenarios[0][1])

    def test_scenarios_must_be_a_mapping_of_named_results(self):
        with self.assertRaises(ValueError):
            lv.Unit("a", [("s1", 1.0)])
        with self.assertRaises(ValueError):
            lv.Unit("a", {"": 1.0})

    def test_huge_finite_scores_do_not_overflow_the_mean(self):
        a = unit("a", s1=1e308, s2=1e308)
        b = unit("b", s1=1.0, s2=1.0)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 2), "a")

    def test_three_near_max_scores_do_not_overflow_the_mean(self):
        big = 1.7976931348623157e308
        a = unit("a", s1=big, s2=big, s3=big)
        b = unit("b", s1=1.0, s2=1.0, s3=1.0)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 3), "a")

    def test_large_ints_keep_their_exact_value_so_neighbours_do_not_tie(self):  # T-5041 review: no float rounding
        a = unit("a", s1=2 ** 60 + 1, s2=2 ** 60 + 1)
        b = unit("b", s1=2 ** 60, s2=2 ** 60)
        self.assertEqual(lv.select(lv.Level(1, (a, b)), 2), "a")

    def test_names_and_scenario_ids_refuse_control_characters(self):  # T-5041 review
        for bad in ("a\nb", "a\x00", "\x1b[31mred"):
            with self.assertRaises(ValueError):
                lv.Unit(bad, {"s1": 1.0})
            with self.assertRaises(ValueError):
                lv.Unit("a", {bad: 1.0})

    def test_replace_keeps_a_unit_valid(self):
        import dataclasses
        renamed = dataclasses.replace(unit("a", s1=1.0), name="b")
        self.assertEqual((renamed.name, renamed.closed()), ("b", [1.0]))

    def test_duplicate_unit_names_in_one_level_refused(self):
        with self.assertRaises(ValueError):
            lv.Level(1, (unit("a", s1=1.0), unit("a", s1=0.0)))

    def test_a_setup_name_repeated_in_a_lower_level_refused(self):
        with self.assertRaises(ValueError):
            lv.Level(2, (lv.Level(1, (unit("a", s1=0.5), unit("b", s1=0.1))), unit("a", s1=0.9)))

    def test_a_lower_level_sits_exactly_one_depth_below(self):
        with self.assertRaises(ValueError):
            lv.Level(1, (lv.Level(5, (unit("a", s1=1.0), unit("b", s1=0.0))),))
        lv.Level(2, (lv.Level(1, (unit("a", s1=1.0), unit("b", s1=0.0))), unit("c", s1=0.5)))

    def test_level_depth_bounds(self):
        for bad in (0, -1, True, 1.5, lv.MAX_DEPTH + 1):
            with self.assertRaises(ValueError):
                lv.Level(bad, ())


class Stack(unittest.TestCase):
    def rungs(self, depth):
        # depth 1 picks between two base setups; each higher rung adds one fresh setup at 0.5.
        base = (unit("low", s1=0.1, s2=0.1, s3=0.1), unit("high", s1=0.9, s2=0.9, s3=0.9))
        fresh = [(unit(f"fresh_{k}", s1=0.5, s2=0.5, s3=0.5),) for k in range(2, depth + 1)]
        return (base,) + tuple(fresh)

    def test_depth_n_is_n_stacked_levels_from_one_function(self):
        for depth in (1, 2, 3, 5, 9):
            top = lv.stack(self.rungs(depth))
            self.assertEqual(top.k, depth)
            self.assertEqual(lv.select(top, 3), "high")

    def test_each_depth_picks_the_best_so_far(self):
        rungs = (
            (unit("a", s1=0.2, s2=0.2, s3=0.2), unit("b", s1=0.4, s2=0.4, s3=0.4)),
            (unit("c", s1=0.9, s2=0.9, s3=0.9),),
            (unit("d", s1=0.1, s2=0.1, s3=0.1),),
        )
        self.assertEqual(lv.select(lv.stack(rungs[:1]), 3), "b")
        self.assertEqual(lv.select(lv.stack(rungs[:2]), 3), "c")
        self.assertEqual(lv.select(lv.stack(rungs), 3), "c")

    def test_signal_floor_flows_up_the_stack(self):
        # level 2 has the level-1 winner (3 closed) and a fresh setup with 2 closed: under floor 3 only the winner counts
        rungs = (
            (unit("a", s1=0.9, s2=0.9, s3=0.9), unit("b", s1=0.1, s2=0.1, s3=0.1)),
            (unit("c", s1=0.5, s2=0.5),),
        )
        self.assertEqual(lv.select(lv.stack(rungs), 3), "a")

    def test_a_lone_setup_below_passes_up_to_be_compared(self):
        # level 1 has one setup, so it can't choose, but its winner still competes at level 2
        for a_score, want in ((0.9, "a"), (0.1, "b")):
            rungs = ((unit("a", s1=a_score, s2=a_score, s3=a_score),),
                     (unit("b", s1=0.5, s2=0.5, s3=0.5),))
            self.assertEqual(lv.select(lv.stack(rungs), 3), want)

    def test_a_thin_level_below_is_skipped_but_its_winner_still_competes(self):
        # level 2 has only the level-1 winner counted (c is under the floor); level 3 must still compare a with d
        rungs = (
            (unit("a", s1=0.9, s2=0.9, s3=0.9), unit("b", s1=0.1, s2=0.1, s3=0.1)),
            (unit("c", s1=1.0),),
            (unit("d", s1=0.8, s2=0.8, s3=0.8), unit("e", s1=0.2, s2=0.2, s3=0.2)),
        )
        self.assertEqual(lv.select(lv.stack(rungs), 3), "a")

    def test_a_tie_below_is_contested_not_dropped(self):
        # a and b tie at 0.5 on level 1; c and d are worse: level 2 must not hand the win to c
        rungs = (
            (unit("a", s1=0.5, s2=0.5, s3=0.5), unit("b", s1=0.5, s2=0.5, s3=0.5)),
            (unit("c", s1=0.4, s2=0.4, s3=0.4), unit("d", s1=0.3, s2=0.3, s3=0.3)),
        )
        self.assertEqual(lv.select(lv.stack(rungs), 3), lv.NOT_ENOUGH_SIGNAL)

    def test_a_clear_win_above_a_tie_below_still_chooses(self):
        rungs = (
            (unit("a", s1=0.5, s2=0.5, s3=0.5), unit("b", s1=0.5, s2=0.5, s3=0.5)),
            (unit("c", s1=0.9, s2=0.9, s3=0.9),),
        )
        self.assertEqual(lv.select(lv.stack(rungs), 3), "c")

    def test_a_rung_with_no_fresh_setup_passes_the_winner_up(self):
        # the empty rung adds nothing: level 2 sees only the level-1 winner, which clears the floor, so it is chosen
        rungs = (
            (unit("a", s1=0.9, s2=0.9, s3=0.9), unit("b", s1=0.1, s2=0.1, s3=0.1)),
            (),
        )
        self.assertEqual(lv.select(lv.stack(rungs), 3), "a")
        thin = (
            (unit("a", s1=0.9, s2=0.9), unit("b", s1=0.1, s2=0.1)),
            (),
        )
        self.assertEqual(lv.select(lv.stack(thin), 3), lv.NOT_ENOUGH_SIGNAL)

    def test_setup_names_must_differ_across_the_whole_stack(self):
        rungs = ((unit("a", s1=1.0), unit("b", s1=0.0)), (unit("a", s1=0.5),))
        with self.assertRaises(ValueError):
            lv.stack(rungs)

    def test_stack_depth_bounds_and_types(self):
        with self.assertRaises(ValueError):
            lv.stack(())
        too_deep = tuple((unit(f"u{k}", s1=0.0), unit(f"v{k}", s1=1.0)) for k in range(lv.MAX_DEPTH + 1))
        with self.assertRaises(ValueError):
            lv.stack(too_deep)
        with self.assertRaises(ValueError):
            lv.stack(((lv.Level(1, ()),),))

    def test_stack_refuses_a_rung_that_is_not_a_sequence_with_a_value_error(self):  # T-5041 review: never a TypeError
        for bad in (5, None, unit("a", s1=1.0), "ab"):
            with self.assertRaises(ValueError):
                lv.stack((bad,))
        with self.assertRaises(ValueError):
            lv.stack(7)

    def test_depth_is_generous_and_deep_stacks_run_through_the_same_code(self):  # T-5041 review: no tight per-depth cap
        self.assertGreaterEqual(lv.MAX_DEPTH, 100)
        rungs = self.rungs(100)
        self.assertEqual(lv.select(lv.stack(rungs), 3), "high")


if __name__ == "__main__":
    unittest.main()
