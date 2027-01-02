"""T-3490 part 1: sampo anomalies. Each kind of ledger event is scored against its own trailing days (median and MAD, no
model, no per-signal threshold), so a deviation nobody named still shows. A ledger too young to have a baseline says
nothing. The hourly tick files the top deviation as one deduped capture (source discovered) and a repeat in the same
window files nothing."""
import json
import os
import time
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import anomaly
from sampo import core as c, eco

DAY = 86400
MIDNIGHT = int(time.time()) // DAY * DAY  # the start of today (UTC): a test's "today" events sit just after it


def ts(day_back, extra=0):
    return c.iso(MIDNIGHT - day_back * DAY + 3600 + extra)


class Ledger(ForemanTestCase):
    """The fixture: a project and ledger lines put by kind and day (no tests of its own)."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.lines = []

    def put(self, kind, day_back, n):
        """n events of `kind`, day_back days before today (0: today)."""
        for i in range(n):
            self.lines.append({"ts": ts(day_back, i % 3000), "session_id": "s", "project": self.p.slug, "task": None,
                               "event": kind, "data": {"n": i}})

    def flush(self):
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            for e in sorted(self.lines, key=lambda e: e["ts"]):
                f.write(json.dumps(e) + "\n")
        self.lines = []

    def history(self, kind, per_day, days=30):
        for d in range(1, days + 1):
            self.put(kind, d, per_day(d) if callable(per_day) else per_day)

    def found(self, now=None):
        return {a["kind"]: a for a in anomaly.scan(self.p, now or MIDNIGHT + 43200)}


class Anomalies(Ledger):
    def test_a_signal_far_outside_its_own_history_is_flagged_a_steady_one_is_not(self):
        self.history("grant_refused", 10)
        self.history("task_done", 10)
        self.put("grant_refused", 0, 80)
        self.put("task_done", 0, 12)
        self.flush()
        got = self.found()
        self.assertIn("grant_refused", got)
        self.assertEqual((got["grant_refused"]["today"], got["grant_refused"]["median"]), (80, 10))
        self.assertNotIn("task_done", got, "12 against about 10 a day is steady")

    def test_the_signals_own_noise_sets_its_bar(self):
        self.history("lane_builder", lambda d: 2 if d % 2 else 30)  # a swinging signal: 40 is not a deviation
        self.history("hook_ms", 10)
        self.put("lane_builder", 0, 40)
        self.put("hook_ms", 0, 40)
        self.flush()
        got = self.found()
        self.assertNotIn("lane_builder", got)
        self.assertIn("hook_ms", got, "the same 40 is far outside a steady 10")

    def test_a_new_kind_is_flagged_once_it_is_busy_and_not_for_a_few_events(self):
        self.history("task_done", 10)
        self.put("brand_new_kind", 0, 25)
        self.put("tiny_new_kind", 0, 3)
        self.flush()
        got = self.found()
        self.assertTrue(got["brand_new_kind"]["new"])
        self.assertNotIn("tiny_new_kind", got)

    def test_a_quiet_window_and_a_drop_flag_nothing(self):
        self.history("grant_refused", 10)
        self.history("task_done", 10)
        self.put("grant_refused", 0, 0)
        self.flush()
        self.assertEqual(self.found(), {}, "a signal that went quiet is not a spike")

    def pause_then_busy(self, paused):  # T-15266: busy history, then `paused` days of one heartbeat, then a busy today
        for d in range(paused + 1, paused + 11):
            self.put("task_done", d, 40)
            self.put("prompt", d, 60)
        for d in range(1, paused + 1):
            self.put("heartbeat", d, 1)
        self.put("task_done", 0, 40)
        self.put("prompt", 0, 60)
        self.flush()

    def test_ten_busy_ten_paused_and_one_busy_day_flags_nothing(self):  # T-15266: the brief's case
        self.pause_then_busy(10)
        self.assertEqual(self.found(), {})

    def test_a_longer_pause_does_not_make_the_returning_busy_day_a_spike(self):  # T-15266: most days paused, median 0
        self.pause_then_busy(15)
        self.assertEqual(self.found(), {}, "paused days are no history: a busy day after them is the usual one")

    def test_a_ledger_too_young_for_a_baseline_says_nothing(self):
        self.history("grant_refused", 10, days=anomaly.MIN_DAYS - 2)
        self.put("grant_refused", 0, 80)
        self.flush()
        self.assertEqual(self.found(), {})

    def test_a_kind_seen_on_only_two_days_has_no_baseline_to_spike_against(self):
        self.history("task_done", 10)
        self.put("rare_kind", 3, 1)
        self.put("rare_kind", 5, 1)
        self.put("rare_kind", 0, 40)
        self.flush()
        self.assertNotIn("rare_kind", self.found())

    def test_a_kinds_own_history_starts_the_day_it_was_first_logged(self):
        self.history("task_done", 10)  # an old ledger
        self.history("young_kind", 3000, days=4)  # added four days ago: busy, and steady since
        self.history("older_kind", 10, days=10)
        self.put("young_kind", 0, 3100)
        self.put("older_kind", 0, 80)
        self.flush()
        got = self.found()
        self.assertNotIn("young_kind", got, "the days before a kind existed are not days it was quiet")
        self.assertEqual((got["older_kind"]["median"], got["older_kind"]["days"]), (10, 10))

    def test_a_day_that_is_not_a_date_is_skipped_not_raised(self):
        self.history("task_done", 10)
        self.put("grant_refused", 0, 80)
        self.flush()
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            for kind, day in (("damaged_kind", "9999-99-99"), ("task_done", "0000-00-00")):
                f.write(json.dumps({"ts": day + "T01:00:00Z", "event": kind}) + "\n")
        for bad in ("2000-13-45", "9999-99-99"):  # one that sorts before every day, one after
            with mock.patch.object(anomaly, "daily", return_value={**anomaly.daily(self.p, MIDNIGHT + 43200),
                                                                   "damaged_kind": {bad: 5}}):
                self.assertIn("grant_refused", self.found())

    def test_the_verb_lists_the_flagged_signal_and_the_count_as_json(self):
        self.history("task_done", 10)
        self.history("grant_refused", 10)
        self.put("grant_refused", 0, 80)
        self.flush()
        out = self.fm("anomalies", "--json").stdout
        got = json.loads(out)
        self.assertIn("grant_refused", [a["kind"] for a in got["anomalies"]])
        text = self.fm("anomalies").stdout
        self.assertIn("grant_refused", text)
        self.assertIn("80", text)

    def test_a_number_inside_the_events_far_above_its_own_days_is_shown_not_filed(self):  # T-13979 (T-11842)
        def runs(day_back, secs, n=6):
            for i in range(n):
                self.lines.append({"ts": ts(day_back, i), "session_id": "s", "project": self.p.slug, "task": None,
                                   "event": "check_run", "data": {
                                       "secs": secs + i % 2, "pid": 9 ** day_back,
                                       "text": 'the user typed "secs": 99999, here', "steps": [{"run_ms": 40}]}})
        for d in range(1, 11):
            runs(d, 100 + d)
        runs(0, 900)
        self.flush()
        now = MIDNIGHT + 43200
        (a,) = anomaly.scan_fields(self.p, now)
        self.assertEqual((a["kind"], a["today"], a["days"], a["samples"]), ("check_run.secs", 900.5, 10, 6))
        self.assertEqual(anomaly.scan(self.p, now), [], "its event count is as usual")
        with mock.patch.object(anomaly, "_day_fields", wraps=anomaly._day_fields) as read:
            self.assertEqual(anomaly.scan_fields(self.p, now), [a])
        self.assertEqual([x.args[1] for x in read.call_args_list], [c.iso(now)[:10]], "a past day is read once")
        self.assertIn("check_run.secs: 900.5 today", self.fm("anomalies").stdout)
        self.assertEqual(anomaly.tick(self.p, now)["captured"], [])
        with mock.patch.object(anomaly.time, "time", return_value=now):
            self.assertIn("check_run.secs", anomaly.status_line(self.p))
        with open(os.path.join(self.p.dir, anomaly.FIELD_STATE), encoding="utf-8") as f:
            state = f.read()
        self.assertNotIn("user typed", state)
        self.assertNotIn("99999", state)

    def test_a_payload_number_needs_days_of_its_own_and_a_real_rise(self):  # T-13979
        self.assertIsNone(anomaly.score_field([10.0] * (anomaly.MIN_DAYS - 1), 900), "too few days")
        self.assertIsNone(anomaly.score_field([10.0] * 10, 25), "under three times the usual")
        self.assertIsNone(anomaly.score_field([0.0] * 10, 5), "a field that is always 0 has no scale")
        self.assertIsNone(anomaly.score_field([1, 90, 2, 80, 3, 100, 2, 70, 1, 95], 200), "its own swing is as wide")
        self.assertEqual(anomaly.score_field([10.0] * 10, 40)["z"], 30.0)

    def test_the_verb_says_so_when_nothing_deviates(self):
        self.history("task_done", 10)
        self.put("task_done", 0, 10)
        self.flush()
        self.assertIn("no signal", self.fm("anomalies").stdout.lower())

    def test_a_damaged_ledger_line_is_skipped(self):
        self.history("task_done", 10)
        self.history("grant_refused", 10)
        self.put("grant_refused", 0, 80)
        self.flush()
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "ab") as f:
            f.write(b"{not json\n\x00\x00\n")
        self.assertIn("grant_refused", self.found())


class Tick(Ledger):
    """The hourly pass: one capture a deviation, deduped in its window."""

    def spike(self):
        self.history("task_done", 10)
        self.history("grant_refused", 10)
        self.put("grant_refused", 0, 80)
        self.flush()

    def tasks(self):
        """The recorded anomalies (T-15386), each with the id of the one task that points at the record."""
        point = [b.id for b in c.load_briefs(self.p) if eco.SMALL_KEY in b.section("Raw request")]
        return [SimpleNamespace(id=point[0], title=row["text"].splitlines()[0], section=lambda _, text=row["text"]: text)
                for row in eco.small_rows(self.p) if row["trigger"] == "anomaly"]

    def test_tick_files_the_deviation_as_one_discovered_capture(self):
        self.spike()
        got = anomaly.tick(self.p, MIDNIGHT + 43200)
        (b,) = self.tasks()
        self.assertEqual(got["captured"], [b.id])
        self.assertIn("grant_refused", b.title)
        self.assertIn("80", b.section("Raw request"))

    def test_tick_a_repeat_in_the_same_window_files_nothing(self):
        self.spike()
        anomaly.tick(self.p, MIDNIGHT + 43200)
        again = anomaly.tick(self.p, MIDNIGHT + 43200 + anomaly.GAP_S + 1)  # an hour on: the same day
        self.assertEqual(again["captured"], [])
        self.assertEqual(len(self.tasks()), 1)

    def test_tick_a_second_pass_inside_the_gap_reads_nothing(self):
        self.spike()
        anomaly.tick(self.p, MIDNIGHT + 43200)
        self.assertIsNone(anomaly.tick(self.p, MIDNIGHT + 43200 + 60))

    def test_tick_a_dropped_capture_is_not_refiled_the_same_day(self):
        self.spike()
        anomaly.tick(self.p, MIDNIGHT + 43200)
        (b,) = self.tasks()
        self.fm("task", "drop", b.id, "expected")
        anomaly.tick(self.p, MIDNIGHT + 43200 + anomaly.GAP_S + 1)
        self.assertEqual(len(self.tasks()), 1)

    def test_tick_a_sensitive_project_files_nothing_but_still_scans(self):
        self.spike()
        c.write_meta(self.p, {**c.read_meta(self.p), "sensitive": True})
        got = anomaly.tick(self.p, MIDNIGHT + 43200)
        self.assertEqual(got["captured"], [])
        self.assertEqual(self.tasks(), [])
        self.assertIn("grant_refused", [a["kind"] for a in got["found"]])

    def test_tick_files_at_most_one_capture_a_pass(self):
        self.history("task_done", 10)
        for k in ("aa_kind", "bb_kind", "cc_kind"):
            self.history(k, 10)
            self.put(k, 0, 90)
        self.flush()
        got = anomaly.tick(self.p, MIDNIGHT + 43200)
        self.assertEqual(len(got["captured"]), 1)

    def test_tick_a_kind_name_with_a_secret_or_control_text_is_cleaned(self):
        self.history("task_done", 10)
        self.history("sk-ant-api03-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\x1b[31m", 10)
        self.put("sk-ant-api03-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\x1b[31m", 0, 90)
        self.flush()
        anomaly.tick(self.p, MIDNIGHT + 43200)
        for b in self.tasks():
            self.assertNotIn("AAAAAAAAAA", b.title + b.section("Raw request"))
            self.assertNotIn("\x1b", b.title + b.section("Raw request"))

    def test_tick_the_night_tick_runs_it_and_a_failing_scan_never_costs_the_tick(self):

        from sampo import night
        self.spike()
        res = night.tick(self.p, fetch_ci=False)
        self.assertEqual(len(self.tasks()), 1)
        self.assertEqual(res["anomaly"], [self.tasks()[0].id])
        with mock.patch("sampo.anomaly.tick", side_effect=RuntimeError("boom")):
            res = night.tick(self.p, fetch_ci=False)
        self.assertTrue(any("anomal" in n and "boom" in n for n in res["notes"]), res["notes"])
