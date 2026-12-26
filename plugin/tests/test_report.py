"""T-5755: `sampo status` reads the misses report from a cache keyed on the state it read. The key stamped every brief file
on each call (about 8,500 briefs here: 48 ms warm, most of it stat calls), so its cost grew with the brief count. Briefs
are saved by an atomic rename (write_atomic), so a folder's mtime moves on every save, new brief or move: the key stamps
the folders, not the files, and a folder saved within the last RACY_S seconds is not trusted (no cache written)."""
import os
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import selfaware as s


class BriefStatBound(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tasks = os.path.join(self.p.dir, "tasks")
        os.makedirs(self.tasks, exist_ok=True)
        for n in range(300):  # a project with many briefs: the stat pass must not touch each one
            self.write_brief(f"T-{9000 + n}-filler", "filler")

    def write_brief(self, stem, title):
        # These disposable fixtures exercise atomic replacement and folder stamps only.
        # WritesAndLocks covers durability separately.
        path = os.path.join(self.tasks, f"{stem}.md")
        c.write_atomic(path, f"---\nid: {stem.split('-')[0]}-{stem.split('-')[1]}\nstatus: done\n---\n# {title}\n", durable=False)
        return path

    def age_folders(self, seconds=60):
        """Puts every folder the key reads past the racy window, as a project idle for a minute is."""
        when = time.time() - seconds
        for folder in (self.tasks, os.path.join(self.p.dir, "archive")):
            if os.path.isdir(folder):
                os.utime(folder, (when, when))

    def test_brief_stat_bound_the_key_stats_folders_not_briefs(self):  # T-5755
        self.age_folders()
        with mock.patch("sampo.selfaware._stamp", wraps=s._stamp) as stamp:
            key = s._cache_key(self.p, 30)
        self.assertIsNotNone(key, "an idle project's key is kept")
        self.assertLess(stamp.call_count, 20,
                        f"300 briefs cost {stamp.call_count} stat calls: the key must stat folders, not briefs")

    def test_no_directory_walk_over_flat_tasks_and_nested_archive_save_still_expires(self):
        month = os.path.join(self.p.dir, "archive", "2026", "12")
        os.makedirs(month, exist_ok=True)
        self.age_folders()
        for folder in (month, os.path.dirname(month)):
            when = time.time() - 60
            os.utime(folder, (when, when))
        with mock.patch.object(os, "scandir", wraps=os.scandir) as scan:
            key = s._cache_key(self.p, 30)
        self.assertIsNotNone(key)
        self.assertNotIn(self.tasks, [call.args[0] for call in scan.call_args_list])
        c.write_atomic(os.path.join(month, "T-9994-old.md"), "archived")
        self.assertIsNone(s._cache_key(self.p, 30))

    def test_brief_stat_bound_a_save_moves_the_key(self):  # T-5755: an atomic save or a new brief is never read as unchanged
        self.age_folders()
        before = s._cache_key(self.p, 30)
        self.write_brief("T-9999-new", "a new brief")
        self.assertIsNone(s._cache_key(self.p, 30), "a folder saved just now is never kept, so no stale key is served")
        self.age_folders()
        after_new = s._cache_key(self.p, 30)
        self.assertIsNotNone(after_new)
        self.assertNotEqual(after_new, before, "the folder's mtime moved with the new brief")
        self.write_brief("T-9999-new", "the same brief, rewritten")
        self.assertIsNone(s._cache_key(self.p, 30))
        self.age_folders()
        self.assertNotEqual(s._cache_key(self.p, 30), after_new, "a rewritten brief moves its folder's mtime too")

    def test_brief_stat_bound_a_fresh_folder_is_not_cached(self):  # T-5755: racy window, a save within the same second
        self.write_brief("T-9998-fresh", "saved just now")
        self.assertIsNone(s._cache_key(self.p, 30), "a folder saved within the racy window is read again, not kept")

    def test_brief_stat_bound_p50_at_todays_brief_count(self):  # T-5755: measures the key's p50 at about 3,400 briefs
        with mock.patch.object(os, "fsync", side_effect=AssertionError("no disk flush for bulk test data")):
            for n in range(3400 - 300):
                self.write_brief(f"T-{20000 + n}-bulk", "bulk")
        self.age_folders()
        with mock.patch("sampo.selfaware._stamp", wraps=s._stamp) as stamp:
            times = []
            for _ in range(5):
                t0 = time.perf_counter()
                key = s._cache_key(self.p, 30)
                times.append(time.perf_counter() - t0)
        self.assertIsNotNone(key, "an idle project's key is kept")
        self.assertLess(stamp.call_count / 5, 20, "the key stats folders, never each of the ~3,400 briefs")
        p50 = sorted(times)[2]
        # ponytail: a generous wall-clock bound (loaded CI); the stat-count bound above is the deterministic check
        self.assertLess(p50, 0.25, f"p50 of the key at 3,400 briefs was {p50:.3f}s")
