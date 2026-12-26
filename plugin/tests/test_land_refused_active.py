"""T-4526: a land refused because a task is active in the main checkout is written to the state's land.log, and sampo next
names that task as the one thing holding every finished lane (2026-11-12: 15 accepted lanes waited 2 h while the refusal
went unread and next kept saying to run the land)."""
# map-links: plugin/lib/sampo/train.py, plugin/lib/sampo/core.py
import argparse
import io
import json
import os
import subprocess
import sys
import time
from unittest import mock

from test_lane_land import OLD, LandCase
from test_lane_train import first
from helpers import read_text

from sampo import core as c


class RefusedWhileActive(LandCase):
    def busy(self):
        """A task focused in the main checkout: the land refuses while it is active."""
        return first(self.fm("task", "new", "Mine", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step",
                             "s", "--json", "--focus").stdout)["id"]

    def land_log(self):
        path = os.path.join(c.find_project(self.repo).dir, "land.log")
        return read_text(path) if os.path.exists(path) else ""

    def dirty(self, *names):
        """T-4692: the active task's uncommitted work in files the lanes change: the one thing that holds a land."""
        for name in names:
            with open(os.path.join(self.repo, name), "w") as f:
                f.write("mine\n")

    def test_a_refusal_for_an_active_task_is_one_line_in_the_land_log(self):
        self.lane(1, "a.txt", when=OLD)
        busy = self.busy()
        self.dirty("a.txt")
        r = self.land(check=False)
        self.assertNotEqual(r.returncode, 0)
        lines = [ln for ln in self.land_log().splitlines() if busy in ln]
        self.assertEqual(len(lines), 1, self.land_log())
        self.assertIn("active in the main checkout", lines[0])
        self.assertIn(f"sampo task set {busy} status=planned", lines[0])
        self.land(check=False)
        self.assertEqual(len([ln for ln in self.land_log().splitlines() if busy in ln]), 2,
                         "each refusal appends its own line")

    def test_next_names_the_active_task_as_what_holds_every_waiting_lane(self):
        self.lane(1, "a.txt", when=OLD)
        self.lane(2, "b.txt", when=OLD)
        busy = self.busy()
        self.dirty("a.txt")
        out = self.fm("next").stdout
        self.assertIn(f"{busy} is active in the main checkout and holds the land of 2 finished lane(s)", out)
        self.assertIn(f"finish {busy}, or sampo task set {busy} status=planned", out)
        self.assertNotIn("sampo lane merge", out)
        self.assertNotIn("sampo lane land (2", out, "the hint that the land cannot run")
        self.fm("task", "set", busy, "status=planned")
        out = self.fm("next").stdout
        self.assertIn("sampo lane land (2 lanes", out, "set planned, the land is offered again")
        self.assertNotIn(f"{busy} is active in the main checkout", out)

    def test_a_land_under_way_still_says_so_beside_an_active_task(self):
        # a land that started before the task was focused takes these lanes: the rider does not name the task
        self.lane(1, "a.txt", when=OLD)
        busy = self.busy()
        with c.lock(os.path.join(c.find_project(self.repo).dir, "land")):
            out = self.fm("next").stdout
        self.assertIn("a land is under way: it trains these 1 lanes", out)
        self.assertNotIn(f"{busy} is active in the main checkout", out)

    def test_a_detached_land_writes_no_second_line_for_its_refusal(self):
        # the detached land's stderr is land.log already: _note_refusal leaves it alone there
        from sampo import train
        p, saved = c.find_project(self.repo), sys.stderr
        sys.stderr = train._Stamped(io.StringIO())
        try:
            train._note_refusal(p, "T-0009 is active in the main checkout")
        finally:
            sys.stderr = saved
        self.assertNotIn("T-0009", self.land_log(), "no line from the detached land itself")
        train._note_refusal(p, "T-0009 is active in the main checkout")
        self.assertIn("T-0009", self.land_log(), "a foreground land writes its refusal")


