"""T-5769: the context keeper for the lead. An idle lead pane at a task boundary with its context above 60% is typed one
`/compact <focus>` (focus: `sampo resume --line`), at most once per 30 minutes per session, never over typed text or an open
dialog; a snapshot with no context percentage is read from the session transcript. No tmux pane: the Stop hook prints the
same line instead. A fake tmux answers capture-pane from a file and logs every call: no test touches a real pane."""
import datetime
import json
import os
import subprocess
import time
import unittest

from test_code import CodeCase, call, plan
from test_code import journal_text
from test_hooks import HookCase


def live_child(case):
    """A real process (a sleep) that is this test's child: the stand-in for the claude under a tmux pane's shell. Its
    (pid, start time) is what the statusline records as claude_pid and claude_start."""
    from sampo import bus
    proc = subprocess.Popen(["sleep", "600"])
    case.addCleanup(proc.wait)
    case.addCleanup(proc.kill)
    return proc, bus._proc(proc.pid)[1]


class KeeperRig:
    """Mixin for a HookCase: a fake tmux, a lead's statusline snapshot, the keeper's own state file. The fake tmux answers
    capture-pane from a file (the first `busy_for` reads from busy.txt) and display-message from another (the pane's
    command and pid); a pane's pid is this test, the parent of the stand-in claude the snapshot names."""
    PANE = "%7"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.bin = os.path.join(self.tmp, "fakebin")
        os.makedirs(self.bin)
        self.log, self.pane_file = os.path.join(self.tmp, "tmux.log"), os.path.join(self.tmp, "pane.txt")
        self.cmd_file, self.busy_file = os.path.join(self.tmp, "pane_cmd.txt"), os.path.join(self.tmp, "busy.txt")
        self.count_file, self.busy_for = os.path.join(self.tmp, "reads"), os.path.join(self.tmp, "busy_for")
        with open(os.path.join(self.bin, "tmux"), "w") as f:
            f.write(f'#!/bin/sh\necho "$@" >> "{self.log}"\n'
                    f'if [ "$1" = display-message ]; then cat "{self.cmd_file}"; fi\n'
                    f'if [ "$1" = capture-pane ]; then\n'
                    f'  n=$(cat "{self.count_file}" 2>/dev/null || echo 0); n=$((n+1)); echo $n > "{self.count_file}"\n'
                    f'  if [ -f "{self.busy_for}" ] && [ "$n" -le "$(cat "{self.busy_for}")" ]; then cat "{self.busy_file}"\n'
                    f'  else cat "{self.pane_file}"; fi\n'
                    f'fi\n')
        os.chmod(os.path.join(self.bin, "tmux"), 0o755)
        self.proc, self.start = live_child(self)
        self.runs("claude")
        self.cfg = os.path.join(self.tmp, "cfg")
        self.env = {"PATH": self.bin + os.pathsep + os.environ["PATH"], "CLAUDE_CONFIG_DIR": self.cfg}
        self.sessions = os.path.join(self.home, "state", "sessions")
        os.makedirs(self.sessions, exist_ok=True)
        self.show()

    def show(self, prompt="❯ "):
        with open(self.pane_file, "w") as f:
            f.write(f"some output\n\n{prompt}\n  ? for shortcuts\n")

    def show_raw(self, text):
        with open(self.pane_file, "w") as f:
            f.write(text)

    def runs(self, command, pid=None):
        """What `tmux display-message` says of the pane: its foreground command and the pid of its first process."""
        with open(self.cmd_file, "w") as f:
            f.write(f"{command}\t{pid or os.getpid()}\n")

    def snap(self, sid="lead-1", pct=72, pane=PANE, age_s=5, cwd=None, size=200000, pid="mine", **extra):
        ts = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=age_s)).strftime("%Y-%m-%dT%H:%M:%SZ")
        body = {"ts": ts, "session_id": sid, "cwd": cwd or self.repo, "context_pct": pct, "context_size": size,
                "tmux_pane": pane, **extra}
        if pid == "mine":
            body.update(claude_pid=self.proc.pid, claude_start=self.start)
        elif pid:
            body["claude_pid"] = pid
        if pct is None:
            body.pop("context_pct")
        body.update(extra)  # after the pid's own fields: a test may overwrite claude_start
        if pane is None:
            body.pop("tmux_pane")
        with open(os.path.join(self.sessions, f"{sid}.json"), "w") as f:
            json.dump(body, f)

    def keys(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [ln.rstrip("\n") for ln in f if ln.startswith("send-keys")]

    def keep(self, *args):
        return self.fm_json("keeper", *args, env=self.env)

    def state_path(self):
        return os.path.join(self.home, "state", "keeper.json")

    def age_record(self, sid, seconds):
        with open(self.state_path()) as f:
            st = json.load(f)
        st["panes"][sid]["at"] -= seconds
        with open(self.state_path(), "w") as f:
            json.dump(st, f)

    def queued(self, title="Fix the login"):
        return self.task(title, focus=False)


class LeadPane(KeeperRig, HookCase):
    """T-14233: fake tmux is idle and owned. A protected lead still receives no keystrokes."""

    def test_calling_pane_shows_compaction_instead_of_typing_or_starting_the_keeper(self):
        from sampo import apiretry, bus, keeper, modelup, tmuxpane
        self.snap()
        with unittest.mock.patch.dict(os.environ, dict(self.env, TMUX_PANE=self.PANE)), \
                unittest.mock.patch.object(keeper, "spawn") as spawn:
            line = keeper.after_stop({"session_id": "lead-1", "cwd": self.repo})
            self.assertIn("/compact", line or "")
            spawn.assert_not_called()
            self.assertFalse(bus.wake("lead-1"))
            self.assertFalse(apiretry._pane_nudge("lead-1"))
            self.assertIsNone(modelup._send("lead-1"))
            self.assertFalse(tmuxpane.send("%07", "continue"))
        self.assertEqual(self.keys(), [])

    def test_named_lead_is_protected_even_by_an_alias_and_other_sessions_still_compact(self):
        from sampo import bus, keeper, tmuxpane
        self.snap()
        self.snap(sid="alias")
        self.snap(sid="independent", pane="%8")
        for key in ("SAMPO_LEAD_SID", "FOREMAN_LEAD_SID"):
            with unittest.mock.patch.dict(os.environ, dict(self.env, **{key: "lead-1"})):
                self.assertFalse(bus.wake("alias"))
                self.assertFalse(tmuxpane.send(self.PANE, "continue"))
                row, = keeper.tick(self.project(), only_sid="lead-1")
                self.assertEqual(row["action"], "skipped")
                self.assertIn("lead", row["why"])
        self.assertEqual(self.keys(), [])
        with unittest.mock.patch.dict(os.environ, dict(self.env, SAMPO_LEAD_SID="lead-1", TMUX_PANE=self.PANE)):
            row, = keeper.tick(self.project(), only_sid="independent")
            self.assertEqual(row["action"], "sent")
            self.assertEqual(len(self.keys()), 2)
            self.assertTrue(all("-t %8 " in line for line in self.keys()))

    def test_a_named_lead_keeps_the_bus_watcher_without_a_typed_fallback(self):
        from sampo import bus
        self.snap()
        with unittest.mock.patch.dict(os.environ, dict(self.env, SAMPO_LEAD_SID="lead-1")):
            beat = os.path.join(bus._dir(), "watch-lead-1")
            open(beat, "w").close()
            self.assertTrue(bus.wake("lead-1"))
            os.unlink(beat)
            self.assertFalse(bus.wake("lead-1"))
        self.assertEqual(self.keys(), [])


class KeeperCompact(KeeperRig, HookCase):
    def test_compact_is_typed_once_with_the_resume_focus(self):
        tid = self.queued()
        self.snap()
        r = self.keep()
        self.assertEqual([x["action"] for x in r["sessions"]], ["sent"])
        keys = self.keys()
        self.assertEqual(len(keys), 2, keys)
        self.assertTrue(keys[0].startswith(f"send-keys -t {self.PANE} -l /compact "), keys[0])
        self.assertIn(tid, keys[0], "the focus comes from the resume line: the next task in the queue")
        self.assertEqual(keys[1], f"send-keys -t {self.PANE} Enter")

    def test_a_large_window_is_not_compacted_far_below_the_users_compact_point(self):
        # T-6408 set a bar of 120k tokens, 12% of a 1M window. The user's later choice is that window with the compact at
        # 75% (2026-12-12, T-12650), so a lead at 200k or 500k tokens keeps its context.
        self.queued()
        for pct in (20, 50):
            self.snap(pct=pct, size=1000000)
            self.assertEqual([x["action"] for x in self.keep()["sessions"]], ["skipped"], pct)
        self.assertEqual(self.keys(), [])

    def test_session_dry_run_preserves_pane_state_and_live_keeper_stamp(self):
        self.queued()
        self.snap()
        self.snap(sid="lead-2")
        stamp = os.path.join(self.home, "state", "keeper-run-lead-1")
        with open(stamp, "w") as f:
            f.write("active")
        result = self.keep("--dry", "--session", "lead-1")
        self.assertEqual(self.keys(), [])
        self.assertEqual([(r["session"], r["action"]) for r in result["sessions"]], [("lead-1", "would send")])
        self.assertFalse(os.path.exists(self.state_path()))
        with open(stamp) as f:
            self.assertEqual(f.read(), "active")

    def test_compact_focus_is_one_clean_line(self):
        self.queued("Fix the login\n/exit\x1b[31m now")
        self.snap()
        self.keep()
        typed = self.keys()[0]
        self.assertNotIn("\x1b", typed)
        self.assertLessEqual(len(typed), 400)

    def test_compact_resume_line_names_the_active_task_and_step(self):
        tid = self.task("Fix the login")  # focused
        out = self.fm("resume", "--line", "--no-check").stdout.strip()
        self.assertEqual(len(out.splitlines()), 1, out)
        self.assertIn(tid, out)
        self.assertIn("step 1/2", out)

    def test_compact_resume_line_with_no_task(self):
        out = self.fm("resume", "--line").stdout.strip()
        self.assertEqual(len(out.splitlines()), 1, out)
        self.assertIn("no active task", out)

    def test_compact_not_while_a_task_is_in_hand(self):
        self.task("Fix the login")  # focused: mid-task, not a boundary
        self.snap()
        r = self.keep()
        self.assertEqual(self.keys(), [])
        self.assertEqual(r["sessions"][0]["why"], "mid-task")

    def test_compact_only_above_sixty_percent(self):
        self.queued()
        for pct, want in ((None, 0), (30, 0), (60, 0), (61, 2)):
            with self.subTest(pct=pct):
                if os.path.exists(self.state_path()):
                    os.unlink(self.state_path())
                if os.path.exists(self.log):
                    os.unlink(self.log)
                self.snap(pct=pct)
                self.keep()
                self.assertEqual(len(self.keys()), want)

    def test_compact_never_over_typed_text(self):
        self.queued()
        self.show("❯ fix the thing")
        self.snap()
        r = self.keep()
        self.assertEqual(self.keys(), [])
        self.assertEqual(r["sessions"][0]["why"], "typed")
        self.show()
        self.keep()
        self.assertEqual(len(self.keys()), 2, "an empty box again: it goes")

    def test_compact_never_with_a_dialog_open(self):
        self.queued()
        self.show_raw("Do you want to proceed?\n ❯ 1. Yes\n   2. No\n\n Esc to cancel · Tab to amend\n")
        self.snap()
        r = self.keep()
        self.assertEqual(self.keys(), [])
        self.assertEqual(r["sessions"][0]["why"], "dialog")

    def test_compact_never_while_the_turn_runs(self):
        self.queued()
        self.show_raw("✻ Working… (12s · esc to interrupt)\n\n❯ \n")
        self.snap()
        r = self.keep()
        self.assertEqual(self.keys(), [])
        self.assertEqual(r["sessions"][0]["why"], "busy")

    def test_compact_once_per_thirty_minutes_and_after_a_fresh_snapshot(self):
        self.queued()
        self.snap()
        self.keep()
        self.assertEqual(len(self.keys()), 2)
        self.keep()
        self.assertEqual(len(self.keys()), 2, "a second run at once: nothing")
        self.age_record("lead-1", 31 * 60)
        r = self.keep()
        self.assertEqual(len(self.keys()), 2, "30 min passed but the snapshot is the old one: the compact hasn't shown yet")
        self.assertIn("same snapshot", r["sessions"][0]["why"])
        self.snap()  # the statusline wrote again: the context is still over 60%
        self.keep()
        self.assertEqual(len(self.keys()), 4)
        self.age_record("lead-1", 10 * 60)
        self.snap()
        self.keep()
        self.assertEqual(len(self.keys()), 4, "10 min on: inside the 30")

    def test_compact_reads_the_context_from_the_transcript_when_the_snapshot_has_none(self):
        self.queued()
        self.snap(pct=None)
        folder = os.path.join(self.cfg, "projects", "".join(ch if ch.isalnum() else "-" for ch in self.repo))
        os.makedirs(folder, exist_ok=True)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        use = lambda n: {"type": "assistant", "timestamp": now, "sessionId": "lead-1", "message": {
            "id": f"m{n}", "usage": {"input_tokens": 10, "cache_read_input_tokens": n, "cache_creation_input_tokens": 0,
                                     "output_tokens": 5}, "content": []}}
        with open(os.path.join(folder, "lead-1.jsonl"), "w") as f:
            f.write(json.dumps(use(30000)) + "\n" + json.dumps(use(150000)) + "\n")
        warm = self.keep()["sessions"][0]
        self.assertEqual(warm["pct"], 75)
        self.assertIn("cache warm", warm["why"])
        self.assertEqual(self.keys(), [])
        now = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=6)).isoformat()
        with open(os.path.join(folder, "lead-1.jsonl"), "w") as f:
            f.write(json.dumps(use(30000)) + "\n" + json.dumps(use(150000)) + "\n")
        env_cwd = self.keep()
        self.assertEqual(len(self.keys()), 2, env_cwd)
        self.assertEqual(env_cwd["sessions"][0]["pct"], 75)

    def test_session_filter_cannot_substitute_for_project_ownership(self):
        self.queued()
        self.snap(sid="elsewhere", cwd=self.tmp)
        self.assertEqual(self.keep("--session", "elsewhere")["sessions"], [])
        self.assertEqual(self.keys(), [])
        self.assertFalse(os.path.exists(self.state_path()))

    def test_compact_ignores_a_session_of_another_project_and_a_stale_snapshot(self):
        self.queued()
        self.snap(sid="elsewhere", cwd=self.tmp)
        self.snap(sid="old", age_s=9 * 3600)
        r = self.keep()
        self.assertEqual(self.keys(), [])
        self.assertEqual(r["sessions"], [])

    def test_compact_ignores_a_pane_that_is_not_a_pane_id(self):
        self.queued()
        self.snap(pane="%7; rm -rf /")
        self.keep()
        self.assertEqual(self.keys(), [])

    def test_compact_records_the_first_one_for_the_cost_comparison(self):
        self.queued()
        self.snap()
        self.keep()
        with open(self.state_path()) as f:
            first = json.load(f)["first"]
        self.assertLess(abs(first - time.time()), 60)
        self.age_record("lead-1", 31 * 60)
        self.snap()
        self.keep()
        with open(self.state_path()) as f:
            self.assertEqual(json.load(f)["first"], first, "the first stays the first")


