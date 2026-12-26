"""T-3918 review rounds 1 and 2: every section append reads and writes the brief under the Log lock, a save keeps a Log line
another writer saved even when the lock file can't be opened, and lock_wait gives up at once on a lock file it can't open.
Round 2: an append never brings back a line another writer removed, a stalled lock holder can't hang a save or an append,
and a file system with no flock still gets its lock_wait handle (the caller writes unlocked)."""
import errno
import os
import subprocess
import sys
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c

HOLDER = """
import fcntl, sys, time
f = open(sys.argv[1], "a+")
fcntl.flock(f, fcntl.LOCK_EX)
print("held", flush=True)
time.sleep(60)
"""


class BriefLockCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("task", "new", "Lock round", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                "--step", "do it")
        self.tid = "T-%04d" % max(c.id_num(b.id) for b in c.load_briefs(self.p))

    def test_clear_section_replaces_criteria_and_steps_on_disk(self):
        # T-13700. A fresh reader must never reconstruct the replaced plan.
        def reload_brief():
            return c.find_brief(self.p, self.tid)

        b = reload_brief()
        self.assertEqual(b.verify_cmds(), [(1, "true")])
        self.assertEqual([s.text for s in b.steps()], ["do it"])
        b.clear_section("Acceptance criteria")
        self.assertEqual(reload_brief().acceptance(), [])
        b.add_ac("new check", "echo replacement")
        self.assertEqual(reload_brief().verify_cmds(), [(1, "echo replacement")])
        b.clear_section("Steps")
        self.assertEqual(reload_brief().steps(), [])
        b.add_step("new step")
        c.save_brief(self.p, b)
        stored = reload_brief()
        self.assertEqual([(s.n, s.current, s.text) for s in stored.steps()], [(1, True, "new step")])
        self.assertEqual(stored.verify_cmds(), [(1, "echo replacement")])

    def test_a_section_append_keeps_a_line_another_writer_saved(self):
        stale = c.find_brief(self.p, self.tid)  # a copy loaded before the other writer's line
        c.find_brief(self.p, self.tid)._append_line("Approach", "- saved by another writer")
        stale._append_line("Approach", "- from the stale copy")
        disk = c.find_brief(self.p, self.tid).section("Approach")
        self.assertIn("- saved by another writer", disk)
        self.assertIn("- from the stale copy", disk)

    def test_a_save_keeps_a_log_line_when_the_lock_file_cannot_open(self):
        stale = c.find_brief(self.p, self.tid)
        c.find_brief(self.p, self.tid).append_log("saved by another writer")
        lock = os.path.join(os.path.dirname(stale.path), ".log.lock")
        os.rename(lock, lock + ".saved")  # the fixture's first append created this file
        os.mkdir(lock)  # a lock file that cannot be opened
        c.save_brief(self.p, stale)
        self.assertIn("saved by another writer", c.find_brief(self.p, self.tid).section("Log"))

    def test_lock_wait_gives_up_at_once_on_a_lock_it_cannot_open(self):
        path = os.path.join(self.tmp, "unopenable.lock")
        os.mkdir(path)  # a directory: os.open for write fails, waiting can't help
        start = time.monotonic()
        self.assertIsNone(c.lock_wait(path, 5.0))
        self.assertLess(time.monotonic() - start, 1.0)

    def test_a_stale_copy_does_not_bring_back_a_line_another_writer_removed(self):
        c.find_brief(self.p, self.tid)._append_line("Approach", "- old line")
        stale = c.find_brief(self.p, self.tid)  # loaded with "- old line" in Approach
        other = c.find_brief(self.p, self.tid)
        other.set_section("Approach", "- replaced by another writer\n")
        c.save_brief(self.p, other)
        stale._append_line("Approach", "- from the stale copy")
        disk = c.find_brief(self.p, self.tid).section("Approach")
        self.assertNotIn("- old line", disk)
        self.assertIn("- replaced by another writer", disk)
        self.assertIn("- from the stale copy", disk)

    def test_a_stalled_lock_holder_cannot_hang_a_save_or_an_append(self):
        stale = c.find_brief(self.p, self.tid)
        holder = subprocess.Popen([sys.executable, "-c", HOLDER, os.path.join(os.path.dirname(stale.path), ".log.lock")],
                                  stdout=subprocess.PIPE, text=True)

        def stop():
            holder.kill()
            holder.wait()
        self.addCleanup(stop)
        self.assertEqual(holder.stdout.readline().strip(), "held")  # another process holds the Log lock
        with mock.patch.object(c, "LOG_LOCK_S", 0.5):
            start = time.monotonic()
            c.save_brief(self.p, stale)
            stale._append_line("Approach", "- while the holder stalls")
            self.assertLess(time.monotonic() - start, 5.0, "the wait is bounded: a stalled holder can't hang a writer")
        self.assertIn("- while the holder stalls", stale.section("Approach"))

    def test_lock_wait_hands_back_an_unlocked_file_where_flock_is_unsupported(self):
        path = os.path.join(self.tmp, "nolock.lock")
        with mock.patch.object(c.fcntl, "flock", side_effect=OSError(errno.ENOLCK, "no locks")):
            lk = c.lock_wait(path, 5.0)
        self.assertIsNotNone(lk, "a file system with no flock still gets the file: the caller writes as it always did")
        lk.close()
