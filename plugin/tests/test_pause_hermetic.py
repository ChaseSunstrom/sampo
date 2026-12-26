"""T-11019: no test reads the machine's real pause. A PANIC in the user's own state folder (a machine-wide pause, or one a
session left there) stops the drive, the launchers and fm run for whoever reads it, so a test that ran while it was on
failed for a reason that was never its own. The harness isolates the real state the way it isolates the home: setUp, the
fixtures fm children run through (fm_trusting, hook_trusting) and the pilot a sweep starts each give a test's home as the
only state a restriction reads. A test that wants a pause sets its own, in its own home.
"""
import os
import types
from unittest import mock

from helpers import SampoTestCase

from sampo import core as c

REAL_STATE_DIRS = c.real_state_dirs  # the function as the harness found it, before any test patches it


class RealPauseIsNotRead(SampoTestCase):
    def account(self):
        """An account whose own state folder is under this test's tree: where the real pause would live, never the user's."""
        base = os.path.join(self.tmp, "account", ".claude")
        pw = types.SimpleNamespace(pw_dir=os.path.dirname(base), pw_name="someone", pw_uid=os.getuid(), pw_gid=os.getgid())
        return pw, base

    def test_a_pause_planted_where_the_real_one_lives_is_not_read(self):
        pw, base = self.account()
        with mock.patch.object(c, "_account", return_value=(pw, base)):
            real = REAL_STATE_DIRS()[0]  # the folder the account's real state is, as the unpatched reader names it
        os.makedirs(real)
        with open(os.path.join(real, "PANIC"), "w", encoding="utf-8") as f:
            f.write("2026-12-06T00:00:00Z [hard]\n")
        # a moved state, as an environment that points away from the account makes it: the readers of a restriction run
        with mock.patch.object(c, "_account", return_value=(pw, base)), \
                mock.patch.object(c, "consent_overridden", return_value=True):
            self.assertFalse(c.panicked(), f"the test read the real pause in {real}")
            self.assertFalse(c.panicked(hard=True))

    def test_a_fresh_test_home_reads_not_paused_in_a_child_too(self):
        # an fm child of the test reads the user's real state as the account's own: the machine's pause (when it is on)
        # must not show in it, and a fresh home has no pause of its own
        p = self.fm("pause")
        self.assertIn("Not paused", p.stdout, p.stdout)
