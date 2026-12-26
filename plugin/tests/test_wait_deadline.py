"""T-4525: a turn that ends on a background wait arms a timer (a second Stop hook, asyncRewake) that wakes the idle
session once the waited job has run past LONG_JOB_S. JARVIS idled 2.4 h on a script waiting for a process listing that
matched its own launcher: LONG_JOB_S is only read at a Stop, and an idle session has none."""
import argparse
import contextlib
import io
import json
import os
import signal
import subprocess
import sys
import time
from unittest import mock

from helpers import PLUGIN, ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import hooks

TIMER = os.path.join(PLUGIN, "hooks", "wait-timer")
SID = "sess-1"


class Decision(ForemanTestCase):
    """The decision: the waited jobs' start times, when the wait began, the session's last turn, now -> text or none."""

    def test_a_job_past_the_limit_is_named_with_its_age_and_what_to_do(self):
        now = 10_000.0
        text = hooks.wait_wake({"b7k2": now - hooks.LONG_JOB_S - 300}, armed_at=now - hooks.LONG_JOB_S - 300,
                               turn_at=None, now=now)
        self.assertIn("b7k2", text)
        self.assertIn("25 min", text)  # 20 min limit + 5 min
        self.assertRegex(text, r"(?i)inspect")
        self.assertRegex(text, r"(?i)stop")
        self.assertRegex(text, r"(?i)queued work")
        self.assertEqual(len(text.splitlines()), 1, "one plain line")

    def test_a_job_inside_the_limit_wakes_nothing(self):
        now = 10_000.0
        self.assertIsNone(hooks.wait_wake({"b7k2": now - hooks.LONG_JOB_S + 5}, armed_at=now - 600, turn_at=None, now=now))
        self.assertIsNone(hooks.wait_wake({}, armed_at=now - 600, turn_at=None, now=now), "the job ended: nothing waited")

    def test_the_oldest_job_leads_and_the_others_are_counted(self):
        now = 10_000.0
        since = {"a": now - 1500, "b": now - 3000, "c": now - 60}
        text = hooks.wait_wake(since, armed_at=now - 3000, turn_at=None, now=now)
        self.assertTrue(text.index("b") < len(text) and "50 min" in text, text)
        self.assertIn("a", text)
        self.assertNotIn(" c ", text, "a job inside the limit is not stale")

    def test_once_a_turn_since_the_wait_began_sends_nothing(self):
        now = 10_000.0
        since = {"b7k2": now - 2000}
        self.assertIsNone(hooks.wait_wake(since, armed_at=now - 2000, turn_at=now - 1000, now=now))
        self.assertIsNotNone(hooks.wait_wake(since, armed_at=now - 2000, turn_at=now - 3000, now=now),
                             "a turn before the wait is not a turn since")

    def test_once_per_job_a_woken_job_is_not_named_again(self):
        now = 10_000.0
        since = {"b7k2": now - 2000, "z9": now - 1900}
        self.assertIsNone(hooks.wait_wake(since, armed_at=now - 2000, turn_at=None, now=now, woken={"b7k2", "z9"}))
        text = hooks.wait_wake(since, armed_at=now - 2000, turn_at=None, now=now, woken={"b7k2"})
        self.assertIn("z9", text)
        self.assertNotIn("b7k2", text)


    def test_a_monitor_is_never_called_stuck(self):  # T-10934: it stays on by design
        now = 10_000.0
        since = {"m1": now - 2000, "b7k2": now - 1900}
        text = hooks.wait_wake({"m1": now - 2000}, armed_at=now - 2000, turn_at=None, now=now, kinds={"m1": "monitor"})
        self.assertIn("leave it running", text)
        self.assertIn("queued work", text)
        self.assertNotRegex(text, r"(?i)stuck|TaskStop|never ends")
        both = hooks.wait_wake(since, armed_at=now - 2000, turn_at=None, now=now, kinds={"m1": "monitor"})
        self.assertIn("b7k2", both)
        self.assertNotIn("m1", both, "a real stall is named alone")


class Entry(ForemanTestCase):
    def stop_hooks(self):
        with open(os.path.join(PLUGIN, "hooks", "hooks.json")) as f:
            return [h for g in json.load(f)["hooks"]["Stop"] for h in g["hooks"]]

    def test_the_stop_event_has_the_timer_beside_the_drive_hook(self):
        hs = self.stop_hooks()
        drive = [h for h in hs if h.get("args") == ["Stop"]]
        self.assertEqual(len(drive), 1)
        self.assertEqual(drive[0]["timeout"], 30)
        self.assertFalse(drive[0].get("asyncRewake"), "the drive hook stays synchronous")
        timer = [h for h in hs if "wait-timer" in h.get("command", "")]
        self.assertEqual(len(timer), 1)
        self.assertIs(timer[0].get("asyncRewake"), True)
        self.assertGreater(timer[0]["timeout"], hooks.LONG_JOB_S + 120, "the hook timeout outlasts the deadline")

    def test_the_timer_script_is_executable(self):
        self.assertTrue(os.access(TIMER, os.X_OK))


