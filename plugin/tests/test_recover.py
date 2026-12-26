"""T-3928: a restart nobody announced. Long jobs journal themselves; sampo recover brings back what a reboot interrupted."""
import argparse
import functools
import json
import os
import shutil
import signal
import subprocess
import time
import types
import unittest
from unittest import mock

import test_lanes
from helpers import ForemanTestCase

from sampo import bus, cli, hooks, lanepilot, lanes, pilotsig, recover, train
from sampo import core as c

OLD = "11111111-old-boot"


class RecoverFixture(ForemanTestCase):
    """The project, boot id and old-entry helpers the recover tests share. No test_ methods here: a class that inherits
    them would run them again (T-3815)."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.boot = os.path.join(self.tmp, "boot_id")
        with open(self.boot, "w") as f:
            f.write("22222222-new-boot\n")
        for patch in (mock.patch.object(hooks, "BOOT_ID", self.boot),
                      mock.patch.object(recover, "btime", lambda: time.time() - 100)):
            patch.start()
            self.addCleanup(patch.stop)

    def old_entry(self, kind="lane", argv=("lane", "land", "--first", "T-0001"), boot=OLD, name="a", ago=9000, pid=1):
        os.makedirs(recover._dir(self.p), exist_ok=True)
        path = os.path.join(recover._dir(self.p), f"{boot[:8]}-{name}.json")
        with open(path, "w") as f:
            json.dump({"kind": {"lane": "land"}.get(kind, kind), "argv": list(argv), "cwd": self.repo, "pid": pid,
                       "boot": boot, "project": self.p.slug, "start": time.time() - ago}, f)
        return path

    def age(self, path):
        os.utime(path, (time.time() - 3600,) * 2)


class HourlyTick(RecoverFixture):
    def setUp(self):
        super().setUp()
        c.update_meta(self.p, drive=True)
        for patch in (mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="", SAMPO_NO_BACKGROUND=""),
                      mock.patch.object(c, "real_state_dirs", return_value=[]),
                      mock.patch.object(recover, "damaged", return_value=None),
                      mock.patch.object(train, "landing", return_value=False)):
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(recover, "spawn", return_value=4242)
        self.start = patch.start()
        self.addCleanup(patch.stop)

    def eligible(self, *args, **kw):
        path = self.old_entry(*args, **kw)
        with open(path) as f:
            rec = json.load(f)
        c.write_atomic(path, json.dumps(dict(rec, hourly_eligible=True)))
        return path

    def test_untagged_history_is_preserved_even_beside_a_newly_eligible_job(self):
        old = self.old_entry(ago=10000)
        self.assertIsNone(recover.tick(self.p))
        self.start.assert_not_called()
        self.eligible(name="new")
        self.assertEqual(recover.tick(self.p)["pid"], 4242)
        self.assertTrue(os.path.isfile(old))

    def test_a_real_journal_marks_only_eligible_jobs_at_launch(self):
        for kind, args, paused, eligible in (("land", ["lane", "land"], False, True),
                                              ("train", ["lane", "train"], True, False),
                                              ("run", ["run"], False, False)):
            c.update_meta(self.p, paused=paused)
            with recover.journal(self.p, kind, args, cwd=self.repo):
                row, = recover.entries(self.p)
                self.assertEqual(row.get("hourly_eligible", False), eligible)

    def test_timer_cli_observes_global_and_reboot_pause_files(self):
        from sampo import night
        entry = self.eligible()
        for marker in ("PANIC", "safe/PANIC"):
            path = os.path.join(c.state_dir(), marker)
            c.write_atomic(path, "stop now")
            with mock.patch.object(cli, "resolve", return_value=self.p), self.assertRaises(c.PolicyError):
                night.cmd_night(types.SimpleNamespace(tick=True))
            self.assertIsNone(recover.tick(self.p))
            self.assertTrue(os.path.isfile(entry))
            os.unlink(path)
        self.start.assert_not_called()

    def test_only_the_newest_land_or_train_restarts_once_and_manual_recovery_reports_it(self):
        self.eligible("train", ("lane", "train"), name="older", ago=10000)
        self.eligible()
        self.eligible("run", ("run", "--max", "2"), name="builder")
        self.eligible("night", ("night",), name="night")
        self.eligible("ship", ("ship",), name="ship")
        self.assertEqual(recover.tick(self.p)["pid"], 4242)
        self.assertIsNone(recover.tick(self.p))
        self.start.assert_called_once()
        self.assertEqual(self.start.call_args.args[1]["argv"], ["lane", "land", "--first", "T-0001"])
        self.assertEqual({e["kind"] for e in recover.interrupted(self.p)}, {"night", "ship", "run"})
        report = recover.recover(self.p)
        self.assertEqual(report["hourly"]["kind"], "land")
        self.assertEqual(len(report["restarted"]), 3, "the hourly restart was not repeated")

    def test_paused_disabled_busy_and_damaged_leave_the_interrupted_train_for_later(self):
        entry = self.eligible("train", ("lane", "train"))
        for field, value in (("paused", True), ("drive", False), ("sensitive", True)):
            c.update_meta(self.p, **{field: value})
            self.assertIsNone(recover.tick(self.p))
            c.update_meta(self.p, **{field: not value})
        for hold in (mock.patch.object(c, "panicked", return_value=True),
                     mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="1"),
                     mock.patch.dict(os.environ, SAMPO_NO_BACKGROUND="1"),
                     mock.patch.object(train, "landing", return_value=True),
                     mock.patch.object(recover, "damaged", return_value="missing object")):
            with hold:
                self.assertIsNone(recover.tick(self.p))
        self.start.assert_not_called()
        self.assertTrue(os.path.exists(entry))
        self.assertEqual(recover.tick(self.p)["kind"], "train")

    def test_a_train_started_during_the_damage_scan_keeps_the_boot_attempt(self):
        entry = self.eligible("train", ("lane", "train"))
        with mock.patch.object(train, "landing", side_effect=[False, True]):
            self.assertIsNone(recover.tick(self.p))
        self.start.assert_not_called()
        self.assertTrue(os.path.isfile(entry))
        self.assertFalse(os.path.exists(recover._hourly_path(self.p)))
        self.assertEqual(recover.tick(self.p)["pid"], 4242)
        self.start.assert_called_once()

    def test_pressure_or_a_live_release_preserves_the_boot_attempt_and_interrupted_job(self):
        entry = self.eligible("train", ("lane", "train"))
        with mock.patch.object(lanes, "_idle_launch_held", return_value=True) as held, \
                mock.patch.object(lanes, "queue_pressure", return_value="scratch full") as pressure, \
                mock.patch.object(recover, "damaged", return_value=None) as check:
            self.assertIsNone(recover.tick(self.p))
            held.return_value = False
            self.assertIsNone(recover.tick(self.p))
            check.assert_not_called()
            pressure.side_effect = ["", "memory short"]
            self.assertIsNone(recover.tick(self.p))
            check.assert_called_once_with(self.p)
            self.start.assert_not_called()
            self.assertTrue(os.path.isfile(entry))
            self.assertFalse(os.path.exists(recover._hourly_path(self.p)))
            pressure.side_effect = None
            pressure.return_value = ""
            self.assertEqual(recover.tick(self.p)["pid"], 4242)
            self.assertIsNone(recover.tick(self.p))
            self.start.assert_called_once()

    def test_journal_labels_cannot_replay_other_commands_approval_flags_or_other_checkouts(self):
        for args in (("run",), ("lane", "train"), ("lane", "land", "--approval-ino", "7"),
                     ("lane", "land", "-p", "elsewhere"), ("lane", "land", "--dry")):
            self.eligible(argv=args)
            self.assertIsNone(recover.tick(self.p), args)
        for key in ("cwd", "project"):
            path = self.eligible()
            with open(path) as src:
                rec = json.load(src)
            rec[key] = "elsewhere"
            with open(path, "w") as dst:
                json.dump(rec, dst)
            self.assertIsNone(recover.tick(self.p))
        self.start.assert_not_called()

    def test_a_failed_launch_is_retryable_but_a_crash_during_launch_is_ambiguous(self):
        path = self.eligible()
        self.start.side_effect = [OSError("no log"), None, KeyboardInterrupt()]
        with self.assertRaises(OSError):
            recover.tick(self.p)
        self.assertIsNone(recover.tick(self.p))
        with self.assertRaises(KeyboardInterrupt):
            recover.tick(self.p)
        self.assertIsNone(recover.tick(self.p))
        self.assertTrue(os.path.exists(path))
        with mock.patch.object(recover, "boot", return_value="third-boot"):
            self.assertIsNone(recover.tick(self.p))
        self.assertEqual(self.start.call_count, 3)


class RecoverJournal(RecoverFixture):
    """The journal, its pid checks and boot pruning, and the one-restart-per-lock rule. Kept off the fixture so the
    classes that share its helpers do not run these again (T-3815)."""

    def test_a_run_that_re_execs_under_systemd_inhibit_leaves_no_record_behind(self):
        """T-7793: the exec'd fm run journals itself under its new pid; the record the first process wrote had no
        finally to remove it, so each fm run left one, and the next reboot restarted every one of them."""
        from sampo import serve
        seen = []

        def execvpe(*a):
            seen.append(recover.entries(self.p))
            raise KeyboardInterrupt("the exec")

        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_INHIBITED"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(serve.shutil, "which", lambda n: "/usr/bin/" + n), \
                mock.patch.object(serve.subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=0)), \
                mock.patch.object(serve.os, "execvpe", execvpe), self.assertRaises(KeyboardInterrupt):
            with recover.journal(self.p, "run", ["run", "--parallel", "6"]):
                serve._inhibit()
        self.assertEqual(seen, [[]], "the record is gone before the exec replaces the process")
        with recover.journal(self.p, "run", ["run"]):
            recover.forget()
            self.assertEqual(recover.entries(self.p), [])
        self.assertEqual(recover.entries(self.p), [], "a forgotten record's finally removes nothing twice")

    def test_recover_restarts_one_run_per_project_the_newest_and_drops_the_rest(self):
        """T-7793: one run holds a project's run lock and the others exit, so restarting 24 of them made the winner a
        race: a --max 1 run won and the runner stopped after one task. Lands and trains share the train lock."""
        older = [self.old_entry("run", ("run", "--parallel", "6", "--max", "1"), name="r1", ago=9000),
                 self.old_entry("run", ("run", "--fit", "--max", "2"), name="r2", ago=8000),
                 self.old_entry("lane", ("lane", "land", "--dry"), name="l1", ago=7000)]
        newest = self.old_entry("run", ("run", "--parallel", "6", "--max", "60"), name="r3", ago=500)
        land = self.old_entry("train", ("lane", "train"), name="l2", ago=600)
        self.assertEqual([e["argv"] for e in recover.interrupted(self.p)],
                         [["lane", "train"], ["run", "--parallel", "6", "--max", "60"]])
        started = []
        with mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            recover.recover(self.p)
        self.assertEqual(started, [["lane", "train"], ["run", "--parallel", "6", "--max", "60"]])
        self.assertFalse(any(os.path.exists(x) for x in [*older, newest, land]), "the dropped records go too")

    def test_each_project_lock_restarts_its_own_newest_job(self):
        """T-7999: run, train and ship take different locks, so each comes back once; a land shares the train lock."""
        self.old_entry("run", ("run", "--max", "1"), name="r1", ago=9000)
        self.old_entry("run", ("run", "--parallel", "6"), name="r2", ago=800)
        self.old_entry("land", ("lane", "land"), name="l1", ago=700)
        self.old_entry("train", ("lane", "train"), name="t1", ago=600)
        self.old_entry("ship", ("ship",), name="s1", ago=500)
        self.assertEqual([e["argv"] for e in recover.interrupted(self.p)],
                         [["run", "--parallel", "6"], ["lane", "train"], ["ship"]])

    def test_damaged_start_times_never_displace_the_newest_job_or_stop_journaling(self):
        # T-8045: sorting once per long job used to raise on a string beside a timestamp.
        newest = self.old_entry("run", ("run", "--max", "60"), name="current")
        damaged = []
        for i, stamp in enumerate(("yesterday", True, None, {}, float("nan"), float("inf"))):
            path = self.old_entry("run", ("run", "--max", "1"), name=f"damaged{i}")
            with open(path) as f:
                row = json.load(f)
            with open(path, "w") as f:
                json.dump({**row, "start": stamp}, f)
            damaged.append(path)
        with recover.journal(self.p, "run", ["run"]):
            self.assertEqual(len(recover.entries(self.p)), len(damaged) + 2)
        self.assertEqual([e["file"] for e in recover.entries(self.p)], [*damaged, newest])
        self.assertEqual([e["file"] for e in recover.interrupted(self.p)], [newest])

    def test_damaged_journal_pruning_does_not_stop_a_job_or_mask_its_error(self):
        with mock.patch.object(recover, "_prune", side_effect=OSError("read failed")), \
                self.assertRaisesRegex(RuntimeError, "job failed"):
            with recover.journal(self.p, "run", ["run"]):
                self.assertEqual([e["argv"] for e in recover.entries(self.p)], [["run"]])
                raise RuntimeError("job failed")
        self.assertEqual(recover.entries(self.p), [])

    def test_a_restarted_job_starts_under_the_lane_memory_ceiling_when_one_is_set(self):  # T-13922
        from sampo import cpu
        with mock.patch.object(recover.subprocess, "Popen", return_value=types.SimpleNamespace(pid=4242)) as popen, \
                mock.patch.object(cpu, "lane_memory_plan", return_value=("/cg", 1, 500)), \
                mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": ""}), mock.patch.object(c, "panicked", return_value=False):
            self.assertEqual(recover.spawn(self.p, {"kind": "land", "argv": ["lane", "land"]}), 4242)
        argv = popen.call_args.args[0]
        self.assertIn("--lane-child", argv)
        self.assertEqual(argv[-2:], ["lane", "land"])

    def test_restarted_jobs_append_to_their_own_logs_with_the_actual_command(self):
        # T-7785: a keeper reads the land or run log as soon as the child starts.
        jobs = [("land", ["lane", "land", "--first", "T-0001"], os.path.join(self.p.dir, "land.log")),
                ("run", ["run", "--max", "1"], os.path.join(c.state_dir(), "logs", f"run-{self.p.slug}.log")),
                ("ship", ["ship"], os.path.join(self.p.dir, "ship.log")),
                ("train", ["lane", "train"], os.path.join(self.p.dir, "restart-train.log")),
                ("night", ["night"], os.path.join(self.p.dir, "restart-night.log"))]
        for kind, args, path in jobs:
            with self.subTest(kind=kind):
                def start(argv, **kwargs):
                    self.assertEqual(argv[1:], args)
                    self.assertTrue(kwargs["start_new_session"])
                    with open(path) as f:
                        self.assertIn("sampo " + " ".join(args), f.read())
                    kwargs["stdout"].write(f"child output {kind}\n")
                    return types.SimpleNamespace(pid=4242)

                with mock.patch.object(recover.subprocess, "Popen", side_effect=start), \
                        mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": ""}), mock.patch.object(c, "panicked", return_value=False):
                    self.assertEqual(recover.spawn(self.p, {"kind": kind, "argv": [*args, "--bg"]}), 4242)
                with open(path) as f:
                    text = f.read()
                self.assertNotIn("--bg", text)
                self.assertTrue(text.endswith(f"child output {kind}\n"), text)

    def test_restart_report_matches_launch_and_hides_credentials(self):
        import contextlib
        import io
        self.old_entry("run", ("run", "--max", "8", "--bg", "--token", "test-only-value"))
        err = io.StringIO()
        with mock.patch.object(recover, "spawn", return_value=4242), contextlib.redirect_stderr(err):
            report = recover.recover(self.p)
        row, = report["restarted"]
        self.assertIn(f"run-{self.p.slug}.log", row)
        for message in (row, err.getvalue()):
            self.assertIn("sampo run --max 8", message)
            self.assertNotIn("--bg", message)
            self.assertNotIn("test-only-value", message)

    def test_failed_restart_keeps_its_record_and_the_next_job_can_still_start(self):
        land = self.old_entry("land", ("lane", "land"), name="land", ago=90)
        run = self.old_entry("run", ("run",), name="run", ago=70)
        with mock.patch.object(recover, "spawn", side_effect=[OSError("log unavailable"), 4242]):
            report = recover.recover(self.p)
        self.assertEqual(len(report["left"]), 1)
        self.assertEqual(len(report["restarted"]), 1)
        self.assertTrue(os.path.exists(land))
        self.assertFalse(os.path.exists(run))

    def test_a_dry_lane_command_never_becomes_a_restartable_job(self):
        for action in ("land", "train"):
            self.assertIsNone(recover._kind(types.SimpleNamespace(verb="lane", action=action, dry=True)))

        argv = ["lane", "land", "--dry"]
        self.assertEqual(recover._job_argv({"argv": [*argv, "--bg"]}), argv, "never strip a legacy preview flag")

    def test_hourly_land_never_inherits_the_callers_session_or_approval(self):
        from sampo import hitl
        env = {"FOREMAN_NO_BACKGROUND": "", "CLAUDE_CODE_SESSION_ID": "old", hitl.APPROVAL_PID_ENV: "123"}
        job = {"kind": "land", "argv": ["lane", "land", "--keep"], "hourly": True}
        with mock.patch.dict(os.environ, env), mock.patch.object(c, "panicked", return_value=False), \
                mock.patch.object(recover.subprocess, "Popen") as start:
            recover.spawn(self.p, job)
        child = start.call_args.kwargs["env"]
        self.assertNotIn(hitl.APPROVAL_PID_ENV, child)
        self.assertNotIn("CLAUDE_CODE_SESSION_ID", child)

    def test_project_pause_prevents_a_detached_restart_even_without_a_global_stop(self):
        job = {"kind": "land", "argv": ["lane", "land"]}
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "SAMPO_NO_BACKGROUND": ""}), \
                mock.patch.object(c, "panicked", return_value=False), \
                mock.patch.object(c, "project_hold", return_value=True), \
                mock.patch.object(recover.subprocess, "Popen") as spawn:
            self.assertIsNone(recover.spawn(self.p, job))
            spawn.assert_not_called()

    def test_paused_job_and_unavailable_log_leave_the_job_unlaunched(self):
        path = os.path.join(self.p.dir, "land.log")
        job = {"kind": "land", "argv": ["lane", "land"]}
        with mock.patch.object(recover.subprocess, "Popen") as start, \
                mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": ""}):
            with mock.patch.object(c, "panicked", return_value=True):
                self.assertIsNone(recover.spawn(self.p, job))
                self.assertFalse(os.path.exists(path))
            target = os.path.join(self.tmp, "other.log")
            os.symlink(target, path)
            with mock.patch.object(c, "panicked", return_value=False), self.assertRaises(OSError):
                recover.spawn(self.p, job)
            self.assertFalse(os.path.exists(target))
            start.assert_not_called()

    def test_an_out_of_range_pid_is_not_alive_and_does_not_raise(self):
        """T-7999: os.kill raises OverflowError past the C int range; a record holding such a pid names no process, and
        journal() (which prunes the running/ records) must neither raise on it nor keep the record."""
        boot = "22222222-new-boot"
        huge = self.old_entry("run", ("run", "--max", "1"), boot=boot, name="huge", pid=2 ** 70)
        with recover.journal(self.p, "run", ["run"]):
            self.assertFalse(os.path.exists(huge), "a record whose pid is out of range is pruned, not kept")
        self.assertFalse(recover._alive(2 ** 70))

    def test_a_stamped_out_of_range_pid_neither_holds_the_project_nor_survives_pruning(self):
        huge = self.old_entry("run", ("run",), name="huge", boot=recover.boot(), pid=2**70)
        with open(huge, encoding="utf-8") as f:
            row = json.load(f)
        c.write_atomic(huge, json.dumps(dict(row, ticks=17)))
        previous = self.old_entry("run", ("run",), name="previous", pid=2**70)
        # A damaged journal can retain start ticks even though the PID no longer fits the OS type.
        with mock.patch.object(c, "proc_ticks", return_value=0), mock.patch.object(os, "kill", side_effect=OverflowError):
            with recover.journal(self.p, "run", ["run"]):
                self.assertFalse(os.path.exists(huge))
                self.assertTrue(os.path.exists(previous), "old-boot jobs still belong to interrupted recovery")
        self.assertEqual([e["file"] for e in recover.interrupted(self.p)], [previous])

    def test_live_jobs_checks_the_recorded_ticks_only_for_representable_pids(self):
        largest = 2**31 - 1
        for kind, pid in (("ship", largest), ("run", largest + 1)):
            path = self.old_entry(kind, (kind,), boot=recover.boot(), name=kind, pid=pid)
            with open(path, encoding="utf-8") as f:
                row = json.load(f)
            c.write_atomic(path, json.dumps(dict(row, ticks=17)))
        with mock.patch.object(c, "same_process", return_value=True) as owner:
            self.assertEqual(recover._live_jobs(self.p), ["ship"])
            owner.assert_called_once_with(largest, 17)
        with (mock.patch.object(c, "proc_ticks", return_value=0),
              mock.patch.object(c, "_zombie", return_value=False),
              mock.patch.object(os, "kill", side_effect=PermissionError)):
            self.assertEqual(recover._live_jobs(self.p), ["ship"], "keep unreadable owners with valid PIDs")

    def test_a_record_whose_job_died_this_boot_is_pruned_when_the_next_job_journals(self):
        """T-7793: a job killed this boot (SIGKILL, OOM) left its record, and the next reboot restarted a job that had
        ended hours before it. A live job's record stays."""
        boot = "22222222-new-boot"
        dead = subprocess.Popen(["true"])
        dead.wait()
        gone = self.old_entry("run", ("run", "--max", "1"), boot=boot, name="dead", pid=dead.pid)
        live = self.old_entry("lane", ("lane", "land"), boot=boot, name="live", pid=os.getpid())
        with recover.journal(self.p, "run", ["run"]):
            self.assertFalse(os.path.exists(gone))
            self.assertTrue(os.path.exists(live))


