"""T-3350: an interactive state write waits out a long hold; a hook-sized budget still gives up quickly."""
import argparse
import contextlib
import errno
import fcntl
import io
import os
import subprocess
import sys
import tempfile
import threading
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


class LedgerStall(unittest.TestCase):
    def test_a_descriptor_kept_after_the_holder_exits_cannot_stall_a_ledger_append(self):
        # T-14435: an inherited open file description keeps the lock even when
        # the original writer is gone. A second opener is not evidence of ownership.
        d = self.enterContext(tempfile.TemporaryDirectory())
        p = argparse.Namespace(dir=d, slug="test", root=d)
        c.log_event(p, "before")
        path = os.path.join(d, "ledger.jsonl")
        with open(path, "rb") as original:
            fcntl.flock(original, fcntl.LOCK_EX)
            inherited = os.fdopen(os.dup(original.fileno()), "rb")
        with inherited, mock.patch.object(c, "LOCK_WAIT", 0.04):
            timer = threading.Timer(2, fcntl.flock, (inherited, fcntl.LOCK_UN))
            timer.start()
            try:
                with self.assertRaisesRegex(c.LockTimeout, r"ledger\.jsonl"):
                    c.log_event(p, "held")
            finally:
                timer.cancel()
                timer.join()
            before = inherited.read()
        self.assertEqual(len(before.splitlines()), 1)
        self.assertEqual(c.log_event(p, "released")["prev"], c.ledger_hash(before.rstrip(b"\n")))

    def test_a_blocked_writer_obeys_the_hook_budget_without_breaking_the_chain(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        p = argparse.Namespace(dir=d, slug="test", root=d)
        c.log_event(p, "before")
        path = os.path.join(d, "ledger.jsonl")
        with open(path, "rb") as held, mock.patch.object(c, "LOCK_WAIT", 0.04):
            before = held.read()
            fcntl.flock(held, fcntl.LOCK_EX)
            # A regression can only hold the fixture for a second.
            timer = threading.Timer(1, fcntl.flock, (held, fcntl.LOCK_UN))
            timer.start()
            try:
                self.assertIsNone(c.log_event(p, "optional", wait=False))
                with self.assertRaisesRegex(c.LockTimeout, "ledger.jsonl"):
                    c.log_event(p, "blocked")
            finally:
                timer.cancel()
                timer.join()
            held.seek(0)
            self.assertEqual(held.read(), before)
        after = c.log_event(p, "after")
        self.assertEqual(after["prev"], c.ledger_hash(before.rstrip(b"\n")))

    def test_a_refused_finish_never_waits_two_full_lock_budgets_for_its_timings(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        p = argparse.Namespace(dir=d, slug="test", root=d)
        args = argparse.Namespace(id="T-1", dry=False)
        c.log_event(p, "before")
        t = [1000.0]

        def reject(p, args):
            args.close_cpu = ("T-1", t[0], [0.0])
            raise c.PolicyError("missing proof")

        def sleep(seconds):
            t[0] += seconds

        with open(os.path.join(d, "ledger.jsonl"), "rb") as held, mock.patch.object(c, "LOCK_WAIT", 60), \
                mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(c, "write_meta") as write, \
                mock.patch.object(cli, "_task_finish_body", side_effect=reject), \
                mock.patch.object(time, "monotonic", side_effect=lambda: t[0]), mock.patch.object(time, "sleep", sleep), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            before = held.read()
            fcntl.flock(held, fcntl.LOCK_EX)
            with self.assertRaisesRegex(c.PolicyError, "missing proof"):
                cli.task_finish(p, args)
            self.assertLessEqual(t[0] - 1000, 2.0)
            self.assertIn("ledger busy", err.getvalue())
            self.assertIn("close_cpu", err.getvalue())
            self.assertIn("close_steps", err.getvalue())
            self.assertIsNone(write.call_args.args[1]["closing"])
            held.seek(0)
            self.assertEqual(held.read(), before)
            # A required event still gets the caller's entire budget.
            start = t[0]
            with self.assertRaisesRegex(c.LockTimeout, "ledger busy"):
                c.log_event(p, "audit")
            self.assertEqual(t[0] - start, 60)
        after = c.log_event(p, "after")
        self.assertEqual(after["prev"], c.ledger_hash(before.rstrip(b"\n")))

    def test_required_ledger_wait_reports_once_and_backs_off_without_writing_unlocked(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        p = argparse.Namespace(dir=d, slug="test")
        c.log_event(p, "before")
        t = [0.0, 0]

        def sleep(seconds):
            t[0] += seconds
            t[1] += 1

        with open(os.path.join(d, "ledger.jsonl"), "rb") as held, mock.patch.object(c, "LOCK_WAIT", 60), \
                mock.patch.object(time, "monotonic", side_effect=lambda: t[0]), mock.patch.object(time, "sleep", sleep), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            fcntl.flock(held, fcntl.LOCK_EX)
            before = held.read()
            with self.assertRaises(c.LockTimeout):
                c.log_event(p, "audit")
            self.assertEqual(t[0], 60)
            self.assertLess(t[1], 800, "a minute behind a stuck writer should not wake 100 times a second")
            self.assertEqual(err.getvalue().count("ledger.jsonl"), 1)
            self.assertIn("elapsed", err.getvalue())
            self.assertIn("left", err.getvalue())
            held.seek(0)
            self.assertEqual(held.read(), before)

    def test_failed_metric_encoding_preserves_success_and_the_original_refusal(self):
        def finish(p, args):
            args.close_cpu = (args.id, time.monotonic(), [0.0])
            if args.refusal:
                raise args.refusal
            return 0

        for refusal in (None, c.PolicyError("missing proof")):
            args = argparse.Namespace(id="T-1", dry=False, refusal=refusal)
            with self.subTest(refusal=refusal), mock.patch.object(cli, "_task_finish_body", side_effect=finish), \
                    mock.patch.object(c, "log_event", side_effect=ValueError("private event payload")), \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                if refusal:
                    with self.assertRaises(c.PolicyError) as caught:
                        cli._task_finish(None, args)
                    self.assertIs(caught.exception, refusal)
                else:
                    self.assertEqual(cli._task_finish(None, args), 0)
                self.assertIn("close_cpu", err.getvalue())
                self.assertIn("ValueError", err.getvalue())
                self.assertNotIn("private event payload", err.getvalue())

    def test_a_broken_warning_stream_still_clears_the_marker_and_keeps_the_original_refusal(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        p = argparse.Namespace(dir=d, slug="test", root=d)
        err = io.StringIO()
        err.close()

        def reject(p, args):
            args.close_cpu = (args.id, time.monotonic(), [0.0])
            raise c.PolicyError("missing proof")

        with mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(c, "write_meta") as write, \
                mock.patch.object(cli, "_task_finish_body", side_effect=reject), \
                mock.patch.object(c, "log_event", side_effect=c.LockTimeout("ledger busy")), \
                contextlib.redirect_stderr(err), self.assertRaisesRegex(c.PolicyError, "missing proof"):
            cli.task_finish(p, argparse.Namespace(id="T-1", dry=False))
        self.assertEqual(write.call_count, 2)
        self.assertIsNone(write.call_args.args[1]["closing"])

    def test_an_unavailable_ledger_cannot_replace_the_reason_a_close_failed(self):
        def refused(p, args):
            args.close_cpu = ("T-1", time.monotonic(), [0.0])
            raise c.PolicyError("close refused")
        with mock.patch.object(cli, "_task_finish_body", side_effect=refused), \
                mock.patch.object(c, "log_event", side_effect=c.LockTimeout("busy")), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaisesRegex(c.PolicyError, "close refused"):
            cli._task_finish(None, argparse.Namespace(id="T-1", dry=False))
        self.assertIn("busy", err.getvalue())

    def test_a_brief_that_cannot_be_read_cannot_replace_the_reason_a_close_failed(self):
        p = argparse.Namespace(dir="/nowhere", root="/nowhere", lane=None)
        with mock.patch.object(cli, "_task_finish_body", side_effect=c.PolicyError("close refused")), \
                mock.patch.object(c, "find_brief", side_effect=c.PolicyError("another task's id")), \
                contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaisesRegex(c.PolicyError, "close refused"):
            cli._task_finish(p, argparse.Namespace(id="T-1", dry=False))
        self.assertIn("another task's id", err.getvalue())


class ReadOnlyLock(unittest.TestCase):  # T-15147
    def invoke(self, target, code):
        err = io.StringIO()
        original = os.open
        path = os.path.join(target, ".lock")

        def attempt(args):
            with c.lock(target):
                self.fail("the write must not proceed without the lock")

        def fail_lock(name, *args, **kw):
            if name == path:
                raise OSError(code, os.strerror(code), name)
            return original(name, *args, **kw)

        with mock.patch.object(cli, "_sync_in", side_effect=attempt), mock.patch.object(os, "open", fail_lock), \
                contextlib.redirect_stderr(err):
            rc = cli.main(["task", "ls"])
        return rc, err.getvalue()

    def test_a_read_only_state_lock_names_the_problem_and_the_recovery(self):
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "state_dir", return_value=root):
            rc, text = self.invoke(os.path.join(root, "project"), errno.EROFS)
            self.assertEqual(rc, 4)
            self.assertIn("read-only", text)
            self.assertIn("writable", text)
            self.assertIn(".lock", text)
            self.assertEqual(text.count("Next: sampo fsck"), 1)
            self.assertNotIn("--fix", text)

    def test_a_different_filesystem_error_or_a_sibling_lock_still_propagates(self):
        with tempfile.TemporaryDirectory() as root, mock.patch.object(c, "state_dir", return_value=os.path.join(root, "state")):
            for folder, code in (("state", errno.EIO), ("state-other", errno.EROFS)):
                with self.subTest(folder=folder), self.assertRaises(OSError) as got:
                    self.invoke(os.path.join(root, folder), code)
                self.assertEqual(got.exception.errno, code)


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

    def test_wait_for_train_names_the_lock_and_does_not_treat_a_stale_pid_as_owner(self):
        d = self.enterContext(tempfile.TemporaryDirectory())
        p = argparse.Namespace(dir=d, lane=None)
        train = os.path.join(d, "train")
        os.mkdir(train)
        t = [0.0]
        with open(os.path.join(train, ".lock"), "w") as held, mock.patch.object(c, "_alive", return_value=False), \
                mock.patch.object(time, "monotonic", side_effect=lambda: t[0]), \
                mock.patch.object(time, "sleep", side_effect=lambda s: t.__setitem__(0, t[0] + s)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            held.write(f"123 {time.time() - 1000:.1f} sampo lane train")
            held.flush()
            fcntl.flock(held, fcntl.LOCK_EX)
            with self.assertRaises(cli.UsageError):
                with cli._trunk_turn(p):
                    self.fail("a stale hint is no authority to remove a live flock")
            self.assertEqual(err.getvalue().count("waiting for the project lock"), 1)
            for text in ("train/.lock", "pid 123", "current owner unknown", "elapsed", "left"):
                self.assertIn(text, err.getvalue())

    def test_default_is_the_hook_budget(self):
        self.assertEqual(c.LOCK_WAIT, 5.0)

    def test_hook_writes_wait_one_bounded_time_and_interactive_ones_take_the_default(self):
        # T-7237: a hook's lock take is one bounded wait (_lock_retry: LOCK_QUICK twice), never a second 5 s fallback;
        # the veto, the friction capture and the close's left-out lines pass their budget (or none: the default)
        timeouts = []

        def busy(d, timeout=None, **kw):
            timeouts.append(timeout)
            raise c.LockTimeout("busy")
        p = argparse.Namespace(dir="/x", lane=None)
        with mock.patch.object(c, "lock", busy), mock.patch.object(hooks, "_lock_busy"):
            self.assertFalse(hooks._save_gate(p, {}, {}))
            self.assertLessEqual(max(timeouts), hooks.LOCK_QUICK)
            self.assertNotIn(hooks.LOCK_SLOW, timeouts)
            del timeouts[:]
            self.assertFalse(hooks._lock_free(p))
            self.assertNotIn(hooks.LOCK_SLOW, timeouts)
            del timeouts[:]
            with self.assertRaises(c.LockTimeout):
                c.add_veto(p, "never use zebra stripes", words=["zebra", "stripes"], timeout=2)
            self.assertEqual(timeouts, [2])
            del timeouts[:]
            with self.assertRaises(c.LockTimeout):
                c.add_veto(p, "never use zebra stripes", words=["zebra", "stripes"])
            self.assertEqual(timeouts, [None])
            del timeouts[:]
            with self.assertRaises(c.LockTimeout):
                cli.capture_friction(p, "why cant i launch fm code as a tui like claude?", timeout=hooks.LOCK_WORDS)
            self.assertEqual(timeouts, [hooks.LOCK_WORDS])
            del timeouts[:]
            b = mock.Mock(id="T-1", status="done")
            b.meta = {"source": "user"}
            with mock.patch("sampo.recall.answered_nongoals", return_value=["a left-out line"]), \
                    self.assertRaises(c.LockTimeout):
                cli._carry_left_out(p, b)  # no lock is taken without a pending line
            self.assertEqual(timeouts, [None])


class WaitEnv(unittest.TestCase):
    def setUp(self):
        # Stop sweeps watchdog markers. The dummy CLI must never reconcile the current checkout.
        state = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(mock.patch.dict(os.environ, FOREMAN_STATE=state))
        self.enterContext(mock.patch.object(cli, "_fold_trunk_red"))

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
        self.assertEqual([float(x) for x in seen], [1.0])
        self.assertNotIn(os.environ.get("SAMPO_LOCK_WAIT"), ("1", *seen))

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
        def quiet():
            # Observe the environment a child inherits before the embedded hook returns.
            self.assertEqual(os.environ["SAMPO_LOCK_WAIT"], "5")
            self.assertEqual(c.mirror_env(dict(os.environ))["FOREMAN_LOCK_WAIT"], "5")
            return True

        waits = {"SAMPO_LOCK_WAIT": "60", "FOREMAN_LOCK_WAIT": "17"}
        with mock.patch.dict(os.environ, waits), mock.patch.object(hooks, "_quiet", side_effect=quiet) as probe:
            self.assertEqual(hooks.run("Stop", "{}"), 0)
            probe.assert_called_once()
            self.assertEqual({k: os.environ[k] for k in waits}, waits)

    def test_hook_failure_restores_a_legacy_only_wait_and_leaves_the_other_name_absent(self):
        with mock.patch.dict(os.environ, {"FOREMAN_LOCK_WAIT": "17"}), \
                mock.patch.object(hooks, "_run_body", side_effect=RuntimeError("interrupted")):
            os.environ.pop("SAMPO_LOCK_WAIT", None)
            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                hooks.run("Stop", "{}")
            self.assertNotIn("SAMPO_LOCK_WAIT", os.environ)
            self.assertEqual(os.environ["FOREMAN_LOCK_WAIT"], "17")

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
        project = argparse.Namespace(dir=self.enterContext(tempfile.TemporaryDirectory()))
        cases = [(c.drop_veto, (project, 1)),
                 (c.restore_veto, (project, 1)),
                 (c.drop_rule, (project, 1)),
                 (c.note_flakes, (project, [], "tree"))]
        for fn, args in cases:
            seen = []

            def fake(d, timeout=None, **kw):
                seen.append(timeout)
                raise Seen()
            # Exercise the lock path in the fixture's own state. Overridden state refuses the write earlier.
            with mock.patch.object(c, "lock", fake), mock.patch.object(c, "consent_overridden", return_value=False):
                try:
                    fn(*args)
                except Seen:
                    pass
            self.assertEqual(seen, [None], fn.__name__)


if __name__ == "__main__":
    unittest.main()