class KeeperSafety(KeeperRig, HookCase):
    """T-5769 review: a pane is typed into only when it is the live Claude Code session the snapshot names; the focus is
    plain words; a locked state file is a row, not a crash."""

    def go(self, **kw):
        self.queued()
        self.snap(**kw)
        return self.keep()["sessions"][0]

    def test_compact_never_into_a_pane_running_bash_with_a_prompt(self):
        self.runs("bash")
        self.show("> ")  # a shell's PS2 or a here-doc prompt: the same glyph as Claude Code's
        row = self.go()
        self.assertEqual(self.keys(), [])
        self.assertEqual(row["action"], "skipped")
        self.assertIn("bash", row["why"])

    def test_compact_never_on_a_pid_mismatch(self):
        other = subprocess.Popen(["sleep", "600"])  # a pane whose first process is not an ancestor of the claude
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        self.runs("claude", pid=other.pid)
        row = self.go()
        self.assertEqual(self.keys(), [])
        self.assertIn("pid", row["why"])

    def test_compact_never_when_the_snapshot_names_no_claude_pid(self):
        row = self.go(pid=None)
        self.assertEqual(self.keys(), [])
        self.assertIn("pid", row["why"])

    def test_compact_never_when_the_pid_was_reused(self):
        row = self.go(claude_start="1")  # the pid is live, but it is not the process that wrote the snapshot
        self.assertEqual(self.keys(), [])
        self.assertIn("pid", row["why"])

    def test_compact_never_on_a_bare_prompt_with_no_claude_code_screen(self):
        self.show_raw("some output\n\n❯ \n")  # the claude command, the right pid, but no Claude Code footer: not its screen
        row = self.go()
        self.assertEqual(self.keys(), [])
        self.assertIn("not a Claude Code screen", row["why"])

    def test_compact_a_node_pane_with_the_right_pid_is_fine(self):
        self.runs("node")
        self.assertEqual(self.go()["action"], "sent")

    def test_compact_focus_is_plain_words(self):
        self.queued("Fix $(touch x); `id` | tee > f & rm \"a\" 'b' <c> {d} [e] ~ ! * ? #x \\ now")
        self.snap()
        self.keep()
        typed = self.keys()[0]
        text = typed.split(" -l ", 1)[1]
        self.assertRegex(text, r"^/compact [\w .,:()/'+%=@-]+$")
        for ch in "$`;|&<>\"{}[]~!*?#\\":
            self.assertNotIn(ch, text)
        self.assertIn("Fix", text)
        self.assertLessEqual(len(text), 9 + 300)

    def test_compact_a_locked_state_is_a_row_not_a_crash(self):
        import fcntl
        self.queued()
        self.snap()
        folder = os.path.join(self.home, "state", "keeper")
        os.makedirs(folder, exist_ok=True)
        fd = os.open(os.path.join(folder, ".lock"), os.O_CREAT | os.O_RDWR)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        r = self.keep()
        self.assertEqual(self.keys(), [])
        self.assertEqual(r["sessions"], [{"session": "-", "pct": None, "action": "skipped", "why": "locked"}])


