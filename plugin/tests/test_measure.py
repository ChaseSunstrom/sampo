"""sampo measure (T-5005): accept-to-live and accept-to-pushed read from raw land_train and ship_done ledger events, held
to --max / --min. A scratch project and hand-written ledger events; no real ledger, path or name."""
import json
import os
import subprocess
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import cost, cpu, measure, selfcheck, targets
from sampo import train

MIN = 60.0
REAL_MACHINE, REAL_TURNS = measure.machine_core_s_per_day, measure.turns_by_day  # CpuPerLane patches both; these run the real readers


class Measure(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def train(self, at, accepted, land="L1"):
        c.log_event(self.p, "land_train", data={"land": land, "train": 1, "lanes": list(accepted), "seconds": 1.0,
                                                "gate_s": 1.0, "wait_s": 0.0, "at": at, "accepted": accepted})

    def test_train_rates_use_the_full_count_logged_with_a_capped_lane_list(self):
        count = c.LEDGER_LIST_CAP + 17
        c.log_event(self.p, "land_train", ts=c.iso(self.now - 10),
                    data={"lanes": [f"T-{i}" for i in range(count)], "seconds": 1800, "fast": True})
        c.log_event(self.p, "land_train", ts=c.iso(self.now - 5),
                    data={"lanes": [], "left_out": ["T-1"], "seconds": 1800})
        events = c.ledger_events(self.p, ["land_train"])
        payload = events[0]["data"]
        self.assertEqual((len(payload["lanes"]), payload["lanes_n"]), (c.LEDGER_LIST_CAP, count))
        rates = measure.lanes_per_train_hour(events, 0)
        self.assertEqual(rates["all"], dict(trains=2, lanes=count, hours=1, per_hour=count))
        self.assertEqual(rates["fast"], dict(trains=1, lanes=count, hours=0.5, per_hour=2 * count))
        self.assertEqual(measure.lanes_per_train_hour_all(events, 0), [2 * count, 0])
        self.assertEqual(measure.lanes_per_train_hour_fast(events, 0), [2 * count])
        self.assertEqual(measure.lanes_per_train_hour_train(events, 0), [0])
        values = targets.refresh(self.p, self.now, force=True)["values"]
        self.assertEqual(values["landing_throughput"], count)
        self.assertIn(f"{count} lanes in 1.00 train-hours", values["notes"]["landing_throughput"])
        self.assertIn("1 of 2", values["notes"]["landing_throughput"])

    def test_inconsistent_lane_counts_supply_neither_lanes_nor_train_time(self):
        def event(**data):
            return {"event": "land_train", "ts": c.iso(self.now - 2), "data": dict(seconds=3600, **data)}

        cap = c.LEDGER_LIST_CAP
        lanes = [f"T-{i}" for i in range(cap)]
        valid = event(lanes=lanes)
        malformed = [event(lanes=lanes, lanes_n=n) for n in (None, False, -1, cap - 1, cap + 1.0, "210", 10**500)]
        malformed.extend([event(lanes_n=cap + 1), event(lanes=lanes[:-1], lanes_n=cap + 1),
                          event(lanes=[], lanes_n=1), event(lanes=[None]), event(lanes=["T-1", "T-1"]),
                          event(lanes=lanes[:-1] + [""], lanes_n=cap + 1)])
        for index, invalid in enumerate(malformed):
            with self.subTest(index=index):
                rows = [valid, invalid]
                self.assertEqual(measure.lanes_per_train_hour(rows, 0)["all"],
                                 dict(trains=1, lanes=cap, hours=1, per_hour=cap))
                self.assertEqual(measure.lanes_per_train_hour_all(rows, 0), [cap])
                self.assertEqual(targets.landing_throughput(rows, self.now)[0], cap)

    def ship(self, start, end, exit=0):
        c.log_event(self.p, "ship_done", task="T-0001", data={"head": "a" * 7, "pushed": "b" * 7, "start": start,
                                                              "end": end, "exit": exit})

    def run_measure(self, *args, check=False):
        return self.fm("measure", *args, check=check)

    def three_lanes(self):
        """One train 1800 s after accept for T-1, 1200 s for T-2 and 600 s for T-3: the median is 20 minutes."""
        at = self.now - 3600
        self.train(at, {"T-0001": at - 1800, "T-0002": at - 1200, "T-0003": at - 600})
        return at

    def test_live_median_is_the_trains_at_minus_each_accept(self):
        self.three_lanes()
        got = json.loads(self.run_measure("accept-to-live", "--json").stdout)
        self.assertEqual((got["count"], got["median_min"], got["verdict"]), (3, 20.0, "ok"))

    def test_live_even_count_takes_the_mean_of_the_middle_two(self):
        at = self.now - 3600
        self.train(at, {"T-0001": at - 600, "T-0002": at - 1800})
        got = json.loads(self.run_measure("accept-to-live", "--json").stdout)
        self.assertEqual((got["count"], got["median_min"]), (2, 20.0))

    def test_pushed_is_the_end_of_the_first_good_ship_started_after_the_train(self):
        at = self.three_lanes()
        self.ship(at - 100, at - 50)            # started before the train: not this train's push
        self.ship(at + 10, at + 20, exit=1)     # failed: pushed nothing
        self.ship(at + 100, at + 400)           # the first good one
        self.ship(at + 500, at + 900)           # a later one does not count
        self.assertEqual(sorted(measure.values(self.p, "accept-to-pushed", 1, now=self.now)),
                         [1000.0, 1600.0, 2200.0])
        got = json.loads(self.run_measure("accept-to-pushed", "--json").stdout)
        self.assertEqual((got["count"], got["median_min"]), (3, round(1600 / 60, 2)))

    def test_pushed_picks_the_first_by_start_when_the_ledger_holds_them_out_of_order(self):
        at = self.now - 3600
        self.train(at, {"T-0001": at - 100})
        self.ship(at + 500, at + 900)
        self.ship(at + 100, at + 400)
        self.assertEqual(measure.values(self.p, "accept-to-pushed", 1, now=self.now), [500.0])

    def test_pushed_a_train_no_ship_followed_is_not_a_number_but_live_still_counts_it(self):
        at = self.three_lanes()
        self.ship(at - 100, at - 50)
        self.assertEqual(measure.values(self.p, "accept-to-pushed", 1, now=self.now), [])
        self.assertEqual(len(measure.values(self.p, "accept-to-live", 1, now=self.now)), 3)

    def test_window_cuts_the_trains_older_than_the_days_asked(self):
        old = self.now - 3 * 86400
        self.train(old, {"T-0009": old - 6000})
        self.three_lanes()
        self.assertEqual(json.loads(self.run_measure("accept-to-live", "--json").stdout)["count"], 3)
        wide = json.loads(self.run_measure("accept-to-live", "--window", "5", "--json").stdout)
        self.assertEqual((wide["count"], wide["window_days"]), (4, 5.0))

    def test_max_a_median_over_it_exits_1_and_under_it_exits_0(self):
        self.three_lanes()
        miss = self.run_measure("accept-to-live", "--max", "15")
        self.assertEqual(miss.returncode, 1)
        self.assertIn("misses --max 15", miss.stdout)
        self.assertEqual(self.run_measure("accept-to-live", "--max", "20").returncode, 0)
        self.assertEqual(self.run_measure("accept-to-live", "--max", "25").returncode, 0)

    def test_min_a_median_under_it_exits_1_and_over_it_exits_0(self):
        self.three_lanes()
        miss = self.run_measure("accept-to-live", "--min", "25")
        self.assertEqual(miss.returncode, 1)
        self.assertIn("misses --min 25", miss.stdout)
        self.assertEqual(self.run_measure("accept-to-live", "--min", "20").returncode, 0)

    def test_no_bound_exits_0_whatever_the_median(self):
        self.three_lanes()
        got = self.run_measure("accept-to-live")
        self.assertEqual(got.returncode, 0)
        self.assertIn("median 20.0 min over 3 lane(s)", got.stdout)

    def test_unknown_name_is_a_usage_error_listing_the_registered_names(self):
        got = self.run_measure("accept-to-nowhere")
        self.assertEqual(got.returncode, 1)
        self.assertIn(f"registered: {', '.join(sorted(measure.NAMES))}", got.stderr)

    def test_each_registered_name_runs_through_the_verb_under_its_own_name(self):
        for name in measure.MEASURES:
            got = self.run_measure(name, "--json")
            # an empty ledger: a tick count with no tick in the window is a miss (T-5322), the others exit 0
            self.assertEqual(got.returncode, 1 if name in measure.COUNTED else 0, name)
            self.assertEqual(json.loads(got.stdout)["name"], name)

    def test_no_name_lists_the_names_too(self):
        got = self.run_measure()
        self.assertEqual(got.returncode, 1)
        self.assertIn("accept-to-live", got.stderr)

    def test_empty_ledger_says_so_and_exits_0_without_a_bound(self):
        got = self.run_measure("accept-to-live")
        self.assertEqual((got.returncode, got.stdout.strip()), (0, "no landings in window"))
        data = json.loads(self.run_measure("accept-to-pushed", "--json").stdout)
        self.assertEqual((data["count"], data["median_min"]), (0, None))

    def test_empty_ledger_with_a_bound_exits_1(self):
        for flag in ("--max", "--min"):
            got = self.run_measure("accept-to-live", flag, "5")
            self.assertEqual((got.returncode, got.stdout.strip()), (1, "no landings in window"), flag)

    def test_a_bad_bound_or_window_is_refused(self):
        for args in (("--max", "-1"), ("--min", "nan"), ("--window", "0"), ("--window", "-2"), ("--window", "inf")):
            got = self.run_measure("accept-to-live", *args)
            self.assertEqual(got.returncode, 1, args)
            self.assertIn("measure:", got.stderr, args)

    def test_junk_in_the_events_is_skipped_not_fatal(self):
        at = self.now - 3600
        self.train(at, {"T-0001": "soon", "T-0002": None, "T-0003": True, "T-0004": at - 600})
        c.log_event(self.p, "land_train", data={"land": "L2", "at": "now", "accepted": {"T-0005": at - 5}})
        c.log_event(self.p, "land_train", data={"land": "L3", "at": at, "accepted": ["T-0006"]})
        c.log_event(self.p, "ship_done", data={"start": "x", "end": None, "exit": 0})
        self.assertEqual(measure.values(self.p, "accept-to-live", 1, now=self.now), [600.0])
        self.assertEqual(measure.values(self.p, "accept-to-pushed", 1, now=self.now), [])

    def test_status_and_measure_share_one_helper_and_one_name_for_pushed(self):
        at = self.three_lanes()
        self.ship(at + 100, at + 400)
        pairs = [x for x in (train.train_accepts(d) for d in [{"at": at, "accepted": {"T-1": at - 600}}]) if x]
        self.assertEqual(train.pushed_seconds([{"event": "ship_done", "data": {"start": at + 100, "end": at + 400, "exit": 0}}],
                                              pairs), [1000.0])
        self.assertIsNone(train.train_accepts({"at": "x", "accepted": {}}))
        import inspect
        self.assertIn("pushed_seconds", inspect.getsource(train.last_land))
        self.assertIn("pushed_seconds", inspect.getsource(measure.accept_to_pushed))
        helptxt = self.fm("measure", "--help").stdout
        self.assertIn("merge", helptxt)
        self.assertIn("pushed", helptxt)

    def test_a_window_reaching_past_a_busy_ledger_tail_still_finds_the_train(self):
        at = self.three_lanes()
        for i in range(120):
            c.log_event(self.p, "noise", data={"i": i})
        old = measure.TAIL
        measure.TAIL = 20
        try:
            self.assertEqual(len(measure.values(self.p, "accept-to-live", 1, now=self.now)), 3)
        finally:
            measure.TAIL = old

    def test_a_read_that_cannot_reach_the_window_says_so_and_does_not_pass(self):
        self.three_lanes()
        for i in range(120):
            c.log_event(self.p, "noise", data={"i": i})
        old = (measure.TAIL, measure.MAXTAIL)
        measure.TAIL = measure.MAXTAIL = 20
        try:
            secs, note = measure.read(self.p, "accept-to-live", 1, now=self.now)
        finally:
            measure.TAIL, measure.MAXTAIL = old
        self.assertEqual(secs, [])
        self.assertIn("ledger read covers only back to", note)

    def used(self, filed_ago_min, used_ago_min=1.0, tid="T-0001"):
        """A pipeline_used row: filed `filed_ago_min` minutes ago, first used `used_ago_min` minutes ago."""
        c.log_event(self.p, "pipeline_used", task=tid, data={"filed": self.now - filed_ago_min * MIN,
                                                             "merged": self.now - 5 * MIN,
                                                             "used": self.now - used_ago_min * MIN})

    def test_pipeline_in_use_is_the_first_used_time_minus_the_filed_time(self):
        self.used(31, 1, "T-0001")   # 30 min
        self.used(61, 1, "T-0002")   # 60 min
        self.used(121, 1, "T-0003")  # 120 min
        got = json.loads(self.run_measure("pipeline-in-use", "--json").stdout)
        self.assertEqual((got["count"], got["median_min"], got["verdict"]), (3, 60.0, "ok"))

    def test_pipeline_in_use_junk_rows_and_rows_out_of_the_window_are_skipped(self):
        self.used(31, 1)
        c.log_event(self.p, "pipeline_used", task="T-0002", data={"filed": "x", "used": None})
        c.log_event(self.p, "pipeline_used", task="T-0003", data={"filed": self.now, "used": self.now - 600})
        c.log_event(self.p, "pipeline_used", task="T-0004", data={"filed": self.now - 9 * 86400, "used": self.now - 8 * 86400})
        self.assertEqual(measure.values(self.p, "pipeline-in-use", 1, now=self.now), [1800.0])

    def test_pipeline_in_use_is_recorded_at_the_merge_and_closed_by_the_next_start_once(self):
        class B:
            id = "T-0007"
            meta = {"created": c.now()}
        measure.note_pipeline_merged(self.p, B())
        self.assertEqual(c.ledger_tail(self.p, 50, ["pipeline_used"]), [], "merged is open, not yet in use")
        measure.note_pipeline_used(self.p)
        measure.note_pipeline_used(self.p)  # a second start finds nothing open
        evs = c.ledger_tail(self.p, 50, ["pipeline_used"])
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0]["task"], "T-0007")
        self.assertEqual(sorted(evs[0]["data"]), ["filed", "merged", "used"])
        self.assertGreaterEqual(evs[0]["data"]["used"], evs[0]["data"]["merged"])
        self.assertEqual([f for f in os.listdir(self.p.dir) if f.startswith("pipeline-open.json")], [],
                         "no open file and no temp file left behind")

    def test_pipeline_in_use_two_merges_at_once_both_stay_open_and_each_is_used_once(self):
        import threading

        class B:
            def __init__(self, n):
                self.id, self.meta = f"T-{n:04d}", {"created": c.now()}
        ts = [threading.Thread(target=measure.note_pipeline_merged, args=(self.p, B(n))) for n in range(1, 9)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        measure.note_pipeline_used(self.p)
        got = sorted(e["task"] for e in c.ledger_tail(self.p, 50, ["pipeline_used"]))
        self.assertEqual(got, [f"T-{n:04d}" for n in range(1, 9)], "no read-modify-write lost a lane")

    def test_pipeline_in_use_never_raises_on_a_bad_project_or_a_lane_with_no_filed_time(self):
        measure.note_pipeline_used(None)

        class B:
            id = "T-0008"
            meta = {}
        measure.note_pipeline_merged(None, B())
        measure.note_pipeline_merged(self.p, B())
        measure.note_pipeline_used(self.p)
        self.assertEqual(c.ledger_tail(self.p, 50, ["pipeline_used"]), [], "no filed time: no first-used number")

    def test_median_within_hour_is_shown_in_status_and_passes_the_bound(self):
        self.used(31, 1, "T-0001")
        self.used(41, 1, "T-0002")
        line = measure.pipeline_line(self.p)
        self.assertIn("median 35 min from filed to in use over 2 lanes", line)
        self.assertIn("within the hour", line)
        self.assertNotIn("ABOVE", line)
        self.assertEqual(self.run_measure("pipeline-in-use", "--max", "60").returncode, 0)

    def test_median_within_hour_bound_a_median_above_it_is_flagged_in_status_and_misses(self):
        self.used(91, 1, "T-0001")
        self.used(151, 1, "T-0002")
        line = measure.pipeline_line(self.p)
        self.assertIn("median 120 min", line)
        self.assertIn("ABOVE 60 min", line)
        miss = self.run_measure("pipeline-in-use", "--max", "60")
        self.assertEqual(miss.returncode, 1)
        self.assertIn("misses --max 60", miss.stdout)

    def test_median_within_hour_status_prints_nothing_without_a_pipeline_lane_used(self):
        self.assertEqual(measure.pipeline_line(self.p), "")

    def test_median_within_hour_line_reaches_the_status_verb(self):
        self.fm("task", "new", "a task so status has a body", "--type", "FEATURE", "--tier", "S")
        self.used(91, 1)
        self.assertIn("Pipeline fixes: median 90 min", self.fm("status").stdout)

    def test_the_real_writers_records_are_what_measure_reads(self):
        class B:
            meta = {"accepted_at": time.time() - 900}
        t0 = time.time() - 600
        train._train_times(self.p, "L9", 1, {"merged": ["T-0001"]}, {"T-0001": B()}, 5.0)
        train._ship_end(self.p, "T-0001", "a" * 40, 0, "", time.time() + 1, time.time() + 60)
        self.assertEqual(len(measure.values(self.p, "accept-to-live", 1)), 1)
        self.assertEqual(len(measure.values(self.p, "accept-to-pushed", 1)), 1)


class ReviewCost(ForemanTestCase):
    """T-5843: review-cost sums the review_cost events (one per audit run, T-5842) per UTC day, with the saving against
    the five-lens default. Hand-written ledger lines with chosen timestamps; no real ledger."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()
        self.today = self.now // measure.DAY * measure.DAY

    def day(self, k):
        return time.strftime("%Y-%m-%d", time.gmtime(self.today - k * measure.DAY))

    def review(self, k, task, lenses, usd=0.1, tokens=(100, 50, 0, 0), at=12 * 3600, **over):
        """One review_cost event, k days ago at `at` seconds into the UTC day; tokens is (input, output, cache_read,
        cache_creation). A `lenses` of None leaves the field out, as an event written before it carried a count."""
        data = {"model": "sonnet", "usd": usd, **dict(zip(("input", "output", "cache_read", "cache_creation"), tokens))}
        if lenses is not None:
            data["lenses"] = lenses
        data.update(over)
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": c.iso(self.today - k * measure.DAY + at), "event": "review_cost", "task": task,
                                "data": data}) + "\n")

    def run_measure(self, *args, check=True):
        return self.fm("measure", "review-cost", *args, check=check)

    def rows(self, *args):
        return json.loads(self.run_measure("--json", *args).stdout)

    def two_days(self):
        """Yesterday: T-1 with 2 lenses (150 tokens, $0.2) and T-2 with 5 (300 tokens, $0.5). Two days back: T-1 with 3."""
        self.review(1, "T-0001", ["intent", "edge"], usd=0.2, tokens=(100, 50, 0, 0))
        self.review(1, "T-0002", ["intent", "adversary", "edge", "operator", "maintainer"], usd=0.5, tokens=(200, 50, 40, 10))
        self.review(2, "T-0001", ["intent", "edge", "operator"], usd=0.3, tokens=(300, 0, 0, 0))

    def test_review_cost_sums_lanes_lenses_tokens_and_dollars_per_day(self):
        self.two_days()
        got = self.rows("--window", "5")
        self.assertEqual(got["name"], "review-cost")
        days = {r["day"]: r for r in got["days"]}
        self.assertEqual(sorted(days), [self.day(2), self.day(1)])
        y = days[self.day(1)]
        self.assertEqual((y["lanes"], y["runs"], y["lenses"], y["tokens"], y["usd"]), (2, 2, 7, 450, 0.7))
        d2 = days[self.day(2)]
        self.assertEqual((d2["lanes"], d2["lenses"], d2["tokens"], d2["usd"]), (1, 3, 300, 0.3))
        self.assertEqual((got["total"]["lanes"], got["total"]["tokens"]), (2, 750))

    def test_review_cost_the_text_names_each_day_and_exits_0_with_no_bound(self):
        self.two_days()
        got = self.run_measure("--window", "5")
        self.assertEqual(got.returncode, 0)
        self.assertIn(self.day(1), got.stdout)
        self.assertIn(self.day(2), got.stdout)
        self.assertIn("$0.70", got.stdout)

    def test_review_cost_window_leaves_older_days_out(self):
        self.two_days()
        got = self.rows("--window", "1.5")
        self.assertEqual([r["day"] for r in got["days"]], [self.day(1)])

    def test_review_cost_an_empty_window_says_so_and_prints_no_saving(self):
        self.review(9, "T-0001", ["intent"])
        got = self.run_measure("--window", "2")
        self.assertEqual((got.returncode, got.stdout.strip()), (0, "no reviews in window"))
        data = self.rows("--window", "2")
        self.assertEqual((data["days"], data["total"]["saving_tokens"]), ([], None))

    def test_review_cost_takes_no_bound(self):
        for flag in ("--max", "--min"):
            got = self.run_measure(flag, "5", check=False)
            self.assertEqual(got.returncode, 1, flag)
            self.assertIn("review-cost", got.stderr)

    def test_review_cost_saving_is_the_lenses_not_run_times_the_mean_tokens_per_lens(self):
        self.two_days()
        days = {r["day"]: r for r in self.rows("--window", "5")["days"]}
        y = days[self.day(1)]  # 7 lenses over 2 runs: (5-2)+(5-5)=3 not run, 450 tokens / 7 lenses
        self.assertEqual(y["saving_tokens"], round(3 * 450 / 7))
        self.assertEqual(y["saving_usd"], round(3 * 0.7 / 7, 4))
        self.assertEqual(days[self.day(2)]["saving_tokens"], 200)  # 2 lenses not run at 100 tokens each
        self.assertIn("saving", self.run_measure("--window", "5").stdout)

    def test_review_cost_saving_a_five_lens_day_saves_zero_and_a_day_with_no_lens_prints_none(self):
        self.review(1, "T-0001", ["intent", "adversary", "edge", "operator", "maintainer"])
        self.review(2, "T-0002", [], tokens=(0, 0, 0, 0), usd=0.0)  # a run that ran no lens: no mean to price a lens by
        days = {r["day"]: r for r in self.rows("--window", "5")["days"]}
        self.assertEqual(days[self.day(1)]["saving_tokens"], 0)
        self.assertIsNone(days[self.day(2)]["saving_tokens"])
        self.assertIsNone(days[self.day(2)]["saving_usd"])
        text = self.run_measure("--window", "5").stdout
        line = next(x for x in text.splitlines() if self.day(2) in x)
        self.assertIn("no saving", line)

    def test_review_cost_missing_tokens_withhold_token_savings_only(self):
        self.review(1, "T-0001", ["intent"], tokens=(100, 0, 0, 0), usd=0.2)
        self.review(1, "T-0002", ["edge"], tokens=(0, 0, 0, 0))  # plain text on an older writer
        self.review(2, "T-0003", ["intent"], tokens=())
        self.review(3, "T-0004", ["intent"], tokens=(40, 0, 0, 0), usd=0.2)
        got = self.rows("--window", "5")
        known, absent, mixed = got["days"]
        self.assertIsNone(mixed["saving_tokens"])
        self.assertIsNone(absent["saving_tokens"])
        self.assertEqual(known["saving_tokens"], 160)
        self.assertEqual((mixed["tokens"], mixed["saving_usd"]), (100, 1.2))
        total = got["total"]
        self.assertIsNone(total["saving_tokens"])
        self.assertEqual((total["tokens"], total["missing_token_runs"], total["saving_usd"]), (140, 2, 2.4))
        text = self.run_measure("--window", "5").stdout
        self.assertIn("token saving unknown", text)
        self.assertIn("$2.40", text)

    def test_review_cost_spots_one_empty_legacy_lens_in_a_positive_total(self):
        counts = dict(input=10, output=0, cache_read=0, cache_creation=0)
        self.review(1, "T-0001", ["intent", "edge"], tokens=(10, 0, 0, 0), per_lens={
            "intent": dict(counts, usd=0.1), "edge": dict(counts, input=0, usd=0.0)})
        # Yesterday at noon UTC is 12–36 hours old. Both sides of the cutoff
        # must hold whether this runs before or after noon.
        self.assertEqual(self.rows("--window", "0.25")["days"], [])
        day, = self.rows("--window", "2")["days"]
        self.assertIsNone(day["saving_tokens"])
        self.assertEqual((day["tokens"], day["saving_usd"]), (10, 0.15))
        self.assertEqual(day["per_lens"]["edge"]["unpriced_runs"], 0)

    def test_review_cost_an_old_event_without_a_lens_count_is_unknown_not_zero(self):
        self.review(1, "T-0001", None)
        self.review(2, "T-0002", ["intent"], tokens=(100, 0, 0, 0))
        days = {r["day"]: r for r in self.rows("--window", "5")["days"]}
        self.assertIsNone(days[self.day(1)]["lenses"])
        self.assertIsNone(days[self.day(1)]["saving_tokens"])
        self.assertEqual(days[self.day(1)]["runs"], 1)
        self.assertEqual(days[self.day(2)]["lenses"], 1)
        self.assertIn("unknown", self.run_measure("--window", "5").stdout)

    def test_review_cost_junk_fields_are_skipped_not_fatal(self):
        self.review(1, "T-0001", ["intent"], tokens=("x", None, True, -5), usd="free")
        self.review(1, "T-0002", "all of them", tokens=(10, 0, 0, 0))
        got = self.rows("--window", "5")
        self.assertEqual(got["days"][0]["tokens"], 10)
        self.assertEqual(self.run_measure("--window", "5").returncode, 0)

    def test_review_cost_per_lens_preserves_legacy_totals_and_separates_unpriced_runs(self):
        self.review(1, "T-0001", ["intent", "edge"], usd=0.5, tokens=(155, 20, 20, 5), per_lens={
            "intent": dict(usd=0.30, input=100, output=10, cache_read=20, cache_creation=3),
            "edge": dict(usd=0.20, input=55, output=10, cache_read=0, cache_creation=2)})
        self.review(1, "T-0002", ["intent"], usd=0.15, tokens=(25, 0, 0, 0))  # old, no split
        self.review(2, "T-0003", ["intent"], usd=None, tokens=(6, 2, 2, 0), model="codex",
                    per_lens={"intent": dict(usd=None, input=6, output=2, cache_read=2, cache_creation=0)})
        report = self.rows("--window", "5")
        first, second = report["days"]
        self.assertIsNone(first["per_lens"]["intent"]["usd"])
        self.assertIsNone(first["saving_usd"])
        self.assertEqual(second["per_lens"]["intent"]["tokens"], 133)
        self.assertEqual(second["unattributed_runs"], 1)
        total = report["total"]
        self.assertEqual((total["tokens"], total["usd"], total["runs"]), (235, 0.65, 3))
        self.assertEqual((total["unpriced_runs"], total["unattributed_runs"]), (1, 1))
        self.assertIsNone(total["saving_usd"])
        self.assertEqual(total["per_lens"], {
            "intent": dict(usd=0.30, tokens=143, runs=2, unpriced_runs=1),
            "edge": dict(usd=0.20, tokens=67, runs=1, unpriced_runs=0)})
        text = self.run_measure("--window", "5").stdout
        self.assertIn("intent", text)
        self.assertIn("1 unpriced", text)
        self.assertIn("1 run(s) without a lens breakdown", text)

    def test_review_cost_per_lens_refuses_partial_or_inconsistent_splits_without_losing_the_run(self):
        lens = dict(usd=0.10, input=7, output=2, cache_read=1, cache_creation=0)
        splits = [{"intent": lens, "edge": lens}, {"edge": lens}, {"intent": "bad"},
                  {"intent": dict(lens, input=True)}, {"intent": dict(lens, output=3)},
                  {"intent": dict(lens, usd=0.2)}, {"intent": dict(lens, usd=None)}]
        for split in splits:
            self.review(1, "T-0001", ["intent"], tokens=(7, 2, 1, 0), per_lens=split)
        self.review(1, "T-0002", ["intent"], tokens=(7, 2, 1, 0), per_lens={"intent": lens})
        row, = self.rows("--window", "2")["days"]
        self.assertEqual(row["unattributed_runs"], len(splits))
        self.assertEqual(row["tokens"], 10 * (len(splits) + 1))
        self.assertEqual(row["per_lens"], {"intent": dict(usd=0.1, tokens=10, runs=1, unpriced_runs=0)})

    def test_review_cost_per_lens_malformed_run_counters_cannot_silently_match_a_split(self):
        self.review(1, "T-0001", ["intent"], tokens=(True, 2, 1, 0),
                    per_lens={"intent": dict(usd=0.1, input=1, output=2, cache_read=1, cache_creation=0)})
        row, = self.rows("--window", "2")["days"]
        self.assertEqual(row["tokens"], 3)
        self.assertEqual(row["per_lens"], {})
        self.assertEqual(row["unattributed_runs"], 1)

    def test_review_cost_per_lens_allows_microdollar_rounding_and_sums_same_day_repeats(self):
        lens = dict(usd=0.000001, input=1, output=1, cache_read=0, cache_creation=0)
        for _ in range(2):
            self.review(1, "T-0001", ["intent", "edge"], usd=0.000001, tokens=(2, 2, 0, 0),
                        per_lens={"intent": lens, "edge": lens})
        report = self.rows("--window", "2")
        self.assertEqual(report["total"]["per_lens"]["intent"],
                         dict(runs=2, tokens=4, usd=0.000002, unpriced_runs=0))
        self.assertEqual(report["days"][0]["unattributed_runs"], 0)

    def test_review_cost_per_lens_exact_rounding_boundary_and_malformed_names(self):
        names = ["intent", "edge", "operator"]
        parts = {n: dict(usd=0.1, input=1, output=0, cache_read=0, cache_creation=0) for n in names}
        data = dict(lenses=names, per_lens=parts, input=3, output=0, cache_read=0, cache_creation=0)
        for malformed in (None, "intent", 3, ["intent", {}, "operator"], ["intent", ["edge"], "operator"],
                          ["intent", "intent", "operator"], ["intent", "unknown", "operator"]):
            with self.subTest(lenses=malformed):
                self.assertFalse(measure._review_split(dict(data, usd=0.3, lenses=malformed)))
        # Half a microdollar per independently rounded amount. Three lenses plus their total allow exactly two.
        for price in (0.299998, 0.300002):
            self.assertEqual(set(measure._review_split(dict(data, usd=price))), set(names))
        for price in (0.299997, 0.300003):
            self.assertFalse(measure._review_split(dict(data, usd=price)))

    def test_review_cost_reads_what_the_audit_writer_writes(self):
        with c.lock(self.p.dir):
            c.log_event(self.p, "review_cost", task="T-0001", data={
                "model": "sonnet", "lenses": ["intent", "edge"], "usd": 0.25, "input": 10, "output": 5,
                "cache_read": 3, "cache_creation": 2})
        d = self.rows()["days"]
        self.assertEqual((len(d), d[0]["lenses"], d[0]["tokens"], d[0]["usd"]), (1, 2, 20, 0.25))


def stamp(at):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at))


class CpuPerLane(ForemanTestCase):
    """T-5736: `sampo measure cpu-per-lane`: core-minutes per merged lane for each recent UTC day, split by where the CPU went,
    from the records that already exist: run records (held_s by kind), close_steps and lane_landed in the ledger, the cost
    cache and the transcripts. A scratch project; the machine's total and the transcript scan are patched."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()
        today = self.now - self.now % 86400
        self.d1 = today - 86400 + 12 * 3600  # yesterday noon, UTC
        self.d0 = today + 3600  # today 01:00 (the fixture never reads past `now` unless the clock is early)
        cache = os.path.join(self.tmp, "xdg")
        patches = [mock.patch.dict(os.environ, {"XDG_CACHE_HOME": cache}),
                   mock.patch.object(measure, "machine_core_s_per_day", return_value=6000.0),
                   mock.patch.object(measure, "turns_by_day", side_effect=lambda p, days, now=None: {
                       time.strftime("%Y-%m-%d", time.gmtime(self.d1)): 40}),
                   mock.patch.object(cost, "cache_as_is", return_value=({"T-0001": 1000, "T-0002": 3000}, 1.0))]
        for x in patches:
            x.start()
            self.addCleanup(x.stop)

    def log(self, at, event, task=None, data=None):
        with mock.patch.object(c, "now", return_value=stamp(at)):
            c.log_event(self.p, event, task=task, data=data)

    def run_rec(self, at, held, kind="normal"):
        import run
        common = os.path.realpath(c._git(self.repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
        # named for when its run ended, as the runner names it: measure's cover reads the names, so a record named "now" for a
        # run yesterday made yesterday unknown
        with mock.patch.object(run.time, "time_ns", return_value=int(at * 1e9)):
            run.record_run(common, {"t": at, "started": at - 10, "seconds": 10.0, "waited_s": 0.0, "held_s": held, "kind": kind})

    def fixture(self):
        """Yesterday: 2 lanes landed; 600 s of builder tests, 300 s of a close's run, 1200 s of gates, 900 s of the behind
        suite: 3000 core-s of the machine's 6000."""
        self.log(self.d1, "lane_landed", data={"tasks": ["T-0001", "T-0002"]})
        self.run_rec(self.d1 + 100, 600.0)
        self.run_rec(self.d1 + 3000, 300.0)
        self.log(self.d1 + 3010, "close_steps", task="T-0001", data={"s": 100.0, "steps": {"record": 90.0, "other": 10.0}})
        self.run_rec(self.d1 + 5000, 1200.0, "priority")
        self.run_rec(self.d1 + 6000, 900.0, "low")

    def day(self, rep, at=None):
        d = time.strftime("%Y-%m-%d", time.gmtime(self.d1 if at is None else at))
        return next(x for x in rep["days"] if x["day"] == d)

    def test_cpu_per_lane_splits_the_day_by_where_the_core_seconds_went(self):
        self.fixture()
        rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        d = self.day(rep)
        self.assertEqual(d["lanes"], 2)
        self.assertEqual(d["core_min_per_lane"], 25.0)  # 3000 core-s over 2 lanes
        self.assertEqual(d["core_min"], {"tests": 10.0, "closes": 5.0, "gates": 20.0, "behind": 15.0, "builds": None,
                                         "hooks": None, "unattributed": 50.0})
        self.assertEqual(d["share_pct"]["unattributed"], 50.0)
        self.assertEqual(d["share_pct"]["gates"], 20.0)
        self.assertEqual((d["turns_per_lane"], d["tokens_per_change"]), (20.0, 2000))  # J-12/T-7149: the cost cache's figure
        self.assertEqual(rep["largest"], {"name": "gates", "share_pct": 20.0})  # a pipeline part, never unattributed
        self.assertEqual(rep["total_source"], "uptime average")

    def test_cpu_per_lane_a_day_with_no_lane_has_no_per_lane_number(self):
        self.fixture()
        self.run_rec(self.d1 - 86400, 100.0)  # two days back: a run, no landing
        d = self.day(measure.cpu_per_lane(self.p, 3, now=self.now), self.d1 - 86400)
        self.assertEqual((d["lanes"], d["core_min_per_lane"]), (0, None))

    def test_cpu_per_lane_without_a_machine_total_says_unattributed_is_unknown(self):
        self.fixture()
        with mock.patch.object(measure, "machine_core_s_per_day", return_value=None):
            rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        d = self.day(rep)
        self.assertIsNone(d["core_min"]["unattributed"])
        self.assertEqual(rep["largest"]["name"], "gates")
        self.assertIsNone(rep["total_source"])

    def test_cpu_per_lane_prints_each_day_and_json_gives_the_same(self):
        self.fixture()
        out = self.fm("measure", "cpu-per-lane", "--window", "3").stdout
        self.assertIn("core-min per lane", out)
        self.assertIn(time.strftime("%Y-%m-%d", time.gmtime(self.d1)), out)
        for word in ("tests", "closes", "gates", "behind", "unattributed", "turns", "tokens"):
            self.assertIn(word, out)
        got = json.loads(self.fm("measure", "cpu-per-lane", "--window", "3", "--json").stdout)
        self.assertEqual(got["name"], "cpu-per-lane")
        self.assertEqual(self.day(got)["core_min_per_lane"], 25.0)
        self.assertEqual(got["largest"]["name"], "gates")

    def test_cpu_per_lane_builds_and_hooks_are_named_unrecorded_not_hidden(self):
        self.fixture()
        rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        d = self.day(rep)
        self.assertIsNone(d["share_pct"]["builds"])  # no record of their CPU: null, never a made-up share
        self.assertIsNone(d["share_pct"]["hooks"])
        self.assertIsNone(d["core_min"]["builds"])
        self.assertIsNone(d["core_min"]["hooks"])
        self.assertEqual(rep["unrecorded"], ["builds", "hooks"])  # the JSON names them too, not only the text
        out = self.fm("measure", "cpu-per-lane", "--window", "3").stdout
        self.assertIn("builds and hooks are not recorded (inside unattributed)", out)

    def test_cpu_per_lane_a_run_record_with_an_out_of_range_t_is_skipped_not_a_traceback(self):
        import json
        self.fixture()
        folder = measure.runs_folder(self.repo)
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "00000000000000000001-9.json"), "w", encoding="utf-8") as f:
            json.dump({"t": 1e300, "held_s": 100.0, "kind": "normal"}, f)  # time.gmtime(1e300) overflows: must be skipped
        with open(os.path.join(folder, "00000000000000000002-9.json"), "w", encoding="utf-8") as f:
            json.dump({"t": -1e300, "held_s": 100.0, "kind": "normal"}, f)
        rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        self.assertEqual(self.day(rep)["core_min"]["tests"], 10.0)  # the fixture's 600 core-s only

    def test_cpu_per_lane_a_run_held_past_any_real_run_is_junk_not_a_trend_overflow(self):
        self.fixture()
        d2 = self.d1 - measure.DAY
        self.log(d2, "lane_landed", data={"tasks": ["T-0004"]})
        self.run_rec(d2 + 100, 300.0)
        self.run_rec(d2 + 200, 1.7e308)  # finite, so _isnum takes it; no real run holds this long: skipped, not summed
        rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        self.assertEqual(self.day(rep, at=d2)["core_min_per_lane"], 5.0)  # 300 core-s over 1 lane
        self.assertEqual(rep["trend"], {"direction": "up", "pct": 400})  # 5 then 25 core-min per lane

    def test_cpu_per_lane_is_listed_by_the_usage_error(self):
        got = self.fm("measure", "nope", check=False)
        self.assertIn("cpu-per-lane", got.stderr)

    def test_cpu_per_lane_status_one_line_with_trend_and_largest_share(self):
        self.fixture()
        self.log(self.d0, "lane_landed", data={"tasks": ["T-0003"]})
        self.run_rec(self.d0 + 10, 600.0)  # today: 10 core-min for the one lane, the day before 25
        targets.refresh(self.p, now=self.now, force=True)
        line = measure.status_line(self.p)
        self.assertEqual(len(line.splitlines()), 1)
        self.assertIn("core-min/lane", line)
        largest = measure.cpu_per_lane(self.p, 7, now=self.now)["largest"]
        self.assertIn(f"largest {largest['name']} {largest['share_pct']:g}%", line)  # the report's largest pipeline share
        self.assertNotEqual(largest["name"], "unattributed")
        self.assertRegex(line, r"(down|up|flat)")
        self.fm("task", "new", "Anything", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step", "s")
        status = self.fm("status", env={"FOREMAN_SENTINEL": "off"}).stdout
        self.assertIn(line, status)

    def test_cpu_per_lane_status_the_target_ranking_reads_the_largest_share(self):
        self.fixture()
        targets.refresh(self.p, now=self.now, force=True)
        row = next(r for r in targets.evaluate(self.p, now=self.now) if r["name"] == "cpu_per_lane")
        self.assertIsNotNone(row["actual"])
        self.assertIn("largest share: gates 20%", row["note"])
        self.assertEqual(targets.largest_cpu_share(self.p), ("gates", 20.0))
        # the ranking's input: the row carries the share, and the filed title (what the pick reads) names it
        self.assertEqual(row["largest"], ("gates", 20.0))
        self.assertIn("; largest share: gates 20%", targets.title(row))

    def test_cpu_per_lane_title_names_the_largest_share_only_for_its_row(self):
        row = {"name": "cpu_per_lane", "actual": 200.0, "target": 120, "unit": "core-min", "provisional": True,
               "largest": ("gates", 20.0), "note": "largest share: gates 20%"}
        self.assertIn("; largest share: gates 20%", targets.title(row))
        self.assertNotIn("largest share", targets.title({**row, "name": "tokens_per_change"}))
        self.assertNotIn("largest share", targets.title({**row, "largest": None}))

    def test_cpu_per_lane_takes_no_max_or_min(self):
        self.fixture()
        r = self.fm("measure", "cpu-per-lane", "--max", "5", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no --max or --min", r.stderr)

    def test_cpu_per_lane_today_is_scaled_to_the_hours_so_far(self):
        self.log(self.d0, "lane_landed", data={"tasks": ["T-0003"]})
        self.run_rec(self.d0 + 10, 600.0)
        now = self.d0 + 3600  # 02:00 UTC: 2/24 of the machine's 6000 core-s, not the whole day
        today = time.strftime("%Y-%m-%d", time.gmtime(now))
        d = next(x for x in measure.cpu_per_lane(self.p, 1, now=now)["days"] if x["day"] == today)
        self.assertEqual(d["seconds"]["unattributed"], 0.0)

    def test_header_status_and_json_show_the_days_in_the_cpu_denominator(self):
        self.fixture()
        rep = measure.cpu_per_lane(self.p, 7, now=self.now)
        first, last = (time.strftime("%Y-%m-%d", time.gmtime(at)) for at in (self.d1, self.now))
        self.assertEqual(rep["coverage"], {"days": 2, "first": first, "last": last})
        for line in (measure._cpu_text(rep).splitlines()[0], measure.status_text(rep)):
            self.assertIn("2/7 days", line)
            self.assertIn(first, line)
            self.assertIn(last, line)
        self.assertEqual((rep["lanes"], rep["core_min_per_lane"]), (2, 25.0))

    def test_lanes_with_no_records_are_visible_as_unmeasured_in_status(self):
        self.log(self.d1, "lane_landed", data={"tasks": ["T-0001"]})
        rep = measure.cpu_per_lane(self.p, 7, now=self.now)
        self.assertIsNone(rep["core_min_per_lane"])
        self.assertNotIn("no lane landed", measure._cpu_text(rep))
        targets.refresh(self.p, now=self.now, force=True)
        self.assertNotIn("cpu_per_lane", targets._values(self.p))
        self.assertIn("0/7 days", measure.status_line(self.p))
        self.assertIn("n/a", measure.status_line(self.p))

    def test_cpu_per_lane_a_day_whose_run_records_were_pruned_is_unmeasured_not_zero(self):
        self.fixture()
        with mock.patch.object(measure, "RUNNER_KEEP", 2):  # the runner kept only the newest two: yesterday's start is gone
            rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        d = self.day(rep)
        self.assertFalse(d["covered"])
        self.assertEqual((d["lanes"], d["core_min_per_lane"]), (2, None))
        self.assertIsNone(rep["core_min_per_lane"])
        self.assertIsNone(rep["largest"])

    def test_a_fresh_run_cache_is_unknown_before_its_first_record_not_zero(self):
        self.log(self.d1, "lane_landed", data={"tasks": ["T-0001"]})
        self.run_rec(self.d1 + 100, 600.0)  # the only record: fewer than RUNNER_KEEP, so the runner pruned nothing after it
        rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        before = self.day(rep, at=self.d1 - measure.DAY)
        self.assertFalse(before["covered"], "a day before the cache's first record is unknown, not zero CPU")
        self.assertTrue(self.day(rep)["covered"], "the day the first record is in is known")

    def test_existing_records_no_sampler_runs_and_nothing_new_is_written(self):
        self.fixture()
        before = sorted(os.listdir(self.p.dir))
        boom = mock.Mock(side_effect=AssertionError("a new sampler ran"))
        with mock.patch.object(cpu, "sample", boom), mock.patch.object(cpu, "remember", boom):
            rep = measure.cpu_per_lane(self.p, 3, now=self.now)
        self.assertEqual(self.day(rep)["lanes"], 2)
        self.assertEqual(sorted(os.listdir(self.p.dir)), before)

    def test_existing_records_the_run_folder_is_the_runners_own(self):
        import run
        common = os.path.realpath(c._git(self.repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
        self.assertEqual(measure.runs_folder(self.repo), run.runs_dir(common))

    def test_existing_records_junk_in_them_is_skipped(self):
        self.fixture()
        folder = measure.runs_folder(self.repo)
        for name, text in (("00000000000000000001-1.json", "{not json"), ("00000000000000000002-2.json", "[1]"),
                           ("00000000000000000003-3.json", '{"t": "x", "held_s": "y", "kind": 5}')):
            with open(os.path.join(folder, name), "w") as f:
                f.write(text)
        self.log(self.d1, "close_steps", data={"s": "long", "steps": 3})
        self.assertEqual(self.day(measure.cpu_per_lane(self.p, 3, now=self.now))["core_min_per_lane"], 25.0)

    def test_existing_records_an_unreadable_run_folder_is_unknown_not_zero(self):
        self.fixture()
        gone = os.path.join(self.repo, "no-run-folder-here")
        with mock.patch.object(measure, "runs_folder", return_value=gone):
            day = self.day(measure.cpu_per_lane(self.p, 3, now=self.now))
        self.assertFalse(day["covered"], "a day whose run records can't be read has no CPU known: n/a, not 0")
        self.assertIsNone(day["core_min_per_lane"])

    def test_existing_records_the_machine_total_is_the_busy_clock_over_the_uptime(self):
        proc = os.path.join(self.tmp, "proc")
        os.makedirs(proc)
        with open(os.path.join(proc, "stat"), "w") as f:
            f.write("cpu  100 0 100 1000 0 0 0 0\n")  # user nice system idle iowait irq softirq steal: busy = 200 ticks
        with open(os.path.join(proc, "uptime"), "w") as f:
            f.write("3600.0 1.0\n")
        self.assertAlmostEqual(REAL_MACHINE(proc), 200 / cpu.TICK / 3600 * 86400)
        os.remove(os.path.join(proc, "uptime"))
        self.assertIsNone(REAL_MACHINE(proc), "no uptime: no machine total, so unattributed is unknown")

    def test_existing_records_turns_are_the_main_sessions_replies_per_day(self):
        claude = self.safe_config_dir()  # T-6020 hygiene rule: never a config dir under /tmp
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": claude}):
            folder = cost.transcripts_dir(self.p.root)
            os.makedirs(os.path.join(folder, "subagents"))
            lines = [{"type": "assistant", "timestamp": stamp(self.d1), "message": {"id": "m1", "role": "assistant",
                      "content": [{"type": "text", "text": "a"}], "usage": {"input_tokens": 1, "output_tokens": 1}}},
                     {"type": "assistant", "timestamp": stamp(self.d1 + 60), "message": {"id": "m2", "role": "assistant",
                      "content": [{"type": "text", "text": "b"}], "usage": {"input_tokens": 1, "output_tokens": 1}}},
                     {"type": "user", "timestamp": stamp(self.d1 + 120), "message": {"role": "user", "content": "typed"}}]
            with open(os.path.join(folder, "main.jsonl"), "w") as f:
                f.write("".join(json.dumps(x) + "\n" for x in lines))
            with open(os.path.join(folder, "subagents", "side.jsonl"), "w") as f:  # a subagent's reply is not a main turn
                f.write(json.dumps(lines[0]) + "\n")
            got = REAL_TURNS(self.p, 3, now=self.now)
        self.assertEqual(got, {time.strftime("%Y-%m-%d", time.gmtime(self.d1)): 2})

    def test_existing_records_turns_count_the_project_family_without_opening_subagents(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.safe_config_dir()}):
            base = cost.transcripts_dir(self.p.root)
            roots = [base, base + "-lanes-T-42", base + "--claude-worktrees-scratch", base + "-lanes-tool"]
            for i, root in enumerate(roots):
                os.makedirs(os.path.join(root, "session", "subagents"))
                for path in ("main.jsonl", os.path.join("session", "subagents", "child.jsonl")):
                    with open(os.path.join(root, path), "w") as f:
                        row = {"type": "assistant", "timestamp": stamp(self.d1),
                               "message": {"id": f"{i}-{path}", "usage": {"input_tokens": 5}}}
                        f.write((json.dumps(row) + "\n") * 2)  # repeated usage blocks are one reply
            self.assertEqual(sum(REAL_TURNS(self.p, 3, now=self.now).values()), 3)
            os.symlink(roots[-1], base + "-lanes-T-43")
            os.symlink(os.path.join(roots[-1], "main.jsonl"), os.path.join(base, "elsewhere.jsonl"))
            with mock.patch("builtins.open", wraps=open) as opened:
                got = REAL_TURNS(self.p, 3, now=self.now)
            seen = [call.args[0] for call in opened.call_args_list if str(call.args[0]).endswith(".jsonl")]
            self.assertEqual(got, {time.strftime("%Y-%m-%d", time.gmtime(self.d1)): 3})
            self.assertCountEqual(seen, [os.path.join(root, "main.jsonl") for root in roots[:3]])

    def test_existing_records_turns_count_a_codex_session_of_the_project_too(self):
        """T-13535: the turns a lane burned are Codex's, Gemini CLI's and opencode's replies as well as Claude Code's."""
        claude, codex = self.safe_config_dir(), os.path.join(self.tmp, "codex-home")
        ts = stamp(self.d1)
        rollout = [{"timestamp": ts, "type": "session_meta", "payload": {"id": "cx1", "cwd": self.p.root}},
                   {"timestamp": ts, "type": "event_msg", "payload": {"type": "token_count", "info": {"last_token_usage": {
                       "input_tokens": 1000, "cached_input_tokens": 600, "output_tokens": 50, "total_tokens": 1050}}}}]
        path = os.path.join(codex, "sessions", "2026", "12", "09", "rollout-cx1.jsonl")
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.write("".join(json.dumps(x) + "\n" for x in rollout))
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": claude, "CODEX_HOME": codex}):
            got = REAL_TURNS(self.p, 3, now=self.now)
        self.assertEqual(got, {time.strftime("%Y-%m-%d", time.gmtime(self.d1)): 1})

    def pipeline_task(self):
        with open(os.path.join(self.repo, "MASTER.md"), "w") as f:  # the close's self docs gate: trunk's map names the module
            f.write("# Map\n\n- sampo/train\n")
        subprocess.run(["git", "-C", self.repo, "add", "MASTER.md"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "the module map"], check=True)
        tid = self.fm_json("task", "new", "Speed the gate", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "plugin/lib/sampo/train.py")["id"]
        self.fm("focus", tid)
        folder = os.path.join(self.repo, "plugin", "lib", "sampo")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "train.py"), "w") as f:
            f.write("X = 1\n")
        return tid

    def test_gain_on_close_a_pipeline_task_carries_a_measured_gain_with_before_and_after(self):
        d_before = self.d1 - 86400
        self.log(d_before, "lane_landed", data={"tasks": ["T-0001"]})
        self.run_rec(d_before + 100, 3000.0)  # 50 core-min for its one lane
        tid = self.pipeline_task()
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("not measurable yet", c.find_brief(self.p, tid).section("Measured gain") or "")  # at close: pre-fix
        # the real order: the fix lands after its close; the landing records the lane and re-measures the gain (T-5736 review)
        from sampo import lanes
        landed_at = time.time()  # after the task was made: the fix's own lane landed then
        self.run_rec(landed_at, 1200.0)  # the landing day: in neither side
        lanes.log_landed(self.p, tid, "1" * 40, "2" * 40)
        # the landing day is mixed (pre-fix hours before the landing), so it is in neither side: no after side yet
        self.assertIn("not measurable yet", c.find_brief(self.p, tid).section("Measured gain") or "")
        # the day after the landing: a lane lands on the fixed pipeline, and the next landing's re-measure reads it
        next_day = landed_at - landed_at % 86400 + 86400 + 3600
        self.log(next_day, "lane_landed", data={"tasks": ["T-0003"]})
        self.run_rec(next_day + 10, 1200.0)
        measure.regain(self.p, tid, now=next_day + 86400)
        gain = c.find_brief(self.p, tid).section("Measured gain") or ""
        self.assertIn("50.0", gain)
        self.assertIn("20.0", gain)
        self.assertIn("core-min per lane", gain)

    def landed_before(self):  # T-14885: the lock is taken only when a window holds a landed lane's run record
        self.log(self.d1 - 86400, "lane_landed", data={"tasks": ["T-0001"]})
        self.run_rec(self.d1 - 86400 + 100, 3000.0)

    def test_gain_on_close_a_busy_lock_drops_the_re_measure_and_the_landing_goes_on(self):
        self.landed_before()
        tid = self.pipeline_task()
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.run_rec(time.time(), 1200.0)
        from sampo import lanes
        with c.lock(self.p.dir), mock.patch.object(measure, "REGAIN_LOCK_S", 0.05):  # a train holds the lock: every try waits, then the landing goes on
            lanes.log_landed(self.p, tid, "1" * 40, "2" * 40)  # must not raise
        self.assertIn("not measurable yet", c.find_brief(self.p, tid).section("Measured gain") or "")
        self.assertTrue(any(e.get("task") == tid for e in c.ledger_events(self.p, ["gain_failed"])))

    def test_gain_on_close_a_landing_whose_lane_has_no_record_keeps_the_line(self):  # T-7074: no record, no gain, no failure
        tid = self.pipeline_task()
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        from sampo import lanes
        lanes.log_landed(self.p, tid, "1" * 40, "2" * 40)  # no run record in either window: nothing to re-measure
        self.assertIn("not measurable yet", c.find_brief(self.p, tid).section("Measured gain") or "")
        self.assertFalse(any(e.get("task") == tid for e in c.ledger_events(self.p, ["gain_failed"])))

    def test_gain_on_close_a_busy_lock_is_tried_again_and_the_re_measure_lands(self):
        self.landed_before()
        tid = self.pipeline_task()
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.run_rec(time.time(), 1200.0)
        real, busy = c.lock, []

        def held_once(directory, timeout=5.0):  # the first try at the re-measure's wait finds the lock held, the next is free
            if timeout == measure.REGAIN_LOCK_S and not busy:
                busy.append(timeout)
                raise c.LockTimeout("held")
            return real(directory, timeout=timeout)
        with mock.patch.object(c, "lock", side_effect=held_once), mock.patch.object(measure, "REGAIN_LOCK_S", 0.05):
            self.assertTrue(measure.regain(self.p, tid, now=self.now), "a busy try is waited out again, not given up")
        self.assertEqual(len(busy), 1)

    def test_gain_on_close_a_failed_measure_is_logged_and_the_close_goes_on(self):
        from sampo import cli
        tid = self.pipeline_task()
        b = c.find_brief(self.p, tid)
        with mock.patch.object(measure, "gain", side_effect=RuntimeError("boom")):
            self.assertIsNone(cli._close_gain(self.p, b), "a measurement never fails a close: no gain line, no raise")
        self.assertTrue(any(e.get("task") == tid for e in c.ledger_events(self.p, ["gain_failed"])))

    def test_gain_on_close_the_after_side_starts_on_the_day_the_fix_landed(self):
        tid = self.pipeline_task()
        b = c.find_brief(self.p, tid)
        start = measure._epoch(b.meta["created"]) // 86400 * 86400  # the made day
        landed = start + 86400  # the fix's lane landed the day after it was made
        with mock.patch.object(measure, "_landed_day", return_value=landed), \
                mock.patch("sampo.infra.touched", return_value=["plugin/lib/sampo/train.py"]):
            g = measure.gain(self.p, b, now=self.now)
        # the landing day is mixed (pre-fix hours, then the fix): it is in neither side; after starts the day after it
        self.assertEqual(g["after"]["first"], measure._day(landed + 86400), "the landing day is not after")
        self.assertEqual(g["before"]["last"], measure._day(start), "the made day is still before, up to the landing day")

    def test_gain_on_close_before_the_fix_lands_the_after_side_has_no_numbers(self):
        tid = self.pipeline_task()
        b = c.find_brief(self.p, tid)
        with mock.patch.object(measure, "_landed_day", return_value=None), \
                mock.patch("sampo.infra.touched", return_value=["plugin/lib/sampo/train.py"]):
            g = measure.gain(self.p, b, now=self.now)
        self.assertIsNone(g["after"]["core_min_per_lane"], "pre-fix lanes are not the fix's after")
        self.assertIn("not measurable", measure.gain_line(g))

    def test_gain_on_close_a_task_that_touches_no_pipeline_file_gets_none(self):
        tid = self.fm_json("task", "new", "Plain", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", "notes.txt")["id"]
        self.fm("focus", tid)
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("x\n")
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(c.find_brief(self.p, tid).section("Measured gain"))

    def test_gain_on_close_the_line_says_so_when_a_side_has_no_lane(self):
        d = measure.gain_line({"before": {"lanes": 0, "core_min_per_lane": None}, "after": {"lanes": 1, "core_min_per_lane": 12.0}})
        self.assertIn("Measured gain", d)
        self.assertIn("not measurable", d)


class ProcessTimesBase(ForemanTestCase):
    """T-3471: `sampo measure process-times`: the per-process timing baseline, read from the ledger events and the hook log Sampo
    already writes. A scratch project with hand-written land_train, ship_done, pilot_done, lane_new and task_done events."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def log(self, at, event, task=None, data=None):
        c.log_event(self.p, event, task=task, data=data, ts=stamp(at))

    def hook_line(self, at, total_ms, event="PreToolUse"):
        path = os.path.join(self.home, "state", "logs", "hooks.log")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{stamp(at)} {event} slow hook (ms): start 5 imports 10 guard {total_ms - 15:g} total {total_ms:g}; "
                    f"load per cpu 0.3\n")

    def fixture(self):
        """Oldest first (the ledger is in time order). A landing 40 days ago is outside any window below 40 days."""
        n = self.now
        self.log(n - 40 * 86400, "land_train", data={"land": "L0", "train": 1, "lanes": ["T-0009"], "seconds": 99999.0,
                                                     "at": n - 40 * 86400, "accepted": {}})
        self.log(n - 20000, "lane_new", task="T-0001", data={"path": "w1", "branch": "b1"})
        self.log(n - 18000, "lane_new", task="T-0002", data={"path": "w2", "branch": "b2"})
        self.log(n - 16400, "task_done", task="T-0001", data={})  # 3600 s after its lane_new
        self.log(n - 10800, "task_done", task="T-0002", data={})  # 7200 s
        for i, secs in enumerate((600.0, 1200.0, 1800.0)):
            self.log(n - 9000 + i, "land_train", data={"land": f"L{i}", "train": 1, "lanes": ["T-0001"], "seconds": secs,
                                                       "at": n - 9000, "accepted": {}})
        self.log(n - 8000, "land_train", data={"land": "Lx", "train": 1, "lanes": [], "seconds": "junk", "at": n - 8000})
        self.log(n - 8000 + 1, "land_train", data={"land": "Ly", "train": 1, "lanes": [], "seconds": -5, "at": n - 8000})
        self.log(n - 7000, "ship_done", task="T-0001", data={"exit": 0, "start": n - 7100, "end": n - 7000, "seconds": 100.0})
        self.log(n - 6000, "ship_done", task="T-0001", data={"exit": 1, "start": n - 6300, "end": n - 6000, "seconds": 300.0})
        self.log(n - 5000, "pilot_done", task="T-0001", data={"outcome": "ok", "rounds": 1, "why": "", "seconds": 50.0})
        self.log(n - 4000, "pilot_done", task="T-0002", data={"outcome": "ok", "rounds": 1, "why": "", "seconds": 70.0})
        self.hook_line(n - 3000, 1500.0)
        self.hook_line(n - 2000, 2500.0, "Stop")
        self.hook_line(n - 40 * 86400, 9000.0)  # out of the window

    def rows(self, *extra):
        got = json.loads(self.fm("measure", "process-times", "--json", *extra).stdout)
        return got, {r["name"]: r for r in got["processes"]}


class ProcessTimes(ProcessTimesBase):
    def test_every_process_lists_its_count_median_and_p90_in_seconds(self):
        self.fixture()
        got, by = self.rows("--window", "7")
        self.assertEqual(got["name"], "process-times")
        self.assertEqual((by["landing"]["count"], by["landing"]["median_s"], by["landing"]["total_s"]), (3, 1200.0, 3600.0))
        self.assertEqual(by["landing"]["p90_s"], 1800.0)
        self.assertEqual((by["ship"]["count"], by["ship"]["median_s"]), (2, 200.0))
        self.assertEqual((by["pilot review"]["count"], by["pilot review"]["median_s"]), (2, 60.0))
        self.assertEqual((by["builder lifecycle"]["count"], by["builder lifecycle"]["median_s"]), (2, 5400.0))
        self.assertEqual((by["per-tool-call hooks"]["count"], by["per-tool-call hooks"]["median_s"]), (2, 2.0))

    def test_rows_are_ranked_slowest_median_first_and_unmeasured_ones_follow(self):
        self.fixture()
        got, _ = self.rows("--window", "7")
        names = [r["name"] for r in got["processes"]]
        self.assertEqual(names[:5], ["builder lifecycle", "landing", "ship", "pilot review", "per-tool-call hooks"])
        measured = [r["median_s"] for r in got["processes"] if r["measured"]]
        self.assertEqual(measured, sorted(measured, reverse=True))
        self.assertTrue(all(not r["measured"] for r in got["processes"][5:]))

    def test_a_process_with_no_event_is_unmeasured_and_names_what_is_missing_not_dropped(self):
        self.fixture()
        _, by = self.rows("--window", "7")
        for name in ("test suite", "post-merge verify", "Ward", "state I/O", "model routing", "session-start context",
                     "reviews and audits", "criteria and precheck", "drive and Stop hook", "Kalevala and tower rounds",
                     "moons and cards"):
            self.assertIn(name, by)
            r = by[name]
            self.assertEqual((r["measured"], r["count"], r["median_s"], r["p90_s"], r["total_s"]), (False, 0, None, None, None))
            self.assertTrue(r["missing"], name)

    def test_a_measured_process_with_no_event_in_the_window_is_unmeasured_there(self):
        self.log(self.now - 40 * 86400, "land_train", data={"land": "L0", "train": 1, "lanes": ["T-0009"], "seconds": 5.0,
                                                            "at": self.now - 40 * 86400, "accepted": {}})
        _, by = self.rows("--window", "7")
        self.assertFalse(by["landing"]["measured"])
        self.assertIn("land_train", by["landing"]["missing"])
        _, wide = self.rows("--window", "60")
        self.assertEqual((wide["landing"]["measured"], wide["landing"]["count"]), (True, 1))

    def test_an_event_older_than_the_window_is_left_out_and_junk_seconds_are_skipped(self):
        self.fixture()
        _, by = self.rows("--window", "7")
        self.assertEqual(by["landing"]["count"], 3)  # not the 40-day-old 99999 s, not "junk" or -5
        self.assertEqual(by["per-tool-call hooks"]["count"], 2)  # not the 40-day-old hook line
        _, wide = self.rows("--window", "60")
        self.assertEqual(wide["landing"]["count"], 4)
        self.assertEqual(wide["per-tool-call hooks"]["count"], 3)

    def test_the_text_report_prints_a_line_per_process_and_says_unmeasured(self):
        self.fixture()
        out = self.fm("measure", "process-times", "--window", "7").stdout
        for name in ("landing", "ship", "pilot review", "builder lifecycle", "per-tool-call hooks", "Ward"):
            self.assertIn(name, out)
        self.assertIn("unmeasured", out)
        self.assertLess(out.index("builder lifecycle"), out.index("landing"))

    def test_the_hooks_row_says_it_counts_only_slow_calls(self):
        self.fixture()
        _, by = self.rows("--window", "7")
        self.assertIn("slow", by["per-tool-call hooks"]["note"])

    def test_an_empty_project_still_lists_every_process_as_unmeasured(self):
        got, _ = self.rows()
        self.assertGreaterEqual(len(got["processes"]), 14)
        self.assertTrue(all(not r["measured"] for r in got["processes"]))
        self.assertEqual(self.fm("measure", "process-times", check=False).returncode, 0)

    def test_process_times_is_listed_by_the_usage_error(self):
        got = self.fm("measure", "nope", check=False)
        self.assertIn("process-times", got.stderr)


class ProcessTimesArgs(ProcessTimesBase):
    def test_process_times_takes_no_max_or_min(self):
        for flag in ("--max", "--min"):
            r = self.fm("measure", "process-times", flag, "5", check=False)
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(r.stdout, "")  # a usage error prints no table
            self.assertIn("no --max or --min", r.stderr)

    def test_a_window_of_zero_or_below_is_refused(self):
        for w in ("0", "-1", "-0.5", "nan"):
            r = self.fm("measure", "process-times", "--window", w, check=False)
            self.assertNotEqual(r.returncode, 0, (w, r.stdout, r.stderr))
            self.assertEqual(r.stdout, "")
            self.assertIn("--window", r.stderr)
        r = self.fm("measure", "process-times", "--window", "366", check=False)  # past a year: refused, not an overflow
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("365 at most", r.stderr)


class ProcessTimesPass(ProcessTimesBase):
    def test_every_row_carries_a_pass_brief_ending_with_the_skeptic_instruction(self):
        self.fixture()
        got, _ = self.rows("--window", "7")
        for r in got["processes"]:
            self.assertTrue(r["pass"].rstrip().endswith(measure.SKEPTIC), r["name"])
        self.assertIn("refute", measure.SKEPTIC)
        self.assertIn("ranked tasks", measure.SKEPTIC)
        self.assertIn("measured gain", measure.SKEPTIC)

    def test_a_measured_rows_brief_names_the_process_and_its_median_as_the_baseline(self):
        self.fixture()
        _, by = self.rows("--window", "7")
        brief = by["landing"]["pass"]
        self.assertIn("landing", brief)
        self.assertIn("1200", brief)
        self.assertIn("measure before proposing", brief.lower())

    def test_an_unmeasured_rows_brief_has_no_baseline_and_starts_by_measuring_what_is_missing(self):
        self.fixture()
        _, by = self.rows("--window", "7")
        r = by["Ward"]
        self.assertIn("Ward", r["pass"])
        self.assertIn("no baseline", r["pass"])
        self.assertIn(r["missing"], r["pass"])
        self.assertIn("measure before proposing", r["pass"].lower())


class LandSpeed(Measure):  # T-6463: build to land is a lane's start to its landing, and landings count per day
    locals().update({n: None for n in dir(Measure) if n.startswith("test_")})  # they run in Measure, not again here

    def test_T6463_build_to_land_is_the_median_from_each_lane_start_and_landings_per_day(self):
        t0 = self.now - 3600
        c.log_event(self.p, "lane_start", task="T-1", ts=c.iso(t0))
        c.log_event(self.p, "lane_landed", data={"tasks": ["T-1"]}, ts=c.iso(t0 + 600))
        c.log_event(self.p, "lane_start", task="T-2", ts=c.iso(t0 + 60))
        c.log_event(self.p, "lane_landed", data={"tasks": ["T-2"]}, ts=c.iso(t0 + 1260))
        c.log_event(self.p, "lane_landed", data={"tasks": ["T-3"]}, ts=c.iso(t0 + 1500))  # no start in the ledger
        r = measure.land_speed(self.p, window_days=1, now=self.now)
        self.assertEqual((r["landed"], r["timed"], r["median_s"]), (3, 2, 900.0), r)
        self.assertEqual(r["landed_per_day"], 3.0)
        out = self.fm("cost", "--speed", "--days", "1").stdout  # the same numbers, as sampo cost prints them
        self.assertIn("median 15.0 min from lane start to landing (2 of 3 landed lane(s) timed)", out)
        self.assertIn("3 lane(s) landed per day", out)


class RegainLock(Measure):  # T-14885: regain takes the project lock only when a window has a run record to write
    locals().update({n: None for n in dir(Measure) if n.startswith("test_")})  # they run in Measure, not again here

    def test_T14885_regain_takes_no_lock_when_neither_window_has_a_run_record(self):
        brief = mock.Mock()
        brief.section.return_value = "Measured gain: not measurable yet"
        with mock.patch.object(c, "find_brief", return_value=brief), \
                mock.patch.object(measure, "gain", return_value={"before": {"lanes": 0}, "after": {"lanes": 0}}), \
                mock.patch.object(c, "lock") as lock:
            self.assertFalse(measure.regain(self.p, "T-1"))
        lock.assert_not_called()
        with mock.patch.object(c, "find_brief", return_value=brief), \
                mock.patch.object(measure, "gain", return_value={"before": {"lanes": 2}, "after": {"lanes": 0}}), \
                mock.patch.object(measure, "gain_line", return_value="Measured gain: x"), \
                mock.patch.object(c, "lock") as lock, mock.patch.object(c, "save_brief"):
            self.assertTrue(measure.regain(self.p, "T-1"))
        lock.assert_called_once()
