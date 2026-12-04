"""T-6859: the throughput watchdog (sampo/watchdog.py). Each tick reads one outcome (builder-done to on trunk: the median and
p90 hours, the lanes landed an hour, and the returned lanes not landed, timed as censored hours) and a stage census of the
open work. A regressed outcome names the item stage most items sit in and that stage's fix, and ship beside it. The advice
is checked after a wait: when the action it named ran and the stage did not move, the stage's alarm is raised; an open
alarm is in every tick's note until the count moves. The pure readers are tested on ledger dicts; the tick is tested on a
real project with the lane readers stubbed, and the replay of the 40-lane stall is run through tick()."""
import json
import os
import time
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import watchdog

H = 3600
T0 = 1_800_000_000.0  # a fixed epoch for the pure readers


def ev(kind, task, at, **data):
    return {"event": kind, "ts": c.iso(at), "task": task, "data": data}


def landed(task, at, hours):
    """A lane whose builder returned `hours` before it landed at `at`."""
    return [ev("builder_mark", task, at - hours * H, returned=True), ev("lane_landed", task, at)]


def returned(task, at):
    return ev("builder_mark", task, at, returned=True)


def out(n=5, landed=0, returned_open=0, median_h=3.0, p90_h=10.0, open_median_age_h=None, open_p90_age_h=None,
        open_ids=()):
    """An outcome with the landed hours at median_h and p90_h, and the open lanes' ages (p90 as the median unless given)."""
    return {"n": n, "landed": landed, "returned_open": returned_open, "open_ids": list(open_ids),
            "landed_median_h": median_h, "landed_p90_h": p90_h, "open_median_age_h": open_median_age_h,
            "open_p90_age_h": open_median_age_h if open_p90_age_h is None else open_p90_age_h,
            "open_max_h": open_median_age_h, "per_hour": 0.1, "window_h": 24}


def planned(tid, status="planned"):
    return SimpleNamespace(id=tid, status=status, priority="normal", meta={})


def fake_read(events):
    """A stand-in for watchdog._read: the events of these kinds at or after `since`, as the ledger would give them."""
    def read(p, kinds, since):
        return [e for e in events if e["event"] in kinds and watchdog._at(e["ts"]) >= since]
    return read


class Stubs(ForemanTestCase):
    def patch(self, target, **kw):
        m = mock.patch(target, **kw)
        self.addCleanup(m.stop)
        return m.start()


class Outcome(ForemanTestCase):
    def test_median_p90_and_landed_an_hour_over_the_window(self):
        evs = []
        for i, h in enumerate((2, 4, 6, 30)):
            evs += landed(f"T-{i}", T0 - 2 * H, h)
        o = watchdog.outcome_of(evs, T0)
        self.assertEqual(o["n"], 4)
        self.assertEqual(o["landed_median_h"], 5.0)
        self.assertEqual(o["landed_p90_h"], 30.0)
        self.assertEqual(o["window_h"], 24)
        self.assertEqual(o["landed"], 4)
        self.assertEqual(round(o["per_hour"], 3), round(4 / 24, 3))

    def test_landed_outside_the_window_is_not_counted(self):
        evs = landed("T-old", T0 - 30 * H, 3) + landed("T-new", T0 - 2 * H, 3)
        o = watchdog.outcome_of(evs, T0)
        self.assertEqual(o["n"], 1)
        self.assertEqual(o["landed"], 1)
        self.assertEqual(o["landed_median_h"], 3.0)

    def test_a_lane_with_no_builder_return_is_not_timed(self):
        o = watchdog.outcome_of([ev("lane_landed", "T-9", T0 - H)], T0)
        self.assertEqual(o["n"], 0)
        self.assertIsNone(o["landed_median_h"])
        self.assertIsNone(o["landed_p90_h"])

    def test_returned_lanes_with_no_landing_count_their_hours_so_far(self):
        # the 40-lane stall: 40 returned 6 h ago, none landed. Their censored hours are the median and p90, not n=0.
        evs = [returned(f"T-{i}", T0 - 6 * H) for i in range(40)]
        o = watchdog.outcome_of(evs, T0)
        self.assertEqual(o["n"], 40)
        self.assertEqual(o["landed"], 0)
        self.assertEqual(o["returned_open"], 40)
        self.assertEqual(o["open_median_age_h"], 6.0)
        self.assertEqual(o["open_p90_age_h"], 6.0)
        self.assertEqual(len(o["open_ids"]), 40)
        self.assertEqual(o["per_hour"], 0.0)

    def test_a_closed_task_returned_but_not_landed_is_not_timed(self):
        evs = [returned("T-gone", T0 - 6 * H), returned("T-open", T0 - 6 * H)]
        o = watchdog.outcome_of(evs, T0, closed={"T-gone"})
        self.assertEqual(o["n"], 1)
        self.assertEqual(o["returned_open"], 1)

    def test_a_stalled_outcome_is_a_regression_naming_its_stage(self):
        evs = [returned(f"T-{i}", T0 - 6 * H) for i in range(40)]
        o = watchdog.outcome_of(evs, T0)
        v = watchdog.verdict(o, {"parked": 0, "held": 0, "land": 0, "ship": 0, "idle": 5, "queued": 5})
        self.assertEqual(v["stage"], "idle")
        self.assertEqual(v["count"], 5)

    def test_too_few_returned_lanes_to_judge_a_stall(self):
        evs = [returned(f"T-{i}", T0 - 6 * H) for i in range(2)]
        self.assertIsNone(watchdog.verdict(watchdog.outcome_of(evs, T0), {"idle": 5, "queued": 5}))

    def test_an_open_lane_returned_8_days_ago_is_timed_from_its_brief(self):
        # the 3-lane stall returned 8 days ago: the 7-day ledger read never sees its return, the brief's stamp does
        returns = {f"T-{i}": T0 - 8 * 24 * H for i in range(3)}
        o = watchdog.outcome_of([], T0, returns=returns)
        self.assertEqual(o["n"], 3)
        self.assertEqual(o["returned_open"], 3)
        self.assertEqual(o["open_median_age_h"], 192.0)

    def test_a_closed_brief_return_is_not_timed(self):
        o = watchdog.outcome_of([], T0, closed={"T-1"}, returns={"T-1": T0 - H, "T-2": T0 - H})
        self.assertEqual(o["n"], 1)

    def test_a_landed_lane_keeps_its_first_return_over_a_later_brief_return(self):
        # returned 10 days ago, re-returned an hour ago, landed half an hour ago: timed from the first return, 239.5 h
        evs = [returned("T-1", T0 - 10 * 24 * H), ev("lane_landed", "T-1", T0 - H / 2)]
        o = watchdog.outcome_of(evs, T0, returns={"T-1": T0 - H})
        self.assertEqual(o["landed"], 1)
        self.assertEqual(o["landed_median_h"], 239.5)

    def test_the_landed_hours_and_the_open_backlog_age_are_reported_apart(self):
        # T-8696: 3 lanes landed 1 h after their return; 2 lanes returned 100 h ago and never landed
        evs = [e for i in range(3) for e in landed(f"T-L{i}", T0 - H, 1)] + [returned(f"T-O{i}", T0 - 100 * H) for i in range(2)]
        o = watchdog.outcome_of(evs, T0)
        self.assertEqual(o["landed"], 3)
        self.assertEqual(o["landed_median_h"], 1.0)
        self.assertEqual(o["returned_open"], 2)
        self.assertEqual(o["open_median_age_h"], 100.0)
        self.assertEqual(o["open_p90_age_h"], 100.0)
        self.assertEqual(o["landed_p90_h"], 1.0)
        self.assertEqual(o["open_max_h"], 100.0)

    def test_the_regression_note_names_the_open_backlog_before_the_landed_hours(self):
        evs = [e for i in range(3) for e in landed(f"T-L{i}", T0 - H, 1)] + [returned(f"T-O{i}", T0 - 100 * H) for i in range(2)]
        o = watchdog.outcome_of(evs, T0)
        v = watchdog.verdict(o, {"idle": 0, "queued": 0})
        self.assertIsNotNone(v)
        note = watchdog.throughput_note(o, v)
        self.assertIn("open backlog: 2 lanes returned and not landed, open median age 100.0 h", note)
        self.assertIn("throughput regressed (open backlog):", note, "the half that regressed is named")
        self.assertIn("landed median 1.0 h", note)
        self.assertLess(note.index("open backlog"), note.index("landed median"))
        self.assertNotIn("landed median 100", note)

    def test_the_backlog_note_names_the_stage_holding_its_lanes(self):  # T-8697 review: not the census-wide top
        evs = [e for i in range(3) for e in landed(f"T-L{i}", T0 - H, 1)] + [returned(f"T-O{i}", T0 - 100 * H) for i in range(2)]
        o = watchdog.outcome_of(evs, T0)
        cen = {"parked": 2, "held": 0, "land": 9, "idle": 0, "queued": 0,
               "ids": {"parked": ["T-O0", "T-O1"], "land": [f"T-X{i}" for i in range(9)]}}
        v = watchdog.verdict(o, cen)
        self.assertEqual((v["stage"], v["count"], v["of"]), ("parked", 2, "backlog"), "where its own lanes sit")
        self.assertIn("most of them in stage parked (2)", watchdog.throughput_note(o, v))
        v = watchdog.verdict(o, {"parked": 0, "held": 0, "land": 4, "idle": 0, "queued": 0})
        self.assertEqual((v["stage"], v["of"]), ("land", "census"), "none of its lanes in a stage: the census top")
        self.assertIn("census stage most items sit in: land (4)", watchdog.throughput_note(o, v))
        v = watchdog.verdict(o, {"idle": 0, "queued": 0})
        self.assertIn("no census stage holds items", watchdog.throughput_note(o, v))

    def test_a_landed_only_regression_names_no_open_backlog(self):  # T-8697 review: the open clause rode on any returned_open
        evs = [e for i in range(3) for e in landed(f"T-L{i}", T0 - H, 100)] + [returned(f"T-O{i}", T0 - H) for i in range(2)]
        o = watchdog.outcome_of(evs, T0)
        v = watchdog.verdict(o, {"idle": 0, "queued": 0})
        self.assertIsNotNone(v)
        note = watchdog.throughput_note(o, v)
        self.assertIn("landed median 100.0 h", note)
        self.assertIn("throughput regressed (landed hours):", note)
        self.assertNotIn("open backlog", note)
        self.assertNotIn("census stage", note)