class BootReport(RecoverFixture):
    def test_first_empty_scan_needs_no_lane_manager(self):
        reads = []
        real = __import__

        def observe(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "sampo.lanes" or name == "sampo" and "lanes" in (fromlist or ()):
                reads.append(name)
            return real(name, globals, locals, fromlist, level)

        with mock.patch("builtins.__import__", observe):
            self.assertEqual(recover.note(self.p), "")
        self.assertEqual(recover._read_boot_file(os.path.join(self.p.dir, "recovered-boot")), recover.boot())
        self.assertEqual(reads, [])

    def test_without_open_lanes_the_scan_still_finds_jobs_and_stale_locks(self):
        self.old_entry()
        lock = os.path.join(self.repo, ".git", "index.lock")
        with open(lock, "w"):
            pass
        self.age(lock)
        briefs = [types.SimpleNamespace(meta={"lane": self.repo}, status="done"),
                  types.SimpleNamespace(meta={}, status="active")]
        with mock.patch.object(c, "load_briefs", return_value=briefs), mock.patch.object(lanes, "stopped") as stopped:
            text = recover.note(self.p)
        self.assertIn("job(s)", text)
        self.assertIn("stale lock", text)
        self.assertTrue(os.path.isfile(lock))
        stopped.assert_not_called()

    def test_open_lane_without_a_pid_and_fresh_recovery_both_reach_the_full_reader(self):
        briefs = [types.SimpleNamespace(meta={"lane": self.repo}, status="active")]
        with mock.patch.object(c, "load_briefs", return_value=briefs), \
                mock.patch.object(lanes, "stopped", return_value=[]) as stopped:
            recover.scan(self.p)
            stopped.assert_called_once_with(self.p, briefs=briefs)
            stopped.reset_mock()
            recover.dead_dirty_lanes(self.p)
            stopped.assert_called_once_with(self.p, briefs=None)

    def test_marker_still_requires_age_and_sampos_own_revert_record(self):
        marker = os.path.join(self.repo, ".git", "REVERT_HEAD")
        sha = "a" * 40
        with open(marker, "w") as f:
            f.write(sha + "\n")
        with mock.patch.object(lanes, "pm_records", return_value={sha: {}}):
            self.age(marker)
            self.assertEqual(recover.scan(self.p)["reverts"], [], "the user's revert")
            with open(lanes._pm_revert_mark(self.repo), "w") as f:
                f.write(sha + "\n")
            self.assertEqual(recover.scan(self.p)["reverts"], [self.repo])
            os.utime(marker)
            self.assertEqual(recover.scan(self.p)["reverts"], [], "a revert still in progress")

    def test_unknown_revert_marker_and_git_file_still_reach_the_ownership_check(self):
        marker = os.path.join(self.repo, ".git", "REVERT_HEAD")
        real = os.lstat

        def denied(path, *args, **kwargs):
            if path == marker:
                raise PermissionError()
            return real(path, *args, **kwargs)

        other = os.path.join(self.tmp, "other")
        os.mkdir(other)
        with open(os.path.join(other, ".git"), "w") as f:
            f.write("gitdir: " + os.path.join(self.repo, ".git") + "\n")
        with mock.patch.object(lanes, "stuck_revert", return_value="owned") as check:
            with mock.patch.object(os, "lstat", side_effect=denied):
                self.assertEqual(recover.scan(self.p)["reverts"], [self.repo])
            check.assert_called_once_with(self.p, self.repo)
            with mock.patch.object(recover, "_main_tree", return_value=other):
                self.assertEqual(recover.scan(self.p)["reverts"], [other])
            check.assert_called_with(self.p, other)
            check.reset_mock()
            self.assertEqual(recover.stuck_reverts(self.p), [self.repo])
            check.assert_called_once_with(self.p, self.repo)


class Recover(RecoverFixture):
    def test_a_controller_crash_settles_its_remote_agent_once_before_restart(self):
        from sampo import budget
        with budget.admit("builder", self.p, 0.5, cap=0.5, task="T-0001") as op:
            with budget.hold("builder", "elsewhere", 0.25, cap=0.25) as other:
                budget.begin_agent(other.operation, "elsewhere", "T-0001", "builder", None)
                budget.begin_agent(op, self.p.slug, "T-0001", "builder", None)
        self.assertFalse(budget.ledger())
        with mock.patch.object(recover, "_restart_jobs") as restart:
            restart.side_effect = lambda *_: self.assertEqual(budget.task_spend("T-0001", self.p.slug), (0.5, 1, 0))
            self.assertEqual(recover.recover(self.p)["remote_charges"], 2)
            self.assertFalse(recover.recover(self.p).get("remote_charges"))
            self.assertEqual(restart.call_count, 2)
        self.assertEqual(budget.task_spend("T-0001", "elsewhere"), (0.25, 1, 0))
        self.assertEqual(len(budget.ledger()), 2)

    def test_only_the_empty_boot_scan_marker_is_disposable(self):
        with mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as write:
            self.assertEqual(recover.note(self.p), "")
            self.assertEqual(os.path.basename(write.call_args.args[0]), "recovered-boot")
            self.assertIs(write.call_args.kwargs.get("durable", True), False)
            os.unlink(write.call_args.args[0])
            self.old_entry()
            self.assertTrue(recover.note(self.p))
            self.assertEqual(write.call_args.args[0], recover._mark(self.p))
            self.assertIs(write.call_args.kwargs.get("durable", True), True)

    def test_the_boot_report_discovers_lanes_only_once(self):
        with mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as loads:
            status = recover.scan(self.p)
        self.assertEqual(status["lanes"], [])
        loads.assert_called_once_with(self.p)

    def test_a_job_journals_itself_and_clears_on_any_exit(self):
        with recover.journal(self.p, "land", ["lane", "land"]):
            (e,) = recover.entries(self.p)
            self.assertEqual((e["argv"], e["boot"], e["cwd"]), (["lane", "land"], "22222222-new-boot", os.getcwd()))
            self.assertEqual(recover.interrupted(self.p), [], "this boot's job is running, not interrupted")
        self.assertEqual(recover.entries(self.p), [])
        with self.assertRaises(ValueError), recover.journal(self.p, "run", ["run"]):
            raise ValueError("an error exit")
        self.assertEqual(recover.entries(self.p), [])

    def test_a_job_journals_its_start_ticks_so_a_reused_pid_is_not_taken_for_it(self):
        """T-8137: a record holds the pid and the start ticks of the job that wrote it, so a pid reused within the same
        boot can be told apart from the job still running."""
        with recover.journal(self.p, "land", ["lane", "land"]):
            (e,) = recover.entries(self.p)
            self.assertEqual(e["ticks"], c.proc_ticks(os.getpid()), "the start time of the pid that wrote the record")

    def test_a_record_whose_pid_was_reused_this_boot_is_pruned_and_a_live_job_keeps_its_record(self):
        """T-8137: the pid of a dead job may now be a live process that began at another time (a reused pid). Its record
        is pruned by the ticks, not kept because the pid answers; a record whose ticks match a live process stays."""
        boot = "22222222-new-boot"
        me = os.getpid()
        ticks = c.proc_ticks(me)
        self.assertTrue(ticks, "this host reads start ticks")
        reused = self.old_entry("run", ("run", "--max", "1"), boot=boot, name="reused", pid=me)
        live = self.old_entry("lane", ("lane", "land"), boot=boot, name="live", pid=me)
        for path, t in ((reused, ticks + 1), (live, ticks)):
            with open(path, encoding="utf-8") as f:
                e = json.load(f)
            e["ticks"] = t
            with open(path, "w", encoding="utf-8") as f:
                json.dump(e, f)
        with recover.journal(self.p, "run", ["run"]):
            self.assertFalse(os.path.exists(reused), "a live pid that began at another time is a reused pid: pruned")
            self.assertTrue(os.path.exists(live), "a live job's record, its ticks matching, stays")

    def test_only_the_long_verbs_are_journaled(self):
        ns = lambda **k: type("A", (), k)  # noqa: E731
        self.assertEqual(recover._kind(ns(verb="lane", action="land")), "land")
        self.assertEqual(recover._kind(ns(verb="lane", action="land", bg=True)), None, "the detached starter returns at once")
        self.assertEqual(recover._kind(ns(verb="night", tick=True)), None)
        self.assertEqual(recover._kind(ns(verb="night")), "night")
        self.assertEqual(recover._kind(ns(verb="lane", action="list")), None)

    def test_an_older_boots_entry_is_interrupted_and_listed_once(self):
        self.old_entry(name="a")
        self.old_entry(name="b")  # the same job journaled twice
        self.assertEqual(len(recover.entries(self.p)), 2)
        self.assertEqual(len(recover.interrupted(self.p)), 1)

    def test_recover_restarts_with_the_original_arguments_and_a_second_run_changes_nothing(self):
        a = self.old_entry(argv=("lane", "land", "--first", "T-0001,T-0002"))
        started = []
        with mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            rep = recover.recover(self.p)
            self.assertEqual(started, [["lane", "land", "--first", "T-0001,T-0002"]], "a land keeps its --first ids")
            self.assertEqual(len(rep["restarted"]), 1)
            self.assertFalse(os.path.exists(a))
            rep2 = recover.recover(self.p)
        self.assertEqual(started, [["lane", "land", "--first", "T-0001,T-0002"]], "not restarted twice")
        self.assertEqual({k: v for k, v in rep2.items() if k not in ("relaunch", "loss")},
                         {"restarted": [], "left": [], "merges": [], "locks": [], "leases": 0, "snapshots": [], "reverts": [],
                          "fsync": False})

    def test_a_job_that_cannot_start_stays_listed(self):
        a = self.old_entry()
        rep = recover.recover(self.p)  # FOREMAN_NO_BACKGROUND is set: spawn says None
        self.assertTrue(rep["left"])
        self.assertTrue(os.path.exists(a))

    def test_a_half_done_merge_and_a_stale_index_lock_from_the_old_boot_are_cleared(self):
        self.conflicted_merge("foreman/T-5", clear=True)

    def test_a_persons_hand_merge_in_main_is_left_alone(self):
        git, head = self.conflicted_merge("feature-x", clear=False)
        rep = recover.recover(self.p)
        self.assertEqual(rep["merges"], [])
        self.assertTrue(any("not Sampo's" in x for x in rep["left"]), rep["left"])
        self.assertTrue(os.path.exists(head), "the merge and its resolved conflicts stay")
        self.assertEqual(recover.scan(self.p)["merges"], [], "not announced as Sampo's to abort")

    def test_abort_failure_reason(self):
        """T-14601: a merge --abort git refuses is reported with git's own first error line and whether MERGE_HEAD is
        still there. A lock from this boot is not stale, so it stays and the abort is not retried past it."""
        git, head = self.conflicted_merge("foreman/T-5", clear=False)
        lock = os.path.join(self.repo, ".git", "index.lock")
        with open(lock, "w"):
            pass  # newer than the boot: a live lock, not a stale one
        rep = recover.recover(self.p)
        self.assertEqual(rep["merges"], [])
        left = [x for x in rep["left"] if x.startswith("merge in ")]
        self.assertEqual(len(left), 1, rep["left"])
        self.assertIn("git merge --abort failed (fatal: Unable to create", left[0])
        self.assertIn("index.lock", left[0])
        self.assertIn("MERGE_HEAD still there", left[0])
        self.assertTrue(os.path.exists(lock), "a lock from this boot is not Sampo's to remove")
        self.assertTrue(os.path.exists(head), "the conflicted merge stays for a person to resolve")
        self.assertEqual(rep["locks"], [])

    def test_stale_lock_live_git_preserves_a_held_or_unreadable_index_during_boot_cleanup(self):
        lock = os.path.join(self.repo, ".git", "index.lock")
        for holders in ([1234], None):
            with self.subTest(holders=holders), mock.patch("sampo.lanes.git_pids", return_value=holders) as probe:
                with open(lock, "w"):
                    pass
                self.age(lock)
                rep = recover.recover(self.p)
                self.assertIn(self.repo, probe.call_args.args[0])
                self.assertTrue(os.path.exists(lock))
                self.assertNotIn(lock, rep["locks"])
                self.assertTrue(any(lock in line for line in rep["left"]))

    def test_stale_lock_live_git_blocks_the_abort_retry_when_the_old_lock_is_still_open(self):
        self.conflicted_merge("foreman/T-5", clear=False)
        lock = os.path.join(self.repo, ".git", "index.lock")
        with open(lock, "w") as fh, mock.patch("sampo.lanes.git_pids", return_value=[]), \
                mock.patch.object(recover, "_git", wraps=recover._git) as run:
            self.age(lock)
            rep = recover.recover(self.p)
            self.assertTrue(os.path.samestat(os.fstat(fh.fileno()), os.stat(lock)))
            self.assertEqual(rep["locks"], [])
            self.assertTrue(any(lock in line for line in rep["left"]))
            self.assertEqual(sum(call.args[1:3] == ("merge", "--abort") for call in run.call_args_list), 1)

    def test_stale_lock_live_git_rechecks_the_inode_even_when_the_timestamp_is_the_same(self):
        lock = os.path.join(self.repo, ".git", "index.lock")
        with open(lock, "w"):
            pass
        self.age(lock)

        def replace(path, st, procs):
            with open(lock + ".new", "w") as f:
                f.write("replacement")
            os.utime(lock + ".new", ns=(st.st_atime_ns, st.st_mtime_ns))
            os.replace(lock + ".new", lock)
            return False

        with mock.patch("sampo.lanes.git_pids", return_value=[]), mock.patch.object(recover, "_index_open", replace):
            rep = recover.recover(self.p)
        self.assertEqual(rep["locks"], [])
        self.assertTrue(any("changed" in line and lock in line for line in rep["left"]))
        with open(lock) as f:
            self.assertEqual(f.read(), "replacement")

    def test_stale_lock_live_git_checks_only_candidate_fds_and_keeps_unknowns(self):
        from sampo import lanes
        lock = os.path.join(self.repo, ".git", "index.lock")
        with open(lock, "w"):
            pass
        st = os.stat(lock)
        tree = os.path.join(self.tmp, "proc")
        os.makedirs(os.path.join(tree, "self"))
        os.makedirs(os.path.join(tree, "99999999", "fd"))
        os.link(lock, os.path.join(tree, "99999999", "fd", "23"))
        with mock.patch.object(lanes, "PROC", tree):
            self.assertFalse(recover._index_open(lock, st, []))
            self.assertTrue(recover._index_open(lock, st, [(99999999, "/", "git")]))
            with mock.patch.object(os, "scandir", side_effect=PermissionError):
                self.assertIsNone(recover._index_open(lock, st, [(99999999, "/", "git")]))

    def test_abort_retries_after_stale_lock(self):
        """T-14601: a stale index.lock makes the first merge --abort fail; the lock is cleared and the abort retried
        once, so the merge is aborted and nothing is reported as left."""
        git, head = self.conflicted_merge("foreman/T-5", clear=False)
        lock = os.path.join(self.repo, ".git", "index.lock")
        with open(lock, "w"):
            pass
        self.age(lock)  # from the old boot
        seen, real = [], recover._git

        def spy(tree, *args):  # what each abort saw: the lock present or not
            if args[:2] == ("merge", "--abort"):
                seen.append(os.path.exists(lock))
            return real(tree, *args)

        with mock.patch.object(recover, "_git", side_effect=spy):
            rep = recover.recover(self.p)
        self.assertEqual(seen, [True, False], "the first abort fails on the lock; the retry runs after it is cleared")
        self.assertEqual(len(rep["merges"]), 1, rep["left"])
        self.assertEqual(rep["locks"], [lock])
        self.assertFalse(os.path.exists(lock) or os.path.exists(head))
        self.assertFalse([x for x in rep["left"] if x.startswith("merge in ")], rep["left"])
        self.assertEqual(git("status", "--porcelain").stdout.strip(), "")

    def test_gitdir_missing_is_unreadable_once_and_never_a_merge_or_lock(self):
        lane = os.path.join(self.tmp, "lost")
        os.mkdir(lane)
        with open(os.path.join(lane, ".git"), "w") as f:
            f.write("gitdir: /no-such-sampo-test-gitdir\n")
        self.age(lane)
        brief = types.SimpleNamespace(meta={"lane": lane}, status="active")
        with mock.patch.object(recover, "_trees", return_value=recover._trees(self.p, [brief, brief])), \
                mock.patch.object(recover, "_git", wraps=recover._git) as git:
            status = recover.scan(self.p)
            self.assertEqual((status["merges"], status["locks"]), ([], []))
            self.assertEqual(status["unreadable"], [lane])
            report = recover.recover(self.p)
        self.assertEqual((report["merges"], report["locks"]), ([], []))
        self.assertEqual(len([m for m in report["left"] if lane in m and "unreadable" in m]), 1)
        self.assertFalse(any("--abort" in call.args for call in git.call_args_list))
        self.assertTrue(os.path.exists(os.path.join(lane, ".git")))

    def test_gitdir_missing_cannot_inherit_the_parent_checkout_markers(self):
        lane = os.path.join(self.repo, "nested")
        os.mkdir(lane)
        head = os.path.join(self.repo, ".git", "MERGE_HEAD")
        with open(head, "w") as f:
            f.write("a" * 40 + "\n")
        self.age(head)
        with mock.patch.object(recover, "_trees", return_value=[lane]):
            self.assertEqual(recover.stale_git(self.p), ([], []))
        self.assertTrue(os.path.isfile(head))

    def test_merge_head_state_says_whether_the_merge_is_still_there_or_git_cannot_read_the_tree(self):
        """T-14601: the MERGE_HEAD part of an abort report: still there, gone, or unknown when the worktree's gitdir is
        missing (the shape of two of the six lanes left by hand)."""
        git, head = self.conflicted_merge("foreman/T-5", clear=False)
        self.assertEqual(recover._merge_head_state(self.repo), "MERGE_HEAD still there")
        git("merge", "--abort")
        self.assertEqual(recover._merge_head_state(self.repo), "MERGE_HEAD gone")
        lane = os.path.join(self.tmp, "lane")
        os.makedirs(lane)
        with open(os.path.join(lane, ".git"), "w") as f:
            f.write(f"gitdir: {os.path.join(self.tmp, 'no-such-gitdir')}\n")
        state = recover._merge_head_state(lane)
        self.assertTrue(state.startswith("MERGE_HEAD unknown: git cannot read this worktree ("), state)

    def conflicted_merge(self, side, clear):
        git = lambda *a, cwd=self.repo: subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True)  # noqa: E731
        git("checkout", "-q", "-b", side)
        with open(os.path.join(self.repo, "f.txt"), "w") as f:
            f.write("side\n")
        git("add", "f.txt")
        git("commit", "-qm", "side")
        git("checkout", "-q", "-")
        with open(os.path.join(self.repo, "f.txt"), "w") as f:
            f.write("main\n")
        git("add", "f.txt")
        git("commit", "-qm", "main")
        self.assertNotEqual(git("merge", side).returncode, 0, "a conflict leaves MERGE_HEAD")
        head = os.path.join(self.repo, ".git", "MERGE_HEAD")
        lock = os.path.join(self.repo, ".git", "index.lock")
        if not clear:
            self.age(head)
            return git, head
        with open(lock, "w"):
            pass
        self.assertEqual(recover.stale_git(self.p), ([], []), "this boot's merge and lock are not stale")
        self.age(head)
        self.age(lock)
        rep = recover.recover(self.p)
        self.assertEqual((len(rep["merges"]), len(rep["locks"])), (1, 1))
        self.assertFalse(os.path.exists(head) or os.path.exists(lock))
        self.assertEqual(git("status", "--porcelain").stdout.strip(), "")
        self.assertEqual(recover.recover(self.p)["merges"], [], "idempotent")

    def test_leases_of_the_old_boot_are_dropped_and_this_boots_kept(self):
        with c.lock(bus._dir()):
            bus._write_leases({
                "old": {"session": "s", "task": None, "project": self.p.slug, "file": "a", "symbol": "*",
                        "until": time.time() + 600, "boot": OLD},
                "unstamped": {"session": "s", "task": None, "project": self.p.slug, "file": "b", "symbol": "*",
                              "until": time.time() + 60},  # renewed ~19 min ago: before this boot (100 s ago)? no: after
                "new": {"session": "s", "task": None, "project": self.p.slug, "file": "c", "symbol": "*",
                        "until": time.time() + 600, "boot": "22222222-new-boot"}})
        rep = recover.recover(self.p)
        self.assertGreaterEqual(rep["leases"], 1)
        left = bus._leases()
        self.assertIn("new", left)
        self.assertNotIn("old", left)

    def test_a_dead_builders_dirty_lane_is_snapshotted_without_a_commit(self):
        wt = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/T-9", wt], check=True)
        tid = self.fm("task", "new", "x", "--type", "FIX", "--tier", "S", "--step", "s", "--json").stdout
        tid = json.JSONDecoder().raw_decode(tid)[0]["id"]
        b = c.find_brief(self.p, tid)
        b.meta["builder_proc"] = f"{bus.host_id()}|999999999|1"
        b.meta["lane"] = wt
        c.save_brief(self.p, b)
        with open(os.path.join(wt, "wip.py"), "w") as f:
            f.write("x = 1\n")
        git = lambda *a: subprocess.run(["git", "-C", wt, *a], capture_output=True, text=True).stdout  # noqa: E731
        head = git("rev-parse", "HEAD")
        rep = recover.recover(self.p)
        self.assertEqual(rep["snapshots"], [tid])
        self.assertIn(tid, rep["relaunch"])
        self.assertEqual(git("rev-parse", "HEAD"), head, "the lane's branch does not move")
        self.assertEqual(len(git("for-each-ref", c.SNAPSHOTS).split("\n")) - 1, 1, "one snapshot ref")
        self.assertTrue(os.path.exists(os.path.join(wt, "wip.py")), "the files stay for the relaunch")
        self.assertNotIn(tid, lanes.awaiting_merge(self.p, c.load_briefs(self.p), quiet_min=0))
        self.assertEqual(recover.recover(self.p)["snapshots"], [], "the same tree is not snapshotted twice")

    def test_the_first_session_of_a_new_boot_says_what_the_reboot_interrupted_and_next_leads_with_it(self):
        self.old_entry()
        text = recover.note(self.p)
        self.assertIn("sampo recover", text)
        self.assertIn("1 job(s) (land)", text)
        self.assertEqual(text.count("land"), 1, "a job is listed once")
        self.assertEqual(recover.note(self.p), text, "said again until it runs")
        self.assertTrue(recover.next_lead(self.p).startswith("The machine restarted"))
        out = hooks.session_start({"session_id": "s3928", "cwd": self.repo, "source": "startup"})
        self.assertIn("sampo recover", json.dumps(out))
        self.assertIn("sampo recover", c.next_for(self.p)[2])
        with mock.patch.object(recover, "spawn", lambda p, e: 1):
            recover.recover(self.p)
        self.assertEqual((recover.note(self.p), recover.next_lead(self.p)), ("", ""), "recovered: quiet")

    def test_a_boot_that_interrupted_nothing_scans_once_and_stays_quiet(self):
        self.assertEqual((recover.note(self.p), recover.next_lead(self.p)), ("", ""))
        self.old_entry()  # journaled later in the same boot by an old run? not a reboot's doing: not scanned again
        self.assertEqual(recover.note(self.p), "")

    def test_a_repo_with_a_lost_object_holds_every_restart(self):
        # T-4074: the 2026-11-09 reboot left 11 loose objects empty, the build branch's tip among them, and recover
        # restarted the land on it
        a = self.old_entry()
        with open(os.path.join(self.repo, "lost.txt"), "w") as f:
            f.write("lost\n")
        subprocess.run(["git", "-C", self.repo, "add", "lost.txt"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "lost"], check=True)
        sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        obj = os.path.join(self.repo, ".git", "objects", sha[:2], sha[2:])
        os.chmod(obj, 0o644)
        open(obj, "w").close()  # as the crash left it: an empty file
        started = []
        with mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            rep = recover.recover(self.p)
        self.assertEqual(started, [], "nothing restarted on a broken repo")
        self.assertTrue(os.path.exists(a), "the job stays listed for the run after the repair")
        self.assertTrue(any("git fsck" in x and sha[:7] in x for x in rep["left"]), rep["left"])

    def _stale_commit_graph(self, reach):
        """T-14592: a commit the commit-graph lists whose object is gone (the 2026-12-16 reboot left five). reach: a branch
        names it; else no ref, reflog or index does (commit-tree writes no reflog entry)."""
        def git(*args, **kw):
            return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                                  capture_output=True, text=True, check=True, **kw)
        head = git("rev-parse", "HEAD").stdout.strip()
        tree = git("rev-parse", "HEAD^{tree}").stdout.strip()
        lost = git("commit-tree", tree, "-p", head, "-m", "lost").stdout.strip()
        if reach:
            git("update-ref", "refs/heads/lost", lost)
        git("commit-graph", "write", "--stdin-commits", "--no-progress", input=lost + "\n")
        obj = os.path.join(self.repo, ".git", "objects", lost[:2], lost[2:])
        os.chmod(obj, 0o644)
        os.remove(obj)  # as the crash left it: the graph names the commit, the object file is gone

    def test_a_stale_commit_graph_that_no_ref_reaches_does_not_hold_restarts(self):
        # T-14592: fsck fails on the stale graph alone; the lost commit is no ref's, so the lanes restart as before
        a = self.old_entry()
        self._stale_commit_graph(reach=False)
        fsck = subprocess.run(["git", "-C", self.repo, "fsck", "--connectivity-only", "--no-dangling", "--no-progress"],
                              capture_output=True, text=True)
        self.assertNotEqual(fsck.returncode, 0, "the fixture must reproduce fsck's complaint: " + fsck.stderr)
        started = []
        with mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            rep = recover.recover(self.p)
        self.assertFalse(rep.get("damaged"), rep["left"])
        self.assertEqual(started, [["lane", "land", "--first", "T-0001"]], rep["left"])
        self.assertFalse(os.path.exists(a), "a restarted job's old entry is removed")

    def test_a_stale_commit_graph_naming_a_branch_tip_still_holds_every_restart(self):
        # the failure case: a branch reaches the lost commit, so restarting on it is the T-4074 hazard and stays held
        a = self.old_entry()
        self._stale_commit_graph(reach=True)
        started = []
        with mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            rep = recover.recover(self.p)
        self.assertEqual(started, [], "nothing restarted on a repo a ref reaches broken")
        self.assertTrue(rep.get("damaged"), rep["left"])
        self.assertIn("a ref reaches", rep["left"][0], "the hold says which object a ref reaches")
        self.assertTrue(os.path.exists(a), "the job stays listed for the run after the repair")

    def test_a_stale_commit_graph_the_walk_cannot_check_holds_and_says_why(self):
        # the failure case: when git can't say what a ref reaches, the repo is held, and the report says why
        a = self.old_entry()
        self._stale_commit_graph(reach=False)
        started = []
        with mock.patch.object(recover, "_ref_missing", lambda root: (None, "exit 128: boom")), \
                mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            rep = recover.recover(self.p)
        self.assertEqual(started, [], "an unknown answer holds the restart")
        self.assertIn("could not say which a ref reaches (exit 128: boom)", rep["left"][0], rep["left"])
        self.assertTrue(os.path.exists(a), "the job stays listed for the run after the repair")

    def test_a_lost_commit_a_linked_worktree_has_checked_out_holds_every_restart(self):
        # the failure case the review named: --all covers refs, not a linked worktree's detached HEAD, which a job's
        # cwd can stand on; the walk has to start from each worktree's HEAD too
        a = self.old_entry()
        git = lambda *args: subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *args],  # noqa: E731
                                           capture_output=True, text=True, check=True)
        head = git("rev-parse", "HEAD").stdout.strip()
        lost = git("commit-tree", git("rev-parse", "HEAD^{tree}").stdout.strip(), "-p", head, "-m", "lost").stdout.strip()
        git("worktree", "add", "--detach", os.path.join(self.tmp, "wt"), lost)
        subprocess.run(["git", "-C", self.repo, "commit-graph", "write", "--stdin-commits", "--no-progress"],
                       input=lost + "\n", text=True, check=True, capture_output=True)
        obj = os.path.join(self.repo, ".git", "objects", lost[:2], lost[2:])
        os.chmod(obj, 0o644)
        os.remove(obj)
        started = []
        with mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            rep = recover.recover(self.p)
        self.assertEqual(started, [], "nothing restarted while a worktree stands on a lost commit")
        self.assertTrue(rep.get("damaged"), rep["left"])
        self.assertTrue(os.path.exists(a), "the job stays listed for the run after the repair")

    def test_a_lost_blob_that_a_ref_reaches_holds_every_restart(self):
        # the T-4074 class again, one level down: a blob (not a commit) a branch's tree names is gone, so the walk marks it
        a = self.old_entry()
        with open(os.path.join(self.repo, "blob.txt"), "w") as f:
            f.write("blob\n")
        subprocess.run(["git", "-C", self.repo, "add", "blob.txt"], check=True)
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "blob"], check=True)
        blob = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD:blob.txt"], capture_output=True, text=True).stdout.strip()
        obj = os.path.join(self.repo, ".git", "objects", blob[:2], blob[2:])
        os.chmod(obj, 0o644)
        os.remove(obj)
        started = []
        with mock.patch.object(recover, "spawn", lambda p, e: started.append(e["argv"]) or 4242):
            rep = recover.recover(self.p)
        self.assertEqual(started, [], "nothing restarted on a repo whose branch reaches a lost blob")
        self.assertTrue(rep.get("damaged"), rep["left"])
        self.assertTrue(os.path.exists(a), "the job stays listed for the run after the repair")

    def test_recover_sets_core_fsync_on_sampos_own_repo(self):
        # T-4074: T-3727's core.fsync reached only installs that ran sampo setup again
        subprocess.run(["git", "init", "-q", self.home], check=True)
        rep = recover.recover(self.p)
        got = subprocess.run(["git", "-C", self.home, "config", "--local", "core.fsync"], capture_output=True, text=True)
        self.assertEqual(got.stdout.strip(), "objects,reference,index")
        self.assertTrue(rep["fsync"])
        self.assertFalse(recover.recover(self.p)["fsync"], "set once")

    def test_the_verb_runs_and_reports(self):
        self.assertIn("Nothing to recover", self.fm("recover").stdout)
        self.old_entry()  # an older boot than the machine's real one, too
        self.assertIn("left:", self.fm("recover").stdout)  # FOREMAN_NO_BACKGROUND: it can't restart, and says so


