"""T-4707: a builder's own `git commit` in its lane fails on a stale index.lock in the lane's git folder
(.git/worktrees/<lane>/index.lock) and nothing cleared it: the lane verbs clear locks (T-4616) only when the main thread
runs them. The failure hook now clears it, with the same check (older than the bar, no live git for that folder), when the
failed command's own error says `index.lock': File exists` in a linked worktree; the builder's next commit works. A fresh
lock, a lock a live git holds, a failure that does not name a lock, a main checkout's own lock and a plain (non-lane)
repo are left."""
import os
import shutil
import subprocess
import time
import unittest.mock

from helpers import ForemanTestCase


class StaleLockIdentity(unittest.TestCase):
    """T-12076. Only the regular file seen in the holder check is eligible for cleanup."""

    def scan(self, after):
        import stat
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes
        path = os.path.join(os.getcwd(), "fixture", "index.lock")
        info = dict(st_dev=2, st_ino=31, st_ctime_ns=12, st_mode=stat.S_IFREG, st_mtime=1, st_mtime_ns=10**9)
        files = mock.Mock(path=os.path)
        files.lstat.side_effect = [SimpleNamespace(**info), SimpleNamespace(**{**info, **after})]
        worktrees = SimpleNamespace(returncode=0, stdout=f"worktree {os.getcwd()}\n")
        with mock.patch.multiple(lanes, os=files, _git=lambda *a: worktrees, _gitdir_of=lambda p: p,
                                 _common_of=lambda p: p, _lock_files=lambda *a: [path]):
            rows = lanes.clear_git_locks(os.getcwd(), now=100, procs=[])
        return rows[0]["state"], files.unlink, path

    def test_replacement_with_the_same_mtime_is_never_removed(self):
        import stat
        for change in (dict(st_dev=3), dict(st_ino=32), dict(st_ctime_ns=13), dict(st_mode=stat.S_IFLNK)):
            with self.subTest(change=change):
                state, unlink, _ = self.scan(change)
                unlink.assert_not_called()
                self.assertEqual(state, "fresh")

    def test_the_same_holderless_stale_file_is_still_removed(self):
        state, unlink, path = self.scan({})
        self.assertEqual(state, "removed")
        unlink.assert_called_once_with(path)


class LaneStaleLock(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/lane", self.lane], check=True)
        self.procs = []
        with open(os.path.join(self.lane, "x.txt"), "w") as f:
            f.write("x\n")
        subprocess.run(["git", "-C", self.lane, "add", "x.txt"], check=True)

    def tearDown(self):
        for pr in self.procs:
            pr.kill()
            pr.wait()
        super().tearDown()

    def gitdir(self):
        r = subprocess.run(["git", "-C", self.lane, "rev-parse", "--absolute-git-dir"], capture_output=True, text=True)
        return r.stdout.strip()

    def lock(self, path, age=3600):
        with open(path, "w") as f:
            f.write("half a write")
        t = time.time() - age
        os.utime(path, (t, t))
        return path

    def commit(self):
        return subprocess.run(["git", "-C", self.lane, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q",
                               "-m", "work"], capture_output=True, text=True)

    def failure(self, cwd=None, agent=True, error=None):
        """The failure hook for the builder's failed commit (a subagent's call: it carries an agent_id)."""
        c = self.commit()
        pl = {"tool_name": "Bash", "tool_input": {"command": "git commit -m work"}, "cwd": cwd or self.lane,
              "error": error if error is not None else "Exit code 128\n" + c.stderr}
        if agent:
            pl["agent_id"] = "a1"
        return self.hook("PostToolUseFailure", pl)

    def test_the_commit_really_fails_on_the_lock_and_works_once_it_is_cleared(self):
        path = self.lock(os.path.join(self.gitdir(), "index.lock"))
        c = self.commit()
        self.assertNotEqual(c.returncode, 0)
        self.assertIn("index.lock", c.stderr)
        r = self.failure()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(path))
        self.assertEqual(self.commit().returncode, 0)

    def test_inspection_aliases_leave_stale_locks_for_the_explicit_list(self):
        path = self.lock(os.path.join(self.gitdir(), "index.lock"))
        for verb in ("show", "status", "ls"):
            result = self.fm("lane", verb, "--no-preview")
            self.assertTrue(os.path.isfile(path), verb)
            self.assertIn("stale", result.stdout.lower())
        self.fm("lane", "list", "--no-preview")
        self.assertFalse(os.path.exists(path))

    def test_a_fresh_lock_is_left(self):
        path = self.lock(os.path.join(self.gitdir(), "index.lock"), age=5)
        self.failure()
        self.assertTrue(os.path.exists(path))

    def test_a_lock_a_live_git_holds_is_left(self):
        path = self.lock(os.path.join(self.gitdir(), "index.lock"))
        pr = subprocess.Popen(["git", "300"], executable=shutil.which("gnusleep") or shutil.which("sleep"), cwd=self.lane, stdout=subprocess.DEVNULL)
        self.procs.append(pr)
        self.failure()
        self.assertTrue(os.path.exists(path))
        pr.kill()
        pr.wait()
        self.failure()  # the holder is gone: the same lock is now stale
        self.assertFalse(os.path.exists(path))

    def test_a_failure_that_does_not_name_a_lock_clears_nothing(self):
        path = self.lock(os.path.join(self.gitdir(), "index.lock"))
        self.failure(error="Exit code 1\nnothing to commit")
        self.assertTrue(os.path.exists(path))

    def test_a_plain_repo_is_not_a_lane_and_its_lock_is_left(self):
        path = self.lock(os.path.join(self.repo, ".git", "index.lock"))
        self.failure(cwd=self.repo, error="fatal: Unable to create '.git/index.lock': File exists.")
        self.assertTrue(os.path.exists(path))

    def test_a_file_outside_the_repo_git_folders_is_never_removed(self):
        outside = self.lock(os.path.join(self.tmp, "index.lock"))
        also = self.lock(os.path.join(self.lane, "index.lock"))  # a tracked-tree file of that name, not git's
        self.failure(error=f"fatal: Unable to create '{outside}': File exists.")
        self.assertTrue(os.path.exists(outside))
        self.assertTrue(os.path.exists(also))

    def test_the_main_threads_own_failure_clears_it_too_and_a_second_run_is_silent(self):
        path = self.lock(os.path.join(self.gitdir(), "index.lock"))
        self.failure(agent=False)
        self.assertFalse(os.path.exists(path))
        r = self.failure(agent=False)  # nothing left to clear: no error, no removal
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_the_removal_is_in_the_ledger(self):
        self.lock(os.path.join(self.gitdir(), "index.lock"))
        self.failure()
        from sampo import core as c
        self.assertTrue(any(e.get("event") == "index_lock_removed" for e in c.ledger_tail(c.find_project(self.repo))))