class SingleLand(LandCase):
    """T-5733: one land runs per project. A land started while another holds the land lock (the first one's close sweep
    included) is refused at once, before any work; the restart's execv keeps the lock; a new process adopts the lock its
    parent handed over; spawn_land starts nothing while a land holds it (2026-11-22: two lands ran 12 minutes together)."""

    def held(self):
        """The first land in its close sweep: the land lock held through an open file, as a land holds it."""
        return c.lock(os.path.join(c.find_project(self.repo).dir, "land"))

    def test_single_land_a_second_land_during_the_first_close_sweep_exits_within_one_second(self):
        from sampo import train
        self.lane(1, "a.txt", when=OLD)
        p = c.find_project(self.repo)
        real_close, seen = train._close, []

        def close(p_, main, tid, *a, **k):  # the first land is in its close sweep, holding the land lock in this process
            # the second land is another process, started now: its own open of the lock file meets the first's hold
            t0 = time.monotonic()
            r = self.land(check=False)
            seen.append((time.monotonic() - t0, r.returncode, r.stdout + r.stderr))
            return real_close(p_, main, tid, *a, **k)

        with self.in_project(), mock.patch.object(train, "_close", close):
            train.land(p, self.repo)
        self.assertTrue(seen, "the first land's close sweep ran, so the second land started inside it")
        elapsed, rc, out = seen[0]
        self.assertNotEqual(rc, 0, out)
        self.assertLess(elapsed, 1.0, "refused at once, not after a wait for the first land")
        self.assertIn("a land is already running", out)

    def test_single_land_a_symlink_planted_at_the_lock_file_is_refused_and_its_target_kept(self):
        from sampo import train
        p = c.find_project(self.repo)
        target = os.path.join(self.home, "victim.txt")
        with open(target, "w") as f:
            f.write("keep me\n")
        directory = os.path.join(p.dir, "land")
        os.makedirs(directory, exist_ok=True)
        os.symlink(target, os.path.join(directory, ".lock"))
        with self.assertRaises(OSError):  # ELOOP: the symlink is never opened, so nothing is truncated or written
            train._take_land_lock(p)
        self.assertEqual(read_text(target), "keep me\n")
        self.assertFalse(train._LAND, "no land lock is held after the refusal")

    def test_single_land_a_view_asked_for_while_the_land_holds_the_lock_waits_for_its_release(self):
        from sampo import train
        p = c.find_project(self.repo)
        with train._land_lock(p):
            c.regen_views(p, mirror=False)  # a block's view request: deferred to the land's release, not built now
            self.assertEqual(len(train._LAND["pending"]), 1, "the request is recorded on the land's lock")

    def test_single_land_the_command_says_a_land_is_already_running_while_another_holds_the_lock(self):
        self.lane(1, "a.txt", when=OLD)
        with self.held():
            r = self.land(check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a land is already running", r.stdout + r.stderr)

    def test_single_land_spawn_land_starts_nothing_while_a_land_holds_the_lock(self):
        from sampo import train
        p = c.find_project(self.repo)
        with self.held(), mock.patch.dict(os.environ), mock.patch.object(subprocess, "Popen") as popen:
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            self.assertIsNone(train.spawn_land(p, self.repo, approved=False))
        popen.assert_not_called()

    def test_single_land_the_restart_execs_while_the_lock_is_still_held_by_the_inherited_descriptor(self):
        from sampo import train
        p = c.find_project(self.repo)
        seen = []

        def fake_exec(*_):  # the process is replaced here: the lock must be held with its descriptor inheritable
            seen.append((train.landing(p), os.get_inheritable(train._LAND["fd"])))
        got = {"restart": True, "landed": [], "parked": [], "stopped": "", "hand": [], "trains": 0, "lines": [],
               "closed": [], "ship_grant": None, "ship_asked": False, "ship_failed": None}
        with mock.patch.object(train, "land", return_value=got), mock.patch("os.execv", side_effect=fake_exec), \
                mock.patch.dict(os.environ), mock.patch.object(c, "panicked", return_value=False):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            train.cmd_land(p, argparse.Namespace(batch=None, first=None, bg=False, json=True), self.repo)
        self.assertEqual(seen, [(True, True)], "no window: the lock is held at the exec, by the descriptor it hands on")
        self.assertFalse(train.landing(p), "the lock is released once the land is over")

    def test_single_land_the_restart_builds_the_views_deferred_under_the_lock_before_the_exec(self):
        from sampo import train
        p = c.find_project(self.repo)
        calls, seen = [], []
        real = c.regen_views

        def spy(p_, *a, **k):
            calls.append(k)
            return real(p_, *a, **k)

        def fake_land(*_a, **_k):  # a view asked for while the land holds the lock waits for its release
            train._LAND["pending"].append(p)
            return {"restart": True, "landed": [], "parked": [], "stopped": "", "hand": [], "trains": 0, "lines": [],
                    "closed": [], "ship_grant": None, "ship_asked": False, "ship_failed": None}

        def fake_exec(*_):  # exec replaces the process, so no _drop_land runs: the deferred view is built before it
            seen.append(list(calls))
        with mock.patch.object(train, "land", side_effect=fake_land), mock.patch("os.execv", side_effect=fake_exec), \
                mock.patch.object(c, "regen_views", side_effect=spy), mock.patch.dict(os.environ), \
                mock.patch.object(c, "panicked", return_value=False):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            train.cmd_land(p, argparse.Namespace(batch=None, first=None, bg=False, json=True), self.repo)
        self.assertEqual(seen, [[{"mirror": False}]], "the view was built once, under the lock, before the exec")
        self.assertFalse(train.landing(p), "the lock is released once the land is over")

    def test_single_land_a_new_process_adopts_the_lock_its_parent_handed_over(self):
        from sampo import train
        p = c.find_project(self.repo)
        fd = train._take_land_lock(p)
        os.set_inheritable(fd, True)
        self.addCleanup(train._drop_land)
        with mock.patch.dict(os.environ, {train.LAND_HANDOFF_ENV: str(fd)}):
            self.assertTrue(train._adopt_land_handoff(p))
            self.assertNotIn(train.LAND_HANDOFF_ENV, os.environ, "the variable does not reach the land's children")
            self.assertTrue(train.landing(p), "still held")
            self.assertFalse(os.get_inheritable(fd), "no child inherits the lock")
        train._drop_land()
        self.assertFalse(train.landing(p))

    def test_single_land_a_restart_on_new_code_lands_the_waiting_lane_with_no_refusal(self):
        # T-7189: the real exec is stubbed into a child that inherits the lock's descriptor and the handoff variable, as
        # execv does; the exec'd land must adopt the lock and land the second lane, never "a land is already running"
        from sampo import train
        self.lane(1, "a.txt", when=OLD)
        second = self.lane(2, "b.txt", when=OLD)
        p = c.find_project(self.repo)
        children = []

        def fake_exec(_exe, argv):
            fd = int(os.environ[train.LAND_HANDOFF_ENV])
            r = subprocess.run([sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo"), "lane", "land"], cwd=self.repo,
                               env=dict(os.environ), pass_fds=(fd,), capture_output=True, text=True, timeout=300)
            children.append(r)
        got = {"restart": True, "landed": [], "parked": [], "stopped": "", "hand": [], "trains": 0, "lines": [],
               "closed": [], "ship_grant": None, "ship_asked": False, "ship_failed": None}
        with self.in_project(), mock.patch.object(train, "land", return_value=got), mock.patch("os.execv", side_effect=fake_exec), \
                mock.patch.object(c, "panicked", return_value=False):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            train.cmd_land(p, argparse.Namespace(batch=None, first=None, bg=False, json=True), self.repo)
        self.assertEqual(len(children), 1, "the restart execs once")
        out = children[0].stdout + children[0].stderr
        self.assertNotIn("a land is already running", out)
        self.assertEqual(children[0].returncode, 0, out)
        self.assertIn(second, out, "the waiting lane is landed by the exec'd land")


class NoNewRed(LandCase):
    """T-9079: a landed merge whose record is red or conflict held every later land, even when its classes were trunk's own
    red (2026-11-30 from 13:45: 8 lands landed 0 lanes, 54 waited behind one task's 16 conflict classes). A record whose
    every class run.py still shows red on trunk is excused for a lane that fails no other class; any other record or lane
    still holds, with the same merges wait line."""
    RED = "test_x.RedOne"
    WAIT = "merges wait: the full suite is red on a landed merge"

    def setUp(self):
        super().setUp()
        from sampo import lanes
        self.lanes = lanes
        self.p = c.find_project(self.repo)
        os.makedirs(lanes._pm_dir(self.p), exist_ok=True)
        mock.patch.object(lanes, "pm_spawn").start()
        self.addCleanup(mock.patch.stopall)

    def record(self, classes, state="conflict"):
        sha = c.git_head(self.repo)
        c.write_atomic(os.path.join(self.lanes._pm_dir(self.p), f"{sha}.json"), json.dumps(
            {"sha": sha, "task": "T-3923", "state": state, "run_at": sha, "n": 1, "at": c.now(), "classes": classes}))
        return sha

    def refuse(self, tid, *names):
        """The Log line a refused close writes (train._close's own format), for the brief and lane tip as they are now."""
        from sampo import train
        b = c.find_brief(self.p, tid)
        sha = train._git(b.meta["lane"], "rev-parse", "--short", "HEAD").stdout.strip()
        why = f"python3 plugin/tests/run.py test_x on 3 affected test module(s), failing {', '.join(names)}; blamed: nothing"
        b.append_log(f"land: close refused: {why} @ {train._brief_hash(b)} {sha} {train._code_id()}")
        c.save_brief(self.p, b)

    def known(self, *red):
        from sampo import train
        return mock.patch.object(train, "_known_red", lambda main, classes: {k: 5.0 for k in classes if k in red})

    def wait(self, *ids):
        self.lanes.pm_wait(self.p, self.repo, list(ids) or None)

    def test_red_trunk_fixer_files_once_for_a_refused_land_with_each_first_red_record(self):
        # T-9045: two landed merges in a row red on one class, only the second red on another.
        tid = self.lane(1, "a.txt")
        older = self.record([self.RED], state="red")
        self.git("commit", "--allow-empty", "-qm", "newer")
        newer = self.record([self.RED, "test_y.Other"], state="red")
        self.lanes.pm_set(self.p, newer, n=2)
        with self.known(), mock.patch.object(self.lanes, "pm_spawn"):
            for _ in range(2):
                with self.assertRaisesRegex(c.PolicyError, self.WAIT):
                    self.wait(tid)
        fixes = [b for b in c.load_briefs(self.p) if b.meta.get("trunk_red")]
        self.assertEqual(len(fixes), 1)
        b = fixes[0]
        self.assertEqual((b.status, b.priority), ("planned", "urgent"))
        self.assertEqual(b.meta["trunk_red"], [self.RED, "test_y.Other"])
        self.assertIn(f"{self.RED} at {older[:12]}", b.section("Raw request"))
        self.assertIn(f"test_y.Other at {newer[:12]}", b.section("Raw request"))
        self.assertEqual(self.lanes._pm_rec(self.p, older)["state"], "red")

    def test_red_trunk_fixer_skips_an_excused_lane_and_a_strict_non_land_check(self):
        tid = self.lane(1, "a.txt")
        self.record([self.RED], state="red")
        with self.known(self.RED):
            self.wait(tid)
            with self.assertRaisesRegex(c.PolicyError, self.WAIT):
                self.wait()
        self.assertFalse(any(b.meta.get("trunk_red") for b in c.load_briefs(self.p)))

    def test_red_trunk_fixer_a_capture_failure_cannot_silence_the_hold(self):
        tid = self.lane(1, "a.txt")
        self.record([self.RED], state="red")
        with self.known(), mock.patch.object(self.lanes, "trunk_red_capture", side_effect=OSError()) as capture:
            with self.assertRaisesRegex(c.PolicyError, self.WAIT):
                self.wait(tid)
        capture.assert_called_once()

    def excused(self):
        return [e for e in c.ledger_tail(self.p, 200) if e.get("event") == "pm_excused"]

    def test_no_new_red_a_known_red_conflict_record_lets_a_clean_lane_land_and_the_strict_check_still_holds(self):
        tid = self.lane(1, "a.txt")
        sha = self.record([self.RED])
        with self.known(self.RED):
            self.wait(tid)
            with self.assertRaisesRegex(c.PolicyError, self.WAIT):
                self.wait()  # no lane named (ship's strict path): nothing is excused
        got = self.excused()
        self.assertEqual(len(got), 1, got)
        self.assertEqual(got[0].get("task"), tid)
        self.assertEqual(got[0]["data"]["classes"], [self.RED])
        self.assertEqual(self.lanes._pm_rec(self.p, sha)["state"], "conflict", "the record is left as it was")

    def test_no_new_red_a_lane_that_fails_only_the_records_class_is_excused_and_one_that_fails_another_is_held(self):
        ok, bad = self.lane(1, "a.txt"), self.lane(2, "b.txt")
        self.record([self.RED])
        self.refuse(ok, self.RED)
        self.refuse(bad, self.RED, "test_y.Other")
        with self.known(self.RED):
            self.wait(ok)
            with self.assertRaises(c.PolicyError) as held:
                self.wait(bad)
            with self.assertRaises(c.PolicyError):
                self.wait(ok, bad)
        self.assertIn(self.WAIT, str(held.exception))
        self.assertIn(self.RED, str(held.exception), "the line names the record that holds")

    def test_no_new_red_a_record_with_a_class_run_py_cannot_vouch_for_holds_every_land(self):
        tid = self.lane(1, "a.txt")
        for classes, red in (([self.RED, "test_z.Gone"], (self.RED,)), ([self.RED], ()), ([self.RED, "suite exit 1"], (self.RED,)),
                             (["suite exit 1"], ("suite exit 1",)), ([], ())):
            self.record(classes)
            with self.known(*red), self.assertRaisesRegex(c.PolicyError, self.WAIT, msg=str(classes)):
                self.wait(tid)
        self.assertEqual(self.excused(), [])

    def test_no_new_red_a_lane_that_edits_the_red_classes_test_is_held(self):
        tid = self.lane(1, "test_x.py", "x = 1\n")
        self.record([self.RED])
        with self.known(self.RED), self.assertRaisesRegex(c.PolicyError, self.WAIT):
            self.wait(tid)

    def test_no_new_red_a_lane_with_no_brief_is_held_and_a_red_record_is_excused_like_a_conflict(self):
        self.record([self.RED], state="red")
        with self.known(self.RED), self.assertRaisesRegex(c.PolicyError, self.WAIT):
            self.wait("T-0000")
        tid = self.lane(1, "a.txt")
        with self.known(self.RED):
            self.wait(tid)

    def test_no_new_red_merge_names_the_lane_it_lands_to_the_check(self):
        tid = self.lane(1, "a.txt")
        b = c.find_brief(self.p, tid)
        with mock.patch.object(self.lanes, "pm_wait", side_effect=RuntimeError("stop")) as pm, \
                self.assertRaises(RuntimeError):
            self.lanes.merge(self.p, b, self.repo)
        pm.assert_called_once_with(self.p, self.repo, [tid], mock.ANY, files=["a.txt"])  # T-9133: the lane tip the hold judges; T-9079: the lane's files judge the check


class LandLockProbe(LandCase):
    """T-13504/T-5759/T-13648: a probe's instant hold is no land (the land waits it out, bounded); a hold a live process
    marks is a land (refused at once, naming the holder and that the trunk lock is separate); a dead holder's mark waits
    out the deadline and is then refused, never endless."""

    def lock_path(self):
        p = c.find_project(self.repo)
        directory = os.path.join(p.dir, "land")
        os.makedirs(directory, exist_ok=True)
        return p, os.path.join(directory, ".lock")

    def test_eta_and_lock_probes_ignore_a_released_lock_and_a_reused_pid(self):
        from sampo import train, eta
        p, path = self.lock_path()
        pid = os.getpid()
        with train._land_lock(p):
            self.assertTrue(train.landing(p))
            self.assertEqual(eta._holder(p)[0], pid)
        self.assertIsNone(eta._holder(p), "the holder is still alive but released the lock")
        with train._land_lock(p):
            with open(path, "w") as mark:
                mark.write(f"{pid} 123.0 sampo lane land ticks={c.proc_ticks(pid) + 1}")
            self.assertFalse(train.landing(p))
            self.assertIsNone(eta._holder(p))
            with open(path, "w") as mark:
                mark.write(f"{pid} 123.0 sampo lane land")
            self.assertTrue(train.landing(p))
            self.assertEqual(eta._holder(p), (pid, 123.0))

    def test_failed_holder_mark_releases_the_lock_and_descriptor(self):
        from sampo import train
        p, path = self.lock_path()
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
        with mock.patch.object(train, "_open_land_lock", return_value=fd), \
                mock.patch.object(os, "pwrite", side_effect=OSError("full")), self.assertRaises(OSError):
            train._take_land_lock(p)
        self.assertFalse(train._LAND)
        with self.assertRaises(OSError):
            os.fstat(fd)
        with train._land_lock(p):
            self.assertTrue(train.landing(p))

    def test_a_probes_instant_hold_neither_refuses_a_land_nor_reads_as_a_running_land(self):
        import fcntl
        import threading
        from sampo import train
        p, path = self.lock_path()
        held, release = threading.Event(), threading.Event()

        def probe():  # a concurrent probe (sampo ui --json polls landing): holds the lock an instant, writes no mark
            fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
            fcntl.flock(fd, fcntl.LOCK_EX)
            held.set()
            release.wait(5)
            os.close(fd)
        t = threading.Thread(target=probe)
        t.start()
        self.addCleanup(t.join)
        self.addCleanup(release.set)
        self.assertTrue(held.wait(5))
        self.assertFalse(train.landing(p), "a busy lock with no live holder mark is no running land")
        threading.Timer(0.2, release.set).start()  # the probe lets go shortly: the land is taken, not refused
        t0 = time.monotonic()
        fd = train._take_land_lock(p)
        self.addCleanup(train._drop_land)
        self.assertLess(time.monotonic() - t0, train.LAND_PROBE_WAIT_S, "taken within the wait, not at its end")
        self.assertTrue(train.landing(p), "now a live land holds it")
        self.assertEqual(train._LAND["fd"], fd)

    def test_a_live_holder_refuses_at_once_and_the_refusal_names_the_lock_and_the_trunk_path(self):
        from sampo import train
        p, _path = self.lock_path()
        train._take_land_lock(p)  # this process's own land: its mark names a live pid
        self.addCleanup(train._drop_land)
        t0 = time.monotonic()
        with self.assertRaises(c.LockTimeout) as got:
            train._take_land_lock(p)
        self.assertLess(time.monotonic() - t0, train.LAND_PROBE_WAIT_S, "a live holder is never waited for")
        err = train._land_busy("closes the lanes it lands", train._held_text(got.exception))
        self.assertIn("the land lock (land/.lock) is held", str(err))
        self.assertIn("last known holder: pid", str(err))
        self.assertIn("sampo lane merge --now takes the trunk lock alone", str(err))

    def test_a_dead_holders_mark_waits_out_the_deadline_then_refuses(self):
        import fcntl
        import subprocess as sp
        from sampo import train
        p, path = self.lock_path()
        child = sp.Popen([sys.executable, "-c", "pass"])
        child.wait()
        dead = child.pid  # reaped: no live process holds this pid
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.pwrite(fd, f"{dead} {time.time():.1f} sampo lane land".encode(), 0)
        self.assertFalse(train.landing(p), "a hold whose mark names no live process is no land")
        with mock.patch.object(train, "LAND_PROBE_WAIT_S", 0.3):
            t0 = time.monotonic()
            with self.assertRaises(c.LockTimeout):
                train._take_land_lock(p)
            waited = time.monotonic() - t0
        self.assertTrue(0.25 <= waited < 3.0, f"waited for the deadline, not forever: {waited:.2f} s")