class RecoverDryPure(ForemanTestCase):
    git, stopped_builder = test_lanes.Lanes.git, test_lanes.Lanes.stopped_builder

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid, self.path = self.stopped_builder()

    def test_preview_preserves_the_lane_task_and_builder_brief_even_at_the_cap(self):
        from pathlib import Path
        brief = Path(self.p.dir, "audits", self.tid + ".builder.md")
        brief.parent.mkdir(exist_ok=True)
        brief.write_bytes(b"previous builder")
        root = Path(self.path)

        def snapshot():
            return (dict(c.find_brief(self.p, self.tid).meta), brief.read_bytes(), brief.stat().st_mtime_ns,
                    (root / "wip.py").read_bytes(), self.git("rev-parse", "foreman/" + self.tid),
                    list(c.ledger_events(self.p, ["lane_recover", "lane_builder", "task_block"])))

        for n in (0, lanes.RECOVERIES_MAX):
            b = c.find_brief(self.p, self.tid)
            b.meta["recoveries"] = ["uncommitted@" + c.now()] * n
            c.save_brief(self.p, b)
            before = snapshot()
            data = json.loads(self.fm("lane", "recover", self.tid, "--dry", "--json").stdout)
            self.assertTrue(data["dry"])
            self.assertIn("would", data["plan"])
            self.assertEqual(snapshot(), before)
        self.assertNotEqual(self.fm("lane", "recover", "--all", "--dry", check=False).returncode, 0)
        self.assertEqual(snapshot(), before)

    def test_rebrief_does_not_assign_the_calling_session_to_the_new_builder(self):
        args = argparse.Namespace(action="recover", agent_stopped=False, force=None, json=True, model=None, why=None)
        with mock.patch.object(bus, "claude_proc", return_value="fake|9876|1"), mock.patch.object(cli, "out"):
            lanes.recover(self.p, c.find_brief(self.p, self.tid), self.repo, args)
        fresh = c.find_brief(self.p, self.tid)
        self.assertIn("builder", fresh.meta)
        self.assertNotIn("builder_proc", fresh.meta)


