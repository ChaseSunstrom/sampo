"""T-4312. Check operating costs against whole-call native decisions at the observed traffic rate."""
import json
from pathlib import Path
import unittest

from helpers import PLUGIN
from sampo import cpubudget, cpuforecast


class RustRecord(unittest.TestCase):
    def test_hot_lines_at_observed_rates_have_one_decision_with_comparable_numbers(self):
        doc = json.loads(Path(PLUGIN, "native", "DECISIONS.json").read_text())
        decisions = [row for row in doc["decisions"] if row.get("forecast_line")]
        keyed = {r["forecast_line"]: r for r in decisions}
        self.assertEqual(len(keyed), len(decisions))
        # One 10-call UI sample in 75 seconds models 480 calls/hour. The short synthetic
        # burst keeps all three hook paths above their allowance together.
        samples = [dict(kind="tool", sid="lead", at=t) for t in (0, 75)]
        samples.append(dict(kind="line_cpu", n=10, cpu=36))
        for _ in range(32):
            samples.extend([dict(kind="hook_ms", event="PreToolUse", fast=True, cpu=4.56),
                            dict(kind="hook_ms", event="PreToolUse", cpu=38.521),
                            dict(kind="hook_cpu", event="PostToolUse", cpu=29.816)])
        budget = cpubudget.load()
        prediction = cpuforecast.forecast(dict(start=0, end=75, data=samples, clipped=False), budget, 100)
        over = {r["line"] for r in prediction["lines"] if r["cpu_ms"] > r["observed_allowance_ms"]}
        self.assertEqual(over, {"pre_tool_use", "pre_tool_use_native", "post_tool_use", "statusline"})
        self.assertFalse(over - keyed.keys(), f"Missing decision for {sorted(over - keyed.keys())}")
        for name in over:
            with self.subTest(line=name):
                row = keyed[name]
                self.assertIn(name, budget["rates"])
                self.assertEqual(row["unit"], "cpu", "a compile step does not time a call")
                self.assertGreater(row["python_ms"], 0)
                self.assertGreater(row["native_ms"], 0)
                self.assertIn(row["decision"], ("keep", "port", "rejected"))
                self.assertIn(row["basis"], ("estimate", "measured"))
                if row["decision"] != "port":
                    self.assertEqual(row["basis"], "measured")
                self.assertTrue(row["source"].strip())