class KeeperReadyGate(KeeperRig, HookCase):
    """T-10194: the keeper types only after tmuxpane.ready says so, the one check every typing caller takes. The keeper runs
    in process here (tick), so a patched tmuxpane.ready is the one the keeper calls."""

    def tick(self, **kw):
        from sampo import keeper
        with unittest.mock.patch.dict(os.environ, self.env):
            return keeper.tick(self.project(), only_sid="lead-1", **kw)

    def test_ready_gate_a_refusal_types_nothing_over_an_idle_looking_screen(self):  # T-10194
        from sampo import tmuxpane
        self.queued()
        self.snap()
        self.show()  # an empty input box: the screen itself would let the keeper type
        with unittest.mock.patch.object(tmuxpane, "ready", return_value=(False, "typed")) as ready:
            row, = self.tick()
        ready.assert_called_once()
        self.assertEqual(ready.call_args[0][0], self.PANE)
        self.assertEqual(self.keys(), [])
        self.assertEqual((row["action"], row["why"]), ("skipped", "typed"))

    def test_ready_gate_an_accepting_ready_still_types_the_compact(self):  # the positive control for the gate above
        from sampo import tmuxpane
        self.queued()
        self.snap()
        with unittest.mock.patch.object(tmuxpane, "ready", return_value=(True, "")):
            row, = self.tick()
        self.assertEqual(row["action"], "sent")
        self.assertEqual(len(self.keys()), 2)

    def test_ready_gate_a_screen_refusal_on_a_claude_pane_is_skipped_not_printed(self):  # T-14201: a refused Claude pane is skipped, never printed
        from sampo import tmuxpane
        self.queued()
        self.snap()
        with unittest.mock.patch.object(tmuxpane, "ready", return_value=(False, "dialog")):
            row, = self.tick(print_ok=True)
        self.assertEqual(self.keys(), [])
        self.assertEqual((row["action"], row["why"]), ("skipped", "dialog"))

    def test_ready_gate_a_refused_claude_pane_asks_claude_here_once(self):  # T-14201: the skip/print choice reuses ready's look
        from sampo import tmuxpane
        self.queued()
        self.snap()
        real = tmuxpane.claude_here
        with unittest.mock.patch.object(tmuxpane, "claude_here", wraps=real) as here, \
                unittest.mock.patch.object(tmuxpane, "state", return_value="dialog"):
            row, = self.tick(print_ok=True)
        self.assertEqual(here.call_count, 1)
        self.assertEqual((row["action"], row["why"]), ("skipped", "dialog"))
        self.assertEqual(self.keys(), [])

    def test_ready_gate_a_pane_that_is_not_claude_prints_when_printing_is_allowed(self):
        self.queued()
        self.snap()
        self.runs("bash")  # ready refuses on the command: the Stop hook prints the line, as before
        row, = self.tick(print_ok=True)
        self.assertEqual(self.keys(), [])
        self.assertEqual(row["action"], "print")
        self.assertIn("bash", row["why"])