class ParkedReturned(ForemanTestCase):
    """T-5765: a lane the land parked for a merge conflict whose builder already returned is recoverable at once: its
    builder_proc is the launching session, which stays alive, so "alive" is no sign of a builder at work."""
    git, stopped_builder = test_lanes.Lanes.git, test_lanes.Lanes.stopped_builder
    mark, live_proc = test_lanes.LaneRecovery.mark, test_lanes.LaneRecovery.live_proc

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.env = {"FM_STALL_CACHE_S": "0"}

    def parked(self, kind="conflict", returned=0, launch=-3600, **meta):
        """A `kind`-parked lane on a live launcher (this test's process). `returned`: seconds from now its builder's stop
        was stamped, None for no return; `launch`: seconds from now its builder was launched (before the return)."""
        tid, path = self.stopped_builder(proc=self.live_proc(), wip=f"{kind}.py")
        stamps = {"builder": c.iso(time.time() + launch)}
        if returned is not None:
            stamps["builder_returned"] = c.iso(time.time() + returned)
        self.mark(tid, kind, arg="x.py", **stamps, **meta)
        return tid, path

    def recover(self, tid, *extra):
        return self.fm("lane", "recover", tid, *extra, check=False, env=self.env)

    def test_parked_returned_conflict_is_recoverable_at_once_and_the_builder_merges_and_resolves_it(self):
        tid, path = self.parked()
        r = self.recover(tid, "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("lane", c.find_brief(c.find_project(self.repo), tid).meta, "the lane was taken back")
        self.assertTrue(os.path.isdir(path), "T-13921: its folder stays")
        with open(json.loads(r.stdout)["path"], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("git merge", text, "the builder merges main in itself and resolves the clash")
        self.assertNotIn("resolver", text, "a conflicted lane is removed by resume: the resolver agent doesn't expect that")

    def committed(self, **kw):
        """A returned conflict park as the land leaves it: the work committed, the park naming that tip."""
        tid, path = self.parked(**kw)
        self.git("add", "-A", cwd=path)
        self.git("commit", "-qm", "built", cwd=path)
        tip = self.git("rev-parse", "HEAD", cwd=path).strip()
        self.mark(tid, None, lane_stop_tip=tip)
        return tid, path

    def test_parked_returned_at_its_tip_ignores_a_file_time_moved_by_the_return_checkout(self):
        # review 1: the return-time checkout touches files after builder_returned; HEAD is still the park's tip
        tid, path = self.committed()
        later = time.time() + 30
        os.utime(os.path.join(path, "conflict.py"), (later, later))
        r = self.recover(tid)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("lane", c.find_brief(c.find_project(self.repo), tid).meta)

    def test_parked_returned_at_its_tip_with_a_file_changed_since_is_refused_and_says_what_changed(self):
        tid, path = self.committed()
        with open(os.path.join(path, "conflict.py"), "w") as f:
            f.write("x = 2\n")
        later = time.time() + 30
        os.utime(os.path.join(path, "conflict.py"), (later, later))
        r = self.recover(tid)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("builder returned, but the lane changed since", out)
        self.assertNotIn("process is alive", out)
        self.assertTrue(os.path.isdir(path))

    def test_parked_returned_is_asked_once_a_minute_by_the_stop_hook_path(self):
        from sampo import lanes as slanes
        tid, path = self.parked()
        p = c.find_project(self.repo)
        calls = []
        real = slanes._returned_park_now
        slanes._returned_park_now = lambda *a, **k: (calls.append(1), real(*a, **k))[1]
        self.addCleanup(setattr, slanes, "_returned_park_now", real)
        old = os.environ.pop("FM_STALL_CACHE_S", None)
        if old is not None:
            self.addCleanup(os.environ.__setitem__, "FM_STALL_CACHE_S", old)
        self.assertEqual(slanes.stop_causes(p)[tid][0], "merge_conflict")
        self.assertEqual(slanes.stop_causes(p)[tid][0], "merge_conflict")
        self.assertEqual(len(calls), 1, "the second Stop is answered from the 60 s cache")
        slanes.stop_causes(p, fresh=True)
        self.assertEqual(len(calls), 2, "fresh re-reads")

    def test_parked_returned_then_resumed_builder_is_still_refused(self):
        tid, path = self.parked()
        later = time.time() + 30  # the returned builder was resumed (SendMessage) and wrote since
        os.utime(os.path.join(path, "conflict.py"), (later, later))
        self.assertNotEqual(self.recover(tid).returncode, 0)
        self.assertTrue(os.path.isdir(path), "a resumed builder at work keeps its lane")

    def test_parked_returned_before_a_fresh_launch_is_no_return(self):
        tid, path = self.parked(launch=60)  # relaunched after the return mark: the old mark is not its own
        self.assertNotEqual(self.recover(tid).returncode, 0)
        self.assertTrue(os.path.isdir(path))

    def test_parked_returned_refusal_still_holds_for_a_builder_that_never_returned(self):
        for kind in ("conflict", "refused"):  # T-5850: a red merge's return is a stop at once too, so no return is the case
            tid, path = self.parked(kind, None)
            self.assertNotEqual(self.recover(tid).returncode, 0, kind)
            self.assertTrue(os.path.isdir(path), kind)

    def test_parked_returned_fails_closed_when_git_times_out(self):
        # review: a timed-out git is returncode 124 with empty stdout: not a clean tree, not a quiet lane
        import types
        from sampo import lanes as slanes
        tid, path = self.committed()
        b = c.find_brief(c.find_project(self.repo), tid)
        real = functools.partial(slanes._git, timeout=10)

        def stub(failing):
            def git(cwd, *args):
                if args[0] in failing:
                    return types.SimpleNamespace(returncode=124, stdout="", stderr="timeout")
                return real(cwd, *args)
            return git
        self.assertTrue(slanes._returned_park_now(b, stub(())), "control: the committed park at its tip is quiet")
        for failing in (("status",), ("rev-parse",)):
            self.assertFalse(slanes._returned_park_now(b, stub(failing)), failing)
        b.meta.pop("lane_stop_tip")  # no tip: the file-time rule, whose reads also fail closed
        for failing in (("status",), ("log",)):  # T-5789: _newest reads git status, not ls-files
            self.assertFalse(slanes._returned_park_now(b, stub(failing)), failing)
        self.assertEqual(slanes._newest(path, stub(("status",))), float("inf"))

    def at_returned_tip(self):
        """T-7510: a lane whose builder returned 10 min ago and whose tip was made after it (T-6158's trailers' amend),
        with returned_tip pointed at that tip (_restamp_return) and no park tip."""
        tid, path = self.parked(returned=-600)
        self.git("add", "-A", cwd=path)
        self.git("commit", "-qm", "built", cwd=path)
        self.mark(tid, None, returned_tip=self.git("rev-parse", "HEAD", cwd=path).strip())
        return c.find_brief(c.find_project(self.repo), tid), path

    def quiet(self, b):
        git = functools.partial(lanes._git, timeout=10)
        return lanes._returned_quiet(b, git), lanes._returned_park_now(b, git)

    def test_ReturnedTip_a_lane_at_its_returned_tip_committed_after_the_return_is_quiet(self):
        b, path = self.at_returned_tip()
        self.assertEqual(self.quiet(b), (True, True))
        b.meta.pop("returned_tip")
        self.assertEqual(self.quiet(b), (False, False), "control: by time alone the amended tip postdates the return")

    def test_ReturnedTip_an_edit_or_a_later_commit_is_still_work(self):
        b, path = self.at_returned_tip()
        with open(os.path.join(path, "conflict.py"), "w") as f:
            f.write("x = 3\n")
        self.assertEqual(self.quiet(b), (False, False), "an uncommitted edit at the returned tip")
        self.git("commit", "-qam", "more", cwd=path)
        self.assertEqual(self.quiet(b), (False, False), "a commit past the returned tip")

    def test_launcher_alive_is_not_a_live_builder_once_the_conflict_park_has_its_return(self):
        tid, path = self.parked()
        r = self.recover(tid)
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertNotIn("process is alive", out)
        self.assertNotIn("left alone", out)
        self.assertNotIn("lane", c.find_brief(c.find_project(self.repo), tid).meta, "recovered: the lane is taken back")

    def test_launcher_alive_without_a_return_still_says_the_builder_may_be_working(self):
        tid, path = self.parked(returned=None)
        r = self.recover(tid)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("process is alive", r.stdout + r.stderr)


class RemoveTakesTheLockFirst(ForemanTestCase):
    """T-6387 review: a busy project lock refuses remove() before the lane's worktree goes, never after."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.lane = os.path.join(self.tmp, "lane")
        os.makedirs(self.lane)

    def test_a_busy_lock_refuses_the_removal_before_git_removes_the_worktree(self):
        import fcntl
        held = os.open(os.path.join(self.p.dir, ".lock"), os.O_CREAT | os.O_RDWR, 0o600)
        self.addCleanup(os.close, held)
        fcntl.flock(held, fcntl.LOCK_EX)  # another session holds the project lock
        git = []

        def fake_git(path, *args, **kw):
            git.append(args)
            return subprocess.CompletedProcess(args, 0, "", "")

        b = types.SimpleNamespace(id="T-9", status="doing", meta={"lane": self.lane})
        with mock.patch.object(lanes, "_git", fake_git), mock.patch.object(lanes, "cut_off", lambda *a: False):
            with self.assertRaises(c.LockTimeout):
                lanes.remove(self.p, b, self.repo)
        self.assertFalse([a for a in git if a[:2] == ("worktree", "remove")], "no worktree is removed under a busy lock")
        self.assertTrue(os.path.isdir(self.lane), "the lane folder is still there")


class RecoverApplyFixture(ForemanTestCase):
    """The stubs and helpers the recover-apply classes share (no tests here). T-6387: sampo recover finishes every lane itself, with no lead. A merged lane is removed; a lane that ended with
    a commit and no report is handed to the lane pilot; a returned lane awaiting review starts one detached sweep; each
    stopped builder is relaunched headless. Paused, or under the load gate, nothing launches and one line says why; a
    second run does nothing. The launches, the sweep and the session calls are stubbed: no process starts here, except
    the one test that runs the real headless launcher with Popen stubbed, so its claude -p argv and cwd are checked here."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.off = False
        self.strain = None
        self.in_lane = False
        self.real_spawn = lanes._headless_spawn  # T-6387 review: one test runs the real launcher through apply()
        self.sweep_result = True
        self.awaiting = [("T-4", "tip")]
        self.gone, self.removed, self.recovered, self.spawned, self.sweeps = set(), [], [], [], []
        self.briefs = {
            "T-1": self.brief("T-1", lane_stop=f"merged {c.iso(time.time())}"),
            "T-2": self.brief("T-2"),
            "T-3": self.brief("T-3"),
            "T-4": self.brief("T-4"),
        }
        self.causes = {"T-2": ("no_report", ""), "T-3": ("uncommitted", "")}
        stubs = (
            (lanes, "stop_causes", lambda p, briefs=None, fresh=False: dict(self.causes)),
            (c, "load_briefs", lambda p: [b for t, b in self.briefs.items() if t not in self.gone]),
            (c, "caller_is_lane", lambda: self.in_lane),
            (lanes, "remove", self.remove_lane),
            (lanes, "landed", lambda main, b, unknown=False: True),  # T-8355: the fake lane has no branch; its stamp is a landed merge
            (lanes, "recover", self.recover_lane),
            (lanes, "_headless_spawn", self.spawn),
            (cli, "mutate", self.mutate),
            (train, "_start_pilot_sweep", self.sweep),
            (lanepilot, "_awaiting", lambda p, main: list(self.awaiting)),
            (pilotsig, "_off", lambda p: self.off),
            (c, "host_strain", lambda **k: self.strain),
        )
        for mod, name, fn in stubs:
            patch = mock.patch.object(mod, name, fn)
            patch.start()
            self.addCleanup(patch.stop)

    def brief(self, tid, **meta):
        # T-11851: a relaunch makes the lane again through _new_lane, which logs its path on the task (append_log)
        return types.SimpleNamespace(id=tid, status="planned", tier="sonnet",  # as recover() leaves it for the relaunch
                                     meta={"builder": "builder-x", "lane": self.repo, **meta},
                                     append_log=lambda text: None)

    def remove_lane(self, p, b, main, **kw):
        self.removed.append(b.id)
        self.gone.add(b.id)

    def recover_lane(self, p, b, main, args):
        self.recovered.append(b.id)
        print(json.dumps({"id": b.id, "path": f"/audits/{b.id}.builder.md", "agent": "Agent"}))

    def spawn(self, p, b, path, brief):
        self.spawned.append(b.id)
        return 4242

    def mutate(self, p, tid, fn, event, data=None):
        brief = self.briefs[tid]
        return brief, fn(brief)

    def sweep(self, p):
        self.sweeps.append(1)
        return self.sweep_result

    def apply(self):
        return lanes.recover_apply(self.p, self.repo)


class RecoverApplies(RecoverApplyFixture):
    """T-6387: the recover-apply run's tests (see RecoverApplyFixture for the stubs)."""

    def test_one_run_removes_the_merged_lane_hands_the_committed_one_to_the_pilot_and_relaunches_the_stopped_one(self):
        acts = self.apply()
        self.assertEqual(self.removed, ["T-1"], "a merged lane is removed")
        self.assertIn("builder_returned", self.briefs["T-2"].meta, "a commit with no report goes to the lane pilot")
        self.assertEqual(self.recovered, ["T-3"], "only a stopped builder is recovered")
        self.assertEqual(self.spawned, ["T-3"], "one headless launch")
        self.assertEqual(self.sweeps, [1], "one detached sweep for the hand-off and the returned lane together")
        self.assertEqual(sorted(t for t, _ in acts), ["T-1", "T-2", "T-3", "T-4"], "one line per lane")

    def test_a_run_stopped_on_its_turn_limit_is_relaunched_and_named(self):  # T-8697 review: no run stop is dropped
        self.causes = {"T-3": ("turn_limit", "")}
        acts = dict(self.apply())
        self.assertEqual(self.spawned, ["T-3"], "a turn-limit stop with work left gets its builder again")
        self.assertIn("turn limit", acts["T-3"], "the line names the run's own stop")

    def test_a_second_run_does_nothing(self):
        self.apply()
        self.causes = {"T-2": ("no_report", "")}  # T-3 runs headless now, so it is not stopped
        # the returned lane T-4 is still awaiting review: the first run's sweep stamped its tip, so no second sweep
        before = (list(self.removed), list(self.recovered), list(self.spawned), list(self.sweeps))
        acts = self.apply()  # T-6387 review: the report still lists each lane once, and says it left T-2 alone
        self.assertEqual([t for t, _ in acts], ["T-2"], "one line for the lane the pilot already has")
        self.assertTrue(acts[0][1].startswith("left:"), "a second run changes nothing")
        self.assertEqual(before, (list(self.removed), list(self.recovered), list(self.spawned), list(self.sweeps)))

    def test_a_guard_refused_lane_gets_one_line_naming_the_grant_and_no_launch(self):  # T-6387 review
        self.briefs["T-5"] = self.brief("T-5")
        self.causes = {"T-5": ("guard_refused", "core")}
        acts = dict(self.apply())
        self.assertIn("T-5", acts, "a guard-refused lane is listed")
        self.assertIn("refused by a guard", acts["T-5"])
        self.assertIn("fm ask T-5 core", acts["T-5"], "the report names the grant the user gives")
        self.assertEqual(self.recovered, [], "no launch for a guard-refused lane")
        self.assertEqual(self.spawned, [], "no headless launch for a guard-refused lane")

    def test_a_second_run_with_a_refused_removal_starts_no_second_sweep(self):
        def refuse(p, b, main, **kw):
            raise c.PolicyError("the lane has uncommitted work")

        with mock.patch.object(lanes, "remove", refuse):
            first = dict(self.apply())
            self.assertIn("left:", first["T-1"], "a refused removal is one line, not an abort")
            self.causes = {"T-2": ("no_report", "")}
            acts = dict(self.apply())
        self.assertEqual(self.sweeps, [1], "one sweep across both runs")
        self.assertNotIn("T-4", acts, "the already swept lane is not claimed again")
        self.assertEqual(self.recovered, ["T-3"], "no second launch")

    def test_inside_a_lane_nothing_runs(self):
        self.in_lane = True
        self.assertEqual(self.apply(), [], "a builder's own recover (-p SLUG too) launches and removes nothing")
        self.assertEqual((self.removed, self.recovered, self.spawned, self.sweeps), ([], [], [], []))

    def test_the_relaunch_apply_starts_is_claude_p_as_the_builder_agent_in_its_lane(self):
        # T-6387 review: the real launcher runs under apply(), so a change to the claude -p argv or cwd fails this class
        calls = []
        real_popen = subprocess.Popen

        def fake_popen(argv, **kw):
            if "--agent" not in argv:  # the session env's own git probe runs for real
                return real_popen(argv, **kw)
            calls.append((argv, kw))
            return mock.Mock(pid=4242)

        # T-7875: the headless run reads the lane's copy of the state folder's brief, so that file must be real
        os.makedirs(os.path.join(self.p.dir, "audits"), exist_ok=True)
        with open(os.path.join(self.p.dir, "audits", "T-3.builder.md"), "w", encoding="utf-8") as f:
            f.write("# brief T-3\n")
        with mock.patch.object(lanes, "_headless_spawn", self.real_spawn), \
                mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane, tid=None, denies=None: "dontAsk"), \
                mock.patch.object(pilotsig, "_guard_denies", lambda lane, plugin, agent, drive_task=None: True), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: None):
            self.apply()
        self.assertEqual(len(calls), 1, "one headless launch, for the stopped builder only")
        argv, kw = calls[0]
        self.assertIn("claude", argv)
        self.assertIn("-p", argv)
        self.assertEqual(argv[argv.index("--agent") + 1], lanepilot.FIX_AGENT)
        prompt = " ".join(argv)
        # T-11851: a plain checkout at the lane path is not taken, so the relaunch makes the lane again beside the repo
        lane = os.path.join(os.path.dirname(self.repo), os.path.basename(self.repo) + ".lanes", "T-3")
        self.assertIn(os.path.join(lane, ".fm-scratch"), prompt, "the launch reads the lane's copy of its brief")
        self.assertNotIn(os.path.join(self.p.dir, "audits"), prompt, "the state folder is outside the lane: never named")
        self.assertEqual(argv[argv.index("--output-format") + 1], "json",
                         "T-8697: one json result carries the subtype; no message stream is kept in the log")
        self.assertNotIn("--verbose", argv)
        if shutil.which("setpriv"):  # T-8697 review: claude dies with its sh wrapper, never orphaned past the kill
            self.assertEqual(argv[argv.index("setpriv"):argv.index("setpriv") + 4], ["setpriv", "--pdeathsig", "KILL", "--"])
        self.assertIn(lanes.HEADLESS_EXIT_SCRIPT, argv, "the shell wrapper writes the exit status after claude")
        cmd = argv[argv.index(lanes.HEADLESS_EXIT_SCRIPT) + 4:]  # after its name, its receipt and the file it writes its process to
        cmd = cmd[4:] if cmd[0] == "setpriv" else cmd
        self.assertEqual(cmd[:5], ["timeout", "-s", "KILL", "--foreground", str(lanes.BUILDER_WALL_S)], "T-6393: the wall clock")
        cmd = cmd[9:] if cmd[5] == "setpriv" else cmd[5:]
        self.assertEqual(cmd[0], "claude", "the wrapper runs claude as its command, not as $0")
        self.assertEqual(kw["cwd"], lane, "the launch runs in the lane's worktree")

    def test_no_builder_starts_where_the_guard_does_not_deny_a_write_outside_the_lane(self):  # T-6393
        calls = []
        real_popen = subprocess.Popen

        def fake_popen(argv, **kw):
            if "--agent" not in argv:
                return real_popen(argv, **kw)
            calls.append(argv)
            return mock.Mock(pid=4242)

        os.makedirs(os.path.join(self.p.dir, "audits"), exist_ok=True)
        with open(os.path.join(self.p.dir, "audits", "T-3.builder.md"), "w", encoding="utf-8") as f:
            f.write("# brief T-3\n")
        with mock.patch.object(lanes, "_headless_spawn", self.real_spawn), \
                mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(pilotsig, "_guard_denies", return_value=False) as probe:
            acts = dict(self.apply())
        self.assertTrue(probe.called)
        self.assertEqual(calls, [], "no headless launch without the guard's answer")
        self.assertIn("the guard did not answer for its lane", acts["T-3"])

    def test_a_launch_that_does_not_start_leaves_one_line_and_the_sweep_still_runs(self):
        def missing(p, b, path, brief):
            raise FileNotFoundError(2, "No such file or directory", path)

        with mock.patch.object(lanes, "_headless_spawn", missing):
            acts = dict(self.apply())
        self.assertTrue(acts["T-3"].startswith("left: the headless launch did not start"), acts["T-3"])
        self.assertEqual(self.sweeps, [1], "the pilot's sweep still runs after a launch that did not start")

    def test_a_lane_folder_left_by_a_failed_record_write_is_taken_again_not_made_twice(self):  # T-11851 review
        # an earlier relaunch made the worktree on the kept branch, then its record write failed: the next run takes
        # that folder as the lane (no second worktree add, which git refuses on the existing path)
        folder = os.path.join(os.path.dirname(self.repo), os.path.basename(self.repo) + ".lanes", "T-3")
        os.makedirs(os.path.dirname(folder), exist_ok=True)
        lanes._git(self.repo, "worktree", "add", "-q", "-b", "foreman/T-3", folder, "HEAD")
        self.briefs["T-3"].meta.pop("lane", None)  # resume's reset() popped the lane from the record
        self.briefs["T-3"].meta.update(base="a" * 40, base_tree="b" * 40, kept_branch="foreman/T-3")
        self.briefs["T-3"].append_log = lambda text: None
        os.makedirs(os.path.join(self.p.dir, "audits"), exist_ok=True)
        with open(os.path.join(self.p.dir, "audits", "T-3.builder.md"), "w", encoding="utf-8") as f:
            f.write("# brief T-3\n")
        calls = []
        real_popen = subprocess.Popen

        def fake_popen(argv, **kw):
            if "--agent" not in argv:
                return real_popen(argv, **kw)
            calls.append((argv, kw))
            return mock.Mock(pid=4242)

        def recover_only(p, b, main, args):  # resume already ran: the folder is there, the task names no lane
            self.recovered.append(b.id)
            print(json.dumps({"id": b.id, "path": os.path.join(self.p.dir, "audits", "T-3.builder.md"), "agent": "Agent"}))

        with mock.patch.object(lanes, "recover", recover_only), \
                mock.patch.object(lanes, "_headless_spawn", self.real_spawn), \
                mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane, tid=None, denies=None: "dontAsk"), \
                mock.patch.object(pilotsig, "_guard_denies", lambda lane, plugin, agent, drive_task=None: True), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: (1, "start")), mock.patch.object(bus, "host_id", lambda: "h"):
            acts = dict(self.apply())
        self.assertTrue(acts["T-3"].startswith("relaunched headless"), acts["T-3"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(os.path.realpath(calls[0][1]["cwd"]), os.path.realpath(folder))
        self.assertEqual(os.path.realpath(self.briefs["T-3"].meta["lane"]), os.path.realpath(folder), "the record names the lane")
        self.assertEqual(self.briefs["T-3"].meta["base"], "a" * 40)

    def test_a_plain_folder_at_the_lane_path_is_not_taken_as_the_lane(self):  # T-11851 review
        # rev-parse in a plain folder inside the repo reports the repo's branch: only a worktree of its own counts
        plain = os.path.join(self.repo, "plain-folder")
        os.makedirs(plain)
        self.assertFalse(lanes._is_lane_on(plain, "foreman/T-3"))
        folder = os.path.join(os.path.dirname(self.repo), os.path.basename(self.repo) + ".lanes", "T-3")
        os.makedirs(os.path.dirname(folder), exist_ok=True)
        lanes._git(self.repo, "worktree", "add", "-q", "-b", "foreman/T-3", folder, "HEAD")
        self.assertTrue(lanes._is_lane_on(folder, "foreman/T-3"))
        self.assertFalse(lanes._is_lane_on(folder, "foreman/T-4"), "a worktree on another branch is not this lane")

    def test_paused_launches_nothing_and_says_why_in_one_line(self):
        self.off = True
        acts = dict(self.apply())
        self.assertEqual((self.recovered, self.spawned, self.sweeps), ([], [], []), "no lane is taken or launched")
        self.assertEqual(self.removed, [], "pause stops the merged lane's removal too (T-6387 review)")
        self.assertIn("the removal waits", acts["T-1"], "T-8337 (T-8121): what is held here is a removal, not a launch")
        self.assertNotIn("the removal waits", acts["T-3"])
        for tid in ("T-1", "T-2", "T-3", "T-4"):
            self.assertIn("paused", acts[tid])
            self.assertNotIn("\n", acts[tid])
        self.assertNotIn("builder_returned", self.briefs["T-2"].meta)

    def test_a_hand_off_drops_the_gone_builders_leases_and_keeps_a_persons(self):  # T-6897
        from sampo import bus
        with c.lock(bus._dir()):
            data = bus._leases()
            bus._claim(data, self.p, "gone", "T-2", "mod.py", "f", 1200, by="edit")
            bus._claim(data, self.p, "person", "T-2", "mod.py", "g", 1200, by="take")
            bus._write_leases(data)
        self.assertTrue(dict(self.apply())["T-2"].startswith("handed to the lane pilot"))
        self.assertEqual([v["symbol"] for v in bus._leases().values()], ["g"])

    def test_a_busy_project_lock_on_a_hand_off_is_one_line_and_the_rest_still_run(self):
        def busy(p, tid, fn, event, data=None):
            if event == "recover_handoff":
                raise c.LockTimeout("lock busy")
            return self.mutate(p, tid, fn, event, data)

        with mock.patch.object(cli, "mutate", busy):
            acts = dict(self.apply())  # no LockTimeout escapes
        self.assertTrue(acts["T-2"].startswith("left: "), acts["T-2"])
        self.assertNotIn("builder_returned", self.briefs["T-2"].meta, "a second run hands it over")
        self.assertEqual(self.recovered, ["T-3"], "the launch after it still runs")

    def test_a_second_run_while_one_is_applying_does_nothing_and_says_so(self):
        import fcntl
        busy = os.open(os.path.join(self.p.dir, "recover-apply.lock"), os.O_CREAT | os.O_RDWR, 0o600)
        self.addCleanup(os.close, busy)
        fcntl.flock(busy, fcntl.LOCK_EX)  # the first run holds it
        acts = self.apply()
        self.assertEqual((self.removed, self.recovered, self.spawned, self.sweeps), ([], [], [], []))
        self.assertEqual(len(acts), 1)
        self.assertTrue(acts[0][1].startswith("left: another sampo recover"), acts)

    def test_a_damaged_repo_applies_nothing(self):
        report = {"restarted": [], "left": ["nothing restarted: the repo is damaged"], "merges": [], "locks": [],
                  "leases": 0, "snapshots": [], "relaunch": [], "fsync": False, "loss": None, "damaged": True}
        args = types.SimpleNamespace(release=None, json=True)
        with mock.patch.object(cli, "resolve", lambda a: self.p), mock.patch.object(recover, "recover", lambda p: dict(report)), \
                mock.patch.object(recover, "loss_lines", lambda loss: []), \
                mock.patch.object(c, "main_worktree", lambda root: self.repo), \
                mock.patch.object(cli, "out", lambda a, data, text: data):
            recover.cmd_recover(args)
        self.assertEqual((self.removed, self.recovered, self.spawned, self.sweeps), ([], [], [], []),
                         "a damaged repo: nothing is removed or relaunched")

    def test_the_load_gate_holds_each_launch_with_its_reason(self):
        self.strain = "the host is loaded: load 40 over its 16 CPUs"
        acts = dict(self.apply())
        self.assertEqual((self.recovered, self.spawned), ([], []))
        self.assertIn("host gate", acts["T-3"])  # T-9085: the host gate covers load and memory
        self.assertNotIn("builder_returned", self.briefs["T-2"].meta)

    def test_the_load_gate_is_read_before_each_launch_so_a_launch_that_loads_the_host_holds_the_next(self):
        # T-6387 self-review: one read before the first launch is not enough: the next launch reads the gate again
        self.causes = {"T-2": ("no_report", ""), "T-3": ("uncommitted", ""), "T-4": ("uncommitted", "")}
        with mock.patch.object(c, "host_strain", side_effect=[None, None, "the host is loaded: load 40 over its 16 CPUs"]):
            acts = dict(self.apply())
        self.assertEqual((self.recovered, self.spawned), (["T-3"], ["T-3"]))
        self.assertIn("host gate", acts["T-4"])  # T-9085: the host gate covers load and memory

    def test_a_refused_local_launch_leaves_its_one_line_and_the_report_still_comes(self):
        def recover_local(p, b, main, args):
            self.recovered.append(b.id)
            print(json.dumps({"id": b.id, "model": "local"}))

        def refuse(p, b):
            raise c.PolicyError("the JARVIS endpoint for the local builder does not answer")

        with mock.patch.object(lanes, "recover", recover_local), mock.patch.object(lanes, "local_launch", refuse), \
                mock.patch.object(cli, "need_brief", lambda p, t: t):
            acts = dict(self.apply())
        self.assertEqual(sorted(acts), ["T-1", "T-2", "T-3", "T-4"], "every lane still gets its line")
        self.assertTrue(acts["T-3"].startswith("left: the JARVIS endpoint"), acts["T-3"])
        self.assertIn("builder_returned", self.briefs["T-2"].meta, "the hand-off before the launches still ran")

    def test_a_local_launch_that_cannot_open_its_log_leaves_one_line_and_the_rest_still_run(self):
        def recover_local(p, b, main, args):
            self.recovered.append(b.id)
            print(json.dumps({"id": b.id, "model": "local"}))

        def unopenable(p, b):
            raise OSError(13, "Permission denied", "local-T-3.log")

        with mock.patch.object(lanes, "recover", recover_local), mock.patch.object(lanes, "local_launch", unopenable), \
                mock.patch.object(cli, "need_brief", lambda p, t: t):
            acts = dict(self.apply())
        self.assertTrue(acts["T-3"].startswith("left: "), acts["T-3"])
        self.assertIn("builder_returned", self.briefs["T-2"].meta, "the hand-off before the launches still ran")
        self.assertEqual(self.sweeps, [1], "the pilot's sweep still runs")

    def test_a_sweep_that_cannot_start_says_so_and_a_second_run_retries_it(self):
        self.sweep_result = None  # train._start_pilot_sweep: bin/fm or pilot-sweep.log failed
        acts = dict(self.apply())
        self.assertTrue(acts["T-4"].startswith("left: the lane pilot's sweep did not start"), acts["T-4"])
        self.assertNotIn("recover_swept", self.briefs["T-4"].meta, "a failed sweep is not stamped as swept")
        self.sweep_result = True
        self.causes = {"T-2": ("no_report", "")}
        acts = dict(self.apply())
        self.assertEqual(self.sweeps, [1, 1], "the first run's sweep did not start; the second run's retry does")
        self.assertTrue(acts["T-4"].startswith("returned: the lane pilot's one detached sweep"), acts["T-4"])

    def put_beat(self, tid, phase="review", age_min=120, pid=2 ** 22 + 12345):
        os.makedirs(os.path.join(self.p.dir, recover.BEAT_DIR), exist_ok=True)
        with open(recover._beat_path(self.p, tid), "w") as f:
            json.dump({"phase": phase, "at": time.time() - age_min * 60, "pid": pid, "ticks": 1}, f)

    def test_lane_heartbeat_a_dead_pilots_lane_is_taken_up_and_its_beat_dropped(self):  # T-8999
        self.causes, self.awaiting = {}, []
        del self.briefs["T-1"]
        self.put_beat("T-3")
        acts = dict(self.apply())
        self.assertEqual(self.sweeps, [1], "the pilot's one detached sweep takes the silent lane up")
        self.assertIn("pilot died", acts["T-3"])
        self.assertNotIn("T-3", recover.beats(self.p), "the dead beat is dropped once the sweep is started")
        self.assertEqual(dict(self.apply()), {}, "a second run finds nothing silent and starts no second sweep")
        self.assertEqual(self.sweeps, [1])

    def test_lane_heartbeat_disabled_during_launch_does_not_consume_recovery(self):
        self.causes = {}
        del self.briefs["T-1"]
        self.put_beat("T-3")
        self.sweep_result = False  # e.g. disabled after _apply_hold
        with mock.patch.object(c, "lock_held", return_value=False):
            acts = dict(self.apply())
        self.assertIn("did not start", acts["T-3"])
        self.assertIn("did not start", acts["T-4"])
        self.assertIn("T-3", recover.beats(self.p))
        self.assertNotIn("recover_swept", self.briefs["T-4"].meta)
        # A running sweep actually holds its lock. Recovery can now record the hand-off.
        with mock.patch.object(c, "lock_held", return_value=True):
            self.apply()
        self.assertEqual(self.sweeps, [1, 1])
        self.assertNotIn("T-3", recover.beats(self.p))
        self.assertEqual(self.briefs["T-4"].meta["recover_swept"], "tip")

    def test_lane_heartbeat_a_sweep_that_cannot_start_keeps_the_beat_for_a_retry(self):  # T-8999
        self.causes, self.awaiting = {}, []
        del self.briefs["T-1"]
        self.put_beat("T-3")
        self.sweep_result = None
        acts = dict(self.apply())
        self.assertTrue(acts["T-3"].startswith("left:"), acts["T-3"])
        self.assertIn("T-3", recover.beats(self.p))
        self.sweep_result = True
        self.apply()
        self.assertNotIn("T-3", recover.beats(self.p))
        self.assertEqual(self.sweeps, [1, 1])

    def test_lane_heartbeat_a_live_pilot_a_fresh_beat_and_a_closed_lane_are_left_alone(self):  # T-8999
        self.causes, self.awaiting = {}, []
        del self.briefs["T-1"]
        self.put_beat("T-2", age_min=60, pid=os.getpid())  # silent, but its process is alive and under 4x the limit
        self.recover_ticks = mock.patch.object(c, "proc_ticks", lambda pid: 1)
        self.recover_ticks.start()
        self.addCleanup(self.recover_ticks.stop)
        self.put_beat("T-3", age_min=5)
        self.briefs["T-5"] = self.brief("T-5")
        self.briefs["T-5"].status = "done"
        self.put_beat("T-5")
        self.put_beat("T-8")  # no such task
        with mock.patch.object(recover, "_alive", lambda pid, ticks: pid == os.getpid()):
            acts = self.apply()
        # T-8999 review: a silent live pilot is named as left running, never dropped; nothing else is taken up
        self.assertEqual([t for t, _ in acts], ["T-2"], "only the live silent pilot is named")
        self.assertTrue(acts[0][1].startswith("left running"), acts[0][1])
        self.assertEqual(self.sweeps, [])
        self.assertEqual(sorted(recover.beats(self.p)), ["T-2", "T-3"], "a closed or unknown lane's leftover beat is dropped")

    def test_lane_heartbeat_live_pilot_has_priority_over_old_builder_state(self):
        # T-1 would be removed, T-2 handed off, T-3 relaunched and T-4 swept.
        for tid in self.briefs:
            self.put_beat(tid, phase="review", pid=os.getpid())
        with mock.patch.object(recover, "_alive", return_value=True):
            acts = dict(self.apply())
        self.assertEqual(set(acts), set(self.briefs))
        self.assertTrue(all(msg.startswith("left running") for msg in acts.values()), acts)
        self.assertFalse(self.removed or self.recovered or self.spawned or self.sweeps)
        self.assertNotIn("builder_returned", self.briefs["T-2"].meta)
        self.assertNotIn("recover_swept", self.briefs["T-4"].meta)
        self.assertEqual(set(recover.beats(self.p)), set(self.briefs))

    def test_lane_heartbeat_fresh_pilots_also_protect_stale_builder_records(self):
        for tid in self.briefs:
            self.put_beat(tid, phase="review", age_min=1, pid=os.getpid())
        with mock.patch.object(recover, "_alive", return_value=True):
            self.assertEqual(recover.stale_beats(self.p), [])
            self.apply()
        self.assertFalse(self.removed or self.recovered or self.spawned or self.sweeps)
        self.assertNotIn("builder_returned", self.briefs["T-2"].meta)
        self.assertNotIn("recover_swept", self.briefs["T-4"].meta)

    def test_lane_heartbeat_other_recovery_can_continue_while_one_pilot_is_live(self):
        self.put_beat("T-4", pid=os.getpid())
        with mock.patch.object(recover, "_alive", return_value=True):
            acts = dict(self.apply())
        self.assertTrue(acts["T-4"].startswith("left running"), acts)
        self.assertNotIn("recover_swept", self.briefs["T-4"].meta)
        self.assertEqual(self.sweeps, [1])
        self.assertIn("builder_returned", self.briefs["T-2"].meta)
        self.assertEqual(self.removed, ["T-1"])
        self.assertEqual(self.recovered, ["T-3"])

    def test_lane_heartbeat_a_paused_run_holds_the_dead_pilots_lane(self):  # T-8999
        self.causes, self.awaiting = {}, []
        del self.briefs["T-1"]
        self.put_beat("T-3")
        self.off = True
        acts = dict(self.apply())
        self.assertTrue(acts["T-3"].startswith("held:"), acts["T-3"])
        self.assertEqual(self.sweeps, [])
        self.assertIn("T-3", recover.beats(self.p), "a held run keeps the beat for the next one")


class RecoverAppliesHeadlessRelaunch(RecoverApplyFixture):
    """T-11851: a relaunch after recover removed the stopped builder's lane starts in a lane made again (the -k
    RecoverAppliesHeadless slice runs it with the headless launch tests)."""

    def test_a_relaunch_after_recover_removed_the_lane_starts_in_a_lane_made_again(self):  # T-11851
        # resume() removes the stopped builder's worktree and keeps its branch: the headless relaunch must start in a lane
        # that exists (the same branch, made again), never in the folder recover just removed
        lane = os.path.join(os.path.dirname(self.repo), os.path.basename(self.repo) + ".lanes", "T-3")
        os.makedirs(os.path.dirname(lane), exist_ok=True)
        lanes._git(self.repo, "worktree", "add", "-q", "-b", "foreman/T-3", lane, "HEAD")  # the lane a builder had
        self.briefs["T-3"].meta.update(lane=lane, lane_branch="foreman/T-3",
                                       base="a" * 40, base_tree="b" * 40)  # the task's start point
        self.briefs["T-3"].append_log = lambda text: None  # a lane made again logs its path on the task
        os.makedirs(os.path.join(self.p.dir, "audits"), exist_ok=True)  # T-7875: the relaunch's brief copy comes from this file
        with open(os.path.join(self.p.dir, "audits", "T-3.builder.md"), "w", encoding="utf-8") as f:
            f.write("# brief T-3\n")

        def resume_removes(p, b, main, args):  # resume(): the folder goes, the branch stays, the task says so
            lanes._git(main, "worktree", "remove", "--force", lane)
            b.meta["kept_branch"] = "foreman/T-3"
            self.recovered.append(b.id)
            print(json.dumps({"id": b.id, "path": os.path.join(self.p.dir, "audits", "T-3.builder.md"), "agent": "Agent"}))

        calls = []
        real_popen = subprocess.Popen

        def fake_popen(argv, **kw):
            if "--agent" not in argv:  # the session env's own git probe runs for real
                return real_popen(argv, **kw)
            calls.append((argv, kw))
            return mock.Mock(pid=4242)

        with mock.patch.object(lanes, "recover", resume_removes), \
                mock.patch.object(lanes, "_headless_spawn", self.real_spawn), \
                mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane, tid=None, denies=None: "dontAsk"), \
                mock.patch.object(pilotsig, "_guard_denies", lambda lane, plugin, agent, drive_task=None: True), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: (1, "start")):
            acts = dict(self.apply())
        self.assertEqual(self.recovered, ["T-3"])
        self.assertTrue(acts["T-3"].startswith("relaunched headless"), acts["T-3"])
        self.assertEqual(len(calls), 1, "one headless launch for the stopped builder")
        self.assertTrue(os.path.isdir(lane), "the relaunch made its lane again")
        self.assertEqual(os.path.realpath(calls[0][1]["cwd"]), os.path.realpath(lane), "the run starts in that lane")
        self.assertEqual(self.briefs["T-3"].meta["base"], "a" * 40, "the task's start point is kept, not the branch tip")

    def test_a_record_lane_that_is_a_plain_folder_or_the_main_checkout_is_not_relaunched_into(self):  # T-11851 review
        # the brief's lane is the main checkout (a dir, but no lane of its own): the relaunch makes a lane instead
        self.briefs["T-3"].meta.update(lane=self.repo)
        self.briefs["T-3"].append_log = lambda text: None
        path = lanes._relaunch_lane(self.p, "T-3", self.briefs["T-3"], self.repo)
        self.assertNotEqual(os.path.realpath(path), os.path.realpath(self.repo), "the main checkout is never the lane")
        self.assertTrue(lanes._is_lane_on(path, "foreman/T-3"), "the relaunch runs in a worktree of its own")


