"""T-3926 reboot preparation. Exclusive temporary repositories, generated state and stub service commands only."""
# map-links: plugin/lib/sampo/recover.py
import json
import os
import subprocess
import time
from unittest import mock

from helpers import read_text
from test_serve import ServeCase

from sampo import core as c, recover


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def has_ref(cwd, ref):
    return subprocess.run(["git", "rev-parse", "--verify", "-q", ref], cwd=cwd, capture_output=True).returncode == 0


class SafeCase(ServeCase):
    def setUp(self):
        super().setUp()
        self.lane = os.path.join(self.tmp, "lane-x")
        git(self.repo, "worktree", "add", "-q", "-b", "foreman/T-9", self.lane)
        self.write("app.txt", "tracked edit\n")
        self.write("new.txt", "untracked\n")
        self.ref = "refs/sampo/safe/" + recover._snap_name(self.lane)

    def write(self, name, text):
        with open(os.path.join(self.lane, name), "w") as f:
            f.write(text)

    def path(self, slug=None):
        return os.path.join(c.state_dir(), "safe", f"{slug or self.slug}.json")

    def rec(self, slug=None):
        return json.loads(read_text(self.path(slug)))

    def put(self, rec, slug=None):
        with open(self.path(slug), "w") as f:
            json.dump(rec, f)