class PilotRepeat(ForemanTestCase):
    def exc(self, tid, why, outcome="exception"):
        return ev("pilot_done", tid, T0 - H, outcome=outcome, why=why)

    def test_three_identical_pilot_exceptions_are_a_repeat(self):
        evs = [self.exc("T-1", "no sampo bin"), self.exc("T-2", "no sampo bin"), self.exc("T-3", "no sampo bin")]
        self.assertEqual(watchdog.pilot_repeats(evs), (3, "T-3", "no sampo bin"))

    def test_two_identical_and_one_different_are_not_a_repeat(self):
        evs = [self.exc("T-1", "a"), self.exc("T-2", "a"), self.exc("T-3", "b")]
        self.assertEqual(watchdog.pilot_repeats(evs), (0, None, ""))

    def test_accepted_pilots_are_not_exceptions(self):
        evs = [self.exc(f"T-{i}", "x", outcome="accepted") for i in range(3)]
        self.assertEqual(watchdog.pilot_repeats(evs), (0, None, ""))


class Bars(ForemanTestCase):
    """The measures past their bars: crossings() over a census dict."""

    def census_of(self, **kw):
        cen = {"parked": 0, "held": 0, "land": 0, "land_wait_h": 0, "ship": 0, "ship_wait_h": 0, "idle": 0,
               "queued": 0, "pilot": 0, "ids": {}}
        cen.update(kw)
        return cen

    def test_a_lane_parked_past_2_hours_crosses_its_bar(self):
        self.assertEqual([g[0] for g in watchdog.crossings(self.census_of(parked=1))], ["parked"])

    def test_a_land_waiting_past_its_bar_crosses_and_a_fresh_one_does_not(self):
        self.assertEqual([g[0] for g in watchdog.crossings(self.census_of(land=2, land_wait_h=30))], ["land"])
        self.assertEqual(watchdog.crossings(self.census_of(land=2, land_wait_h=3)), [])

    def test_a_commit_unshipped_past_its_bar_crosses(self):
        self.assertEqual([g[0] for g in watchdog.crossings(self.census_of(ship=3, ship_wait_h=30))], ["ship"])
        self.assertEqual(watchdog.crossings(self.census_of(ship=3, ship_wait_h=1)), [])

    def test_idle_slots_with_tasks_queued_do_not_cross_a_bar_of_their_own(self):
        # the user's bars are parked lanes and pilot repeats only: idle slots name a stage only when the outcome regressed
        self.assertEqual(watchdog.crossings(self.census_of(idle=2, queued=0)), [])
        self.assertEqual(watchdog.crossings(self.census_of(idle=2, queued=2)), [])

    def test_a_repeated_pilot_exception_crosses(self):
        self.assertEqual([g[0] for g in watchdog.crossings(self.census_of(pilot=3))], ["pilot"])