class KeeperDecide(unittest.TestCase):
    """The decision is one pure function: the harness adapters (Claude Code, `sampo code`, headless) feed it a percent and
    whether the session is at a task boundary, and act on its answer."""

    def test_decide_is_a_pure_function_of_the_reading(self):
        from sampo import keeper
        now = 100000.0
        self.assertEqual(keeper.decide(72, True, None, {"now": now}), (True, ""))
        self.assertEqual(keeper.decide(60, True, None, {"now": now})[0], False)
        self.assertIn("not over", keeper.decide(60, True, None, {"now": now})[1])
        self.assertIn("no context", keeper.decide(None, True, None, {"now": now})[1])
        self.assertEqual(keeper.decide(90, False, None, {"now": now}), (False, "mid-task"))
        self.assertIn("30 minutes", keeper.decide(90, True, now - 600, {"now": now})[1])
        self.assertEqual(keeper.decide(90, True, now - 3600, {"now": now})[0], True)
        same = keeper.decide(90, True, now - 3600, {"now": now, "snap": 5, "last_snap": 5})
        self.assertEqual(same[0], False)
        self.assertIn("same snapshot", same[1])
        self.assertEqual(keeper.decide(90, True, now - 3600, {"now": now, "snap": 6, "last_snap": 5})[0], True)