class Timer(ForemanTestCase):
    """The script, run as Claude Code runs it: the Stop payload on stdin, exit 2 and stderr to wake."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def arm(self, since=None, at=None, turn_at=None, sid=SID, kinds=None, returns_to=None):
        """The drive state a Stop leaves: gate.json's drive[sid] with its wait_jobs (and turn_at, as a prompt writes)."""
        gate = os.path.join(self.p.dir, "gate.json")
        try:
            with open(gate) as f:
                g = json.load(f)
        except (OSError, ValueError):
            g = {}
        d = g.setdefault("drive", {}).setdefault(sid, {"count": 0})
        d["wait_jobs"] = {"since": since or {}, "at": at if at is not None else time.time()}
        if returns_to is not None:
            d["wait_jobs"]["returns_to"] = returns_to
        if kinds is not None:
            d["wait_jobs"]["kinds"] = kinds
        if turn_at is not None:
            d["turn_at"] = turn_at
        c.write_atomic(gate, json.dumps(g))

    def env(self, limit=2, settle=0, poll=None, bpoll=None):
        extra = {"SAMPO_WAIT_TRAIN_POLL_S": str(poll)} if poll is not None else {}
        if bpoll is not None:  # T-6311 review: a builder's stop is read at this poll, not at the deadline
            extra["SAMPO_WAIT_BUILDER_POLL_S"] = str(bpoll)
        return dict(os.environ, FOREMAN_HOME=self.home, SAMPO_WAIT_SETTLE_S=str(settle), SAMPO_WAIT_LIMIT_S=str(limit), **extra)

    def start(self, **kw):
        payload = {"session_id": kw.pop("sid", SID), "cwd": self.repo, "hook_event_name": "Stop"}
        proc = subprocess.Popen([sys.executable, TIMER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, env=self.env(**kw), cwd=self.repo)
        self.addCleanup(self.reap, proc)
        return proc, json.dumps(payload)

    @staticmethod
    def reap(proc):
        """No timer outlives its test (a sleeping one would hold a pipe and a pid), and no pipe is left open."""
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        for f in (proc.stdin, proc.stdout, proc.stderr):
            if f and not f.closed:
                f.close()

    def run_timer(self, timeout=30, **kw):
        proc, payload = self.start(**kw)
        out, err = proc.communicate(payload, timeout=timeout)
        return proc.returncode, out, err

    def test_nothing_waited_on_exits_0_at_once(self):
        t0 = time.monotonic()
        code, out, err = self.run_timer()
        self.assertEqual((code, out, err), (0, "", ""))
        self.assertLess(time.monotonic() - t0, 5)
        self.arm(since={})
        self.assertEqual(self.run_timer()[0], 0, "a wait with no job: nothing to time")

    def test_a_job_past_its_deadline_wakes_with_the_line(self):
        self.arm(since={"b7k2": time.time() - 10})
        code, out, err = self.run_timer(limit=2)
        self.assertEqual(code, 2, err)
        self.assertIn("b7k2", err)
        self.assertEqual(len(err.strip().splitlines()), 1)

    def test_escape_cancels_an_already_armed_timer(self):
        self.arm(since={"b7k2": time.time() - 10})
        self.hook("Interrupt", {"session_id": SID, "source": "user", "reason": "stop"})
        self.assertEqual(self.run_timer(limit=2), (0, "", ""))

    def test_a_stuck_job_returns_to_the_active_task(self):
        self.arm(since={"b7k2": time.time() - 10}, returns_to="T-14453")
        code, out, err = self.run_timer(limit=2)
        self.assertEqual(code, 2, err)
        self.assertIn("return to T-14453 (sampo next)", err)

    def wakes(self):
        with open(os.path.join(c.state_dir(), "events.jsonl"), encoding="utf-8") as f:
            return [row for x in f if (row := json.loads(x)).get("kind") == "wait_wake"]

    def test_a_wake_leaves_one_row_naming_what_woke_it(self):
        self.arm(since={"b7k2": time.time() - 10}, returns_to="T-14453")
        code, out, err = self.run_timer(limit=2)
        self.assertEqual(code, 2, err)
        rows = self.wakes()
        self.assertEqual(len(rows), 1, rows)
        self.assertEqual((rows[0]["why"], rows[0]["jobs"], rows[0]["session_id"]), ("stuck", ["b7k2"], SID))
        self.assertEqual(rows[0]["returns_to"], "T-14453")

    def test_a_combined_wake_names_both_reasons_in_one_bounded_row(self):
        self.event({"kind": "subagent_stop", "agent_id": "a1", "session_id": "other"})
        self.arm(since={k: time.time() - 20 for k in ("a1", "b1", "b2", "b3", "b4")}, kinds={"a1": "builder"})
        code, out, err = self.run_timer(limit=1)
        self.assertEqual(code, 2, err)
        rows = self.wakes()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["why"], "ended_and_stuck")
        self.assertEqual(len(rows[0]["jobs"]), 3)
        self.assertEqual(rows[0]["jobs"][0], "a1")

    def test_it_sleeps_until_the_deadline_in_one_call(self):
        self.arm(since={"b7k2": time.time()})
        t0 = time.monotonic()
        code, out, err = self.run_timer(limit=2)
        self.assertEqual(code, 2, err)
        self.assertGreaterEqual(time.monotonic() - t0, 1.5)

    def test_a_job_that_ended_in_time_wakes_nothing(self):
        t = time.time()
        self.arm(since={"b7k2": t}, at=t)
        proc, payload = self.start(limit=3)
        proc.stdin.write(payload)
        proc.stdin.close()
        time.sleep(1)  # the next Stop: the job is gone, its state rewritten
        self.arm(since={}, at=time.time())
        self.assertEqual(proc.wait(timeout=30), 0)
        self.assertEqual(proc.stderr.read(), "")

    def test_once_a_turn_since_the_wait_began_wakes_nothing(self):
        t = time.time()
        self.arm(since={"b7k2": t - 10}, at=t - 5, turn_at=t - 1)
        self.assertEqual(self.run_timer(limit=2)[0], 0)

    def test_once_per_waited_job_a_second_timer_stays_quiet(self):
        self.arm(since={"b7k2": time.time() - 10})
        self.assertEqual(self.run_timer(limit=2)[0], 2)
        self.arm(since={"b7k2": time.time() - 20})  # the same job, seen at a later Stop
        self.assertEqual(self.run_timer(limit=2)[0], 0)
        self.arm(since={"b7k2": time.time() - 20, "n1": time.time() - 15})
        code, out, err = self.run_timer(limit=2)
        self.assertEqual(code, 2)
        self.assertIn("n1", err)
        self.assertNotIn("b7k2", err)
        self.assertEqual([row["jobs"] for row in self.wakes()], [["b7k2"], ["n1"]])

    def test_a_wait_state_older_than_this_stop_is_not_trusted(self):
        """The drive writes wait_jobs at every Stop that reaches it; one from an earlier Stop says nothing of this one."""
        self.arm(since={"b7k2": time.time() - 100}, at=time.time() - 600)
        self.assertEqual(self.run_timer(limit=2)[0], 0)

    def test_a_newer_timer_ends_the_older_one(self):
        t = time.time()
        self.arm(since={"b7k2": t}, at=t)
        old, payload = self.start(limit=60)
        old.stdin.write(payload)
        old.stdin.close()
        time.sleep(1.5)
        self.arm(since={}, at=time.time())  # the next Stop found nothing waited on
        self.assertEqual(self.run_timer(limit=60)[0], 0)
        try:
            self.assertEqual(old.wait(timeout=10), 0, "ended by the newer timer, cleanly (an exit 2 would wake)")
        finally:
            if old.poll() is None:
                old.send_signal(signal.SIGKILL)
        self.assertEqual(old.stderr.read(), "")

    def event(self, row):  # T-6311: a row of the shared events file, as the hooks write it
        row.setdefault("ts", c.now())
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            f.write(json.dumps(row) + "\n")

    def test_a_builder_that_ended_elsewhere_wakes_the_session_at_once(self):  # T-6311: its stop is in the tail
        self.event({"kind": "subagent_stop", "agent_id": "a1", "session_id": "other"})
        self.arm(since={"a1": time.time() - 5}, kinds={"a1": "builder"})
        code, out, err = self.run_timer(limit=1)
        self.assertEqual(code, 2, err)
        self.assertIn("a1 finished, and its notification did not come here", err)
        self.assertEqual([r["why"] for r in self.wakes()], ["ended"])

    def test_a_builder_whose_start_fell_out_of_the_tail_is_not_called_ended(self):  # T-6311: unseen is not ended
        self.arm(since={"a2": time.time() - 5}, kinds={"a2": "builder"})
        code, out, err = self.run_timer(limit=1)
        self.assertEqual(code, 2, err)  # past its limit and never seen to end: named as maybe stuck
        self.assertIn("a2", err)
        self.assertNotIn("finished, and its notification", err)

    def test_a_builder_still_running_past_its_limit_is_named_as_maybe_stuck(self):  # T-6311: no stop row, no wait forever
        self.event({"kind": "subagent_start", "agent_id": "a3", "agent_type": c.EDITING_AGENT_NAMES[0], "session_id": SID})
        self.arm(since={"a3": time.time() - 5}, kinds={"a3": "builder"})
        code, out, err = self.run_timer(limit=1)
        self.assertEqual(code, 2, err)
        self.assertIn("may be stuck", err)

    def test_a_builder_in_another_session_that_ends_wakes_before_its_deadline(self):  # T-6311: its notification never comes here
        self.event({"kind": "subagent_start", "agent_id": "a4", "agent_type": c.EDITING_AGENT_NAMES[0], "session_id": "other"})
        t = time.time()
        self.arm(since={"a4": t}, at=t, kinds={"a4": "builder"})
        proc, payload = self.start(limit=60, bpoll=0.2)  # (a builder's deadline here: 3 min)
        proc.stdin.write(payload)
        proc.stdin.close()
        time.sleep(1)
        self.event({"kind": "subagent_stop", "agent_id": "a4", "session_id": "other"})
        released = time.monotonic()
        code = proc.wait(timeout=60)
        err = proc.stderr.read()
        self.assertEqual(code, 2, err)
        self.assertLess(time.monotonic() - released, 20, "the stop is polled: the wake is not at the 3 min deadline")
        self.assertIn("a4 finished, and its notification did not come here", err)

    def test_a_land_under_way_wakes_the_session_when_it_ends(self):  # T-6311: its lock is read as a train's is
        t = time.time()
        self.arm(since={"land": t}, at=t, kinds={"land": "train"})
        proc, payload = self.start(limit=2, poll=0.1)  # (a land's deadline: a train's typical time, 12 s at limit 2)
        proc.stdin.write(payload)
        proc.stdin.close()
        with c.lock(os.path.join(self.p.dir, "land"), timeout=1):
            time.sleep(1)
        released = time.monotonic()
        code = proc.wait(timeout=30)
        err = proc.stderr.read()
        self.assertEqual(code, 2, err)
        self.assertLess(time.monotonic() - released, 5, "a land that ends wakes at once, not at its deadline")
        self.assertIn("land that held the checkout has ended", err)
        self.assertEqual([r["why"] for r in self.wakes()], ["train_end"])

    def test_a_broken_state_or_payload_never_wakes_or_fails(self):
        c.write_atomic(os.path.join(self.p.dir, "gate.json"), "{not json")
        self.assertEqual(self.run_timer()[0], 0)
        proc = subprocess.run([sys.executable, TIMER], input="not json", text=True, capture_output=True,
                              env=self.env(), cwd=self.repo, timeout=30)
        self.assertEqual((proc.returncode, proc.stderr), (0, ""))


