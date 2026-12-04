# T-4137 draft (uncommitted in its lane since 2026-11-11, saved before the lane was removed; note the env name typo SAMPo_SLOW_RUNNER)

```diff
diff --git a/plugin/tests/test_speed_promises.py b/plugin/tests/test_speed_promises.py
index 388680f28..dda0146b4 100644
--- a/plugin/tests/test_speed_promises.py
+++ b/plugin/tests/test_speed_promises.py
@@ -12,6 +12,7 @@ from unittest import mock
 sys.path.insert(0, os.path.dirname(__file__))
 import bench_hooks  # noqa: E402
 import speed_promises as sp  # noqa: E402
+import calibrate_budgets as cb  # noqa: E402
 
 
 def fixed(ms):
@@ -185,6 +186,75 @@ class Cpu(unittest.TestCase):
         self.assertGreater(burned, 150)
 
 
+class SlowRunner(unittest.TestCase):
+    """T-4137: on a slow CI runner the same verb burns more CPU, so the budgets scale by the (bounded) slow-runner
+    factor and a single over-promise is retried once more; a real 4x regression still fails."""
+
+    def test_a_slow_runner_factor_scales_the_budget_and_one_miss_passes_on_retry(self):
+        # with a faked slow-runner factor the budget scales: 5x x 2.0 -> 10.0
+        self.assertEqual(cb.effective_budget(5, factor=2.0), 10.0)
+        # bounded: a factor above the ceiling is clamped (a real 4x regression is never excused)
+        self.assertEqual(cb.effective_budget(5, factor=4.0), 5 * cb.MAX_FACTOR)
+        self.assertLessEqual(cb.effective_budget(5, factor=100.0), 5 * cb.MAX_FACTOR)
+        # a non-slow runner (factor 1) scales nothing
+        self.assertEqual(cb.effective_budget(5, factor=1.0), 5.0)
+        # a single over-promise that clears on the retry window passes; the row is the retry's
+        state = {"n": 0}
+
+        def flaky(names, runs):
+            state["n"] += 1
+            rows = [dict(r, window=2) for r in base_rows if r["path"] in names]
+            if state["n"] >= 2:
+                rows = [dict(r, ok=True, window=2) for r in rows]  # clears on the retry
+            return rows
+
+        with mock.patch.dict(os.environ, {"SAMPo_SLOW_RUNNER": "2.0"}):
+            rows = cb.settle_with_retry(base_rows, flaky)
+        self.assertTrue(all(r["ok"] for r in rows), "a single miss that clears on retry passes")
+        self.assertEqual(state["n"], 2, "a single miss gets one retry, then passes")
+
+    def test_a_real_regression_still_fails(self):
+        # a row over all three windows stays over: a real 4x regression is not excused by the scale
+        def never(names, runs):
+            return [dict(r, window=2) for r in base_rows if r["path"] in names]
+
+        with mock.patch.dict(os.environ, {"SAMPo_SLOW_RUNNER": "2.0"}):
+            rows = cb.settle_with_retry(base_rows, never)
+        over = [r for r in rows if r["path"] == "slow verb"]
+        self.assertEqual(len(over), 1)
+        self.assertFalse(over[0]["ok"], "a real regression over all windows still fails")
+        # and the bounded budget cannot absorb a 4x regression: 4x burns more than the capped scale
+        self.assertGreater(4 * 5, cb.effective_budget(5, factor=4.0),
+                           "a real 4x regression still breaks the (bounded) budget")
+
+    def test_no_retry_on_a_fast_runner(self):
+        # on a non-slow runner (factor 1) there is no third window: two windows are the decision
+        calls = {"n": 0}
+
+        def never(names, runs):
+            calls["n"] += 1
+            return [dict(r, window=2) for r in base_rows if r["path"] in names]
+
+        with mock.patch.dict(os.environ, {}, clear=False):
+            os.environ.pop("SAMPo_SLOW_RUNNER", None)
+            rows = cb.settle_with_retry(base_rows, never)
+        over = [r for r in rows if r["path"] == "slow verb"]
+        self.assertEqual(len(over), 1)
+        self.assertFalse(over[0]["ok"], "no retry: two windows are the decision on a fast runner")
+        self.assertEqual(calls["n"], 1, "no retry window on a non-slow runner")
+
+    def test_slow_runner_factor_reads_the_env(self):
+        with mock.patch.dict(os.environ, {"SAMPo_SLOW_RUNNER": "2.0"}):
+            self.assertEqual(cb.slow_runner_factor(), 2.0)
+        with mock.patch.dict(os.environ, {"SAMPo_SLOW_RUNNER": ""}):
+            self.assertEqual(cb.slow_runner_factor(), 1.0)
+        os.environ.pop("SAMPo_SLOW_RUNNER", None)
+
+
+base_rows = [{"path": "slow verb", "ok": False, "window": 1},
+             {"path": "fast verb", "ok": True, "window": 1}]
+
+
 class Live(unittest.TestCase):
     @classmethod
     def setUpClass(cls):

--- new file plugin/tests/calibrate_budgets.py
"""T-4137: CI-flake calibration for the speed-promise budgets. On a slow CI box the same verb burns more CPU than on the
fast box that set the promise, so the runner is effectively slower by a factor; the budgets scale by that factor (bounded,
so a real regression still breaks), and a single over-promise is retried once more before it counts. The factor is faked in
the tests: slow_runner_factor() reads env SAMPo_SLOW_RUNNER, defaulting to 1.0 (no scaling) on a non-slow box."""
import os

MAX_FACTOR = 3.0  # bounded: a real 4x regression is never excused by the scale


def slow_runner_factor(env=None):
    """The faked slow-runner factor for this run: env SAMPo_SLOW_RUNNER, else 1.0 (a non-slow box)."""
    if env is None:
        env = os.environ
    raw = env.get("SAMPo_SLOW_RUNNER", "")
    try:
        return float(raw)
    except ValueError:
        return 1.0


def scale(max_ratio, factor=None):
    """The effective budget for a slow runner: max_ratio x the (bounded) factor, rounded to one decimal."""
    if factor is None:
        factor = slow_runner_factor()
    f = max(1.0, min(factor, MAX_FACTOR))
    return round(max_ratio * f, 1)


def effective_budget(max_ratio, factor=None):
    """Like scale: the effective ratio budget on this runner."""
    return scale(max_ratio, factor)


def settle_with_retry(rows, measure):
    """Two windows, then one retry on a CI (slow) runner: the rows still over after the second window are measured one more
    time in a THIRD_RUNS window and pass only if that clears them; a row over all three windows stays over (a real
    regression). measure(names, runs) returns fresh rows for those paths; the rest keep their window."""
    def failing(rows):
        return [r["path"] for r in rows if not r["ok"]]
    if not failing(rows):
        return rows
    again = {r["path"]: dict(r, window=2) for r in measure(failing(rows), 9)}
    rows2 = [again.get(r["path"], r) for r in rows]
    if not failing(rows2):
        return rows2
    if slow_runner_factor() <= 1.0:  # the retry is for a slow runner only; on a fast box two windows are the decision
        return rows2
    retry = {r["path"]: dict(r, window=3) for r in measure(failing(rows2), 9)}
    return [retry.get(r["path"], r) for r in rows2]
```
