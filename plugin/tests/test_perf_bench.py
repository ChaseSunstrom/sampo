"""T-3252: perf_bench.py records what a CLI call costs and how test runs share the machine, as one JSON line."""
import json
import os
import subprocess
import sys
import unittest

from helpers import ForemanTestCase

HERE = os.path.dirname(os.path.abspath(__file__))


class LaneHookBench(ForemanTestCase):
    """T-6181: a builder lane gets hook latency from one sanctioned form. The guard refuses plugin/tests/bench_hooks.py
    from a lane (the script sets FOREMAN_HOME), so `sampo bench hooks` is the admitted way to measure it."""

    def test_concern_hold_probe_measures_an_isolated_book_and_ledger(self):
        from unittest import mock
        legacy = os.path.join(self.tmp, "legacy-output")
        with mock.patch.dict(os.environ, {"HOLD_BENCH": legacy}):
            rows = self.fm_json("bench", "hooks", "--json", "--hook", "Stop:concern-hold", "--runs", "3")
        self.assertEqual(set(rows), {"quiet", "fresh", "backlog"})
        for name, row in rows.items():
            self.assertEqual(row["runs"], 3)
            self.assertGreater(row["p50"], 0)
            self.assertGreaterEqual(row["p95"], row["p50"])
            self.assertEqual(row["held"], 0 if name == "quiet" else 3)
            self.assertEqual(row["ledger_rows"], 50000)
            self.assertGreaterEqual(row["book_rows"], 5000)
            self.assertLess(row["bytes_per_call"], 64 * 1024)
            self.assertTrue(row["ok"], row)
        self.assertGreater(rows["fresh"]["bytes_per_call"], rows["quiet"]["bytes_per_call"])
        self.assertGreater(rows["backlog"]["bytes_per_call"], rows["fresh"]["bytes_per_call"])
        self.assertFalse(os.path.exists(legacy))

    def test_concern_probe_is_bounded_and_does_not_resolve_or_publish_to_a_real_project(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import bench, cli, concerns, core, hooks
        args = SimpleNamespace(hook="Stop:concern-hold", runs=1, json=False)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(cli, "resolve", side_effect=AssertionError), \
                mock.patch.object(core, "log_event", side_effect=AssertionError), \
                mock.patch.object(hooks, "_event", side_effect=AssertionError):
            bench.hooks_bench(args)
            for args.runs in (0, 1001):
                with self.assertRaises(cli.UsageError):
                    bench.hooks_bench(args)
        self.assertIn("bytes/call", out.getvalue())
        self.assertIn("p95 ms", out.getvalue())
        self.assertIsNone(concerns._read_sizes.get())

    def test_the_bench_verb_names_p50_and_p95_for_each_hook(self):
        got = self.fm("bench", "hooks", "--json", "--hook", "PreToolUse:Bash", "--runs", "3", timeout=300)
        rows = json.loads(got.stdout)
        self.assertTrue(rows, got.stdout)
        for name, row in rows.items():
            with self.subTest(hook=name):
                self.assertIsInstance(row.get("p50"), (int, float))
                self.assertIsInstance(row.get("p95"), (int, float))
                self.assertGreaterEqual(row["p95"], row["p50"])

    def test_the_guard_admits_the_sanctioned_form_and_still_refuses_a_real_foreman_home(self):
        import fmguard as g
        self.assertEqual(g.state_env_run("sampo bench hooks --json --runs 3", self.repo), [])
        self.assertEqual(g.state_env_run("FOREMAN_HOME=$HOME/.claude/foreman python3 plugin/tests/bench_hooks.py --runs 3",
                                         self.repo), ["FOREMAN_HOME"])

    def test_stages_aggregate_existing_timings_without_showing_commands_or_paths(self):  # T-13034
        from sampo import core as c
        os.makedirs(c.state_dir(), exist_ok=True)
        bash = dict(kind="hook_ms", event="PreToolUse", tool="Bash", target="private command")
        with open(os.path.join(c.state_dir(), "events.jsonl"), "w") as f:
            for row in (dict(bash, phases={"parse": 2, "note.fix": 8, "/private/path": 3}),
                        dict(bash, phases={"parse": 6, "note.fix": "bad", "asks": True}),
                        dict(bash, tool="Read", phases={"parse": 90}), dict(bash, phases=[]),
                        dict(bash, kind="tool", phases={"parse": 99}), None):
                f.write(json.dumps(row) + "\n")
        args = ("bench", "hooks", "--stages", "--hook", "PreToolUse:Bash")
        got = self.fm(*args, "--json").stdout
        self.assertNotIn("private", got)
        rows = json.loads(got)
        self.assertEqual(rows["PreToolUse"]["parse"], {"calls": 2, "p50": 4, "p95": 6})
        self.assertEqual(rows["PreToolUse"]["note.fix"]["calls"], 1)
        self.assertNotIn("asks", rows["PreToolUse"])
        self.assertIn("note.fix", self.fm(*args).stdout)
        self.assertIn("No recorded", self.fm("bench", "hooks", "--stages", "--hook", "Stop").stdout)


class Bench(ForemanTestCase):
    def test_a_quick_bench_writes_one_row_with_every_number(self):
        out = os.path.join(self.tmp, "bench.jsonl")
        got = subprocess.run([sys.executable, os.path.join(HERE, "perf_bench.py"), "--runners", "2", "--calls", "1",
                              "--modules", "test_guard_debris", "--note", "quick", "--out", out],
                             capture_output=True, text=True, timeout=600)
        self.assertEqual(got.returncode, 0, got.stdout[-2000:] + got.stderr[-2000:])
        with open(out, encoding="utf-8") as f:
            rows = [json.loads(line) for line in f]
        self.assertEqual(len(rows), 1)
        row = rows[0]
        for key in ("at", "cpus", "load_start", "alone_s", "together_s", "load_peak", "runners", "green"):
            self.assertIn(key, row)
        self.assertEqual((row["runners"], row["note"], row["green"]), (2, "quick", True))
        self.assertIn("python", row["cli_ms"])
        self.assertIn("task show", row["cli_ms"])
        self.assertGreater(row["cli_ms"]["task show"], 0)

    def test_the_browser_abab_records_both_arms_per_run_and_a_verdict(self):
        # T-3296: a browser per page against one shared browser, ABAB, N runs per arm, a 10% bar
        from helpers import headless_chrome
        if not headless_chrome():
            self.skipTest("no headless Chromium")
        out = os.path.join(self.tmp, "bench.jsonl")
        got = subprocess.run([sys.executable, os.path.join(HERE, "perf_bench.py"), "--abab", "browser", "--pages", "2",
                              "--reps", "2", "--note", "quick", "--out", out],
                             capture_output=True, text=True, timeout=600)
        self.assertEqual(got.returncode, 0, got.stdout[-2000:] + got.stderr[-2000:])
        with open(out, encoding="utf-8") as f:
            row = json.loads(f.readline())
        self.assertEqual([len(row["a_cpu_s"]), len(row["b_cpu_s"])], [2, 2])
        self.assertEqual(row["order"], "ABAB")
        self.assertEqual(row["bar_pct"], 10)
        self.assertIn(row["verdict"], ("won", "lost", "noise"))
        self.assertTrue(all(x > 0 for x in row["a_cpu_s"] + row["b_cpu_s"]))


if __name__ == "__main__":
    unittest.main()