class RecoverAppliesHeadless(ForemanTestCase):
    """T-6387 review: a relaunched builder starts as claude -p as the builder agent in its lane. Under bypassPermissions
    its session carries the headless marks, so the guard confines it to the lane as it does a pilot's. Popen is stubbed."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def spawn(self, mode):
        calls = []

        real_popen = subprocess.Popen

        def fake_popen(argv, **kw):
            if "--agent" not in argv:  # the session env's own git probe runs for real
                return real_popen(argv, **kw)
            calls.append((argv, kw))
            return mock.Mock(pid=4242)

        b = types.SimpleNamespace(id="T-3", status="planned", meta={})
        # T-7875: a relaunch's brief is the state folder's file (builder_brief writes it before recover reads it), so the
        # headless run's copy comes from a real file in the lane
        os.makedirs(os.path.join(self.p.dir, "audits"), exist_ok=True)
        with open(os.path.join(self.p.dir, "audits", "T-3.builder.md"), "w", encoding="utf-8") as f:
            f.write("# brief T-3\n")
        with mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane, tid=None, denies=None: mode), \
                mock.patch.object(pilotsig, "_guard_denies", lambda lane, plugin, agent, drive_task=None: True), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: (1, "start")), \
                mock.patch.object(lanes, "_builder_there", return_value=""), \
                mock.patch.object(cli, "mutate", lambda p, tid, fn, event, data=None, wait=None: fn(b)):  # T-6393: claim and stamp on b
            # _builder_there: these tests are of the money of several starts, which one task never has at a time
            pid = lanes._headless_spawn(self.p, b, self.repo, os.path.join(self.p.dir, "audits", "T-3.builder.md"))
        self.assertEqual(pid, 4242)
        self.assertEqual(len(calls), 1, "one run starts")
        return calls[0]

    def builder_end(self, price, rc=0):
        with open(os.path.join(self.p.dir, "builder-T-3.log"), "a") as f:
            f.write(json.dumps({"type": "result", "result": "private text", "total_cost_usd": price,
                                "usage": {"input_tokens": 20, "output_tokens": 3}}) + "\n")
            f.write(json.dumps({"type": "sampo_exit", "returncode": rc}) + "\n")

    def test_a_builder_receipt_cannot_choose_its_marker_path(self):
        with mock.patch.object(c, "open_regular") as reader:
            for receipt in ("../" + "a" * 32, "/tmp/" + "a" * 32, "x" * 32, "a" * 31):
                self.assertFalse(lanes._collect_builder(self.p, receipt))
            reader.assert_not_called()

    def test_a_detached_worker_is_charged_once_when_its_exit_is_available(self):
        from sampo import budget
        self.spawn("dontAsk")
        with mock.patch.object(bus, "_proc", lambda pid: (1, "start")):  # it still runs
            self.assertEqual(lanes.collect_builder_spend(self.p), 0)
        self.builder_end(0.12)
        before = budget.RUN["usd"]
        with mock.patch.dict(os.environ, {"FOREMAN_SPEND_AS": "unrelated"}):
            self.assertEqual(lanes.collect_builder_spend(self.p), 1)
        self.assertEqual(budget.RUN["usd"], before, "the collector did not incur these costs")
        self.assertEqual(lanes.collect_builder_spend(self.p), 0)
        row, = budget.ledger(1)
        self.assertEqual((row["task"], row["project"], row["role"]), ("T-3", self.p.slug, "builder"))
        self.assertEqual(row["feature"], "builder")
        self.assertEqual((row["pool_finished"], row["usd"], row["use"]["input"]), (True, 0.12, 20))
        self.assertNotIn("private text", json.dumps(row))
        self.assertEqual(budget.spent_in("builder", self.p.slug, "day"), 0.12)

    def test_a_builder_the_night_started_is_the_nights_whoever_collects_it(self):
        from sampo import budget
        with mock.patch.dict(os.environ, {budget.NIGHT_ENV: "2026-12-12-ab"}):
            self.spawn("dontAsk")
        self.builder_end(0.12)
        with mock.patch.dict(os.environ, {budget.NIGHT_ENV: "2026-12-13-cd"}):
            self.assertEqual(lanes.collect_builder_spend(self.p), 1)
        row, = budget.ledger(1)
        self.assertEqual((row.get("night"), row["usd"]), ("2026-12-12-ab", 0.12))

    def test_a_crash_after_recording_a_failed_worker_does_not_double_charge(self):
        from sampo import budget
        self.spawn("dontAsk")
        self.builder_end(0.07, rc=1)
        record = budget.record

        def interrupted(*args, **kwargs):
            record(*args, **kwargs)
            raise OSError("after append")

        with mock.patch.object(budget, "record", side_effect=interrupted):
            lanes.collect_builder_spend(self.p)
        lanes.collect_builder_spend(self.p)
        row, = budget.ledger(1)
        self.assertEqual((row["pool_finished"], row["usd"]), (False, 0.07))

    def test_a_killed_worker_with_no_exit_line_is_counted_at_its_own_cap(self):
        """Its process is gone and nobody told its cost: the row says unknown, and each cap counts the most it could spend."""
        from sampo import budget
        argv, _ = self.spawn("dontAsk")
        cap = float(argv[argv.index("--max-budget-usd") + 1])
        self.assertEqual(lanes.collect_builder_spend(self.p), 1)
        self.assertEqual(lanes.collect_builder_spend(self.p), 0, "once")
        row, = budget.ledger(1)
        self.assertEqual((row["usd"], row["assumed_usd"], row["pool_finished"]), (None, cap, False))
        self.assertEqual(budget.spent_in("builder", self.p.slug, "day"), cap)

    def test_a_worker_whose_shell_found_no_claude_books_nothing(self):
        from sampo import budget
        self.spawn("dontAsk")
        with open(os.path.join(self.p.dir, "builder-T-3.log"), "a") as f:
            f.write(json.dumps({"type": "sampo_exit", "returncode": 127}) + "\n")
        self.assertEqual(lanes.collect_builder_spend(self.p), 1)
        self.assertEqual((budget.ledger(1), budget.open_receipts()), ([], []))

    def test_a_receipt_settled_on_a_later_day_is_charged_to_the_day_of_its_launch(self):
        from sampo import budget
        with mock.patch.object(budget, "_today", return_value="2026-01-02"):
            self.spawn("dontAsk")
        self.builder_end(0.42)
        self.assertEqual(lanes.collect_builder_spend(self.p), 1)
        self.assertEqual(budget.spent()[0], 0, "nothing was spent today")
        with open(os.path.join(self.home, "state", "spend.jsonl")) as f:
            row, = map(json.loads, f)
        self.assertEqual((row["day"], row["usd"]), ("2026-01-02", 0.42))

    def test_a_builder_that_still_runs_counts_for_every_cap_the_next_launch_asks(self):
        """Its launcher has exited, so only its receipt says that it runs: five recovers in a row passed a cap with room for one."""
        from sampo import budget
        self.assertEqual(lanes.BUILDER_SPEND, budget.RECEIPTS)
        argv, _ = self.spawn("dontAsk")
        cap = float(argv[argv.index("--max-budget-usd") + 1])
        self.assertEqual([r[:3] for r in budget.open_receipts()], [(self.p.slug, "T-3", cap)])
        budget.set_caps(day=100)
        with mock.patch.object(lanes, "collect_builder_spend"):  # it still runs: there is nothing to settle
            self.spawn("dontAsk")  # with room, a second one starts
            for name, args in (("group", ("--group", "builder", "--of-project", self.p.slug, "--usd", str(2 * cap + 0.25))),
                               ("day", ("--day", str(2 * cap + 0.25))), ("launches", ("--task-launches", "2"))):
                with self.subTest(cap=name):
                    path = budget._path("budget.json")
                    with open(path) as f:
                        before = f.read()
                    self.fm("budget", "set", *args, "--because", "a test")
                    with self.assertRaisesRegex(c.PolicyError, "builder day cap|builder in|today|launch cap reached"):
                        self.spawn("dontAsk")
                    c.write_atomic(path, before)
        self.assertEqual(len(budget.open_receipts()), 2, "nothing more was started")

    def test_a_task_cap_counts_what_detached_builders_spent_or_are_assumed_to_have_spent(self):
        from sampo import budget
        self.fm("budget", "set", "--task", "2")
        self.spawn("dontAsk")
        self.builder_end(0.5)
        argv, _ = self.spawn("dontAsk")  # $0.50 of $2
        lanes.collect_builder_spend(self.p)  # it was killed: nobody told its cost
        cap = float(argv[argv.index("--max-budget-usd") + 1])
        with self.assertRaises(c.PolicyError) as said:
            self.spawn("dontAsk")
        self.assertIn(f"${0.5 + cap:.2f}, of it ${cap:.2f} assumed (cost unknown) over 2 builder launch(es)", str(said.exception))
        self.assertIn("$2.00 task cap reached", str(said.exception))
        self.assertNotIn("cannot be verified", str(said.exception))
        self.fm("budget", "set", "--task", "50", "--because", "a test")
        self.spawn("dontAsk")  # a higher cap is the way out
        self.assertEqual(budget.check_task("T-3", self.p).split(",")[0], f"T-3: ${0.5 + cap:.2f}")

    def test_two_builders_started_together_stay_inside_the_contract(self):
        """Each was told the whole $6 command cap of a $10 contract: $12."""
        import multiprocessing
        self.fm("contract", "--usd", "10")
        ctx = multiprocessing.get_context("fork")
        told, ready = ctx.Queue(), ctx.Barrier(2)

        def launch():
            ready.wait(30)
            argv, kw = self.spawn("dontAsk")
            told.put((float(argv[argv.index("--max-budget-usd") + 1]), kw["env"].get("SAMPO_SPEND_OPERATION")))
        two = [ctx.Process(target=launch) for _ in range(2)]
        for x in two:
            x.start()
        got = sorted(told.get(timeout=60) for _ in two)
        for x in two:
            x.join(30)
        self.assertEqual([cap for cap, _ in got], [4.0, 6.0])
        from sampo import budget
        self.assertEqual(sorted((usd, op) for *_, usd, op in budget.open_receipts()), got, "each receipt says what its builder may spend")
        with mock.patch.object(lanes, "collect_builder_spend"), \
                self.assertRaisesRegex(c.PolicyError, r"\$10.00 reserved for what runs now of its \$10"):  # both still run
            self.spawn("dontAsk")
        with mock.patch.dict(os.environ, {"SAMPO_SPEND_OPERATION": got[1][1]}):  # inside the $6 builder: a review it starts
            with self.assertRaises(budget.ContractHeld) as said, budget.admit("audit", self.p, 0.5, cap=3.0):
                self.fail("its session may spend all of its $6: with this $3 and the other's $4 that is $13 of $10")
            self.assertIn("$10.00 reserved for what runs now ($6.00 of it by the session this belongs to: what it leaves comes free "
                          "when it ends) of its $10, and this needs at least $0.05", str(said.exception))
            self.builder_end(0.5)  # one of the two ended at $0.50 (its log is the task's newest launch)
            lanes.collect_builder_spend(self.p)
            with budget.admit("audit", self.p, 0.5, cap=3.0) as inside:
                self.assertEqual(inside.cap, 3.0)

    def test_next_launch_observes_the_previous_detached_charge(self):
        from sampo import budget
        self.spawn("dontAsk")
        self.builder_end(0.42)
        budget.set_spend("builder", 0.5, project=self.p.slug)
        with self.assertRaisesRegex(c.PolicyError, "builder"):
            self.spawn("dontAsk")

    def test_a_relaunch_is_claude_p_as_the_builder_agent_in_its_lane(self):
        argv, kw = self.spawn("dontAsk")
        self.assertIn("claude", argv)
        self.assertIn("-p", argv)
        self.assertEqual(argv[argv.index("--agent") + 1], lanepilot.FIX_AGENT)
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        self.assertEqual(kw["cwd"], self.repo)

    def test_under_bypass_the_relaunch_carries_the_headless_marks_and_its_lane(self):
        argv, kw = self.spawn("bypassPermissions")
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "bypassPermissions")
        self.assertEqual(kw["env"].get(c.HEADLESS_ENV), "1", "the guard confines it as a builder")
        self.assertEqual(kw["env"].get(c.PILOT_LANE_ENV), os.path.realpath(self.repo))

    def test_a_relaunch_whose_record_stays_locked_says_so_with_its_pid(self):
        def busy(p, tid, fn, event, data=None, wait=None):  # the claim before Popen gets the lock; the stamp after it does not
            if event == "headless_spawn":
                raise c.LockTimeout("lock busy")
            return fn(types.SimpleNamespace(status="planned", meta={}))  # the claim is taken on the brief of this stub

        real_popen = subprocess.Popen
        started = []

        def fake_popen(argv, **kw):
            if "--agent" not in argv:
                return real_popen(argv, **kw)
            started.append(mock.Mock(pid=4242))
            return started[-1]

        b = types.SimpleNamespace(id="T-3", status="planned", meta={})
        os.makedirs(os.path.join(self.p.dir, "audits"), exist_ok=True)  # T-7875: the brief's copy comes from this file
        with open(os.path.join(self.p.dir, "audits", "T-3.builder.md"), "w", encoding="utf-8") as f:
            f.write("# brief T-3\n")
        with mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane, tid=None, denies=None: "dontAsk"), \
                mock.patch.object(pilotsig, "_guard_denies", lambda lane, plugin, agent, drive_task=None: True), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: (1, "start")), mock.patch.object(bus, "host_id", lambda: "h"), \
                mock.patch.object(cli, "mutate", busy), mock.patch.object(lanes.killsafe, "killpg") as killpg:
            with self.assertRaises(c.PolicyError) as cm:
                lanes._headless_spawn(self.p, b, self.repo, os.path.join(self.p.dir, "audits", "T-3.builder.md"))
        self.assertIn("4242", str(cm.exception), "the pid is named in the refusal")
        self.assertEqual(len(started), 1)
        # T-6387 review: an unstamped builder is stopped, never left running; T-8697: its whole group, claude and its wrapper
        killpg.assert_called_once_with(4242, signal.SIGKILL)


class RecoverApplySpeed(unittest.TestCase):
    """T-6387: the relaunch adds no child process a hook path pays. lanes.speed_blocks, the speed check at accept, reads this
    lane's diff against foreman/build and finds no 'speed:' line (skipped where that ref is absent). A synthetic Popen added
    to hooks.py is the control: the same check refuses it, so a silent pass above means the check ran and found nothing."""

    def speed_lines(self, files, diff, numbers=""):
        blocks, notes = lanes.speed_blocks(files, diff, numbers)
        return [x for x in blocks + notes if x.startswith("speed:")]

    def test_this_lane_adds_no_child_process_on_a_hook_path(self):
        import inspect
        root = os.path.dirname(c.PLUGIN_ROOT)
        ref = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", "foreman/build^{commit}"],
                             capture_output=True)
        if ref.returncode:
            self.skipTest("no foreman/build ref in this checkout")
        # the relaunch's own modules: any other lane's spawn is judged at its own accept (T-6237's watch of a headless guard)
        own = ["--", "plugin/lib/sampo/recover.py", "plugin/lib/sampo/lanes.py", "plugin/lib/sampo/pilotsig.py"]
        diff = subprocess.run(["git", "-C", root, "diff", "--no-renames", "foreman/build", *own], capture_output=True).stdout
        names = subprocess.run(["git", "-C", root, "diff", "--name-only", "--no-renames", "foreman/build", *own],
                               capture_output=True, text=True).stdout.split()
        # T-6046: one sleep in lanes.py is on no start's path. It waits half a second at most for a builder that starts at this
        # moment, and only for sampo pause --now, which must find that builder. Its callers are held to that here.
        sleep = "\n                time.sleep(wait)\n"
        self.assertEqual(inspect.getsource(lanes._running_builders).count(sleep), 1)
        self.assertEqual(self.functions_that_name(root, "_running_builders", "stop_builders", "_stop_builders"),
                         [{"stop_builders"}, {"_stop_builders"}, {"panic_stop", "_own_scope"}])  # _own_scope asks if it exists
        diff = diff.replace(sleep.replace("\n ", "\n+ ").encode(), b"\n+\n", 1)
        got = self.speed_lines(names, diff)
        self.assertEqual(got, [], f"{got}: the lane's added lines name no child process on a hook path")

    def functions_that_name(self, root, *words):
        """For each name the library's functions that use it, as a name, an attribute or a string."""
        import ast
        found = [set() for _ in words]
        for folder, _, files in os.walk(os.path.join(root, "plugin", "lib", "sampo")):
            for name in (n for n in files if n.endswith(".py")):
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    text = f.read()
                if not any(w in text for w in words):
                    continue
                for fn in (n for n in ast.walk(ast.parse(text)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))):
                    said = {x for n in ast.walk(fn) for x in (getattr(n, k, None) for k in ("id", "attr", "value")) if isinstance(x, str)}
                    for word, at in zip(words, found):
                        if word in said:
                            at.add(fn.name)
        return found

    def test_the_hooks_never_reach_the_relaunch(self):
        """Other lanes' spawns in hooks.py can't be told from this one in a wide diff, so the names are looked for."""
        with open(os.path.join(c.PLUGIN_ROOT, "lib", "sampo", "hooks.py"), encoding="utf-8") as f:
            src = f.read()
        for name in ("_headless_spawn", "recover_apply", "recover_all"):
            self.assertTrue(hasattr(lanes, name), f"{name}: renamed, so name the new one here")
            self.assertNotIn(name, src)

    def test_the_check_is_live_a_popen_added_to_a_hook_is_refused(self):
        diff = (b"diff --git a/plugin/lib/sampo/hooks.py b/plugin/lib/sampo/hooks.py\n"
                b"--- a/plugin/lib/sampo/hooks.py\n+++ b/plugin/lib/sampo/hooks.py\n@@ -1,1 +1,2 @@\n x = 1\n"
                b"+proc = subprocess.Popen(['true'])\n")
        lines = self.speed_lines(["plugin/lib/sampo/hooks.py"], diff)
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("a child process on a hook path blocks accept", lines[0])


