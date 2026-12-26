"""T-4312. Run the CLI and a one-class gate, then forecast only what they measured."""
import json
import os
import subprocess
import sys
from pathlib import Path
import shutil
import time

from helpers import ForemanTestCase, PLUGIN
from sampo import cpubudget, cpuforecast, proccpu


class MeasuredCharge(ForemanTestCase):
    RUNS_TEST_RUNNER = True

    def test_command_hook_and_class_costs_flow_into_one_projection(self):
        here = Path(self.repo, "plugin", "tests")
        here.mkdir(parents=True)
        for name in ("run.py", "runcover.py", "forkcli.py", "spawncount.py", "_run_sampo.py", "killguard.py"):
            shutil.copy(Path(PLUGIN, "tests", name), here)
        (here.parent / "lib").symlink_to(Path(PLUGIN, "lib"))
        (here / "test_tiny.py").write_text("""
import subprocess, unittest
class Tiny(unittest.TestCase):
    def test_one(self):
        subprocess.run(["git", "--version"], check=True)
""")
        state = Path(self.tmp, "measured")
        env = dict(FOREMAN_STATE=str(state), XDG_CACHE_HOME=str(Path(self.tmp, "cache")),
                   FOREMAN_SLOT="", SAMPO_SLOT="", FOREMAN_SLOTS="0", SAMPO_SLOTS="0",
                   FOREMAN_WORKERS="0", SAMPO_WORKERS="0", FOREMAN_NO_BACKGROUND="1")
        self.fm("init", env=env)
        payload = dict(tool_name="Grep", tool_input=dict(pattern="not a CPU label"))
        self.hook("PreToolUse", payload, env=env)
        self.hook("PostToolUse", payload, env=env)
        launch = dict(os.environ, **env)
        for key in ("SAMPO_STATE", "SAMPO_HOME", "SAMPO_VERB_ID", "FOREMAN_VERB_ID"):
            launch.pop(key, None)
        subprocess.run([sys.executable, here / "run.py", "-j", "1", "test_tiny"], cwd=self.repo, env=launch,
                       capture_output=True, check=True, timeout=90)
        costs, = proccpu.read(state / "costs.jsonl")
        self.assertEqual(costs["classes"], 1)
        self.assertEqual(costs["spawns"]["git"], 1)
        self.assertGreater(costs["cpu_s"], 0)
        samples = list(proccpu.rows(state))
        self.assertIsNone(costs["verb"])
        command, = [r for r in samples if r["kind"] == "verb_cpu"]
        self.assertEqual(command["verb"], "init")
        self.assertGreater(command["cpu"], 0)
        async_row, = [r for r in samples if r["kind"] == "hook_cpu"]
        self.assertGreater(async_row["cpu"], 0)
        now = int(time.time()) + 1
        # Bracket the measured rows with a known duration. Never wait for a wall clock tick.
        with (state / "events.jsonl").open("a") as stream:
            for t in (now-3600, now):
                stream.write(json.dumps(dict(kind="tool", session_id="lead", ts=t)) + "\n")
        observed = cpuforecast.rows(state, now=now)
        projection = cpuforecast.forecast(observed, cpubudget.load(), 100)
        by = {r["line"]: r for r in projection["lines"]}
        self.assertGreater(by["pre_tool_use"]["cpu_ms"], 0)
        self.assertAlmostEqual(by["post_tool_use"]["cpu_ms"], async_row["cpu"])
        self.assertAlmostEqual(by["test_run"]["cpu_ms"], costs["cpu_s"] * 1000)
        self.assertAlmostEqual(by["verb"]["cpu_ms"], command["cpu"] + command["kids"])
        self.assertFalse(any(r["estimated"] for r in projection["lines"]))
        self.assertNotIn("not a CPU label", str(projection))
