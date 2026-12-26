"""T-4320. Real Stop and asynchronous wait-timer on a builder-only checkout and alongside jobs."""
# map-links: plugin/lib/sampo/hooks.py, plugin/hooks/wait-timer
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest import mock

from helpers import PLUGIN
from test_hooks import HookCase
from sampo import core as c, selfcheck


class BuilderWake(HookCase):
    def test_real_stop_records_waited_lane_and_timer_claims_hung_call_once(self):
        self.fm("init")
        tid = self.task("Build a parser", focus=False)
        p = self.project()
        sid, aid = "sess-1", "builder4"
        path = Path(self.repo, ".claude", "worktrees", "agent-" + aid)
        path.mkdir(parents=True)
        b = c.find_brief(p, tid)
        b.meta.update(lane=str(path), builder=c.now())
        c.save_brief(p, b)
        self.hook("SubagentStart", dict(session_id=sid, agent_id=aid, agent_type="sampo:builder"))
        for jobs in ([dict(id="check1", type="shell")], []):
            self.hook("Stop", dict(session_id=sid, last_assistant_message="Waiting.", background_tasks=jobs))
            record = json.loads(Path(p.dir, "gate.json").read_text())["drive"][sid]["wait_jobs"]
            self.assertEqual(record["lanes"], {tid: str(path)})
            self.assertEqual(set(record["since"]), {aid, *(j["id"] for j in jobs)})
        with mock.patch.object(time, "time", return_value=time.time() - selfcheck.STUCK_CALL_S - 5):
            c.stamp_call("fixture", session=sid, agent=aid, cwd=str(path), command="sensitive fixture command")
        env = dict(os.environ, FOREMAN_HOME=self.home, SAMPO_WAIT_SETTLE_S="0")
        env.pop("DISPLAY", None)
        for code in (2, 0):
            result = subprocess.run([sys.executable, os.path.join(PLUGIN, "hooks", "wait-timer")],
                                    input=json.dumps(dict(session_id=sid, cwd=self.repo, hook_event_name="Stop")),
                                    env=env, cwd=self.repo, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertIn(aid, result.stderr)
                self.assertIn("call", result.stderr)
                self.assertNotIn("sensitive", result.stderr)
            else:
                self.assertFalse(result.stderr)
        wakes = [e for e in self.events() if e["kind"] == "wait_wake"]
        self.assertEqual([e["why"] for e in wakes], ["builder_call"])
