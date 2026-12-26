"""T-4692: a land closes its lanes by task id, so an unrelated task focused in the main checkout does not hold it; only
uncommitted changes that touch a lane's files (or the changelog every close writes) do, and the refusal names the file
(2026-11-14, T-4681: a focus made during a train left two lanes for hand closes)."""
# map-links: plugin/lib/sampo/train.py, plugin/lib/sampo/core.py
import os
import time
import unittest
from unittest import mock

from test_lane_land import OLD, LandCase
from test_lane_train import first

from sampo import core as c
from sampo import train


class BesideFocus(LandCase):
    def busy(self):
        """A task focused in the main checkout, as a session's own work."""
        return first(self.fm("task", "new", "Mine", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step",
                             "s", "--json", "--focus").stdout)["id"]

    def land_log(self):
        path = os.path.join(c.find_project(self.repo).dir, "land.log")
        return open(path).read() if os.path.exists(path) else ""

    def two(self):
        a, b = self.lane(1, "a.txt", when=OLD), self.lane(2, "b.txt", when=OLD)
        self.audited(a, b)
        self.returned(a, "Lane one")
        self.returned(b, "Lane two")
        return a, b

    def write(self, name, text="mine\n"):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)

    def test_an_unrelated_focused_task_in_a_clean_checkout_does_not_hold_the_land(self):
        a, b = self.two()
        busy = self.busy()
        out = self.land().stdout
        self.assertEqual((self.brief(a).status, self.brief(b).status), ("done", "done"), out)
        self.assertEqual(self.brief(busy).status, "active", "the focused task is still the one in hand")
        self.assertEqual(getattr(c.active_brief_fast(c.find_project(self.repo)), "id", None), busy)
        self.assertIn("2 closed, 0 left for a hand close", out)
        self.assertEqual(self.land_log(), "", "nothing refused")

    def test_uncommitted_work_that_touches_no_lane_file_is_left_where_it_is(self):
        a, b = self.two()
        busy = self.busy()
        self.write("mine.txt")  # the focused task's own work in progress
        out = self.land().stdout
        self.assertEqual((self.brief(a).status, self.brief(b).status), ("done", "done"), out)
        self.assertEqual(self.git("status", "--porcelain", "-uall", "--", "mine.txt"), "?? mine.txt",
                         "never committed by a lane's close")
        self.assertEqual(self.brief(busy).status, "active")

    def test_uncommitted_changes_to_a_lanes_file_still_hold_and_name_the_file(self):
        a, b = self.two()
        busy = self.busy()
        self.write("b.txt")  # the file lane two adds
        r = self.land(check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        text = r.stdout + r.stderr
        self.assertIn(f"{busy} is active in the main checkout", text)
        self.assertIn("b.txt", text)
        self.assertIn("uncommitted", text)
        self.assertNotEqual(self.brief(a).status, "done", "nothing landed")
        self.assertIn("b.txt", self.land_log(), "the refusal is in the land log, with the file")

    def test_an_uncommitted_changelog_holds_the_land_because_every_close_writes_it(self):
        self.two()
        busy = self.busy()
        with open(self.changelog, "a") as f:
            f.write("- the focused task's own line (T-9990).\n")
        r = self.land(check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("CHANGELOG.md", r.stdout + r.stderr)
        self.assertIn(busy, r.stdout + r.stderr)

    def test_next_holds_the_land_only_for_a_focus_with_uncommitted_lane_files(self):
        self.two()
        busy = self.busy()
        out = self.fm("next").stdout
        self.assertNotIn(f"{busy} is active in the main checkout and holds the land", out)
        self.assertIn("sampo lane land (2 lanes", out)
        self.write("a.txt")
        out = self.fm("next").stdout
        self.assertIn(f"{busy} is active in the main checkout and holds the land of 2 finished lane(s)", out)
        self.assertIn("a.txt", out)


class HeldWait(unittest.TestCase):  # T-12198: a transient write the land makes is waited out, and the hold names when it was written
    HOLD = ("T-10037 is active in the main checkout with uncommitted changes to CHANGELOG.md (last written 04:36:12), which "
            "the land writes: finish T-10037 (or sampo task set T-10037 status=planned), then land")

    def clock(self):
        t = [0.0]
        return t, (lambda: t[0]), (lambda s: t.__setitem__(0, t[0] + s))

    def test_a_transient_file_hold_is_rechecked_and_clears_inside_the_wait(self):
        answers = [self.HOLD, self.HOLD, ""]
        t, clock, sleep = self.clock()
        with mock.patch.object(train, "held_by_active", side_effect=lambda *a, **k: answers.pop(0)):
            got = train._held_settled("p", "/main", ids=[], wait_s=60, sleep=sleep, clock=clock)
        self.assertEqual(got, "", "the write settled: the close pass goes on")
        self.assertEqual(t[0], 2 * train.HELD_POLL_S, "rechecked after each poll, not refused at the first read")

    def test_a_hold_that_stands_ends_the_pass_once_the_wait_runs_out(self):
        t, clock, sleep = self.clock()
        with mock.patch.object(train, "held_by_active", return_value=self.HOLD) as held:
            got = train._held_settled("p", "/main", ids=[], wait_s=10, sleep=sleep, clock=clock)
        self.assertEqual(got, self.HOLD, "the last read is the refusal")
        self.assertEqual(t[0], 10, "waited exactly the wait, no longer")
        self.assertGreater(held.call_count, 1)

    def test_a_focus_held_by_its_own_lane_is_not_waited_for(self):
        held_by_lane = "T-0001 is active in the main checkout and is one of the lanes to land: finish T-0001, then land"
        t, clock, sleep = self.clock()
        with mock.patch.object(train, "held_by_active", return_value=held_by_lane) as held:
            got = train._held_settled("p", "/main", ids=[], wait_s=60, sleep=sleep, clock=clock)
        self.assertEqual(got, held_by_lane)
        self.assertEqual(held.call_count, 1, "a lane's own focus is decided by the lane: no wait, no re-read")
        self.assertEqual(t[0], 0)

    def test_the_hold_names_when_the_held_file_was_written(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "CHANGELOG.md")
            with open(path, "w") as f:
                f.write("x\n")
            stamp = time.mktime((2026, 12, 9, 4, 36, 12, 0, 0, -1))
            os.utime(path, (stamp, stamp))
            self.assertEqual(train._when_written(d, ["CHANGELOG.md"]), "04:36:12")
            self.assertEqual(train._when_written(d, ["gone.md"]), "time unknown", "a file that is gone names no time")
