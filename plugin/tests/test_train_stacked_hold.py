"""T-7322: a lane stacked on a blocked base is held with the base's block reason named, and the base goes back in the queue
at most once a day (its recovery runs again) instead of the stack waiting silently for hours (T-6309/T-6312 on T-5731)."""
import fcntl
import os
import shutil
import tempfile
import time
import unittest
from unittest import mock

import helpers  # noqa: F401 (puts plugin/lib on sys.path)
from sampo import cli, core, train


class FakeBrief:  # the status lives in meta, as a real brief keeps it (cli.task's change() and reopen() write it there)
    def __init__(self, tid, status, meta=None, log=""):
        self.id, self.meta, self.log = tid, dict(meta or {}), log
        self.meta["status"] = status

    @property
    def status(self):
        return self.meta["status"]

    @status.setter
    def status(self, value):
        self.meta["status"] = value

    def section(self, name):
        return self.log if name == "Log" else ""

    def acceptance(self):
        return ["criterion :: verify"]

    def append_log(self, line):
        self.log += f"\n- 2026-12-01T06:00:00Z {line}"


# T-9379: the cap line as lanes.recover writes it (lanes.py: "stopped a third time (label) after N recoveries: attempt 1 at
# <time> (cause); ..."), so lanes.reads_as_cap (_THIRD_STOP) reads it as the machine's cap
BLOCK_LINE = ("- 2026-11-30T20:00:00Z blocked: T-5731 stopped a third time (red after merge) after 2 recoveries: "
              "attempt 1 at 2026-11-29T10:00:00Z (red after merge); attempt 2 at 2026-11-30T09:00:00Z (red after merge)")


