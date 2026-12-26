"""Fixed amounts of work including parent-child CPU and ten-to-one sampled displays."""
import json
from pathlib import Path
import tempfile
import time
import unittest

import helpers  # noqa: F401  Install plugin/lib when run.py starts this class alone.
from sampo import cpubudget, cpuforecast as fc


def seed(state, now):
    events = [dict(kind="tool", session_id="lead", ts=now-3600),
              dict(kind="subagent_start", session_id="lead", agent_id="a", ts=now-3600),
              dict(kind="hook_ms", event="PreToolUse", cpu=50, ts=now-1000),
              dict(kind="hook_ms", event="PreToolUse", fast=True, ts=now-950),
              dict(kind="subagent_stop", session_id="lead", agent_id="a", ts=now),
              dict(kind="tool", session_id="lead", ts=now)]
    cpu = [dict(kind="hook_cpu", event="PostToolUse", tool="Read", cpu=18),
           dict(kind="line_cpu", line="subagent-statusline", n=10, cpu=80),
           dict(kind="verb_cpu", verb="check", id="a", cpu=200, kids=12000),
           dict(kind="verb_cpu", verb="lane list", id="b", under="a", cpu=300, kids=700)]
    costs = [dict(kind="builder", cpu_s=10, classes=1, verb="a", t=now-1),
             dict(kind="gate", cpu_s=.5, classes=1, verb="b", t=now-1)]
    for name, data in [("events", events), ("cpu", [dict(t=now-1, **r) for r in cpu]), ("costs", costs)]:
        Path(state, name + ".jsonl").write_text("".join(json.dumps(x) + "\n" for x in data))


class Forecast(unittest.TestCase):
    def test_estimates_weights_clipping_nesting_and_budget(self):
        now = int(time.time())
        b = cpubudget.load()
        with tempfile.TemporaryDirectory() as d:
            seed(d, now)
            rows = fc.rows(d, hours=3, now=now)
        self.assertEqual(fc.agent_hours(rows), 2)
        got = fc.forecast(rows, b, 100)
        self.assertTrue(got["clipped"])
        self.assertEqual(got["hours"], 1)
        by = {r["line"]: r for r in got["lines"]}
        self.assertEqual(got["lines"][0]["line"], "test_run")
        self.assertEqual(by["test_run"]["per_agent_hour"], 1)
        self.assertEqual(by["test_run"]["cpu_ms"], 5250)
        self.assertEqual(by["verb"]["cpu_ms"], 1200)
        self.assertEqual(by["lane_verb"]["cpu_ms"], 500)
        self.assertEqual(by["statusline"]["per_agent_hour"], 5)
        self.assertEqual(by["post_tool_use"]["cpu_ms"], 18)
        self.assertEqual(by["pre_tool_use_native"]["cpu_ms"], b["estimates"]["pre_tool_use_native"])
        self.assertTrue(by["pre_tool_use_native"]["estimated"])
        self.assertFalse(by["pre_tool_use"]["estimated"])
        self.assertEqual(by["verb"]["allowance_ms"], cpubudget.allowance("verb", b))
        expected = (10500 + 1200 + 500 + 800 + 18 + 50 + 4) * 100 * 100 / (2 * 3600000 * b["cores_basis"])
        self.assertAlmostEqual(got["pct"], expected)
        self.assertAlmostEqual(sum(s["pct"] for s in got["surfaces"]), expected)
        self.assertAlmostEqual(fc.forecast(rows, b, 50)["pct"], expected/2)

    def test_spans_clipped_at_start_and_other_hooks_have_a_separate_line(self):
        now = int(time.time())
        with tempfile.TemporaryDirectory() as d:
            seed(d, now)
            with Path(d, "cpu.jsonl").open("a") as f:
                f.write(json.dumps(dict(kind="hook_cpu", event="SubagentStop", cpu=8, t=now)) + "\n")
            got = fc.forecast(fc.rows(d, hours=.5, now=now), cpubudget.load(), 100)
        self.assertEqual(got["agent_hours"], 1)
        self.assertEqual({r["line"]: r["cpu_ms"] for r in got["lines"]}["other_hooks"], 8)

    def test_a_single_timestamp_is_not_a_zero_cost_pass(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(fc.forecast(fc.rows(d), cpubudget.load(), 100)["pct"])

    def test_window_and_broken_rows_never_expose_payloads(self):
        with tempfile.TemporaryDirectory() as d:
            now = int(time.time())
            seed(d, now)
            with Path(d, "events.jsonl").open("a") as f:
                f.write('null\n{\n' + json.dumps(dict(kind="tool", ts=now, target="PRIVATE")) + '\n')
                f.write(json.dumps(dict(kind="hook_ms", cpu=1e12, ts=now-8000)) + '\n')
            got = fc.forecast(fc.rows(d, hours=2, now=now), cpubudget.load(), 100)
            self.assertNotIn("PRIVATE", str(got))
            self.assertLess(got["pct"], 2)
