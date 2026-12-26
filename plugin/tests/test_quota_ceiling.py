"""T-3343: the builder cap under `sampo lane max auto` follows the quota: budget.quota_ceiling narrows the base as the
weekly usage window is projected to fill at its reset. T-14913: forecast reads no 5-hour window; the pure functions take
any window, so `five_hour` in their tests is only a second one."""
import contextlib
import io
import math
import os
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts the plugin's lib on sys.path)
from helpers import ForemanTestCase
from sampo import budget
from sampo import cli as slanes_cli


def win(projected):
    return {"used": projected, "resets_at": 0, "projected": projected, "full_at": None}


class QuotaCeiling(unittest.TestCase):  # T-3343 criterion 1: the pure function, no files, no clock
    def test_ample_quota_keeps_the_base(self):
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(40), "seven_day": win(55)}), 16)

    def test_sixty_percent_at_reset_is_still_the_base(self):
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(60), "seven_day": win(10)}), 16)

    def test_no_reading_that_stands_keeps_the_base(self):
        self.assertEqual(budget.quota_ceiling(16, {}), 16)
        self.assertEqual(budget.quota_ceiling(16, None), 16)
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": {"used": 40}}), 16)  # no projection: the used figure, under free

    def test_filling_narrows_linearly_to_one_at_full(self):
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(80)}), 8)  # halfway from 60 to 100: 16 - 15/2, floored
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(100)}), 1)

    def test_just_past_sixty_narrows_a_little(self):
        got = budget.quota_ceiling(16, {"seven_day": win(61)})
        self.assertTrue(1 <= got < 16, got)

    def test_never_below_one_even_past_full(self):
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(130)}), 1)
        self.assertEqual(budget.quota_ceiling(1, {"five_hour": win(130)}), 1)

    def test_never_above_the_base(self):
        self.assertEqual(budget.quota_ceiling(3, {"five_hour": win(10)}), 3)
        self.assertEqual(budget.quota_ceiling(3, {"five_hour": win(70)}), 2)

    def test_the_worse_window_decides(self):
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(30), "seven_day": win(100)}), 1)
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(100), "seven_day": win(30)}), 1)
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(30), "seven_day": win(80)}), 8)

    def test_narrowing_window_names_the_worse_window_only_when_it_narrows(self):
        self.assertIsNone(budget.narrowing_window({"five_hour": win(59), "seven_day": win(20)}))
        self.assertIsNone(budget.narrowing_window({}))
        self.assertEqual(budget.narrowing_window({"five_hour": win(70), "seven_day": win(90)}), "seven_day")
        self.assertEqual(budget.narrowing_window({"five_hour": win(95), "seven_day": win(20)}), "five_hour")


def early(projected, gone):
    """T-3343 review: a window only `gone` (a share of its span) into its reset: its pace is too young to read."""
    return {"used": 1, "resets_at": 0, "projected": projected, "full_at": None, "gone": gone}


class QuotaCeilingEarlyWindow(unittest.TestCase):  # T-3343 review (edge, HIGH): a pace from seconds into a window is no pace
    def test_a_fresh_window_does_not_narrow_the_cap(self):
        # weekly window 60 s old, used 1%: the straight-line projection is ~10080% but the sample is noise
        self.assertEqual(budget.quota_ceiling(16, {"seven_day": early(10080, 60 / 604800)}), 16)
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": early(120, 300 / 18000)}), 16)  # 5 min into 5 h

    def test_an_old_enough_window_still_narrows(self):
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": early(100, 0.5)}), 1)
        self.assertIsNone(budget.narrowing_window({"five_hour": early(120, 0.02)}))
        self.assertEqual(budget.narrowing_window({"five_hour": early(100, 0.5)}), "five_hour")


def young(used, projected, gone):
    """T-3343 review: a window barely into its span: its figure is real, its projection is not."""
    return {"used": used, "resets_at": 0, "projected": projected, "full_at": None, "gone": gone}


