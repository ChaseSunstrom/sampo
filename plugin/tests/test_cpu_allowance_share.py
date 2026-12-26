"""An allowance from actual traffic must account for every measured line on a surface."""
import copy
import unittest

import helpers  # noqa: F401  Install plugin/lib in a fresh runner.
from sampo import cpubudget, cpuforecast


class AllowanceShare(unittest.TestCase):
    def test_the_measured_workload_spends_exactly_each_surface_share_at_its_allowance(self):
        records = [dict(at=at, kind="tool", sid="lead") for at in (0, 3600)]
        records.extend([
            dict(kind="hook_ms", event="PreToolUse", fast=True, cpu=5),
            dict(kind="hook_ms", event="PreToolUse", cpu=50),
            dict(kind="hook_cpu", event="PostToolUse", cpu=20),
            dict(kind="hook_cpu", event="SubagentStop", cpu=30),
            dict(kind="verb_cpu", verb="check", cpu=60),
            dict(kind="verb_cpu", verb="lane list", cpu=80),
            dict(kind="test_run", cpu=1000),
            dict(kind="line_cpu", n=10, cpu=4),
        ])
        rows = dict(start=0, end=3600, clipped=False, data=records)
        budget = cpubudget.load()
        budget["rates"]["statusline"]["per_agent_hour"] = 0
        initial = copy.deepcopy(budget)
        got = cpuforecast.forecast(rows, budget, 100)
        self.assertEqual({r["surface"] for r in got["lines"]}, set(cpubudget.SURFACES))
        for surface in got["surfaces"]:
            lines = [r for r in got["lines"] if r["surface"] == surface["surface"]]
            used = sum(r["per_agent_hour"] * r["observed_allowance_ms"] for r in lines)
            self.assertAlmostEqual(used * 100 * 100 / 3600000 / budget["cores_basis"], surface["allowance_pct"])
        ui, = [r for r in got["lines"] if r["surface"] == "ui"]
        self.assertIsNone(ui["allowance_ms"], "the old seed has no UI calls")
        self.assertEqual(ui["per_agent_hour"], 10)
        self.assertGreater(ui["observed_allowance_ms"], 0)
        fewer = cpuforecast.forecast(rows, budget, 50)
        for a, b in zip(got["lines"], fewer["lines"]):
            self.assertAlmostEqual(a["observed_allowance_ms"] * 2, b["observed_allowance_ms"])
        self.assertEqual(budget, initial)
