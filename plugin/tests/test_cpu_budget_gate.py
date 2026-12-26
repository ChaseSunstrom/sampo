"""T-4312. The CLI and merge metric must not create free lead hours from a child's calls."""
import json
from pathlib import Path
import time

from helpers import ForemanTestCase
from sampo import cpubudget, cpuforecast as fc


class CpuGate(ForemanTestCase):
    def test_one_worker_cannot_move_a_projection_below_the_goal_by_reusing_the_lead_id(self):
        self.fm("init")
        now = int(time.time()) - 10
        state = Path(self.home, "state")
        budget = cpubudget.load()
        person = dict(session_id="lead", agent_id="worker")
        events = [dict(kind=kind, ts=at, **person) for kind, at in
                  (("subagent_start", now-3600), ("tool", now-3600), ("tool_fail", now), ("subagent_stop", now))]
        (state / "events.jsonl").write_text("".join(json.dumps(x) + "\n" for x in events))
        # At 100 agents one hour of work projects to 11% of this machine.
        seconds = 3600 * budget["cores_basis"] * .11 / 100
        (state / "costs.jsonl").write_text(json.dumps(dict(t=now-1, cpu_s=seconds)) + "\n")
        for command, key in [(("cpu", "forecast", "--agents", "100"), "pct"),
                             (("measure", "cpu-at-100", "--window", "1"), "median")]:
            with self.subTest(command=command):
                result = self.fm(*command, "--max", "10", "--json", check=False)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertAlmostEqual(json.loads(result.stdout)[key], 11)

    def test_child_and_lead_may_overlap_but_only_their_own_calls_extend_them(self):
        def event(at, kind, aid=None):
            return dict(at=at, kind=kind, sid="lead", aid=aid)
        rows = dict(start=0, end=3600, data=[
            event(-60, "subagent_start", "a"), event(0, "tool", "a"),
            event(600, "tool"), event(1200, "tool_fail"),
            event(1800, "subagent_stop", "a"),
            event(2400, "subagent_start", "b"), event(3000, "tool", "b"),
            event(3200, "tool", "c"), event(3500, "tool_fail", "c")])
        # Closed a, lead, still-running b up to its observed call, and c missing its start.
        self.assertAlmostEqual(fc.agent_hours(rows), (1800 + 600 + 600 + 300) / 3600)