class QuotaCeilingYoungBlends(unittest.TestCase):  # T-3343 review (edge, HIGH and LOW)
    def test_a_young_window_already_full_still_narrows(self):
        # 5-hour window 30 s old at 95% used: the used figure is real, the pace from 30 s is not, so the figure blends
        # from 95 toward the projection (95 + 5605 * 0.017, about 190): far past 100, so the cap is 1
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": young(95, 5700, 0.0017)}), 1)
        self.assertEqual(budget.narrowing_window({"five_hour": young(95, 5700, 0.0017)}), "five_hour")

    def test_a_young_fast_pace_narrows_by_its_blend_not_its_used(self):
        # 10 min into 5 h at 62%: its used figure alone (62) would only take 1 off the base; the blend toward the pace
        # (1860 projected, a third of the way there at 3.3% gone) is 661.3, which floors the cap at 1
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": young(62, 1860, 600 / 18000)}), 1)
        self.assertEqual(budget.narrowing_window({"five_hour": young(62, 1860, 600 / 18000)}), "five_hour")

    def test_the_figure_is_the_used_figure_at_zero_and_the_projection_from_the_share_on(self):
        self.assertEqual(budget.figure(young(62, 1860, 0.0)), 62)
        self.assertAlmostEqual(budget.figure(young(62, 1860, 600 / 18000)), 661.3, places=1)
        self.assertEqual(budget.figure(early(1860, budget.QUOTA_MIN_SHARE)), 1860)
        self.assertEqual(budget.figure(early(1860, 0.5)), 1860)
        self.assertIsNone(budget.figure({"gone": 0.0}))  # young with no used figure: nothing to blend from
        self.assertEqual(budget.figure({"used": 40, "projected": 40, "gone": 0.5}), 40)

    def test_a_young_window_too_fresh_to_narrow_keeps_the_base(self):
        # 60 s into a weekly window at 1%: the blend is 1 + (10080 - 1) * (60 / 604800) / 0.1 = about 11, under QUOTA_FREE
        self.assertEqual(budget.quota_ceiling(16, {"seven_day": early(10080, 60 / 604800)}), 16)
        self.assertIsNone(budget.narrowing_window({"seven_day": early(10080, 60 / 604800)}))

    def test_narrowing_window_skips_a_young_projection(self):
        windows = {"five_hour": young(1, 70, 0.02), "seven_day": young(1, 70, 0.5)}
        self.assertEqual(budget.narrowing_window(windows), "seven_day")
        self.assertEqual(budget.quota_ceiling(16, windows), 12)  # weekly at 70: 16 - 15 * 10 / 40 = 12.25, floored


class QuotaCeilingClockBehind(unittest.TestCase):  # T-3343 review (edge, MEDIUM): a local clock behind the reset reads > a span left
    def setUp(self):
        self._real_windows = budget._windows
        self.now = 1_000_000.0

    def tearDown(self):
        budget._windows = self._real_windows

    def fake(self, used, resets):
        budget._windows = lambda now=None: {"used": {"seven_day": used}, "resets": {"seven_day": resets},
                                            "read": None, "stale": {}}

    def test_a_clock_behind_the_reset_keeps_the_used_figure(self):
        # 2 min into the week, local clock 3 min behind: the reset reads 7 d + 1 min away, not 7 d - 2 min
        self.fake(80, self.now + 7 * 86400 + 60)
        windows = budget.forecast(self.now)
        self.assertIn("seven_day", windows)
        self.assertEqual(budget.quota_ceiling(16, windows), 8)

    def test_a_reset_already_past_gives_no_window(self):
        self.fake(80, self.now - 1)
        self.assertEqual(budget.forecast(self.now), {})


