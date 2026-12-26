"""T-5185: grow --keep with hours stops at the deadline (deadline), when kept per 100 candidates over the last STALL rounds
is under YIELD_FLOOR (low-yield) and when moonheld.latest is under HELD_FLOOR (bar-slipped). grow_line names each stop,
the run ends with one moons_grow event whose stopped is that stop, and the moons_grow and moons_funnel events carry
survivors. Every funnel and grow round is faked and the clock is a counter: no model runs, nothing sleeps."""
# map-links: plugin/lib/sampo/moonscale.py plugin/lib/sampo/moonheld.py
import json
import os
from unittest import mock

import test_moons_scale as T


class Rounds(T._Moons):
    """_keep driven by faked funnel and grow rounds. `per_round` is [(kept by the funnel, rows the grow adds)] per round
    (the last repeats); the clock moves `tick` seconds each time _keep reads it."""

    def run_keep(self, keep, per_round, hours=None, tick=60.0, held=None, **kw):
        st, seen, clock = {"s": 0, "n": 0, "round": 0}, [], {"t": 1000.0}

        def now():
            clock["t"] += tick
            return clock["t"]

        def funnel(p, stage=None, max_calls=None, local_only=False, *, _deadline=None):
            kept, _ = per_round[min(st["round"], len(per_round) - 1)]
            st["s"] += kept
            return {"stages": {}, "calls": 1, "stopped": "done", "error": "", "models": {}}

        def grow(p, target=None, batch=8, seed=0, max_calls=None, workers=None, think=None, local_only=False,
                 keep=None, hours=None, _held=False, *, _deadline=None):
            _, add = per_round[min(st["round"], len(per_round) - 1)]
            st["round"] += 1
            st["n"] += add
            return {"calls": 1, "added": add, "kept": 0, "rejected": 0, "stopped": "target", "error": "",
                    "models": {"jarvis": 1}, "total": st["n"], "reasons": {}}
        with mock.patch.object(self.ms, "survivors", side_effect=lambda p: st["s"]), \
                mock.patch.object(self.ms, "funnel", funnel), mock.patch.object(self.ms, "grow", grow), \
                mock.patch.object(self.ms, "_clock", now), \
                mock.patch.object(self.ms, "keep_pace", return_value={"per_hour": 1, "eta_hours": None, "top_drop": None,
                                                                      "top_drop_share": 0}), \
                mock.patch("sampo.moonheld.latest", return_value=held):
            return self.ms._keep(self.p, keep, hours=hours, **kw), seen

    def test_the_deadline_ends_a_run_between_rounds(self):
        r, _ = self.run_keep(1000, [(5, 100)], hours=0.1, tick=60.0)  # 360 s: a few reads of the clock
        self.assertEqual(r["stopped"], "deadline")
        self.assertGreaterEqual(r["rounds"], 1, "the first round ran before the clock said stop")
        self.assertLess(r["survivors"], 1000)

    def test_without_hours_the_run_has_no_deadline_and_no_yield_or_held_stop(self):
        r, _ = self.run_keep(40, [(10, 10)], hours=None, held=0.0)
        self.assertEqual(r["stopped"], "keep", "no hours: the floors are not read")

    def test_a_yield_under_the_floor_over_the_last_stall_rounds_stops_low_yield(self):
        # 1 kept per round of 1000 candidates = 0.1 per 100, under YIELD_FLOOR; the survivors still rise, so not "stalled"
        r, _ = self.run_keep(10_000, [(1, 1000)], hours=100.0, tick=1.0)
        self.assertEqual(r["stopped"], "low-yield")
        self.assertEqual(r["rounds"], self.ms.STALL)

    def test_a_healthy_yield_does_not_stop_the_run(self):
        r, _ = self.run_keep(60, [(10, 100)], hours=100.0, tick=1.0)  # 10 kept per 100 candidates
        self.assertEqual(r["stopped"], "keep")

    def test_a_held_rate_under_the_floor_stops_bar_slipped_before_a_round_runs(self):
        r, seen = self.run_keep(1000, [(10, 100)], hours=100.0, tick=1.0, held=self.ms.HELD_FLOOR - 0.01)
        self.assertEqual((r["stopped"], r["rounds"]), ("bar-slipped", 0))

    def test_a_held_rate_at_the_floor_or_none_yet_lets_the_run_go(self):
        for held in (self.ms.HELD_FLOOR, None):
            with self.subTest(held=held):
                r, _ = self.run_keep(30, [(10, 10)], hours=100.0, tick=1.0, held=held)
                self.assertEqual(r["stopped"], "keep")

    def test_grow_line_names_each_stop(self):
        for stop in ("deadline", "low-yield", "bar-slipped"):
            r = {"survivors": 5, "keep": 100, "rounds": 2, "calls": 4, "added": 20, "total": 40, "stopped": stop,
                 "waited": 0, "models": {}, "error": ""}
            with self.subTest(stop=stop):
                self.assertIn(f"stopped: {stop}", self.ms.grow_line(r))
                self.assertIn({"deadline": "hours", "low-yield": "per 100", "bar-slipped": "held"}[stop],
                              self.ms.grow_line(r), "the line says what the stop means")

    def test_never_wait_or_launch_past_the_deadline(self):
        with mock.patch.object(self.ms, "_clock", return_value=100.0), \
                mock.patch.object(self.ms, "_sleep") as sleep, \
                mock.patch.object(self.ms, "funnel", return_value={"calls": 1, "stopped": "local", "error": "busy"}) as call:
            r = self.ms._keep(self.p, 10, hours=1/3600)
        self.assertEqual((r["stopped"], call.call_count), ("deadline", 1))
        sleep.assert_not_called()

    def test_expired_judge_never_launches_a_model(self):
        state = {"calls": 0, "fails": 0, "paid": 0, "stopped": "", "_deadline": 10.0}
        with mock.patch.object(self.ms, "_clock", return_value=10.0), \
                mock.patch.object(self.ms, "_ask", side_effect=AssertionError("no call")):
            self.assertIsNone(self.ms._judge(self.p, state, None, "judge", [], (), None))
        self.assertEqual((state["stopped"], state["calls"]), ("deadline", 0))

    def test_writer_finishes_one_admitted_call_and_starts_no_second_call(self):
        now = [0]

        def reply(*args, **kwargs):
            now[0] = 11
            return T.reply(2), "jarvis"

        with mock.patch.object(self.ms, "_clock", side_effect=lambda: now[0]), \
                mock.patch.object(self.ms, "_ask", side_effect=reply) as ask:
            r = self.ms.grow(self.p, target=20, batch=2, workers=1, _deadline=10)
        self.assertEqual((r["stopped"], r["added"], ask.call_count), ("deadline", 2, 1))

    def test_terminal_reason_is_not_cleared_by_the_next_time_check(self):
        with mock.patch.object(self.ms, "funnel", return_value={"calls": 1, "stopped": "budget", "error": "cap"}) as call:
            r = self.ms._keep(self.p, 10, hours=1)
        self.assertEqual((r["stopped"], call.call_count), ("budget", 1))

    def test_a_round_refused_before_reading_the_store_stops_without_losing_prior_calls(self):
        with mock.patch.object(self.ms, "funnel", return_value={"calls": 2, "stopped": "done"}) as f, \
                mock.patch.object(self.ms, "_sleep") as slept, \
                mock.patch.object(self.ms, "store_lock", side_effect=self.ms.Busy("occupied")):
            r = self.ms.grow(self.p, keep=5, max_calls=6, local_only=True)
        self.assertEqual([x.args[0] for x in slept.call_args_list], list(self.ms.BACKOFF), "T-6662: a busy store is waited out")
        self.assertEqual((r["stopped"], r["error"], r["calls"], r["total"], f.call_count),
                         ("busy", "occupied", 2, 0, 1))

    def test_a_round_with_unwritten_replies_never_enters_another_round(self):
        busy = {"calls": 2, "added": 3, "kept": 3, "rejected": 0, "models": {}, "total": 3,
                "stopped": "busy", "lost": 1, "error": "occupied"}
        with mock.patch.object(self.ms, "funnel", return_value={"calls": 0, "stopped": "done"}), \
                mock.patch.object(self.ms, "grow", return_value=busy) as g:
            r = self.ms._keep(self.p, 5, max_calls=6)
        self.assertEqual((r["stopped"], r["calls"], r["added"], g.call_count), ("busy", 2, 3, 1))
        self.assertEqual(r["lost"], 1)
        self.assertIn("1 batch", r["error"])

    def test_infinite_time_budget_is_refused(self):
        with self.assertRaises(ValueError):
            self.ms._keep(self.p, 0, hours=float("inf"))

    def test_a_negative_or_zero_hours_is_refused(self):
        for bad in (-1, 0):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.ms._keep(self.p, 10, hours=bad)