class BuilderWindow(ForemanTestCase):  # T-6311: the builder waits read the matching rows, and a start ahead of the clock is no live one
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.path = os.path.join(c.state_dir(), "events.jsonl")

    def start(self, agent_id, ts, session="other"):
        row = {"kind": "subagent_start", "agent_id": agent_id, "agent_type": c.EDITING_AGENT_NAMES[0],
               "session_id": session, "ts": ts}
        with open(self.path, "a") as f:
            f.write(json.dumps(row) + "\n")

    def test_a_builder_start_is_found_past_6000_rows_of_other_lines(self):
        self.start("a6", c.now())
        with open(self.path, "a") as f:
            f.write((json.dumps({"kind": "tool", "session_id": "other", "ts": c.now()}) + "\n") * 7000)
        every = {}
        hooks._running(None, every=every)
        self.assertIn("a6", every, "the start is counted: the window is matching rows, not every line")

    def test_a_builder_start_dated_ahead_of_the_clock_is_still_running(self):
        self.start("a7", c.iso(time.time() + 3600))
        every = {}
        hooks._running(None, every=every)
        self.assertIn("a7", every, "a start ahead of the clock (set back) is still running: its stop ends it")


class DriveWrites(ForemanTestCase):
    """The Stop hook leaves the waited jobs where the timer reads them (the engine's list, a non-agent job)."""

    def test_a_monitor_is_known_by_the_engines_list_or_by_its_start(self):  # T-10934
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", tid, "add", "reproduce")
        self.fm("task", "ac", tid, "add", "works", "--verify", "pytest")
        self.fm("focus", tid)
        self.hook("PostToolUse", {"tool_name": "Monitor", "session_id": SID, "tool_input": {"command": "tail -f x.log"},
                                  "tool_response": "Monitor started (task m2, timeout 300000ms)"})
        self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "Watching.", "session_id": SID,
                           "background_tasks": [{"id": "m1", "type": "monitor", "command": "tail -f x.log"},
                                                {"id": "m2", "type": "shell"}, {"id": "b7k2", "type": "shell"}]})
        with open(os.path.join(c.find_project(self.repo).dir, "gate.json")) as f:
            w = json.load(f)["drive"][SID]["wait_jobs"]
        self.assertEqual(sorted(w["since"]), ["b7k2", "m1", "m2"], "each still holds the drive for its first 20 minutes")
        self.assertEqual(w["kinds"], {"m1": "monitor", "m2": "monitor"})

    def test_the_stop_that_waits_records_the_non_agent_jobs(self):
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", tid, "add", "reproduce")
        self.fm("task", "ac", tid, "add", "works", "--verify", "pytest")
        self.fm("focus", tid)
        stop = {"stop_hook_active": False, "last_assistant_message": "Waiting on the script.", "session_id": SID,
                "background_tasks": [{"id": "b7k2", "type": "shell"}, {"id": "a1", "type": "agent"}]}
        from helpers import HOOK
        subprocess.run([sys.executable, HOOK, "Stop"], input=json.dumps(dict(stop, cwd=self.repo)), text=True,
                       capture_output=True, env=dict(os.environ, FOREMAN_HOME=self.home), cwd=self.repo, timeout=60)
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "gate.json")) as f:
            w = json.load(f)["drive"][SID]["wait_jobs"]
        self.assertEqual(w["returns_to"], tid)
        self.assertEqual(sorted(w["since"]), ["b7k2"], "a subagent is work that ends: never timed")
        self.assertLessEqual(abs(w["at"] - time.time()), 60)