class QuotaCeilingNaN(unittest.TestCase):  # T-3343 review (edge): a NaN or infinite reading is no figure: it keeps the base
    def setUp(self):
        self._real_windows = budget._windows
        self.now = 1_000_000.0

    def tearDown(self):
        budget._windows = self._real_windows

    def test_a_nan_or_infinite_figure_keeps_the_base(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(bad)}), 16, bad)
            self.assertIsNone(budget.narrowing_window({"five_hour": win(bad)}), bad)

    def test_a_nan_window_does_not_hide_the_other_one(self):
        self.assertEqual(budget.quota_ceiling(16, {"five_hour": win(float("nan")), "seven_day": win(80)}), 8)
        self.assertEqual(budget.narrowing_window({"five_hour": win(float("nan")), "seven_day": win(80)}), "seven_day")

    def test_a_nan_gone_share_reads_as_mature(self):
        self.assertEqual(budget.figure({"used": 1, "projected": 80, "gone": float("nan")}), 80)

    def test_a_nan_reading_is_no_reading(self):
        self.assertIsNone(budget.reading({"used_percentage": float("nan"), "resets_at": self.now + 100}, self.now, self.now))
        self.assertIsNone(budget.reading({"used_percentage": float("inf"), "resets_at": self.now + 100}, self.now, self.now))

    def test_a_nan_or_infinite_reset_is_no_reading(self):  # T-12527 review (edge): NaN passes `<= now` as False, so a 99 stood
        for bad in (float("nan"), float("inf")):
            self.assertIsNone(budget.reading({"used_percentage": 99, "resets_at": bad}, self.now, self.now), bad)
            self.assertIsNone(budget.reading({"used_percentage": 99, "resets_at": bad}, self.now, self.now + 1), bad)

    def test_an_absurd_finite_reading_still_narrows_the_cap(self):  # T-12527 review (edge): 1e308 overflowed to an inf projection
        for absurd, narrows in ((1e308, "seven_day"), (-1e308, None)):
            budget._windows = lambda now=None, a=absurd: {"used": {"seven_day": a}, "resets": {"seven_day": self.now + 9000},
                                                          "read": None, "stale": {}}
            f = budget.forecast(self.now)
            self.assertTrue(math.isfinite(f["seven_day"]["projected"]), absurd)
            self.assertEqual(budget.narrowing_window(f), narrows, absurd)
        budget._windows = lambda now=None: {"used": {"seven_day": 1e308}, "resets": {"seven_day": self.now + 9000},
                                            "read": None, "stale": {}}
        self.assertEqual(budget.quota_ceiling(16, budget.forecast(self.now)), 1)

    def test_a_fresh_reading_with_no_reset_narrows_the_cap(self):  # T-12527 review (LOW): 99 with no resets_at stood in reading, dropped in forecast
        self.assertEqual(budget.reading({"used_percentage": 99}, self.now, self.now), (99, None))
        budget._windows = lambda now=None: {"used": {"seven_day": 99}, "resets": {},
                                            "read": None, "stale": {}}
        f = budget.forecast(self.now)
        self.assertEqual(f["seven_day"]["used"], 99)
        self.assertEqual(budget.narrowing_window(f), "seven_day")
        self.assertEqual(budget.quota_ceiling(16, f), 1)

    def test_a_present_but_non_numeric_reset_is_no_reading(self):  # T-12527 review (LOW): "soon" passed the guard as a None reset
        for bad in ("soon", "", [], True):
            self.assertIsNone(budget.reading({"used_percentage": 99, "resets_at": bad}, self.now, self.now), bad)

    def test_a_nan_used_in_the_forecast_gives_no_window(self):
        budget._windows = lambda now=None: {"used": {"seven_day": float("nan")}, "resets": {"seven_day": self.now + 3600},
                                            "read": None, "stale": {}}
        self.assertEqual(budget.forecast(self.now), {})


class QuotaCeilingLaneMax(ForemanTestCase):  # T-12527 review: the printed `sampo lane max` line is run from this module
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_lane_max_auto_prints_the_figure_the_cap_read(self):
        self.fm("lane", "max", "auto")
        forecast = {"seven_day": {"used": 85, "resets_at": 0, "projected": 85, "full_at": None}}
        buf, old = io.StringIO(), os.getcwd()
        os.chdir(self.repo)  # in-process, so the forecast patch applies: the CLI's own subprocess reads no statusline
        try:
            with mock.patch.object(budget, "forecast", return_value=forecast), contextlib.redirect_stdout(buf):
                try:
                    slanes_cli.main(["lane", "max"])
                except SystemExit:
                    pass
        finally:
            os.chdir(old)
        self.assertIn("Builders at once: 6 (auto: base 16, narrowed by the weekly window at 85% (projected); "
                      "fm lane max N fixes it)", buf.getvalue())


class QuotaCeilingNote(unittest.TestCase):  # T-3343 review: the text `sampo lane max auto` prints names the figure the cap used
    def test_the_narrowing_note_names_the_window_and_the_figure_the_cap_read(self):
        self.assertEqual(budget.narrowing_note({"seven_day": win(80)}), "narrowed by the weekly window at 80% (projected)")
        self.assertEqual(budget.narrowing_note({"other": win(20), "seven_day": win(95)}),
                         "narrowed by the weekly window at 95% (projected)")

    def test_a_young_window_is_named_as_a_blend_with_the_figure_the_cap_used(self):
        note = budget.narrowing_note({"seven_day": young(62, 1860, 600 / 18000)})
        self.assertEqual(note, "narrowed by the weekly window at 661.3% (young, blended toward its pace)")
        self.assertEqual(budget.narrowing_note({"seven_day": win(80.5)}), "narrowed by the weekly window at 80.5% (projected)")
        self.assertEqual(budget.narrowing_note({"seven_day": win(80.04)}), "narrowed by the weekly window at 80% (projected)")
        self.assertEqual(budget.narrowing(
            {"seven_day": young(62, 1860, 600 / 18000)})[1], budget.figure(young(62, 1860, 600 / 18000)))

    def test_no_narrowing_has_no_note(self):
        self.assertEqual(budget.narrowing_note({"five_hour": win(59)}), "")
        self.assertIsNone(budget.narrowing({}))


if __name__ == "__main__":
    unittest.main()
