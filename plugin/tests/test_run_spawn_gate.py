"""Measured process regressions use the existing class-level train gate."""
from pathlib import Path
import shutil
import unittest
from unittest import mock

import run
import test_run_cpu


class SpawnGate(unittest.TestCase):
    RUNS_TEST_RUNNER = True

    def test_margin_split_and_historical_compatibility(self):
        hist = {"A": [[1, 1, 20], [1, 1], [1, 1, 19]], "B": [[1, 1, 100]]}
        self.assertFalse(run.cpu_over(hist, {"A": [1, 1, 40], "B": [1, 1, 170]}))
        self.assertFalse(run.cpu_over(hist, {"A": [1, 4, 92]}))
        self.assertFalse(run.cpu_over(hist, {"A": [1, 1]}))
        over, = run.cpu_over(hist, {"A": [1, 1, 41]})
        self.assertIn("41", over[3])
        self.assertIn("20", over[3])
        self.assertIn("spawns", over[3])

    def test_split_class_joins_only_complete_samples(self):
        results = [("A.a", 0), ("A.b", 0)]
        with mock.patch.object(run, "CPU", {"A.a": 1, "A.b": 2}), \
             mock.patch.object(run, "SPAWNS", {"A.a": {"git": 3}}):
            self.assertEqual(run.class_cpu(results, lambda _: "A"), {"A": [3, 2]})
            run.SPAWNS["A.b"] = {"fm": 4, "other": 7}
            self.assertEqual(run.class_cpu(results, lambda _: "A"), {"A": [3, 2, 14]})

    def test_real_runner_gates_and_train_reads_process_regression(self):
        from sampo import train
        fixture = test_run_cpu.EndToEnd()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        shutil.copy(Path(run.HERE, "spawncount.py"), fixture.tests)
        Path(fixture.tests, "test_fanout.py").write_text("""
import os, subprocess, unittest
class Fanout(unittest.TestCase):
    def test_spawns(self):
        for _ in range(int(os.environ['STARTS'])):
            subprocess.run(['true'], check=True)
""")
        def go(n):
            return fixture.go(0, "test_fanout", STARTS=str(n), SAMPO_NO_TEST_CACHE="1", SAMPO_CPU_BASE=fixture.base,
                              SAMPO_CPU_GATE="1", SAMPO_CPU_FLOOR_S="20")
        green = go(4)
        self.assertEqual(green.returncode, 0, green.stderr)
        last = run.load_cpu(fixture.base)["classes"]["test_fanout.Fanout"][-1]
        self.assertEqual(last[2], 4)
        red = go(25)
        self.assertEqual(red.returncode, 1, red.stderr)
        self.assertEqual(train._red(red.stderr), ["test_fanout.Fanout"])
        self.assertIn("25 spawns", red.stderr)
        self.assertIn("usual 4", red.stderr)
        self.assertIn("other=50", red.stderr)  # the whole run pays for both tries
        self.assertEqual(run.load_cpu(fixture.base)["classes"]["test_fanout.Fanout"], [last])
        self.assertEqual(go(23).returncode, 0)
