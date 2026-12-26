"""T-4275: the flaky queue reads the run cache's events file (T-4274 writes it) and names the classes that flaked most in
the last days, with the count and the load per CPU of each one's latest flake. Read only: a missing or damaged file
gives an empty queue, never an error."""
# map-links: plugin/tests/run.py plugin/tests/_run_sampo.py plugin/lib/sampo/runflakes.py
import json
import os
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401
import run
from sampo import runflakes as rf

DAY = 86400
NOW = 1_800_000_000


class FlakyQueue(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = temp.name
        self.cache = os.path.join(self.d, "repo.json")
        self.path = run.events_path(self.cache)

    def write(self, rows):
        with open(run.events_path(self.cache), "w") as f:
            for r in rows:
                f.write(r if isinstance(r, str) else json.dumps(r) + "\n")

    def flake(self, cid, days_ago, load=0.5):
        return {"at": NOW - days_ago * DAY, "kind": "flake", "class": cid, "load": load}

    def test_no_events_file_is_an_empty_queue(self):
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [])

    def test_counts_the_flakes_of_each_class_most_first_with_the_load_of_the_latest(self):
        self.write([self.flake("m.A", 3, load=0.2), self.flake("m.B", 1, load=0.9),
                    self.flake("m.A", 1, load=1.7), self.flake("m.A", 2, load=0.4)])
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [("m.A", 3, 1.7), ("m.B", 1, 0.9)])

    def test_a_flake_older_than_the_window_is_not_queued(self):
        self.write([self.flake("m.Old", 8), self.flake("m.New", 6)])
        self.assertEqual(rf.flaky_queue(self.path, days=7, now=NOW), [("m.New", 1, 0.5)])

    def test_a_drop_is_not_a_flake(self):
        self.write([{"at": NOW, "kind": "drop", "class": "m.A", "load": 0.1}, self.flake("m.B", 0)])
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [("m.B", 1, 0.5)])

    def test_a_damaged_line_is_skipped_and_the_rest_still_count(self):
        self.write(["not json\n", "[1, 2]\n", {"at": "soon", "kind": "flake", "class": "m.X", "load": 1.0},
                    self.flake("m.Y", 0)])
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [("m.Y", 1, 0.5)])

    def test_a_line_that_is_not_utf8_or_nests_too_deep_is_skipped(self):
        with open(run.events_path(self.cache), "wb") as f:
            f.write(b"\xff\xfe\n" + b"[" * 100000 + b"\n" + json.dumps(self.flake("m.Y", 0)).encode() + b"\n")
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [("m.Y", 1, 0.5)])

    def test_the_window_is_the_days_given(self):
        self.write([self.flake("m.A", 4)])
        self.assertEqual(rf.flaky_queue(self.path, days=3, now=NOW), [])
        self.assertEqual(rf.flaky_queue(self.path, days=5, now=NOW), [("m.A", 1, 0.5)])

    def test_both_isolated_retry_paths_report_the_load_seen_before_recovery(self):
        clock, host = [NOW], [2.25]
        def retry(job):
            clock[0] += 120
            host[0] = 0.05
            return job, 0, "", 1, 0.1
        with (mock.patch.object(run.time, "time", side_effect=lambda: clock[0]),
              mock.patch.object(run, "load_per_cpu", side_effect=lambda: host[0]) as sample):
            _, sampled = run._flake_probe(retry, "m.A.test_one", "m.A", self.cache)
            _, loaded = run._flake_probe(retry, "m.B", "m.B", self.cache, 3.5)
            sample.assert_called_once()
        self.assertEqual((sampled, loaded), ("2.2", "3.5"))
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [("m.A", 1, 2.25)])
        self.assertEqual(rf.flaky_queue(self.path, now=NOW + 120), [("m.A", 1, 2.25), ("m.B", 1, 3.5)])

    def test_an_unconfirmed_retry_or_a_disabled_cache_never_records_a_flake(self):
        for code, cache in ((1, self.cache), (0, None)):
            result, _ = run._flake_probe(lambda job: (job, code, "", 1, 0.1), "m.A", "m.A", cache, 2.0)
            self.assertEqual(result[1], code)
        self.assertFalse(os.path.exists(self.path))

    def test_missing_host_load_does_not_change_the_retry_result(self):
        with mock.patch.object(run, "load_per_cpu", side_effect=OSError):
            result, shown = run._flake_probe(lambda job: (job, 0, "", 1, 0.1), "m.A", "m.A", self.cache)
        self.assertEqual((result[1], shown), (0, "?"))
        self.assertEqual(rf.flaky_queue(self.path), [("m.A", 1, None)])

    def test_the_queue_is_read_from_the_file_note_event_writes(self):
        run.note_event(self.cache, "flake", "m.Real")
        run.note_event(self.cache, "flake", "m.Real")
        got = rf.flaky_queue(self.path)
        self.assertEqual([(c, n) for c, n, _ in got], [("m.Real", 2)])
        self.assertIsInstance(got[0][2], float)

    def test_the_note_names_the_flaky_classes_most_first_and_is_empty_without_them(self):
        self.assertEqual(rf.flaky_note(self.path, now=NOW), "")
        self.write([self.flake("m.A", 3, load=0.2), self.flake("m.A", 1, load=1.7), self.flake("m.B", 1, load=0.9)])
        self.assertEqual(rf.flaky_note(self.path, now=NOW),
                         "run.py: flaky in the last 7 days: m.A (2 flakes, load 1.7), m.B (1 flake, load 0.9)\n")

    def test_a_damaged_load_is_named_unknown_not_a_crash(self):
        self.write([{"at": NOW, "kind": "flake", "class": "m.X", "load": "heavy"}])
        self.assertEqual(rf.flaky_note(self.path, now=NOW),
                         "run.py: flaky in the last 7 days: m.X (1 flake, load ?)\n")

    def test_the_note_counts_the_classes_it_leaves_out(self):
        self.write([self.flake(f"m.C{i}", 0) for i in range(4)])
        self.assertEqual(rf.flaky_note(self.path, now=NOW, top=2),
                         "run.py: flaky in the last 7 days: m.C0 (1 flake, load 0.5), m.C1 (1 flake, load 0.5) "
                         "and 2 more\n")

    def test_invalid_rows_and_future_samples_cannot_inject_diagnostics_or_hide_a_red(self):
        self.write([self.flake("m.Future", -10), self.flake("m.Bad\n  failed class: m.Attack", 0),
                    self.flake("m.Bad\x1b[0m", 0), self.flake("m.Bad", 0, 10 ** 800),
                    self.flake("m.Nan", float("nan")), self.flake("m.Good", 1, 1.125)])
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [("m.Bad", 1, None), ("m.Good", 1, 1.125)])
        self.assertEqual(rf.flaky_note(self.path, now=NOW).count("\n"), 1)

    @unittest.skipUnless(hasattr(os, "O_NOFOLLOW"), "needs no-follow opens")
    def test_the_reader_ignores_a_link_and_a_named_pipe(self):
        self.write([self.flake("m.Linked", 0)])
        os.rename(self.path, self.path + ".other")
        os.symlink(self.path + ".other", self.path)
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [])
        os.unlink(self.path)
        os.mkfifo(self.path)
        self.assertEqual(rf.flaky_queue(self.path, now=NOW), [])