class Snapshots(SafeCase):
    def snap(self):
        return recover._snapshot(self.lane, time.monotonic() + 5)

    def test_dirty_lane_chains_a_second_snapshot_without_changing_the_index(self):
        git(self.lane, "add", "app.txt")
        staged = git(self.lane, "diff", "--cached")
        self.assertEqual(self.snap(), self.ref)
        self.assertEqual(git(self.repo, "show", self.ref + ":app.txt"), "tracked edit")
        self.assertEqual(git(self.repo, "show", self.ref + ":new.txt"), "untracked")
        self.assertEqual(git(self.lane, "diff", "--cached"), staged)
        first = git(self.repo, "rev-parse", self.ref)
        self.write("more.txt", "another edit\n")
        self.snap()
        self.assertEqual(git(self.repo, "rev-parse", self.ref + "^"), first)
        self.assertEqual(git(self.repo, "show", self.ref + ":more.txt"), "another edit")
        self.assertEqual(read_text(os.path.join(self.lane, "new.txt")), "untracked\n")

    def test_clean_tree_no_ref_and_same_named_lanes_never_collide(self):
        self.assertIsNone(recover._snapshot(self.repo, time.monotonic() + 3))
        self.assertNotEqual(recover._snap_name(self.lane), recover._snap_name(os.path.join(self.tmp, "a", "lane-x")))

    def finished(self):
        from sampo import lanes
        row = {"path": self.lane, "branch": "foreman/T-9", "lock": None}
        with mock.patch.object(lanes, "end_lane_procs"):
            return lanes._remove_finished(self.repo, row)

    def commit_snapshot(self):
        self.assertEqual(self.snap(), self.ref)
        git(self.lane, "add", "-A")
        git(self.lane, "commit", "-qm", "keep the files")
        git(self.repo, "merge", "--ff-only", "foreman/T-9")
        return git(self.repo, "rev-parse", self.ref)

    def test_T_3942_safe_refs_cleanup_with_lane_rm_only_after_success(self):
        from sampo import lanes
        tid = self.fm_json("task", "new", "Snapshot", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                           "--step", "s")["id"]
        path = self.fm_json("lane", "new", tid)["path"]
        self.assertEqual(self.snap(), self.ref)
        with open(os.path.join(path, "file.txt"), "w") as f:
            f.write("checkpoint\n")
        ref = recover._snapshot(path, time.monotonic() + 5)
        self.assertTrue(ref)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        with self.assertRaises(c.PolicyError):
            lanes.remove(p, b, self.repo)
        self.assertTrue(has_ref(self.repo, ref))
        git(path, "add", "-A")
        git(path, "commit", "-qm", "land the files")
        git(self.repo, "merge", "--ff-only", f"foreman/{tid}")
        with open(os.path.join(self.repo, "main.txt"), "w") as f:
            f.write("still editing\n")
        main_ref = recover._snapshot(self.repo, time.monotonic() + 5)
        self.assertTrue(main_ref)
        with mock.patch.object(lanes, "end_lane_procs", return_value={"count": 0, "kept": []}), \
                mock.patch.object(lanes, "auto_prune", return_value=""):
            lanes.remove(p, b, self.repo)
        self.assertFalse(os.path.exists(path))
        self.assertFalse(has_ref(self.repo, ref))
        self.assertTrue(has_ref(self.repo, self.ref))
        self.assertTrue(has_ref(self.repo, main_ref))

    def test_T_3942_safe_refs_cleanup_retires_only_a_fully_landed_chain(self):
        self.commit_snapshot()
        self.write("new.txt", "another version\n")
        self.commit_snapshot()
        git(self.repo, "rm", "-q", "new.txt")
        git(self.repo, "commit", "-qm", "later trunk change")
        self.assertEqual(self.finished(), "")
        self.assertFalse(has_ref(self.repo, self.ref))

    def test_T_3942_safe_refs_cleanup_preserves_an_earlier_unique_edit(self):
        self.snap()
        self.write("new.txt", "later version\n")
        tip = self.commit_snapshot()
        self.assertEqual(self.finished(), "")
        self.assertEqual(git(self.repo, "rev-parse", self.ref), tip)
        self.assertEqual(git(self.repo, "show", self.ref + "^:new.txt"), "untracked")

    def test_T_3942_safe_refs_cleanup_preserves_a_live_reboot_checkpoint(self):
        tip = self.commit_snapshot()
        c.write_atomic(os.path.join(recover._safe_dir(), "PANIC"), "hold\n")
        self.assertEqual(self.finished(), "")
        self.assertEqual(git(self.repo, "rev-parse", self.ref), tip)

    def test_T_3942_safe_refs_cleanup_never_dereferences_a_symbolic_ref(self):
        self.commit_snapshot()
        head = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "symbolic-ref", self.ref, "refs/heads/main")
        self.assertEqual(self.finished(), "")
        self.assertEqual(git(self.repo, "symbolic-ref", self.ref), "refs/heads/main")
        self.assertEqual(git(self.repo, "rev-parse", "refs/heads/main"), head)

    def remove_during_change(self, *change):
        original = recover._safe_git
        writes = []

        def race(wt, end, *args, **kw):
            if "update-ref" in args:
                writes.append(args)
                git(self.repo, *change)
            return original(wt, end, *args, **kw)

        with mock.patch.object(recover, "_safe_git", side_effect=race):
            self.assertEqual(self.finished(), "")
        self.assertEqual(len(writes), 1)

    def test_T_3942_safe_refs_cleanup_fails_closed_if_the_ref_moves(self):
        self.commit_snapshot()
        head = git(self.repo, "rev-parse", "HEAD")
        self.remove_during_change("update-ref", self.ref, head)
        self.assertEqual(git(self.repo, "rev-parse", self.ref), head)

    def test_T_3942_safe_refs_cleanup_cannot_follow_a_replacement_to_a_branch(self):
        tip = self.commit_snapshot()
        branch = "refs/heads/keep"
        git(self.repo, "update-ref", branch, tip)
        self.remove_during_change("symbolic-ref", self.ref, branch)
        # Git may remove the alias if it names the exact checked object. The target must stay.
        self.assertEqual(git(self.repo, "rev-parse", branch), tip)

    def test_T_3942_safe_refs_cleanup_fails_closed_if_trunk_moves(self):
        tip = self.commit_snapshot()
        old = git(self.repo, "rev-parse", "HEAD^")
        self.remove_during_change("update-ref", "refs/heads/main", old)
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), old)
        self.assertEqual(git(self.repo, "rev-parse", self.ref), tip)

    def test_T_3942_safe_refs_cleanup_preserves_a_foreign_commit_with_the_same_subject(self):
        self.commit_snapshot()
        foreign = git(self.repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD^", "-m", "Sampo checkpoint before restart")
        git(self.repo, "update-ref", self.ref, foreign)
        self.assertEqual(self.finished(), "")
        self.assertEqual(git(self.repo, "rev-parse", self.ref), foreign)

    def test_T_3942_safe_refs_cleanup_does_not_accept_a_replacement_tree(self):
        self.snap()
        old = git(self.repo, "rev-parse", self.ref)
        self.write("new.txt", "later version\n")
        tip = self.commit_snapshot()
        fake = git(self.repo, "-c", "user.name=Sampo", "-c", "user.email=sampo@localhost",
                   "commit-tree", "HEAD^{tree}", "-p", "HEAD^", "-m", "Sampo checkpoint before restart")
        git(self.repo, "replace", old, fake)
        self.assertEqual(git(self.repo, "show", self.ref + "^:new.txt"), "later version")
        self.assertEqual(self.finished(), "")
        self.assertEqual(git(self.repo, "rev-parse", self.ref), tip)

    def test_T_3942_safe_refs_cleanup_retains_a_branch_copy_missing_from_trunk(self):
        git(self.repo, "checkout", "-qb", "feature")
        tip = self.commit_snapshot()
        self.assertEqual(self.finished(), "")
        self.assertEqual(git(self.repo, "rev-parse", self.ref), tip)

    def test_a_symbolic_recovery_ref_cannot_move_a_branch(self):
        head = git(self.repo, "rev-parse", "HEAD")
        branch = git(self.repo, "symbolic-ref", "HEAD")
        git(self.repo, "symbolic-ref", self.ref, branch)
        with self.assertRaisesRegex(RuntimeError, "symbolic"):
            self.snap()
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), head)
        self.assertEqual(git(self.repo, "symbolic-ref", self.ref), branch)

    def test_a_ref_replaced_during_publication_never_redirects_a_write(self):
        head = git(self.repo, "rev-parse", "HEAD")
        branch = git(self.repo, "symbolic-ref", "HEAD")
        git(self.repo, "update-ref", self.ref, head)
        original = recover._safe_git
        writes = []

        def race(wt, end, cmd, *args, **kw):
            if cmd == "update-ref":
                git(self.repo, "symbolic-ref", self.ref, branch)
                writes.append(args)
            return original(wt, end, cmd, *args, **kw)

        with mock.patch.object(recover, "_safe_git", side_effect=race):
            try:
                self.snap()
            except RuntimeError:
                pass  # git can also refuse the compare-and-swap when the ref changed
        self.assertEqual(len(writes), 1)
        self.assertIn("--no-deref", writes[0])
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), head)

    def test_a_sensitive_file_is_left_on_disk_without_a_ref(self):
        self.write(".env", "example=nonsecret\n")
        with self.assertRaisesRegex(RuntimeError, "sensitive"):
            self.snap()
        self.assertFalse(has_ref(self.repo, self.ref))
        self.assertTrue(os.path.exists(os.path.join(self.lane, ".env")))

    def test_content_check_runs_before_a_file_becomes_a_git_object(self):
        from sampo import secrets
        with mock.patch.object(secrets, "scan_text", return_value=[(1, "simulated")]), \
                mock.patch.object(recover, "_safe_git", wraps=recover._safe_git) as run, self.assertRaisesRegex(RuntimeError, "sensitive"):
            self.snap()
        self.assertNotIn("hash-object", [call.args[2] for call in run.call_args_list])
        self.assertFalse(has_ref(self.repo, self.ref))

    def test_deleted_files_stay_deleted_in_the_checkpoint(self):
        self.write("gone.txt", "old")
        git(self.lane, "add", "gone.txt")
        git(self.lane, "commit", "-qm", "fixture")
        os.unlink(os.path.join(self.lane, "gone.txt"))
        self.snap()
        self.assertNotIn("gone.txt", git(self.repo, "ls-tree", "--name-only", self.ref).splitlines())
        self.assertIn("gone.txt", git(self.lane, "ls-files").splitlines())

    def test_links_are_never_opened_or_followed(self):
        os.symlink("/nonexistent", os.path.join(self.lane, "link"))
        with self.assertRaisesRegex(RuntimeError, "regular"):
            self.snap()
        self.assertFalse(has_ref(self.repo, self.ref))

    def test_each_snapshot_git_call_gets_only_the_remaining_time(self):
        with mock.patch.object(recover.subprocess, "run", wraps=subprocess.run) as run:
            recover._snapshot(self.lane, time.monotonic() + 2)
        self.assertTrue(run.called)
        self.assertTrue(all(0 < call.kwargs["timeout"] <= 2 for call in run.call_args_list))
        with self.assertRaises(TimeoutError):
            recover._snapshot(self.lane, time.monotonic() - 1)


