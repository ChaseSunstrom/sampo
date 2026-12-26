"""T-4320. A mixed wait advances from lane to call to job while a dependency clears."""
# map-links: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/blocked.py
import contextlib
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from unittest import mock

from test_hooks import HookCase
from sampo import blocked, bus, core as c, hooks as h, selfcheck


class StallNoticed(HookCase):
    def test_next_deadline_wins_without_repeating_a_claim_or_passing_a_block(self):
        self.fm("init")
        tid, prerequisite, next_id = [self.task(name, focus=False) for name in
                                      ("Build parser", "Parse schema", "Read schema")]
        p = self.project()
        sid, agent = "fixture", "builder66"
        lane = Path(self.repo, ".claude", "worktrees", "agent-" + agent)
        subprocess.run(["git", "worktree", "add", "-q", "-b", "work", str(lane)], cwd=self.repo, check=True)
        b = c.find_brief(p, tid)
        b.meta.update(builder=c.now(), lane=str(lane),
                      builder_proc=f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}")
        c.save_brief(p, b)
        pending = c.find_brief(p, next_id)
        pending.meta.update(status="blocked", depends_on=[prerequisite])
        pending.append_log("blocked")
        c.save_brief(p, pending)
        cmd = "pytest integration"
        for seconds in (14, 15, 16):
            c.log_event(p, "evidence", task=tid, data=dict(result="exit 0", cmd=cmd, s=seconds))
        with mock.patch.dict(os.environ, FOREMAN_NOW="2026-12-01T00:00:00Z"):
            self.assertEqual(blocked.review(p, asks=0)["waits"], {next_id: [prerequisite]})

        now = time.time()
        start = now
        def sleep(seconds):
            nonlocal now
            now += seconds

        def wake():
            record = h._wait_record(p, {agent: start, "check": start}, now, {agent: "builder"},
                                    [dict(id="check", command=cmd)], [c.find_brief(p, tid)])
            gate = {"drive": {sid: {"wait_jobs": record}}}
            Path(p.dir, "gate.json").write_text(json.dumps(gate))
            with contextlib.redirect_stderr(io.StringIO()) as text:
                code = h.wait_timer(json.dumps(dict(session_id=sid, cwd=self.repo)))
            self.assertEqual(code, 2, text.getvalue())
            return text.getvalue()

        env = dict(FOREMAN_WAIT_SETTLE_S="0", FM_STALL_MIN="0.5", FOREMAN_NOW="2026-12-01T00:01:00Z")
        # Only the timer advances the simulated clock. A subprocess polling Git under load must sleep in real time.
        with mock.patch.dict(os.environ, env), mock.patch.object(signal, "signal"), \
                mock.patch.object(time, "time", side_effect=lambda: now), \
                mock.patch.object(h, "time", mock.Mock(wraps=time, sleep=sleep)), \
                mock.patch.object(selfcheck, "STUCK_CALL_S", 15):
            self.assertIn("stalled", wake())
            self.assertAlmostEqual(now - start, 30, delta=2)
            c.stamp_call("fixture", session=sid, agent=agent, cwd=str(lane))
            self.assertIn("foreground call", wake())
            self.assertAlmostEqual(now - start, 45, delta=2)
            c.call_done("fixture")
            dep = c.find_brief(p, prerequisite)
            dep.meta["status"] = "dropped"
            c.save_brief(p, dep)
            c.log_event(p, "task_drop", task=prerequisite)
            self.assertTrue(blocked.due(p))
            self.assertEqual([x["id"] for x in blocked.review(p, asks=0)["freed"]], [next_id])
            self.assertIn("typical 15 s", wake())
            self.assertAlmostEqual(now - start, 75, delta=1)
        wakes = [r["why"] for r in self.events() if r.get("kind") == "wait_wake"]
        self.assertEqual(wakes, ["builder_stall", "builder_call", "stuck"])
