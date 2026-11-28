"""T-7361: a test worker that run.py ends (its timeout, or a SIGTERM from outside) gets its stacks by SIGUSR2 and is then
SIGKILLed, never SIGABRTed. SIGABRT's default action dumps a core, and on this kernel systemd-coredump starts a helper
for each one even with RLIMIT_CORE=1 (2012 in 6 h on 2026-11-27). faulthandler prints 'Fatal Python error: Aborted' for
a SIGABRT and only the stack for SIGUSR2, so that header is the proof that no SIGABRT was sent."""
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# the class runs in the scratch folder (its cwd is run.py's HERE); started marks that it is running
SLEEPER = ("import os, time, unittest\n"
           "class S(unittest.TestCase):\n"
           "    def test_s(self):\n"
           "        open('started.tmp', 'w').close()\n"
           "        os.replace('started.tmp', 'started')  # whole or absent, never read half-made\n"
           "        time.sleep(120)\n")
STACK = r"(?m)^(Current thread|Thread) 0x"


def _folder(d):
    shutil.copy(os.path.join(HERE, "run.py"), d)
    with open(os.path.join(d, "test_a_sleep.py"), "w") as f:
        f.write(SLEEPER)


def _run(d, *args):
    """run.py one class at a time as a subprocess in d, with its own times file and cache"""
    env = dict(os.environ, FOREMAN_NO_TEST_CACHE="1", FM_TEST_TIMES=os.path.join(d, "times.json"),
               XDG_CACHE_HOME=os.path.join(d, "cache"), FOREMAN_FORK_CLI="0")
    return subprocess.Popen([sys.executable, os.path.join(d, "run.py"), "-j", "1", *args], cwd=d,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)


def _started(d, timeout=120):
    end = time.time() + timeout
    while not os.path.exists(os.path.join(d, "started")):
        if time.time() > end:
            raise AssertionError("the sleeping class never started")
        time.sleep(0.1)


class StacksNotAbort(unittest.TestCase):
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
            _started(d)
            p.send_signal(signal.SIGTERM)
            t0 = time.time()
            _, err = p.communicate(timeout=60)
            self.assertLess(time.time() - t0, 30)
            self.assertIn("ended from outside (SIGTERM)", err)
            self.assertRegex(err, STACK)
            self.assertNotIn("Fatal Python error", err)
