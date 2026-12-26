"""T-4652: a merge train checks the machine before it merges or tests anything. At doctor's disk fail level (under 5 GB
free) it refuses at once, naming the free space and the verb that frees it. A gate red only on doctor's disk line is a
machine condition, never a red base: 2026-11-14 a train ran its whole base gate for about 95 minutes, then called the
base red for 2 GB free.
"""
# map-links: plugin/lib/sampo/train.py
import collections
import contextlib
import inspect
import io
import os
import re
import time
import unittest
import unittest.mock

from test_lane_land import OLD, LandCase
from test_lane_train import AffectedBase, TrainCase

from sampo import core as c
from sampo import doctor as d
from sampo import lanes
from sampo import train

Usage = collections.namedtuple("Usage", "total used free")
DISK_LINE = "FAIL  disk                 2 GB free (0%) on the disk holding Sampo's state: hooks and builders fail when it fills"


class MachineFirst(TrainCase):
    def test_at_the_fail_level_the_train_refuses_before_any_merge_or_gate(self):
        a = self.lane(1, "a.txt")
        head = self.git("rev-parse", "HEAD")
        r = self.train(a, check=False, env={"FOREMAN_DISK_FREE": "3e9"})
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("3 GB free", out)
        self.assertIn("sampo tidy", out)
        self.assertNotIn("is red", out)
        self.assertEqual(self.gate_runs(), 0, out)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertFalse(self.meta(a).get("lane_stop", "").startswith("merged"))

    def test_under_the_test_floor_the_train_never_makes_the_checkout(self):
        a = self.lane(1, "a.txt")
        head = self.git("rev-parse", "HEAD")
        r = self.train(a, check=False, env={"FOREMAN_DISK_FREE": "8e9"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("9 GB", r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))

    def test_at_the_warn_level_the_train_runs_as_before(self):
        a = self.lane(1, "a.txt")
        r = self.train(a, env={"FOREMAN_DISK_FREE": "20e9/100e9"})
        self.assertIn("landed", r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertGreaterEqual(self.gate_runs(), 1)

    def test_at_the_ok_level_the_train_runs_as_before(self):
        a = self.lane(1, "a.txt")
        r = self.train(a, env={"FOREMAN_DISK_FREE": "500e9/1000e9"})
        self.assertIn("landed", r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertGreaterEqual(self.gate_runs(), 1)

    def test_a_gate_red_only_on_the_disk_line_is_a_machine_condition_not_a_red_base(self):
        self.fm("check", "add", f'echo "{DISK_LINE}"; exit 1')
        a = self.lane(1, "a.txt")
        r = self.train(a, check=False)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("machine", out)
        self.assertNotIn("is red", out)
        self.assertNotIn("left out", out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertFalse(self.meta(a).get("lane_stop", "").startswith("merged"))


class SweepFirst(LandCase):
    """T-4658: `sampo lane land --merged` checks the machine before its gate, as `sampo lane land` and the train do: on a
    full disk it refuses before any gate runs, and the task of a lane already on the trunk stays active."""

    def test_land_merged_refuses_a_full_disk_before_its_gate_and_closes_nothing(self):
        tid = self.lane(1, "a.txt", when=OLD)
        self.audited(tid)
        self.returned(tid, "Lane 1")
        self.git("merge", "--no-ff", "-q", "-m", "merge lane 1", "foreman/lane1")
        r = self.fm("lane", "land", "--merged", check=False, env={"FOREMAN_DISK_FREE": "3e9"}, timeout=120)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("machine", out)
        self.assertIn("3 GB free", out)
        self.assertIn("sampo tidy", out)
        self.assertEqual(self.gate_runs(), 0, out)
        self.assertNotEqual(self.brief(tid).status, "done", out)


class MachineStopVerdict(TrainCase):
    """T-4658: the train's refusal needs the free space only. It never sizes what Sampo could free (up to 10 s on every
    refusal); `sampo doctor` still names it."""

    def test_scratch_can_be_on_a_full_disk_before_the_project_folder_exists(self):
        p = c.find_project(self.repo)
        empty = os.path.join(self.tmp, "other")
        root = os.path.join(empty, "not-made")
        os.mkdir(empty)

        def usage(path):
            if path.startswith(root):
                raise FileNotFoundError
            free = 8e9 if path == empty else 20e9
            return Usage(100e9, 100e9 - free, free)

        with unittest.mock.patch.dict(os.environ, {c.SCRATCH_ENV: root}), \
                unittest.mock.patch.object(lanes, "disk_usage", side_effect=usage):
            self.assertIn("scratch", train.machine_stop(p))
            with self.assertRaisesRegex(c.PolicyError, "scratch"):
                lanes._pm_cmd_at(self.repo, self.git("rev-parse", "HEAD"), "true")
            self.assertFalse(os.path.exists(root))

    def test_the_refusal_names_the_free_space_and_sizes_nothing(self):
        p = c.find_project(self.repo)
        slow = unittest.mock.Mock(side_effect=lambda *a, **kw: (time.sleep(1.5), [])[1])
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_DISK_FREE": "3e9"}), \
                unittest.mock.patch.object(c, "all_projects", return_value=[(p, {})]), \
                unittest.mock.patch.object(lanes, "reclaimables", slow):
            t0 = time.monotonic()
            why = train.machine_stop(p)
            took = time.monotonic() - t0
        self.assertIn("3 GB free", why)
        self.assertIn("sampo tidy", why)
        self.assertEqual(slow.call_count, 0, "a refusal sizes nothing")
        self.assertLess(took, 1.0, why)


class MachineLine(unittest.TestCase):
    def test_test_runner_floor_matches_watchdog_and_never_blames_the_base(self):
        import run
        from sampo import watchdog
        self.assertEqual(run.DISK_FLOOR_GB, watchdog.DISK_FLOOR_GB)
        with unittest.mock.patch.object(run.shutil, "disk_usage", return_value=Usage(100e9, 92e9, 8e9)):
            line = run.disk_refusal()
        self.assertTrue(train._machine_only(line))
        self.assertFalse(train._machine_only(line + "\nFAIL: test_another_failure"))

    def test_only_a_disk_fail_line_reads_as_a_machine_condition(self):
        self.assertTrue(train._machine_only(DISK_LINE + "\n"))
        self.assertTrue(train._machine_only("ok    hooks                fine\n" + DISK_LINE + "\n"))
        self.assertFalse(train._machine_only(DISK_LINE + "\nFAIL: test_it (mod.Cls.test_it)\n"))
        self.assertFalse(train._machine_only("FAIL  hooks                broken\n" + DISK_LINE + "\n"))
        self.assertFalse(train._machine_only("WARN  disk                 20 GB free\n"))
        self.assertFalse(train._machine_only(""))

    def test_the_matcher_reads_the_line_doctor_renders_for_a_real_fail(self):
        # T-4694: the test brings its own "nothing to free": the real state folder's old outputs aged into the line
        # mid-train on 2026-11-15 and the trunk went red (two lanes left out, an hour of bisecting)
        with unittest.mock.patch.object(d, "disk_reclaimables", return_value=([], [])):
            r = d.check_disk(None, lambda _: Usage(900e9, 898e9, 2e9), [])
        self.assertEqual(r.status, "FAIL")
        line = d.result_line(r)
        self.assertEqual(line, DISK_LINE, "the pinned example is doctor's own rendering")
        self.assertTrue(train._machine_only(line + "\n"))
        self.assertFalse(train._machine_only(d.result_line(d.Result("disk", "WARN", "20 GB free")) + "\n"))
        self.assertFalse(train._machine_only(d.result_line(d.Result("hooks", "FAIL", "broken")) + "\n"))

    def test_the_matcher_and_doctor_share_one_rendering(self):
        """A drift between the printed line and the matcher fails here: the matcher's head is doctor's line, and the
        report prints every line through that function."""
        head = d.result_line(d.Result(d.DISK, "FAIL", "")).rstrip()
        fail, _ = train._machine_patterns()
        self.assertIsNotNone(fail.search(head + " 2 GB free (0%) on the disk"))
        self.assertEqual(fail.pattern, "^" + re.escape(head) + r"\b.*$", "built from doctor's own head")
        self.assertIn("result_line(r)", inspect.getsource(d.cmd_doctor))

    def test_a_hook_latency_line_is_a_timing_only_inside_a_doctor_report(self):  # T-3982
        line = d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")) + "\n"
        self.assertFalse(train._timing_only(line), "a bare hook-latency line is no doctor report: a test may print it")
        report = d.result_line(d.Result("hooks", "PASS", "fine")) + "\n"
        self.assertTrue(train._timing_only(report + line))
        self.assertFalse(train._timing_only(line + "FAIL: test_it (mod.Cls.test_it)\n"))
        self.assertFalse(train._timing_only(line + DISK_LINE + "\n"))
        self.assertFalse(train._timing_only("FAILED (failures=1)\n" + line))
        self.assertFalse(train._timing_only(line + "Traceback (most recent call last):\nModuleNotFoundError: No module named x\n"))
        self.assertFalse(train._timing_only(""))
        self.assertFalse(train._machine_only(line))

    def test_an_indented_failure_line_or_a_failed_count_is_never_a_timing(self):  # T-6681 review: vitest indents its FAIL rows
        line = d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")) + "\n"
        report = d.result_line(d.Result("hooks", "PASS", "fine")) + "\n"
        self.assertFalse(train._timing_only(report + line + " FAIL  src/x.test.ts > it\n"))
        self.assertFalse(train._timing_only(report + line + "  1 failed | 4 passed\n"))
        self.assertFalse(train._timing_only(report + line + "Tests  2 failed (2)\n"))
        self.assertFalse(train._timing_only(report + line + "  failed class: Doctor\n"))  # T-6681 review: run.py's marker

    def test_a_base_red_on_only_the_hook_timing_is_measured_again_then_warns(self):  # T-6681 review: no flake rerun on top
        import tempfile
        out = d.result_line(d.Result("hooks", "PASS", "fine")) + "\n" + \
            d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")) + "\n"
        wt = tempfile.mkdtemp(prefix="base-red-test-")
        os.makedirs(os.path.join(wt, "plugin", "tests"))
        open(os.path.join(wt, "plugin", "tests", "test_x.py"), "w").close()
        runs = []

        def run_command(*args, **kwargs):
            runs.append(1)
            return 1, out
        sub = ("python3 run.py {tests}", "python3 run.py {names}", ["plugin/tests/test_x.py"])
        with unittest.mock.patch.object(train, "_git", return_value=unittest.mock.Mock(returncode=0)), \
                unittest.mock.patch.object(train, "_lost_check"), \
                unittest.mock.patch.object(train, "_first_failures", return_value={}), \
                unittest.mock.patch.object(train, "_hook_over_budget", return_value=True), \
                unittest.mock.patch.object(train, "verify_scratch", return_value=wt), \
                unittest.mock.patch.object(c, "scratch_release"), \
                unittest.mock.patch.object(c, "wait_for_load"), \
                unittest.mock.patch.object(c, "run_command", side_effect=run_command), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(train._base_red_once("/repo", "abc", sub), "")
        self.assertEqual(len(runs), 2, "a timing-only red is run once more, then green")
        self.assertIn("WARN", err.getvalue())

    def test_a_bench_that_cannot_run_leaves_the_red_standing(self):  # T-6681 review: a raise is no timing and no crash
        import sys as _sys
        import types
        fake = types.ModuleType("bench_hooks")

        def broken(runs):
            raise RuntimeError("the bench broke")
        fake.run_bench = broken
        saved = _sys.modules.get("bench_hooks")
        _sys.modules["bench_hooks"] = fake
        try:
            self.assertEqual(d.hook_over(3), [])
            self.assertFalse(train._hook_over_budget())
        finally:
            if saved is None:
                _sys.modules.pop("bench_hooks", None)
            else:
                _sys.modules["bench_hooks"] = saved

    def test_a_run_cut_at_its_deadline_or_by_a_signal_is_never_a_timing(self):  # T-6681 review: exit 124 stays red
        line = d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")) + "\n"
        self.assertFalse(train._timing_only(line, 124))
        self.assertFalse(train._timing_only(line, -9))
        self.assertFalse(train._timing_only(line + "timed out after 900s\n", 1))
        self.assertEqual(train._measured_once(lambda: (124, line))[0], 124)
        self.assertEqual(train._measured_once(lambda: (-9, line))[0], -9)

    def test_a_hook_latency_red_twice_is_green_with_a_warn_on_stderr(self):  # T-6681 review: the WARN is printed
        out = d.result_line(d.Result("hooks", "PASS", "fine")) + "\n" + \
            d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")) + "\n"
        calls = []

        def run():
            calls.append(1)
            return 1, out
        mark = {}
        with unittest.mock.patch.object(train, "_hook_over_budget", return_value=True), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            code, _ = train._measured_once(run, mark)
        self.assertEqual((code, len(calls)), (0, 2), "run once more, then green")
        self.assertIn("WARN", err.getvalue())
        self.assertEqual(mark, {"timing_warn": True}, "the gate row says the green is a WARN")

    def test_a_timing_printed_by_a_test_stays_red_when_the_gates_bench_is_under_budget(self):  # T-6681 review
        """A test can print doctor's lines and exit red: the timing is measured by the gate, never read from that output."""
        out = d.result_line(d.Result("hooks", "PASS", "fine")) + "\n" + \
            d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")) + "\n"
        mark = {}
        with unittest.mock.patch.object(train, "_hook_over_budget", return_value=False), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            code, _ = train._measured_once(lambda: (1, out), mark)
            self.assertEqual(train._timing_green(out, 1), 1)
        self.assertEqual(code, 1, "the lane's own printed timing stays red")
        self.assertEqual(mark, {})
        self.assertNotIn("WARN", err.getvalue())

    def test_the_gates_bench_is_never_a_timing_when_the_bench_is_off(self):  # T-6681 review
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_DOCTOR_BENCH": "0"}):
            self.assertFalse(train._hook_over_budget())

    def test_a_hook_latency_red_once_then_green_is_not_a_warn(self):  # T-6681 review: a re-measure that passes is no WARN
        red = d.result_line(d.Result("hooks", "PASS", "fine")) + "\n" + \
            d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")) + "\n"
        runs = iter([(1, red), (0, "ok\n")])
        mark = {}
        with contextlib.redirect_stderr(io.StringIO()) as err:
            code, _ = train._measured_once(lambda: next(runs), mark)
        self.assertEqual(code, 0)
        self.assertEqual(mark, {})
        self.assertNotIn("WARN", err.getvalue())

    def test_blame_does_not_pin_a_timing_row_on_a_file(self):  # T-3982: the row named MASTER.md, a file the lane changed
        line = d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms (MASTER.md)")) + "\n"
        self.assertEqual(train._blame(line, [], ["T-1"], lambda i: {"MASTER.md"}, lambda i: ()), {})


TIMING = ("import os, unittest\n\n\nclass Timing(unittest.TestCase):\n    def test_it(self):\n"
          "        print(%r, flush=True)\n" % (d.result_line(d.Result("hooks", "PASS", "fine")),) +
          "        print(%r, flush=True)\n" % (d.result_line(d.Result("hook latency", "FAIL", "SessionStart p95 186.7ms > 150ms")),) +
          "        os._exit(1)\n")


class HookLatencyIsAWarning(AffectedBase):
    def base(self, rel, text):
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)
        self.git("add", rel)
        self.git("commit", "-qm", f"base: {rel}")

    def test_hook_latency_red_only_is_re_measured_and_a_printed_timing_stays_red(self):  # T-3982, T-6681 review
        """A test that prints doctor's hook latency line and exits red stays red: the timing is measured by the gate (its
        bench, here off), never read from the lane's own output, so the lane is left out and does not merge."""
        # T-12616: the base names the class the lane's file keeps (Timing), so the lane removes no trunk name
        self.base("plugin/tests/test_timing.py", "import unittest\n\n\nclass Timing(unittest.TestCase):\n    def test_it(self):\n"
                                                 "        self.assertTrue(True)\n")
        b = self.lane(1, "plugin/tests/test_timing.py", TIMING)
        r = self.train(b, check=False, env={"FOREMAN_DOCTOR_BENCH": "0"})
        out = r.stdout + r.stderr
        self.assertIn("turns the gates red", out, out)
        self.assertFalse(self.meta(b).get("lane_stop", "").startswith("merged"), out)


if __name__ == "__main__":
    unittest.main()
