"""T-6758: the hook dispatcher reads its event JSON from stdin as bytes and decodes it with "replace", so a payload that is
not valid UTF-8 (a lone byte 0xed inside a string) never crashes the dispatcher: each event answers without a traceback.
The fallback path (no newer interpreter to re-run under, FOREMAN_PY_CHILD set) is the one that used to crash."""
import os
import subprocess
import sys

from helpers import HOOK, PLUGIN
from test_hooks import HookCase


class HookStdinUtf8(HookCase):
    def run_raw(self, event, body, script=None, env_extra=None):
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_NO_PROMPT_MAC="1", FOREMAN_PY_CHILD="1")
        env.pop("SAMPO_HOOK_SLACK", None)
        env.pop("CLAUDECODE", None)
        env["PYTHONIOENCODING"] = "utf-8:strict"  # a C locale reads stdin as surrogateescape: the bug would hide there
        self._isolate_state(env)
        env.update(env_extra or {})
        argv = [sys.executable, script] if script else [sys.executable, HOOK, event]
        return subprocess.run(argv, input=body, capture_output=True, cwd=self.repo, env=env, timeout=60)

    def payload(self, event):
        return (b'{"session_id": "sess-1", "cwd": "' + self.repo.encode() + b'", "hook_event_name": "'
                + event.encode() + b'", "message": "caf\xed", "prompt": "bad \xed byte", "reason": "x"}')

    def check_event(self, event):
        proc = self.run_raw(event, self.payload(event))
        self.assertNotIn(b"UnicodeDecodeError", proc.stderr)
        self.assertNotIn(b"Traceback", proc.stderr)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])

    def check_script(self, name):
        """A sibling hook script under plugin/hooks: it reads its stdin the same way, so a bad byte must not crash it."""
        proc = self.run_raw(name, self.payload("Stop"), script=os.path.join(PLUGIN, "hooks", name))
        self.assertNotIn(b"UnicodeDecodeError", proc.stderr)
        self.assertNotIn(b"Traceback", proc.stderr)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])

    def test_stdin_invalid_utf8_statusline(self):
        self.check_script("statusline")

    def test_stdin_invalid_utf8_subagent_statusline(self):
        """The script swallows a decode error (exit 0, no row): a bad byte in a task's description must still print
        that task's row."""
        body = (b'{"cwd": "' + self.repo.encode() + b'", "columns": 120, "tasks": [{"id": "t1", "label": "Agent", '
                b'"description": "caf\xed work"}]}')
        proc = self.run_raw("subagent-statusline", body, script=os.path.join(PLUGIN, "hooks", "subagent-statusline"))
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertIn(b'"id": "t1"', proc.stdout, "no row for the task with a bad byte")

    def test_stdin_invalid_utf8_PreToolUse(self):
        """The guard's own event: a bad byte in the tool input must not turn into a crash the guard reads as allow."""
        body = (b'{"session_id": "sess-1", "cwd": "' + self.repo.encode() + b'", "hook_event_name": "PreToolUse", '
                b'"tool_name": "Bash", "tool_input": {"command": "echo caf\xed"}}')
        proc = self.run_raw("PreToolUse", body)
        self.assertNotIn(b"UnicodeDecodeError", proc.stderr)
        self.assertNotIn(b"Traceback", proc.stderr)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])

    def test_stdin_invalid_utf8_wait_timer(self):
        """The script swallows every error (exit 0, no traceback), so a strict text read passes a run-only check: read
        its source too, and require the bytes read that the decode happens in."""
        self.check_script("wait-timer")
        with open(os.path.join(PLUGIN, "hooks", "wait-timer"), encoding="utf-8") as f:
            source = f.read()
        self.assertIn("sys.stdin.buffer.read().decode(\"utf-8\", \"replace\")", source)
        self.assertNotIn("sys.stdin.read(", source)

    def test_stdin_invalid_utf8_compact(self):
        """A long Bash output with a bad byte must still be saved: the decode error used to be read as bad JSON, so
        compaction was skipped without a word."""
        state = os.path.join(self.tmp, "state")
        body = (b'{"session_id": "sess-1", "tool_name": "Bash", "tool_input": {"command": "make"}, '
                b'"tool_response": {"stdout": "' + b"x" * 7000 + b'\xed", "stderr": ""}}')  # a raw bad byte
        proc = self.run_raw("compact", body, script=os.path.join(PLUGIN, "hooks", "compact"),
                            env_extra={"FOREMAN_STATE": state})
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        folder = os.path.join(state, "outputs", "sess-1")
        self.assertTrue(os.path.isdir(folder) and os.listdir(folder), "the long output was not saved")

    def test_no_text_mode_stdin_read_in_hook_scripts(self):
        """Every hook script reads stdin as bytes and decodes with "replace" (the wait timer and the compaction hook
        swallow a decode error, so a text read there loses the answer silently)."""
        offenders = []
        for name in ("hook", "statusline", "subagent-statusline", "wait-timer", "compact"):
            with open(os.path.join(PLUGIN, "hooks", name), encoding="utf-8") as f:
                if "sys.stdin.read(" in f.read():
                    offenders.append(name)
        self.assertEqual(offenders, [])

    def test_stdin_invalid_utf8_PostToolUse(self):
        self.check_event("PostToolUse")

    def test_stdin_invalid_utf8_PreCompact(self):
        self.check_event("PreCompact")

    def test_stdin_invalid_utf8_PreModelSwitch(self):
        self.check_event("PreModelSwitch")

    def test_stdin_invalid_utf8_TaskCompleted(self):
        self.check_event("TaskCompleted")

    def test_stdin_invalid_utf8_SubagentStart(self):
        self.check_event("SubagentStart")

    def test_stdin_invalid_utf8_SubagentStop(self):
        self.check_event("SubagentStop")

    def test_stdin_invalid_utf8_Notification(self):
        self.check_event("Notification")

    def test_stdin_invalid_utf8_SessionEnd(self):
        self.check_event("SessionEnd")
