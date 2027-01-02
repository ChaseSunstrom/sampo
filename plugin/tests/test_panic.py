"""T-0436: fm pause, one flag that stops everything Foreman runs unattended; fm pause off lifts it."""
import json
import os
import sys

from helpers import FM, FM_TRUSTING
from test_serve import ServeCase

from sampo import core as c
from sampo import hooks


def _exit_code(p, seconds=60):
    """p's exit code within `seconds`, else None. A timed-out wait() is a failed assertion, not a TimeoutExpired
    traceback: under load those tracebacks reached the ship log as if the suite had crashed (T-6193)."""
    import subprocess
    try:
        return p.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        return None


class Panic(ServeCase):
    def setUp(self):
        super().setUp()
        self.fm("autonomy", "full")
        for title in ("one", "two"):
            self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s")

    def drive(self):
        out = self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "Continuing.",
                                 "session_id": "s1"}).stdout.strip()
        return json.loads(out).get("decision") if out.startswith("{") else None

    def claude_runs(self):
        return sum(line.startswith("claude ") for line in self.called().splitlines())

    def test_panic_blocks_unattended(self):
        self.assertEqual(self.drive(), "block")
        self.fm("pause", "on")
        self.assertTrue(c.panicked())
        self.assertIsNone(self.drive())
        self.assertEqual(c.state_dict(c.find_project(self.repo))["autonomy"], "standard")  # tightened, not rewritten
        self.assertEqual(self.meta()["autonomy"], "full")
        self.assertFalse(hooks.second_due({"source": "startup"}, {}, False))
        self.assertIn("PAUSED", self.fm("status").stdout)
        for args in (["run"], ["serve"], ["night"], ["lane", "new", "T-0001"]):
            r = self.fm(*args, check=False, env=self.env())
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("sampo pause off", r.stderr, args)
        self.assertEqual(self.called(), "")  # no claude, no systemctl
        self.assertFalse(os.path.exists(self.unit))
        self.serve("stop")  # stopping still works: pause only tightens

    def test_its_review_every_claude_launcher_waits_and_only_the_user_lifts_it(self):
        # T-0591 (T-0436 review): fm session start, fm ideas, fm research ask, fm bench and fm relate still launched
        # claude children while paused; and Claude could run fm pause off itself
        from unittest import mock
        from sampo import relate
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w") as f:
            f.write("a pack\n")
        self.fm("pause", "on")
        for args in (["session", "start", "do x"], ["ideas", "--pack", pack], ["research", "ask", "what is x?"],
                     ["bench", "run"], ["relate"], ["oracle", "will it work?"]):
            r = self.fm(*args, check=False, env=self.env())
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("sampo pause off", r.stderr, args)
        self.assertEqual(self.called(), "")
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": ""}), mock.patch("subprocess.Popen") as popen:
            relate.spawn(c.find_project(self.repo))  # the SessionStart path: skipped, never raised
        popen.assert_not_called()
        out = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "fm pause off"}}).stdout
        self.assertIn('"deny"', out)
        self.assertTrue(c.panicked())

    def test_panic_blocks_unattended_in_a_running_loop(self):
        fm = f"{sys.executable} {FM}"  # the user pauses while the first session runs
        self.stub("claude", f'{fm} pause on\n{fm} task block $FOREMAN_DRIVE_TASK "needs a key"\n')
        r = self.fm("run", check=False, env=self.env())
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.claude_runs(), 1, "the second task never starts")
        self.assertIn("sampo pause off", r.stderr)

    def test_pause_now_stops_what_runs_frees_leases_and_writes_a_record(self):
        # T-1821: fm pause only stopped new starts; --now stops a running fm session's group and frees every lease
        import subprocess
        from sampo import bus
        sid = "20261028-090000-abcd"
        runner = subprocess.Popen(["sh", "-c", "sleep 60; true", sid], start_new_session=True)
        self.addCleanup(lambda: runner.poll() is None and runner.kill())
        d = os.path.join(c.state_dir(), "agent-sessions", sid)
        os.makedirs(d)
        with open(os.path.join(d, "meta.json"), "w") as f:
            json.dump({"id": sid, "status": "running", "pid": runner.pid, "turns": 1}, f)
        bus._write_leases({"src/a.py": {"session": "s9", "task": "T-0001", "until": 9e12}})
        self.serve()  # a serve unit (systemctl is a stub)
        self.assertTrue(os.path.exists(self.unit))
        out = self.fm("pause", "--now", env=self.env()).stdout
        self.assertEqual(_exit_code(runner), -15, "pause --now did not stop its session group within 60 s")  # SIGTERM to its group
        self.assertFalse(os.path.exists(self.unit))
        self.assertIn(f"systemctl --user disable --now foreman-serve-{self.slug}", self.called())
        self.assertTrue(c.panicked(hard=True))
        with open(os.path.join(c.state_dir(), "bus", "leases.json")) as f:
            self.assertEqual(json.load(f), {})
        with open(os.path.join(c.state_dir(), "stops.jsonl")) as f:
            rec = json.loads(f.read().splitlines()[-1])
        self.assertEqual((rec["sessions"], rec["serve"], rec["leases"]), ([sid], [self.slug], 1))
        self.assertNotIn("errors", rec)
        self.assertIn("1 sampo session", out)
        self.assertIn("1 sampo serve unit", out)
        self.assertIn("finish their turn", out)
        # T-5314 (a0cae09bd2): a repeat pause never softens an emergency, so the hard hold stands until it is lifted
        self.fm("pause", "on")
        self.assertTrue(c.panicked(hard=True))
        self.fm("pause", "off")
        self.fm("pause", "on")  # a plain pause on a clear flag is soft
        self.assertFalse(c.panicked(hard=True))
        self.assertTrue(c.panicked())

    def test_pause_now_run_inside_an_fm_session_writes_its_record_before_stopping_its_own_session(self):
        # T-1821 review: an fm session's agent running fm pause --now is in the group it stops: everything else
        # first, then the record, and its own session last
        import subprocess
        import time
        from sampo import bus
        sid, other = "20261028-090000-aaaa", "20261028-090000-bbbb"
        go = os.path.join(self.tmp, "go")
        fm = f"{sys.executable} {FM_TRUSTING}"  # T-11019: the fixture, as fm() runs it: no real pause reaches this child
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1", **self.env())
        env.pop("CLAUDE_CODE_SESSION_ID", None)
        mine = subprocess.Popen(["sh", "-c", f"while [ ! -f {go} ]; do sleep 0.05; done; cd {self.repo}; "
                                 f"{fm} pause --now; sleep 60; true", sid], start_new_session=True, env=env)
        theirs = subprocess.Popen(["sh", "-c", "sleep 60; true", other], start_new_session=True)
        for p in (mine, theirs):
            self.addCleanup(lambda p=p: p.poll() is None and p.kill())
        for s, p in ((sid, mine), (other, theirs)):
            os.makedirs(os.path.join(c.state_dir(), "agent-sessions", s))
            with open(os.path.join(c.state_dir(), "agent-sessions", s, "meta.json"), "w") as f:
                json.dump({"id": s, "status": "running", "pid": p.pid, "turns": 1}, f)
        bus._write_leases({"src/a.py": {"session": "s9", "task": "T-0001", "until": 9e12}})
        open(go, "w").close()
        self.assertEqual(_exit_code(theirs), -15, "pause --now did not stop the other session within 60 s")
        self.assertIn(_exit_code(mine), (-15, -9), "pause --now did not stop its own session within 60 s")
        with open(os.path.join(c.state_dir(), "stops.jsonl")) as f:
            rec = json.loads(f.read().splitlines()[-1])
        self.assertEqual((sorted(rec["sessions"]), rec["leases"]), (sorted([sid, other]), 1))
        with open(os.path.join(c.state_dir(), "bus", "leases.json")) as f:
            self.assertEqual(json.load(f), {})

    def test_panic_stop_stops_its_own_unit_before_its_own_session_which_shares_the_group(self):
        # T-11023: a serve or run unit that runs pause --now is stopped after the others and before its own session,
        # whose group is this process's: that stop signals us, so nothing may follow it. Stops are mocked: no signal
        from unittest import mock
        from sampo import serve, session
        pgid = os.getpgid(0)
        real_read = serve._read
        for kind, cgroup in (("serve", "0::/system.slice/foreman-serve-demo.service\n"),
                             ("run", "0::/system.slice/foreman-run-job.service\n")):
            with self.subTest(unit=kind):
                calls = []
                sessions = [{"id": "s-own", "pid": pgid, "status": "running"},
                            {"id": "s-other", "pid": pgid + 1, "status": "running"}]

                def read(path, *a, **k):
                    return cgroup if path == "/proc/self/cgroup" else real_read(path, *a, **k)
                with mock.patch.object(session, "sessions", return_value=sessions), \
                        mock.patch.object(session, "stop",
                                          side_effect=lambda sid, own_group=False: calls.append(("session", sid, own_group))), \
                        mock.patch.object(serve, "units", return_value=["demo"] if kind == "serve" else []), \
                        mock.patch.object(serve, "run_units", return_value=["job"] if kind == "run" else []), \
                        mock.patch.object(serve, "stop", side_effect=lambda slug, *a, **k: calls.append(("serve", slug))), \
                        mock.patch.object(serve, "_run_stop", side_effect=lambda slug: calls.append(("run", slug))), \
                        mock.patch.object(serve, "_read", side_effect=read):
                    serve.panic_stop()
                unit = ("serve", "demo") if kind == "serve" else ("run", "job")
                self.assertEqual(calls, [("session", "s-other", False), unit, ("session", "s-own", True)])

    def stop_from_the_run_unit(self, builders):
        """(what panic_stop stopped, in order, its record), called from the run unit job by the agent of session s-own.
        builders: lanes.stop_builders, or None for a lanes.py that has none. Stops are mocked: no signal."""
        import contextlib
        from unittest import mock
        from sampo import lanes, serve, session
        calls, real_read = [], serve._read

        def read(path, *a, **k):
            return "0::/system.slice/foreman-run-job.service\n" if path == "/proc/self/cgroup" else real_read(path, *a, **k)
        with contextlib.ExitStack() as st:
            for patch in (mock.patch.object(session, "sessions", return_value=[{"id": "s-own", "pid": os.getpgid(0), "status": "running"}]),
                          mock.patch.object(session, "stop", side_effect=lambda sid, own_group=False: calls.append(("session", sid))),
                          mock.patch.object(serve, "units", return_value=["demo"]),
                          mock.patch.object(serve, "run_units", return_value=["job", "other"]),
                          mock.patch.object(serve, "stop", side_effect=lambda slug, *a, **k: calls.append(("serve", slug))),
                          mock.patch.object(serve, "_run_stop", side_effect=lambda slug: calls.append(("run", slug))),
                          mock.patch.object(serve, "_read", side_effect=read), mock.patch.dict(vars(lanes))):
                st.enter_context(patch)
            vars(lanes).pop("stop_builders", None)
            if builders:
                lanes.stop_builders = lambda own=False: builders(calls, own)
            rec = serve.panic_stop()
        with open(os.path.join(c.state_dir(), "stops.jsonl")) as f:
            return calls, rec, json.loads(f.read().splitlines()[-1])

    def test_panic_stop_ends_the_headless_builders_after_the_runners_and_its_own_one_behind_its_own_unit(self):
        # T-6046: a builder has a user scope of its own (lanes._own_scope), so stopping the runner's unit does not end it. One
        # without a scope sits in the caller's own unit: ended before that unit, it would take this process with it
        def stop(calls, own):
            calls.append(("builders", own))
            return [] if own else ["T-0007"]
        calls, rec, line = self.stop_from_the_run_unit(stop)
        self.assertEqual(calls, [("serve", "demo"), ("run", "other"), ("builders", False), ("run", "job"), ("builders", True),
                                 ("session", "s-own")])
        self.assertEqual((rec["builders"], line["builders"]), (["T-0007"], ["T-0007"]), "the record names them")

    def test_panic_stop_ends_all_else_when_the_builders_cannot_be_stopped(self):
        def broken(calls, own):
            raise OSError("no /proc")
        for builders, says in ((None, "stop_builders"), (broken, "no /proc")):
            with self.subTest(says=says):
                calls, rec, line = self.stop_from_the_run_unit(builders)
                self.assertEqual(calls, [("serve", "demo"), ("run", "other"), ("run", "job"), ("session", "s-own")])
                self.assertRegex(line["errors"][0], "^builders: .*" + says)
                self.assertIn("leases", rec)

    def test_pause_off_now_is_refused(self):
        r = self.fm("pause", "off", "--now", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--now", r.stderr)

    def test_pause_now_stops_a_running_fm_run_session(self):
        import time
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f"{fm} pause --now\nexec sleep 60\n")
        t0 = time.monotonic()
        r = self.fm("run", check=False, env=self.env())
        self.assertLess(time.monotonic() - t0, 30, "the session's group was stopped, not waited out")  # wall clock: a stop-the-group deadline of children
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("fm pause --now", r.stderr)
        self.assertEqual(self.claude_runs(), 1)

    def test_bare_pause_only_reports(self):
        """T-4132: a bare `sampo pause`, typed to check, paused every project; it reports and changes nothing."""
        out = self.fm("pause").stdout
        self.assertFalse(c.panicked())
        self.assertIn("Not paused", out)
        self.assertIn("sampo pause on", out)
        self.fm("pause", "on")
        out = self.fm("pause").stdout
        self.assertTrue(c.panicked())
        self.assertIn("Paused", out)
        self.assertIn("sampo pause off", out)
        # T-5314 (a0cae09bd2): a bare pause also says who set the hold and its deadline (None: no timer)
        got = self.fm_json("pause")
        got.pop("unattended", None)  # what this host's own systemd says, where it has one
        self.assertEqual(got, {"paused": True, "hard": False, "by": "user", "until": None})

    def test_panic_resume(self):
        self.fm("pause", "on")
        self.fm("pause", "off")
        self.assertFalse(c.panicked())
        self.assertEqual(self.drive(), "block")
        self.assertEqual(c.state_dict(c.find_project(self.repo))["autonomy"], "full")
        self.assertTrue(hooks.second_due({"source": "startup"}, {}, False))
        self.assertNotIn("PAUSED", self.fm("status").stdout)
        self.fm("night", "--dry-run")
        self.fm("pause", "off")  # already off: nothing to do, no error