class ColdCacheGate(unittest.TestCase):  # K40 (T-14457): a compact rewrites a warm prompt cache for nothing
    """A session whose last turn is younger than the prompt cache's life waits for the cache to lapse (its compact would
    throw the warm cache away), unless its context is past the hard cap. A reading with no turn age is judged as before."""

    def test_a_warm_cache_defers_the_compact_under_the_hard_cap(self):
        from sampo import keeper
        now = 100000.0
        act, why = keeper.decide(72, True, None, {"now": now, "idle": 60})
        self.assertFalse(act)
        self.assertIn("cache warm", why)

    def test_a_cold_cache_compacts_and_so_does_a_full_context(self):
        from sampo import keeper
        now = 100000.0
        self.assertEqual(keeper.decide(72, True, None, {"now": now, "idle": keeper.CACHE_TTL_S + 1})[0], True)
        self.assertEqual(keeper.decide(keeper.HARD_PCT, True, None, {"now": now, "idle": 60})[0], True)

    def test_no_turn_age_keeps_the_old_rule(self):
        from sampo import keeper
        self.assertEqual(keeper.decide(72, True, None, {"now": 100000.0}), (True, ""))

    def test_the_turn_age_is_read_from_the_last_assistant_row(self):
        import tempfile
        from sampo import keeper
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps({"type": "assistant", "timestamp": "2026-12-14T10:00:00Z",
                                    "message": {"usage": {"input_tokens": 5}}}) + "\n")
                f.write(json.dumps({"type": "user", "timestamp": "2026-12-14T10:05:00Z"}) + "\n")
            t0 = datetime.datetime(2026, 12, 14, 10, 1, 0, tzinfo=datetime.timezone.utc).timestamp()
            self.assertEqual(keeper._cache_age(keeper._usage_row("s", {"transcript_path": path}), t0)[0], 60.0)
            self.assertIsNone(keeper._usage_row("s", {"transcript_path": os.path.join(d, "none.jsonl")}))

    def test_the_millisecond_stamps_Claude_Code_writes_give_the_turn_age(self):  # T-14457 review HIGH
        import tempfile
        from sampo import keeper
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps({"type": "assistant", "timestamp": "2026-12-14T10:00:00.123Z",
                                    "message": {"usage": {"input_tokens": 5}}}) + "\n")
            t0 = datetime.datetime(2026, 12, 14, 10, 1, 0, tzinfo=datetime.timezone.utc).timestamp()
            self.assertAlmostEqual(keeper._cache_age(keeper._usage_row("s", {"transcript_path": path}), t0)[0], 59.877, places=3)

    def test_a_one_hour_cache_is_read_from_the_usage_row(self):  # T-14457 review MEDIUM: a session can write the 1 h cache
        import tempfile
        from sampo import keeper
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps({"type": "assistant", "timestamp": "2026-12-14T10:00:00Z",
                                    "message": {"usage": {"input_tokens": 5, "cache_creation_input_tokens": 9,
                                                          "cache_creation": {"ephemeral_1h_input_tokens": 9}}}}) + "\n")
            t0 = datetime.datetime(2026, 12, 14, 10, 10, 0, tzinfo=datetime.timezone.utc).timestamp()
            self.assertEqual(keeper._cache_age(
                keeper._usage_row("s", {"transcript_path": path}), t0), (600.0, keeper.LONG_TTL_S))
            act, why = keeper.decide(72, True, None, {"now": t0, "idle": 600, "ttl": keeper.LONG_TTL_S})
            self.assertFalse(act)
            self.assertIn("cache warm", why)

    def test_the_pass_hands_the_turn_age_to_decide(self):  # T-14457 review MEDIUM: the wiring had no test
        import tempfile
        from unittest import mock
        from sampo import keeper
        now = datetime.datetime(2026, 12, 14, 10, 1, 0, tzinfo=datetime.timezone.utc).timestamp()
        with tempfile.TemporaryDirectory() as d:
            sdir = os.path.join(d, "sessions")
            os.makedirs(sdir)
            with open(os.path.join(sdir, "s.json"), "w", encoding="utf-8") as f:
                json.dump({"ts": "2026-12-14T10:01:00Z", "cwd": d, "context_pct": 72}, f)
            p = mock.Mock(slug="x", lane=None)
            with mock.patch.object(keeper.c, "find_project", return_value=p), \
                    mock.patch.object(keeper, "_load", return_value={"panes": {}}), \
                    mock.patch.object(keeper, "_cache_age", return_value=(42.0, 300)), \
                    mock.patch.object(keeper, "decide", return_value=(False, "x")) as dec, \
                    mock.patch.object(keeper.c, "active_brief_fast", return_value=None):
                keeper._pass(p, now, True, "s", False, True, sdir, ["s.json"], [])
            state = dec.call_args[0][3]
            self.assertEqual((state["idle"], state["ttl"]), (42.0, 300))

    def test_the_stop_hook_line_is_not_held_back_by_a_warm_cache(self):  # T-14457 review MEDIUM: at Stop the turn just ended
        import tempfile
        from unittest import mock
        from sampo import keeper
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "sessions"))
            with open(os.path.join(d, "sessions", "s.json"), "w", encoding="utf-8") as f:
                json.dump({"context_pct": 80, "cwd": d}, f)
            p = mock.Mock(slug="x", lane=None, root=d)
            row = {"action": "print", "pct": 80, "line": "/compact x"}
            with mock.patch.object(keeper.c, "find_project", return_value=p), \
                    mock.patch.object(keeper.c, "headless", return_value=False), \
                    mock.patch.object(keeper.c, "state_dir", return_value=d), \
                    mock.patch.object(keeper.c, "active_brief_fast", return_value=None), \
                    mock.patch.object(keeper.tmuxpane, "valid", return_value=False), \
                    mock.patch.object(keeper, "tick", return_value=[row]) as t:
                line = keeper.after_stop({"session_id": "s", "cwd": d})
        self.assertIn("/compact x", line)
        self.assertFalse(t.call_args[1].get("cache_gate", True))  # the hook cannot wait for the cache: it shows the line

    def test_watch_waits_for_the_cache_to_lapse_then_compacts(self):
        from unittest import mock
        from sampo import keeper
        warm = [{"action": "skipped", "why": "cache warm: the last turn ended 60 s ago"}]
        sent = [{"action": "sent", "why": "", "line": "/compact"}]
        with mock.patch.object(keeper, "tick", side_effect=[warm, warm, sent]) as tick, \
                mock.patch.object(keeper.time, "sleep"):
            rows = keeper.watch(None, "s", delay=0, poll=5, tries=1)
        self.assertEqual(rows, sent)
        self.assertEqual(tick.call_count, 3)

    def test_watch_waits_out_a_one_hour_cache_in_short_naps(self):  # T-14457 review MEDIUM: the wait_s branch
        from unittest import mock
        from sampo import keeper
        clock, naps, sent = [1000.0], [], [{"action": "sent", "why": "", "line": "/compact"}]
        lapse = clock[0] + 3010  # far past COLD_WAIT_S: only the deadline moved by wait_s reaches it

        def tick(p, only_sid):
            left = lapse - clock[0]
            return [{"action": "skipped", "why": "cache warm", "wait_s": round(left)}] if left > 0 else sent

        def sleep(s):
            naps.append(s)
            clock[0] += s

        with mock.patch.object(keeper, "tick", side_effect=tick), \
                mock.patch.object(keeper.time, "monotonic", side_effect=lambda: clock[0]), \
                mock.patch.object(keeper.time, "sleep", side_effect=sleep):
            self.assertEqual(keeper.watch(None, "s", delay=0, poll=5, tries=1), sent)
        self.assertEqual((max(naps), naps[-1], sum(naps)), (keeper.WAIT_NAP_S, 10, 3010))

    def test_a_new_turn_does_not_extend_the_deadline_or_leave_a_stale_launch_stamp(self):
        from unittest import mock
        from sampo import keeper
        clock = [0]

        def advance(secs):
            clock[0] += secs
            self.assertLessEqual(clock[0], keeper.COLD_WAIT_S)

        renewed = [{"action": "skipped", "why": "cache warm", "wait_s": 300}]
        with mock.patch.object(keeper, "tick", return_value=renewed), \
                mock.patch.object(keeper.time, "monotonic", side_effect=lambda: clock[0]), \
                mock.patch.object(keeper.os, "utime") as touch, mock.patch.object(keeper.time, "sleep", side_effect=advance):
            self.assertEqual(keeper.watch(None, "s", delay=0), renewed)
        self.assertEqual(clock[0], keeper.COLD_WAIT_S)
        self.assertEqual(touch.call_count, 6)

    def test_malformed_tail_and_timezone_offsets_use_one_reading(self):
        import tempfile
        from sampo import keeper
        with tempfile.TemporaryDirectory() as d:
            snap = {"transcript_path": os.path.join(d, "session.jsonl"), "context_size": 100}
            with open(snap["transcript_path"], "w") as f:
                f.write(json.dumps({"type": "assistant", "timestamp": "2026-12-14T11:00:00+01:00",
                                    "message": {"usage": {"input_tokens": 78}}}) + "\n")
                f.write('[]\nnull\n{"type":"assistant","message":{"usage":true}}\n{')
            row = keeper._usage_row("s", snap)
            self.assertEqual(keeper._usage_pct(row, snap), 78)
            now = datetime.datetime(2026, 12, 14, 10, 1, tzinfo=datetime.timezone.utc).timestamp()
            self.assertEqual(keeper._cache_age(row, now), (60.0, 300))

    def test_watch_stops_waiting_at_its_cold_deadline(self):
        from unittest import mock
        from sampo import keeper
        warm = [{"action": "skipped", "why": "cache warm: the last turn ended 60 s ago"}]
        with mock.patch.object(keeper, "tick", return_value=warm), mock.patch.object(keeper, "COLD_WAIT_S", 0), \
                mock.patch.object(keeper.time, "sleep"):
            self.assertEqual(keeper.watch(None, "s", delay=0, poll=5, tries=1), warm)


