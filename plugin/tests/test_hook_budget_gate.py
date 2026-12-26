"""T-4312. A skipped or failed async hook must never appear to be the fastest success."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import bench_hooks as bench
import speed_promises as sp


class GateEvidence(unittest.TestCase):
    def test_missing_stale_or_wrong_event_fails_even_after_zero_exit(self):
        with tempfile.TemporaryDirectory() as home:
            state = Path(home, "state")
            state.mkdir()
            def invoke(argv, root, env, **kwargs):
                if fresh:
                    with path.open("a") as stream:
                        stream.write(json.dumps(row) + "\n")
                return 7, subprocess.CompletedProcess(argv, 0)

            timer = bench.cpu_timer(home, {"FOREMAN_HOME": home})
            for name in bench.CPU_PATHS:
                with self.subTest(name=name), mock.patch.object(sp, "run_cpu", side_effect=invoke):
                    event, tool = name.split(":")
                    path = state / ("events.jsonl" if event == "PreToolUse" else "cpu.jsonl")
                    kind = "hook_ms" if event == "PreToolUse" else "hook_cpu"
                    row = dict(kind=kind, tool=tool, event=event, cpu=3.1)
                    path.write_text(json.dumps(row) + "\n")
                    fresh = False
                    with self.assertRaisesRegex(RuntimeError, name):
                        timer(name)
                    fresh = True
                    row["tool"] = "other"
                    with self.assertRaisesRegex(RuntimeError, name):
                        timer(name)
                    row["tool"] = tool
                    self.assertEqual(timer(name), 7)

    def test_quiet_session_does_not_disable_the_scratch_hook(self):
        with mock.patch.dict(os.environ, FOREMAN_QUIET="1", SAMPO_QUIET="1"), \
                mock.patch.object(subprocess, "run"), tempfile.TemporaryDirectory() as home:
            _, env = bench._scratch_project(home)
            self.assertNotIn("SAMPO_QUIET", env)
            self.assertNotIn("FOREMAN_QUIET", env)
            self.assertEqual(os.environ["SAMPO_QUIET"], "1")
