"""T-5043 (slice of T-4339): levelcache is the pure arithmetic and store under Kalevala's levels: a (setup, scenario)
result cache that never reruns a graded pair, a level budget that is a fixed fraction of the level below it (so the
total across any depth stays under twice the total of depth 2), and a tick rule (level k ticks once per `every`
rounds of level k-1)."""
import json
import os
import sys
import threading
import unittest
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import levelcache as lc  # noqa: E402

SETUP = {"model": "m1", "knobs": {"b": 2, "a": 1}}
SCEN = {"id": "s-1", "kind": "bench"}


class Cache(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.dir = os.path.join(self.tmp, "lc")

    def test_missing_is_none_and_put_then_get(self):
        self.assertIsNone(lc.get(self.dir, SETUP, SCEN))
        self.assertFalse(lc.has(self.dir, SETUP, SCEN))
        lc.put(self.dir, SETUP, SCEN, {"score": 0.75, "ok": True})
        self.assertTrue(lc.has(self.dir, SETUP, SCEN))
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), {"score": 0.75, "ok": True})

    def test_key_ignores_dict_order_and_tells_pairs_apart(self):
        flipped = {"knobs": {"a": 1, "b": 2}, "model": "m1"}
        self.assertEqual(lc.key(SETUP, SCEN), lc.key(flipped, SCEN))
        self.assertNotEqual(lc.key(SETUP, SCEN), lc.key(SETUP, {"id": "s-2", "kind": "bench"}))
        self.assertNotEqual(lc.key(SETUP, SCEN), lc.key({"model": "m2"}, SCEN))
        # setup and scenario are not interchangeable: swapping them is another pair
        self.assertNotEqual(lc.key("a", "b"), lc.key("b", "a"))
        # the join is not ambiguous: ("ab", "c") is not ("a", "bc")
        self.assertNotEqual(lc.key("ab", "c"), lc.key("a", "bc"))

    def test_grader_change_invalidates_disk_and_process_results_without_deleting_the_old_grade(self):
        old = lc.key(SETUP, SCEN)
        lc.put(self.dir, SETUP, SCEN, 1)
        broken = object()
        self.assertIs(lc.run(self.dir, "bad", SCEN, lambda: broken, on_error=lambda e: None), broken)
        with mock.patch.object(lc, "GRADER_VERSION", "next"):
            self.assertNotEqual(lc.key(SETUP, SCEN), old)
            self.assertFalse(lc.has(self.dir, SETUP, SCEN))
            self.assertIsNone(lc.get(self.dir, SETUP, SCEN))
            self.assertEqual(lc.run(self.dir, "bad", SCEN, lambda: 2), 2)
            self.assertEqual(lc.run(self.dir, SETUP, SCEN, lambda: 3), 3)
            self.assertEqual(lc.run(self.dir, SETUP, SCEN, lambda: self.fail("already graded")), 3)
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), 1)

    def test_a_graded_pair_is_never_rerun(self):
        calls = []

        def run():
            calls.append(1)
            return {"score": 1}

        first = lc.run(self.dir, SETUP, SCEN, run)
        second = lc.run(self.dir, SETUP, SCEN, run)
        self.assertEqual((first, second), ({"score": 1}, {"score": 1}))
        self.assertEqual(len(calls), 1)
        lc.run(self.dir, SETUP, {"id": "other"}, run)
        self.assertEqual(len(calls), 2)

    def test_the_first_graded_result_stands(self):
        self.assertTrue(lc.put(self.dir, SETUP, SCEN, {"score": 1}))
        self.assertFalse(lc.put(self.dir, SETUP, SCEN, {"score": 9}))
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), {"score": 1})

    def test_a_falsy_result_is_still_a_cached_result(self):
        calls = []
        for _ in range(2):
            lc.run(self.dir, SETUP, SCEN, lambda: calls.append(1) or 0)
        self.assertEqual(len(calls), 1)
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), 0)

    def test_a_failed_run_is_not_cached(self):
        def boom():
            raise RuntimeError("model down")

        with self.assertRaises(RuntimeError):
            lc.run(self.dir, SETUP, SCEN, boom)
        self.assertFalse(lc.has(self.dir, SETUP, SCEN))
        self.assertEqual(lc.run(self.dir, SETUP, SCEN, lambda: {"score": 2}), {"score": 2})

    def test_it_survives_a_new_process_and_a_torn_file(self):
        lc.put(self.dir, SETUP, SCEN, {"score": 3})
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), {"score": 3})  # read back from the file
        path = lc.path(self.dir, SETUP, SCEN)
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"result": ')  # a torn write: the pair counts as missing, not as a crash
        self.assertIsNone(lc.get(self.dir, SETUP, SCEN))
        self.assertTrue(lc.put(self.dir, SETUP, SCEN, {"score": 4}))
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), {"score": 4})

    def test_the_stored_file_is_inside_the_dir_whatever_the_names(self):
        evil = {"id": "../../../etc/passwd"}
        lc.put(self.dir, evil, evil, {"x": 1})
        p = os.path.realpath(lc.path(self.dir, evil, evil))
        self.assertTrue(p.startswith(os.path.realpath(self.dir) + os.sep), p)
        self.assertEqual(lc.get(self.dir, evil, evil), {"x": 1})

    def test_stats_count_what_is_stored(self):
        self.assertEqual(lc.count(self.dir), 0)
        lc.put(self.dir, SETUP, SCEN, 1)
        lc.put(self.dir, SETUP, {"id": "s-2"}, 2)
        lc.put(self.dir, SETUP, SCEN, 3)  # a repeat adds nothing
        self.assertEqual(lc.count(self.dir), 2)

    def test_racing_writers_store_one_result_and_all_read_it(self):
        out = []

        def go(n):
            out.append(lc.put(self.dir, SETUP, SCEN, {"n": n}))

        ts = [threading.Thread(target=go, args=(n,)) for n in range(8)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        self.assertEqual(out.count(True), 1)
        with open(lc.path(self.dir, SETUP, SCEN), encoding="utf-8") as f:
            stored = json.load(f)
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), stored["result"])
        self.assertEqual(lc.count(self.dir), 1)

    def test_a_result_that_is_not_json_is_refused_not_half_written(self):
        with self.assertRaises(TypeError):
            lc.put(self.dir, SETUP, SCEN, {"bad": object()})
        self.assertFalse(lc.has(self.dir, SETUP, SCEN))
        self.assertEqual(lc.count(self.dir), 0)


    def test_a_nan_or_inf_result_is_stored_and_never_rerun(self):
        n = []

        def runner():
            n.append(1)
            return float("nan")

        got = lc.run(self.dir, SETUP, SCEN, runner)
        self.assertTrue(got != got)
        again = lc.run(self.dir, SETUP, SCEN, runner)
        self.assertTrue(again != again)  # the stored NaN, read back
        self.assertEqual(len(n), 1)
        lc.put(self.dir, SETUP, {"id": "inf"}, float("inf"))
        self.assertEqual(lc.get(self.dir, SETUP, {"id": "inf"}), float("inf"))

    def test_a_result_that_cannot_be_stored_is_still_returned_and_reported(self):
        errs = []
        cyc = []
        cyc.append(cyc)
        got = lc.run(self.dir, SETUP, SCEN, lambda: cyc, on_error=errs.append)
        self.assertIs(got, cyc)  # the runner's own result, not lost
        self.assertEqual(len(errs), 1)
        self.assertIsInstance(errs[0], ValueError)
        self.assertFalse(lc.has(self.dir, SETUP, SCEN))
        # the paid pair is not run again by the next call in this process, though nothing reached the disk
        again = lc.run(self.dir, SETUP, SCEN, lambda: self.fail("rerun"), on_error=errs.append)
        self.assertIs(again[0], again, "the same circular result, as a copy of its own")

    def test_a_disk_failure_on_store_does_not_rerun_the_paid_pair(self):
        errs = []
        orig = lc.c.write_atomic

        def full_disk(*a, **k):
            raise OSError("no space left")

        lc.c.write_atomic = full_disk
        try:
            got = lc.run(self.dir, SETUP, SCEN, lambda: {"score": 5}, on_error=errs.append)
            again = lc.run(self.dir, SETUP, SCEN, lambda: self.fail("rerun"), on_error=errs.append)
        finally:
            lc.c.write_atomic = orig
        self.assertEqual((got, again), ({"score": 5}, {"score": 5}))
        self.assertIsInstance(errs[0], OSError)
        self.assertFalse(lc.has(self.dir, SETUP, SCEN))

    def test_an_unstored_result_is_the_stored_form_on_every_later_call_and_a_mutation_never_reaches_it(self):  # T-7535
        calls, errs = [], []

        def full_disk(*a, **k):
            raise OSError("no space left")

        def runner():
            calls.append(1)
            return {"score": 5, "parts": (1, 2)}

        orig = lc.c.write_atomic
        lc.c.write_atomic = full_disk
        try:
            first = lc.run(self.dir, SETUP, SCEN, runner, on_error=errs.append)
            self.assertEqual(first, {"score": 5, "parts": [1, 2]}, "the first call gives the form later ones do")
            first["score"], first["parts"] = 99, "mutated by the caller"
            second = lc.run(self.dir, SETUP, SCEN, runner, on_error=errs.append)
            third = lc.run(self.dir, SETUP, SCEN, runner, on_error=errs.append)
        finally:
            lc.c.write_atomic = orig
        self.assertEqual(second, {"score": 5, "parts": [1, 2]}, "the JSON-decoded form, unmutated")
        self.assertIsNot(second, third, "each later call gets a fresh copy")
        self.assertEqual(len(calls), 1, "the paid pair runs once")
        # the disk takes files again: the next call stores the grade, so a new process does not pay for it
        self.assertEqual(lc.run(self.dir, SETUP, SCEN, runner, on_error=errs.append), {"score": 5, "parts": [1, 2]})
        with mock.patch.dict(lc._UNSTORED, clear=True):
            self.assertEqual(lc.run(self.dir, SETUP, SCEN, runner), {"score": 5, "parts": [1, 2]})
        self.assertEqual((len(calls), len(errs)), (1, 1))

    def test_a_dict_key_json_would_turn_into_a_string_is_refused(self):
        # {1: "a"} and {"1": "a"} serialize alike; the key must tell them apart or one pair serves another's result
        with self.assertRaises(TypeError):
            lc.key({1: "a"}, SCEN)
        self.assertNotEqual(lc.key({"1": "a"}, SCEN), lc.key({"1": "a"}, {"id": "x"}))

    def test_an_over_deep_corrupt_file_counts_as_missing(self):
        lc.put(self.dir, SETUP, SCEN, 1)
        with open(lc.path(self.dir, SETUP, SCEN), "w", encoding="utf-8") as f:
            f.write("[" * 100000)
        self.assertIsNone(lc.get(self.dir, SETUP, SCEN))
        self.assertFalse(lc.has(self.dir, SETUP, SCEN))

    def test_a_stored_result_is_private_to_the_owner(self):
        lc.put(self.dir, SETUP, SCEN, {"answer": "model text"})
        self.assertEqual(os.stat(lc.path(self.dir, SETUP, SCEN)).st_mode & 0o777, 0o600)

    def test_directory_lock_does_not_lose_a_paid_result(self):
        # T-7532: another caller can hold the cache-directory lock past the writer's wait budget.
        errs = []
        with lc.c.lock(self.dir):
            got = lc.run(self.dir, SETUP, SCEN, lambda: {"score": 3}, on_error=errs.append)
        self.assertEqual(got, {"score": 3})
        self.assertEqual(errs, [])
        with mock.patch.dict(lc._UNSTORED, clear=True):  # a subsequent process has no in-memory fallback
            self.assertEqual(lc.run(self.dir, SETUP, SCEN, lambda: self.fail("paid again")), got)

    def test_torn_entry_can_be_repaired_under_contention_and_becomes_private(self):
        with lc.c.lock(self.dir):
            path = lc.path(self.dir, SETUP, SCEN)
            with open(path, "w") as f:
                f.write("{")
            os.chmod(path, 0o644)
            self.assertTrue(lc.put(self.dir, SETUP, SCEN, {"score": 5}))
            self.assertFalse(lc.put(self.dir, SETUP, SCEN, {"score": 7}))
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), {"score": 5})
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)

    def test_a_late_writer_reads_the_winner_and_never_publishes_a_partial_pair(self):
        path = lc.path(self.dir, SETUP, SCEN)
        winner = {"key": lc.key(SETUP, SCEN), "result": {"score": 1}}
        link = os.link

        def win_first(src, dest):
            self.assertFalse(os.path.exists(dest))
            self.assertEqual(os.stat(src).st_mode & 0o777, 0o600)
            with open(src, encoding="utf-8") as f:
                self.assertEqual(json.load(f)["result"], {"score": 2})
            lc.c.write_atomic(dest, json.dumps(winner), mode=0o600)
            link(src, dest)  # the real exclusive publish must lose

        with mock.patch.object(lc.os, "link", side_effect=win_first):
            self.assertEqual(lc.run(self.dir, SETUP, SCEN, lambda: {"score": 2}), winner["result"])
        self.assertEqual(os.listdir(self.dir), [os.path.basename(path)])
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), winner["result"])

    def test_a_late_repair_never_overwrites_the_first_repaired_grade(self):
        path = lc.path(self.dir, SETUP, SCEN)
        lc.c.write_atomic(path, "{")
        take = lc.c._flock_wait

        def repair_first(f, *args, **kwargs):
            lc.c.write_atomic(path, json.dumps({"key": lc.key(SETUP, SCEN), "result": 1}), mode=0o600)
            return take(f, *args, **kwargs)

        with mock.patch.object(lc.c, "_flock_wait", side_effect=repair_first):
            self.assertFalse(lc.put(self.dir, SETUP, SCEN, 2))
        self.assertEqual(lc.get(self.dir, SETUP, SCEN), 1)

    def test_failed_publication_leaves_no_entry_or_temporary_file(self):
        errs = []
        with mock.patch.object(lc.os, "link", side_effect=PermissionError("read only")):
            self.assertEqual(lc.run(self.dir, SETUP, SCEN, lambda: 99, on_error=errs.append), 99)
        self.assertEqual(len(errs), 1)
        self.assertIsInstance(errs[0], PermissionError)
        self.assertEqual(os.listdir(self.dir), [])
        self.assertEqual(lc.run(self.dir, SETUP, SCEN, lambda: self.fail("paid again")), 99)

    def test_the_first_run_returns_the_stored_form_like_later_ones(self):
        first = lc.run(self.dir, SETUP, SCEN, lambda: {"t": (1, 2)})
        again = lc.run(self.dir, SETUP, SCEN, lambda: self.fail("rerun"))
        self.assertEqual(first, {"t": [1, 2]})
        self.assertEqual(first, again)
        other = {"id": "s-2"}
        first = lc.run(self.dir, SETUP, other, lambda: {1: "a"})
        self.assertEqual(first, {"1": "a"})
        self.assertEqual(first, lc.run(self.dir, SETUP, other, lambda: self.fail("rerun")))


