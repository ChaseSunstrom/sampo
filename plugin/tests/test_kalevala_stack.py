"""T-5336 (slice of T-4339, Depth): the level stack ticks the due levels and changes the process below. On a fixture project at
depth 3 with a fake runner, level k's tick runs only on its due rounds (level 2 every 3 rounds, level 3 every 9); its units are
one-knob variants of the live setup of level k-1, screened by halving before full spans and chosen by levels.select behind the
floor; the chosen setup is adopted as an act with an undo; below the floor or on a tie the parent stays live and the journal
row says not enough signal; a tick stops at its budget share, its level's wall-clock cap or the deadline and records its
spend, wall and local seconds and cache hits; a new process between rounds resumes from the journal and repeats no tick and no
graded pair; dry_run returns per-level projection rows and writes nothing."""
# map-links: plugin/lib/sampo/kalevala_stack.py
import json
import os
import random
from unittest import mock

from helpers import CLEAN_READER, ForemanTestCase
from sampo import core as c
from sampo import kalevala
from sampo import kalevala_levels as kl
from sampo import kalevala_screen as kscreen
from sampo import kalevala_setups as ks
from sampo import kalevala_stack as kst
from sampo import kalevala_trials as kt
from sampo import levelcache as lc
from sampo import rune


def setUpModule():
    os.environ["PATH"] = CLEAN_READER + os.pathsep + os.environ["PATH"]


def tearDownModule():
    os.environ["PATH"] = os.environ["PATH"].replace(CLEAN_READER + os.pathsep, "", 1)


class Clock:
    """A clock the fake runner moves, so wall time is a number the test sets."""
    t = 1000.0

    def __call__(self):
        return self.t


class Crash(BaseException):
    """A process killed mid-tick: nothing catches it."""


class Fake:
    """A runner: score by the setup's k knob (higher k is better) unless told otherwise; every call is kept."""

    def __init__(self, score=None, claude=0.0, local=0.0, wall=0.0, clock=None, fail_at=None, exc=None):
        self.score = score or (lambda s, pair: s["knobs"]["k"] / 10)
        self.claude, self.local, self.wall, self.clock, self.fail_at, self.exc = claude, local, wall, clock, fail_at, exc
        self.calls = []

    def __call__(self, setup, pair):
        if self.fail_at is not None and len(self.calls) == self.fail_at:
            raise self.exc
        self.calls.append((setup["id"], pair["rung"], pair["id"]))
        if self.clock is not None:
            self.clock.t += self.wall
        return {"score": self.score(setup, pair), "claude": self.claude if pair["rung"] == "full" else 0.0,
                "local": self.local if pair["rung"] == "screen" else 0.0, "wall": self.wall}


def tie(setup, pair):
    return 0.5


