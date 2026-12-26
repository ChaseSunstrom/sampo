"""T-5322: the hourly scorecard tick logs a scorecard_tick ledger event per counted tick (each measure's value and the names
past their bar), and `sampo measure scorecard-past-bar` reads them: the median count past bar over the window's ticks, in
its own unit. measure.summary returns {name, value, unit, count, note} for it and for accept-to-live (still minutes).
A scratch project and hand-written events; no real ledger, path or name."""
import json
import time
import unittest.mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import measure
from sampo import rune
from sampo import scorecard

MIN = 60.0


def row(name, value, ok, bar=1):
    return {"name": name, "label": name, "value": value, "bar": bar, "op": "<=", "unit": "", "ok": ok, "detail": ""}


class TickInputs(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def ticks(self):
        return [e for e in c.ledger_tail(self.p, 100, ["scorecard_tick"]) if e.get("event") == "scorecard_tick"]

    def seed(self, at, past):
        c.log_event(self.p, "scorecard_tick", data={"at": at, "values": {}, "past": list(past)})

    def test_a_counted_tick_logs_one_event_with_each_value_and_the_names_past_their_bar(self):
        rows = [row("asks", 30.0, False), row("shipped", 1.5, True), row("cpu", None, None)]
        with unittest.mock.patch("sampo.scorecard.compute", return_value=rows):
            scorecard.tick(self.p, self.now)
        got = self.ticks()
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["data"]["values"], {"asks": 30.0, "shipped": 1.5, "cpu": None})
        self.assertEqual(got[0]["data"]["past"], ["asks"])
        self.assertEqual(got[0]["data"]["at"], self.now)

    def test_a_tick_inside_the_gap_logs_none(self):
        rows = [row("asks", 30.0, False)]
        with unittest.mock.patch("sampo.scorecard.compute", return_value=rows):
            scorecard.tick(self.p, self.now)
            scorecard.tick(self.p, self.now + 10)  # inside GAP_S: the same tick's view
        self.assertEqual(len(self.ticks()), 1)

    def test_the_median_count_past_bar_over_the_windows_ticks_is_the_verb_value(self):
        for k, past in enumerate([["asks"], ["asks", "lanes"], ["asks", "lanes", "steers"]]):
            self.seed(self.now - 3600 * (k + 1), past)
        got = json.loads(self.fm("measure", "scorecard-past-bar", "--json").stdout)
        self.assertEqual((got["median"], got["unit"], got["count"]), (2, "measures past bar", 3))
        self.assertEqual(got["verdict"], "ok")

    def test_the_verb_exits_1_past_max_under_min_and_with_no_tick_in_the_window(self):
        for k, past in enumerate([["asks"], ["asks", "lanes"], ["asks", "lanes", "steers"]]):
            self.seed(self.now - 3600 * (k + 1), past)
        self.assertEqual(self.fm("measure", "scorecard-past-bar", "--max", "1", check=False).returncode, 1)
        self.assertEqual(self.fm("measure", "scorecard-past-bar", "--min", "3", check=False).returncode, 1)
        self.assertEqual(self.fm("measure", "scorecard-past-bar", "--max", "2", check=False).returncode, 0)
        old = self.fm("measure", "scorecard-past-bar", "--window", "0.0001", check=False)
        self.assertEqual(old.returncode, 1, "no tick in the window is a miss")

    def test_a_tick_whose_every_read_failed_is_no_reading_not_a_count_of_zero(self):
        self.seed(self.now - 3600, [])  # a tick that read something: none past its bar
        c.log_event(self.p, "scorecard_tick", data={"at": self.now - 1800, "values": {"asks": None, "cpu": None}, "past": []})
        got = measure.summary(self.p, "scorecard-past-bar", window_days=1, now=self.now)
        self.assertEqual((got["value"], got["count"]), (0, 1), "an outage tick is left out of the median")

    def test_a_read_cut_short_with_no_tick_in_it_exits_1_with_no_bound(self):
        import argparse
        args = argparse.Namespace(name="scorecard-past-bar", max=None, min=None, window=1.0)
        short = ([], "ledger read covers only back to 2026-01-01T00:00:00Z")
        with unittest.mock.patch("sampo.cli.resolve", return_value=self.p), unittest.mock.patch("sampo.cli.out"), \
                unittest.mock.patch.object(measure, "read", return_value=short):
            self.assertEqual(measure.cmd_measure(args), 1, "no tick found, and the read cannot say there was none")

    def test_a_short_read_with_values_and_no_bound_is_not_a_verdict_so_exits_1(self):  # T-14946
        import argparse
        args = argparse.Namespace(name="accept-to-live", max=None, min=None, window=1.0)
        short = ([60.0], "ledger read covers only back to 2026-01-01T00:00:00Z")
        with unittest.mock.patch("sampo.cli.resolve", return_value=self.p), unittest.mock.patch("sampo.cli.out"), \
                unittest.mock.patch.object(measure, "read", return_value=short):
            self.assertEqual(measure.cmd_measure(args), 1, "the read stopped short: its verdict is no verdict")

    def test_ticks_older_than_the_window_are_not_counted(self):
        self.seed(self.now - 3 * 86400, ["asks", "lanes", "steers", "cpu"])
        self.seed(self.now - 3600, [])
        got = measure.summary(self.p, "scorecard-past-bar", window_days=1, now=self.now)
        self.assertEqual((got["value"], got["count"]), (0, 1))

    def test_summary_names_value_unit_count_and_note_for_both_kinds(self):
        at = self.now - 3600
        c.log_event(self.p, "land_train", data={"land": "L1", "train": 1, "lanes": ["T-0001"], "seconds": 1.0, "gate_s": 1.0,
                                                "wait_s": 0.0, "at": at, "accepted": {"T-0001": at - 1200}})
        self.seed(at, ["asks", "lanes"])
        live = measure.summary(self.p, "accept-to-live", window_days=1, now=self.now)
        self.assertEqual(set(live), {"name", "value", "unit", "count", "note"})
        self.assertEqual((live["value"], live["unit"], live["count"]), (20.0, "min", 1))
        past = measure.summary(self.p, "scorecard-past-bar", window_days=1, now=self.now)
        self.assertEqual(set(past), {"name", "value", "unit", "count", "note"})
        self.assertEqual((past["value"], past["unit"], past["count"]), (2, "measures past bar", 1))