class IncompleteProcessScan(unittest.TestCase):
    """T-12076. A bounded scan can reject a stale candidate without claiming it has no holder."""

    def test_truncated_process_enumeration_is_unknown_on_both_readers(self):
        import io
        from unittest import mock
        from sampo import lanes
        pids = list("123456")
        def cmdline(path, mode):
            return io.BytesIO(b"git\0commit" if path.endswith("6/cmdline") else b"other")
        with mock.patch.object(lanes, "_GIT_LOCK_CAP", 1), \
                mock.patch.object(lanes, "open", side_effect=cmdline, create=True), \
                mock.patch.object(lanes.os, "listdir", return_value=pids[:5]) as listing, \
                mock.patch.object(lanes, "_tool", return_value="1 other\n" * 5) as table:
            self.assertEqual(lanes._git_procs("fixture"), [])
            self.assertEqual(lanes._ps_git_procs(), [])
            listing.return_value = pids
            table.return_value += "6 git commit\n"
            with self.subTest(reader="proc"):
                self.assertIsNone(lanes._git_procs("fixture"))
            with self.subTest(reader="ps"):
                self.assertIsNone(lanes._ps_git_procs())

    def test_an_unknown_table_is_held_for_the_whole_scan_and_read_only_once(self):
        import stat
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes
        fs = mock.Mock(path=os.path)
        fs.lstat.return_value = SimpleNamespace(st_dev=2, st_ino=1, st_ctime_ns=1, st_mode=stat.S_IFREG,
                                               st_mtime=1, st_mtime_ns=10**9)
        worktrees = SimpleNamespace(returncode=0, stdout=f"worktree {os.getcwd()}\n")
        table = mock.Mock(side_effect=[None, [], []])
        with mock.patch.multiple(lanes, os=fs, _git=lambda *a: worktrees, _gitdir_of=lambda p: p,
                                 _common_of=lambda p: p, _git_procs=table,
                                 _lock_files=lambda *a: ["fixture/index.lock", "fixture/HEAD.lock"]):
            rows = lanes.clear_git_locks(os.getcwd(), now=100)
        self.assertEqual([row["state"] for row in rows], ["held", "held"])
        table.assert_called_once_with()
        fs.unlink.assert_not_called()