class Budget(unittest.TestCase):
    def test_each_level_is_a_fixed_fraction_of_the_one_below(self):
        b = [lc.budget(k, 100.0, 0.5) for k in range(5)]
        self.assertEqual(b, [100.0, 50.0, 25.0, 12.5, 6.25])
        for k in range(1, 5):
            self.assertAlmostEqual(b[k] / b[k - 1], 0.5)
        self.assertAlmostEqual(lc.budget(3, 10, 0.25), 10 * 0.25 ** 3)

    def test_the_default_fraction_is_half(self):
        self.assertEqual(lc.FRAC, 0.5)
        self.assertEqual(lc.budget(1, 8), 4.0)

    def test_total_across_any_depth_stays_under_twice_depth_2(self):
        for frac in (0.1, 0.25, 0.4, 0.5):
            cap = 2 * lc.total(2, 100.0, frac)
            for depth in (1, 2, 3, 5, 10, 50, lc.MAX_DEPTH):
                t = lc.total(depth, 100.0, frac)
                self.assertLess(t, cap, (frac, depth))
                # and under twice the top level's own budget, the stronger reading of the same rule
                # (never past it; at depth 64 with 0.5 a float rounds the sum up to the limit itself)
                self.assertLessEqual(t, 2 * 100.0, (frac, depth))
                if depth <= 50:
                    self.assertLess(t, 2 * 100.0, (frac, depth))

    def test_total_is_the_sum_of_the_levels(self):
        self.assertAlmostEqual(lc.total(4, 80.0, 0.5), 80 + 40 + 20 + 10)
        self.assertEqual(lc.total(0, 80.0, 0.5), 0.0)
        self.assertEqual(lc.total(1, 80.0, 0.5), 80.0)

    def test_split_lists_every_level_and_sums_to_total(self):
        s = lc.split(4, 80.0, 0.5)
        self.assertEqual(s, [80.0, 40.0, 20.0, 10.0])
        self.assertAlmostEqual(sum(s), lc.total(4, 80.0, 0.5))
        self.assertEqual(lc.split(0, 80.0), [])

    def test_a_fraction_that_breaks_the_bound_is_refused(self):
        for bad in (0, -0.1, 0.51, 1, 2, float("nan"), float("inf"), "x", None, True):
            with self.assertRaises(ValueError, msg=repr(bad)):
                lc.budget(1, 10, bad)
            with self.assertRaises(ValueError, msg=repr(bad)):
                lc.total(3, 10, bad)

    def test_bad_depth_or_base_is_refused(self):
        for bad in (-1, 1.5, "2", None, True):
            with self.assertRaises(ValueError, msg=repr(bad)):
                lc.budget(bad, 10)
        for bad in (-1, 1.5, "2", None, True):
            with self.assertRaises(ValueError, msg=repr(bad)):
                lc.total(bad, 10)
        for bad in (-1.0, float("nan"), float("inf"), "x", None):
            with self.assertRaises(ValueError, msg=repr(bad)):
                lc.budget(1, bad)
        with self.assertRaises(ValueError):
            lc.total(lc.MAX_DEPTH + 1, 10)  # depth is bounded, not an open loop

    def test_a_zero_base_is_a_zero_budget(self):
        self.assertEqual(lc.budget(2, 0), 0.0)
        self.assertEqual(lc.total(3, 0), 0.0)