class Gauges(Stubs):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.patch("sampo.lanes.builders_cap", return_value=2)
        self.patch("sampo.lanes._slots", return_value=([], [], []))
        self.patch("sampo.recover.held", return_value={})
        self.patch("sampo.lanes.awaiting_merge", return_value=["T-w"])
        self.patch("sampo.selfcheck.unshipped_read", return_value=(3, 30 * H))
        self.patch("sampo.lanes.parked", return_value=True)
        self.patch("sampo.lanes._stop", side_effect=lambda b: ("conflict", b.meta["stop_at"], ""))

    def test_census_parked_counts_only_lanes_parked_past_2_hours(self):
        briefs = [SimpleNamespace(id="T-short", status="active", priority="normal",
                                  meta={"lane": "/x", "stop_at": T0 - 600}),
                  SimpleNamespace(id="T-long", status="active", priority="normal",
                                  meta={"lane": "/x", "stop_at": T0 - 3 * H})]
        cen = watchdog.census(self.p, T0, briefs=briefs)
        self.assertEqual(cen["parked"], 1)
        self.assertEqual(cen["ids"]["parked"], ["T-long"])

    def test_census_times_the_oldest_land_wait_and_ship_wait(self):
        briefs = [SimpleNamespace(id="T-w", status="active", priority="normal",
                                  meta={"builder_returned": c.iso(T0 - 30 * H)})]
        cen = watchdog.census(self.p, T0, briefs=briefs)
        self.assertEqual(cen["land"], 1)
        self.assertEqual(cen["land_wait_h"], 30.0)
        self.assertEqual(cen["ship"], 3)
        self.assertEqual(cen["ship_wait_h"], 30.0)


class Verdict(ForemanTestCase):
    def test_regressed_outcome_names_the_stage_and_its_fix(self):
        v = watchdog.verdict(out(n=5, landed=2, median_h=40.0, p90_h=80.0),
                             {"parked": 1, "held": 0, "land": 4, "ship": 2, "idle": 0})
        self.assertEqual(v["stage"], "land")
        self.assertEqual(v["count"], 4)
        self.assertEqual(v["fix"], watchdog.FIXES["land"])

    def test_p90_past_its_bar_is_a_regression(self):
        v = watchdog.verdict(out(median_h=5.0, p90_h=80.0), {"land": 2})
        self.assertIsNotNone(v)
        self.assertEqual(v["stage"], "land")

    def test_ship_is_named_beside_the_stage_never_as_it(self):
        v = watchdog.verdict(out(median_h=40.0), {"parked": 0, "held": 0, "land": 0, "ship": 3, "idle": 0, "queued": 0})
        self.assertIsNone(v["stage"])
        self.assertEqual(v["ship"], 3)

    def test_idle_is_named_only_when_tasks_are_queued(self):
        stalled = out(landed=0, returned_open=5, median_h=None, p90_h=None, open_median_age_h=5.0)
        self.assertIsNone(watchdog.verdict(stalled, {"idle": 2, "queued": 0})["stage"])
        self.assertEqual(watchdog.verdict(stalled, {"idle": 2, "queued": 2})["stage"], "idle")

    def test_an_item_stage_beats_idle(self):
        stalled = out(landed=0, returned_open=5, median_h=None, p90_h=None, open_median_age_h=5.0)
        v = watchdog.verdict(stalled, {"parked": 1, "idle": 2, "queued": 2})
        self.assertEqual(v["stage"], "parked")

    def test_within_the_bars_gives_no_verdict(self):
        self.assertIsNone(watchdog.verdict(out(median_h=3.0, p90_h=10.0),
                                           {"parked": 3, "held": 0, "land": 0, "ship": 0, "idle": 2, "queued": 2}))

    def test_too_few_lanes_to_judge_gives_no_verdict(self):
        self.assertIsNone(watchdog.verdict(out(n=1, median_h=90.0, p90_h=90.0), {"land": 1}))

    def test_an_open_backlog_past_its_median_bar_is_a_regression(self):  # T-8696: the alarm names the backlog itself
        v = watchdog.verdict(out(landed=3, median_h=1.0, p90_h=1.0, returned_open=2, open_median_age_h=100.0),
                             {"land": 0, "idle": 0, "queued": 0})
        self.assertIsNotNone(v)

    def test_an_open_p90_age_past_its_bar_is_a_regression(self):  # T-8697 review: the open p90 is judged too
        v = watchdog.verdict(out(landed=3, median_h=1.0, p90_h=1.0, returned_open=4, open_median_age_h=5.0,
                                 open_p90_age_h=80.0), {"land": 0, "idle": 0, "queued": 0})
        self.assertIsNotNone(v)

    def test_one_old_open_lane_alone_is_no_throughput_regression(self):  # T-8697 review: a crossing's to name, not this
        self.assertIsNone(watchdog.verdict(out(landed=4, median_h=1.0, p90_h=1.0, returned_open=1,
                                               open_median_age_h=25.0), {"land": 1}))

    def test_open_lanes_inside_their_bar_do_not_judge_landed_lanes_within_theirs(self):  # T-8696: judged apart
        self.assertIsNone(watchdog.verdict(out(landed=3, median_h=1.0, p90_h=1.0, returned_open=2,
                                               open_median_age_h=5.0), {"land": 2}))


class Census(Stubs):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_idle_is_the_cap_less_the_working_slots(self):
        self.patch("sampo.lanes.builders_cap", return_value=6)
        self.patch("sampo.lanes._slots", return_value=([object()], [], []))
        self.patch("sampo.recover.held", return_value={})
        self.patch("sampo.selfcheck.unshipped_read", return_value=None)
        cen = watchdog.census(self.p, T0, briefs=[])
        self.assertEqual(cen["idle"], 5)

    def test_held_counts_only_open_tasks(self):
        self.patch("sampo.lanes.builders_cap", return_value=2)
        self.patch("sampo.lanes._slots", return_value=([], [], []))
        self.patch("sampo.recover.held", return_value={"T-1": "why", "T-2": "why"})
        self.patch("sampo.lanes.awaiting_merge", return_value=[])
        self.patch("sampo.selfcheck.unshipped_read", return_value=None)
        briefs = [planned("T-1", status="done"), planned("T-2")]
        self.assertEqual(watchdog.census(self.p, T0, briefs=briefs)["held"], 1)

    def test_queued_counts_planned_tasks_with_no_builder(self):
        self.patch("sampo.lanes.builders_cap", return_value=2)
        self.patch("sampo.lanes._slots", return_value=([], [], []))
        self.patch("sampo.recover.held", return_value={})
        self.patch("sampo.lanes.awaiting_merge", return_value=[])
        self.patch("sampo.selfcheck.unshipped_read", return_value=None)
        briefs = [planned("T-1"), planned("T-2", status="done"), planned("T-3")]
        self.assertEqual(watchdog.census(self.p, T0, briefs=briefs)["queued"], 2)


