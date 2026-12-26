"""T-7455. Smoke stops at its first failure. A failed stack can retry once on the serial path.

A train smokes the merged tree, then the final tree only if it changed (test_train_hooksmoke).
test_lane_land covers LOCK_RETRIES (three retries) and CLOSE_RETRIES (two per finish run).
test_train.T4412RetryAfterLanding covers one requeue per left-out lane after another train lands.
"""
# map-links: plugin/lib/sampo/hooksmoke.py, plugin/lib/sampo/train.py
import contextlib
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from helpers import LIB  # noqa: F401
from sampo import core as c, hooksmoke, train


class BreakerRepeatLoops(unittest.TestCase):
    def test_a_failing_smoke_payload_is_run_once(self):
        with tempfile.TemporaryDirectory() as plugin:
            hook = Path(plugin, "hooks", "hook")
            hook.parent.mkdir()
            hook.touch()
            failure = subprocess.CompletedProcess([], 1, b"", b"bad hook")
            with mock.patch.object(hooksmoke, "_call", return_value=failure) as run:  # T-7198
                ok, why = hooksmoke.run(plugin)
            self.assertFalse(ok)
            self.assertIn("bad hook", why)
            run.assert_called_once()

    def test_a_failed_stacked_smoke_gets_only_one_serial_attempt(self):
        error = c.PolicyError("hook smoke did not pass")
        with mock.patch.object(train, "_Stack") as stack, \
                mock.patch.object(train, "_run", side_effect=error) as first, \
                mock.patch.object(train, "_train_run_lock", return_value=contextlib.nullcontext()), \
                mock.patch.object(train, "_run_held", side_effect=error) as retry, \
                mock.patch.object(c, "log_event"):
            stack.return_value.landed = False
            with self.assertRaisesRegex(c.PolicyError, "hook smoke"):
                train._stacked(object(), "/fixture", ["T-1"], {}, False, None)
        first.assert_called_once()
        retry.assert_called_once()

    def test_a_failure_after_landing_cannot_start_the_serial_fallback(self):
        failure = c.PolicyError("late failure after publication")
        with mock.patch.object(train, "_Stack") as stack, \
                mock.patch.object(train, "_run", side_effect=failure) as run, \
                mock.patch.object(train, "_train_run_lock") as lock, \
                mock.patch.object(train, "_run_held") as retry, mock.patch.object(c, "log_event") as log:
            stack.return_value.landed = True
            with self.assertRaises(c.PolicyError) as raised:
                train._stacked(object(), "/fixture", ["T-1"], {}, False, None)
        self.assertIs(raised.exception, failure)
        stack.return_value.close.assert_called_once_with()
        run.assert_called_once()
        lock.assert_not_called()
        retry.assert_not_called()
        log.assert_not_called()