class StackedOnBlockedBase(unittest.TestCase):
    def setUp(self):
        self.p = mock.Mock(root="/nowhere", dir="/nowhere/.sampo")
        self.lane = FakeBrief("T-6309", "blocked", {"stacked_on": "T-5731", "lane_branch": "foreman/T-6309"})
        self.base = FakeBrief("T-5731", "blocked", {"lane_stop": "red_after_merge 2026-11-30T20:00:00Z"}, log=BLOCK_LINE)
        self.briefs = [self.lane, self.base]
        patches = [
            mock.patch.object(train.c, "load_briefs", side_effect=lambda p: list(self.briefs)),
            mock.patch.object(train, "_lane_tip", return_value="tip1"),
            mock.patch.object(train, "_git", return_value=mock.Mock(returncode=1, stdout="")),
            mock.patch.object(cli, "mutate", side_effect=self.mutate),
        ]
        for m in patches:
            m.start()
            self.addCleanup(m.stop)

    def mutate(self, p, tid, fn, event, data=None, wait=None):
        b = next(x for x in self.briefs if x.id == tid)
        fn(b)
        return b, None

    def hold(self, now):
        with mock.patch.object(train.c, "now", return_value=now):
            return train._dep_hold(self.p, self.lane, "main")

    def test_the_hold_names_the_base_and_its_block_reason(self):
        why = self.hold("2026-12-01T06:00:00Z")
        self.assertIn("T-5731", why)
        self.assertIn("stopped a third time (red after merge) after 2 recoveries", why, "the base's block reason is named")
        self.assertNotIn("joins once", why, "a blocked base has no landing to wait for")

    def test_the_blocked_base_is_put_back_in_the_queue_at_once_the_first_time(self):
        self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "planned", "the base's recovery runs again")
        self.assertEqual(self.base.meta.get("stack_requeued"), "2026-12-01T06:00:00Z")

    def reblock(self, at="2026-12-01T06:00:00Z"):
        """Its recovery ran and it stopped again: the lane stop a stack reopens is set again (reopen() pops it)."""
        self.base.status = "blocked"
        self.base.meta["lane_stop"] = f"red_after_merge {at}"

    def test_a_base_blocked_again_is_put_back_at_most_once_a_day(self):
        self.hold("2026-12-01T06:00:00Z")
        self.reblock()
        why = self.hold("2026-12-01T12:00:00Z")
        self.assertEqual(self.base.status, "blocked", "six hours later: no second re-queue yet")
        self.assertEqual(self.base.meta.get("stack_requeued"), "2026-12-01T06:00:00Z")
        self.assertIn("stopped a third time", why, "the reason stays named while it waits")

    def test_after_a_day_the_base_is_put_back_in_the_queue_again(self):
        self.hold("2026-12-01T06:00:00Z")
        self.reblock()
        self.hold("2026-12-02T06:00:01Z")
        self.assertEqual(self.base.status, "planned")
        self.assertEqual(self.base.meta.get("stack_requeued"), "2026-12-02T06:00:01Z")

    def test_the_re_queue_keeps_the_base_recovery_count_so_the_cap_still_holds(self):
        # T-8407 review (adversary): reopen() pops "recoveries", so each daily re-queue handed the base fresh automatic
        # recoveries and lanes.RECOVERIES_MAX (a lane stopped a third time is blocked for a person) never tripped
        history = ["red_after_merge@2026-11-30T19:00:00Z"]
        self.base.meta["recoveries"] = list(history)
        self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "planned", "the base's clean attempt to land still runs")
        self.assertEqual(self.base.meta.get("recoveries"), history, "its recovery history survives the re-queue")

    def test_a_base_at_the_recovery_cap_is_not_put_back_in_the_queue(self):
        # T-8407 review (operator): at lanes.RECOVERIES_MAX the base stays blocked for a person, every day, not re-queued
        history = ["red_after_merge@2026-11-30T19:00:00Z", "red_after_merge@2026-11-30T19:30:00Z"]
        self.base.meta["recoveries"] = list(history)
        why = self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "blocked", "at the cap nothing re-queues it")
        self.assertIsNone(self.base.meta.get("stack_requeued"))
        self.assertEqual(self.base.meta.get("recoveries"), history)
        self.assertIn("for a person", why)
        self.hold("2026-12-02T06:00:01Z")
        self.assertEqual(self.base.status, "blocked", "a day later it is still at the cap")

    def test_a_block_a_person_set_is_not_put_back_in_the_queue(self):
        # T-8407 review (adversary, operator): a base a person blocked on purpose ("only the user can move it") still carries
        # a stale lane_stop from its earlier stop: the stack must not reopen it, daily, undoing the person's block
        self.base.log = "- 2026-11-30T21:00:00Z blocked: only the user can move it"
        why = self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "blocked", "a person's block stays with its owner, lane_stop or not")
        self.assertIsNone(self.base.meta.get("stack_requeued"))
        self.assertIn("not by a lane stop", why)
        self.assertEqual(self.hold("2026-12-02T06:00:00Z").count("back in the queue"), 0, "and not a day later either")

    def test_a_stamp_ahead_of_the_clock_does_not_hold_the_base_back(self):
        # T-8407 review: a stamp later than now (a clock set ahead) made the elapsed time negative, a hold for a day
        self.base.meta["stack_requeued"] = "2026-12-03T06:00:00Z"
        self.reblock()
        self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "planned", "a future stamp is not a re-queue today")
        self.assertEqual(self.base.meta.get("stack_requeued"), "2026-12-01T06:00:00Z")

    def test_a_busy_project_lock_is_named_not_raised(self):
        # T-8407 review: cli.mutate raises LockTimeout (not a PolicyError) when another process holds the lock
        with mock.patch.object(cli, "mutate", side_effect=train.c.LockTimeout("busy")):
            why = self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "blocked", "nothing changed")
        self.assertIsNone(self.base.meta.get("stack_requeued"))
        self.assertIn("project lock is busy", why)

    def test_a_base_whose_lane_stop_went_away_before_the_lock_is_not_re_queued(self):
        # T-8407 review: the checks run again under the lock, on the brief as it is then
        def lane_stop_cleared_first(p, tid, fn, event, data=None, wait=None):
            b = next(x for x in self.briefs if x.id == tid)
            b.meta.pop("lane_stop", None)  # a person blocked it between the hold's read and the lock
            fn(b)
            return b, None
        with mock.patch.object(cli, "mutate", side_effect=lane_stop_cleared_first):
            why = self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "blocked")
        self.assertIsNone(self.base.meta.get("stack_requeued"))
        self.assertIn("no longer blocked by a lane stop", why)

    def test_a_person_block_over_a_stale_lane_stop_under_the_lock_is_not_re_queued(self):
        # T-9379 (maintainer): the hold read a machine cap, then a person blocked the base while its stale lane_stop stayed:
        # the under-lock re-check must refuse on the not-capped clause alone (lane_stop is still set here)
        def person_blocks_first(p, tid, fn, event, data=None, wait=None):
            b = next(x for x in self.briefs if x.id == tid)
            b.log = "- 2026-11-30T21:00:00Z blocked: only the user can move it"  # the stale lane_stop stays on the brief
            fn(b)
            return b, None
        with mock.patch.object(cli, "mutate", side_effect=person_blocks_first):
            why = self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(self.base.status, "blocked", "a person's block is not re-queued under the lock")
        self.assertIsNone(self.base.meta.get("stack_requeued"))
        self.assertIn("no longer blocked by a lane stop", why)

    def test_the_land_poll_does_not_wait_on_a_busy_project_lock(self):
        # T-9379 (operator): the hold's re-queue runs on every land poll, so it asks for no lock wait (wait=0), never the
        # default LOCK_WAIT that stalls the poll while another process holds the project lock
        with mock.patch.object(cli, "mutate", side_effect=self.mutate) as m:
            self.hold("2026-12-01T06:00:00Z")
        self.assertEqual(m.call_args.kwargs.get("wait"), 0)

    def test_a_base_that_landed_or_moved_on_is_not_held(self):
        self.base.status = "planned"
        with mock.patch.object(train, "_git", return_value=mock.Mock(returncode=0, stdout="")):
            self.assertIsNone(self.hold("2026-12-01T06:00:00Z"), "its tip is on main: nothing holds the stack")

    def test_a_block_with_no_reason_is_named_as_such(self):
        self.base.log = "- 2026-11-30T20:00:00Z blocked:"
        why = self.hold("2026-12-01T06:00:00Z")
        self.assertIn("no reason recorded", why)


