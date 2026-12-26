"""T-4320. A real Stop and wait-timer use the waited command's measured duration."""
# map-links: plugin/lib/sampo/hooks.py, plugin/lib/sampo/selfcheck.py
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from helpers import PLUGIN
from test_hooks import HookCase
from sampo import core as c


class OverrunWake(HookCase):
    def test_event_only_wait_uses_actual_start_and_history_without_copying_a_command(self):
        self.fm("init")
        tid = self.task()
        p = self.project()
        sid = "sess-1"
        for i, command in enumerate(["pytest sensitive_one.py", "pytest sensitive_two.py"]):
            for seconds in (8, 12, 16):
                c.log_event(p, "evidence", task=tid, data=dict(s=seconds + i, cmd=command, result="exit 0"))
            response = "background task ID: b0" if i == 0 else "moved to the background (ID: b1)"
            self.hook("PostToolUse", dict(session_id=sid, tool_name="Bash", tool_response=response,
                                          tool_input=dict(command=command, run_in_background=i == 0)))
            self.backdate(f"b{i}", 90, kinds=("bg_start",))
        starts = [row for row in self.events() if row.get("kind") == "bg_start"]
        self.assertEqual(len(starts), 2)
        self.assertNotIn("sensitive", json.dumps(starts))
        self.hook("Stop", dict(session_id=sid, last_assistant_message="Waiting for checks."))
        record = json.loads(Path(p.dir, "gate.json").read_text())["drive"][sid]["wait_jobs"]
        self.assertEqual(record["typ"], {"b0": 12, "b1": 13})
        self.assertNotIn("sensitive", json.dumps(record))
        self.assertGreaterEqual(record["at"] - record["since"]["b0"], 89)

    def test_engine_job_uses_command_timing_across_processes_and_claims_once(self):
        self.fm("init")
        tid = self.task()
        p = c.find_project(self.repo)
        cmd = "pytest selected_check"
        for seconds in (5, 15, 25):
            c.log_event(p, "evidence", task=tid, data=dict(s=seconds, cmd=cmd, result="exit 0"))
        sid = "sess-1"
        self.hook("Stop", dict(session_id=sid, last_assistant_message="Waiting on tests.",
                               background_tasks=[dict(id="j9", type="shell", command=cmd)]))
        gate = Path(p.dir, "gate.json")
        data = json.loads(gate.read_text())
        record = data["drive"][sid]["wait_jobs"]
        self.assertEqual(record["typ"]["j9"], 15)
        record["since"]["j9"] = time.time() - 80
        gate.write_text(json.dumps(data))
        for code in (2, 0):
            result = subprocess.run([sys.executable, os.path.join(PLUGIN, "hooks", "wait-timer")],
                                    input=json.dumps(dict(session_id=sid, cwd=self.repo, hook_event_name="Stop")),
                                    env=dict(os.environ, FOREMAN_HOME=self.home, SAMPO_WAIT_SETTLE_S="0"),
                                    cwd=self.repo, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertIn("typical 15 s", result.stderr)
                self.assertIn(tid, result.stderr)
            else:
                self.assertFalse(result.stderr)
