"""T-7195: lock() takes its wait from core.LOCK_WAIT when the caller names none, and sampo run raises it to 300 s, so a
land holding the project lock for a few seconds never ends the runner's pool (and every live builder with it)."""
import argparse
import fcntl
import os
import threading
import time
import types
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import serve as sserve


class LockDefaultCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.dir = os.path.join(self.tmp, "proj")
        os.makedirs(self.dir)
        self.fd = os.open(os.path.join(self.dir, ".lock"), os.O_CREAT | os.O_RDWR, 0o600)
        self.addCleanup(os.close, self.fd)
        self.saved = c.LOCK_WAIT
        self.addCleanup(setattr, c, "LOCK_WAIT", self.saved)

    def hold(self, seconds):
        fcntl.flock(self.fd, fcntl.LOCK_EX)
        t = threading.Timer(seconds, fcntl.flock, (self.fd, fcntl.LOCK_UN))
        t.start()
        self.addCleanup(t.join)

    def test_default_wait_comes_from_lock_wait(self):
        c.LOCK_WAIT = 0.2
        self.hold(1.5)
        start = time.monotonic()
        with self.assertRaises(c.LockTimeout):
            with c.lock(self.dir):
                pass
        self.assertLess(time.monotonic() - start, 1.2)

    def test_a_raised_default_waits_out_a_short_hold(self):
        c.LOCK_WAIT = 5.0
        self.hold(0.4)
        with c.lock(self.dir):
            pass  # taken once the holder lets go, no LockTimeout

    def test_a_raised_default_waits_past_the_old_five_seconds(self):
        c.LOCK_WAIT = sserve.RUN_LOCK_WAIT_S
        self.hold(5.5)  # longer than the old 5 s default: the runner's wait outlasts it
        with c.lock(self.dir):
            pass  # taken once the holder lets go, no LockTimeout

    def test_a_nested_take_by_the_same_thread_fails_at_once(self):
        c.LOCK_WAIT = sserve.RUN_LOCK_WAIT_S  # the wait would run 300 s for a take the thread can never get
        with c.lock(self.dir):
            start = time.monotonic()
            with self.assertRaises(c.LockTimeout):
                with c.lock(self.dir):
                    pass
            self.assertLess(time.monotonic() - start, 1.0)

    def test_a_nested_take_through_a_symlink_fails_at_once(self):
        c.LOCK_WAIT = sserve.RUN_LOCK_WAIT_S
        link = os.path.join(self.tmp, "link")
        os.symlink(self.dir, link)
        with c.lock(self.dir):
            start = time.monotonic()
            with self.assertRaises(c.LockTimeout):
                with c.lock(link):
                    pass
            self.assertLess(time.monotonic() - start, 1.0)

    def test_a_land_registration_does_not_cut_a_real_wait_short(self):
        # T-7195 review: the land holds land/.lock and registers the project key in _HELD; another process holding
        # p.dir/.lock must still be waited for, not refused at once as a nested take this thread can never get
        c.LOCK_WAIT = 5.0
        key = (threading.get_ident(), os.path.realpath(self.dir))
        c._HELD[key] = []
        self.addCleanup(c._HELD.pop, key, None)
        self.hold(0.4)
        with c.lock(self.dir):
            pass  # taken once the other holder lets go, no LockTimeout

    def test_an_explicit_timeout_still_wins(self):
        c.LOCK_WAIT = 30.0
        self.hold(1.5)
        start = time.monotonic()
        with self.assertRaises(c.LockTimeout):
            with c.lock(self.dir, timeout=0.2):
                pass
        self.assertLess(time.monotonic() - start, 1.2)

    def test_sampo_run_raises_the_wait_to_300_s(self):
        c.LOCK_WAIT = 5.0
        args = argparse.Namespace(all_projects=True, sandbox=False, no_sandbox=False, runner=None, wait=1.0,
                                  stall_usd=None, max_usd=None)
        seen = []
        with mock.patch.object(sserve, "_run_all", side_effect=lambda a: seen.append(c.LOCK_WAIT) or 0):
            sserve.cmd_run(args)
        self.assertEqual(sserve.RUN_LOCK_WAIT_S, 300.0)  # the criterion: up to 300 s
        self.assertEqual(seen, [300.0])  # the run waits 300 s on the lock
        self.assertEqual(c.LOCK_WAIT, 5.0)  # and an in-process caller gets its own wait back

    def test_a_pool_write_waits_out_a_long_lock_instead_of_raising(self):
        # T-7195 review: ended() wrote run_kept/lane state through cli.mutate; a LockTimeout there escaped the pool
        # loop and stopped every live builder. The write now waits on the lock, window by window.
        from sampo import cli
        calls = []

        def flaky(p, tid, fn, event, data=None, wait=None):
            calls.append(tid)
            if len(calls) < 3:
                raise c.LockTimeout("held")
            return "written"

        with mock.patch.object(cli, "mutate", side_effect=flaky):
            self.assertEqual(sserve._mutate_waiting(object(), "T-0001", lambda x: None), "written")
        self.assertEqual(len(calls), 3)

    def test_a_resume_write_waits_out_a_long_lock_instead_of_raising(self):
        # T-7195 review: _mark_resume wrote through a raw cli.mutate, so a LockTimeout escaped the pool loop
        from sampo import cli
        brief = c.Brief({"id": "T-0001", "resume_exit": "api_error exit=1"}, [], "", [])
        events = []

        def flaky(p, tid, fn, event, data=None, wait=None):
            events.append((event, data))
            if len(events) < 2:
                raise c.LockTimeout("held")
            return brief, fn(brief)

        with mock.patch.object(cli, "mutate", side_effect=flaky), \
                mock.patch.object(c, "find_brief", side_effect=lambda p, tid: brief.copy()), \
                mock.patch.object(c, "_git", return_value="") as tip:
            saved = sserve._mark_resume(object(), brief.id, "/lane")
        tip.assert_called_once()  # take the snapshot once, outside the write retries
        self.assertEqual(events, [("run_resume", {"lane": "/lane", "cause": "api_error exit=1"})] * 2)
        self.assertEqual(saved.meta["run_kept"], "/lane")
        self.assertEqual(len(saved.meta["recoveries"]), 1)
        self.assertTrue(saved.meta["recoveries"][0].startswith("run_unfinished:api_error exit=1@"))

    def test_a_regen_through_a_symlink_defers_to_the_land_registration(self):
        # T-7195 review: a land registers its project by the real path; regen_views must find it through a symlink
        link = os.path.join(self.tmp, "link")
        os.symlink(self.dir, link)
        key = (threading.get_ident(), os.path.realpath(self.dir))
        pending = c._HELD[key] = []
        self.addCleanup(c._HELD.pop, key, None)
        p = types.SimpleNamespace(dir=link)
        with mock.patch.object(c, "main_view", side_effect=lambda q: q):
            self.assertIsNone(c.regen_views(p, mirror=False))
        self.assertEqual(pending, [p])  # the view waited for the land's release, as a same-path regen does

    def test_a_land_registers_its_project_by_the_real_path(self):
        # T-7195 review: train._hold_land keys the project by its real path, the key regen_views looks up
        from sampo import train
        link = os.path.join(self.tmp, "link")
        os.symlink(self.dir, link)
        key = (threading.get_ident(), os.path.realpath(self.dir))
        self.addCleanup(c._HELD.pop, key, None)
        self.addCleanup(train._LAND.clear)
        train._hold_land(types.SimpleNamespace(dir=link), None)
        self.assertIn(key, c._HELD)

    def test_a_busy_pool_has_three_tries_in_one_lock_budget_and_keeps_the_event(self):
        from sampo import cli
        c.LOCK_WAIT = sserve.RUN_LOCK_WAIT_S
        with mock.patch.object(cli, "mutate", side_effect=c.LockTimeout("busy")) as write:
            with self.assertRaises(c.LockTimeout):
                sserve._set_resume(object(), "T-0001", "waiting on merge")
        self.assertEqual(write.call_count, 3)
        self.assertLessEqual(sum(call.kwargs["wait"] for call in write.call_args_list), sserve.RUN_LOCK_WAIT_S)
        for call in write.call_args_list:
            self.assertEqual(call.args[3:], ("resume_park", {"why": "waiting on merge"}))

    def test_a_timeout_after_the_change_started_never_replays_the_mutation(self):
        from sampo import cli
        calls = []

        def changed(p, tid, fn, *args, **kwargs):
            fn(None)
            raise c.LockTimeout("later view lock")

        with mock.patch.object(cli, "mutate", side_effect=changed):
            with self.assertRaises(c.LockTimeout):
                sserve._mutate_waiting(object(), "T-0001", calls.append)
        self.assertEqual(len(calls), 1)
