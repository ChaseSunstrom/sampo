"""T-5183 (child k2 of T-4338): moonvec, the moons' vectors in a compact cache with a bucketed nearest search."""
# map-links: plugin/lib/sampo/moonvec.py plugin/lib/sampo/moonscale.py
import json
import math
import os
import random
import shutil
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase
from sampo import moonscale, moonvec


def unit(v):
    n = math.hypot(*v)
    return [x / n for x in v]


class Cache(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.d = tempfile.mkdtemp(prefix="moonvec-")
        self.addCleanup(shutil.rmtree, self.d, True)
        self.old = os.path.join(self.d, moonvec.LEGACY)

    def legacy(self, rows):
        with open(self.old, "w") as f:
            f.write("not json\n" + "".join(json.dumps(r) + "\n" for r in rows))

    def test_the_old_file_migrates_once_and_the_later_line_wins(self):
        self.legacy([{"id": "M-1", "model": "m", "vec": [1, 0]}, {"id": "M-2", "model": "m", "vec": [0, 1]},
                     {"id": "M-1", "model": "m", "vec": [0.5, 0.5]}, {"id": "M-3", "model": "n", "vec": [1, 2, 3]},
                     {"id": "bad", "model": "m", "vec": ["x"]}])
        self.assertTrue(moonvec.pending(self.d))
        self.assertTrue(moonvec.migrate(self.d))
        self.assertFalse(moonvec.pending(self.d))
        self.assertFalse(moonvec.migrate(self.d), "once")
        self.assertTrue(os.path.exists(self.old), "preserve the original cache for rollback")
        v = moonvec.Vectors(self.d)
        self.assertEqual(v.models(), ["m", "n"])
        self.assertEqual(sorted(v.ids("m")), ["M-1", "M-2"])
        self.assertEqual(v.load("m", ["M-1", "M-2", "gone"]), {"M-1": [0.5, 0.5], "M-2": [0.0, 1.0]})
        self.assertEqual(v.load("n", ["M-3"]), {"M-3": [1.0, 2.0, 3.0]}, "a model keeps its own dimension")

    def test_load_reads_only_the_rows_asked(self):
        v = moonvec.Vectors(self.d)
        v.append("m", {f"M-{i}": [float(i), 1.0] for i in range(1000)})
        reads = []
        real = moonvec.array.array

        class Spy(real):
            def frombytes(self, b):
                reads.append(len(b))
                return super().frombytes(b)

        moonvec.array.array = Spy
        try:
            got = moonvec.Vectors(self.d).load("m", ["M-7", "M-900"])
        finally:
            moonvec.array.array = real
        self.assertEqual(got, {"M-7": [7.0, 1.0], "M-900": [900.0, 1.0]})
        self.assertEqual(reads, [8, 8], "two rows of two floats, not the file")

    def test_later_embeds_append_to_both_files(self):
        self.legacy([{"id": "M-1", "model": "m", "vec": [1, 0]}])
        moonvec.migrate(self.d)
        v = moonvec.Vectors(self.d)
        v.append("m", {"M-2": [0.0, 1.0]})
        size = os.path.getsize(os.path.join(self.d, moonvec.BIN))
        self.assertEqual(size, 4 * 4)
        again = moonvec.Vectors(self.d)
        self.assertEqual(again.load("m", ["M-1", "M-2"]), {"M-1": [1.0, 0.0], "M-2": [0.0, 1.0]})
        with open(os.path.join(self.d, moonvec.IDX)) as f:
            self.assertEqual(len(f.read().splitlines()), 2)

    def test_a_crash_between_the_files_leaves_a_cache_that_still_reads(self):
        v = moonvec.Vectors(self.d)
        v.append("m", {"M-1": [1.0, 2.0]})
        with open(os.path.join(self.d, moonvec.IDX), "a") as f:  # an idx line whose floats never reached the bin
            f.write(json.dumps({"id": "M-2", "model": "m", "row": 2, "dim": 2}) + "\nhalf a li")
        with open(os.path.join(self.d, moonvec.BIN), "ab") as f:  # and a torn float at the bin's end
            f.write(b"\x00\x00")
        again = moonvec.Vectors(self.d)
        self.assertEqual(sorted(again.ids("m")), ["M-1"])
        again.append("m", {"M-3": [3.0, 4.0]})
        self.assertEqual(moonvec.Vectors(self.d).load("m", ["M-1", "M-3"]), {"M-1": [1.0, 2.0], "M-3": [3.0, 4.0]})

        self.assertNotIn("M-2", moonvec.Vectors(self.d).ids("m"), "new bytes never revive an incomplete row")

    def test_migration_preserves_the_original_and_ignores_invalid_floats(self):
        self.legacy([{"id": "valid", "model": "m", "vec": [0, 1]},
                     {"id": "nan", "model": "m", "vec": [math.nan, 0]},
                     {"id": "huge", "model": "m", "vec": [1e100, 0]}])
        other = self.old + ".migrated"
        with open(other, "w") as f:
            f.write("existing backup")
        with open(self.old, "rb") as f:
            original = f.read()
        moonvec.migrate(self.d)
        with open(other) as f:
            self.assertEqual(f.read(), "existing backup")
        with open(self.old, "rb") as f:
            self.assertEqual(f.read(), original)
        self.assertEqual(list(moonvec.Vectors(self.d).ids("m")), ["valid"])

    def test_linked_outputs_are_not_writable(self):
        other = os.path.join(self.d, "unrelated")
        with open(other, "wb") as f:
            f.write(b"keep")
        for name in (moonvec.BIN, moonvec.IDX):
            link = os.path.join(self.d, name)
            os.symlink(other, link)
            with self.assertRaises(OSError):
                moonvec.Vectors(self.d).append("m", {"valid": [0, 1]})
            with open(other, "rb") as f:
                self.assertEqual(f.read(), b"keep")
            os.unlink(link)

    def test_moonscale_reads_an_old_cache_through_its_own_calls(self):
        self.fm("init")
        from sampo import core as c
        p = c.find_project(self.repo)
        d = moonscale._dir(p)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, moonscale.VECTORS), "w") as f:
            f.write(json.dumps({"id": "M-1", "model": "m", "vec": [3, 4]}) + "\n")
        with c.lock(p.dir):  # streaming migration must not take the shared project lock
            got = moonscale._vectors(p)
        self.assertEqual(got.load("m", ["M-1"]), {"M-1": [3.0, 4.0]})
        self.assertTrue(os.path.exists(os.path.join(d, moonvec.IDX)))


