"""Hold common hook CPU ratios against a bare interpreter on the same host."""
import os
import tempfile
import unittest

from helpers import PLUGIN
import bench_hooks as bench
import speed_promises as sp


class HookCpuBudgets(unittest.TestCase):
    def test_two_windows_only_remeasure_the_expensive_event(self):
        counts = []
        def timer(name):
            counts.append(name)
            return 500 if name == "PostToolUse:Read" else 10

        got = bench.cpu_check(timer, 3, factor=1)
        self.assertEqual({r["path"] for r in got}, {"PreToolUse:Bash", "PostToolUse:Read", "PostToolUse:Bash"})
        self.assertEqual(counts.count("PreToolUse:Bash"), 4)
        self.assertEqual(counts.count("PostToolUse:Read"), 4 + sp.SECOND_RUNS + 1)
        self.assertIn("PostToolUse:Read", sp.report(got))
        self.assertNotIn("PostToolUse:Bash", sp.report(got))
        self.assertEqual(next(r for r in got if not r["ok"])["window"], 2)
        for r in got:
            self.assertGreater(r["allowance_ms"], 0)
            self.assertIn("allowance", bench.cpu_line(r))

    def test_a_spike_in_one_window_does_not_fail(self):
        i = 0
        def timer(name):
            nonlocal i
            if name == "PostToolUse:Bash":
                i += 1
                if i <= 4:
                    return 1000
            return 10
        self.assertFalse(sp.report(bench.cpu_check(timer, 3, factor=1)))

    def test_an_unmeasured_allowance_still_prints_beside_the_ratio(self):  # T-5114: no measured rate gives None, not a crash
        row = {"path": "PreToolUse:Bash", "median_cpu_ms": 4.0, "ratio": 2.5, "max_ratio": 8.0, "allowance_ms": None}
        line = bench.cpu_line(row)
        self.assertIn("2.50x bare Python", line)
        self.assertIn("allowance unmeasured", line)

    def test_entry_points(self):
        # only Read takes the native fast path (3531d11364); the Bash bench asks the entry Claude Code runs for Bash: the guard
        self.assertEqual(bench.cpu_command("PreToolUse:Bash")[0], os.path.join(PLUGIN, "hooks", "guard"))
        self.assertEqual(bench.cpu_command("PostToolUse:Read"), [bench.HOOK, "PostToolUse"])


class Live(unittest.TestCase):
    def test_hook_medians_in_a_disposable_project(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            repo, env = sp.scratch_project(tmp)
            timer = bench.cpu_timer(repo, env)
            got = bench.cpu_check(timer, 5, factor=sp.runner_factor(os.environ))
        for row in got:
            print(bench.cpu_line(row))
        print(f"hook samples consumed {timer.spent / 1000:.3f} CPU seconds")
        self.assertEqual(sp.report(got), "", "a hook exceeded its CPU ratio in both windows")
