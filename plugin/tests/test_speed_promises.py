"""T-3272 (Moon C-001150): the speed promises table and its check. Time is child CPU time, a ratio to a same-run bare python
(a busy box moves CPU time little, wall time a lot). The first round is warmup; a row over its promise is re-measured
in a second, longer window and fails only if that breaks too. The live tests share one scratch project and enforce the
verbs' ratios and the hook budgets (bench_hooks' own budgets, read live)."""
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import bench_hooks  # noqa: E402
import speed_promises as sp  # noqa: E402


def fixed(ms):
    """A timer whose call to each key costs ms[key] milliseconds of CPU (the bare key is speed_promises.BARE)."""
    return lambda key: ms[key]


def sequence(ms):
    """A timer whose calls to each key cost the listed milliseconds in turn (the last one repeats)."""
    seen = {}

    def timer(key):
        i = seen.get(key, 0)
        seen[key] = i + 1
        return ms[key][min(i, len(ms[key]) - 1)]
    return timer


def counted(timer):
    """The same timer, plus how many calls each key got."""
    calls = {}

    def t(key):
        calls[key] = calls.get(key, 0) + 1
        return timer(key)
    return t, calls


PROMISES = {"fast verb": {"argv": ["fast"], "max_ratio": 5}, "slow verb": {"argv": ["slow"], "max_ratio": 5}}


class Check(unittest.TestCase):
    def test_a_fast_path_passes_and_a_slow_one_is_flagged_with_its_numbers(self):
        rows = sp.check(PROMISES, runs=3, timer=fixed({sp.BARE: 20, "fast verb": 60, "slow verb": 300}))
        by = {r["path"]: r for r in rows}
        self.assertTrue(by["fast verb"]["ok"])
        self.assertFalse(by["slow verb"]["ok"])
        self.assertAlmostEqual(by["slow verb"]["ratio"], 15.0)
        report = sp.report(rows)
        self.assertIn("slow verb", report)
        self.assertNotIn("fast verb", report, "only the path over its promise is reported")
        for want in ("15.0x", "promise 5x", "300 ms", "20 ms"):
            self.assertIn(want, report)

    def test_a_busy_machine_scales_python_and_the_verbs_alike_and_changes_no_verdict(self):
        quiet = {sp.BARE: 20, "fast verb": 60, "slow verb": 300}
        busy = {k: v * 4 for k, v in quiet.items()}
        q = sp.check(PROMISES, runs=3, timer=fixed(quiet))
        b = sp.check(PROMISES, runs=3, timer=fixed(busy))
        self.assertEqual([r["ok"] for r in q], [r["ok"] for r in b])
        self.assertEqual([round(r["ratio"], 6) for r in q], [round(r["ratio"], 6) for r in b])

    def test_the_median_of_the_calls_decides_not_one_outlier(self):
        # each list starts with the warmup call (the first round, discarded), then the three measured calls
        timer = sequence({sp.BARE: [20], "fast verb": [9000, 5000, 60, 60], "slow verb": [9000, 300, 300, 9000]})
        rows = {r["path"]: r for r in sp.check(PROMISES, runs=3, timer=timer)}
        self.assertTrue(rows["fast verb"]["ok"], "one 5 s call is noise; the median is 60 ms")
        self.assertFalse(rows["slow verb"]["ok"], "the median 300 ms is over 5x of 20 ms")
        self.assertEqual(rows["slow verb"]["median_cpu_ms"], 300)

    def test_the_bare_python_median_is_taken_in_the_same_run(self):
        timer = sequence({sp.BARE: [99, 10, 10, 40], "fast verb": [30], "slow verb": [30]})
        rows = sp.check(PROMISES, runs=3, timer=timer)
        self.assertEqual(rows[0]["bare_cpu_ms"], 10, "the median of this run's bare calls, not a constant")
        self.assertEqual({r["bare_cpu_ms"] for r in rows}, {10})

    def test_the_first_round_is_warmup_and_is_discarded(self):
        timer = sequence({sp.BARE: [1000, 20], "fast verb": [9000, 60], "slow verb": [9000, 60]})
        rows = {r["path"]: r for r in sp.check(PROMISES, runs=1, timer=timer)}
        self.assertEqual(rows["fast verb"]["median_cpu_ms"], 60, "the 9 s warmup call is not a sample")
        self.assertEqual(rows["fast verb"]["bare_cpu_ms"], 20)

    def test_a_zero_bare_baseline_cannot_pass_a_verb(self):
        rows = sp.check(PROMISES, runs=2, timer=fixed({sp.BARE: 0, "fast verb": 1, "slow verb": 1}))
        self.assertFalse(any(r["ok"] for r in rows))


