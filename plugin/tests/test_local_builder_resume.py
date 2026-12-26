"""T-5906: a local lane that stops is resumed or recovered as a local run (`sampo lane local ID`), never as a Claude agent;
its stopped run's process record is cleared; and the commit's LESSON and NUMBERS trailers come from the run, not a bare none.

Kept apart from test_lanes.py (the LocalBuilder class there covers the brief itself)."""
import argparse
import contextlib
import io
import json
import os
import subprocess
import tempfile
import shutil
import signal
import sys
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes
from sampo import smith


class LocalBuilderResume(ForemanTestCase):
    """T-5906: the resume of a local lane (its branch kept) keeps it local unless the local run escalated to Claude."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("lane", "max", "20")
        self.p = c.find_project(self.repo)

    def task(self, tier="S"):
        out = self.fm("task", "new", f"Local {tier}", "--type", "FEATURE", "--tier", tier, "--ac", "ok :: true",
                      "--step", "s", "--scope", "made.txt", "--json").stdout
        tid = json.JSONDecoder().raw_decode(out)[0]["id"]
        self.fm("task", "set", tid, "approved=true", check=False)
        return tid

    def brief(self, tid, resume=False, profile="jarvis", model=None):
        """The brief in this process with the local profile probe stubbed: (json answer, stderr). resume: the kept-branch
        brief a resume or recover writes (resume_branch set), as slanes.resume does."""
        out, err = io.StringIO(), io.StringIO()
        kw = {"resume_branch": f"foreman/{tid}", "check": False, "resumed": True} if resume else {}
        with mock.patch.object(slanes, "local_profile", return_value=profile), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            slanes.builder_brief(self.p, c.find_brief(self.p, tid), argparse.Namespace(model=("local" if not resume else model),
                                                                                       json=True), **kw)
        return json.loads(out.getvalue()), err.getvalue()

    def test_a_resumed_local_lane_relaunches_its_local_run_never_a_claude_agent(self):
        tid = self.task()
        self.brief(tid)
        got, _ = self.brief(tid, resume=True)
        self.assertEqual(got["model"], "local", got)
        self.assertEqual(got["route"], "resumed local run: sampo code on jarvis")
        self.assertEqual(got["agent"], f"sampo lane local {tid}", "the relaunch is the local run's command")
        self.assertNotIn("subagent_type", got["agent"])
        self.assertEqual(c.find_brief(self.p, tid).meta["builder_model"], "local")

    def test_explicit_model_wins_even_when_the_previous_local_profile_is_down(self):
        tid = self.task()
        self.brief(tid)
        got, _ = self.brief(tid, resume=True, profile=None, model="sonnet")
        self.assertEqual((got["model"], got["route"]), ("sonnet", "--model sonnet"))
        self.assertIn('model: "sonnet"', got["agent"])
        self.assertNotIn("builder_local", c.find_brief(self.p, tid).meta)

    def test_a_loopback_only_assignment_is_never_resumed_on_an_unrestricted_profile(self):
        tid = self.task()
        self.brief(tid)
        b = c.find_brief(self.p, tid)
        b.meta["builder_local_contract"] = slanes._local_contract(b)
        c.save_brief(self.p, b)
        with mock.patch.dict(os.environ, {"SAMPO_LOCAL_ONLY": "0"}), self.assertRaisesRegex(c.PolicyError, "local-only"):
            self.brief(tid, resume=True)

    def test_a_loopback_resume_does_not_choose_another_available_profile(self):
        tid = self.task()
        self.brief(tid, profile="assigned")
        b = c.find_brief(self.p, tid)
        b.meta["builder_local_contract"] = slanes._local_contract(b)
        with mock.patch.dict(os.environ, {"SAMPO_LOCAL_ONLY": "1"}), \
                mock.patch.object(slanes, "local_profile", side_effect=lambda p, required=None: None if required else "other"):
            with self.assertRaisesRegex(c.PolicyError, "unavailable"):
                slanes._resume_local_profile(self.p, b, argparse.Namespace(model=None))

    def test_a_retiered_local_lane_cannot_implicitly_relaunch_locally(self):
        tid = self.task()
        self.brief(tid)
        b = c.find_brief(self.p, tid)
        b.meta["tier"] = "M"
        c.save_brief(self.p, b)
        with self.assertRaisesRegex(c.PolicyError, "S task only"):
            self.brief(tid, resume=True)

    def test_an_unavailable_local_resume_never_substitutes_a_paid_builder(self):
        tid = self.task()
        self.brief(tid)
        b = c.find_brief(self.p, tid)
        for model, source in ((None, "resumed local run"), ("local", "--model local")):
            with self.subTest(model=model), self.assertRaisesRegex(c.PolicyError, source + " unavailable"):
                self.brief(tid, resume=True, profile=None, model=model)
        with mock.patch.object(slanes, "local_profile", return_value=None), \
                self.assertRaisesRegex(c.PolicyError, "resumed local run unavailable"):
            slanes.resume(self.p, b, self.repo, argparse.Namespace(model=None, json=True, force=None), ended=True)
        self.assertEqual(c.find_brief(self.p, tid).render(), b.render())

    def test_a_local_lane_whose_local_run_escalated_resumes_as_a_claude_builder(self):
        tid = self.task()
        self.brief(tid)
        b = c.find_brief(self.p, tid)
        b.meta["local_escalated"] = c.now()
        c.save_brief(self.p, b)
        got, _ = self.brief(tid, resume=True)
        self.assertNotEqual(got["model"], "local", "the escalation hands the lane to Claude, as before")
        self.assertIn('subagent_type: "sampo:builder"', got["agent"])

    def test_resuming_a_stopped_local_run_clears_its_builder_proc(self):
        tid = self.task()
        self.brief(tid)
        b = c.find_brief(self.p, tid)
        b.meta["builder_proc"] = "some-host|999999|123"  # a dead run's process record
        b.meta["lane"] = os.path.join(self.repo, "no-such-lane")  # the worktree is gone: nothing to keep
        c.save_brief(self.p, b)
        with mock.patch.object(slanes, "local_profile", return_value="jarvis"):
            slanes.resume(self.p, c.find_brief(self.p, tid), self.repo,
                          argparse.Namespace(model=None, json=True, force=None), ended=True)
        self.assertNotIn("builder_proc", c.find_brief(self.p, tid).meta, "a stopped run's process record goes with the lane")


class LocalRunTrailers(ForemanTestCase):
    """T-5906: `sampo code --lane` writes LESSON and NUMBERS from the run's own record (its first red check, its turns,
    its tokens), and says none only when the run had nothing to say."""

    ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}

    def lane_repo(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        git = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a],  # noqa: E731
                                        check=True, capture_output=True, text=True).stdout
        git("init", "-q")
        git("commit", "-q", "--allow-empty", "-m", "start")
        return d, git

    def finish(self, d, **facts):
        """Run smith._finish_lane on lane d with the run's facts set (a Run stand-in with every field the lane reads)."""
        run = mock.Mock(root=d, tid="T-9999", plan={"title": "Make the thing"}, worker=None, usd=None, check_secs=None,
                        first_red=None, turns=0, tokens=[0, 0], count={"first_edit": None},
                        audits_figure=None)  # T-6525: a bare Mock's repr would be read as the figure
        for k, v in facts.items():
            setattr(run, k, v)
        with mock.patch.dict(os.environ, self.ENV):
            smith._finish_lane(run, {"name": "jarvis"})

    def trailers(self, d, base):
        from sampo import lanes
        return lanes.lane_trailers(d, base, "T-9999")

    def test_failed_commit_keeps_its_own_files_available_for_the_next_attempt(self):
        d, git = self.lane_repo()
        with open(os.path.join(d, "made.py"), "w", encoding="utf-8") as f:
            f.write("fixture\n")
        real = smith._git

        def refuse(root, verb, *args):
            if verb == "commit":
                return subprocess.CompletedProcess([], 1, b"", b"fixture refusal")
            return real(root, verb, *args)

        with mock.patch.object(smith, "_git", side_effect=refuse), self.assertRaisesRegex(smith.Blocked, "fixture refusal"):
            self.finish(d)
        self.assertEqual(git("diff", "--cached", "--name-only"), "")
        self.finish(d)
        self.assertEqual(git("show", "--format=", "--name-only", "HEAD").splitlines(), ["made.py"])

    def test_preexisting_staged_files_stay_out_of_both_worker_commits(self):
        for finish in (True, False):
            with self.subTest(finish=finish):
                d, git = self.lane_repo()
                for rel in ("unrelated.txt", ".env.fixture", "made.py"):
                    with open(os.path.join(d, rel), "w", encoding="utf-8") as f:
                        f.write("fixture\n")
                git("add", "--", "unrelated.txt", ".env.fixture")
                if finish:
                    self.finish(d, orig={"made.py": None})
                else:
                    run = mock.Mock(root=d, tid="T-9999", guided=True, worker=None, read_only=False, no_commit=False,
                                    keep_cmd="check", keep_state="green", orig={"made.py": None})
                    with mock.patch.dict(os.environ, self.ENV):
                        note = smith._kept_step(run, mock.Mock(status=smith.CODE_OUT_OF_TIME), None)
                    self.assertIn("committed as", note)
                self.assertEqual(git("show", "--format=", "--name-only", "HEAD").splitlines(), ["made.py"])
                self.assertEqual(git("diff", "--cached", "--name-only").splitlines(), [".env.fixture", "unrelated.txt"])

    def test_first_failure_survives_a_restart_and_a_green_retry_without_command_secrets(self):
        for code, cmd, expected in ((None, "TOKEN=fixture-private pytest", "timed out"),
                                    (1, "curl -H 'Authorization: Bearer fixture-private' localhost", "went red")):
            with self.subTest(code=code):
                d, git = self.lane_repo()
                base = git("rev-parse", "HEAD").strip()
                args = argparse.Namespace(escalate=None, max_steps=None)
                jdir = tempfile.mkdtemp()
                self.addCleanup(shutil.rmtree, jdir, True)
                run = smith.Run(args, d, jdir)
                run.tid, run.request = "T-9999", "fixture"
                run.plan = {"criteria": [{"verify": "true"}, {"verify": cmd}]}
                smith._journal_start(run, None)
                run.log(kind="action")
                run.note_fail(cmd, code, "")
                run.note_fail("true", 1, "")
                with open(run.journal, encoding="utf-8") as journal:
                    raw = journal.read()
                self.assertNotIn("fixture-private", raw)
                self.assertEqual(sum(json.loads(line)["kind"] == "first_red" for line in raw.splitlines()), 1)
                resumed = smith.Run(args, d, jdir)
                smith._load(resumed, run.tid)
                resumed.note_fail(resumed.plan["criteria"][1]["verify"], 0, "")
                with open(os.path.join(d, "made.py"), "w", encoding="utf-8") as f:
                    f.write("x = 1\n")
                self.finish(d, first_red=resumed.first_red)
                self.assertIn("criterion 2 " + expected, self.trailers(d, base)["lesson"])
                self.assertNotIn("fixture-private", git("log", "-1", "--format=%B"))

    def test_legacy_verify_failures_survive_replay_and_out_of_range_rows_do_not_count(self):
        with tempfile.TemporaryDirectory() as d:
            run = smith.Run(argparse.Namespace(escalate=None, max_steps=None), d, d)
            rows = [dict(kind="start", task="T-9999", plan={"criteria": [{"verify": "true"}]}, request="fixture"),
                    dict(kind="first_red", criterion=True, timed_out=True),
                    dict(kind="first_red", criterion=2, timed_out=True),
                    dict(kind="verify", failed=[1]), dict(kind="verify", failed=[])]
            with open(os.path.join(d, "T-9999.jsonl"), "w", encoding="utf-8") as f:
                for row in rows:
                    print(json.dumps(row), file=f)
            smith._load(run, "T-9999")
            self.assertEqual(run.first_red, (1, "command withheld"))

    def test_the_commit_does_not_trust_a_raw_legacy_check_label(self):
        d, git = self.lane_repo()
        with open(os.path.join(d, "made.py"), "w", encoding="utf-8") as f:
            f.write("x = 1\n")
        self.finish(d, first_red=(1, "pytest --token fixture-private"))
        self.assertNotIn("fixture-private", git("log", "-1", "--format=%B"))

    def test_the_lesson_names_the_first_red_check_and_the_numbers_the_run(self):
        d, git = self.lane_repo()
        base = git("rev-parse", "HEAD").strip()
        with open(os.path.join(d, "made.py"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.finish(d, first_red=(2, "python3 check_calc.py"), turns=7, tokens=[1200, 340], check_secs=12.4,
                    count={"first_edit": 3})
        got = self.trailers(d, base)
        self.assertEqual(got.get("lesson"), "criterion 2 went red on its first check (python3 check_calc.py); the run fixed "
                                            "it before the commit")
        self.assertEqual(got.get("numbers"), "7 turns, first edit on turn 3, tokens 1200 in / 340 out, checks 12 s")

    def test_a_run_green_on_its_first_check_says_so_and_has_no_bare_none(self):
        d, git = self.lane_repo()
        base = git("rev-parse", "HEAD").strip()
        with open(os.path.join(d, "made.py"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.finish(d, turns=2, tokens=[90, 10], count={"first_edit": None})
        got = self.trailers(d, base)
        self.assertEqual(got.get("lesson"), "none: every criterion passed on the run's first check")
        self.assertEqual(got.get("numbers"), "2 turns, no edit, tokens 90 in / 10 out")
        self.assertNotIn("none: local run, not measured", git("log", "-1", "--format=%B"))


class LocalWrapperDeath(unittest.TestCase):  # T-5910: a SIGKILLed local-builder wrapper takes its sampo code child with it
    """A real wrapper process runs lanes._local_code; its `sampo code` child is a stub that writes its pid and sleeps.
    SIGKILL to the wrapper runs no SIGTERM handler, so only the kernel can end the child (PR_SET_PDEATHSIG): a second
    local launch must never find the first run still live."""

    WRAPPER = (
        "import sys\n"
        "from types import SimpleNamespace\n"
        "from unittest import mock\n"
        "from sampo import core as c\n"
        "from sampo import lanes as slanes\n"
        "lane, root = sys.argv[1], sys.argv[2]\n"
        "c.PLUGIN_ROOT = root\n"
        "with mock.patch.object(slanes, 'local_argv', return_value=['x', root]), \\\n"
        "        mock.patch.object(slanes, 'local_deadline', return_value=60), \\\n"
        "        mock.patch.object(slanes, '_local_steps', return_value=[]):\n"
        "    slanes._local_code(None, SimpleNamespace(id='T-1', meta={}), lane, 'jarvis')\n"
    )
    GRANDCHILD = (  # the Claude session the sampo code child runs: it must end with the wrapper too
        "import os, sys, time\n"
        "open(os.path.join(sys.argv[1], 'grand.pid'), 'w').write(str(os.getpid()))\n"
        "time.sleep(60)\n"
    )
    CHILD = (
        "import os, sys, time\n"
        "from sampo import ideas\n"
        "open(os.path.join(sys.argv[1], 'child.pid'), 'w').write(str(os.getpid()))\n"
        "ideas._popen([sys.executable, os.path.join(sys.argv[1], 'grandchild.py'), sys.argv[1]], 60)\n"
        "time.sleep(60)\n"
    )
    CHILD_RUN_BOUNDED = (  # the Claude worker a code child starts through smith.run_bounded (not ideas._popen)
        "import os, sys, time\n"
        "import shlex\n"
        "from sampo import smith\n"
        "open(os.path.join(sys.argv[1], 'child.pid'), 'w').write(str(os.getpid()))\n"
        "cmd = ' '.join(shlex.quote(a) for a in [sys.executable, os.path.join(sys.argv[1], 'grandchild.py'), sys.argv[1]])\n"
        "smith.run_bounded(cmd, sys.argv[1], 60, reap=True)\n"
        "time.sleep(60)\n"
    )

    @staticmethod
    def _alive(pid):
        try:
            with open(f"/proc/{pid}/stat") as f:
                return f.read().rsplit(") ", 1)[1].split()[0] != "Z"  # a zombie has exited
        except OSError:
            return False

    def _left(self, **pids):
        """T-14717: each named process still there, with its state and its parent, so a failure says which one lived."""
        left = {}
        for name, pid in pids.items():
            if self._alive(pid):
                with contextlib.suppress(OSError, IndexError), open(f"/proc/{pid}/stat") as f:
                    state, parent = f.read().rsplit(") ", 1)[1].split()[:2]
                    left[name] = f"pid {pid}, state {state}, parent {parent}"
        return left

    @staticmethod
    def _start_ticks(pid):
        """T-12673: a pid's start time in clock ticks (/proc/PID/stat field 22). The kernel reuses pids, so a pid is
        only the same process while its start time still matches the one read with it; None when it has no entry."""
        try:
            with open(f"/proc/{pid}/stat") as f:
                return f.read().rsplit(") ", 1)[1].split()[19]
        except (OSError, IndexError):
            return None

    def _read_pid(self, path):
        """A pid from its file, with its start time recorded in the same read."""
        with open(path, encoding="utf-8") as f:
            pid = int(f.read())
        return pid, self._start_ticks(pid)

    def _kill_if_same(self, pid, ticks):
        """SIGKILL the pid only while it still has the start time recorded with it; True when a signal was sent."""
        if pid is None or ticks is None or self._start_ticks(pid) != ticks:
            return False  # never signal a pid the kernel may have reused
        os.kill(pid, signal.SIGKILL)
        return True

    def test_a_recorded_start_time_that_no_longer_matches_sends_no_signal(self):  # T-12673
        if not sys.platform.startswith("linux"):
            self.skipTest("/proc is Linux's")
        sleeper = subprocess.Popen(["sleep", "60"])
        self.addCleanup(sleeper.wait)
        self.addCleanup(sleeper.kill)
        ticks = self._start_ticks(sleeper.pid)
        self.assertIsNotNone(ticks, "the sleeper has a start time")
        self.assertFalse(self._kill_if_same(sleeper.pid, ticks + "0"), "a mismatched start time sends nothing")
        self.assertIsNone(sleeper.poll(), "the sleeper is still running after a mismatch")
        self.assertTrue(self._kill_if_same(sleeper.pid, ticks), "the matching start time is signalled")
        self.assertEqual(sleeper.wait(timeout=10), -signal.SIGKILL)

    def test_a_process_that_lives_on_is_named_with_its_state(self):  # T-14717
        if not sys.platform.startswith("linux"):
            self.skipTest("/proc is Linux's")
        sleeper = subprocess.Popen(["sleep", "60"])
        self.addCleanup(sleeper.wait)
        self.addCleanup(sleeper.kill)
        gone = subprocess.Popen(["true"])
        gone.wait()
        left = self._left(child=gone.pid, grandchild=sleeper.pid)
        self.assertEqual(list(left), ["grandchild"])
        self.assertRegex(left["grandchild"], rf"^pid {sleeper.pid}, state [A-Z], parent {os.getpid()}$")

    def test_sigkill_wrapper_ends_its_code_child(self):
        self._sigkill_wrapper_ends_all(self.CHILD)

    def test_sigkill_wrapper_ends_a_run_bounded_worker(self):  # T-5910 review: the worker through run_bounded dies too
        self._sigkill_wrapper_ends_all(self.CHILD_RUN_BOUNDED)

    def _tree(self, tmp, child_src):
        """The stub sampo code child, its grandchild and the wrapper script under tmp; the env that runs the wrapper.
        T-10938: FOREMAN_STATE points at tmp/state, so the registry lines a run writes never reach the real state."""
        os.makedirs(os.path.join(tmp, "bin"))
        with open(os.path.join(tmp, "bin", "sampo"), "w", encoding="utf-8") as f:
            f.write(child_src)
        with open(os.path.join(tmp, "grandchild.py"), "w", encoding="utf-8") as f:
            f.write(self.GRANDCHILD)
        wrapper = os.path.join(tmp, "wrapper.py")
        with open(wrapper, "w", encoding="utf-8") as f:
            f.write(self.WRAPPER)
        libdir = os.path.dirname(os.path.dirname(os.path.abspath(slanes.__file__)))
        return wrapper, dict(os.environ, PYTHONPATH=libdir, FOREMAN_STATE=os.path.join(tmp, "state"))

    def _sigkill_wrapper_ends_all(self, child_src):
        if not sys.platform.startswith("linux"):
            self.skipTest("PR_SET_PDEATHSIG is Linux's")
        with tempfile.TemporaryDirectory() as tmp:
            wrapper, env = self._tree(tmp, child_src)
            proc = subprocess.Popen([sys.executable, wrapper, tmp, tmp], env=env)
            pidfile = os.path.join(tmp, "child.pid")
            left = {"wrapper": "never killed"}
            child = grand = child_ticks = grand_ticks = None  # T-12673: each pid with the start time read with it
            try:
                end = time.time() + 20
                while not os.path.exists(pidfile) and proc.poll() is None and time.time() < end:
                    time.sleep(0.05)
                self.assertTrue(os.path.exists(pidfile), "the stub sampo code child never started")
                child, child_ticks = self._read_pid(pidfile)
                grandpid = os.path.join(tmp, "grand.pid")
                while not os.path.exists(grandpid) and time.time() < end:
                    time.sleep(0.05)
                self.assertTrue(os.path.exists(grandpid), "the grandchild never started")
                grand, grand_ticks = self._read_pid(grandpid)
                os.kill(proc.pid, signal.SIGKILL)
                proc.wait(timeout=10)
                end = time.time() + 20  # T-14717: 5 s was too short in a full run; the stubs sleep 60 s, so one that is not killed still shows
                while (left := self._left(child=child, grandchild=grand)) and time.time() < end:
                    time.sleep(0.05)
            finally:
                if proc.poll() is None:
                    proc.kill()
                self._kill_if_same(child, child_ticks)  # never leave a stub sleeping; a reused pid is not signalled
                self._kill_if_same(grand, grand_ticks)
            self.assertEqual(left, {}, "outlived its SIGKILLed wrapper")

    # T-10938: the sampo code child a local builder starts gets a state/children entry like any ideas._popen child, so
    # the SessionStart sweep can find it after a SIGKILLed wrapper; PDEATHSIG still ends it.
    CHILD_SLEEP = (  # the child registers itself (the entry is written by the wrapper) and sleeps
        "import os, sys, time\n"
        "open(os.path.join(sys.argv[1], 'child.pid'), 'w').write(str(os.getpid()))\n"
        "time.sleep(60)\n"
    )
    CHILD_EXIT = (  # the child waits for its own entry, records whether it was there, and exits normally
        "import os, sys, time\n"
        "me = os.getpid()\n"
        "reg = os.path.join(os.environ['FOREMAN_STATE'], 'children', str(me))\n"
        "open(os.path.join(sys.argv[1], 'child.pid'), 'w').write(str(me))\n"
        "end = time.time() + 10\n"
        "while not os.path.exists(reg) and time.time() < end:\n"
        "    time.sleep(0.02)\n"
        "open(os.path.join(sys.argv[1], 'seen.txt'), 'w').write(str(os.path.exists(reg)))\n"
    )

    @staticmethod
    def _wait_for(path, timeout=20):
        end = time.time() + timeout
        while not os.path.exists(path) and time.time() < end:
            time.sleep(0.05)
        return os.path.exists(path)

    def test_local_child_is_registered(self):
        if not sys.platform.startswith("linux"):
            self.skipTest("PR_SET_PDEATHSIG is Linux's")
        with tempfile.TemporaryDirectory() as tmp:
            wrapper, env = self._tree(tmp, self.CHILD_SLEEP)
            proc = subprocess.Popen([sys.executable, wrapper, tmp, tmp], env=env)
            child = child_ticks = None
            try:
                self.assertTrue(self._wait_for(os.path.join(tmp, "child.pid")), "the stub sampo code child never started")
                child, child_ticks = self._read_pid(os.path.join(tmp, "child.pid"))  # T-12673: start time read with the pid
                reg = os.path.join(tmp, "state", "children", str(child))
                self.assertTrue(self._wait_for(reg), "a sampo code child started by a local builder has no state/children entry")
            finally:
                proc.terminate()  # a stopped wrapper ends its child's group and forgets the entry
                proc.wait(timeout=30)
                self._kill_if_same(child, child_ticks)  # never signal a pid that may have been reused

    def test_local_child_forgotten_on_finish(self):
        if not sys.platform.startswith("linux"):
            self.skipTest("PR_SET_PDEATHSIG is Linux's")
        with tempfile.TemporaryDirectory() as tmp:
            wrapper, env = self._tree(tmp, self.CHILD_EXIT)
            subprocess.run([sys.executable, wrapper, tmp, tmp], env=env, timeout=60, check=True)
            with open(os.path.join(tmp, "seen.txt"), encoding="utf-8") as f:
                self.assertEqual(f.read(), "True", "the child was not registered while it ran")
            with open(os.path.join(tmp, "child.pid"), encoding="utf-8") as f:
                child = int(f.read())
            self.assertFalse(os.path.exists(os.path.join(tmp, "state", "children", str(child))),
                             "the local builder's child registry entry outlived its normal finish")

    def test_local_child_registered_after_wrapper_sigkill(self):
        if not sys.platform.startswith("linux"):
            self.skipTest("PR_SET_PDEATHSIG is Linux's")
        with tempfile.TemporaryDirectory() as tmp:
            wrapper, env = self._tree(tmp, self.CHILD_SLEEP)
            from sampo import cli
            project = argparse.Namespace(root=tmp, dir=tmp)
            c.write_meta(project, {"paused": True})
            brief = c.Brief.parse("---\nid: T-1\ntype: FIX\ntier: S\nstatus: active\n---\n# T-1: a task\n",
                                  os.path.join(tmp, "tasks", "T-1.md"))
            brief.meta.update(builder_model=slanes.LOCAL, builder_local="jarvis")

            # T-10939: keep the launch gate, pid stamping and wrapper real. Only the CLI,
            # endpoint and task store are fixtures. The first child sleeps, the successor exits.
            def install(child):
                with open(os.path.join(tmp, "bin", "sampo"), "w", encoding="utf-8") as f:
                    f.write("import os, sys\nif '--foreground' in sys.argv:\n"
                            f"    os.execv(sys.executable, [sys.executable, {wrapper!r}, {tmp!r}, {tmp!r}])\n" + child)

            install(self.CHILD_SLEEP)
            with mock.patch.dict(os.environ, env), mock.patch.object(c, "PLUGIN_ROOT", tmp), \
                    mock.patch.object(slanes, "local_profile", return_value="jarvis"), \
                    mock.patch.object(c, "find_brief", return_value=brief), \
                    mock.patch.object(cli, "mutate", side_effect=lambda p, tid, edit, *args: edit(brief)), \
                    mock.patch.object(c, "reap_later") as detached:
                with self.assertRaisesRegex(c.PolicyError, "paused in this project"):
                    slanes.local_launch(project, brief)
                detached.assert_not_called()
                c.write_meta(project, {"paused": False})
                slanes.local_launch(project, brief)
                proc = detached.call_args.args[0]
                with proc:
                    self.assertTrue(self._wait_for(os.path.join(tmp, "child.pid")), "the stub child never started")
                    with open(os.path.join(tmp, "child.pid"), encoding="utf-8") as f:
                        child = int(f.read())
                    reg = os.path.join(tmp, "state", "children", str(child))
                    self.assertTrue(self._wait_for(reg), "no state/children entry while the child runs")
                    with self.assertRaisesRegex(c.PolicyError, "already running"):
                        slanes.local_launch(project, brief)
                    first = brief.meta.get("builder_proc")  # T-10939: the first wrapper's stamp, to compare with the successor's
                    self.assertTrue(first, "the first launch stamped its builder_proc")
                    proc.kill()  # only the kernel's PDEATHSIG reaches the child
                    proc.wait(timeout=10)
                end = time.monotonic() + 5
                while self._alive(child) and time.monotonic() < end:
                    time.sleep(0.05)
                self.assertFalse(self._alive(child), "PDEATHSIG did not end the child of a SIGKILLed wrapper")
                self.assertTrue(os.path.exists(reg), "the SessionStart sweep cannot find the child")

                install(self.CHILD_EXIT)
                pid = slanes.local_launch(project, brief)
                second = brief.meta.get("builder_proc")
                self.assertTrue(second, "the successor stamps its own builder_proc")
                self.assertNotEqual(second, first, "the successor's stamp is its own, not the killed wrapper's")
                self.assertEqual(detached.call_count, 2, "expected exactly one successor")
                with detached.call_args.args[0] as successor:
                    self.assertEqual(pid, successor.pid)
                    self.assertEqual(successor.wait(timeout=20), 0)
                with open(os.path.join(tmp, "seen.txt"), encoding="utf-8") as f:
                    self.assertEqual(f.read(), "True", "the new child did not register")