class StuckRevert(RecoverFixture):
    """T-7750: a post-merge revert git could not abort (exit 128 across a folder that became a symlink) left main
    mid-revert on 2026-11-28, conflict markers in its code. Sampo finds its own stuck revert, any boot, and undoes only
    that revert's paths; a person's revert is left alone."""
    def test_checking_the_main_checkout_does_not_walk_every_lane(self):
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("extra full read")):
            self.assertFalse(recover.sampos_merge(self.p, self.repo))
            self.assertEqual(recover.stuck_reverts(self.p), [])

    def stuck(self, record=True, ours=True):
        """RECORD: the merge has a verify record. OURS: Sampo started the revert (its mark beside REVERT_HEAD)."""
        from test_postmerge import symlink_merge
        git = lambda *a: subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True).stdout.strip()  # noqa: E731
        sha = symlink_merge(self.repo, git, "T-0001")
        if record:
            with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "exit 0"}), mock.patch.object(lanes, "pm_spawn"):
                lanes.pm_record(self.p, sha, "T-0001", self.repo)
        with open(os.path.join(self.repo, "side.txt"), "a") as f:
            f.write("mine\n")
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("n\n")
        head, status = git("rev-parse", "HEAD"), git("status", "--porcelain")
        if ours:
            with open(lanes._pm_revert_mark(self.repo), "w") as f:
                f.write(sha + "\n")
        self.assertNotEqual(subprocess.run(["git", "-C", self.repo, "revert", "-m", "1", "--no-edit", sha],
                                           capture_output=True).returncode, 0, "the revert conflicts")
        subprocess.run(["git", "-C", self.repo, "revert", "--abort"], capture_output=True)  # git can't: it stays
        mark = os.path.join(self.repo, ".git", "REVERT_HEAD")
        self.assertTrue(os.path.exists(mark))
        return git, mark, head, status

    def test_revert_sampo_left_stuck_is_undone_with_other_work_kept(self):
        git, mark, head, status = self.stuck()
        self.assertEqual(recover.scan(self.p)["reverts"], [], "a revert under two minutes old may still be running")
        self.age(mark)
        s = recover.scan(self.p)
        self.assertEqual(s["reverts"], [self.repo])
        self.assertFalse(recover._empty(s))
        self.assertIn("stuck revert", recover.line(s))
        rep = recover.recover(self.p)
        self.assertEqual(rep["reverts"], [self.repo])
        self.assertFalse(os.path.exists(mark))
        self.assertEqual(git("ls-files", "-u"), "")
        self.assertEqual((git("rev-parse", "HEAD"), git("status", "--porcelain")), (head, status))
        self.assertTrue(os.path.islink(os.path.join(self.repo, "m", "old")))
        with open(os.path.join(self.repo, "side.txt")) as f:
            self.assertEqual(f.read(), "side\nmine\n")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "notes.txt")))
        self.assertTrue(git("for-each-ref", c.SNAPSHOTS), "what it undid is kept as a snapshot first")
        self.assertEqual(recover.recover(self.p)["reverts"], [], "idempotent")

    def test_revert_a_person_started_is_left_alone(self):
        git, mark, head, status = self.stuck(record=False)
        self.age(mark)
        self.assertEqual(recover.scan(self.p)["reverts"], [])
        self.assertEqual(recover.recover(self.p)["reverts"], [])
        self.assertTrue(os.path.exists(mark), "not Sampo's: their resolution in progress stays")

    def test_revert_a_person_started_of_a_recorded_merge_is_left_alone(self):
        """Their own `git revert` of a red merge Sampo recorded: no Sampo mark beside it, so it is theirs."""
        git, mark, head, status = self.stuck(ours=False)
        self.age(mark)
        self.assertEqual(recover.scan(self.p)["reverts"], [])
        self.assertEqual(recover.recover(self.p)["reverts"], [])
        with open(mark) as f:
            lanes.pm_set(self.p, f.read().strip(), state="green")  # nothing else for the pass to verify
        lanes._pm_pass(self.p, self.repo)
        self.assertTrue(os.path.exists(mark), "their resolution in progress stays")

    def test_work_staged_beside_a_stuck_revert_stays_staged(self):
        git, mark, head, status = self.stuck()
        with open(os.path.join(self.repo, "staged.txt"), "w") as f:
            f.write("s\n")
        git("add", "staged.txt")
        self.age(mark)
        self.assertEqual(recover.recover(self.p)["reverts"], [self.repo])
        self.assertEqual(git("rev-parse", "-q", "--verify", "REVERT_HEAD"), "")
        self.assertEqual(git("diff", "--cached", "--name-only"), "staged.txt", "only the revert's paths went back")
        with open(os.path.join(self.repo, "staged.txt")) as f:
            self.assertEqual(f.read(), "s\n")
        self.assertFalse(os.path.exists(lanes._pm_revert_mark(self.repo)), "the mark goes with the revert")

    def test_a_staged_edit_to_a_tracked_file_the_merge_did_not_touch_stays_staged(self):  # T-7955
        git, mark, head, status = self.stuck()
        git("add", "side.txt")  # tracked, changed by the person, not by the merge
        self.age(mark)
        self.assertEqual(recover.recover(self.p)["reverts"], [self.repo])
        self.assertEqual(git("diff", "--cached", "--name-only"), "side.txt", "the person's staged edit is kept")
        with open(os.path.join(self.repo, "side.txt")) as f:
            self.assertEqual(f.read(), "side\nmine\n")

    def test_a_failed_merge_diff_resets_nothing(self):  # T-7955: a diff timeout lists no merge path, so main stays stuck
        git, mark, head, status = self.stuck()
        git("add", "side.txt")
        with open(lanes._pm_revert_mark(self.repo)) as f:
            sha = f.read().strip()
        before = git("diff", "--cached", "--name-only")
        real = lanes._git

        def timing_out(main, *args, **kw):
            if args[:1] == ("diff",) and f"{sha}^1" in args:
                return subprocess.CompletedProcess(args, 124, "", "timed out")
            return real(main, *args, **kw)

        with mock.patch.object(lanes, "_git", side_effect=timing_out):
            self.assertFalse(lanes._pm_unstick(self.p, self.repo, sha))
        self.assertIn("side.txt", before)
        self.assertEqual(git("diff", "--cached", "--name-only"), before, "nothing was reset")
        self.assertTrue(os.path.exists(lanes._pm_revert_mark(self.repo)), "the mark stays for the next pass")

    def test_revert_stuck_is_undone_by_the_verify_pass_itself(self):
        git, mark, head, status = self.stuck()
        self.age(mark)
        with open(mark) as f:
            lanes.pm_set(self.p, f.read().strip(), state="green")  # nothing else for the pass to do
        lanes._pm_pass(self.p, self.repo)
        self.assertFalse(os.path.exists(mark), "the runner frees main before its next merge, unasked")
        self.assertEqual((git("rev-parse", "HEAD"), git("status", "--porcelain")), (head, status))