class Settle(unittest.TestCase):
    @staticmethod
    def measure(timer):
        return lambda names, runs: sp.check({n: PROMISES[n] for n in names}, runs=runs, timer=timer)

    def test_a_row_that_breaks_in_one_window_passes_on_the_second(self):
        # window 1 (runs 3 + warmup = 4 calls) has the slow verb at 300 ms; window 2 (runs 9 + warmup = 10) at 20 ms
        timer = sequence({sp.BARE: [20] * 14, "fast verb": [60] * 14, "slow verb": [300] * 4 + [20] * 10})
        rows = {r["path"]: r for r in sp.settle(sp.check(PROMISES, runs=3, timer=timer), self.measure(timer))}
        self.assertTrue(rows["slow verb"]["ok"])
        self.assertEqual(rows["slow verb"]["window"], 2)
        self.assertEqual(rows["fast verb"]["window"], 1)

    def test_a_row_over_in_both_windows_fails_and_is_reported(self):
        timer = sequence({sp.BARE: [20] * 14, "fast verb": [60] * 14, "slow verb": [300] * 14})
        rows = {r["path"]: r for r in sp.settle(sp.check(PROMISES, runs=3, timer=timer), self.measure(timer))}
        self.assertFalse(rows["slow verb"]["ok"])
        self.assertEqual(rows["slow verb"]["window"], 2)
        self.assertIn("slow verb", sp.report(list(rows.values())))

    def test_the_second_window_measures_only_the_failing_rows(self):
        timer, calls = counted(sequence({sp.BARE: [20] * 14, "fast verb": [60] * 14, "slow verb": [300] * 4 + [20] * 10}))
        sp.settle(sp.check(PROMISES, runs=3, timer=timer), self.measure(timer))
        self.assertEqual(calls["fast verb"], 4, "window 1 only: warmup + 3")
        self.assertEqual(calls["slow verb"], 4 + 10, "window 1, then window 2 at 9 runs")
        self.assertEqual(calls[sp.BARE], 4 + 10, "bare is timed in each window, so the same run's baseline")

    def test_a_clean_first_window_is_not_measured_again(self):
        timer, calls = counted(fixed({sp.BARE: 20, "fast verb": 60, "slow verb": 60}))
        rows = sp.settle(sp.check(PROMISES, runs=3, timer=timer), self.measure(timer))
        self.assertTrue(all(r["ok"] and r["window"] == 1 for r in rows))
        self.assertEqual(calls[sp.BARE], 4)


