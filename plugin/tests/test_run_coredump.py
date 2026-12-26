"""T-7361: a test worker that run.py ends (its timeout, or a SIGTERM from outside) gets its stacks by SIGUSR2 and is then
SIGKILLed, never SIGABRTed. SIGABRT's default action dumps a core, and on this kernel systemd-coredump starts a helper
for each one even with RLIMIT_CORE=1 (2012 in 6 h on 2026-11-27). faulthandler prints 'Fatal Python error: Aborted' for
a SIGABRT and only the stack for SIGUSR2, so that header is the proof that no SIGABRT was sent."""
import os
import shutil
import signal
import tempfile
import time
import unittest

from test_run_sigterm import _run, _sleeping

HERE = os.path.dirname(os.path.abspath(__file__))
# the class runs in the scratch folder (its cwd is run.py's HERE); kid.pid marks that it is running
SLEEPER = ("import os, time, unittest\n"
           "class S(unittest.TestCase):\n"
           "    def test_s(self):\n"
           "        with open('kid.tmp', 'w') as out: out.write(str(os.getpid()))\n"
           "        os.replace('kid.tmp', 'kid.pid')  # whole or absent, never read half-made\n"
           "        time.sleep(120)\n")
STACK = r"(?m)^(Current thread|Thread) 0x"


def _folder(d):
    shutil.copy(os.path.join(HERE, "run.py"), d)
    with open(os.path.join(d, "test_a_sleep.py"), "w") as f:
        f.write(SLEEPER)


class StacksNotAbort(unittest.TestCase):
    RUNS_TEST_RUNNER = True

    def test_a_timed_out_class_gets_its_stacks_by_usr2_and_no_abort(self):  # timeout
        with tempfile.TemporaryDirectory() as d:
            _folder(d)
            p = _run(d, "--timeout", "3", "test_a_sleep")
            _, err = p.communicate(timeout=120)
            self.assertIn("killed (T-1808)", err)
            self.assertRegex(err, STACK)  # the stacks were written
            self.assertIn("in test_s", err)  # ...and they show the class's own frame
            self.assertNotIn("Fatal Python error", err)  # no SIGABRT: no core dump, no systemd-coredump helper

    def test_a_run_ended_from_outside_gets_its_stacks_by_usr2_and_no_abort(self):  # run-end
        with tempfile.TemporaryDirectory() as d:
            _folder(d)
            p = _run(d)
            _sleeping(d, runner=p)
            p.send_signal(signal.SIGTERM)
            t0 = time.time()
            _, err = p.communicate(timeout=60)
            self.assertLess(time.time() - t0, 30)
            self.assertIn("ended from outside (SIGTERM)", err)
            self.assertRegex(err, STACK)
            self.assertNotIn("Fatal Python error", err)
