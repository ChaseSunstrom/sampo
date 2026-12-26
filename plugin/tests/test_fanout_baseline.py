"""T-4312. Exercise process budgets against the setup used in every measured hook window."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import bench_hooks


class BenchSetup(unittest.TestCase):
    def test_real_setup_is_one_cli_child_after_git_and_still_builds_a_full_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(subprocess, "run", wraps=subprocess.run) as launch:
                repo, env = bench_hooks._scratch_project(tmp)
            self.assertEqual(launch.call_count, 3, "git init, git commit and one isolated fixture process")
            seed = launch.call_args
            self.assertIn("-I", seed.args[0])
            self.assertEqual(seed.kwargs["cwd"], repo)
            self.assertEqual(env["FOREMAN_NO_BACKGROUND"], "1")
            files = list(Path(env["FOREMAN_HOME"]).glob("state/projects/*/tasks/*.md"))
            self.assertEqual(len(files), 21)
            first, = [path for path in files if path.name.startswith("T-0001-")]
            self.assertIn("Benchmark task", first.read_text())
            self.assertIn("reproduce", first.read_text())
            self.assertIn("works", first.read_text())
            self.assertTrue(Path(repo, "src", "build.sh").is_file())


class CostRetry(unittest.TestCase):
    RUNS_TEST_RUNNER = True

    def test_together_the_attempt_must_clear_both_margins(self):
        import shutil
        import run
        import test_run_cpu
        from sampo import train
        scratch = test_run_cpu.EndToEnd()
        self.addCleanup(scratch.doCleanups)
        scratch.setUp()
        shutil.copy(Path(run.HERE, "spawncount.py"), scratch.tests)
        Path(scratch.tests, "test_cost.py").write_text("""
import os, subprocess, time, unittest
from pathlib import Path

class Budget(unittest.TestCase):
    def test_cost(self):
        marker = Path(os.environ['BURN_DIR'], 'started')
        if marker.exists():
            if os.environ.get('COSTLY_RETRY'):
                end = time.process_time() + .45
                while time.process_time() < end:
                    pass
        else:
            marker.touch()
            for _ in range(25):
                subprocess.run(['true'], check=True)
""")
        cid = "test_cost.Budget"
        baseline = [test_run_cpu.STARTUP_CPU, 1, 3]
        run.record_cpu(scratch.base, {cid: baseline})
        opts = dict(SAMPO_NO_TEST_CACHE="1", SAMPO_CPU_GATE="1", SAMPO_CPU_BASE=scratch.base, SAMPO_CPU_FLOOR_S=".2")
        # A cold start by itself took .26 in the full suite. Only the extra
        # processes or the deliberate .45 burn should make this fixture fail.
        history = run.load_cpu(scratch.base)["classes"]
        with mock.patch.dict("os.environ", {"SAMPO_CPU_FLOOR_S": opts["SAMPO_CPU_FLOOR_S"]}):
            self.assertFalse(run.cpu_over(history, {cid: [.26, 1, 0]}))
            for sample in ([.26, 1, 25], [.45, 1, 0]):
                self.assertEqual([c for c, *_ in run.cpu_over(history, {cid: sample})], [cid])
        bad = scratch.go(0, "-j", "1", "test_cost", COSTLY_RETRY="yes", **opts)
        self.assertEqual(bad.returncode, 1, bad.stderr)
        self.assertEqual(train._red(bad.stderr), [cid])
        self.assertEqual(run.load_cpu(scratch.base)["classes"][cid], [baseline])
        Path(scratch.burn, "started").unlink()
        ok = scratch.go(0, "-j", "1", "test_cost", COSTLY_RETRY="", **opts)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("other=25", ok.stderr, "the first attempt's cost is still counted")
        self.assertEqual(run.load_cpu(scratch.base)["classes"][cid][-1][2], 0)