class KeeperCodeAdapter(unittest.TestCase):
    """`sampo code` reads its own conversation's size against its context room; its sink is the run's own context trim
    (Run.sight cuts old results past 70% of the room, trim() always for a priced profile): the keeper adds a journal row."""

    class Run:
        keeper_at = None

        def __init__(self):
            self.rows = []

        def log(self, **rec):
            self.rows.append(rec)

    def test_code_reader_measures_the_conversation_against_the_room(self):
        from sampo import keeper
        profile = {"name": "local", "context": 1000}  # room: 1000 less a quarter, 750 tokens, chars over 4
        self.assertEqual(keeper.read_code([{"content": "x" * 2400}], profile), 80)
        self.assertIsNone(keeper.read_code([{"content": "x" * 2400}], {"name": "api", "context": 1000, "price": [1, 2]}),
                          "a priced profile is trimmed on every send: no reading")
        self.assertIsNone(keeper.read_code([{"content": "x"}], {"name": "unknown"}), "no known context: no reading")

    def test_code_sink_notes_a_row_once_per_thirty_minutes(self):
        from sampo import keeper
        run, profile, msgs = self.Run(), {"name": "local", "context": 1000}, [{"content": "x" * 2400}]
        row = keeper.code_tick(run, "step-1", msgs, profile, now=1000.0)
        self.assertEqual((row["how"], row["pct"], row["action"]), ("code", 80, "trim"))
        self.assertEqual(run.rows[0]["kind"], "keeper")
        self.assertIsNone(keeper.code_tick(run, "step-1", msgs, profile, now=1600.0), "inside the 30 minutes")
        self.assertIsNotNone(keeper.code_tick(run, "step-1", msgs, profile, now=1000.0 + 1801))
        self.assertIsNone(keeper.code_tick(run, "step-1", [{"content": "x" * 100}], profile, now=9000.0), "under 60%")