class Ticks(Stubs):
    """The tick on a real project. The lane readers are stubbed so each test sets the census it needs."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def stub(self, working=1, cap=6, held=None, merge=(), briefs=(), ship=0):
        self.patch("sampo.lanes._slots", return_value=([object()] * working, [], []))
        self.patch("sampo.lanes.builders_cap", return_value=cap)
        self.patch("sampo.recover.held", return_value=dict(held or {}))
        self.patch("sampo.lanes.awaiting_merge", side_effect=lambda *a, **k: list(merge))
        self.patch("sampo.core.load_briefs", side_effect=lambda *a, **k: list(briefs))
        self.patch("sampo.selfcheck.unshipped_read", return_value=(ship, 30 * H) if ship else None)

    def reads(self, events=()):
        self.patch("sampo.watchdog._read", side_effect=fake_read(list(events)))

    def seed(self, st):
        with open(os.path.join(self.p.dir, "watchdog.json"), "w", encoding="utf-8") as f:
            json.dump(st, f)

    def test_replay_40_returned_lanes_unlanded_6h_names_idle(self):
        # today's shape: 40 lanes returned and none landed for 6 h, cap 6 with 1 working, 5 tasks queued
        for i in range(40):
            c.log_event(self.p, "builder_mark", task=f"T-{i}", data={"returned": True})
        self.stub(working=1, cap=6, briefs=[planned(f"T-P{i}") for i in range(5)])
        st = watchdog.tick(self.p, time.time() + 6 * H)
        self.assertEqual(st["outcome"]["landed"], 0)
        self.assertEqual(st["outcome"]["returned_open"], 40)
        self.assertAlmostEqual(st["outcome"]["open_median_age_h"], 6.0, delta=0.01)
        self.assertIn("5 item(s) at idle", " ".join(st["note"]))
        self.assertEqual(st["census"]["idle"], 5)

    def test_a_stall_returned_8_days_ago_is_seen_from_its_brief(self):
        briefs = [SimpleNamespace(id=f"T-{i}", status="active", priority="normal",
                                  meta={"builder_returned": c.iso(T0 - 8 * 24 * H)}) for i in range(3)]
        self.reads([])
        self.stub(working=1, cap=6, briefs=briefs)
        with mock.patch("sampo.cli.mutate"):
            st = watchdog.tick(self.p, T0)
        self.assertEqual(st["outcome"]["n"], 3)
        self.assertEqual(st["outcome"]["returned_open"], 3)
        self.assertIn("regressed", " ".join(st["note"]))

    def pilot_repeat(self, *tasks):
        # three identical pilot exceptions: a crossed measure (idle has no bar of its own since T-6859's review)
        return [ev("pilot_done", t, T0 - H, outcome="exception", why="no sampo bin") for t in tasks]

    def test_a_crossed_stage_hoists_its_open_task_to_the_top_of_the_queue(self):
        self.reads(self.pilot_repeat("T-P0", "T-P1", "T-P2"))
        self.stub(working=1, cap=6, briefs=[planned(f"T-P{i}") for i in range(5)])
        with mock.patch("sampo.cli.mutate") as mut:
            st = watchdog.tick(self.p, T0)
        self.assertEqual(mut.call_args[0][1], "T-P2")
        self.assertEqual(mut.call_args[0][3], "watchdog_hoist")
        self.assertEqual(st["hoisted"]["pilot"], "T-P2")
        b = planned("T-P2")
        mut.call_args[0][2](b)
        self.assertEqual(b.meta["priority"], "urgent")

    def test_a_hoisted_task_still_open_is_the_one_hoisted_again(self):
        self.reads(self.pilot_repeat("T-P0", "T-P1", "T-P2"))
        self.stub(working=1, cap=6, briefs=[planned(f"T-P{i}") for i in range(5)])
        self.seed({"hoisted": {"pilot": "T-P0"}})
        with mock.patch("sampo.cli.mutate") as mut:
            st = watchdog.tick(self.p, T0)
        self.assertEqual(mut.call_args[0][1], "T-P0")
        self.assertEqual(st["hoisted"]["pilot"], "T-P0")

    def test_an_urgent_task_is_not_mutated_again(self):
        self.reads([])
        briefs = [planned(f"T-P{i}") for i in range(5)]
        briefs[0].priority = "urgent"
        self.stub(working=1, cap=6, briefs=briefs)
        with mock.patch("sampo.cli.mutate") as mut:
            watchdog.tick(self.p, T0)
        mut.assert_not_called()

    def test_a_stage_whose_keyed_task_is_closed_hoists_nothing(self):
        # capture_once matches a closed brief by its key: it must not be set urgent, nor reported as at the top
        self.reads([])
        self.stub(working=1, cap=6, briefs=[])
        self.patch("sampo.selfcheck.unshipped_read", return_value=(3, 30 * H))
        closed = SimpleNamespace(id="T-D", status="done", priority="normal", meta={})
        with mock.patch("sampo.cli.mutate") as mut, \
                mock.patch("sampo.eco.capture_once", return_value=(closed, False)):
            st = watchdog.tick(self.p, T0)
        mut.assert_not_called()
        self.assertNotIn("ship", st["hoisted"])
        self.assertNotIn("at the top of the queue", " ".join(st["note"]))
        self.assertIn("no open task to hoist", " ".join(st["note"]))

    def test_a_stage_with_no_open_task_gets_one_new_task_kept_by_its_key(self):
        self.reads([])
        self.stub(working=1, cap=6, briefs=[])
        self.patch("sampo.selfcheck.unshipped_read", return_value=(3, 30 * H))
        with mock.patch("sampo.cli.mutate") as mut, \
                mock.patch("sampo.eco.capture_once", return_value=(planned("T-N"), True)) as cap:
            st = watchdog.tick(self.p, T0)
        self.assertEqual(cap.call_count, 1)
        self.assertIn("ship", cap.call_args.kwargs["key"])
        self.assertEqual(mut.call_args[0][1], "T-N")
        self.assertEqual(st["hoisted"]["ship"], "T-N")

    def test_returns_older_than_48_hours_still_time_the_p90(self):
        # HIGH 2: three lanes landed an hour ago, returned 62, 76 and 92 h before the tick. A 48 h read drops the returns.
        evs = []
        for i, h in enumerate((61, 75, 91)):
            evs += landed(f"T-{i}", T0 - H, h)
        self.reads(evs)
        self.stub(working=1, cap=6)
        st = watchdog.tick(self.p, T0)
        self.assertEqual(st["outcome"]["n"], 3)
        self.assertEqual(st["outcome"]["landed_p90_h"], 91.0)
        self.assertEqual(st["outcome"]["landed_median_h"], 75.0)
        self.assertIn("regressed", " ".join(st["note"]))

    def test_ship_is_named_beside_the_stage_and_idle_is_not_without_queued_tasks(self):
        self.reads([returned(f"T-{i}", T0 - 6 * H) for i in range(3)])
        merged = [object()] * 4
        self.stub(working=1, cap=6, merge=merged, ship=2)
        note = " ".join(watchdog.tick(self.p, T0)["note"])
        self.assertIn("4 item(s) at land", note)
        self.assertIn("2 item(s) at ship", note)
        self.assertNotIn("at idle", note)

    def test_the_regressed_note_for_advice_still_waiting_says_so(self):
        self.reads([returned(f"T-{i}", T0 - 6 * H) for i in range(3)])
        self.stub(working=1, cap=6, briefs=[planned(f"T-P{i}") for i in range(5)])
        first = " ".join(watchdog.tick(self.p, T0)["note"])
        second = " ".join(watchdog.tick(self.p, T0 + watchdog.GAP_S + 1)["note"])
        self.assertIn("5 item(s) at idle", first)
        self.assertIn("watching whether its count moves", second)
        self.assertNotIn("already", second)

    def test_an_open_alarm_is_in_every_tick_until_it_clears(self):
        self.seed({"at": None, "advice": {}, "alarm": {"land": {"count": 3, "at": T0}}, "note": []})
        merged = [object()] * 3
        self.reads([])
        self.stub(merge=merged)
        st1 = watchdog.tick(self.p, T0 + 10)
        self.assertTrue(any("the land alarm is open" in n for n in st1["note"]))
        st2 = watchdog.tick(self.p, T0 + 10 + watchdog.GAP_S)
        self.assertTrue(any("the land alarm is open" in n for n in st2["note"]))
        merged[:] = [object()]
        st3 = watchdog.tick(self.p, T0 + 10 + 2 * watchdog.GAP_S)
        self.assertEqual(st3["note"], [])
        self.assertEqual(st3["alarm"], {})

    def test_a_corrupt_state_file_heals_instead_of_raising_every_tick(self):
        self.seed({"at": "soon", "advice": {"land": {"count": "x", "at": 1}, "bogus": {"count": 1, "at": 1},
                                             "idle": {"count": 2, "at": 5}}, "alarm": "nope", "note": []})
        self.reads([])
        self.stub(working=1, cap=6)
        st = watchdog.tick(self.p, T0)
        self.assertEqual(set(st["advice"]), {"idle"})
        self.assertEqual(st["alarm"], {})

    def test_an_unreadable_state_file_is_empty_state(self):
        with open(os.path.join(self.p.dir, "watchdog.json"), "w", encoding="utf-8") as f:
            f.write("not json")
        self.assertEqual(watchdog.note(self.p, T0), "")
        self.reads([])
        self.stub()
        self.assertIsNotNone(watchdog.tick(self.p, T0))

    def test_tick_writes_the_outcome_and_the_census(self):
        now = time.time()
        self.assertEqual(set(watchdog.tick(self.p, now)["census"]),
                         {"parked", "held", "land", "land_wait_h", "ship", "ship_wait_h", "idle", "queued", "pilot", "ids"})
        with open(os.path.join(self.p.dir, "watchdog.json"), encoding="utf-8") as f:
            st = json.load(f)
        self.assertIn("outcome", st)
        self.assertEqual(set(st["census"]),
                         {"parked", "held", "land", "land_wait_h", "ship", "ship_wait_h", "idle", "queued", "pilot", "ids"})

    def test_a_tick_inside_the_gap_counts_nothing(self):
        now = time.time()
        watchdog.tick(self.p, now)
        self.assertIsNone(watchdog.tick(self.p, now + 60))

    def test_ownerless_lanes_and_landed_only_numbers_ride_the_regressed_note(self):
        # three lanes returned 30 h ago and never landed (a stall), one lane landed in an hour
        evs = [returned(f"T-{i}", T0 - 30 * H) for i in range(3)] + landed("T-L", T0 - 2 * H, 1)
        self.reads(evs)
        briefs = [SimpleNamespace(id="T-1", status="blocked", priority="normal", meta={})]
        self.stub(working=1, cap=6, briefs=briefs)
        self.patch("sampo.lanes.stop_causes", return_value={"T-0": ("stalled", "")})
        with mock.patch("sampo.cli.mutate"):
            st = watchdog.tick(self.p, T0)
        note = "; ".join(st["note"])  # as note() joins them
        self.assertIn("landed median 1.0 h, landed p90 1.0 h", note)
        self.assertIn("owner-less returned lanes: blocked 1 (T-1); dormant 1 (T-2); stalled 1 (T-0)", note)
        self.assertEqual(st["ownerless"]["stalled"], {"n": 1, "ids": ["T-0"]})
        self.assertEqual(st["ownerless"]["dormant"], {"n": 1, "ids": ["T-2"]})

    def test_the_regressed_note_names_every_owner_less_id_not_the_first_four(self):
        # six lanes returned 30 h ago, none landed, no builder alive: all six ids reach the alarm text
        evs = [returned(f"T-{i}", T0 - 30 * H) for i in range(6)]
        self.reads(evs)
        self.stub(working=1, cap=6, briefs=[])
        self.patch("sampo.lanes.stop_causes", return_value={})
        with mock.patch("sampo.cli.mutate"):
            st = watchdog.tick(self.p, T0)
        note = "; ".join(st["note"])
        self.assertIn("dormant 6 (T-0, T-1, T-2, T-3, T-4, T-5)", note)
        self.assertNotIn("...", note)


class AdviceNoEffect(ForemanTestCase):
    """An action Next recommended that ran and left its metric where it was raises the stage's alarm, not a repeat."""

    def test_a_land_that_landed_nothing_raises_the_land_alarm(self):
        st = {"advice": {"land": {"count": 2, "at": T0}}, "alarm": {}}
        watchdog.check_advice(st, {"land": 2}, {"land": True}, T0 + watchdog.WAIT_S + 1)
        self.assertNotIn("land", st["advice"])
        self.assertEqual(st["alarm"]["land"]["count"], 2)

    def test_a_pilot_that_changed_nothing_raises_the_pilot_alarm(self):
        st = {"advice": {"pilot": {"count": 3, "at": T0}}, "alarm": {}}
        watchdog.check_advice(st, {"pilot": 3}, {"pilot": True}, T0 + watchdog.WAIT_S + 1)
        self.assertNotIn("pilot", st["advice"])
        self.assertEqual(st["alarm"]["pilot"]["count"], 3)

    def test_a_pilot_that_cut_the_repeat_clears_the_advice(self):
        st = {"advice": {"pilot": {"count": 3, "at": T0}}, "alarm": {}}
        watchdog.check_advice(st, {"pilot": 2}, {"pilot": True}, T0 + watchdog.WAIT_S + 1)
        self.assertEqual(st, {"advice": {}, "alarm": {}})

    def test_an_action_that_never_ran_is_no_alarm(self):
        st = {"advice": {"land": {"count": 2, "at": T0}}, "alarm": {}}
        watchdog.check_advice(st, {"land": 2}, {}, T0 + watchdog.WAIT_S + 1)
        self.assertIn("land", st["advice"])
        self.assertEqual(st["alarm"], {})