class Ticks(unittest.TestCase):
    def test_level_k_ticks_once_per_every_rounds_of_the_level_below(self):
        # every=3: level 0 ticks each round, level 1 once per 3, level 2 once per 9
        self.assertEqual(lc.ticks(0, 27, 3), 27)
        self.assertEqual(lc.ticks(1, 27, 3), 9)
        self.assertEqual(lc.ticks(2, 27, 3), 3)
        self.assertEqual(lc.ticks(3, 27, 3), 1)
        self.assertEqual(lc.ticks(1, 8, 3), 2)  # a part round does not tick
        self.assertEqual(lc.ticks(1, 2, 3), 0)

    def test_ticks_of_a_level_are_ticks_of_the_one_below_over_every(self):
        for k in range(1, 5):
            for rounds in (0, 1, 5, 40, 81, 200):
                self.assertEqual(lc.ticks(k, rounds, 4), lc.ticks(k - 1, rounds, 4) // 4)

    def test_due_names_the_rounds_a_level_ticks_on(self):
        self.assertEqual([r for r in range(1, 13) if lc.due(1, r, 3)], [3, 6, 9, 12])
        self.assertEqual([r for r in range(1, 28) if lc.due(2, r, 3)], [9, 18, 27])
        self.assertTrue(all(lc.due(0, r, 3) for r in range(1, 6)))
        self.assertFalse(lc.due(1, 0, 3))  # before the first round nothing ticks
        for k in range(0, 4):
            self.assertEqual(sum(lc.due(k, r, 3) for r in range(1, 100)), lc.ticks(k, 99, 3))

    def test_every_default_is_several(self):
        self.assertGreaterEqual(lc.EVERY, 2)
        self.assertEqual(lc.ticks(1, lc.EVERY * 5), 5)

    def test_bad_arguments_are_refused(self):
        for args in ((-1, 5, 3), (1, -5, 3), (1, 5, 1), (1, 5, 0), (1, 5, 2.5), (1.5, 5, 3), (1, "5", 3)):
            with self.assertRaises(ValueError, msg=repr(args)):
                lc.ticks(*args)
            with self.assertRaises(ValueError, msg=repr(args)):
                lc.due(*args)
        with self.assertRaises(ValueError):
            lc.ticks(lc.MAX_DEPTH + 1, 5, 3)

    def test_a_deep_level_does_not_build_a_huge_number(self):
        self.assertEqual(lc.ticks(lc.MAX_DEPTH, 10 ** 6, 10), 0)


if __name__ == "__main__":
    unittest.main()