class KeeperSpawn(KeeperRig, HookCase):
    """T-5769 review: the Stop hook fires while the pane still shows the spinner, so the keeper runs from a detached
    child a few seconds later, one per session at a time, and waits out a busy pane."""

    def test_stop_spawns_one_detached_delayed_child_per_session(self):
        import unittest.mock
        from sampo import keeper
        self.queued()
        self.snap()
        calls = []

        real = subprocess.Popen

        class Popen(real):  # only the detached keeper is recorded; tmux and ps still run (subprocess.run builds on Popen)
            def __init__(self, argv, **kw):
                if isinstance(argv, list) and "keeper" in argv:
                    calls.append((argv, kw))
                    argv, kw = ["true"], {}
                super().__init__(argv, **kw)

        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        env.update(self.env)  # the fake tmux first on PATH
        with unittest.mock.patch.dict(os.environ, env, clear=True), unittest.mock.patch.object(keeper.subprocess, "Popen", Popen):
            self.assertIsNone(keeper.after_stop({"session_id": "lead-1", "cwd": self.repo}))
            self.assertEqual(len(calls), 1, calls)
            argv, kw = calls[0]
            self.assertEqual(argv[1:3], ["keeper", "--session"])
            self.assertEqual(argv[3], "lead-1")
            self.assertIn("--delay", argv)
            self.assertTrue(kw.get("start_new_session"))
            self.assertEqual(self.keys(), [], "the hook itself types nothing: the pane is still on its spinner")
            keeper.after_stop({"session_id": "lead-1", "cwd": self.repo})
            self.assertEqual(len(calls), 1, "single flight: the one before is still to run")
            for stamp in os.listdir(os.path.join(self.home, "state")):
                if stamp.startswith("keeper-run-"):
                    path = os.path.join(self.home, "state", stamp)
                    os.utime(path, (time.time() - 300, time.time() - 300))
            keeper.after_stop({"session_id": "lead-1", "cwd": self.repo})
            self.assertEqual(len(calls), 2, "a child that died leaves no lock for good")

    def test_the_child_waits_out_a_busy_pane_then_types(self):
        self.queued()
        self.snap()
        with open(self.busy_file, "w") as f:
            f.write("✻ Thinking… (3s · esc to interrupt)\n❯ \n")
        with open(self.busy_for, "w") as f:
            f.write("2")  # the first two reads show the spinner
        r = self.keep("--session", "lead-1", "--delay", "0", "--poll", "0.1")
        self.assertEqual([x["action"] for x in r["sessions"]], ["sent"], r)
        self.assertEqual(len(self.keys()), 2)

    def test_the_child_gives_up_on_a_pane_that_stays_busy(self):
        self.queued()
        self.snap()
        with open(self.busy_file, "w") as f:
            f.write("✻ Thinking… (3s · esc to interrupt)\n❯ \n")
        with open(self.busy_for, "w") as f:
            f.write("1000")
        r = self.keep("--session", "lead-1", "--delay", "0", "--poll", "0.1", "--tries", "3")
        self.assertEqual(r["sessions"][0]["why"], "busy")
        self.assertEqual(self.keys(), [])
        self.assertEqual(open(self.count_file).read().strip(), "3", "three looks, no more")


