"""T-4997 (slice of T-3112): the local arm gate. A local writer joins a work type only when its gate-pass rate and its
pick rate both clear the strongest other writer's by a bar that comes from how many picks stand behind the two rates;
every decision is recorded, and a second identical run records nothing."""
# map-links: plugin/lib/sampo/worksarm.py
import json
import os
import shutil
import subprocess
import sys
import threading
import unittest

from helpers import LIB, SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core as c  # noqa: E402
from sampo import worksarm  # noqa: E402


def w(made=100, passed=50, shown=100, picked=50, local=False):
    return {"local": local, "made": made, "passed": passed, "shown": shown, "picked": picked}


class Bar(unittest.TestCase):
    def test_no_picks_no_bar(self):
        self.assertIsNone(worksarm.bar(0, 50))
        self.assertIsNone(worksarm.bar(50, 0))

    def test_the_bar_is_positive_and_shrinks_as_picks_grow(self):
        few, many = worksarm.bar(10, 10), worksarm.bar(400, 400)
        self.assertGreater(few, many)
        self.assertGreater(many, 0)

    def test_the_thinner_side_sets_the_bar(self):
        self.assertGreater(worksarm.bar(10, 400), worksarm.bar(400, 400))
        self.assertEqual(worksarm.bar(10, 400), worksarm.bar(400, 10))