class Advice(Stubs):
    def test_no_action_yet_waits(self):
        st = {"advice": {"land": {"count": 3, "at": T0}}, "alarm": {}}
        self.assertIsNone(watchdog.check_advice(st, {"land": 3}, {"land": False}, T0 + 600))
        self.assertIn("land", st["advice"])

    def test_action_ran_and_the_count_did_not_move_raises_the_alarm(self):
        st = {"advice": {"land": {"count": 3, "at": T0}}, "alarm": {}}
        watchdog.check_advice(st, {"land": 3}, {"land": True}, T0 + watchdog.WAIT_S + 1)
        self.assertEqual(st["alarm"]["land"]["count"], 3)
        self.assertNotIn("land", st["advice"])

    def test_the_count_moving_clears_the_advice_and_no_alarm(self):
        st = {"advice": {"land": {"count": 3, "at": T0}}, "alarm": {}}
        watchdog.check_advice(st, {"land": 2}, {"land": True}, T0 + 600)
        self.assertNotIn("land", st["advice"])
        self.assertNotIn("land", st["alarm"])

    def test_an_open_alarm_is_not_repeated_as_advice(self):
        st = {"advice": {}, "alarm": {"land": {"count": 3, "at": T0}}}
        self.assertIsNone(watchdog.advise(st, "land", 3, T0 + 10 * watchdog.WAIT_S))
        self.assertNotIn("land", st["advice"])

    def test_advice_is_given_once_while_it_waits(self):
        st = {"advice": {}, "alarm": {}}
        self.assertEqual(watchdog.advise(st, "ship", 2, T0), watchdog.FIXES["ship"])
        self.assertIsNone(watchdog.advise(st, "ship", 2, T0 + 60))

    def test_the_alarm_clears_once_the_stage_moves(self):
        st = {"advice": {}, "alarm": {"land": {"count": 3, "at": T0}}}
        watchdog.check_advice(st, {"land": 1}, {"land": False}, T0 + 9 * watchdog.WAIT_S)
        self.assertNotIn("land", st["alarm"])

    def test_advice_that_did_not_run_is_kept_and_given_once(self):
        # LOW 9: no action ran after the advice; it stays in state and is not given again
        st = {"advice": {"land": {"count": 3, "at": T0}}, "alarm": {}}
        watchdog.check_advice(st, {"land": 3}, {"land": False}, T0 + watchdog.WAIT_S + 1)
        self.assertIn("land", st["advice"])
        self.assertNotIn("land", st["alarm"])
        self.assertIsNone(watchdog.advise(st, "land", 3, T0 + 10 * watchdog.WAIT_S))

    def test_an_action_is_judged_against_its_own_stage_since(self):
        # LOW 8: a lane_builder after idle's advice does not count for parked, whose advice came later
        ledger = [ev("lane_builder", "T-1", T0 + 500)]
        self.patch("sampo.watchdog._read", side_effect=fake_read(ledger))
        acted = watchdog._acted(None, {"parked": T0 + 600, "idle": T0 + 400})
        self.assertFalse(acted["parked"])
        self.assertTrue(acted["idle"])