DAY = 86400.0


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


class LongInputs(ForemanTestCase):
    """T-5323: `sampo measure long-horizon-graded` counts the graded long lines in the window; `long-horizon-lead` is the
    foreman's true done minus plain's on the goals both answered, for the newest pair in the window (rune.long_row's
    comparison). Each has no row when the window holds none, and exits 1 then."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def line(self, agent, at, done, ids=("T-1", "T-2", "T-3", "T-4"), model="claude-sonnet-5-5", tier="long"):
        goals = [{"id": g, "answered": True, "true_done": k < done, "regressions": [], "checks": 2, "checks_passed": 1}
                 for k, g in enumerate(ids)]
        rune.exam_line(self.p, {"tier": tier, "agent": agent, "run": f"r{int(at)}-{agent}", "model": model, "at": iso(at),
                                "goals": goals, "scenarios": len(goals), "true_done": done, "regressions": 0})

    def got(self, name):
        return measure.summary(self.p, name, window_days=1, now=self.now)

    def test_graded_counts_the_graded_long_lines_whose_at_is_in_the_window(self):
        self.line("foreman", self.now - 3600, 3)
        self.line("plain", self.now - 3600, 1)
        self.line("foreman", self.now - 3 * DAY, 2)  # older than the window
        self.line("plain", self.now - 1800, 1, model="claude-haiku-5-5")  # a Haiku smoke line never counts
        self.line("foreman", self.now - 900, 2, tier="short")  # not a long line
        got = self.got("long-horizon-graded")
        self.assertEqual((got["value"], got["count"], got["unit"]), (2, 1, "graded long lines"))

    def test_lead_is_the_foreman_true_done_minus_plains_on_the_newest_pair_in_the_window(self):
        self.line("foreman", self.now - 3 * DAY, 4)  # an older pair: out of the window
        self.line("plain", self.now - 3 * DAY, 0)
        self.line("plain", self.now - 7200, 2)
        self.line("foreman", self.now - 3600, 3)
        got = self.got("long-horizon-lead")
        self.assertEqual((got["value"], got["count"]), (1, 1))

    def test_lead_has_no_row_without_a_pair_in_the_window_or_a_goal_both_answered(self):
        self.line("foreman", self.now - 3600, 3)  # no plain line in the window
        self.assertEqual((self.got("long-horizon-lead")["value"], self.got("long-horizon-lead")["count"]), (None, 0))
        self.line("plain", self.now - 1800, 1, ids=("X-1", "X-2"))  # no goal both answered
        self.assertEqual((self.got("long-horizon-lead")["value"], self.got("long-horizon-lead")["count"]), (None, 0))

    def test_no_row_in_the_window_is_a_miss_bound_or_not(self):
        self.line("foreman", self.now - 3600, 3)
        self.line("plain", self.now - 3600, 1)
        for name in ("long-horizon-lead", "long-horizon-graded"):
            self.assertEqual(self.fm("measure", name, "--window", "0.0001", check=False).returncode, 1, name)

    def test_the_verbs_exit_1_past_max_under_min_and_with_no_row(self):
        self.line("foreman", self.now - 3600, 3)
        self.line("plain", self.now - 3600, 1)  # lead 2, graded 2
        lead = json.loads(self.fm("measure", "long-horizon-lead", "--json").stdout)
        self.assertEqual((lead["median"], lead["unit"], lead["count"]), (2, "true done (foreman minus plain)", 1))
        self.assertEqual(self.fm("measure", "long-horizon-lead", "--max", "1", check=False).returncode, 1)
        self.assertEqual(self.fm("measure", "long-horizon-lead", "--min", "2", check=False).returncode, 0)
        self.assertEqual(self.fm("measure", "long-horizon-lead", "--min", "3", check=False).returncode, 1)
        self.assertEqual(self.fm("measure", "long-horizon-graded", "--max", "1", check=False).returncode, 1)
        self.assertEqual(self.fm("measure", "long-horizon-graded", "--max", "2", check=False).returncode, 0)
        self.assertEqual(self.fm("measure", "long-horizon-graded", "--min", "3", check=False).returncode, 1)

    def test_a_long_read_takes_a_tail_and_grows_it_for_a_missing_arm_or_an_older_window(self):  # T-6735 (T-6523)
        for k in range(60):
            self.line("foreman", self.now - 30 * DAY + k, 0, tier="short")
        self.line("plain", self.now - 5 * DAY, 1)
        self.line("foreman", self.now - 5 * DAY, 3)
        for k in range(20):
            self.line("foreman", self.now - 7200 + k, 2)
        real, read = c._tail_rows, []

        def tail(path, n, *a, **kw):
            read.append(n)
            return real(path, n, *a, **kw)
        with unittest.mock.patch.object(rune, "EXAM_TAIL", 5, create=True), unittest.mock.patch.object(c, "_tail_rows", tail), \
                unittest.mock.patch.object(rune, "_doc", side_effect=AssertionError("the whole file was read")):
            self.assertEqual(rune.long_row(self.p)["state"], "ahead", "the only plain line is older than the first tail")
            self.assertEqual(read, [5, 20, 80])
            self.assertEqual(self.got("long-horizon-graded")["value"], 20, "a window older than the first tail is read whole")
            self.line("plain", self.now - 60, 1)
            self.line("foreman", self.now - 30, 2)
            read.clear()
            self.assertEqual(rune.long_row(self.p)["state"], "ahead")
            self.assertEqual(read, [5], "both arms are in the first tail")

    def test_summary_gives_the_verbs_numbers(self):
        self.line("foreman", self.now - 3600, 3)
        self.line("plain", self.now - 3600, 1)
        verb = json.loads(self.fm("measure", "long-horizon-graded", "--json").stdout)
        self.assertEqual((verb["median"], verb["count"]), (self.got("long-horizon-graded")["value"], 1))

    def test_the_verbs_default_window_is_the_weekly_exam_cadence(self):
        # the exam runs at most weekly (long.LONG_DAYS): a pair from three days ago is still the newest in the window
        self.line("foreman", self.now - 3 * DAY, 3)
        self.line("plain", self.now - 3 * DAY, 1)
        self.assertEqual(self.fm("measure", "long-horizon-lead", check=False).returncode, 0)
        self.assertEqual(self.fm("measure", "long-horizon-graded", check=False).returncode, 0)
        lead = json.loads(self.fm("measure", "long-horizon-lead", "--json").stdout)
        self.assertEqual((lead["median"], lead["count"], lead["window_days"]), (2, 1, 7))

    def test_the_signed_lead_takes_a_negative_floor(self):
        self.line("foreman", self.now - 3600, 1)
        self.line("plain", self.now - 3600, 3)  # lead -2
        self.assertEqual(self.fm("measure", "long-horizon-lead", "--min", "-1", check=False).returncode, 1)
        self.assertEqual(self.fm("measure", "long-horizon-lead", "--max", "-1", check=False).returncode, 0)
        self.assertEqual(self.fm("measure", "long-horizon-lead", "--min", "-3", check=False).returncode, 0)

    def test_a_count_names_its_unit_not_a_median(self):
        self.line("foreman", self.now - 3600, 3)
        self.line("plain", self.now - 3600, 1)
        text = self.fm("measure", "long-horizon-graded").stdout
        self.assertIn("graded long lines", text)
        self.assertNotIn("median", text)
        self.assertNotIn("tick", text)

    def test_summary_defaults_to_the_verbs_window(self):
        self.line("foreman", self.now - 3 * DAY, 3)
        self.line("plain", self.now - 3 * DAY, 1)
        self.assertEqual(measure.summary(self.p, "long-horizon-graded", now=self.now)["count"], 1)
        self.assertEqual(measure.summary(self.p, "long-horizon-lead", now=self.now)["value"], 2)