class Safe(SafeCase):
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)
        self.terminal = self.env(CLAUDECODE="", FOREMAN_HARNESS="", FOREMAN_BENCH="", CODEX_THREAD_ID="")
        from sampo import serve
        patcher = mock.patch.object(serve, "panic_stop", return_value={})
        self.stop = patcher.start()
        self.addCleanup(patcher.stop)

    def test_safe_snapshots_main_and_lane_then_off_clears_the_reboot_hold(self):
        with open(os.path.join(self.repo, "main.txt"), "w") as f:
            f.write("mine\n")
        self.assertIn("Safe to restart", self.fm("safe", env=self.terminal).stdout)
        self.assertTrue(c.panicked(hard=True))
        self.assertIn("Paused", self.fm("pause", env=self.terminal).stdout)
        self.assertIn(recover._snap_name(self.lane), self.rec()["lanes"])
        name = recover._snap_name(self.repo)
        self.assertEqual(git(self.repo, "show", f"refs/sampo/safe/{name}:main.txt"), "mine")
        self.fm("safe", "off", env=self.terminal)
        self.assertFalse(c.panicked())
        self.assertFalse(os.path.exists(self.path()))

    def test_an_unattended_session_cannot_start_or_cancel_a_reboot_hold(self):
        for args in ((), ("off",)):
            result = self.fm("safe", *args, env=self.env(FOREMAN_DRIVE_TASK="T-0001"), check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("terminal", result.stderr)
        self.assertFalse(os.path.exists(self.path()))

    def test_an_incomplete_checkpoint_never_claims_success(self):
        with mock.patch.object(recover, "SNAP_DEADLINE", 0):
            rec = recover.safe(self.p)
        self.assertTrue(rec["errors"])
        self.assertIn("NOT safe", recover.safe_text(rec))
        self.assertFalse(has_ref(self.repo, self.ref))

    def test_a_held_land_or_live_journal_blocks_snapshotting_and_no_pid_is_signalled(self):
        from sampo import train
        job = {"kind": "train", "pid": 41234, "boot": recover.boot(), "ticks": 1}
        for held in (True, False):
            with mock.patch.object(train, "landing", return_value=held), \
                    mock.patch.object(recover, "entries", return_value=[] if held else [job]), \
                    mock.patch.object(recover, "_alive", return_value=True), \
                    mock.patch.object(recover, "DRAIN_SECONDS", 0), mock.patch.object(recover, "_snapshot") as snap, \
                    mock.patch.object(os, "kill") as signal:
                rec = recover.safe(self.p)
                self.assertIn("NOT safe", recover.safe_text(rec))
                snap.assert_not_called()
                signal.assert_not_called()

    def test_an_existing_merge_and_stale_index_lock_are_kept_and_reported(self):
        for name in ("MERGE_HEAD", "index.lock"):
            with open(os.path.join(self.repo, ".git", name), "w") as f:
                f.write("unchanged\n")
        rec = recover.safe(self.p)
        self.assertIn("NOT safe", recover.safe_text(rec))
        for name in ("MERGE_HEAD", "index.lock"):
            self.assertIn(name, recover.safe_text(rec))
            self.assertEqual(read_text(os.path.join(self.repo, ".git", name)), "unchanged\n")

    def test_a_failed_service_stop_is_reported(self):
        self.stop.return_value = {"errors": ["stub stop failed"]}
        self.assertIn("NOT safe", recover.safe_text(recover.safe(self.p)))

    def test_user_pause_and_even_an_empty_old_flag_survive_a_checkpoint_and_off(self):
        flag = os.path.join(c.state_dir(), "PANIC")
        for contents in ("", "2026-01-01T00:00:00Z\n"):
            c.write_atomic(flag, contents)
            recover.safe(self.p)
            self.assertTrue(c.panicked(hard=True))
            recover.safe_off(self.slug)
            self.assertTrue(c.panicked())
            self.assertFalse(c.panicked(hard=True))
            self.assertEqual(read_text(flag), contents)

    def test_pause_off_disarms_the_pending_checkpoint(self):
        recover.safe(self.p)
        self.fm("pause", "off", env=self.terminal)
        self.assertFalse(os.path.exists(self.path()))
        self.assertFalse(c.panicked())

    def test_record_consumed_once_on_next_boot_without_lifting_a_new_user_pause(self):
        recover.safe(self.p)
        c.set_panic(True)
        record = self.rec()
        record["land_first"] = ["T-1", "T-2"]
        record["boot"] = "earlier-boot"
        self.put(record)
        with mock.patch.object(recover, "_read_boot_file", return_value=recover.boot()):
            text = recover.note(self.p)
            self.assertIn("sampo lane land --first T-1,T-2", text)
            self.assertIn(recover._snap_name(self.lane), text)
            self.assertNotIn("lane land --first", recover.note(self.p))
        self.assertTrue(c.panicked())
        self.assertFalse(c.panicked(hard=True))

    def test_reboot_note_counts_omitted_snapshot_names(self):
        recover.safe(self.p)
        self.put(dict(self.rec(), lanes=[f"saved-{i}" for i in range(8)], boot="earlier-boot"))
        with mock.patch.object(recover, "_read_boot_file", return_value=recover.boot()):
            text = recover.note(self.p)
        self.assertIn("saved-4, 3 left out", text)
        self.assertNotIn("saved-5", text)

    def test_two_projects_hold_until_every_record_has_been_consumed(self):
        recover.safe(self.p)
        other = dict(self.rec(), project="other-123456")
        self.put(other, other["project"])
        self.assertNotIn("sampo safe", recover.note(self.p))
        self.put(dict(self.rec(), boot="old-boot"))
        self.assertIn(self.slug, recover.note(self.p))
        self.assertTrue(c.panicked(hard=True))
        self.assertTrue(os.path.exists(self.path(other["project"])))
        self.put(dict(other, boot="old-boot"), other["project"])
        with mock.patch.object(recover, "_interrupted_note", return_value=""):
            second = c._project(other["project"], self.repo)
            self.assertIn(second.slug, recover.note(second))
        self.assertFalse(c.panicked())

    def test_a_new_boot_reveals_only_this_projects_checkpoint_and_keeps_the_other_hold(self):
        recover.safe(self.p)
        self.put(dict(self.rec(), boot="old-boot", task="T-1000"))
        other = dict(self.rec(), project="other-123456", task="T-7000", land_first=["T-7001"], lanes=["other-private-lane"])
        self.put(other, other["project"])
        note = recover.note(self.p)
        self.assertIn("T-1000", note)
        for private in ("T-7000", "T-7001", "other-private-lane", other["project"]):
            self.assertNotIn(private, note)
        self.assertFalse(os.path.exists(self.path()))
        self.assertEqual(self.rec(other["project"]), other)
        self.assertTrue(c.panicked(hard=True))
        self.assertFalse(recover.safe_off(self.slug))
        self.assertTrue(c.panicked(hard=True))
        self.assertTrue(recover.safe_off(other["project"]))
        self.assertFalse(c.panicked())

    def test_a_damaged_record_never_releases_the_hold(self):
        recover.safe(self.p)
        for bad in ("{corrupt", json.dumps({"project": self.slug, "boot": "old-boot", "lanes": []})):
            c.write_atomic(self.path(), bad)
            recover.note(self.p)
            self.assertTrue(c.panicked(hard=True))

    def test_first_session_after_a_prepared_boot_reports_once_and_does_not_start_work(self):
        recover.safe(self.p)
        self.put(dict(self.rec(), boot="earlier-boot", land_first=["T-1", "T-2"]))
        from sampo import hooks
        with mock.patch.object(recover, "spawn", side_effect=AssertionError("unexpected restart")):
            note = hooks.session_start({"session_id": "s3926", "cwd": self.repo, "source": "startup"})
            self.assertIn("sampo lane land --first T-1,T-2", json.dumps(note))
            self.assertFalse(c.panicked())
            self.assertNotIn("lane land --first", recover.note(self.p))