class ParkedLaneRecover(test_lanes._LaneRepo):
    """T-7909. Exercise the real conflict park and the same recovery dispatch as the lead."""
    parked = test_lanes.RunnerLaneRedPark.parked

    def conflict(self, status="active"):
        tid, path, p = self.parked(kind="conflict", status=status, red="")
        b = c.find_brief(p, tid)
        b.meta["lane_stop_tip"] = self.git(path, "rev-parse", "HEAD").strip()
        c.save_brief(p, b)
        return tid, path, p

    def test_recover_on_a_parked_lane_with_no_builder_starts_its_fix_session(self):
        tid, path, p = self.conflict()
        tip = self.git(path, "rev-parse", "HEAD")
        out = self.fm("lane", "recover", tid).stdout
        self.assertEqual(out.count('subagent_type: "sampo:builder"'), 1, out)
        self.assertNotIn("lane", c.find_brief(p, tid).meta)
        self.assertEqual(self.git(self.repo, "rev-parse", f"foreman/{tid}"), tip)
        self.assertEqual(len(c.ledger_events(p, ["lane_resume"])), 1)

    def test_recover_on_a_lane_still_being_written_starts_nothing(self):
        tid, path, p = self.conflict()
        with open(os.path.join(path, "fresh.py"), "w") as f:
            f.write("y = 2\n")
        before = self.git(path, "status", "--porcelain")
        self.assertNotEqual(self.fm("lane", "recover", tid, check=False).returncode, 0)
        self.assertEqual(self.git(path, "status", "--porcelain"), before)
        self.assertEqual(c.ledger_events(p, ["lane_resume"]), [])

    def test_recover_on_a_lane_a_pilot_holds_starts_nothing_and_says_who(self):
        tid, path, p = self.conflict()
        b = c.find_brief(p, tid)
        b.meta["claude_starting"] = str(int(time.time()))
        c.save_brief(p, b)
        r = self.fm("lane", "recover", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pilot", r.stderr)
        self.assertTrue(os.path.isdir(path))
        self.assertEqual(c.ledger_events(p, ["lane_resume"]), [])

    def test_recover_on_a_blocked_parked_lane_names_the_unblock_instead_of_a_bare_refusal(self):
        tid, path, p = self.conflict(status="blocked")
        r = self.fm("lane", "recover", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"fm task unblock {tid}", r.stderr)
        self.assertTrue(os.path.isdir(path))

    def test_a_lead_claim_taken_after_the_park_check_still_protects_the_checkout(self):
        tid, path, p = self.conflict()
        stale = c.find_brief(p, tid)
        self.assertTrue(lanes._parked_free(p, stale))
        token = self.fm_json("lane", "claim", tid)["claim"]
        with self.assertRaises(c.PolicyError):
            lanes.resume(p, stale, self.repo, argparse.Namespace(force=None), unowned=True)
        self.assertTrue(os.path.isdir(path))
        self.assertTrue(c.find_brief(p, tid).meta["lead_claim"].endswith(token))

    def test_an_unreadable_process_record_cannot_authorize_recovery(self):
        tid, path, p = self.conflict()
        b = c.find_brief(p, tid)
        for field in ("builder_proc", "worker_proc"):
            b.meta[field] = "broken"
            c.save_brief(p, b)
            self.assertNotEqual(self.fm("lane", "recover", tid, check=False).returncode, 0, field)
            self.assertTrue(os.path.isdir(path))
            b.meta.pop(field)

    def test_a_pilot_claim_during_preflight_wins_before_removal(self):
        tid, path, p = self.conflict()
        stale = c.find_brief(p, tid)

        def claim(lane, base="", why=None):
            b = c.find_brief(p, tid)
            b.meta["claude_starting"] = str(int(time.time()))
            c.save_brief(p, b)
            return []

        with mock.patch.object(lanes, "_marked_files", side_effect=claim), self.assertRaises(c.PolicyError):
            lanes.resume(p, stale, self.repo, argparse.Namespace(force=None), unowned=True)
        self.assertTrue(os.path.isdir(path))
        self.assertEqual(c.ledger_events(p, ["lane_resume"]), [])

    def test_a_fresh_edit_after_the_park_check_is_not_staged(self):
        tid, path, p = self.conflict()
        stale = c.find_brief(p, tid)
        self.assertTrue(lanes._parked_free(p, stale))
        tip = self.git(path, "rev-parse", "HEAD")
        with open(os.path.join(path, "work.py"), "a") as f:
            f.write("new = 2\n")
        before = self.git(path, "status", "--porcelain")
        with self.assertRaises(c.PolicyError):
            lanes.resume(p, stale, self.repo, argparse.Namespace(force=None), unowned=True)
        self.assertEqual(self.git(path, "status", "--porcelain"), before)
        self.assertEqual(self.git(path, "rev-parse", "HEAD"), tip)

    def test_a_replacement_checkout_is_not_recovered_for_the_original_task(self):
        tid, path, p = self.conflict()
        self.git(path, "checkout", "-qb", "different-work")
        r = self.fm("lane", "recover", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.git(path, "branch", "--show-current").strip(), "different-work")
        self.assertEqual(c.ledger_events(p, ["lane_resume"]), [])


class MergedHandClose(ForemanTestCase):
    """T-9304: a task whose own merge is on trunk, but never closed, keeps its status when its lane is removed: it is
    not put back to planned (where the runner would take it as the queue head), and its log says a hand close is left."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.lane = os.path.join(self.tmp, "lane-gone")  # no folder: remove() goes straight to the branch and the brief

    def active_lane_task(self):
        tid = self.fm_json("task", "new", "tidy the app", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                           "--step", "fix it")["id"]

        def set_active(x):
            x.meta["status"] = "active"
            x.meta["lane"] = self.lane
        cli.mutate(self.p, tid, set_active, None)
        return tid

    def commit_on_trunk(self, subject):
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty",
                        "-m", subject], check=True, capture_output=True)

    def test_a_merged_unclosed_task_whose_lane_is_removed_stays_out_of_planned_and_is_left_for_a_hand_close(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: tidy the app")  # its own merge is on trunk; nobody closed the task
        lanes.remove(self.p, c.find_brief(self.p, tid), self.repo)
        b = c.find_brief(self.p, tid)
        self.assertNotEqual(b.status, "planned", "a merged task is not queued again: the runner would take it as the head")
        self.assertEqual(b.status, "active", "its status is kept for the hand close")
        self.assertIn(f"left for a hand close {tid}", b.section("Log"), "the hand close is named on the brief's log")

    def test_an_unmerged_task_whose_lane_is_removed_goes_back_to_planned_as_before(self):
        tid = self.active_lane_task()
        lanes.remove(self.p, c.find_brief(self.p, tid), self.repo)
        self.assertEqual(c.find_brief(self.p, tid).status, "planned", "no merge on trunk: the old write stands")

    def test_a_hand_close_task_is_not_the_main_checkouts_active_task(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: tidy the app")
        lanes.remove(self.p, c.find_brief(self.p, tid), self.repo)
        self.assertIsNone(c.active_brief(c.load_briefs(self.p), None), "a lane-less active task of a merged brief is not "
                          "the main checkout's: the hand close is not an edit's focus")

    def test_resume_refuses_a_merged_task_before_it_touches_its_lane(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: tidy the app")
        b = c.find_brief(self.p, tid)
        with self.assertRaisesRegex(c.PolicyError, "hand close"):  # never built again, named as a hand close
            lanes._refuse_merged_resume(b, self.repo)  # the guard each way into resume() runs before any lane is touched
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "active", "the refusal changes nothing: the task keeps its status")
        self.assertEqual(b.meta.get("lane"), self.lane, "and its lane")
        self.assertNotIn("builder stopped", b.section("Log"), "no reset was written")

    def test_a_failed_trunk_read_refuses_rather_than_reading_nothing_merged(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: tidy the app")
        lanes._TRUNK_MERGES.clear()
        real = c._git

        def history_times_out(root, *args, **kw):  # git times out on the history read: "not merged" would re-queue the task
            if args[:1] == ("log",):
                return subprocess.CompletedProcess(args, 124, "", "timeout") if kw.get("proc") else ""
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=history_times_out):
            with self.assertRaisesRegex(c.PolicyError, "merge history"):
                lanes._merged_among(self.repo, [tid], strict=True)

    def test_the_trunk_history_is_read_once_per_trunk_sha(self):
        tid = self.active_lane_task()
        lanes._TRUNK_MERGES.clear()
        real = c._git
        reads = []

        def counted(root, *args, **kw):
            if args[:1] == ("log",):
                reads.append(args)
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=counted):
            self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), set())
            self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), set())
            self.assertEqual(len(reads), 1, "a second call at the same trunk sha reads nothing from the history again")
            self.commit_on_trunk(f"Merge {tid}: tidy the app")
            self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), {tid}, "a moved trunk is read again")
        self.assertEqual(len(reads), 2)

    def test_a_reverted_batch_member_cancels_older_close_credit_until_restored(self):
        from sampo import train
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: earlier pass")
        self.commit_on_trunk(f"Merge branch 'foreman/{tid}' into foreman/T-99999")
        member = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.commit_on_trunk(f"Take the second change out\n\nThis reverts commit {member}.")
        reversal = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.assertNotIn(tid, train._trunk_merged_ids(self.repo))
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), set())
        self.commit_on_trunk(f"Restore the second change\n\nThis reverts commit {reversal}.")
        self.assertTrue(train._trunk_merged_ids(self.repo)[tid])
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), {tid})

    def test_a_merge_undo_with_a_custom_subject_cancels_the_right_task(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: first attempt")
        landed = c._git(self.repo, "rev-parse", "HEAD").strip()
        self.commit_on_trunk(f'Revert "Merge T-99999: wrong label"\n\nThis reverts commit {landed}.')
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), set())
        self.commit_on_trunk(f"{tid}: planning note")
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), set())
        self.commit_on_trunk(f"Merge {tid}: first attempt")
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), {tid})

    def test_a_partial_history_never_enters_the_merge_cache(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: integrated")
        real = c._git
        lanes._TRUNK_MERGES.clear()

        def incomplete(root, *args, **kwargs):
            if args[0] == "log":
                return subprocess.CompletedProcess(args, 0, "incomplete record", "")
            return real(root, *args, **kwargs)

        with mock.patch.object(c, "_git", side_effect=incomplete):
            with self.assertRaisesRegex(c.PolicyError, "merge history"):
                lanes._merged_among(self.repo, [tid], strict=True)
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), {tid})

    def test_a_revert_cancels_only_the_merge_it_names(self):
        tid = self.active_lane_task()
        lanes._TRUNK_MERGES.clear()
        self.commit_on_trunk(f"Merge {tid}: tidy the app")
        self.commit_on_trunk(f'Revert "Merge T-7777: builds on {tid}"')  # a newer revert that only cites the merge
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), {tid}, "a revert of another merge is no cancel")
        self.commit_on_trunk(f'Revert "Merge {tid}: tidy the app"')  # a revert of its own merge cancels it
        self.assertEqual(lanes._merged_among(self.repo, [tid], strict=True), set())

    def test_a_trunk_read_that_fails_before_the_remove_leaves_the_lane_whole(self):
        tid = self.active_lane_task()
        with mock.patch.object(lanes, "_merged_among", side_effect=c.PolicyError("trunk unreadable; retry")):
            with self.assertRaisesRegex(c.PolicyError, "retry"):
                lanes.remove(self.p, c.find_brief(self.p, tid), self.repo)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.status, "active", "refused before anything changed")
        self.assertEqual(b.meta.get("lane"), self.lane, "the lane is still recorded")
        self.assertNotIn("lane removed", b.section("Log"))

    def test_a_hand_close_task_is_named_by_the_next_action_line(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: tidy the app")
        lanes.remove(self.p, c.find_brief(self.p, tid), self.repo)
        self.assertIn(tid, lanes.hand_close_line(c.load_briefs(self.p)),
                      "a lane-less hand close is named in sampo next, with its reason")

    def test_a_fix_round_suffix_is_no_merge_for_remove(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Fix the parser ({tid})")  # a commit naming the task, not its merge
        lanes.remove(self.p, c.find_brief(self.p, tid), self.repo)
        self.assertEqual(c.find_brief(self.p, tid).status, "planned", "only a Merge T-N: subject is the merge")

    def test_focus_on_another_task_does_not_pause_a_hand_close(self):
        tid = self.active_lane_task()
        self.commit_on_trunk(f"Merge {tid}: tidy the app")
        lanes.remove(self.p, c.find_brief(self.p, tid), self.repo)
        other = self.fm_json("task", "new", "another thing", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                             "--step", "fix it")["id"]
        self.fm("focus", other)
        self.assertEqual(c.find_brief(self.p, tid).status, "active", "focus pauses only the lane's own task, never a "
                         "hand close waiting in the main checkout")


class RecoverMergedOffTrunk(ForemanTestCase):
    """T-8355: train._run stamps a lane merged before its fast-forward, so a crash between the two leaves a stamp whose
    commits are not on trunk. sampo recover must not remove such a lane: it undoes the stamp (a lane_merge undone event,
    as train._run's failed fast-forward does) and the lane is an ordinary returned lane again. A stamp whose tip is on
    trunk is still removed. Git (lanes.landed), the removal and the brief writes are stubbed."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.on_trunk = False
        self.removed, self.events = [], []
        self.briefs = {"T-1": types.SimpleNamespace(id="T-1", status="doing", tier="sonnet",
                                                    meta={"builder": "builder-x", "lane": self.repo,
                                                          "lane_stop": f"merged {c.iso(time.time())}"})}
        stubs = (
            (lanes, "stop_causes", lambda p, briefs=None, fresh=False: {}),
            (c, "load_briefs", lambda p: list(self.briefs.values())),
            (c, "caller_is_lane", lambda: False),
            (lanes, "landed", lambda main, b, unknown=False: self.on_trunk),
            (lanes, "remove", self.remove_lane),
            (cli, "mutate", self.mutate),
            (lanepilot, "_awaiting", lambda p, main: []),
            (pilotsig, "_off", lambda p: False),
            (c, "host_strain", lambda **k: None),
        )
        for mod, name, fn in stubs:
            patch = mock.patch.object(mod, name, fn)
            patch.start()
            self.addCleanup(patch.stop)

    def remove_lane(self, p, b, main, **kw):
        self.removed.append(b.id)

    def mutate(self, p, tid, fn, event, data=None):
        self.events.append((tid, event, data))
        fn(self.briefs[tid])

    def test_a_stamp_whose_tip_is_off_trunk_is_not_removed_and_its_mark_is_undone(self):
        acts = dict(lanes.recover_apply(self.p, self.repo))
        self.assertEqual(self.removed, [], "a lane whose commits are not on trunk is not removed")
        self.assertEqual(self.events, [("T-1", "lane_merge", {"undone": True, "recover": True})],
                         "the stale merge mark is undone with a lane_merge undone event")
        lane_stop = self.briefs["T-1"].meta["lane_stop"]
        self.assertTrue(lane_stop.startswith("refused "), "the stamp no longer says merged: " + lane_stop)
        self.assertTrue(acts["T-1"].startswith("left: "), "the report says the lane is left, not removed: " + acts["T-1"])
        self.assertIn("not on trunk", acts["T-1"])

    def test_a_stamp_whose_tip_is_on_trunk_is_still_removed(self):
        self.on_trunk = True
        acts = dict(lanes.recover_apply(self.p, self.repo))
        self.assertEqual(self.removed, ["T-1"], "a merged lane whose commits are on trunk is removed as before")
        self.assertEqual(self.events, [], "no mark is undone for it")
        self.assertTrue(acts["T-1"].startswith("removed: "))


class DoneUnlandedSweep(RecoverFixture):
    """T-9679: a done task whose kept foreman/T-N branch never reached trunk. The sweep classifies each such branch
    against trunk (noop: its work is in trunk, the branch is deleted; adds: a clean merge, re-attached as its lane for the
    land; conflict: re-attached too, with a resolver line) and leaves a branch whose lane folder is still on disk alone."""

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              check=True, capture_output=True, text=True).stdout.strip()

    def write(self, path, text):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def branch_with(self, tid, name=None, text=None):
        """The kept branch of task tid: foreman/tid. No name: it stands at trunk's HEAD (no work of its own). Otherwise a
        worktree on it from trunk's HEAD commits `name`, then is removed: the branch stays, as a removal keeps it."""
        branch = f"foreman/{tid}"
        if name is None:
            self.git("branch", branch)
            return branch
        wt = os.path.join(self.tmp, f"wt-{tid}")
        self.git("worktree", "add", "-q", "-b", branch, wt)
        self.write(os.path.join(wt, name), text)
        self.git("add", name, cwd=wt)
        self.git("commit", "-q", "-m", f"{tid} work", cwd=wt)
        self.git("worktree", "remove", "--force", wt)
        return branch

    def done_task(self, title, make_branch):
        """A done task whose kept branch make_branch(tid) makes (the id is known only once the task exists)."""
        tid = self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                           "--step", "fix it")["id"]
        branch = make_branch(tid)

        def finish(x):
            x.meta["status"] = "done"
            x.meta["lane_branch"] = branch
        cli.mutate(self.p, tid, finish, None)
        return tid

    def setUp(self):
        super().setUp()
        self.write(os.path.join(self.repo, "f.txt"), "base\n")
        self.git("add", "f.txt")
        self.git("commit", "-q", "-m", "base")
        # the three kinds, branched from the same base before trunk moves on
        self.noop = self.done_task("nothing new", lambda tid: self.branch_with(tid))
        self.adds = self.done_task("adds a file", lambda tid: self.branch_with(tid, "add.txt", "new\n"))
        self.conflict = self.done_task("edits f", lambda tid: self.branch_with(tid, "f.txt", "branch\n"))
        self.write(os.path.join(self.repo, "f.txt"), "trunk\n")
        self.git("commit", "-q", "-am", "trunk moves on")

    def test_the_sweep_classifies_each_kept_branch_as_noop_adds_or_conflict(self):
        rows = {r["id"]: r["kind"] for r in recover.done_unlanded(self.p, self.repo)}
        self.assertEqual(rows, {self.noop: "noop", self.adds: "adds", self.conflict: "conflict"})

    def test_a_merge_git_could_not_make_is_unreadable_and_no_conflict(self):
        tip, real = self.git("rev-parse", f"foreman/{self.conflict}"), lanes._git
        self.assertEqual(recover._classify(self.repo, tip), "conflict")
        for code in (1, 127, 128):
            def git(root, *args, code=code, **kw):
                if args[:1] == ("merge-tree",):
                    return subprocess.CompletedProcess(["git", *args], code, "", "merge: not something we can merge")
                return real(root, *args, **kw)
            with self.subTest(code=code), mock.patch.object(lanes, "_git", git):
                self.assertEqual(recover._classify(self.repo, tip), "unreadable")

    def lane_task(self, title, commit=None, dirty=False):
        """A done task whose lane folder is on disk: a worktree on its kept branch from trunk, with one commit when
        commit is named, or one uncommitted file when dirty."""
        tid = self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                           "--step", "fix it")["id"]
        branch = f"foreman/{tid}"
        wt = os.path.join(self.tmp, f"lane-{tid}")
        self.git("worktree", "add", "-q", "-b", branch, wt)
        if commit:
            self.write(os.path.join(wt, commit), "lane work\n")
            self.git("add", commit, cwd=wt)
            self.git("commit", "-q", "-m", f"{tid} work", cwd=wt)
        if dirty:
            self.write(os.path.join(wt, "scratch.txt"), "not committed\n")

        def finish(x):
            x.meta["status"] = "done"
            x.meta["lane_branch"] = branch
            x.meta["lane"] = wt
        cli.mutate(self.p, tid, finish, None)
        return tid

    def test_a_lane_on_disk_with_unlanded_commits_is_set_back_to_verifying_in_it(self):  # T-13909
        landed = self.lane_task("lane whose work is on trunk")
        unlanded = self.lane_task("lane with a commit", commit="lane.txt")
        dirty = self.lane_task("lane with only a scratch file", dirty=True)
        rows = {r["id"]: r["kind"] for r in recover.done_unlanded(self.p, self.repo)}
        self.assertEqual({rows[landed], rows[unlanded], rows[dirty]}, {"left", "left_work"})
        self.assertEqual(rows[unlanded], "left_work")
        self.assertEqual(rows[landed], "left")
        self.assertEqual(rows[dirty], "left")
        out = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        held = c.find_brief(self.p, unlanded)
        self.assertEqual(held.status, "verifying")
        self.assertTrue(os.path.isdir(held.meta["lane"]), "the lane folder stays where it is")
        self.assertEqual(out[unlanded]["kind"], "left_work")
        self.assertIn("set back to verifying", out[unlanded]["text"])
        self.assertEqual(c.find_brief(self.p, landed).status, "done")
        self.assertEqual(c.find_brief(self.p, dirty).status, "done")

    def test_a_ref_to_a_missing_commit_and_a_corrupt_ref_are_named_apart(self):  # T-14082: two wordings, neither skipped
        from types import SimpleNamespace
        b = SimpleNamespace(id="T-7", status="done", path=None, meta={})
        ref = self.git("rev-parse", "--git-path", "refs/heads/foreman/T-7", cwd=self.repo)
        os.makedirs(os.path.dirname(os.path.join(self.repo, ref)), exist_ok=True)
        with open(os.path.join(self.repo, ref), "w") as f:  # a well-formed SHA that no object in this repository has
            f.write("0123456789abcdef0123456789abcdef01234567\n")
        with mock.patch.object(lanes, "_kept_branches", return_value=["foreman/T-7"]):
            missing, = recover.done_unlanded(self.p, self.repo, briefs=[b])
        self.assertEqual((missing["kind"], missing["branch"]), (recover.UNREADABLE, "foreman/T-7"))
        self.assertIn("commit object is missing", missing["text"])
        with mock.patch.object(lanes, "_kept_branches", return_value=["foreman/T-7"]), \
                mock.patch.object(lanes, "_ref_state", return_value="corrupt"):
            corrupt, = recover.done_unlanded(self.p, self.repo, briefs=[b])
        self.assertIn("is corrupt (its ref file is empty or unreadable)", corrupt["text"])

    def test_noop_is_deleted_adds_and_conflict_are_reattached_as_lanes(self):
        rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertNotIn(f"foreman/{self.noop}", self.git("branch", "--list", "foreman/*"),
                         "a no-op branch is deleted")
        self.assertIn("deleted", rows[self.noop]["text"])
        for tid in (self.adds, self.conflict):
            b = c.find_brief(self.p, tid)
            self.assertEqual(b.status, "verifying", "a re-attached lane is queued for the land")
            self.assertTrue(os.path.isdir(b.meta["lane"]), "the lane folder is made again from the kept branch")
            self.assertEqual(b.meta["lane_branch"], f"foreman/{tid}")
            self.assertIn(b.meta["lane"], self.git("worktree", "list"))
        self.assertIn("resolver", rows[self.conflict]["text"], "a conflict says a resolver is needed in its lane")
        self.assertNotIn("resolver", rows[self.adds]["text"])

    def stale_noop(self, change):
        branch = f"foreman/{self.noop}"
        old = self.git("rev-parse", branch)
        classify = recover._classify

        def race(main, tip):
            kind = classify(main, tip)
            if tip == old:
                change(branch)
            return kind

        with mock.patch.object(recover, "_classify", race):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertIn(branch, self.git("branch", "--list", branch))
        self.assertEqual(rows[self.noop]["kind"], "unreadable")

    def test_the_sweep_keeps_a_new_commit_on_an_old_noop_branch(self):
        self.stale_noop(lambda branch: self.git("branch", "-f", branch, f"foreman/{self.adds}"))

    def test_the_sweep_keeps_the_branch_of_a_reopened_task(self):
        self.stale_noop(lambda branch: cli.mutate(self.p, self.noop, lambda x: x.meta.update(status="planned"), None))

    def test_the_sweep_keeps_a_noop_branch_checked_out_in_another_worktree(self):
        self.stale_noop(lambda branch: self.git("worktree", "add", "-q", os.path.join(self.tmp, "active"), branch))

    def test_the_sweep_keeps_a_tree_equivalent_branch_without_ancestry(self):
        branch = f"foreman/{self.adds}"
        self.git("merge", "--squash", branch)
        self.git("commit", "-qm", "equivalent")
        rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertIn(branch, self.git("branch", "--list", branch))
        self.assertIn("ancestry", rows[self.adds]["text"])

    def test_a_noop_whose_work_left_trunk_is_preserved(self):
        # Remove an old branch's unique content from the checkout used by the sweep.
        self.git("checkout", "-qb", "temp", "HEAD~1")
        self.write(os.path.join(self.repo, "fresh.txt"), "landed\n")
        self.git("add", "fresh.txt")
        self.git("commit", "-qm", "landed")
        self.git("branch", "-f", f"foreman/{self.noop}", "HEAD")
        self.git("checkout", "-q", "-")
        self.git("merge", "--no-ff", "-qm", "landed", "temp")
        self.stale_noop(lambda branch: self.git("reset", "--hard", "HEAD^1"))

    def test_a_binding_that_names_another_tasks_branch_is_left_alone(self):
        """T-9679 dry run on the live project: a done task bound to foreman/T-<other> (its own branch absent) must not
        re-attach that branch as its lane: the other task's work would land under this one."""
        stale = self.done_task("bound to another task", lambda tid: f"foreman/{self.adds}")
        rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[stale]["kind"], "other")
        self.assertIn("not this task's own branch", rows[stale]["text"])
        self.assertEqual(c.find_brief(self.p, stale).status, "done")
        self.assertFalse(c.find_brief(self.p, stale).meta.get("lane"))
        self.assertEqual(c.find_brief(self.p, self.adds).meta.get("lane_branch"), f"foreman/{self.adds}")

    def test_a_branch_whose_lane_folder_is_still_on_disk_is_left_alone(self):
        live = os.path.join(self.tmp, "still-here")
        os.makedirs(live)

        def hold(x):
            x.meta["lane"] = live
        cli.mutate(self.p, self.adds, hold, None)
        rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[self.adds]["kind"], "left")
        self.assertIn("still on disk", rows[self.adds]["text"])
        self.assertEqual(c.find_brief(self.p, self.adds).status, "done")

    def test_a_lane_caller_cannot_sweep_but_a_dry_run_still_reads(self):
        """Review finding (T-9679): the sweep changes trunk's branches and task states, so a builder's lane never runs it."""
        with mock.patch.object(c, "caller_is_lane", lambda: True):
            with self.assertRaises(c.PolicyError):
                recover.sweep_done(self.p, self.repo)
            rows = {r["id"]: r["kind"] for r in recover.sweep_done(self.p, self.repo, apply=False)}
        self.assertEqual(rows, {self.noop: "noop", self.adds: "adds", self.conflict: "conflict"})
        self.assertIn(f"foreman/{self.noop}", self.git("branch", "--list", "foreman/*"), "nothing was deleted")
        self.assertEqual(c.find_brief(self.p, self.adds).status, "done", "nothing was re-attached")

    def test_a_binding_to_a_branch_that_is_not_the_tasks_is_never_deleted(self):
        """Review finding (T-9679): a merged release branch named by a binding is another's work: never this task's no-op."""
        self.git("branch", "release/x", "HEAD")
        stale = self.done_task("bound to a release branch", lambda tid: "release/x")
        rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[stale]["kind"], "other")
        self.assertIn("release/x", self.git("branch", "--list", "release/x"), "the branch is not deleted")

    def test_a_tag_with_a_tasks_branch_name_does_not_shadow_the_branch(self):
        """Review finding (T-9679): git resolves a tag before a head, so a same-named tag must not classify the branch."""
        self.git("tag", f"foreman/{self.adds}", "HEAD")
        rows = {r["id"]: r["kind"] for r in recover.done_unlanded(self.p, self.repo)}
        self.assertEqual(rows[self.adds], "adds", "the tip read is the branch's, not the tag's")

    def test_corrupt_briefs_never_delete_or_reattach_and_later_rows_still_run(self):
        paths = {tid: c.find_brief(self.p, tid).path for tid in (self.noop, self.adds)}
        old = {tid: self.git("rev-parse", f"foreman/{tid}") for tid in paths}
        classify = recover.done_unlanded

        def corrupt(*a, **kw):
            rows = classify(*a, **kw)
            for path in paths.values():
                self.write(path, "private broken content")
            return rows
        with mock.patch.object(recover, "done_unlanded", corrupt):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        for tid, path in paths.items():
            self.assertEqual(rows[tid]["kind"], "unreadable")
            self.assertIn("brief", rows[tid]["text"])
            self.assertNotIn("private", rows[tid]["text"])
            self.assertEqual(self.git("rev-parse", f"foreman/{tid}"), old[tid])
            self.assertFalse(os.path.exists(os.path.join(self.repo + ".lanes", tid)))
            with open(path) as f:
                self.assertEqual(f.read(), "private broken content")
        self.assertEqual(c.find_brief(self.p, self.conflict).status, "verifying")
        # The next dry run must still surface those unreadable tasks without touching either branch.
        dry = {r["id"]: r for r in recover.sweep_done(self.p, self.repo, apply=False)}
        for tid in paths:
            self.assertEqual(dry[tid]["kind"], "unreadable")
            self.assertIsNone(dry[tid]["branch"])

    def test_damaged_identity_on_the_second_read_cannot_redirect_recovery(self):
        path = c.find_brief(self.p, self.adds).path
        with open(path) as f:
            text = f.read()
        classify = recover.done_unlanded

        def replace(*a, **kw):
            rows = classify(*a, **kw)
            self.write(path, text.replace(f"id: {self.adds}", "id: T-9898", 1))
            return rows
        with mock.patch.object(recover, "done_unlanded", replace):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[self.adds]["kind"], "unreadable")
        for tid in (self.adds, "T-9898"):
            self.assertFalse(os.path.exists(os.path.join(self.repo + ".lanes", tid)))
        self.assertEqual(c.find_brief(self.p, self.conflict).status, "verifying")

    def test_corruption_during_setup_preserves_unbound_work_and_continues(self):
        brief = c.find_brief(self.p, self.adds).path

        def damage(main, step, path):
            if step == "lane_setup" and os.path.basename(path) == self.adds:
                self.write(os.path.join(path, "pending.txt"), "still here")
                self.write(brief, "---\nprivate")
        with mock.patch.object(lanes, "_automation_step", damage):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[self.adds]["kind"], "unreadable")
        self.assertIn("checkout", rows[self.adds]["text"])
        with open(os.path.join(self.repo + ".lanes", self.adds, "pending.txt")) as f:
            self.assertEqual(f.read(), "still here")
        self.assertFalse(any(e["task"] == self.adds for e in c.ledger_events(self.p, ["lane_reattach"])))
        self.assertEqual(c.find_brief(self.p, self.conflict).status, "verifying")

    def test_the_first_read_rejects_a_corrupt_identity_without_classifying_its_branch(self):
        path = c.find_brief(self.p, self.adds).path
        with open(path) as f:
            body = f.read()
        self.write(path, body.replace(f"id: {self.adds}", "id: T-9898", 1))
        rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo, apply=False)}
        self.assertNotIn("T-9898", rows)
        self.assertEqual(rows[self.adds]["kind"], "unreadable")
        self.assertIsNone(rows[self.adds]["branch"])

    def test_a_brief_that_vanishes_mid_sweep_is_named_not_crashed_on(self):
        with mock.patch.object(c, "find_brief", lambda p, tid: None):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[self.adds]["kind"], "unreadable")
        self.assertIn("its brief is gone", rows[self.adds]["text"])

    def test_an_unchanged_binding_to_a_missing_folder_can_be_recovered(self):
        cli.mutate(self.p, self.adds, lambda x: x.meta.update(lane=os.path.join(self.tmp, "old-folder")), None)
        rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[self.adds]["kind"], "adds")
        fresh = c.find_brief(self.p, self.adds)
        self.assertEqual(fresh.status, "verifying")
        self.assertTrue(os.path.isdir(fresh.meta["lane"]))

    def test_a_brief_reopened_after_the_sweep_read_it_is_not_set_back_to_verifying(self):  # T-12323: checked under the lock
        real_new = lanes._new_lane

        def reopen_then_lane(p, b, main, branch, *a, **k):  # the reopen lands between the sweep's read and its re-attach
            cli.mutate(self.p, self.adds, lambda x: x.meta.__setitem__("status", "planned"), None)
            return real_new(p, b, main, branch, *a, **k)
        with mock.patch.object(lanes, "_new_lane", reopen_then_lane):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertFalse(c.find_brief(self.p, self.adds).meta.get("lane"), "do not bind a stale lane to the new plan")
        self.assertEqual(c.find_brief(self.p, self.adds).status, "planned", "a reopened task keeps its status")
        self.assertIn("reopened", rows[self.adds]["text"])
        self.assertNotEqual(rows[self.adds]["kind"], "adds")
        self.assertNotIn(f"branch refs/heads/foreman/{self.adds}", self.git("worktree", "list", "--porcelain"))

    def after_classification(self, change):
        target = self.git("rev-parse", f"foreman/{self.adds}")
        classify = recover._classify

        def race(main, tip):
            kind = classify(main, tip)
            if tip == target:
                change()
            return kind

        with mock.patch.object(recover, "_classify", race):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[self.adds]["kind"], "unreadable")
        self.assertNotIn(f"branch refs/heads/foreman/{self.adds}", self.git("worktree", "list", "--porcelain"))
        self.assertEqual(c.find_brief(self.p, self.adds).status, "done")

    def test_the_kept_binding_changed_before_the_sweeps_second_read(self):
        self.after_classification(lambda: cli.mutate(self.p, self.adds, lambda x: x.meta.update(kept_branch="other"), None))
        self.assertEqual(c.find_brief(self.p, self.adds).meta["kept_branch"], "other")

    def test_a_reopen_and_second_close_are_a_new_decision(self):
        def reopen():
            for status in ("planned", "done"):
                cli.mutate(self.p, self.adds, lambda x: x.meta.update(status=status), None)
        self.after_classification(reopen)

    def test_the_branch_tip_changed_before_the_sweeps_second_read(self):
        self.after_classification(lambda: self.git("branch", "-f", f"foreman/{self.adds}", "HEAD"))

    def test_a_rewrite_during_setup_keeps_the_unbound_checkout_and_the_new_brief(self):
        def setup(main, step, path):
            if step == "lane_setup" and os.path.basename(path) == self.adds:
                cli.mutate(self.p, self.adds, lambda x: x.append_log("new decision"), None)
                self.write(os.path.join(path, "work.txt"), "unpublished")
        with mock.patch.object(lanes, "_automation_step", setup):
            rows = {r["id"]: r for r in recover.sweep_done(self.p, self.repo)}
        self.assertEqual(rows[self.adds]["kind"], "unreadable")
        self.assertIn("unbound", rows[self.adds]["text"])
        fresh = c.find_brief(self.p, self.adds)
        self.assertFalse(fresh.meta.get("lane"))
        self.assertIn("new decision", fresh.section("Log"))
        self.assertTrue(os.path.isfile(os.path.join(self.repo + ".lanes", self.adds, "work.txt")))

    def test_done_from_a_builder_is_refused_and_changes_nothing(self):
        before = self.git("branch", "--list", "foreman/*")
        with self.assertRaisesRegex(c.PolicyError, "a builder's lane can't run it"):
            self.run_done(builder=True)
        self.assertEqual(self.git("branch", "--list", "foreman/*"), before)

    def run_done(self, dry=False, builder=False):
        """cmd_recover as the CLI runs it with --done (and --dry): the (data, text) each cli.out call is given, in order.
        Who calls is said here: the suite may run from a lane's folder or session, which is a builder."""
        seen = []
        args = types.SimpleNamespace(release=None, json=False, done=True, dry=dry)
        with mock.patch.object(cli, "resolve", lambda a: self.p), \
                mock.patch.object(c, "caller_is_lane", lambda: False), \
                mock.patch.object(c, "caller_is_builder", lambda *a, **kw: builder), \
                mock.patch.object(c, "main_worktree", lambda root: self.repo), \
                mock.patch.object(cli, "out", lambda a, data, text: seen.append((data, text))):
            recover.cmd_recover(args)
        return seen

    def test_done_through_the_cli_applies_the_sweep_and_reports_its_rows(self):
        seen = self.run_done()
        self.assertEqual(len(seen), 1)
        data, text = seen[0]
        self.assertEqual({r["id"]: r["kind"] for r in data["done"]},
                         {self.noop: "noop", self.adds: "adds", self.conflict: "conflict"})
        self.assertNotIn("would be", text, "without --dry the sweep changes things")
        self.assertNotIn(f"foreman/{self.noop}", self.git("branch", "--list", "foreman/*"), "the no-op branch is deleted")
        self.assertEqual(c.find_brief(self.p, self.adds).status, "verifying", "the adds lane is re-attached")

    def test_dry_through_the_cli_says_what_it_would_do_and_changes_nothing(self):
        """T-9679 wiring: --dry reads the sweep (the text says 'would be') and leaves trunk's branches and the tasks alone."""
        seen = self.run_done(dry=True)
        self.assertEqual(len(seen), 1)
        data, text = seen[0]
        rows = {r["id"]: r for r in data["done"]}
        self.assertIn("would be deleted", rows[self.noop]["text"])
        self.assertIn("would be re-attached", rows[self.adds]["text"])
        self.assertIn("would be", text)
        self.assertIn(f"foreman/{self.noop}", self.git("branch", "--list", "foreman/*"), "nothing is deleted")
        self.assertEqual(c.find_brief(self.p, self.adds).status, "done", "nothing is re-attached")

    def test_dry_says_a_lane_would_be_set_back_not_that_it_was(self):  # T-13909: the dry run changes nothing
        from unittest import mock
        row = {"id": "T-9", "kind": recover.LEFT_WORK,
               "text": "T-9: lane /x holds work trunk lacks: set back to verifying in that lane"}
        with mock.patch.object(recover, "done_unlanded", return_value=[row]):
            rows = recover.sweep_done(self.p, self.repo, apply=False)
        self.assertIn("would be set back to verifying", rows[0]["text"])

    def test_dry_alone_is_refused_and_never_runs_a_recovery(self):
        """Review finding (T-9679): --dry names the sweep only; without --done it must not fall through to a live recover."""
        args = types.SimpleNamespace(release=None, json=False, done=False, dry=True)
        with mock.patch.object(recover, "recover", lambda p: self.fail("a live recovery ran")):
            with self.assertRaises(cli.UsageError):
                recover.cmd_recover(args)
        self.assertIn(f"foreman/{self.noop}", self.git("branch", "--list", "foreman/*"), "nothing is deleted")