class KeeperPhase(CodeCase):
    """T-5794: Run.phase calls keeper.code_tick in a try that swallows any error, so a broken call left no trace; this one
    drives a whole `fm code` run on an unpriced profile with a small context and reads the keeper row off its journal."""
    repo_seed = (CodeCase.repo_seed[0], (*CodeCase.repo_seed[1], ("notes.txt", "a line of notes that fills a small context\n" * 180)))
    # the plan and 256 tokens of output fit in 6000 (T-12842); the file it reads takes the conversation past 60%
    SCRIPT = (call("read", path="notes.txt"), {**call("edit", file="calc.py", old="a - b", new="a + b"), "in": 2600},
              {**call("done", summary="fixed"), "in": 2700})  # what the server says it read: fewer reads as a cut prompt

    def run_small(self, context, *script, price=None):
        self.serve("anthropic", plan(), *script, name="small")
        path = os.path.join(self.home, "models.json")
        with open(path) as fh:
            conf = json.load(fh)
        conf["profiles"]["small"]["context"] = context
        if price:
            conf["profiles"]["small"]["price"] = price
        with open(path, "w") as fh:
            json.dump(conf, fh)
        return self.code("fix add", "--model", "small", check=False)

    def keeper_rows(self):
        return [r for r in (json.loads(x) for x in journal_text(self).splitlines()) if r.get("kind") == "keeper"]

    def test_phase_drives_code_tick_and_its_keeper_row_is_in_the_journal(self):
        r = self.run_small(6000, *self.SCRIPT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        rows = self.keeper_rows()
        self.assertEqual(len(rows), 1, "once per 30 minutes: one row for the run")
        self.assertEqual((rows[0]["how"], rows[0]["action"]), ("code", "trim"))
        self.assertGreaterEqual(rows[0]["pct"], 60)

    def test_phase_drives_code_tick_and_a_priced_profile_has_no_row(self):
        r = self.run_small(6000, *self.SCRIPT, price={"in": 3.0, "out": 15.0})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.keeper_rows(), [], "trimmed on every send: no room to fill, no row")


if __name__ == "__main__":
    unittest.main()