class RealMutateOnBusyLock(unittest.TestCase):
    # T-9379 (maintainer): the real cli.mutate passes wait to the project lock; a zero wait must fail at once, not wait LOCK_WAIT
    def test_a_zero_wait_mutate_on_a_busy_project_lock_fails_at_once_and_applies_nothing(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        holder = os.open(os.path.join(d, ".lock"), os.O_CREAT | os.O_RDWR, 0o600)
        self.addCleanup(os.close, holder)
        fcntl.flock(holder, fcntl.LOCK_EX)  # another descriptor holds the project lock
        p = mock.Mock(root=d, dir=d)
        ran = []
        start = time.monotonic()
        with self.assertRaises(core.LockTimeout):
            cli.mutate(p, "T-1", lambda b: ran.append(b), "x", wait=0)
        self.assertLess(time.monotonic() - start, 1.0, "a zero wait does not sit out the default LOCK_WAIT")
        self.assertEqual(ran, [], "the change is not applied without the lock")


class GitFaultHoldsTheStack(unittest.TestCase):  # T-9713: a git fault (124 timeout, 127 missing, 128 fatal) is no answer that
    # the base's tip is on main, so the stack waits; only git's "not an ancestor" (1) and "an ancestor" (0) are answers
    def setUp(self):
        self.p = mock.Mock(root="/nowhere", dir="/nowhere/.sampo")
        self.lane = FakeBrief("T-9713", "planned", {"stacked_on": "T-5731", "lane_branch": "foreman/T-9713"})
        self.base = FakeBrief("T-5731", "planned", {"lane_branch": "foreman/T-5731"})
        patches = [
            mock.patch.object(train.c, "load_briefs", side_effect=lambda p: [self.lane, self.base]),
            mock.patch.object(train, "_lane_tip", return_value="tip1"),
        ]
        for m in patches:
            m.start()
            self.addCleanup(m.stop)

    def hold(self, returncode):
        with mock.patch.object(train, "_git", return_value=mock.Mock(returncode=returncode, stdout="")):
            return train._dep_hold(self.p, self.lane, "main")

    def test_a_git_fault_holds_the_stack(self):
        for rc in (124, 127, 128):
            why = self.hold(rc)
            self.assertIsNotNone(why, f"git exit {rc} is no answer that the base is on main")
            self.assertIn("T-5731", why)

    def test_an_ancestor_releases_the_stack_and_not_an_ancestor_holds_it(self):
        self.assertIsNone(self.hold(0), "the base's tip is on main: nothing holds the stack")
        self.assertIn("joins once", self.hold(1))


if __name__ == "__main__":
    unittest.main()