class TaskWaitScan(ForemanTestCase):  # T-5380/T-5554: sampo task wait polls a folder that only changes when a run ends
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Wait scan", "--type", "PERFORMANCE", "--tier", "S",
                                      "--ac", "it holds :: true", "--step", "do it", "--json").stdout)["id"]
        self.fm("focus", self.tid)
        self.p = c.find_project(self.repo)
        self.d = cli._bg_dir(self.p, self.tid)
        os.makedirs(self.d, exist_ok=True)
        self.sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        self.addCleanup(self.reap_sleeper)
        self.base = os.path.join(self.d, "1")
        c.write_atomic(self.base + ".json", json.dumps({"pid": self.sleeper.pid, "start": cli._bg_start(self.sleeper.pid),
                                                        "cmd": "slow", "step": 1, "started": time.time()}))
        old = time.time() - 60  # a folder that has been quiet for a while: its mtime is settled, not racy
        os.utime(self.d, (old, old))

    def wait(self, timeout):
        scans = []
        real = os.listdir

        def counting(path=".", *a, **k):  # every listing of the waited folder is a scan
            if os.path.abspath(str(path)) == os.path.abspath(self.d):
                scans.append(time.monotonic())
            return real(path, *a, **k)

        t0 = time.monotonic()
        with mock.patch.object(os, "listdir", counting), contextlib.redirect_stdout(io.StringIO()):
            code = cli.task_wait(self.p, argparse.Namespace(id=self.tid, timeout=timeout))
        return code, time.monotonic() - t0, scans

    def reap_sleeper(self):
        self.sleeper.kill()
        self.assertIsNotNone(self.sleeper.wait(timeout=5))

    def test_a_waiter_does_not_rescan_an_unchanged_folder(self):
        code, took, scans = self.wait(timeout=6.5)  # the loop polls every 0.5 s: ~13 polls, past the 5 s relist backstop
        self.assertEqual(code, 124, "the run still runs at the timeout")
        self.assertLessEqual(len(scans), 1, f"{len(scans)} listings of an unchanged folder in {took:.1f} s")

    def test_a_run_that_ends_is_seen_within_one_poll(self):
        def finish():
            time.sleep(0.3)
            c.write_atomic(self.base + ".log", "ok\n")
            self.sleeper.kill()
            c.write_atomic(self.base + ".exit", "0\n")
        import threading
        threading.Thread(target=finish, daemon=True).start()
        code, took, _ = self.wait(timeout=10)
        self.assertEqual(code, 0, "the ended run is reported as passed")
        self.assertLess(took, 0.3 + 0.5 + 0.5, f"seen after {took:.2f} s: more than one poll past its end")
