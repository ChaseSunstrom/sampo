"""T-5178: moonstore.snapshot brings moons/index.json up to date by reading only the bytes appended to funnel.jsonl and
candidates.jsonl since its stored offsets; the snapshot equals a full read after appends, a torn last line and a replaced
or shrunk file; the index is written atomically; moonscale.status, survivors and pace give the same numbers from it as
from a full read. Every row is planted (no model runs); a counting opener measures the bytes a warm read touches."""
# map-links: plugin/lib/sampo/moonstore.py plugin/lib/sampo/moonscale.py
import builtins
import json
import os
from unittest import mock

from test_moons_scale import _Moons

CELL = {"kind": "bugs", "scale": "file", "surface": "terminal"}
VERDICTS = [("exact", "kept"), ("embed", "kept"), ("kill", "rejected"), ("kill", "kept"), ("tier", "kept"),
            ("tier", "pooled"), ("novelty", "kept"), ("embed", "dup"), ("novelty", "merged"), ("write", "rejected")]


def cand(i):
    return {"id": f"C-{i:06d}", "at": "2026-12-01T00:00:00Z", "title": f"Catch a flaky test number {i}",
            "today": "Today you can't tell a flaky test from a real failure until it has cost you a morning.",
            "with_this": "With this, you can ship a release knowing which red tests in your code are noise.",
            "what": "It reruns each new failure under changed timing.", "kill": "Run it on 20 known flaky tests; fewer than 15 kills it.",
            "cell": CELL, "model": "haiku", "batch": i // 8}


def event(i, k=0):
    stage, verdict = VERDICTS[(i + k) % len(VERDICTS)]
    return {"id": f"C-{i:06d}", "at": f"2026-12-01T{(i + k) % 24:02d}:00:00Z", "stage": stage, "verdict": verdict, "reason": "r"}


class Store(_Moons):
    def paths(self):
        d = self.ms._dir(self.p)
        os.makedirs(d, exist_ok=True)
        return os.path.join(d, self.ms.CANDIDATES), os.path.join(d, self.ms.FUNNEL)

    def append(self, path, rows, raw=None):
        with open(path, "a", encoding="utf-8") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows) + (raw or ""))

    def plant(self, n, funnel=None):
        cp, fp = self.paths()
        self.append(cp, [cand(i) for i in range(1, n + 1)])
        self.append(fp, [event(i) for i in range(1, (funnel if funnel is not None else n) + 1)])

    def full(self):
        """The numbers a full read gives (the shapes status, survivors and pace had before the index)."""
        rs, f = self.ms.rows(self.p), self.ms.fate(self.p)
        st = {}
        for s in self.ms.STAGES:
            here = [e for x in rs if (e := f.get(x.get("id"))) and e.get("stage") == s]
            st[s] = {"kept": sum(e.get("verdict") == "kept" for e in here),
                     "rejected": sum(e.get("verdict") == "rejected" for e in here),
                     "dropped": sum(e.get("verdict") in ("dup", "merged") for e in here),
                     "waiting": len(self.ms._at(rs, f, (self.ms.ORDER[self.ms.ORDER.index(s) - 1],), ("kept",)))}
        return {"total": len(rs), "stages": st, "lowpool": len(self.ms._at(rs, f, ("tier",), ("pooled",)))}, \
            self.ms.survivors(self.p, f)

    def test_locked_funnel_reuses_both_files_and_advances_readmitted_candidates(self):
        cp, fp = self.paths()
        self.append(cp, [dict(cand(1), today=cand(1)["today"].replace("can't", "cannot"))])
        self.append(fp, [dict(event(1), stage="write", verdict="rejected")])
        with self.ms.store_lock(self.p), mock.patch.object(self.ms, "rows", wraps=self.ms.rows) as rows, \
                mock.patch.object(self.ms, "fate", wraps=self.ms.fate) as fate, \
                mock.patch.object(self.ms, "_reps", return_value=("shingle", {"C-000001": set()})), \
                mock.patch.object(self.ms, "_ask", side_effect=AssertionError("model call")):
            r = self.ms.funnel(self.p, max_calls=0, local_only=True)
        self.assertEqual(r["readmitted"], 1)
        self.assertEqual((r["stages"]["exact"], r["stages"]["embed"]), ({"kept": 1}, {"kept": 1}))
        self.assertEqual((r["waiting"]["kill"], r["stopped"]), (1, "max_calls"))
        self.assertEqual(self.ms.fate(self.p)["C-000001"]["stage"], "embed")
        self.assertEqual((rows.call_count, fate.call_count), (1, 1))
        self.assertNotIn("C-000001", json.dumps(r))

    def test_an_unlocked_funnel_observes_interleaved_writes(self):
        def add_one(p, *args):
            cp, fp = self.paths()
            self.append(cp, [cand(1)])
            self.append(fp, [dict(event(1), stage="exact", verdict="kept")])

        with mock.patch.object(self.ms, "_exact", side_effect=add_one), \
                mock.patch.object(self.ms, "_reps", return_value=("shingle", {"C-000001": set()})):
            r = self.ms.funnel(self.p, max_calls=0, local_only=True)
        self.assertEqual((r["waiting"]["embed"], r["waiting"]["kill"]), (1, 1))

    def same_as_a_full_read(self):
        status, surv = self.full()
        self.assertEqual(self.ms.status(self.p), status)
        self.assertEqual(self.ms.survivors(self.p), surv)

    def counted(self, fn):
        """(fn's result, the bytes read from the moons store's two jsonl files while it ran)."""
        from sampo import moonstore
        names, got, real = {self.ms.CANDIDATES, self.ms.FUNNEL}, [0], builtins.open

        class Counting:
            def __init__(self, f):
                self.f = f

            def read(self, *a):
                b = self.f.read(*a)
                got[0] += len(b)
                return b

            def __iter__(self):
                for line in self.f:
                    got[0] += len(line)
                    yield line

            def __getattr__(self, k):
                return getattr(self.f, k)

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return self.f.__exit__(*a)

        def opener(path, *a, **k):
            f = real(path, *a, **k)
            return Counting(f) if os.path.basename(str(path)) in names else f
        with mock.patch.object(moonstore, "_open", opener):
            return fn(), got[0]

    def test_a_cold_snapshot_equals_a_full_read(self):
        self.plant(200, funnel=150)
        self.same_as_a_full_read()
        self.assertTrue(os.path.exists(os.path.join(self.ms._dir(self.p), "index.json")))

    def test_pace_gives_the_same_numbers_from_the_index(self):
        self.plant(300)
        now = self.c.parse_ts("2026-12-02T12:00:00Z").timestamp()
        got = self.ms.pace(self.p, now)
        ts = [self.c.parse_ts(e["at"]).timestamp() for e in self.ms.fate(self.p).values()
              if (e["stage"], e["verdict"]) == ("novelty", "kept")]
        self.assertEqual(got["kept"], len(ts))
        self.assertEqual(got["per_hour"], {f"{h}h": round(sum(t >= now - h * 3600 for t in ts) / min(h, max(0.25, (now - min(ts)) / 3600)), 1)
                                           for h in (1, 6, 24)})

    def test_a_warm_snapshot_after_100_appends_reads_under_one_percent_of_the_store(self):
        self.plant(20_000)
        cp, fp = self.paths()
        total = os.path.getsize(cp) + os.path.getsize(fp)
        self.ms.status(self.p)  # the cold read builds the index
        self.append(cp, [cand(i) for i in range(20_001, 20_101)])
        self.append(fp, [event(i, 3) for i in range(1, 101)])
        status, got = self.counted(lambda: self.ms.status(self.p))
        self.assertLess(got, total / 100, f"read {got} of {total} bytes")
        self.assertEqual(status["total"], 20_100)
        self.same_as_a_full_read()

    def test_appends_equal_a_full_read(self):
        self.plant(120)
        self.ms.status(self.p)
        cp, fp = self.paths()
        self.append(cp, [cand(i) for i in range(121, 150)])
        self.append(fp, [event(i, 1) for i in range(100, 149)])  # some ids get a second, later event: the last one wins
        self.same_as_a_full_read()

    def test_valid_unterminated_last_row_is_visible_and_only_counted_once(self):
        cp, _ = self.paths()
        self.append(cp, [], json.dumps(cand(1)))
        self.same_as_a_full_read()
        self.same_as_a_full_read()
        self.append(cp, [], "\n")
        self.same_as_a_full_read()
        self.assertEqual(self.ms.status(self.p)["total"], 1)

    def test_a_torn_last_line_is_read_once_it_is_whole(self):
        self.plant(50)
        self.ms.status(self.p)
        cp, fp = self.paths()
        line = json.dumps(cand(51))
        with open(cp, "a", encoding="utf-8") as f:
            f.write(line[:40])  # the writer was cut off mid-line
        self.same_as_a_full_read()
        self.assertEqual(self.ms.status(self.p)["total"], 50)
        with open(cp, "a", encoding="utf-8") as f:
            f.write(line[40:] + "\n")
        self.same_as_a_full_read()
        self.assertEqual(self.ms.status(self.p)["total"], 51)

    def test_a_replaced_file_of_the_same_or_greater_size_is_read_whole(self):
        self.plant(60)
        self.ms.status(self.p)
        cp, fp = self.paths()
        os.remove(fp)
        self.append(fp, [event(i, 5) for i in range(1, 80)])  # a different history, longer than the old one
        self.same_as_a_full_read()

    def test_replacement_with_identical_first_page_and_size(self):
        self.plant(120)
        self.ms.status(self.p)
        _, fp = self.paths()
        self.append(fp + ".new", [dict(event(i), verdict="gone") if i == 116 else event(i) for i in range(1, 121)])
        self.assertEqual(os.path.getsize(fp), os.path.getsize(fp + ".new"))
        os.replace(fp + ".new", fp)
        self.same_as_a_full_read()

    def test_unicode_separator_in_candidate_text_is_not_a_record_boundary(self):
        cp, _ = self.paths()
        self.append(cp, [], json.dumps(dict(cand(1), title="part one\u2028part two"), ensure_ascii=False) + "\n")
        self.same_as_a_full_read()

    def test_a_structurally_damaged_index_is_rebuilt(self):
        self.plant(30)
        self.ms.status(self.p)
        path = os.path.join(self.ms._dir(self.p), "index.json")
        with open(path) as f:
            broken = json.load(f)
        broken["files"][self.ms.CANDIDATES]["off"] = "bad"
        with open(path, "w") as f:
            json.dump(broken, f)
        self.same_as_a_full_read()

    def test_a_shrunk_file_is_read_whole(self):
        self.plant(60)
        self.ms.status(self.p)
        cp, fp = self.paths()
        os.remove(cp)
        self.append(cp, [cand(i) for i in range(1, 11)])
        self.same_as_a_full_read()
        self.assertEqual(self.ms.status(self.p)["total"], 10)

    def test_a_missing_store_is_empty_and_an_unwritable_index_still_answers(self):
        self.assertEqual(self.ms.status(self.p)["total"], 0)
        self.plant(30)
        from sampo import moonstore
        with mock.patch.object(moonstore.c, "write_atomic", side_effect=OSError("read-only")):
            self.same_as_a_full_read()

    def test_an_alternate_source_is_read_without_publishing_an_index(self):
        from sampo import moonstore
        with open(os.path.join(self.repo, self.ms.CANDIDATES), "w") as f:
            f.write('{"id":"fixture"}\n')
        self.assertEqual(moonstore.snapshot(self.p, self.repo)["rows"], 1)
        self.assertFalse(os.path.exists(os.path.join(self.repo, moonstore.INDEX)))
        self.assertFalse(os.path.exists(os.path.join(self.ms._dir(self.p), moonstore.INDEX)))

    def test_the_index_is_written_atomically(self):
        self.plant(30)
        from sampo import moonstore
        seen = []
        real = moonstore.c.write_atomic

        def spy(path, text, *a, **k):
            seen.append(os.path.basename(path))
            return real(path, text, *a, **k)
        with mock.patch.object(moonstore.c, "write_atomic", spy):
            self.ms.status(self.p)
        self.assertEqual(seen, ["index.json"])
        with open(os.path.join(self.ms._dir(self.p), "index.json"), encoding="utf-8") as f:
            self.assertIn("files", json.load(f))

    def test_an_empty_project_creates_no_folder_and_no_index(self):
        self.ms.status(self.p)
        self.assertFalse(os.path.exists(self.ms._dir(self.p)))

    def test_a_warm_read_with_nothing_appended_writes_nothing(self):
        from sampo import moonstore
        self.plant(40)
        self.ms.status(self.p)
        with mock.patch.object(moonstore.c, "write_atomic") as w:
            self.ms.status(self.p)
            self.ms.survivors(self.p)
        w.assert_not_called()

    def test_a_corrupt_index_is_rebuilt(self):
        self.plant(30)
        self.ms.status(self.p)
        with open(os.path.join(self.ms._dir(self.p), "index.json"), "w") as f:
            f.write("{not json")
        self.same_as_a_full_read()
