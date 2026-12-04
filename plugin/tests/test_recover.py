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


class Recover(RecoverFixture):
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

    def test_an_out_of_range_pid_is_not_alive_and_does_not_raise(self):
        """T-7999: os.kill raises OverflowError past the C int range; a record holding such a pid names no process, and
        journal() (which prunes the running/ records) must neither raise on it nor keep the record."""
        boot = "22222222-new-boot"
        huge = self.old_entry("run", ("run", "--max", "1"), boot=boot, name="huge", pid=2 ** 70)
        with recover.journal(self.p, "run", ["run"]):
            self.assertFalse(os.path.exists(huge), "a record whose pid is out of range is pruned, not kept")
        self.assertFalse(recover._alive(2 ** 70))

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
        self.assertFalse(os.path.isdir(path), "the lane was taken back")
        with open(json.loads(r.stdout)["path"], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("git merge", text, "the builder merges main in itself and resolves the clash")
        self.assertNotIn("fm-resolver", text, "a conflicted lane is removed by resume: the resolver agent doesn't expect that")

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
        self.assertFalse(os.path.isdir(path))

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
        self.assertFalse(os.path.isdir(path), "recovered: the lane is taken back")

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


class RecoverApplies(ForemanTestCase):
    """T-6387: sampo recover finishes every lane itself, with no lead. A merged lane is removed; a lane that ended with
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
        return types.SimpleNamespace(id=tid, status="doing", tier="sonnet",
                                     meta={"builder": "builder-x", "lane": self.repo, **meta})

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
        fn(self.briefs[tid])

    def sweep(self, p):
        self.sweeps.append(1)
        return self.sweep_result

    def apply(self):
        return lanes.recover_apply(self.p, self.repo)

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

        with mock.patch.object(lanes, "_headless_spawn", self.real_spawn), \
                mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane: "dontAsk"), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: None):
            self.apply()
        self.assertEqual(len(calls), 1, "one headless launch, for the stopped builder only")
        argv, kw = calls[0]
        self.assertIn("claude", argv)
        self.assertIn("-p", argv)
        self.assertEqual(argv[argv.index("--agent") + 1], lanepilot.FIX_AGENT)
        self.assertIn("Read /audits/T-3.builder.md", " ".join(argv), "the launch reads its own brief")
        self.assertEqual(argv[argv.index("--output-format") + 1], "json",
                         "T-8697: one json result carries the subtype; no message stream is kept in the log")
        self.assertNotIn("--verbose", argv)
        if shutil.which("setpriv"):  # T-8697 review: claude dies with its sh wrapper, never orphaned past the kill
            self.assertEqual(argv[argv.index("setpriv"):argv.index("setpriv") + 4], ["setpriv", "--pdeathsig", "KILL", "--"])
        self.assertIn(lanes.HEADLESS_EXIT_SCRIPT, argv, "the shell wrapper writes the exit status after claude")
        cmd = argv[argv.index(lanes.HEADLESS_EXIT_SCRIPT) + 2:]
        cmd = cmd[4:] if cmd[0] == "setpriv" else cmd
        self.assertEqual(cmd[0], "claude", "the wrapper runs claude as its command, not as $0")
        self.assertEqual(kw["cwd"], self.repo, "the launch runs in the lane's worktree")

    def test_a_launch_that_does_not_start_leaves_one_line_and_the_sweep_still_runs(self):
        def missing(p, b, path, brief):
            raise FileNotFoundError(2, "No such file or directory", path)

        with mock.patch.object(lanes, "_headless_spawn", missing):
            acts = dict(self.apply())
        self.assertTrue(acts["T-3"].startswith("left: the headless launch did not start"), acts["T-3"])
        self.assertEqual(self.sweeps, [1], "the pilot's sweep still runs after a launch that did not start")

    def test_paused_launches_nothing_and_says_why_in_one_line(self):
        self.off = True
        acts = dict(self.apply())
        self.assertEqual((self.recovered, self.spawned, self.sweeps), ([], [], []), "no lane is taken or launched")
        self.assertEqual(self.removed, [], "pause stops the merged lane's removal too (T-6387 review)")
        for tid in ("T-1", "T-2", "T-3", "T-4"):
            self.assertIn("paused", acts[tid])
            self.assertNotIn("\n", acts[tid])
        self.assertNotIn("builder_returned", self.briefs["T-2"].meta)

    def test_a_busy_project_lock_on_a_hand_off_is_one_line_and_the_rest_still_run(self):
        def busy(p, tid, fn, event, data=None):
            if event == "recover_handoff":
                raise c.LockTimeout("lock busy")
            fn(self.briefs[tid])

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
        self.assertIn("load gate", acts["T-3"])
        self.assertNotIn("builder_returned", self.briefs["T-2"].meta)

    def test_the_load_gate_is_read_before_each_launch_so_a_launch_that_loads_the_host_holds_the_next(self):
        # T-6387 self-review: one read before the first launch is not enough: the next launch reads the gate again
        self.causes = {"T-2": ("no_report", ""), "T-3": ("uncommitted", ""), "T-4": ("uncommitted", "")}
        with mock.patch.object(c, "host_strain", side_effect=[None, None, "the host is loaded: load 40 over its 16 CPUs"]):
            acts = dict(self.apply())
        self.assertEqual((self.recovered, self.spawned), (["T-3"], ["T-3"]))
        self.assertIn("load gate", acts["T-4"])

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


class RecoverAppliesHeadless(ForemanTestCase):
    """T-6387 review: a relaunched builder starts as claude -p as the fm-builder agent in its lane. Under bypassPermissions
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

        b = types.SimpleNamespace(id="T-3", meta={})
        with mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane: mode), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: None):
            pid = lanes._headless_spawn(self.p, b, self.repo, "/audits/T-3.builder.md")
        self.assertEqual(pid, 4242)
        self.assertEqual(len(calls), 1, "one run starts")
        return calls[0]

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
        def busy(p, tid, fn, event, data=None):
            raise c.LockTimeout("lock busy")

        real_popen = subprocess.Popen
        started = []

        def fake_popen(argv, **kw):
            if "--agent" not in argv:
                return real_popen(argv, **kw)
            started.append(mock.Mock(pid=4242))
            return started[-1]

        b = types.SimpleNamespace(id="T-3", meta={})
        with mock.patch.object(subprocess, "Popen", fake_popen), \
                mock.patch.object(lanepilot, "_fix_mode", lambda lane: "dontAsk"), \
                mock.patch.object(pilotsig, "_unmerged", lambda lane: False), \
                mock.patch.object(bus, "_proc", lambda pid: (1, "start")), mock.patch.object(bus, "host_id", lambda: "h"), \
                mock.patch.object(cli, "mutate", busy), mock.patch.object(lanes.killsafe, "killpg") as killpg:
            with self.assertRaises(c.PolicyError) as cm:
                lanes._headless_spawn(self.p, b, self.repo, "/audits/T-3.builder.md")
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
        root = os.path.dirname(c.PLUGIN_ROOT)
        ref = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", "foreman/build^{commit}"],
                             capture_output=True)
        if ref.returncode:
            self.skipTest("no foreman/build ref in this checkout")
        diff = subprocess.run(["git", "-C", root, "diff", "--no-renames", "foreman/build"], capture_output=True).stdout
        names = subprocess.run(["git", "-C", root, "diff", "--name-only", "--no-renames", "foreman/build"],
                               capture_output=True, text=True).stdout.split()
        self.assertEqual(self.speed_lines(names, diff), [], "the lane's added lines name no child process on a hook path")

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

    def test_revert_stuck_is_undone_by_the_verify_pass_itself(self):
        git, mark, head, status = self.stuck()
        self.age(mark)
        with open(mark) as f:
            lanes.pm_set(self.p, f.read().strip(), state="green")  # nothing else for the pass to do
        lanes._pm_pass(self.p, self.repo)
        self.assertFalse(os.path.exists(mark), "the runner frees main before its next merge, unasked")
        self.assertEqual((git("rev-parse", "HEAD"), git("status", "--porcelain")), (head, status))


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


if __name__ == "__main__":
    unittest.main()