class Events(T._Funnel):
    def ledger(self, name):
        return [e["data"] for e in self.c.ledger_events(self.p, [name])]

    def test_a_keep_run_ends_with_one_moons_grow_event_whose_stopped_is_its_stop(self):
        with mock.patch.object(self.ms, "_keep", return_value={
                "calls": 3, "added": 12, "kept": 4, "rejected": 1, "stopped": "low-yield", "models": {"jarvis": 3},
                "survivors": 7, "keep": 100, "rounds": 3, "total": 12, "waited": 0, "error": "", "reasons": {}}), \
                mock.patch("sampo.moonground.ground"):
            self.ms.grow(self.p, keep=100, hours=2.0)
        got = self.ledger("moons_grow")
        self.assertEqual([(g["stopped"], g["survivors"]) for g in got], [("low-yield", 7)])

    def test_three_local_outages_leave_a_count_and_action_without_a_fourth_attempt(self):
        sleeps = []
        with mock.patch.object(self.ms, "_sleep", sleeps.append), mock.patch.object(self.ms, "_clear_down"), \
                mock.patch.object(self.ms, "funnel", return_value={"calls": 1, "stopped": "local", "error": "busy"}) as call:
            r = self.ms.grow(self.p, keep=10, local_only=True)
        self.assertEqual((call.call_count, sleeps, r["stopped"]), (3, [30, 60], "local"))
        self.assertIn("check", self.ms.grow_line(r))
        events = self.ledger("moons_grow")
        self.assertEqual(len(events), 1)
        self.assertEqual((events[0]["local_failures"], events[0]["waited"]), (3, 90))

    def test_each_retry_clears_only_the_profiles_whose_call_failed(self):  # T-13926: a bare _clear_down() clears them all
        from sampo import smallcards
        local = {"calls": 1, "added": 0, "kept": 0, "rejected": 0, "total": 0, "stopped": "local", "error": "busy",
                 "models": {}, "reasons": {}}
        runs = {"grow": (self.ms, "funnel", lambda: self.ms.grow(self.p, keep=10, local_only=True)),
                "cards": (smallcards, "grow", lambda: smallcards._keep(self.p, 3, local_only=True))}
        for name, (mod, call, run) in runs.items():
            with self.subTest(name), mock.patch.object(mod, "_sleep"), mock.patch.object(self.ms, "_FAILED", {"beta", "alpha"}), \
                    mock.patch.object(self.ms, "_clear_down") as clear, mock.patch.object(mod, call, return_value=local):
                run()
            self.assertEqual(clear.call_args_list, [mock.call(["alpha", "beta"])] * 2)

    def test_a_keep_run_that_made_no_call_logs_nothing(self):
        with mock.patch.object(self.ms, "_keep", return_value={
                "calls": 0, "added": 0, "kept": 0, "rejected": 0, "stopped": "bar-slipped", "models": {}, "survivors": 7,
                "keep": 100, "rounds": 0, "total": 0, "waited": 0, "error": "", "reasons": {}}), \
                mock.patch("sampo.moonground.ground"):
            self.ms.grow(self.p, keep=100, hours=2.0)
        self.assertEqual(self.ledger("moons_grow"), [], "as every grow: no call, no event")

    def test_hours_without_keep_is_refused(self):
        with self.assertRaises(ValueError):
            self.ms.grow(self.p, 10, hours=1.0)

    def test_a_plain_grow_and_a_funnel_event_carry_the_survivors(self):
        self.seed(T.FLAKY)
        reply_text = T.reply(2)
        with mock.patch.object(self.ms, "_ask", return_value=(reply_text, "jarvis")), \
                mock.patch.object(self.ms, "_locals", side_effect=lambda s, purpose="text", **kw: iter(T.profs(("gpu", 1)))), \
                mock.patch("sampo.moonground.ground"):
            self.ms.grow(self.p, 5, batch=2, max_calls=1)
        grow = self.ledger("moons_grow")
        self.assertEqual(len(grow), 1)
        self.assertIn("survivors", grow[0])
        self.assertEqual(grow[0]["survivors"], self.ms.survivors(self.p))
        self.go(T.Judge(self.ms))
        fun = self.ledger("moons_funnel")
        self.assertTrue(fun)
        self.assertEqual(fun[-1]["survivors"], self.ms.survivors(self.p))


class Cli(T._Moons):
    def test_the_verb_takes_hours_with_keep(self):
        r = self.fm("moons", "grow", "--hours", "1", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--keep", r.stderr + r.stdout, "hours needs keep")

    def test_hours_is_in_the_help(self):
        self.assertIn("--hours", self.fm("moons", "grow", "--help", check=False).stdout)