class Nearest(unittest.TestCase):
    N, DIM = 20000, 64

    @classmethod
    def setUpClass(cls):
        r = random.Random(5183)
        cls.rep = {f"M-{i}": unit([r.gauss(0, 1) for _ in range(cls.DIM)]) for i in range(cls.N)}
        cls.keys = list(cls.rep)
        cls.r = r

    def linear(self, v, pool):
        return max(((math.sumprod(v, self.rep[y]), y) for y in pool), key=lambda t: t[0])

    def test_the_bucketed_search_finds_the_linear_neighbour_over_the_merge_bar_in_a_tenth_of_the_pool(self):
        bar, r, hits, worst = moonscale.BAR["merge"][0], self.r, 0, 0
        rep = moonvec.Representations(self.rep)  # one rep, so the index is built once and the queries reuse it, as the funnel's rows do
        for i in range(120):
            base = self.rep[r.choice(self.keys)]
            rep[f"q{i}"] = unit([x + r.gauss(0, r.uniform(0.02, 0.1)) for x in base])
        for i in range(120):
            v = rep[f"q{i}"]
            want = self.linear(v, self.keys)
            if want[0] < bar:
                continue
            sim, near = moonvec.nearest(rep, f"q{i}", self.keys)
            hits += 1
            worst = max(worst, rep.index.compared)
            self.assertEqual(near, want[1], (sim, want))
            self.assertAlmostEqual(sim, want[0])
        self.assertGreater(hits, 80, "the fixture holds queries with a neighbour over the bar")
        self.assertLess(worst, self.N // 10)

    def test_a_parent_excluded_from_one_query_can_win_the_next_tie_in_pool_order(self):
        # _dedupe filters the current row's parent each time, while reusing the same bucket index.
        rep = moonvec.Representations(self.rep)
        parent, other = self.keys[:2]
        rep[parent] = rep[other]
        rep["query"] = rep[other]
        rest = self.keys[2:moonvec.MIN_POOL + 2]
        for pool, expected in (([other] + rest, other), ([parent, other] + rest, parent),
                               ([other, parent] + rest, other)):
            hit = moonscale._nearest("embed", rep, "query", pool)
            self.assertEqual(hit[1], expected)
            self.assertAlmostEqual(hit[0], 1.0)

    def test_moonscale_nearest_is_the_linear_scan_for_a_small_pool_and_shingles(self):
        small = self.keys[:100]
        self.assertEqual(moonscale._nearest("embed", self.rep, "M-5", small),
                         max(((moonscale._sim("embed", self.rep["M-5"], self.rep[y]), y) for y in small),
                             key=lambda t: t[0]))
        sh = {"a": frozenset("abcdef"), "b": frozenset("abcxyz"), "c": frozenset("qrstuv")}
        sim, near = moonscale._nearest("shingle", sh, "a", ["b", "c"])
        self.assertEqual((round(sim, 3), near), (0.333, "b"))

    def test_a_query_whose_buckets_hold_none_of_the_pool_is_left_to_the_linear_scan(self):
        far = unit([-x for x in self.rep["M-1"]])
        rep = dict(self.rep, q=far)
        self.assertEqual(moonvec.Index(self.DIM).nearest(far), (0.0, None), "an empty index holds none")
        pool = self.keys[:600]
        with mock.patch.object(moonvec, "nearest", return_value=None) as asked:  # the buckets held none of the pool
            got = moonscale._nearest("embed", rep, "q", pool)
        asked.assert_called_once()
        self.assertEqual(got, max(((math.sumprod(far, rep[y]), y) for y in pool), key=lambda t: t[0]))


if __name__ == "__main__":
    unittest.main()