class ReadOnlyGitLeavesNoLock(ForemanTestCase):
    """T-12076: a read-only git call (status, diff) that Sampo kills on its timeout left index.lock behind: `git status`
    takes the index lock to write back a refreshed index, and a SIGKILL at the timeout runs no cleanup, so 0-byte locks piled
    up in lane git folders under load and blocked the resolver's commit. Sampo's git runner sets GIT_OPTIONAL_LOCKS=0 on
    those reads: they take no lock and write no index. A write (commit) keeps the lock it takes."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/ro", self.lane], check=True)
        with open(os.path.join(self.lane, "x.txt"), "w") as f:
            f.write("x\n")
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@t")
        subprocess.run(["git", "-C", self.lane, "add", "x.txt"], check=True)
        subprocess.run(["git", "-C", self.lane, "commit", "-q", "-m", "x"], check=True, env=env)

    def gitdir(self):
        return subprocess.run(["git", "-C", self.lane, "rev-parse", "--absolute-git-dir"], capture_output=True,
                              text=True).stdout.strip()

    def index_bytes(self):
        with open(os.path.join(self.gitdir(), "index"), "rb") as f:
            return f.read()

    def make_refresh_due(self):
        """Same content, newer mtime: the next status must refresh the index stat data (and write it back)."""
        t = time.time() + 30
        os.utime(os.path.join(self.lane, "x.txt"), (t, t))

    def test_status_through_the_runner_takes_no_lock(self):
        from sampo import core as c
        self.make_refresh_due()
        before = self.index_bytes()
        r = c._git(self.lane, "status", "--porcelain", proc=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.gitdir(), "index.lock")))
        self.assertEqual(self.index_bytes(), before)

    def test_plain_status_does_rewrite_the_index(self):
        """The baseline: without the variable a refresh does write the index, so the test above is not vacuous."""
        self.make_refresh_due()
        before = self.index_bytes()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        subprocess.run(["git", "-C", self.lane, "status", "--porcelain"], capture_output=True, env=env, check=True)
        self.assertNotEqual(self.index_bytes(), before)

    def test_a_write_still_takes_the_lock(self):
        from sampo import core as c
        with open(os.path.join(self.lane, "y.txt"), "w") as f:
            f.write("y\n")
        r = c._git(self.lane, "add", "y.txt", proc=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.gitdir(), "index.lock")))

    @unittest.skipUnless(os.name == "posix", "requires a FIFO and POSIX signal cleanup")
    def test_timeout_gives_the_actual_git_writer_a_chance_to_drop_its_lock(self):
        from sampo import core as c
        lock = os.path.join(self.gitdir(), "index.lock")
        os.mkfifo(os.path.join(self.lane, "paths"))
        held = []
        original = subprocess.Popen.communicate

        def observe(process, *args, **kwargs):
            try:
                return original(process, *args, **kwargs)
            except subprocess.TimeoutExpired:
                held.append(os.path.exists(lock))
                raise

        with unittest.mock.patch.object(subprocess.Popen, "communicate", observe):
            result = c._git(self.lane, "-c", "core.quotePath=false", "add", "--pathspec-from-file=paths",
                            timeout=0.75, proc=True)
        self.assertEqual(result.returncode, 124, result.stderr)
        self.assertEqual(held, [True], "git add took the real worktree lock before waiting on the FIFO")
        self.assertFalse(os.path.lexists(lock), "the timed-out writer can release only its own lock")
        retry = c._git(self.lane, "add", "x.txt", proc=True)
        self.assertEqual(retry.returncode, 0, retry.stderr)

    @unittest.skipUnless(os.name == "posix", "requires POSIX signals")
    def test_a_stuck_writer_cannot_extend_the_timeout_or_cost_another_writer_its_lock(self):
        from sampo import core as c
        lock = os.path.join(self.gitdir(), "index.lock")
        with open(lock, "wb"):
            pass
        original = os.stat(lock).st_ino
        shim = os.path.join(self.tmp, "git")
        with open(shim, "w") as f:
            f.write("#!/bin/sh\ntrap '' TERM\nexec sleep 10\n")
        os.chmod(shim, 0o700)
        started = time.monotonic()
        with unittest.mock.patch.dict(os.environ, PATH=self.tmp + os.pathsep + os.environ["PATH"]):
            r = c._git(self.lane, "commit", "-m", "held", timeout=0.5, proc=True)
        self.assertEqual(r.returncode, 124, r.stderr)
        self.assertLess(time.monotonic() - started, 4)
        self.assertEqual(os.stat(lock).st_ino, original)

    def test_housekeeping_clears_a_holderless_lock_older_than_the_bound(self):
        from sampo import lanes
        lock = os.path.join(self.gitdir(), "index.lock")
        with open(lock, "w"):
            pass  # 0 bytes, as a killed git leaves it
        t = time.time() - 3600
        os.utime(lock, (t, t))
        rows = lanes.clear_git_locks(self.repo)
        self.assertFalse(os.path.exists(lock))
        self.assertTrue(any(r["state"] == "removed" and r["path"] == lock for r in rows), rows)


if __name__ == "__main__":
    import unittest
    unittest.main()