class Table(unittest.TestCase):
    def test_the_table_names_the_hot_paths_with_a_max_ratio(self):
        # T-5028: the hot read verbs (status, task list, queue) are promised too
        self.assertEqual(set(sp.PROMISES), {"sampo next", "sampo task show", "sampo state", "sampo which",
                                            "sampo status", "sampo task list", "sampo queue",
                                            # T-5110: the rest of the budget's hot verbs
                                            "sampo task set", "sampo task evidence", "sampo lane list",
                                            "sampo lease take", "sampo outline", "sampo sym"})
        self.assertEqual(sp.PROMISES["sampo status"]["argv"], ["status"])
        self.assertEqual(sp.PROMISES["sampo task list"]["argv"], ["task", "list"])
        self.assertEqual(sp.PROMISES["sampo queue"]["argv"], ["queue"])
        for name, p in sp.PROMISES.items():
            self.assertIsInstance(p["max_ratio"], (int, float), name)
            self.assertGreater(p["max_ratio"], 1, name)
            self.assertTrue(p["argv"], name)

    def test_the_hook_budgets_are_read_from_bench_hooks_not_copied(self):
        with mock.patch.dict(bench_hooks.BUDGET_MS, {"default": 777, "MessageDisplay": 555}):
            got = sp.hook_budgets()
        self.assertEqual(got, {"hook default": 777, "hook MessageDisplay": 555})

    def test_the_scratch_env_drops_the_developers_session_and_points_home_at_the_scratch(self):
        inherited = {"FOREMAN_PROJECT": "/home/dev/app", "FOREMAN_STATE": "/home/dev/state", "FOREMAN_SESSION_ID": "s",
                     "CLAUDE_CODE_SESSION_ID": "c", "FOREMAN_HOME": "/tmp/h", "PATH": "/usr/bin"}
        env = sp.scratch_env(inherited, "/tmp/scratch")
        for k in ("FOREMAN_PROJECT", "FOREMAN_STATE", "FOREMAN_SESSION_ID", "CLAUDE_CODE_SESSION_ID"):
            self.assertNotIn(k, env)
        self.assertEqual(env["FOREMAN_NO_BACKGROUND"], "1")
        self.assertEqual(env["HOME"], "/tmp/scratch")
        self.assertEqual(env["FOREMAN_HOME"], "/tmp/h", "the scratch's own FOREMAN_HOME is kept")
        self.assertEqual(env["PATH"], "/usr/bin")

    def test_a_hook_row_reads_its_budget_from_bench_hooks_run_bench(self):
        got = {"Stop": {"p50": 20, "p95": 40, "cpu_p95": 30, "budget": 150, "load": 0.2, "ok": True, "exit_codes": [0]},
               "MessageDisplay": {"p50": 20, "p95": 300, "cpu_p95": 200, "budget": 100, "load": 0.2, "ok": False,
                                  "exit_codes": [0]}}
        with mock.patch.object(bench_hooks, "run_bench", return_value=got) as run:
            rows = {r["path"]: r for r in sp.hook_check(5)}
        self.assertTrue(rows["hook default"]["ok"])
        self.assertFalse(rows["hook MessageDisplay"]["ok"])
        self.assertEqual(rows["hook MessageDisplay"]["budget_ms"], 100)
        self.assertIn("hook MessageDisplay: p95 300 ms over its 100 ms budget", sp.report(list(rows.values())))
        self.assertEqual(run.call_args.args[0], 5)

    def test_a_hook_row_under_cpu_pressure_is_judged_as_the_bench_judges_it(self):
        # T-4056: main's CI went red twice on 'hook default: p95 182 ms over its 150 ms budget' and passed on a rerun:
        # run_bench judged the contended runner by CPU time (T-4029), hook_check rejudged it by wall time
        got = {"Stop": {"p50": 120, "p95": 182, "cpu_p95": 90, "cpu_p50": 80, "budget": 150, "load": 0.8,
                        "pressure": 35.0, "ok": True, "exit_codes": [0]},
               "MessageDisplay": {"p50": 20, "p95": 40, "cpu_p95": 30, "budget": 100, "load": 0.8, "pressure": 35.0,
                                  "ok": True, "exit_codes": [0]}}
        with mock.patch.object(bench_hooks, "run_bench", return_value=got):
            rows = {r["path"]: r for r in sp.hook_check(5)}
        self.assertTrue(rows["hook default"]["ok"], rows["hook default"])
        got["Stop"].update(cpu_p50=170, cpu_p95=190)
        with mock.patch.object(bench_hooks, "run_bench", return_value=got):
            self.assertFalse(sp.hook_check(5)[0]["ok"], "a regression in CPU time still fails")


def hook_run(default_p95, message_p95=40):
    """One bench_hooks.run_bench result for both hook fixtures; wall and CPU read the same, so either judgement agrees."""
    return {"Stop": {"p50": default_p95, "p95": default_p95, "cpu_p95": default_p95, "cpu_p50": default_p95, "budget": 150,
                     "load": 0.1, "ok": True, "exit_codes": [0]},
            "MessageDisplay": {"p50": message_p95, "p95": message_p95, "cpu_p95": message_p95, "cpu_p50": message_p95,
                               "budget": 100, "load": 0.1, "ok": True, "exit_codes": [0]}}