class Stack(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        path = os.path.join(self.tmp, "gen0.md")
        with open(path, "w") as f:
            f.write("placeholder root charter\n")
        self.fm("genesis", "init", "--file", path)
        self.fm("kalevala", "start", "--depth", "3")
        self.p = c.find_project(self.repo, create=False)
        self.t = sorted(kalevala.load(self.p)["towers"])[0]
        self.exam(["s1", "s2", "s3", "s4", "s5", "s6"])

    def exam(self, closed, run="r0", at="2026-12-01T00:00:01Z"):
        rune.set_tower(self.t)
        try:
            os.makedirs(rune.home(self.p), exist_ok=True)
            with open(os.path.join(rune.home(self.p), "exam.jsonl"), "a") as f:
                f.write(json.dumps({"agent": "foreman", "run": run, "model": "sonnet", "split": "train", "at": at,
                                    "closed": {"train": list(closed), "holdout": []}}) + "\n")
        finally:
            rune.set_tower(None)

    def levels(self, rows):
        return [r["level"] for r in rows]

    def row(self, rows, level):
        return next(r for r in rows if r["level"] == level)

    def snapshot(self):
        out = {}
        for root, _, files in os.walk(self.p.dir):
            for n in files:
                f = os.path.join(root, n)
                out[f] = (os.path.getsize(f), os.path.getmtime(f))
        return out

    # due rounds

    def test_a_level_ticks_only_on_its_due_rounds(self):
        got = {}
        for rnd in range(1, 10):
            got[rnd] = self.levels(kst.tick(self.p, rnd, Fake(tie), base=1000))
        self.assertEqual({r: v for r, v in got.items() if v}, {3: [2], 6: [2], 9: [2, 3]})

    def test_a_level_past_the_depth_never_ticks(self):
        m = kalevala.load(self.p)
        m["depth"] = 2
        kalevala._save(self.p, m)
        self.assertEqual(self.levels(kst.tick(self.p, 9, Fake(tie), base=1000)), [2])

    def test_round_zero_and_bad_rounds(self):
        self.assertEqual(kst.tick(self.p, 0, Fake(tie), base=1000), [])
        for bad in (-1, True, "3", 2.5):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                kst.tick(self.p, bad, Fake(tie), base=1000)

    # units, screen, select, adopt

    def test_units_are_one_knob_variants_of_the_live_setup_of_the_level_below(self):
        f = Fake(tie)
        kst.tick(self.p, 9, f, base=1000)
        live2 = ks.live(self.p, 2)
        allowed = {live2["id"]} | {v["id"] for v in ks.variants(live2)}
        seen = {s for s, _, _ in f.calls}
        self.assertTrue(seen)
        # level 3's units are level 2's setups; level 2's tick (also due at 9) works on level 1's
        live1 = ks.live(self.p, 1)
        allowed |= {live1["id"]} | {v["id"] for v in ks.variants(live1)}
        self.assertLessEqual(seen, allowed)
        for sid in seen:
            if sid != live2["id"] and sid != live1["id"]:
                v = next(x for x in ks.variants(live2) + ks.variants(live1) if x["id"] == sid)
                same = sum(v["knobs"][n] == live2["knobs"][n] for n in ks.KNOBS)
                self.assertEqual(same, len(ks.KNOBS) - 1, "one knob moved")

    def test_the_screen_sees_every_candidate_on_a_subset_and_the_full_run_only_the_promising_few(self):
        live = ks.live(self.p, 1)
        want = {live["id"]} | {v["id"] for v in ks.variants(live)}
        f = Fake()
        kst.tick(self.p, 3, f, base=1000)
        screen = [x for x in f.calls if x[1] == "screen"]
        full = [x for x in f.calls if x[1] == "full"]
        self.assertEqual({x[0] for x in screen}, want)
        self.assertLess(len({x[2] for x in screen}), len({x[2] for x in full}), "a subset of the scenarios on the screen")
        self.assertLess(len({x[0] for x in full}), len(want), "only the promising few reach the full run")
        self.assertIn(live["id"], {x[0] for x in full}, "the live setup is always the one to beat")
        self.assertTrue(all(f.calls.index(s) < f.calls.index(full[0]) for s in screen), "the screen comes first")

    def test_the_best_measured_setup_is_adopted_as_an_act_with_an_undo(self):
        base_live = ks.live(self.p, 2)
        rows = kst.tick(self.p, 9, Fake(), base=1000)
        row = self.row(rows, 3)
        live = ks.live(self.p, 2)
        self.assertNotEqual(live["id"], base_live["id"])
        self.assertEqual(live["knobs"]["k"], 5, "the variant that scored best")
        self.assertEqual(live["parent"], base_live["id"])
        self.assertEqual(row["chosen"], live["id"])
        acts = [a for a in kalevala.acts(self.p) if a.get("act") == "setup" and a.get("level") == 2]
        self.assertEqual([a["id"] for a in acts], [row["act"]])
        self.assertIn("undo", acts[0]["undo"])
        ks.undo(self.p, 2)
        self.assertEqual(ks.live(self.p, 2)["id"], base_live["id"])

    def test_below_the_floor_the_parent_stays_live_and_the_row_says_so(self):
        rune.set_tower(self.t)
        try:
            os.remove(os.path.join(rune.home(self.p), "exam.jsonl"))
        finally:
            rune.set_tower(None)
        self.exam(["s1", "s2"])  # two graded scenarios, under the floor of three
        before = ks.live(self.p, 2)
        row = self.row(kst.tick(self.p, 9, Fake(), base=1000), 3)
        self.assertEqual(row["chosen"], kl.NOT_ENOUGH_SIGNAL)
        self.assertIn("not enough signal", row["reason"])
        self.assertIsNone(row["act"])
        self.assertEqual(ks.live(self.p, 2)["id"], before["id"])
        self.assertEqual([a for a in kalevala.acts(self.p) if a.get("act") == "setup"], [])

    def test_a_tie_keeps_the_parent_live(self):
        before = ks.live(self.p, 2)
        row = self.row(kst.tick(self.p, 9, Fake(tie), base=1000), 3)
        self.assertEqual((row["chosen"], row["act"]), (kl.NOT_ENOUGH_SIGNAL, None))
        self.assertEqual(ks.live(self.p, 2)["id"], before["id"])

    def test_the_live_setup_winning_changes_nothing(self):
        live = ks.live(self.p, 2)
        row = self.row(kst.tick(self.p, 9, Fake(lambda s, q: 1.0 if s["id"] == live["id"] else 0.1), base=1000), 3)
        self.assertEqual(row["chosen"], live["id"])
        self.assertIsNone(row["act"])
        self.assertEqual(ks.live(self.p, 2)["id"], live["id"])

    def test_the_default_runner_grades_by_spans_and_a_never_live_variant_is_pending_not_an_error(self):
        row = self.row(kst.tick(self.p, 9, None, base=1000), 3)
        self.assertEqual(row["chosen"], kl.NOT_ENOUGH_SIGNAL)
        self.assertTrue(row["pending"])
        self.assertIsNone(row["stopped"])
        self.assertEqual(ks.home(self.p, 1)["parent"], None)
        self.assertEqual(ks.live(self.p, 2)["parent"], None, "no process reads the setups of level 2: nothing is tried there")

    def real(self, rnd, hour):
        """Level 2's row of a tick over real rounds (no runner given), at an hour the test names."""
        with mock.patch.object(c, "now", return_value=f"2026-12-02T{hour:02d}:00:00Z"):
            return self.row(kst.tick(self.p, rnd, None, base=1000), 2)

    def graded(self, name, hour, *closed):
        """Three graded runs of the tower in the hour before a tick, each closing its own list of scenarios."""
        for i, ids in enumerate(closed):
            self.exam([f"s{n}" for n in ids], run=f"{name}{i}", at=f"2026-12-02T{hour:02d}:{10 + i}:00Z")

    def test_T4339_a_candidate_is_adopted_when_it_beats_the_chosen_setup_in_the_span_beside_its_own(self):
        base, first = ks.make({}), ks.variants(ks.live(self.p, 1))[0]
        row = self.real(3, 1)
        self.assertEqual((row["trial"], row["act"], row["chosen"]), (first["id"], None, kl.NOT_ENOUGH_SIGNAL))
        self.assertIn(f"trying {first['id']} (k 3)", row["reason"])
        self.assertEqual(kalevala._live(self.p)["k"], 3, "the towers run by the setup on trial")
        self.assertEqual(ks.home(self.p, 1)["id"], base["id"], "and nothing is chosen yet")
        self.assertEqual(kst.levels_block(self.p)[1]["below"], base["id"])
        self.graded("a", 1, range(1, 10), range(1, 10), range(1, 9))
        row = self.real(6, 2)
        self.assertEqual((row["act"], row["trial"], row["rest"]), (None, None, {"id": first["id"], "round": 6, "rounds": 3}))
        self.assertEqual(ks.live(self.p, 1)["id"], base["id"], "now the chosen setup runs as many rounds")
        self.graded("b", 2, range(1, 4), range(1, 6), range(1, 4))
        row = self.real(9, 3)
        self.assertEqual((row["act"], row["chosen"], row["trial"]), (None, kl.NOT_ENOUGH_SIGNAL, first["id"]), "one win adopts nothing")
        self.assertTrue(row["reason"].startswith("ahead once, to be confirmed: "), row["reason"])
        self.assertEqual((ks.home(self.p, 1)["id"], ks.live(self.p, 1)["id"]), (base["id"], first["id"]))
        self.graded("c", 3, range(1, 10), range(1, 10), range(1, 9))
        self.assertEqual(self.real(12, 4)["rest"], {"id": first["id"], "round": 12, "rounds": 3})
        self.graded("d", 4, range(1, 4), range(1, 6), range(1, 5))
        row = self.real(15, 5)
        self.assertEqual((row["chosen"], row["trial"], row["rest"], row["first_win"]), (first["id"], None, None, None))
        self.assertTrue(row["act"], "a choice is an act with an undo")
        for part in ("k 3 against 4", "two pairs of neighbouring spans", "rounds 4 to 9: 9 scenarios, 3 and 3 graded runs, 0.963 vs 0.407",
                     "rounds 10 to 15: 9 scenarios, 3 and 3 graded runs, 0.963 vs 0.444, better on 6, worse on 0"):
            self.assertIn(part, row["reason"])
        self.assertEqual((ks.home(self.p, 1)["id"], ks.live(self.p, 1)["id"]), (first["id"], first["id"]))
        said = self.fm("kalevala", "undo", "--level", "1").stdout
        self.assertIn(f"undo of {first['id']}: adopted because {row['reason']}", said, "undo says what was compared")
        self.assertEqual(ks.home(self.p, 1)["id"], base["id"])

    def test_T4339_a_win_that_the_second_pair_does_not_repeat_ends_the_candidate(self):
        base, first = ks.make({}), self.real(3, 1)["trial"]
        self.graded("a", 1, *[range(1, 10)] * 3)
        self.real(6, 2)
        self.graded("b", 2, *[range(1, 4)] * 3)
        self.assertEqual(self.real(9, 3)["trial"], first)
        self.graded("c", 3, *[range(1, 7)] * 3)
        self.assertEqual(self.real(12, 4)["rest"]["id"], first)
        self.graded("d", 4, *[range(1, 6)] * 3)
        row = self.real(15, 5)
        self.assertEqual((row["act"], row["chosen"], row["first_win"]), (None, kl.NOT_ENOUGH_SIGNAL, None), row["reason"])
        self.assertTrue(row["reason"].startswith("ahead once, not confirmed; "), row["reason"])
        self.assertNotIn(row["trial"], (None, first), "the next candidate gets its turn")
        self.assertEqual(ks.home(self.p, 1)["id"], base["id"])
        self.graded("e", 5, *[range(1, 10)] * 3)
        self.real(18, 6)
        self.graded("f", 6, *[range(1, 4)] * 3)
        self.assertIn("ahead once, to be confirmed", self.real(21, 7)["reason"], "an old win confirms nobody else")

    def test_T4339_towers_that_only_improve_with_time_adopt_nothing(self):
        base, top = ks.make({}), 6
        for n in range(1, 13):  # each span closes more than every one before it, whichever setup is live
            row = self.real(3 * n, n)
            self.assertIsNone(row["act"], row["reason"])
            top += 2
            self.graded(f"n{n}-", n, range(1, top), range(1, top + 1), range(1, top + 2))
        self.assertEqual(ks.home(self.p, 1)["id"], base["id"])
        held = [r for r in kst.journal(self.p) if r["chosen"] == base["id"]]
        self.assertGreaterEqual(len(held), 4, "the candidates were compared, and the chosen setup held each time")
        self.assertEqual([a for a in kalevala.acts(self.p) if a.get("act") == "setup"], [])

    def test_T4339_too_few_runs_a_small_lead_or_unequal_spans_choose_nothing(self):
        seen, rnd, hour = [self.real(3, 1)["trial"]], 3, 1
        for case, second, rounds in (("a lead of two scenarios", [range(1, 5)] * 3, 3), ("two graded runs", [[1]] * 2, 3),
                                     ("twice the rounds", [[1]] * 3, 6),
                                     ("ahead on five, behind on two: a lead of three that luck gives", [[6, 7, 8]] * 3, 3)):
            with self.subTest(case=case):
                self.graded(f"{case} a", hour, *[[1, 2, 3, 4, 5, 8] if "luck" in case else range(1, 7)] * 3)
                self.assertEqual(self.real(rnd + 3, hour + 1)["rest"]["id"], seen[-1])
                self.graded(f"{case} b", hour + 1, *second)
                rnd, hour = rnd + 3 + rounds, hour + 2
                row = self.real(rnd, hour)
                self.assertEqual((row["act"], row["chosen"]), (None, kl.NOT_ENOUGH_SIGNAL), row["reason"])
                self.assertNotIn(row["trial"], [None, *seen], "the next candidate gets its turn")
                seen.append(row["trial"])

    def test_T4339_equally_good_setups_are_rarely_adopted_by_luck_even_when_spans_vary_together(self):
        rng, draws = random.Random(4339), 1500

        def span(odds, by_run, by_span):  # three runs; a run and a span can each be good or bad as a whole
            shift, closed = rng.gauss(0, by_span), dict.fromkeys(range(len(odds)), 0)
            for _ in range(3):
                run = shift + rng.gauss(0, by_run)
                for i, x in enumerate(odds):
                    closed[i] += rng.random() < x + run
            return {"runs": 3, "scores": {i: x / 3 for i, x in closed.items()}}
        for by_run, by_span, one_pair, two_pairs in ((0, 0, .07, .01), (.1, 0, .20, .04), (.2, 0, .33, .10), (.1, .1, .33, .10)):
            for n in (10, 20, 40):
                once = twice = 0
                for _ in range(draws):
                    odds = [rng.random() for _ in range(n)]  # both setups close scenario i with the same chance
                    ahead = lambda: kst._verdict(span(odds, by_run, by_span), span(odds, by_run, by_span), kst.FLOOR)[0] == "ahead"  # noqa: B023, E731
                    if ahead():
                        once, twice = once + 1, twice + ahead()
                with self.subTest(by_run=by_run, by_span=by_span, scenarios=n, once=once / draws, twice=twice / draws):
                    self.assertLessEqual(once / draws, one_pair)
                    self.assertLessEqual(twice / draws, two_pairs)
                    self.assertLess(twice, once / 2)

    def test_T4339_a_weaker_a_silent_and_an_undone_candidate_each_give_way_to_the_next(self):
        base = ks.make({})
        cands = ks.variants(base)[:3]
        with mock.patch.object(ks, "variants", return_value=cands):
            self.assertEqual(self.real(3, 1)["trial"], cands[0]["id"])
            self.graded("weak", 1, [1], [1], [1])
            self.assertEqual(self.real(6, 2)["rest"]["id"], cands[0]["id"])
            self.graded("base", 2, range(1, 7), range(1, 7), range(1, 7))
            row = self.real(9, 3)
            self.assertEqual((row["chosen"], row["act"], row["trial"]), (base["id"], None, cands[1]["id"]))
            ks.undo(self.p, 1)
            self.assertEqual(ks.live(self.p, 1)["id"], base["id"], "the user ends a trial by undo")
            silent = [self.real(12 + 3 * i, 4 + i)["trial"] for i in range(kst.TRIAL_TICKS)]
            self.assertEqual(silent, [cands[2]["id"]] * kst.TRIAL_TICKS, "and it is not offered again")
            row = self.real(12 + 3 * kst.TRIAL_TICKS, 9)
        self.assertIsNone(row["trial"])
        self.assertIn("the trials are over", row["reason"])
        self.assertEqual(ks.live(self.p, 1)["id"], base["id"], "nothing left to try: the chosen setup runs again")
        self.assertEqual([a for a in kalevala.acts(self.p) if a.get("act") == "setup"], [])

    # budget, cap, deadline, spend

    def test_a_tick_stops_at_its_budget_share_and_records_the_spend(self):
        f = Fake(claude=1.0)
        row = self.row(kst.tick(self.p, 9, f, base=8.0), 3)  # level 3's share of a base of 8: 8 * 0.5 ** 2 = 2
        self.assertAlmostEqual(row["budget"], lc.budget(2, 8.0, lc.FRAC))
        self.assertAlmostEqual(row["spend"], 2.0)
        self.assertLessEqual(row["spend"], row["budget"] + 1e-9)
        self.assertEqual(row["stopped"], "budget")
        self.assertEqual(row["pairs"]["full"], 2)

    def test_no_budget_runs_no_claude_pair(self):
        f = Fake(claude=1.0)
        rows = kst.tick(self.p, 3, f, base=0.0)
        self.assertEqual(self.row(rows, 2)["stopped"], "budget")
        self.assertFalse([x for x in f.calls if x[1] == "full"])

    def test_a_tick_stops_at_the_deadline_and_records_wall_and_local_seconds(self):
        clock = Clock()
        f = Fake(local=2.0, wall=5.0, clock=clock)
        row = self.row(kst.tick(self.p, 3, f, base=1000, deadline=clock() + 12, clock=clock), 2)
        self.assertEqual(row["stopped"], "deadline")
        self.assertEqual(len(f.calls), 3)
        self.assertEqual(row["wall"], 15.0)
        self.assertEqual(row["local"], 6.0)

    def test_a_deadline_already_passed_runs_nothing_and_leaves_the_round_to_try_again(self):
        clock = Clock()
        f = Fake(clock=clock)
        rows = kst.tick(self.p, 3, f, base=1000, deadline=clock() - 1, clock=clock)
        self.assertEqual(f.calls, [])
        self.assertEqual(kst.journal(self.p), [], "nothing started, so no tick is on record")
        self.assertEqual(self.levels(kst.tick(self.p, 3, Fake(tie), base=1000)), [2])
        self.assertEqual([(r["level"], r["stopped"]) for r in rows], [(2, "deadline")])

    def test_a_tick_stops_at_its_levels_wall_clock_cap(self):
        clock = Clock()
        f = Fake(wall=4000.0, clock=clock)
        row = self.row(kst.tick(self.p, 3, f, base=1000, clock=clock), 2)
        self.assertEqual(row["stopped"], "cap")
        self.assertEqual(len(f.calls), 3, "10800 seconds is level 2's cap and each pair took 4000")
        self.assertEqual(row["cap"], kl.cap(2))

    def test_a_complete_tick_has_no_stop(self):
        row = self.row(kst.tick(self.p, 3, Fake(tie), base=1000), 2)
        self.assertIsNone(row["stopped"])

    # resume

    def test_a_tick_on_record_is_not_repeated_by_a_new_process(self):
        kst.tick(self.p, 3, Fake(tie), base=1000)
        again = Fake(tie)
        self.assertEqual(kst.tick(self.p, 3, again, base=1000), [])
        self.assertEqual(again.calls, [])
        self.assertEqual(len([r for r in kst.journal(self.p) if r["round"] == 3]), 1)

    def test_a_pair_graded_in_an_earlier_round_is_a_cache_hit_not_a_second_run(self):
        first = Fake(claude=1.0)
        r1 = self.row(kst.tick(self.p, 3, first, base=4.0), 2)  # stops at its budget share with the pairs so far stored
        self.assertEqual(r1["hits"], 0)
        second = Fake(claude=1.0)
        r2 = self.row(kst.tick(self.p, 6, second, base=4.0), 2)
        self.assertEqual(r2["hits"], len(first.calls))
        self.assertFalse(set(first.calls) & set(second.calls), "no pair is graded twice")
        self.assertEqual(r2["spend"], 2.0, "a hit costs nothing: the new spend is the new pairs")

    def test_a_process_killed_mid_tick_repeats_no_graded_pair(self):
        first = Fake(fail_at=5, exc=Crash())
        with self.assertRaises(Crash):
            kst.tick(self.p, 3, first, base=1000)
        self.assertEqual(kst.journal(self.p), [], "no row: the tick did not finish")
        second = Fake()
        rows = kst.tick(self.p, 3, second, base=1000)
        self.assertEqual(self.levels(rows), [2])
        self.assertFalse(set(first.calls) & set(second.calls))
        self.assertEqual(self.row(rows, 2)["hits"], 5)

    def test_a_runner_that_raises_ends_the_tick_with_a_redacted_error_row(self):
        token = "ghp_" + "A" * 30  # pragma: allowlist secret (fake test fixture)
        self.assertNotEqual(c.redact(token), token)
        f = Fake(fail_at=2, exc=RuntimeError(f"no session {token}"))
        row = self.row(kst.tick(self.p, 3, f, base=1000), 2)
        self.assertEqual(row["stopped"], "error")
        self.assertNotIn(token, json.dumps(kst.journal(self.p)))
        with open(kst._path(self.p), encoding="utf-8") as fh:
            self.assertNotIn(token, fh.read())
        self.assertEqual(row["chosen"], kl.NOT_ENOUGH_SIGNAL)

    def test_a_torn_last_line_in_the_journal_is_ignored_not_fatal(self):
        kst.tick(self.p, 3, Fake(tie), base=1000)
        with open(kst._path(self.p), "a", encoding="utf-8") as f:
            f.write('{"level": 2, "ro')
        self.assertEqual([r["round"] for r in kst.journal(self.p)], [3])
        self.assertEqual(kst.tick(self.p, 3, Fake(tie), base=1000), [])
        self.assertEqual(self.levels(kst.tick(self.p, 6, Fake(tie), base=1000)), [2], "the torn tail is repaired by the next row")
        self.assertEqual([r["round"] for r in kst.journal(self.p)], [3, 6])

    # dry run

    def test_dry_run_gives_a_projection_row_per_level_and_writes_nothing(self):
        before = self.snapshot()
        f = Fake()
        rows = kst.tick(self.p, 9, f, dry_run=True, base=60.0, depth=4)
        self.assertEqual(self.levels(rows), [1, 2, 3, 4])
        for r in rows:
            for key in ("claude", "local_hours", "wall", "budget", "due", "default"):
                self.assertIn(key, r)
        spend = [r["claude"] for r in rows]
        self.assertTrue(all(a > b for a, b in zip(spend, spend[1:])), spend)
        self.assertLess(sum(spend), 2 * 60.0)
        self.assertEqual([r["due"] for r in rows], [True, True, True, False])
        self.assertEqual(f.calls, [])
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(kst.journal(self.p), [])

    def test_dry_run_uses_the_rates_the_journal_measured(self):
        kst.tick(self.p, 3, Fake(claude=0.5, local=2.0), base=1000)
        rates = kscreen.rates(kst.rate_rows(self.p))
        self.assertFalse(rates["full"]["default"])
        self.assertAlmostEqual(rates["full"]["claude"], 0.5)
        self.assertAlmostEqual(rates["screen"]["local"], 2.0)
        rows = kst.tick(self.p, 9, None, dry_run=True, base=60.0)
        self.assertFalse(any(r["default"] for r in rows))

    # the page's block

    def test_the_levels_block_names_each_level_its_round_and_its_last_choice(self):
        before = kst.levels_block(self.p)
        self.assertEqual([x["level"] for x in before], [1, 2, 3])
        self.assertTrue(all(x["round"] is None and x["chosen"] is None for x in before))
        kst.tick(self.p, 9, Fake(), base=1000)
        got = {x["level"]: x for x in kst.levels_block(self.p)}
        self.assertEqual(got[3]["round"], 9)
        self.assertEqual(got[3]["chosen"], ks.live(self.p, 2)["id"])
        self.assertEqual(got[2]["round"], 9)
        self.assertEqual(got[1]["round"], None, "level 1 is Rune's one genesis and has no tick")
        self.assertEqual(got[3]["cap"], kl.cap(3))

    def test_the_levels_block_says_not_enough_signal_for_a_level_that_could_not_choose(self):
        kst.tick(self.p, 9, Fake(tie), base=1000)
        got = {x["level"]: x for x in kst.levels_block(self.p)}
        self.assertEqual(got[3]["chosen"], kl.NOT_ENOUGH_SIGNAL)

    def test_the_levels_block_carries_wall_hits_and_local(self):  # T-3318
        kst.tick(self.p, 9, Fake(), base=1000)
        tick = [r for r in kst.journal(self.p) if r.get("level") == 3][-1]
        got = {x["level"]: x for x in kst.levels_block(self.p)}
        self.assertEqual((got[3]["wall"], got[3]["hits"], got[3]["local"]), (tick["wall"], tick["hits"], tick["local"]))
        with open(kst._path(self.p), "a", encoding="utf-8") as f:  # a row written before these fields existed
            f.write(json.dumps({"level": 2, "round": 8, "chosen": "old"}) + "\n")
        got = {x["level"]: x for x in kst.levels_block(self.p)}
        self.assertEqual(got[2]["chosen"], "old")
        self.assertFalse({"wall", "hits", "local"} & set(got[2]))

    def test_the_levels_block_is_empty_below_depth_two_and_rides_on_the_rune_export(self):
        self.assertEqual(len(rune._kalevala(self.p)["levels"]), 3)
        m = kalevala.load(self.p)
        m["depth"] = 1
        kalevala._save(self.p, m)
        self.assertEqual(kst.levels_block(self.p), [])
        self.assertNotIn("levels", rune._kalevala(self.p))

    def test_a_hand_edited_journal_shows_only_bounded_strings(self):
        with open(kst._path(self.p), "w", encoding="utf-8") as f:
            f.write(json.dumps({"level": 3, "round": 9, "chosen": "<img src=x onerror=alert(1)>" + "x" * 500,
                                "reason": {"a": 1}, "spend": "lots", "at": 5}) + "\n")
            f.write(json.dumps({"level": "three", "round": 9, "chosen": "q"}) + "\n")
            f.write("[]\n")
        got = {x["level"]: x for x in kst.levels_block(self.p)}
        self.assertLessEqual(len(got[3]["chosen"]), 80)
        self.assertTrue(got[3]["chosen"].startswith("<img"), "escaping is the page's job: it draws text only")
        self.assertIsNone(got[3]["reason"])
        self.assertIsNone(got[3]["spend"])
        self.assertIsNone(got[3]["at"])

    def test_the_levels_block_bounds_wall_and_hits(self):  # T-3318: a hand-edited number is a float or None, never a crash
        with open(kst._path(self.p), "w", encoding="utf-8") as f:
            f.write(json.dumps({"level": 3, "round": 9, "wall": 10 ** 400, "hits": True, "local": "lots"}) + "\n")
            f.write(json.dumps({"level": 2, "round": 9, "wall": 2.5, "hits": 3, "local": float("inf")}) + "\n")
        got = {x["level"]: x for x in kst.levels_block(self.p)}
        self.assertEqual((got[3]["wall"], got[3]["hits"], got[3]["local"]), (None, None, None))
        self.assertEqual((got[2]["wall"], got[2]["hits"], got[2]["local"]), (2.5, 3.0, None))