class Decide(unittest.TestCase):
    def test_a_clear_win_on_both_rates_joins(self):
        d = worksarm.decide("flag", {"claude": w(passed=50, picked=40), "qwen": w(passed=90, picked=80, local=True)}, "qwen")
        self.assertTrue(d["joined"], d)
        self.assertEqual((d["type"], d["writer"], d["vs"]), ("flag", "qwen", "claude"))
        self.assertAlmostEqual(d["gate"], 0.9)
        self.assertAlmostEqual(d["pick"], 0.8)
        self.assertGreater(d["bar"], 0)

    def test_a_win_on_gate_alone_stays_out(self):
        d = worksarm.decide("flag", {"claude": w(passed=50, picked=60), "qwen": w(passed=95, picked=40, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("pick", d["why"])

    def test_a_win_on_picks_alone_stays_out(self):
        d = worksarm.decide("flag", {"claude": w(passed=80, picked=40), "qwen": w(passed=50, picked=95, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("gate", d["why"])

    def test_a_lead_inside_the_bar_stays_out(self):
        d = worksarm.decide("flag", {"claude": w(passed=50, picked=50), "qwen": w(passed=52, picked=52, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertGreater(d["bar"], 0.02)

    def test_equal_rates_never_join(self):
        d = worksarm.decide("flag", {"claude": w(), "qwen": w(local=True)}, "qwen")
        self.assertFalse(d["joined"])

    def test_the_same_lead_joins_on_many_picks_and_not_on_few(self):
        lead = lambda n: {"claude": w(made=n, passed=n // 2, shown=n, picked=n // 2),
                          "qwen": w(made=n, passed=int(n * 0.7), shown=n, picked=int(n * 0.7), local=True)}
        self.assertFalse(worksarm.decide("flag", lead(20), "qwen")["joined"])
        self.assertTrue(worksarm.decide("flag", lead(400), "qwen")["joined"])

    def test_few_picks_stay_out_and_say_so(self):
        d = worksarm.decide("flag", {"claude": w(), "qwen": w(passed=10, made=10, shown=2, picked=2, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("picks", d["why"])

    def test_no_picks_at_all(self):
        d = worksarm.decide("flag", {"claude": w(shown=0, picked=0), "qwen": w(shown=0, picked=0, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIsNone(d["bar"])
        self.assertIn("picks", d["why"])

    def test_a_lone_writer_has_nobody_to_beat(self):
        d = worksarm.decide("flag", {"qwen": w(local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("other writer", d["why"])

    def test_empty_stats_and_an_unknown_writer(self):
        self.assertFalse(worksarm.decide("flag", {}, "qwen")["joined"])
        self.assertFalse(worksarm.decide("flag", {"claude": w()}, "qwen")["joined"])

    def test_the_strongest_other_writer_is_the_one_to_beat(self):
        stats = {"weak": w(passed=20, picked=20), "claude": w(passed=60, picked=60), "mid": w(passed=40, picked=40),
                 "qwen": w(passed=64, picked=64, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertEqual(d["vs"], "claude")
        self.assertFalse(d["joined"])

    def test_the_gate_leader_is_compared_even_when_another_writer_leads_on_picks(self):
        # pickfan has the top pick rate, claude the top gate rate: qwen must clear claude's gate, not pickfan's
        stats = {"claude": w(passed=95, shown=1000, picked=600), "pickfan": w(passed=50, shown=1000, picked=900),
                 "qwen": w(passed=90, shown=1000, picked=990, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertFalse(d["joined"], d)
        self.assertIn("gate", d["why"])
        self.assertAlmostEqual(d["vs_gate"], 0.95)

    def test_the_record_names_each_rival_beside_its_own_rate(self):
        # claude leads the gate rate, pickfan the pick rate: each is named beside the rate it was held to
        stats = {"claude": w(passed=95, shown=1000, picked=600), "pickfan": w(passed=50, shown=1000, picked=900),
                 "qwen": w(passed=90, shown=1000, picked=990, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertEqual(d["vs"], "claude", d)
        self.assertAlmostEqual(d["vs_gate"], 0.95)
        self.assertEqual(d.get("vs_pick_by"), "pickfan", d)
        self.assertAlmostEqual(d["vs_pick"], 0.9)

    def test_a_single_rival_is_named_on_both_rates(self):
        d = worksarm.decide("flag", {"claude": w(passed=50, picked=40), "qwen": w(passed=90, picked=80, local=True)}, "qwen")
        self.assertEqual((d["vs"], d.get("vs_pick_by")), ("claude", "claude"), d)

    def test_the_gate_run_floor_does_not_follow_the_pick_floor(self):
        real = worksarm.MIN_PICKS
        self.addCleanup(setattr, worksarm, "MIN_PICKS", real)
        for floor in (1, 5, 100, 101):
            worksarm.MIN_PICKS = floor
            d = worksarm.decide("flag", {"claude": w(passed=40, picked=40),
                                         "qwen": w(made=4, passed=4, shown=100, picked=95, local=True)}, "qwen")
            self.assertFalse(d["joined"], (floor, d))
            self.assertIn("gate runs (4 <", d["why"], (floor, d))

    def test_a_writer_short_on_both_samples_sees_both_reasons(self):
        stats = {"claude": w(), "qwen": w(made=4, passed=4, shown=3, picked=3, local=True)}
        row = worksarm.decide("flag", stats, "qwen")
        self.assertFalse(row["joined"])
        self.assertIn("gate runs (4 < 5)", row["why"])
        self.assertIn("picks (3 < 5)", row["why"])

    def test_a_tie_for_strongest_goes_to_the_higher_gate_then_the_name(self):
        stats = {"b": w(passed=70, picked=50), "a": w(passed=60, picked=50), "c": w(passed=70, picked=50),
                 "qwen": w(passed=95, picked=95, local=True)}
        self.assertEqual(worksarm.decide("flag", stats, "qwen")["vs"], "b")

    def test_another_local_writer_counts_as_a_writer_to_beat(self):
        stats = {"claude": w(passed=20, picked=20), "gemma": w(passed=80, picked=80, local=True),
                 "qwen": w(passed=82, picked=82, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertEqual(d["vs"], "gemma")
        self.assertFalse(d["joined"])

    def test_a_writer_that_is_not_local_is_not_decided(self):
        d = worksarm.decide("flag", {"claude": w(), "qwen": w(passed=99, picked=99)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("not local", d["why"])

    def test_unreadable_stats_never_join(self):
        bad = [w(passed=101), w(picked=101), w(made=-1), w(shown=True), {"local": True, "made": "x"}, None, 7]
        for b in bad:
            if isinstance(b, dict):
                b = dict(b, local=True)
            d = worksarm.decide("flag", {"claude": w(), "qwen": b}, "qwen")
            self.assertFalse(d["joined"], b)
            self.assertIn("unreadable", d["why"], b)

    def test_an_unreadable_rival_blocks_a_join(self):
        stats = {"junk": w(passed=999), "claude": w(passed=40, picked=40), "qwen": w(passed=95, picked=95, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("rival stats unreadable: junk", d["why"])

    def test_a_corrupt_leader_cannot_be_dodged_by_beating_a_weaker_rival(self):
        stats = {"claude": {"local": False, "made": "90", "passed": 90, "shown": 100, "picked": 80},
                 "weak": w(passed=20, picked=20), "qwen": w(passed=95, picked=95, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("rival stats unreadable: claude", d["why"])

    def test_a_rival_with_no_gate_runs_is_named_as_such(self):
        stats = {"claude": w(made=0, passed=0, picked=80), "weak": w(passed=20, picked=20),
                 "qwen": w(passed=95, picked=95, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("no gate runs: claude", d["why"])
        self.assertNotIn("unreadable", d["why"])

    def test_an_unreadable_rival_is_not_hidden_by_a_zero_run_one(self):
        stats = {"claude": w(made=0, passed=0, picked=80), "junk": w(passed=999),
                 "qwen": w(passed=95, picked=95, local=True)}
        d = worksarm.decide("flag", stats, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("rival stats unreadable: junk", d["why"])

    def test_a_huge_count_is_unreadable_not_a_crash(self):
        big = 10 ** 400
        d = worksarm.decide("flag", {"claude": w(), "qwen": w(made=big, passed=big, shown=big, picked=1, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("unreadable", d["why"])
        out = worksarm.decide_all({"a": {"claude": w(), "qwen": w(made=big, passed=big, shown=big, picked=1, local=True)},
                                   "b": {"claude": w(passed=40, picked=40), "qwen": w(passed=95, picked=95, local=True)}})
        self.assertEqual([(d["type"], d["joined"]) for d in out], [("a", False), ("b", True)])

    def test_one_decide_that_raises_does_not_take_the_rest_down(self):
        real = worksarm.decide

        def boom(kind, writers, name):
            if kind == "a":
                raise OverflowError("x")
            return real(kind, writers, name)
        worksarm.decide = boom
        self.addCleanup(setattr, worksarm, "decide", real)
        out = worksarm.decide_all({"a": {"q": w(local=True)}, "b": {"claude": w(passed=40, picked=40),
                                                                    "qwen": w(passed=95, picked=95, local=True)}})
        self.assertEqual([(d["type"], d["joined"]) for d in out], [("a", False), ("b", True)])

    def test_gate_evidence_of_one_piece_does_not_join(self):
        d = worksarm.decide("flag", {"claude": w(passed=50, picked=40),
                                     "qwen": w(made=1, passed=1, shown=100, picked=90, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("gate runs", d["why"])

    def test_a_rival_with_few_gate_runs_does_not_set_a_join(self):
        d = worksarm.decide("flag", {"claude": w(made=1, passed=0, picked=40), "qwen": w(passed=95, picked=95, local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("gate runs", d["why"])

    def test_a_lone_rival_without_picks_says_with_picks(self):
        d = worksarm.decide("flag", {"claude": w(shown=0, picked=0), "qwen": w(local=True)}, "qwen")
        self.assertFalse(d["joined"])
        self.assertIn("with picks", d["why"])

    def test_the_lead_is_rounded_to_nine_decimals(self):
        # a lead that is the bar up to float noise still counts as reaching it
        b = worksarm.bar(100, 100)
        real = worksarm.bar
        worksarm.bar = lambda n, m: 0.3
        self.addCleanup(setattr, worksarm, "bar", real)
        self.assertNotEqual(0.7 - 0.4, 0.3)  # float noise puts the raw lead just under the bar
        d = worksarm.decide("flag", {"claude": w(passed=40, picked=40),
                                     "qwen": w(passed=70, picked=70, local=True)}, "qwen")
        self.assertTrue(d["joined"], (b, d))
        self.assertEqual(d["bar"], 0.3)

    def test_the_size_caps_cut_types_and_writers_and_count_the_cut(self):
        old = (worksarm.MAX_TYPES, worksarm.MAX_WRITERS)
        worksarm.MAX_TYPES, worksarm.MAX_WRITERS = 2, 2
        self.addCleanup(lambda: setattr(worksarm, "MAX_TYPES", old[0]) or setattr(worksarm, "MAX_WRITERS", old[1]))
        stats = {k: {"a": w(), "b": w(local=True), "c": w(local=True)} for k in ("t1", "t2", "t3")}
        decided, cut = worksarm._decide(stats)
        self.assertEqual(cut, 1 + 2 * 1)  # one type past the cap, one writer past the cap in each kept type
        self.assertEqual([(d["type"], d["writer"]) for d in decided], [("t1", "b"), ("t2", "b")])
        out = worksarm.run(stats, write=False)
        self.assertEqual(out["cut"], 3)

    def test_a_writer_with_no_gate_runs_has_no_rate(self):
        d = worksarm.decide("flag", {"claude": w(), "qwen": w(made=0, passed=0, local=True)}, "qwen")
        self.assertFalse(d["joined"])

    def test_decide_all_covers_each_local_writer_of_each_type_in_order(self):
        stats = {"wave": {"claude": w(passed=40, picked=40), "qwen": w(passed=95, picked=95, local=True)},
                 "flag": {"claude": w(passed=60, picked=60), "qwen": w(passed=40, picked=40, local=True),
                          "gemma": w(passed=97, picked=97, local=True)}}
        got = [(d["type"], d["writer"], d["joined"]) for d in worksarm.decide_all(stats)]
        self.assertEqual(got, [("flag", "gemma", True), ("flag", "qwen", False), ("wave", "qwen", True)])

    def test_decide_all_of_nothing(self):
        self.assertEqual(worksarm.decide_all({}), [])
        self.assertEqual(worksarm.decide_all(None), [])
        self.assertEqual(worksarm.decide_all({"flag": "nope"}), [])

    def test_long_names_are_cut_in_the_decision(self):
        d = worksarm.decide("t" * 500, {"claude": w(), "q" * 500: w(local=True)}, "q" * 500)
        self.assertLessEqual(len(d["type"]), worksarm.NAME_CAP)
        self.assertLessEqual(len(d["writer"]), worksarm.NAME_CAP)


class Record(SampoTestCase):
    STATS = {"flag": {"claude": w(passed=40, picked=40), "qwen": w(passed=95, picked=95, local=True)},
             "wave": {"claude": w(passed=90, picked=90), "qwen": w(passed=40, picked=40, local=True)}}

    def rows(self):
        path = worksarm.decisions_path()
        with open(path, encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]

    def test_each_decision_is_recorded_under_state(self):
        out = worksarm.run(self.STATS)
        self.assertEqual([d["joined"] for d in out["decided"]], [True, False])
        self.assertEqual(len(out["recorded"]), 2)
        self.assertTrue(worksarm.decisions_path().startswith(c.state_dir()))
        rows = self.rows()
        self.assertEqual([(r["type"], r["writer"], r["joined"]) for r in rows], [("flag", "qwen", True), ("wave", "qwen", False)])
        for r in rows:
            for k in ("at", "why", "gate", "pick", "bar", "vs", "vs_gate", "vs_pick", "vs_pick_by"):
                self.assertIn(k, r)

    def test_a_second_identical_run_records_nothing(self):
        worksarm.run(self.STATS)
        again = worksarm.run(self.STATS)
        self.assertEqual(again["recorded"], [])
        self.assertEqual(len(self.rows()), 2)

    def test_a_changed_decision_is_recorded_again_and_the_newest_counts(self):
        worksarm.run(self.STATS)
        later = {k: dict(v) for k, v in self.STATS.items()}
        later["flag"]["qwen"] = w(passed=30, picked=30, local=True)
        out = worksarm.run(later)
        self.assertEqual([(d["type"], d["joined"]) for d in out["recorded"]], [("flag", False)])
        self.assertEqual(len(self.rows()), 3)
        self.assertEqual(worksarm.members(), {})

    def test_a_joined_writer_that_leaves_the_stats_is_unjoined_on_the_next_run(self):
        worksarm.run(self.STATS)
        gone = {"flag": {"claude": self.STATS["flag"]["claude"]}, "wave": self.STATS["wave"]}
        out = worksarm.run(gone)
        self.assertEqual([(d["type"], d["writer"], d["joined"]) for d in out["recorded"]], [("flag", "qwen", False)])
        self.assertEqual(worksarm.members(), {})
        self.assertEqual(worksarm.run(gone)["recorded"], [])

    def test_a_joined_writer_that_stops_being_local_or_loses_its_type_is_unjoined(self):
        worksarm.run(self.STATS)
        not_local = {"flag": {"claude": self.STATS["flag"]["claude"], "qwen": w(passed=95, picked=95, local=False)}}
        self.assertEqual([(d["type"], d["joined"]) for d in worksarm.run(not_local)["recorded"]], [("flag", False)])
        self.assertEqual(worksarm.members(), {})
        worksarm.run(self.STATS)
        self.assertEqual(worksarm.members(), {"flag": ["qwen"]})
        self.assertEqual([(d["type"], d["joined"]) for d in worksarm.run({})["recorded"]], [("flag", False)])
        self.assertEqual(worksarm.members(), {})

    def test_members_reads_the_newest_decision_per_type_and_writer(self):
        worksarm.run(self.STATS)
        self.assertEqual(worksarm.members(), {"flag": ["qwen"]})

    def test_a_long_record_is_read_whole_so_old_keys_stay_members_and_booked(self):
        worksarm.run(self.STATS)
        path = worksarm.decisions_path()
        with open(path, "a", encoding="utf-8") as f:
            for i in range(2500):  # churn on other keys, newer than the stable key's row
                f.write(json.dumps({"type": "t%d" % i, "writer": "x", "joined": False, "why": "n"}) + "\n")
        self.assertEqual(worksarm.members(), {"flag": ["qwen"]})
        self.assertEqual(worksarm.run(self.STATS)["recorded"], [])

    def test_members_of_no_record(self):
        self.assertEqual(worksarm.members(), {})

    def test_a_torn_tail_and_foreign_rows_do_not_break_a_run(self):
        path = worksarm.decisions_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"type": "flag", "writer": "qwen", "joined": tr')
        self.assertEqual(len(worksarm.run(self.STATS)["recorded"]), 2)
        with open(path, "a", encoding="utf-8") as f:
            f.write('[1, 2]\n"text"\n')
        self.assertEqual(worksarm.run(self.STATS)["recorded"], [])
        self.assertEqual(worksarm.members(), {"flag": ["qwen"]})

    def test_a_dry_run_writes_nothing(self):
        out = worksarm.run(self.STATS, write=False)
        self.assertEqual(len(out["decided"]), 2)
        self.assertEqual(out["recorded"], [])
        self.assertFalse(os.path.exists(worksarm.decisions_path()))

    def test_two_runs_at_once_record_each_decision_once(self):
        threads = [threading.Thread(target=worksarm.run, args=(self.STATS,)) for _ in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(len(self.rows()), 2)

    def test_a_busy_lock_records_nothing_and_says_why(self):
        d = os.path.dirname(worksarm.decisions_path())
        box = {}
        with c.lock(d):  # another thread is another holder: its own open of the lock file waits on this one
            t = threading.Thread(target=lambda: box.update(worksarm.run(self.STATS, wait=0.1)))
            t.start()
            t.join()
        self.assertEqual(box["recorded"], [])
        self.assertIn("lock busy", box["reason"])
        self.assertFalse(os.path.exists(worksarm.decisions_path()))

    def test_state_is_found_from_the_state_dir_not_the_cwd(self):
        old = os.getcwd()
        os.chdir(self.tmp)
        self.addCleanup(os.chdir, old)
        worksarm.run(self.STATS)
        self.assertTrue(os.path.exists(os.path.join(c.state_dir(), "worksarm", "decisions.jsonl")))


_RUN = r"""
import json, os, sys
lib, module, stats = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
sys.path.insert(0, lib)
import importlib, importlib.util
shim = importlib.util.find_spec("fmworksarm") is not None
arm = importlib.import_module(module)
out = arm.decide_all(stats)
arm.run(stats)
real = os.path.realpath(lib) + os.sep
used = sorted(os.path.relpath(os.path.realpath(m.__file__), real) for m in list(sys.modules.values())
              if (getattr(m, "__file__", None) or "").endswith(".py") and os.path.realpath(m.__file__).startswith(real))
print(json.dumps({"shim": shim, "same": arm is sys.modules["sampo.worksarm"], "out": out, "used": used}))
"""


class ShimAbsent(SampoTestCase):
    """a2c-45: fmworksarm stays, kept for T-2742/T-2748 rename compatibility; sampo.worksarm must not lean on it."""

    STATS = {"flag": {"claude": w(passed=95, shown=1000, picked=600), "pickfan": w(passed=50, shown=1000, picked=900),
                      "qwen": w(passed=90, shown=1000, picked=990, local=True)},
             "wave": {"claude": w(made=0, passed=0, picked=80), "weak": w(passed=20, picked=20),
                      "qwen": w(passed=95, picked=95, local=True)},
             "sort": {"claude": w(made=0, passed=0, picked=80), "junk": w(passed=999),
                      "qwen": w(passed=95, picked=95, local=True)},
             "plan": {"claude": w(passed=50, picked=40), "qwen": w(passed=90, picked=80, local=True)}}

    def run_arm(self, lib, module):
        state = os.path.join(self.tmp, module)
        r = subprocess.run([sys.executable, "-I", "-c", _RUN, lib, module, json.dumps(self.STATS)],
                           env=dict(os.environ, SAMPO_STATE=state, FOREMAN_STATE=state),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        result = json.loads(r.stdout)
        with open(os.path.join(state, worksarm.LOG), encoding="utf-8") as f:
            rows = [json.loads(line) for line in f]
        for row in rows:
            self.assertTrue(row.pop("at"))
        self.assertEqual(rows, result["out"])
        return result

    def test_a_copy_without_the_shim_decides_exactly_as_the_old_import_path(self):
        old = self.run_arm(LIB, "fmworksarm")
        self.assertEqual((old["shim"], old["same"]), (True, True), "the old path is the module itself")
        self.assertEqual(len(old["out"]), 4, old["out"])
        # A disposable copy of just the files the run loaded, minus the shim: the module must not need it
        copy = os.path.join(self.tmp, "lib-without-shim")
        for rel in old["used"]:
            if rel != "fmworksarm.py":
                os.makedirs(os.path.dirname(os.path.join(copy, rel)), exist_ok=True)
                shutil.copy2(os.path.join(LIB, rel), os.path.join(copy, rel))
        self.assertFalse(os.path.exists(os.path.join(copy, "fmworksarm.py")))
        new = self.run_arm(copy, "sampo.worksarm")
        self.assertEqual(new["shim"], False, "the copy really has no shim")
        self.assertEqual(new["out"], old["out"])
        self.assertNotIn("fmworksarm.py", new["used"])


if __name__ == "__main__":
    unittest.main()