class SharedRunner(unittest.TestCase):
    # T-4137: a hosted CI runner is a shared box. Its hook budgets scale by a measured runner factor (bounded to [1, 3]) and
    # a miss is retried once; off CI the factor is 1 and the budget stays the promise.
    def test_the_runner_factor_is_one_off_ci_and_is_never_measured_there(self):
        calib = mock.Mock(side_effect=AssertionError("measured off CI"))
        self.assertEqual(sp.runner_factor({"PATH": "/usr/bin"}, calib=calib), 1.0)
        self.assertEqual(sp.runner_factor({"GITHUB_ACTIONS": ""}, calib=calib), 1.0, "an empty switch is not set")
        calib.assert_not_called()

    def test_the_runner_factor_follows_the_measured_loop_and_is_bounded_on_ci(self):
        ci = {"GITHUB_ACTIONS": "true"}
        self.assertEqual(sp.runner_factor(ci, calib=lambda: sp.CALIB_REF_MS * 2), 2.0)
        self.assertEqual(sp.runner_factor(ci, calib=lambda: sp.CALIB_REF_MS * 0.1), sp.RUNNER_MIN, "never under 1")
        self.assertEqual(sp.runner_factor(ci, calib=lambda: sp.CALIB_REF_MS * 10), sp.RUNNER_MAX, "never over 3")

    def test_a_runner_miss_passes_on_the_retry_within_the_scaled_budget(self):
        # the default hook budget is 150 ms: at factor 2 it is 300 ms, so 310 misses and the retry's 290 passes
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}), \
                mock.patch.object(sp, "calibrate_ms", return_value=sp.CALIB_REF_MS * 2), \
                mock.patch.object(bench_hooks, "run_bench", side_effect=[hook_run(310), hook_run(290)]) as bench:
            Live("test_the_hook_budgets_hold_in_the_live_bench").test_the_hook_budgets_hold_in_the_live_bench()
        self.assertEqual(bench.call_count, 2, "one retry, no more")

    def test_a_real_regression_on_a_runner_still_fails_after_the_retry(self):
        # 4x the 150 ms budget is 600 ms, past the largest factor's 450 ms budget: both windows read it, so it fails
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}), \
                mock.patch.object(sp, "calibrate_ms", return_value=sp.CALIB_REF_MS * 100), \
                mock.patch.object(bench_hooks, "run_bench", side_effect=[hook_run(600), hook_run(600)]) as bench:
            with self.assertRaises(AssertionError) as caught:
                Live("test_the_hook_budgets_hold_in_the_live_bench").test_the_hook_budgets_hold_in_the_live_bench()
        self.assertIn("hook default: p95 600 ms over its 450 ms budget (runner factor 3", str(caught.exception))
        self.assertEqual(bench.call_count, 2)

    def test_a_hook_over_its_budget_still_fails_the_live_bench_off_the_runner(self):
        # off CI the factor is 1: a 4x hook regression on a developer's box fails in both windows
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": ""}), \
                mock.patch.object(bench_hooks, "run_bench", side_effect=[hook_run(600), hook_run(600)]):
            with self.assertRaises(AssertionError) as caught:
                Live("test_the_hook_budgets_hold_in_the_live_bench").test_the_hook_budgets_hold_in_the_live_bench()
        self.assertIn("hook default: p95 600 ms over its 150 ms budget", str(caught.exception))


class Cpu(unittest.TestCase):
    def test_a_sleeping_child_costs_no_cpu_and_a_busy_one_does(self):
        # T-3272: the promises are on CPU time, so waiting on a busy box does not count against a verb
        slept, p = sp.run_cpu([sys.executable, "-c", "import time; time.sleep(0.5)"], os.getcwd(), os.environ)
        self.assertEqual(p.returncode, 0)
        self.assertLess(slept, 150, "0.5 s asleep is a few ms of CPU")
        burned, p = sp.run_cpu([sys.executable, "-c", "sum(range(30000000))"], os.getcwd(), os.environ)
        self.assertEqual(p.returncode, 0)
        self.assertGreater(burned, 150)


class Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.repo, cls.env = sp.scratch_project(cls._tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_the_real_verbs_keep_their_promises_in_a_scratch_project(self):
        timer = sp.live_timer(self.repo, self.env, sp.PROMISES)
        rows = sp.settle(sp.check(sp.PROMISES, runs=5, timer=timer), lambda names, runs: sp.check(
            {n: sp.PROMISES[n] for n in names}, runs=runs, timer=timer))
        self.assertEqual(sp.report(rows), "", "a verb is over its promise in two windows")
        self.assertEqual({r["path"] for r in rows}, set(sp.PROMISES))

    def test_the_hook_budgets_hold_in_the_live_bench(self):
        factor = sp.runner_factor(os.environ)  # T-4137: 1 off CI; on a hosted runner the budgets scale by the measured factor
        rows = sp.settle(sp.hook_check(5, factor=factor), lambda labels, runs: sp.hook_check(runs, labels, factor=factor))
        self.assertEqual(sp.report(rows), "", "a hook is over its budget in two windows")
        self.assertEqual({r["path"] for r in rows}, set(sp.HOOK_PROMISES))

    def test_a_verb_that_fails_fast_is_an_error_not_a_fast_pass(self):
        timer = sp.live_timer(self.repo, self.env, {"no such verb": {"argv": ["no-such-verb-xyz"], "max_ratio": 10}})
        with self.assertRaises(RuntimeError):
            timer("no such verb")


class LiveRetryMoreRuns(unittest.TestCase):
    """T-4101: one 5-run p95 decides nothing. An over-budget hook is measured again with more runs (SECOND_RUNS), and
    only a row over in both windows fails. The first window's own 5 runs never decide alone."""

    def test_an_over_budget_hook_is_measured_again_with_more_runs_and_passes_there(self):
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": ""}), \
                mock.patch.object(bench_hooks, "run_bench", side_effect=[hook_run(184), hook_run(140)]) as bench:
            Live("test_the_hook_budgets_hold_in_the_live_bench").test_the_hook_budgets_hold_in_the_live_bench()
        self.assertEqual([c.args[0] for c in bench.call_args_list], [5, sp.SECOND_RUNS],
                         "the second window runs more times than the first")
        self.assertGreater(sp.SECOND_RUNS, 5)

    def test_a_hook_over_in_both_windows_still_fails_with_both_numbers(self):
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": ""}), \
                mock.patch.object(bench_hooks, "run_bench", side_effect=[hook_run(184), hook_run(170)]):
            with self.assertRaises(AssertionError) as caught:
                Live("test_the_hook_budgets_hold_in_the_live_bench").test_the_hook_budgets_hold_in_the_live_bench()
        self.assertIn("184 ms, then 170 ms", str(caught.exception))


class RunnerFactorPatched(unittest.TestCase):  # T-7370: the factor reads the loop a test patches, and only an exact "true" scales
    def test_runner_factor_uses_the_calibrate_ms_a_test_patches(self):
        with mock.patch.object(sp, "calibrate_ms", return_value=sp.CALIB_REF_MS * 2), \
                mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
            self.assertEqual(sp.runner_factor({"GITHUB_ACTIONS": "true"}), 2.0)

    def test_github_actions_scales_the_budget_only_when_it_is_exactly_true(self):
        calib = mock.Mock(return_value=sp.CALIB_REF_MS * 2)
        for value in ("1", "yes", "TRUE", "false", "0", ""):
            self.assertEqual(sp.runner_factor({"GITHUB_ACTIONS": value}, calib=calib), 1.0, value)
        calib.assert_not_called()

    def test_the_reference_loop_is_a_knob_measured_on_the_dev_box(self):  # the CALIB_REF_MS estimate: set the measured value, no code edit
        ci = {"GITHUB_ACTIONS": "true", "SAMPO_CALIB_REF_MS": "40"}
        self.assertEqual(sp.runner_factor(ci, calib=lambda: 80.0), 2.0)
        bad = {"GITHUB_ACTIONS": "true", "SAMPO_CALIB_REF_MS": "x"}
        self.assertEqual(sp.runner_factor(bad, calib=lambda: sp.CALIB_REF_MS * 2), 2.0, "a bad value keeps the estimate")


if __name__ == "__main__":
    unittest.main()