class PruneOlderBoot(RecoverFixture):
    """T-8166 (T-8150's gap): an older boot's journal records are recovery's input, so a journal() call in a new boot must
    keep them; recover's sweep removes every older-boot record once it has read them; this boot's dead record is pruned
    at once and its live one stays."""

    def test_prune_keeps_older_boot_records_for_recovery_and_prunes_this_boots_dead_one(self):  # T-8166
        boot = "22222222-new-boot"
        dead = subprocess.Popen(["true"])
        dead.wait()
        old = self.old_entry("run", ("run", "--max", "1"), name="old")
        gone = self.old_entry("run", ("run", "--max", "2"), boot=boot, name="dead", pid=dead.pid)
        live = self.old_entry("lane", ("lane", "land"), boot=boot, name="live", pid=os.getpid())
        with recover.journal(self.p, "run", ["run"]):
            self.assertTrue(os.path.exists(old), "an older boot's record is what recover restarts from: not pruned here")
            self.assertFalse(os.path.exists(gone), "this boot's dead record is pruned")
            self.assertTrue(os.path.exists(live), "this boot's live record stays")

    def test_recover_removes_every_older_boot_record_once_it_has_read_them(self):  # T-8166
        a = self.old_entry(name="a")
        b = self.old_entry(name="b")  # the same job journaled twice: restarted once, both records go
        other = self.old_entry("run", ("run", "--max", "1"), name="c")
        with mock.patch.object(recover, "spawn", lambda p, e: 4242):
            recover.recover(self.p)
        self.assertFalse(any(os.path.exists(x) for x in (a, b, other)))


class Orphan(ForemanTestCase):
    """T-6218: a resume of a recovered lane whose worktree is gone refuses its waits (a cited file an open task's unlanded
    commit adds, a helper only an unlanded lane defines, and the big-task wait with no branch yet) in the preflight, before
    resume resets the task or removes anything. Otherwise builder_brief refuses after the lane is gone and leaves an orphan
    branch."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.gone = os.path.join(self.tmp, "gone-lane")  # the worktree was removed: the path does not exist
        self.b = types.SimpleNamespace(id="T-6001", status="planned", tier="M", title="Fix", meta={
            "lane": self.gone, "scope": ["plugin/x.py"], "depends_on": []}, section=lambda n: "Edit plugin/x.py.")
        self.patches = [
            # builder_brief is what refuses after the reset today: stubbed to refuse the same way, so the ordering is the test
            mock.patch.object(lanes, "builder_brief", self.refuse_after_reset),
            mock.patch.object(lanes, "_brief_gaps", lambda p, b: []),
            mock.patch.object(lanes, "_resume_capacity", lambda p, b, args: None),
            mock.patch.object(c, "load_briefs", lambda p, **kw: [self.b]),
            mock.patch.object(c, "find_brief", lambda p, tid: self.b),
            mock.patch.object(c, "held_elsewhere", lambda b: False),  # the fake lane is no one's work in progress
            mock.patch.object(c, "main_worktree", lambda root: self.repo),
            mock.patch.object(lanes, "symbol_held", lambda p, root, base, b: []),
        ]
        for patch in self.patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.mutated = []
        mut = mock.patch.object(cli, "mutate", lambda *a, **k: self.mutated.append(a))
        mut.start()
        self.addCleanup(mut.stop)

    def refuse_after_reset(self, *a, **k):
        raise c.PolicyError("builder_brief refused after the reset")

    def resume(self):
        return lanes.resume(self.p, self.b, self.repo, argparse.Namespace(force=None), ended=True,
                            recover={"cause": "no_report", "attempt": 1, "agent_stopped": False}, after="")

    def test_a_cited_file_an_unlanded_task_adds_is_refused_before_the_reset(self):
        held = [("plugin/x.py", "T-6002", "foreman/T-6002")]
        with mock.patch.object(lanes, "cited_missing", lambda p, root, base, b: (held, [])), \
                self.assertRaises(c.PolicyError) as got:
            self.resume()
        self.assertIn("T-6002", str(got.exception))
        self.assertEqual(self.mutated, [], "nothing is reset: the lane and the task stay as they were")

    def test_a_big_task_wait_with_no_branch_is_refused_before_the_reset(self):
        anchor = types.SimpleNamespace(id="T-6000")
        with mock.patch.object(lanes, "cited_missing", lambda p, root, base, b: ([], [])), \
                mock.patch("sampo.big.anchor", lambda p, b, by_id=None: anchor), \
                mock.patch("sampo.big.unmet", lambda p, kid, up, by_id=None: ["T-6003"]), \
                mock.patch("sampo.big.why_waits", lambda p, up, ids, by_id=None: ["T-6003 is open"]), \
                self.assertRaises(c.PolicyError) as got:
            self.resume()
        self.assertIn("T-6003", str(got.exception))
        self.assertEqual(self.mutated, [], "nothing is reset: the big-task wait is read before the lane goes")

    def test_a_stacked_wait_on_a_building_lane_with_no_branch_is_refused_before_the_reset(self):
        self.b.meta["depends_on"] = ["T-6004"]
        with mock.patch.object(lanes, "cited_missing", lambda p, root, base, b: ([], [])), \
                mock.patch.object(lanes, "stack_base", lambda p, b, briefs: (None, ["T-6004"], [], [])), \
                self.assertRaises(c.PolicyError) as got:
            self.resume()
        self.assertIn("T-6004", str(got.exception))
        self.assertEqual(self.mutated, [], "nothing is reset: the stacked wait is read before the lane goes")

    def test_a_helper_only_an_unlanded_lane_defines_is_refused_before_the_reset(self):  # T-5808, as builder_brief
        sym = [("helper_fn", "T-6005")]
        with mock.patch.object(lanes, "cited_missing", lambda p, root, base, b: ([], [])), \
                mock.patch.object(lanes, "symbol_held", lambda p, root, base, b: sym), \
                self.assertRaises(c.PolicyError) as got:
            self.resume()
        self.assertIn("T-6005", str(got.exception))
        self.assertEqual(self.mutated, [], "nothing is reset: the symbol wait is read before the lane goes")


class RecoverReflection(unittest.TestCase):  # T-14188: a recovery brief names the newest failed run and asks for a reflection
    def test_a_recovered_task_with_a_failed_run_carries_its_error_and_the_prompt(self):
        from types import SimpleNamespace as N
        from sampo import lanes
        ev = ["`sampo task finish T-1` → exit 0", "`sampo task evidence T-1 --run pytest` → ✗ exit 1: FAILED test_x",
              "`sampo lane list` → exit 0"]
        out = lanes._with_failed_run(N(evidence=lambda: ev), "The previous builder stalled.")
        self.assertIn("The previous builder stalled.", out)
        self.assertIn("FAILED test_x", out)  # the newest failed run, not the older one or the passing ones
        self.assertIn("reflect in three lines: what failed, why, and what to change", out)

    def test_a_recovered_task_with_no_failed_run_gets_its_text_back_unchanged(self):
        from types import SimpleNamespace as N
        from sampo import lanes
        self.assertEqual(lanes._with_failed_run(N(evidence=lambda: ["`x` → exit 0"]), "Stalled."), "Stalled.")
        self.assertEqual(lanes._with_failed_run(N(evidence=lambda: []), ""), "")


if __name__ == "__main__":
    unittest.main()
