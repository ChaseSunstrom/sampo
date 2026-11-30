"""T-3350: an interactive state write waits out a long hold; a hook-sized budget still gives up quickly."""
import argparse
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import cli
from sampo import core as c
from sampo import hooks

LIB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "lib"))
HOLD = f"import sys,time; sys.path.insert(0, {LIB!r}); from sampo import core as c\n" \
       "with c.lock(sys.argv[1]):\n    print('held', flush=True); time.sleep(float(sys.argv[2]))\n"


class LockWait(unittest.TestCase):
    def holder(self, d, secs):
        p = subprocess.Popen([sys.executable, "-c", HOLD, d, str(secs)], stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.wait)  # runs after the stdout close below: the holder is gone before the tempdir is
        self.addCleanup(p.stdout.close)
        self.assertEqual(p.stdout.readline().strip(), "held")
        return p

    def test_waits_out_a_hold_and_says_who(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        self.holder(d, 6)
        err = io.StringIO()
        t = time.monotonic()
        with mock.patch.object(c, "LOCK_WAIT", 60.0), contextlib.redirect_stderr(err):
            with c.lock(d):
                pass
        self.assertGreaterEqual(time.monotonic() - t, 4)
        self.assertEqual(err.getvalue().count("waiting for the project lock (last known holder: pid "), 1, err.getvalue())

    def test_short_budget_gives_up_in_time_naming_the_holder(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        self.holder(d, 3)
        t = time.monotonic()
        with self.assertRaisesRegex(c.LockTimeout, "last known holder: pid"):
            with c.lock(d, timeout=1):  # a hook's budget
                pass
        self.assertLess(time.monotonic() - t, 1.6)  # the last sleep is cut at the time left

    def test_default_is_the_hook_budget(self):
        self.assertEqual(c.LOCK_WAIT, 5.0)

    def test_slow_hold_is_logged_under_the_project_dir_and_trimmed(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "LOCK_SLOW_MS", 10):
            with c.lock(d, log=True):
                time.sleep(0.05)
            with open(os.path.join(d, "lock-holds.log")) as f:
                self.assertIn("held_ms=", f.read())
            with open(os.path.join(d, "lock-holds.log"), "w") as f:
                f.write("x" * (c.LOCK_LOG_MAX + 10))
            with c.lock(d, log=True):
                time.sleep(0.05)
            self.assertLess(os.path.getsize(os.path.join(d, "lock-holds.log")), c.LOCK_LOG_MAX)

    def test_other_dirs_get_no_log(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "LOCK_SLOW_MS", 10):
            with c.lock(d):
                time.sleep(0.05)
            self.assertFalse(os.path.exists(os.path.join(d, "lock-holds.log")))

    def test_a_token_split_by_a_zero_width_space_is_redacted_in_the_hold_log_and_the_lock_file(self):
        # redact() must see the token before plain() strips the zero-width space that splits it
        tok = "ghp_" + "A" * 10 + "\u200b" + "B" * 26
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "LOCK_SLOW_MS", 10), \
                mock.patch.object(sys, "argv", ["fm", tok]):
            with c.lock(d, log=True):
                with open(os.path.join(d, ".lock"), encoding="utf-8", errors="replace") as f:
                    self.assertNotIn("B" * 26, f.read())  # the holder record the waiters read
                time.sleep(0.05)
            with open(os.path.join(d, "lock-holds.log"), encoding="utf-8") as f:
                self.assertNotIn("B" * 26, f.read())

    def test_unencodable_argv_in_a_slow_hold_still_releases_the_lock(self):
        # a lone surrogate from surrogateescape cannot be written to the log; the failed log must not skip the close
        with tempfile.TemporaryDirectory() as d, mock.patch.object(c, "LOCK_SLOW_MS", 10), \
                mock.patch.object(sys, "argv", ["fm", "\udcff"]):
            with c.lock(d, log=True):
                time.sleep(0.05)
            with c.lock(d, timeout=0):  # the descriptor was closed: the lock is free again
                pass


class WaitEnv(unittest.TestCase):
    def main_wait(self, env):
        seen = []
        fake = mock.Mock()
        fake.parse_args.return_value = argparse.Namespace(cmd="x", fn=lambda a: seen.append(c.LOCK_WAIT))
        with mock.patch.object(cli, "_parser_for", return_value=fake), \
                mock.patch.object(cli, "_task_shape", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_options_first", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_sync_in"), \
                mock.patch.dict(os.environ, dict(env, FOREMAN_WORKER_OF="")):
            for k in {"SAMPO_LOCK_WAIT", "FOREMAN_LOCK_WAIT"} - set(env):  # never this runner's own budget
                os.environ.pop(k, None)
            cli.main(["x"])
        self.assertEqual(c.LOCK_WAIT, 5.0)  # put back
        return seen[0]

    def test_values(self):
        self.assertEqual(self.main_wait({}), 60.0)
        self.assertEqual(self.main_wait({"SAMPO_LOCK_WAIT": "0"}), 0.0)
        self.assertEqual(self.main_wait({"SAMPO_LOCK_WAIT": "1"}), 1.0)
        self.assertEqual(self.main_wait({"SAMPO_LOCK_WAIT": "inf"}), 600.0)
        self.assertEqual(self.main_wait({"SAMPO_LOCK_WAIT": "nan"}), 60.0)
        self.assertEqual(self.main_wait({"SAMPO_LOCK_WAIT": "junk"}), 60.0)

    def test_a_spawned_fm_keeps_the_hooks_short_wait(self):
        # T-7866: a child's sampo.core moves SAMPO_LOCK_WAIT to FOREMAN_LOCK_WAIT at import (mirror_env); main read
        # only SAMPO_LOCK_WAIT, so every fm a hook spawned waited 60 s on a held lock instead of the hook's 5 s
        self.assertEqual(self.main_wait(c.mirror_env({"SAMPO_LOCK_WAIT": "5"})), 5.0)
        self.assertEqual(self.main_wait({"FOREMAN_LOCK_WAIT": "0"}), 0.0)

    def test_inline_fm_in_a_hook_keeps_a_short_wait(self):
        seen = []
        with mock.patch.object(cli, "main", side_effect=lambda argv: seen.append(os.environ.get("SAMPO_LOCK_WAIT")) or 0), \
                tempfile.TemporaryDirectory() as d:
            hooks._fm_inline(d, "s", "x")
        self.assertEqual(seen, ["1"])
        self.assertNotEqual(os.environ.get("SAMPO_LOCK_WAIT"), "1")

    def test_inline_fm_restores_each_wait_name_without_copying_the_other(self):  # T-3472: FOREMAN_ value never leaks to SAMPO_
        for k in ("SAMPO_LOCK_WAIT", "FOREMAN_LOCK_WAIT"):
            os.environ.pop(k, None)
        os.environ["FOREMAN_LOCK_WAIT"] = "10"
        try:
            with mock.patch.object(cli, "main", return_value=0), tempfile.TemporaryDirectory() as d:
                hooks._fm_inline(d, "s", "x")
            self.assertNotIn("SAMPO_LOCK_WAIT", os.environ)
            self.assertEqual(os.environ.get("FOREMAN_LOCK_WAIT"), "10")
        finally:
            os.environ.pop("FOREMAN_LOCK_WAIT", None)

    def test_inline_fm_returns_inside_the_hook_budget_when_the_lock_is_held(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        LockWait.holder(self, d, 4)

        def write(a):
            with c.lock(d):
                pass

        fake = mock.Mock()
        fake.parse_args.return_value = argparse.Namespace(cmd="x", fn=write)
        t = time.monotonic()
        with mock.patch.object(cli, "_parser_for", return_value=fake), \
                mock.patch.object(cli, "_task_shape", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_options_first", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_sync_in"):
            code, out, err = hooks._fm_inline(d, "s", "x")
        self.assertEqual(code, 3, err)
        self.assertLess(time.monotonic() - t, 2.5)

    def test_hook_run_sets_the_children_wait(self):
        with mock.patch.dict(os.environ, {"SAMPO_LOCK_WAIT": "60"}), mock.patch.object(hooks, "_quiet", return_value=True):
            hooks.run("Stop", "{}")
            self.assertEqual(os.environ["SAMPO_LOCK_WAIT"], "5")

    def test_the_sync_import_lock_honours_the_requested_wait(self):
        # T-3350 review: _sync_in runs after SAMPO_LOCK_WAIT is read, so its project lock waits the requested budget
        seen, fake = [], mock.Mock()
        fake.parse_args.return_value = argparse.Namespace(cmd="x", fn=lambda a: 0)
        with mock.patch.object(cli, "_parser_for", return_value=fake), \
                mock.patch.object(cli, "_task_shape", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_options_first", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_sync_in", side_effect=lambda a: seen.append(c.LOCK_WAIT)), \
                mock.patch.dict(os.environ, {"SAMPO_LOCK_WAIT": "1", "FOREMAN_WORKER_OF": ""}):
            cli.main(["x"])
        self.assertEqual(seen, [1.0])


class LockWaitBudgets(unittest.TestCase):
    def test_a_second_process_waits_out_a_hold_and_exits_0_not_3(self):
        # T-3350 acceptance: the CLI (no SAMPO_LOCK_WAIT) waits out an 8 s hold instead of exiting 3
        d = self.enterContext(tempfile.TemporaryDirectory())
        LockWait.holder(self, d, 8)

        def write(a):
            with c.lock(d):
                return 0
        fake = mock.Mock()
        fake.parse_args.return_value = argparse.Namespace(cmd="x", fn=write)
        t = time.monotonic()
        with mock.patch.object(cli, "_parser_for", return_value=fake), \
                mock.patch.object(cli, "_task_shape", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_options_first", side_effect=lambda p, a: a), \
                mock.patch.object(cli, "_sync_in"), \
                mock.patch.dict(os.environ, {"FOREMAN_WORKER_OF": ""}):
            os.environ.pop("SAMPO_LOCK_WAIT", None)
            rc = cli.main(["x"])
        self.assertEqual(rc, 0)
        self.assertGreaterEqual(time.monotonic() - t, 6)

    def test_capture_and_flake_writes_use_the_default_budget(self):
        # T-3350 review: these four core writes and note_flakes waited a fixed 1-2 s or 5 s; they now take the default
        class Seen(Exception):
            pass
        cases = [(c.drop_veto, (argparse.Namespace(dir="/x"), 1)),
                 (c.restore_veto, (argparse.Namespace(dir="/x"), 1)),
                 (c.drop_rule, (argparse.Namespace(dir="/x"), 1)),
                 (c.note_flakes, (argparse.Namespace(dir="/x"), [], "tree"))]
        for fn, args in cases:
            seen = []

            def fake(d, timeout=None, **kw):
                seen.append(timeout)
                raise Seen()
            with mock.patch.object(c, "lock", fake):
                try:
                    fn(*args)
                except Seen:
                    pass
            self.assertEqual(seen, [None], fn.__name__)


if __name__ == "__main__":
    unittest.main()