REAL_LAUNCH = watchdog.launch  # T-8460: kept before Overnight stubs it, for the env and log test


class Overnight(Stubs):
    """T-8186, T-8230 and T-8460: the overnight checks run in the tick only while the user is away; each broken one is a note
    line, and a land or the runner is started (launch is stubbed: no test starts a process)."""
    stub, reads = Ticks.stub, Ticks.reads  # the tick's lane stubs, shared with Ticks

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.launch = self.patch("sampo.watchdog.launch", return_value=True)

    def census(self, **kw):
        cen = {"parked": 0, "held": 0, "land": 0, "land_wait_h": 0, "ship": 0, "ship_wait_h": 0, "idle": 0,
               "queued": 0, "pilot": 0, "ids": {}}
        cen.update(kw)
        return cen

    def disk(self, gb):
        self.patch("sampo.watchdog.shutil.disk_usage", return_value=SimpleNamespace(free=int(gb * 1e9)))

    def test_disk_under_the_floor_is_a_line_and_disk_above_it_is_not(self):
        self.patch("sampo.train.landing", return_value=True)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.disk(5)
        self.assertIn("under the 9 GB floor", " ".join(watchdog.overnight(self.p, self.census())))
        self.disk(40)
        self.assertEqual(watchdog.overnight(self.p, self.census()), [])

    def test_finished_lanes_with_no_land_running_name_the_land(self):
        self.disk(40)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.patch("sampo.train.landing", return_value=False)
        got = watchdog.overnight(self.p, self.census(land=2), T0)
        self.assertEqual(got, ["2 finished lane(s) wait to land and no land runs: started `fm lane land --bg --batch 16` "
                               "(detached; output in watchdog-starts.log)"])
        self.launch.assert_called_once_with(self.p, ["lane", "land", "--bg", "--batch", "16"])
        self.patch("sampo.train.landing", return_value=True)
        self.assertEqual(watchdog.overnight(self.p, self.census(land=2), T0), [])
        self.launch.assert_called_once()

    def test_the_land_start_carries_batch_16(self):
        """T-8621: the land trains 16 lanes at a time overnight (the default is 8)."""
        self.disk(40)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.patch("sampo.train.landing", return_value=False)
        self.assertEqual(watchdog.LAND_ARGV, ["lane", "land", "--bg", "--batch", "16"])
        watchdog.overnight(self.p, self.census(land=3), T0)
        self.launch.assert_called_once_with(self.p, ["lane", "land", "--bg", "--batch", "16"])

    def hand_log(self, *lines):
        with open(os.path.join(self.p.dir, "land.log"), "w", encoding="utf-8") as f:
            f.write("".join(f"{ln}\n" for ln in lines))

    def test_hand_close_lanes_are_one_note_when_no_land_runs(self):
        """T-8621: the land log's 'left for a hand close' lines whose tasks are still open are one note naming
        sampo:hand-close; a done task, a task the log never names and a running land give no note."""
        self.disk(40)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.patch("sampo.core.load_briefs", return_value=[planned("T-5", "active"), planned("T-6", "done"),
                                                           planned("T-7", "active"), planned("T-8", "active")])
        self.hand_log("10:00:01 sampo lane land: left for a hand close T-5: no close fields on its brief",
                      "10:00:02 sampo lane land: left for a hand close T-6: docs impact missing",
                      "10:00:03 sampo lane land: hand close T-7: no retry",
                      "10:00:04 sampo lane land: left for a hand close T-5: still no close fields",
                      "10:00:05 Land: 3 lane(s) landed in 1 train(s): 0 closed, 3 left for a hand close, 0 parked.")
        self.patch("sampo.train.landing", return_value=False)
        got = watchdog.overnight(self.p, self.census(), T0)
        self.assertEqual(len(got), 1)
        self.assertIn("T-5, T-7", got[0])
        self.assertIn("sampo:hand-close", got[0])
        self.assertNotIn("T-6", got[0])
        self.assertNotIn("T-8", got[0])
        self.launch.assert_not_called()  # a note, never a start
        self.patch("sampo.train.landing", return_value=True)
        self.assertEqual(watchdog.overnight(self.p, self.census(), T0), [])
        self.patch("sampo.train.landing", return_value=False)
        self.hand_log("10:00:02 sampo lane land: left for a hand close T-6: docs impact missing")
        self.assertEqual(watchdog.overnight(self.p, self.census(), T0), [])  # every named task is done
        os.remove(os.path.join(self.p.dir, "land.log"))
        self.assertEqual(watchdog.overnight(self.p, self.census(), T0), [])  # no land log at all

    def test_a_long_hand_close_list_is_cut_in_the_note(self):
        self.disk(40)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.patch("sampo.train.landing", return_value=False)
        ids = [f"T-{i}" for i in range(100, 120)]
        self.patch("sampo.core.load_briefs", return_value=[planned(t, "active") for t in ids])
        self.hand_log(*(f"10:00:00 sampo lane land: left for a hand close {t}: x" for t in ids))
        got = watchdog.overnight(self.p, self.census(), T0)[0]
        self.assertIn("20 lane(s)", got)
        self.assertIn("T-111 and 8 more", got)
        self.assertNotIn("T-112", got)

    def test_the_hand_close_reader_reads_only_the_tail_of_a_long_log(self):
        self.patch("sampo.core.load_briefs", return_value=[planned("T-5", "active"), planned("T-9", "active")])
        self.hand_log("10:00:01 sampo lane land: left for a hand close T-5: old", "x" * (watchdog.HAND_TAIL_BYTES + 10),
                      "10:00:02 sampo lane land: left for a hand close T-9: new")
        self.assertEqual(watchdog.hand_closes(self.p), ["T-9"])

    def test_the_overnight_doc_names_the_hand_close_check_and_not_as_a_gap(self):
        doc = " ".join(watchdog.overnight.__doc__.split())
        self.assertIn("hand close", doc)
        self.assertNotIn("hand close", doc.split("Not done by the tick")[1])

    def test_a_broken_check_starts_its_fix_once_per_half_hour(self):
        self.disk(40)
        self.patch("sampo.train.landing", return_value=False)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        started = {}
        watchdog.overnight(self.p, self.census(land=1), T0, started)
        again = watchdog.overnight(self.p, self.census(land=1), T0 + watchdog.GAP_S - 1, started)
        self.assertEqual(self.launch.call_count, 1)
        self.assertIn("was started 29 min ago", again[0])
        watchdog.overnight(self.p, self.census(land=1), T0 + watchdog.GAP_S, started)
        self.assertEqual(self.launch.call_count, 2)

    def test_a_check_whose_start_fails_says_so_and_is_not_marked_started(self):
        self.disk(40)
        self.patch("sampo.train.landing", return_value=False)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.launch.return_value = False
        got = watchdog.overnight(self.p, self.census(land=1), T0)
        self.assertIn("could not start `fm lane land --bg --batch 16`", got[0])
        self.launch.return_value = True
        self.assertIn("started `fm lane land --bg --batch 16`", watchdog.overnight(self.p, self.census(land=1), T0)[0])

    def test_a_stamp_ahead_of_the_clock_never_reopens_the_gate_early(self):
        self.disk(40)
        self.patch("sampo.train.landing", return_value=False)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        near = {"land": T0 + 60}  # the clock stepped back a minute: the gate still holds
        got = watchdog.overnight(self.p, self.census(land=1), T0, near)
        self.assertIn("was started 0 min ago", got[0])
        self.launch.assert_not_called()
        far = {"land": T0 + 2 * watchdog.GAP_S}  # a stamp two gaps ahead is a bad clock: taken as stale, one start now
        watchdog.overnight(self.p, self.census(land=1), T0, far)
        self.launch.assert_called_once_with(self.p, ["lane", "land", "--bg", "--batch", "16"])
        self.assertEqual(far["land"], T0)  # and the stamp is reset to now, so the gate runs from the real time

    def test_the_start_gets_no_pilot_settings_and_its_output_goes_to_the_log(self):
        popen = self.patch("sampo.watchdog.subprocess.Popen")
        with mock.patch.dict(os.environ, {"FOREMAN_PILOT_LANE": "x", "KEEP_ME": "y"}):
            self.assertTrue(REAL_LAUNCH(self.p, ["run"]))
        args, kw = popen.call_args
        self.assertEqual(args[0][1:], ["run"])
        self.assertNotIn("FOREMAN_PILOT_LANE", kw["env"])
        self.assertEqual(kw["env"]["KEEP_ME"], "y")
        self.assertTrue(kw["start_new_session"])
        self.assertTrue(os.path.isfile(os.path.join(self.p.dir, watchdog.LAUNCH_LOG)))

    def test_queued_tasks_with_no_runner_start_the_runner(self):
        self.disk(40)
        self.patch("sampo.train.landing", return_value=True)
        self.patch("sampo.watchdog._on_trunk", return_value=True)
        self.patch("sampo.watchdog.runner_alive", return_value=False)
        self.assertIn("started `fm run --parallel 32 --max 60`", " ".join(watchdog.overnight(self.p, self.census(queued=3), T0)))
        self.launch.assert_called_once_with(self.p, ["run", "--parallel", "32", "--max", "60"])
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.assertEqual(watchdog.overnight(self.p, self.census(queued=3), T0 + watchdog.GAP_S), [])

    def test_the_runner_starts_only_once_t7801_is_on_trunk(self):
        self.disk(40)
        self.patch("sampo.train.landing", return_value=True)
        self.patch("sampo.watchdog.runner_alive", return_value=False)
        self.patch("sampo.watchdog._on_trunk", return_value=False)
        self.assertEqual(watchdog.overnight(self.p, self.census(queued=3), T0), [])
        self.launch.assert_not_called()
        self.patch("sampo.watchdog._on_trunk", return_value=True)
        self.assertIn("started `fm run", " ".join(watchdog.overnight(self.p, self.census(queued=3), T0)))
        self.launch.assert_called_once()

    def test_disk_under_the_floor_is_a_note_never_a_start(self):
        self.patch("sampo.train.landing", return_value=True)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        self.disk(5)
        self.assertIn("under the 9 GB floor", " ".join(watchdog.overnight(self.p, self.census(), T0)))
        self.launch.assert_not_called()

    def test_under_the_floor_a_queued_runner_and_a_land_are_not_started(self):
        self.disk(5)
        self.patch("sampo.train.landing", return_value=False)
        self.patch("sampo.watchdog.runner_alive", return_value=False)
        got = " ".join(watchdog.overnight(self.p, self.census(land=1, queued=3), T0))
        self.assertIn("not started while the disk is under the floor", got)
        self.launch.assert_not_called()

    def test_a_clock_that_steps_back_does_not_reopen_the_gate(self):
        self.disk(40)
        self.patch("sampo.train.landing", return_value=False)
        self.patch("sampo.watchdog.runner_alive", return_value=True)
        watchdog.overnight(self.p, self.census(land=1), T0, {"land": T0 + 60})
        self.launch.assert_not_called()

    def test_runner_alive_reads_proc_for_sampo_run_or_fm_run(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            procs = {"1": b"/usr/bin/python3\0/x/sampo\0run\0", "2": b"sshd\0-D\0", "3": b"/x/sampo\0night\0--tick\0",
                     "4": b"grep\0sampo\0run\0", "5": b"/bin/bash\0-c\0fm run\0"}
            paths = []
            for pid, raw in procs.items():
                path = os.path.join(d, pid)
                with open(path, "wb") as f:
                    f.write(raw)
                paths.append(path)
            self.patch("sampo.watchdog.glob.glob", return_value=paths)
            self.assertTrue(watchdog.runner_alive())
            self.patch("sampo.watchdog.glob.glob", return_value=[paths[1], paths[2]])
            self.assertFalse(watchdog.runner_alive())
            self.patch("sampo.watchdog.glob.glob", return_value=[paths[3], paths[4]])  # a grep or a shell naming the words
            self.assertFalse(watchdog.runner_alive())
            self.assertTrue(watchdog._is_run(["python3", "-I", "/x/fm", "run"]))  # an interpreter's option before the script
            self.assertFalse(watchdog._is_run(["grep", "fm", "run"]))

    def test_the_tick_adds_the_overnight_lines_only_while_the_user_is_away(self):
        self.reads([])
        self.stub(working=1, cap=6, merge=[object()], briefs=[])
        self.disk(5)
        self.patch("sampo.train.landing", return_value=False)
        with mock.patch("sampo.watchdog.away_now", return_value=False):
            st = watchdog.tick(self.p, T0)
        self.assertNotIn("floor", " ".join(st["note"]))
        with mock.patch("sampo.watchdog.away_now", return_value=True):
            st = watchdog.tick(self.p, T0 + 6 * H)
        note = " ".join(st["note"])
        self.assertIn("under the 9 GB floor", note)
        self.assertIn("not started while the disk is under the floor", note)
        self.launch.assert_not_called()
        self.disk(40)  # the disk is freed: the next tick, an hour on and still waiting, starts the land
        with mock.patch("sampo.watchdog.away_now", return_value=True):
            st = watchdog.tick(self.p, T0 + 7 * H)
        self.assertIn("started `fm lane land --bg --batch 16`", " ".join(st["note"]))
        self.assertEqual(watchdog._load(self.p)["launched"], {"land": T0 + 7 * H})  # the last start is kept in watchdog.json
        self.launch.assert_called_once_with(self.p, ["lane", "land", "--bg", "--batch", "16"])

    def test_away_now_is_true_only_when_the_silence_reaches_now(self):
        self.patch("sampo.away.since", return_value=(c.iso(T0 - 3 * H), 3 * H))
        self.assertTrue(watchdog.away_now(self.p, T0))
        self.patch("sampo.away.since", return_value=(c.iso(T0 - 3 * H), 2 * H))
        self.assertFalse(watchdog.away_now(self.p, T0))
        self.patch("sampo.away.since", return_value=None)
        self.assertFalse(watchdog.away_now(self.p, T0))


class Ownerless(ForemanTestCase):
    """T-8885: the returned lanes not landed that no live builder holds, counted by cause with their ids."""

    def test_ownerless_lanes_are_counted_by_cause_with_ids(self):
        ids = ["T-st", "T-bl", "T-wa", "T-dr", "T-al"]
        got = watchdog.ownerless(ids, causes={"T-st": ("stalled", "")}, waiting={"T-wa"}, blocked={"T-bl"},
                                 alive={"T-al", "T-st"})
        self.assertEqual(got, {"stalled": {"n": 1, "ids": ["T-st"]}, "blocked": {"n": 1, "ids": ["T-bl"]},
                               "waiting_land": {"n": 1, "ids": ["T-wa"]}, "dormant": {"n": 1, "ids": ["T-dr"]}})

    def test_ownerless_keeps_every_id_for_the_state_file(self):
        ids = [f"T-{i}" for i in range(6)]
        got = watchdog.ownerless(ids, causes={}, waiting=set(), blocked=set(), alive=set())
        self.assertEqual(got, {"dormant": {"n": 6, "ids": ids}})

    def test_ownerless_andon_and_other_host_lanes_have_their_own_causes(self):
        got = watchdog.ownerless(["T-a", "T-h", "T-b"], causes={}, waiting=set(), blocked={"T-a"}, alive=set(),
                                 unknown={"T-h"}, andon={"T-b"})
        self.assertEqual(got, {"blocked": {"n": 1, "ids": ["T-a"]}, "other_host": {"n": 1, "ids": ["T-h"]},
                               "andon": {"n": 1, "ids": ["T-b"]}})

    def test_a_cause_on_record_wins_over_blocked_and_waiting(self):
        got = watchdog.ownerless(["T-x"], causes={"T-x": ("changes_asked", "")}, waiting={"T-x"}, blocked={"T-x"},
                                 alive=set())
        self.assertEqual(got, {"changes_asked": {"n": 1, "ids": ["T-x"]}})

    def test_a_live_builder_with_no_cause_is_not_owner_less(self):
        self.assertEqual(watchdog.ownerless(["T-a"], causes={}, waiting=set(), blocked=set(), alive={"T-a"}), {})

    def test_landed_only_median_and_p90_sit_beside_the_censored_ones(self):
        evs = landed("T-1", T0 - 2 * H, 2) + landed("T-2", T0 - 2 * H, 4) + [returned("T-3", T0 - 100 * H)]
        o = watchdog.outcome_of(evs, T0)
        self.assertEqual(o["open_median_age_h"], 100.0)  # the open lane is judged apart
        self.assertEqual(o["landed_median_h"], 3.0)
        self.assertEqual(o["landed_p90_h"], 4.0)
        self.assertEqual(o["open_ids"], ["T-3"])
