"""Cross-check projected overages against the measured or explicitly estimated native options."""
import json
from pathlib import Path
import unittest

from helpers import PLUGIN
from sampo import cpubudget, cpuforecast


def unmatched(projection, decisions):
    covered = {row.get("forecast_line") for row in decisions}
    return {r["line"] for r in projection["lines"]
            if r["allowance_ms"] is not None and r["cpu_ms"] > r["allowance_ms"]} - covered


class RustCandidates(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(Path(PLUGIN, "native", "DECISIONS.json").read_text())["decisions"]

    def test_every_overage_in_a_hook_burst_has_a_decision(self):
        records = [dict(at=at, kind="tool", sid="lead") for at in (0, 3600)]
        records += [dict(kind="hook_ms", event="PreToolUse", cpu=150),
                    dict(kind="hook_cpu", event="PostToolUse", cpu=155),
                    dict(kind="hook_ms", event="PreToolUse", fast=True, cpu=120),
                    dict(kind="verb_cpu", cpu=3)]
        projection = cpuforecast.forecast(dict(start=0, end=3600, clipped=False, data=records), cpubudget.load(), 100)
        self.assertEqual(unmatched(projection, []), {"pre_tool_use", "post_tool_use", "pre_tool_use_native"})
        self.assertFalse(unmatched(projection, self.rows))
        self.assertEqual(unmatched(projection, [r for r in self.rows if r.get("forecast_line") != "post_tool_use"]),
                         {"post_tool_use"})

    def test_compare_whole_calls_and_keep_estimates_distinct(self):
        by = {r.get("forecast_line"): r for r in self.rows}
        for name in ("pre_tool_use", "post_tool_use", "pre_tool_use_native"):
            row = by[name]
            self.assertGreater(row["python_ms"], 0)
            self.assertGreater(row["native_ms"], 0)
            self.assertEqual(row["unit"], "cpu")
        self.assertEqual(by["pre_tool_use"]["task"], "T-3915")
        self.assertEqual(by["pre_tool_use"]["basis"], "estimate")
        for tool in ("Read", "Grep", "Glob"):
            self.assertIn(tool, by["post_tool_use"]["hot_path"])
        self.assertEqual(by["post_tool_use"]["basis"], "estimate")
        launcher = by["pre_tool_use_native"]
        self.assertEqual(launcher["basis"], "measured")
        self.assertIn("launcher", launcher["hot_path"])
        self.assertGreater(launcher["native_ms"], launcher["direct_ms"])
