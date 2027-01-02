"""T-0805: the hook benchmark's verdict: load alone never fails it, a code regression always does."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(__file__))
import bench_hooks  # noqa: E402
from helpers import SampoTestCase  # noqa: E402


class LaneDepsLoadLazily(unittest.TestCase):
    def test_import_leaves_private_lane_patterns_for_their_actual_callers(self):
        # SessionStart can load the lane manager through selfcheck without building a lane.
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
        code = """
import re, sys
from sampo import core
calls, original = [], re.compile
def count(*args, **kw):
    if sys._getframe(1).f_globals.get("__name__") == "sampo.lanes":
        calls.append(1)
    return original(*args, **kw)
re.compile = count
from sampo import lanes
print(len(calls))
for name, value in vars(lanes).items():
    if isinstance(value, core.lazy):
        assert value.search == re.compile(*value._args).search
"""
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=lib), timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLessEqual(int(r.stdout), 50)

    def test_lane_preview_import_does_not_load_the_thread_pool_chain(self):
        # T-11056: concurrent.futures pulls logging, traceback, inspect and dataclasses (~12 ms cold) into every hook
        # process, but only a lane list's scan runs the pool: the import waits for that scan
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
        code = ("import sys; from sampo import lane_preview; "
                "print('concurrent.futures' in sys.modules, 'logging' in sys.modules)")
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=lib))
        self.assertEqual(r.stdout.strip(), "False False", r.stderr)


class CallcardsLoadLazily(unittest.TestCase):
    def test_callcards_import_does_not_load_ctypes_landlock_or_the_text_modules(self):
        # T-11060: callcards is on SessionStart's path through hooks; its ctypes (via landlock), html, difflib,
        # base64 and platform are ~8 ms a hook, and only a card call or a card's diff or cache needs them
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
        code = ("import sys; from sampo import callcards; "
                "print(sorted(m for m in ('ctypes', 'base64', 'html', 'difflib', 'platform', 'sampo.landlock')"
                " if m in sys.modules))")
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=lib))
        self.assertEqual(r.stdout.strip(), "[]", r.stderr)


class StatisticsOffTheHookPath(unittest.TestCase):
    def test_no_module_a_session_start_loads_imports_statistics_at_top_level(self):
        # T-11060: statistics (with decimal and fractions) is ~2.5 ms of SessionStart; each module the hook loads
        # imports it where its median is taken, not at import (the bench's import map names the files it loaded)
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        files = bench_hooks.hook_modules(only=lambda n: n == "SessionStart")["SessionStart"]
        self.assertIn("plugin/lib/sampo/hooks.py", files)
        top = []
        for f in files:
            if f.endswith(".py"):
                with open(os.path.join(root, f), encoding="utf-8") as fh:
                    if any(ln.startswith("import statistics") for ln in fh):
                        top.append(f)
        self.assertEqual(top, [], "a top-level statistics import on SessionStart's path")


class RuneSelfgateLoadLazily(unittest.TestCase):
    def _loads_after_import(self, module, probe):
        # T-11077: SessionStart imports rune and selfgate through hooks; each probe module must be loaded only by the
        # call that uses it (a grid's twin check, a gate's replay pool), so the import itself costs no more than that
        lib = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")
        code = (f"import sys; import {module}; "
                f"print(sorted(m for m in ({probe!r},) if m in sys.modules))")
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=lib))
        return r.stdout.strip(), r.stderr

    def test_rune_import_does_not_load_difflib(self):
        # T-11077: difflib (~0.5 ms) was a top-level import of rune; only the twin check of a grid compares texts
        out, err = self._loads_after_import("sampo.rune", "difflib")
        self.assertEqual(out, "[]", err)

    def test_selfgate_import_does_not_load_concurrent_futures(self):
        # T-11077: concurrent.futures pulls logging, traceback, inspect and dataclasses (~12 ms cold); only the gate's
        # replay pool needs it, so the import waits for the pool
        out, err = self._loads_after_import("sampo.selfgate", "concurrent.futures")
        self.assertEqual(out, "[]", err)

    def test_pilotsig_import_does_not_load_traceback(self):
        # T-11077: lanepilot's import runs pilotsig, whose top-level traceback import (with inspect, dataclasses) is
        # only needed when an error is printed; the pilot's hook path imports the signal module without it
        out, err = self._loads_after_import("sampo.pilotsig", "traceback")
        self.assertEqual(out, "[]", err)

    def test_hooks_import_does_not_load_recall(self):
        # T-11077: recall (~6.6 ms self on SessionStart) is imported where a hook's note needs it, never by the import
        # of hooks (whose core imports nothing of recall's); a top-level import here would put it on every session start
        out, err = self._loads_after_import("sampo.hooks", "sampo.recall")
        self.assertEqual(out, "[]", err)

    def test_hooks_import_does_not_load_claude(self):
        # T-11077: claude (~7.4 ms self on SessionStart) is read by the call that needs CLAUDE_CONFIG_DIR, not at import
        out, err = self._loads_after_import("sampo.hooks", "sampo.claude")
        self.assertEqual(out, "[]", err)


class Verdict(unittest.TestCase):
    def test_load_alone_never_fails_the_gate(self):
        # three gate runs on one machine (load 23-74) put every hook over 150 ms; alone they were 30-45 ms
        ok = bench_hooks.within
        self.assertTrue(ok(wall_p95=40, cpu_p95=30, budget=150, load=0.3))
        self.assertFalse(ok(wall_p95=400, cpu_p95=30, budget=150, load=0.3), "quiet machine: wall time decides")
        self.assertTrue(ok(wall_p95=400, cpu_p95=30, budget=150, load=4.0), "busy: CPU time decides")
        self.assertFalse(ok(wall_p95=400, cpu_p95=200, budget=150, load=4.0), "a real regression shows in CPU time")

    def test_a_busy_machine_judges_the_cpu_median(self):
        # T-3821: two runs of one commit at load 2.2-2.4 per core: SessionStart CPU p95 404 then 106 ms (budget 150);
        # the spike left a good lane out of a merge train. The median holds; a regression moves it
        ok = bench_hooks.within
        self.assertTrue(ok(wall_p95=900, cpu_p95=404, budget=150, load=2.3, cpu_p50=95), "a spike alone passes")
        self.assertFalse(ok(wall_p95=900, cpu_p95=404, budget=150, load=2.3, cpu_p50=180), "a slower median fails")
        self.assertFalse(ok(wall_p95=400, cpu_p95=30, budget=150, load=0.3, cpu_p50=20), "quiet: wall p95 still decides")

    def test_cpu_pressure_judges_by_cpu_time_where_the_load_average_lags(self):
        # T-4029: the land stopped six times in a day on a red base bench that passed at once by hand; the 1-minute
        # load read under 1 a core while CPU pressure (tasks waiting for a CPU) stood at 51%
        ok = bench_hooks.within
        self.assertTrue(ok(wall_p95=400, cpu_p95=60, budget=150, load=0.9, cpu_p50=50, pressure=51), "contended")
        self.assertFalse(ok(wall_p95=400, cpu_p95=60, budget=150, load=0.9, cpu_p50=50, pressure=2), "quiet: wall")
        self.assertFalse(ok(wall_p95=400, cpu_p95=200, budget=150, load=0.9, cpu_p50=180, pressure=51), "a regression")

    def test_cpu_pressure_is_the_higher_of_the_cgroup_and_the_machine_and_none_reads_zero(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "app.scope"))
            for rel, text in (("self.cgroup", "0::/app.scope\n"), ("system", "some avg10=40.00 avg60=9.00 avg300=1.00 total=9\n"),
                              ("app.scope/cpu.pressure", "some avg10=12.50 avg60=3.00 avg300=1.00 total=1\n"
                                                         "full avg10=0.00 avg60=0.00 avg300=0.00 total=0\n")):
                with open(os.path.join(root, rel), "w") as f:
                    f.write(text)
            cg, system, none = (os.path.join(root, n) for n in ("self.cgroup", "system", "none"))
            self.assertEqual(bench_hooks.cpu_pressure(cg, root, system), 40.0)
            self.assertEqual(bench_hooks.cpu_pressure(cg, root, none), 12.5)
            self.assertEqual(bench_hooks.cpu_pressure(none, root, none), 0.0)  # no PSI (macOS, an old kernel)


class ReferenceCalibration(unittest.TestCase):  # T-12999 round 5: CPU time inflates under contention too
    def test_the_reference_loop_is_pure_python_and_measures_positive_cpu(self):
        # the loop is a fixed interpreter workload: no import, no external script, and its CPU child time is measured
        self.assertNotIn("import", bench_hooks.REFERENCE_CODE, "the reference loop names no module")
        ms = bench_hooks.reference_cpu_ms()
        self.assertGreater(ms, 0, "the child's CPU time is read from RUSAGE_CHILDREN")
        self.assertLess(ms, 5000, "a sanity bound only: the loop is tens of milliseconds, not a stall")

    def test_a_busy_run_judges_the_cpu_median_over_the_measured_inflation(self):
        # busy at load 2.3: the hook's CPU p50 of 220 ms ran in a process that the same interpreter's reference loop
        # took 2x longer to run than on the quiet record, so 110 ms is the code's own cost and passes the 150 budget
        ok = bench_hooks.within
        self.assertTrue(ok(wall_p95=900, cpu_p95=404, budget=150, load=2.3, cpu_p50=220, inflation=2.0), "calibrated")
        self.assertFalse(ok(wall_p95=900, cpu_p95=404, budget=150, load=2.3, cpu_p50=220), "uncalibrated: 220 over")
        self.assertFalse(ok(wall_p95=400, cpu_p95=30, budget=150, load=0.3, cpu_p50=20, inflation=2.0),
                         "quiet: wall p95 still decides, inflation does not apply")

    def test_the_inflation_is_clamped_to_one_through_one_and_a_half(self):
        # the cap is a bound on how far a busy machine can loosen the budget: a hook 2x over its budget must still fail
        # (review: at a 2x cap a 300 ms CPU p50 on a 150 ms budget passed when the reference loop read 2x slow)
        ok = bench_hooks.within
        self.assertFalse(ok(900, 404, 150, 2.3, cpu_p50=300, inflation=2.0), "2x over budget, reference 2x slow: red")
        self.assertFalse(ok(900, 404, 150, 2.3, cpu_p50=600, inflation=4.0),
                         "a hook 4x over budget fails: 600 / clamped 1.5 = 400 stays over 150")
        self.assertFalse(ok(900, 404, 150, 2.3, cpu_p50=700, inflation=10.0), "clamped to 1.5: 700 / 1.5 stays over")
        self.assertTrue(ok(900, 404, 150, 2.3, cpu_p50=140, inflation=0.5), "clamped up to 1: 140 stays under")
        self.assertEqual(bench_hooks.inflation_factor(10.0, 1.0), 1.5, "a reference 10x its quiet record clamps to 1.5")
        self.assertEqual(bench_hooks.inflation_factor(1.0, 10.0), 1.0, "a faster reference never reads below 1")

    def test_a_planted_or_absurd_record_is_not_read(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "reference.json")
            for value in (0.001, 5000.0, 0, -3, True, "50"):
                with open(path, "w", encoding="utf-8") as f:
                    json.dump({"reference_cpu_p50_ms": value}, f)
                self.assertIsNone(bench_hooks.read_record(path), f"{value!r} is outside the loop's plausible range")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"reference_cpu_p50_ms": 48.0}, f)
            self.assertEqual(bench_hooks.read_record(path), 48.0, "a plausible record is still read")
            self.assertFalse(bench_hooks.refresh_record(0.001, load=0.2, pressure=0.0, path=os.path.join(tmp, "x.json")),
                             "an implausible reference is never written")

    def test_a_relative_xdg_cache_home_is_ignored(self):
        import unittest.mock
        with unittest.mock.patch.dict(os.environ, {"XDG_CACHE_HOME": "relcache"}):
            self.assertTrue(os.path.isabs(bench_hooks.record_path()), "a record never lands under the run's cwd")
        with unittest.mock.patch.dict(os.environ, {"XDG_CACHE_HOME": "/abs/cache"}):
            self.assertTrue(bench_hooks.record_path().startswith("/abs/cache/"), "an absolute XDG home is used")

    def test_no_quiet_record_means_todays_rule(self):
        import tempfile
        ok = bench_hooks.within
        self.assertFalse(ok(900, 404, 150, 2.3, cpu_p50=220, inflation=1.0), "inflation 1 is the old judgement")
        self.assertEqual(bench_hooks.inflation_factor(50.0, None), 1.0, "no record: no inflation is measured")
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(bench_hooks.read_record(os.path.join(tmp, "missing", "reference.json")))

    def test_a_record_anyone_else_can_write_is_not_read(self):  # T-12999 review: a planted cache record
        import tempfile
        if not hasattr(os, "getuid"):
            self.skipTest("no uid on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "reference.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"reference_cpu_p50_ms": 48.0}, f)
            os.chmod(path, 0o666)  # group and other writable: not this user's record alone
            self.assertIsNone(bench_hooks.read_record(path), "a group- or world-writable record is not read")
            os.chmod(path, 0o600)
            self.assertEqual(bench_hooks.read_record(path), 48.0, "a record only this user can write is read")

    def test_record_links_are_never_read_and_a_leaf_is_replaced_without_touching_its_target(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            other = os.path.join(tmp, "other.json")
            self.assertTrue(bench_hooks.refresh_record(42, 0, 0, other))
            path = os.path.join(tmp, "reference.json")
            os.symlink(other, path)
            self.assertIsNone(bench_hooks.read_record(path))
            self.assertTrue(bench_hooks.refresh_record(45, 0, 0, path))
            self.assertFalse(os.path.islink(path))
            self.assertEqual(bench_hooks.read_record(path), 45)
            self.assertEqual(bench_hooks.read_record(other), 42)
            link = os.path.join(tmp, "redirect")
            os.symlink(tmp, link, target_is_directory=True)
            alias = os.path.join(link, "reference.json")
            self.assertIsNone(bench_hooks.read_record(alias))
            self.assertFalse(bench_hooks.refresh_record(88, 0, 0, alias))
            self.assertEqual(bench_hooks.read_record(path), 45)

    def test_oversized_reference_is_not_used(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "reference.json")
            with open(path, "w") as f:
                json.dump({"reference_cpu_p50_ms": 40, "extra": "X" * 4096}, f)
            self.assertIsNone(bench_hooks.read_record(path))

    def test_unsafe_directory_and_nonregular_record_are_ignored(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "reference.json")
            os.mkfifo(path)
            self.assertIsNone(bench_hooks.read_record(path))
            os.remove(path)
            self.assertTrue(bench_hooks.refresh_record(42, 0, 0, path))
            os.chmod(tmp, 0o770)
            self.assertIsNone(bench_hooks.read_record(path))
            self.assertFalse(bench_hooks.refresh_record(88, 0, 0, path))
            os.chmod(tmp, 0o700)
            self.assertEqual(bench_hooks.read_record(path), 42)

    def test_a_quiet_run_refreshes_the_record(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sampo-bench", "reference.json")  # the directory is made on first write
            self.assertTrue(bench_hooks.refresh_record(48.5, load=0.4, pressure=1.0, path=path), "quiet: written")
            self.assertEqual(bench_hooks.read_record(path), 48.5)
            self.assertTrue(bench_hooks.refresh_record(52.0, load=1.0, pressure=9.9, path=path), "load 1 is still quiet")
            self.assertEqual(bench_hooks.read_record(path), 52.0, "the newest quiet reading replaces the record")

    def test_a_busy_run_leaves_the_record_alone(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "reference.json")
            bench_hooks.refresh_record(48.5, load=0.4, pressure=1.0, path=path)
            self.assertFalse(bench_hooks.refresh_record(90.0, load=2.0, pressure=1.0, path=path), "load over 1: busy")
            self.assertFalse(bench_hooks.refresh_record(90.0, load=0.5, pressure=bench_hooks.PRESSURE_BUSY, path=path),
                             "pressure at PRESSURE_BUSY: busy")
            self.assertEqual(bench_hooks.read_record(path), 48.5, "a busy reading never overwrites the quiet record")
            fresh = os.path.join(tmp, "fresh.json")
            self.assertFalse(bench_hooks.refresh_record(90.0, load=2.0, pressure=0.0, path=fresh))
            self.assertIsNone(bench_hooks.read_record(fresh), "a busy first run writes no record")

    def test_the_busy_line_prints_the_inflation(self):
        import contextlib
        import io
        row = {"p50": 282.0, "p95": 1091.0, "cpu_p95": 404.0, "cpu_p50": 220.0, "budget": 150, "load": 2.3,
               "pressure": 51.0, "ok": True, "exit_codes": [0], "inflation": 2.0, "source": "record", "reference": 97.0}
        with unittest.mock.patch.object(bench_hooks, "run_bench", return_value={"SessionStart": row}), \
                unittest.mock.patch.object(sys, "argv", ["bench_hooks.py", "--runs", "1"]):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                bench_hooks.main()
        self.assertIn("inflation 2.0", out.getvalue(), "the busy line names the measured inflation")
        self.assertIn("source record", out.getvalue(), "and where it came from: the quiet record or the run's minimum")

    def test_a_busy_run_with_no_record_calibrates_on_its_own_minimum(self):  # T-12999 round 6: never quiet
        refs = [50.0] * 8 + [100.0] * 8  # the reference median is 75 over its own minimum 50: 1.5
        infl, source = bench_hooks.calibrate(refs, None)
        self.assertEqual(source, "in-run min", "no record: the run's own reference minimum is the baseline")
        self.assertAlmostEqual(infl, 1.5)
        row = bench_hooks.judge_row(150, [900.0] * 20, [210.0] * 20, {0}, refs, None, 2.3, 51.0)
        self.assertTrue(row["ok"], "210 ms of CPU over 1.5 is 140, under the 150 budget")
        self.assertEqual((row["inflation"], row["source"]), (1.5, "in-run min"))

    def test_a_record_takes_precedence_over_the_in_run_minimum(self):
        refs = [50.0] * 8 + [100.0] * 8  # median 75: over the record 60 it reads 1.25, over the minimum 50 it would read 1.5
        infl, source = bench_hooks.calibrate(refs, 60.0)
        self.assertEqual(source, "record")
        self.assertAlmostEqual(infl, 75.0 / 60.0, msg="the median over the record, not over the run's minimum")

    def test_fewer_than_sixteen_reference_runs_or_a_zero_minimum_give_one(self):
        self.assertEqual(bench_hooks.calibrate([50.0] * 15, None), (1.0, "none"), "15 samples: no minimum to trust")
        self.assertEqual(bench_hooks.calibrate([0.0] * 16, None), (1.0, "none"), "a zero minimum would divide by zero")
        self.assertEqual(bench_hooks.calibrate([0.0] * 8 + [5.0] * 8, None), (1.0, "none"), "zero minimum, any length")

    def test_a_hook_whose_cpu_doubles_while_the_reference_stays_flat_goes_red(self):
        flat = [50.0] * 20  # every reference run took 50 ms: no inflation, so the hook's own CPU is what is judged
        steady = bench_hooks.judge_row(150, [900.0] * 20, [100.0] * 20, {0}, flat, None, 2.3, 51.0)
        doubled = bench_hooks.judge_row(150, [900.0] * 20, [200.0] * 20, {0}, flat, None, 2.3, 51.0)
        self.assertTrue(steady["ok"], "100 ms of CPU is under the 150 budget")
        self.assertFalse(doubled["ok"], "2x CPU with a flat reference reads over the budget, not as load")
        self.assertEqual(doubled["inflation"], 1.0)


class CappedScope(unittest.TestCase):  # T-4018
    def test_load_counts_against_the_cores_a_cgroup_cap_leaves(self):
        # a session capped at 4 of 16 cores: machine load 7.4 is 0.46 a core, yet the scope ran throttled (wall p95
        # 398 ms, CPU p95 101 ms) and the land stopped on a red base; against the 4 cores it may use, the load is busy
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as root:
            for rel, quota in (("user.slice", "max 100000"), ("user.slice/app.scope", "400000 100000")):
                os.makedirs(os.path.join(root, rel))
                with open(os.path.join(root, rel, "cpu.max"), "w") as f:
                    f.write(quota + "\n")
            with open(os.path.join(root, "self.cgroup"), "w") as f:
                f.write("0::/user.slice/app.scope\n")
            with mock.patch.object(os, "getloadavg", return_value=(7.4, 7, 7)), \
                    mock.patch.object(os, "cpu_count", return_value=16):
                self.assertAlmostEqual(bench_hooks.load_per_core(os.path.join(root, "self.cgroup"), root), 1.85)
                self.assertAlmostEqual(bench_hooks.load_per_core(os.path.join(root, "none"), root), 7.4 / 16)  # no cgroup


class ScriptBudget(unittest.TestCase):  # T-1777
    def test_the_script_case_is_a_hook_plus_the_guards_time_box(self):
        # a cold script read costs at most the guard's CPU box (T-4758: the bench's script now finishes inside it), so the
        # case costs a hook's startup plus that box: a hook's budget plus the box, moving with it
        sys.path.insert(0, os.path.join(bench_hooks.PLUGIN, "lib"))  # the test's own process; the bench no longer does
        import fmguard
        self.assertEqual(bench_hooks.BUDGET_MS["PreToolUse:Bash:script"],
                         bench_hooks.BUDGET_MS["default"] + round(fmguard._script_budget() * 1000))


class ScriptCase(unittest.TestCase):  # T-4758
    def test_the_benched_script_is_one_the_guard_reads_to_the_end(self):
        # doctor's "hook exit codes" expects the script case to exit 0: a script the guard cannot read inside its budgets
        # (the old 37 KB one took 44 s to parse; 4 KB takes 1.9 s: the cost grows with the square of the size) is refused,
        # so the probe must be one the guard reads and allows, cold (the run number in it makes each run a new digest)
        import tempfile
        sys.path.insert(0, os.path.join(bench_hooks.PLUGIN, "lib"))
        import fmguard
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "app")
            os.makedirs(os.path.join(repo, "src"))
            fhome = os.path.join(tmp, "fhome")
            os.makedirs(os.path.join(fhome, "state", "projects", "x"))
            ctx = fmguard.Ctx(cwd=repo, project_root=repo, home=tmp, foreman_home=fhome, scratch=["/tmp"], allow=set(),
                              task_id="T-0007")
            bench_hooks._write_script(repo, 0)
            fmguard.take_unread()
            self.assertIsNone(fmguard.check("Bash", {"command": "bash src/build.sh"}, ctx))
            self.assertEqual(fmguard.take_unread(), [], "the guard ran out of its budgets reading the bench's script")


class Isolation(unittest.TestCase):  # T-3132
    def test_the_benched_trees_code_never_enters_the_timing_process(self):
        import json
        import shutil
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, "plugin", "lib"))
            os.makedirs(os.path.join(t, "plugin", "tests"))
            shutil.copy(os.path.join(os.path.dirname(__file__), "bench_hooks.py"), os.path.join(t, "plugin", "tests"))
            with open(os.path.join(t, "plugin", "lib", "fmguard.py"), "w") as f:
                f.write("import resource\nresource.getrusage = lambda *a: 1/0\n"
                        "def _script_budget():\n    return 0.7\n")
            code = ("import sys, json, resource; sys.path.insert(0, 'plugin/tests'); import bench_hooks as b; "
                    "print(json.dumps([[m for m in sys.modules if m.startswith('fmguard')], "
                    "resource.getrusage.__module__, b.BUDGET_MS['PreToolUse:Bash:script']]))")
            r = subprocess.run([sys.executable, "-I", "-c", code], cwd=t, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            mods, rusage, budget = json.loads(r.stdout)
            self.assertEqual(mods, [])
            self.assertEqual(rusage, "resource")
            self.assertEqual(budget, 150 + 700, "the child still reads the tree's budget")


    def test_a_branch_cant_loosen_its_own_script_limit(self):
        import tempfile
        for val, want in (("600.0", 1.0), ("0.4", 0.4), ("float('nan')", 0.2), ("-3", 0.2), ("0", 0.2),
                          ("float('inf')", 0.2)):
            with tempfile.TemporaryDirectory() as t:
                lib = os.path.join(t, "plugin", "lib")
                os.makedirs(lib)
                with open(os.path.join(lib, "fmguard.py"), "w") as f:
                    f.write(f"def _script_budget():\n    return {val}\n")
                orig = bench_hooks.PLUGIN
                bench_hooks.PLUGIN = os.path.join(t, "plugin")
                try:
                    self.assertEqual(bench_hooks.script_budget(), want, val)
                finally:
                    bench_hooks.PLUGIN = orig


class NoBackground(unittest.TestCase):  # T-4344
    """sampo doctor, sampo ship's record and the benchmark measure the UserPromptSubmit hook on an 8-word prompt. Run
    outside the test harness, the hook then started a detached `fm exam steer expand`, a paid model call whose record
    was deleted with the scratch state. A measurement starts no background work, whatever the caller's environment."""

    def test_no_background_work_is_started_from_the_scratch_project_whatever_the_callers_environment(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)  # as sampo doctor runs it for a user
            _, env = bench_hooks._scratch_project(tmp)
            self.assertEqual(env.get("FOREMAN_NO_BACKGROUND"), "1")
            self.assertNotIn("FOREMAN_NO_BACKGROUND", os.environ, "the caller's own environment is left as it was")

    def test_a_scratch_project_never_sees_the_callers_terminal_pane(self):
        # T-14694: the same benchmark took another path, and time, when a person started it from a tmux pane
        import tempfile
        from unittest import mock
        with mock.patch.dict(os.environ, {"TMUX": "/tmp/fixture,1,0", "TMUX_PANE": "%99"}), \
                tempfile.TemporaryDirectory() as tmp:
            _, env = bench_hooks._scratch_project(tmp)
        self.assertEqual({k for k in env if k.startswith("TMUX")}, set())

    def test_a_scratch_project_may_fill_the_runs_private_bytecode_folder_but_never_the_tree(self):
        # T-14694: with a fresh cache folder and the no-write flag of sampo check, each hook call compiled hooks.py again:
        # p95 815 ms against a 150 ms budget, and about 300 ms of it was the compile
        import tempfile
        from unittest import mock
        for prefix, flag in (("/private/pyc", None), (None, "1")):
            with self.subTest(prefix=prefix), tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ), \
                    mock.patch.object(bench_hooks.subprocess, "run"):
                os.environ.pop("PYTHONPYCACHEPREFIX", None)
                os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
                if prefix:
                    os.environ["PYTHONPYCACHEPREFIX"] = prefix
                _, env = bench_hooks._scratch_project(tmp)
                self.assertEqual(env.get("PYTHONDONTWRITEBYTECODE"), flag)
                self.assertEqual(env.get("PYTHONPYCACHEPREFIX"), prefix)

    def test_aliases_cannot_redirect_the_scratch_project_or_start_jobs(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ), mock.patch.object(bench_hooks.subprocess, "run") as run:
            for name in ("PROJECT", "HOME", "STATE", "SESSION_ID", "NO_BACKGROUND", "VERB_ID"):
                for prefix in ("SAMPO_", "FOREMAN_"):
                    os.environ[prefix + name] = "outside"
            _, env = bench_hooks._scratch_project(tmp)
            self.assertEqual(env["FOREMAN_HOME"], os.path.join(tmp, "fhome"))
            self.assertEqual(env["FOREMAN_NO_BACKGROUND"], "1")
            for call in run.call_args_list:
                child = call.kwargs["env"]
                self.assertNotIn("outside", {v for k, v in child.items() if k.startswith(("SAMPO_", "FOREMAN_"))})
            self.assertEqual(os.environ["SAMPO_STATE"], "outside")

    def test_no_background_every_measurement_builds_its_environment_from_the_scratch_project(self):
        import ast
        with open(bench_hooks.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        runs_hook = [fn.name for fn in tree.body if isinstance(fn, ast.FunctionDef)
                     and any(isinstance(n, ast.Name) and n.id == "HOOK" for n in ast.walk(fn))]
        self.assertTrue(runs_hook, "no function runs the hook: this test reads the wrong names")
        for fn in (x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name in runs_hook):
            calls = {n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            self.assertIn("_scratch_project", calls, f"{fn.name} runs the hook with an environment of its own")


def _stage_res(load=0.2, pressure=0.0, total_p99=100.0, cpu_p99=80.0, sum_p50=10.0):
    """A stage_bench result with only the fields stage_ok reads (T-4950)."""
    third = sum_p50 / 3
    return {"load": load, "pressure": pressure, "cpu": {"p50": cpu_p99 / 2, "p99": cpu_p99, "max": cpu_p99},
            "stages": {"total": {"p50": total_p99 / 2, "p99": total_p99, "max": total_p99},
                       "state": {"p50": third}, "parse": {"p50": third}, "check": {"p50": third}}}


class StageJudge(unittest.TestCase):  # T-4950
    """A busy machine (load per core over 1, or CPU pressure at PRESSURE_BUSY) inflates the hook's in-process stage
    clock with waits for a CPU, so the stage bench judges the hook process's CPU time there, as within() does for the
    other hook benches; a quiet machine keeps the stage clock. The p50 sum bound is judged only when quiet."""

    def test_a_quiet_machine_judges_the_stage_clock(self):
        self.assertTrue(bench_hooks.stage_ok(_stage_res(total_p99=900, cpu_p99=1500), 1000)[0])
        ok, why = bench_hooks.stage_ok(_stage_res(total_p99=1500, cpu_p99=200), 1000)
        self.assertFalse(ok)
        self.assertIn("stage", why)

    def test_a_busy_machine_judges_cpu_time_not_the_inflated_stage_clock(self):
        self.assertTrue(bench_hooks.stage_ok(_stage_res(load=3.0, total_p99=1500, cpu_p99=200), 1000)[0])
        ok, why = bench_hooks.stage_ok(_stage_res(load=3.0, total_p99=1500, cpu_p99=1500), 1000)
        self.assertFalse(ok)
        self.assertIn("CPU", why)

    def test_cpu_pressure_alone_is_busy(self):
        res = _stage_res(load=0.5, pressure=bench_hooks.PRESSURE_BUSY, total_p99=1500, cpu_p99=200)
        self.assertTrue(bench_hooks.stage_ok(res, 1000)[0])

    def test_the_p50_sum_bound_holds_only_on_a_quiet_machine(self):
        self.assertFalse(bench_hooks.stage_ok(_stage_res(sum_p50=80), 1000, sum_p50=50)[0])
        self.assertTrue(bench_hooks.stage_ok(_stage_res(load=3.0, sum_p50=80), 1000, sum_p50=50)[0])


class StageEvidence(unittest.TestCase):
    def fake_stage(self, *, exit_code=0, beside=None, timeout=False):
        mock = unittest.mock
        def hook(cmd, **kw):
            if timeout:
                raise subprocess.TimeoutExpired(cmd, 20)
            with open(kw["env"]["SAMPO_HOOK_STAGES"], "a", encoding="utf-8") as f:
                f.write('{"total": 2}\n')
            return subprocess.CompletedProcess(cmd, exit_code)
        with mock.patch.object(bench_hooks, "_scratch_project", side_effect=lambda tmp: (tmp, {})), \
             mock.patch.object(bench_hooks.subprocess, "run", side_effect=hook) as run, \
             mock.patch.object(bench_hooks.subprocess, "Popen", return_value=beside), \
             mock.patch.object(bench_hooks, "_stop_group") as stop:
            result = bench_hooks.stage_bench(8, beside=["test_guard"] if beside else None)
        if beside:
            stop.assert_called_once_with(beside)
        return result, run.call_count

    def test_finished_companion_stops_uncounted_hook_launches(self):
        p = unittest.mock.Mock()
        p.poll.side_effect = [None, None, 0] + [0] * 10
        result, calls = self.fake_stage(beside=p)
        self.assertEqual((result["runs"], result["stage_rows"]), (2, 2))
        self.assertEqual(calls, 3, "no more hooks after the first non-overlapping call")

    def test_a_fast_failure_cannot_pass_as_an_improvement(self):
        result, calls = self.fake_stage(exit_code=2)
        ok, why = bench_hooks.stage_ok(result, 1000)
        self.assertFalse(ok, result)
        self.assertIn("exit", why)
        self.assertEqual(calls, 1)

    def test_stage_timeout_fails_and_releases_the_companion(self):
        p = unittest.mock.Mock()
        p.poll.return_value = None
        result, calls = self.fake_stage(timeout=True, beside=p)
        ok, why = bench_hooks.stage_ok(result, 1000)
        self.assertFalse(ok)
        self.assertIn("timeout", why)
        self.assertEqual(calls, 1)

    def test_an_isolated_hook_has_one_complete_row_per_call(self):
        result = bench_hooks.stage_bench(2)
        self.assertFalse(bench_hooks._stage_error(result), result)
        self.assertEqual((result["runs"], result["stage_rows"]), (2, 2))

    def test_no_rows_and_incomplete_counts_are_not_measurements(self):
        for n, rows in [(0, 0), (4, 2)]:
            result = dict(_stage_res(load=3), runs=n, stage_rows=rows)
            self.assertFalse(bench_hooks.stage_ok(result, 1000)[0])


class LoadedBench(unittest.TestCase):
    """T-5730: no stress jobs on the regular test path. The CLI is the only opt-in for actual contention."""

    @staticmethod
    def result(p99=50):
        return dict(_stage_res(), wall={"p50": 20, "p99": p99}, runs=10, stage_rows=10)

    def test_loaded_bench_checks_wall_p99_even_at_high_pressure(self):
        for p99, ok in [(1000, True), (1001, False), (float("nan"), False), (0, False)]:
            result = dict(self.result(p99), load=3, pressure=70)
            self.assertEqual(bench_hooks.loaded_ok(result)[0], ok)
        for fields in (dict(runs=0), dict(stage_rows=9), dict(error="timeout")):
            self.assertFalse(bench_hooks.loaded_ok(dict(self.result(), **fields))[0])

    def test_loaded_cli_keeps_all_workers_alive_until_measured_and_reaps_them(self):
        mock = unittest.mock
        workers = [mock.Mock() for _ in range(16)]
        for worker in workers:
            worker.poll.return_value = None
        with mock.patch.object(bench_hooks.subprocess, "Popen", side_effect=workers) as launch, \
                mock.patch.object(bench_hooks, "run_bench", side_effect=AssertionError("ordinary bench")), \
                mock.patch.object(bench_hooks, "stage_bench", return_value=self.result(1100)), \
                mock.patch.object(sys, "argv", ["bench_hooks.py", "--loaded", "--runs", "10", "--json"]), \
                mock.patch("builtins.print") as out:
            self.assertEqual(bench_hooks.main(), 1)
            result = json.loads(out.call_args.args[0])
        self.assertEqual((launch.call_count, result["loops"], result["wall"]["p50"]), (16, 16, 20))
        self.assertIn("p99", result["why"])
        for worker in workers:
            worker.terminate.assert_called_once()
            worker.wait.assert_called_once()

    def test_loaded_partial_launch_and_early_exit_never_leave_unchecked_load(self):
        mock = unittest.mock
        worker = mock.Mock()
        worker.poll.return_value = None
        with mock.patch.object(bench_hooks.subprocess, "Popen", side_effect=[worker, OSError("busy")]):
            with self.assertRaises(OSError):
                bench_hooks.loaded_bench(2, loops=2)
        worker.terminate.assert_called_once()
        worker.wait.assert_called_once()
        worker.poll.return_value = 0
        with mock.patch.object(bench_hooks.subprocess, "Popen", return_value=worker), \
                mock.patch.object(bench_hooks, "stage_bench", return_value=self.result()):
            self.assertFalse(bench_hooks.loaded_bench(10, loops=1)["ok"])

    def test_loaded_count_is_bounded_before_launch(self):
        with unittest.mock.patch.object(bench_hooks.subprocess, "Popen") as launch:
            for runs, loops in ((0, 1), (10000, 1), (2, 0), (2, 17)):
                with self.assertRaises(ValueError):
                    bench_hooks.loaded_bench(runs, loops)
            launch.assert_not_called()


class StageBench(unittest.TestCase):  # T-4780
    """The PreToolUse hook timed out (5 s, onFailure block) on short one-line commands while a merge train ran. Its
    own work is measured per stage, for 200 calls one after the other, beside a real `run.py` of test modules (started
    by the bench, stopped when the calls are done; no load of our own). The bound is on the hook's own stage clock
    (total p99 under a second) on a quiet machine and on the hook's CPU p99 on a busy one (stage_ok, T-4950); the wall
    figure is printed, never asserted."""

    def test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99(self):
        res = bench_hooks.stage_bench(runs=200, beside=["test_guard", "test_fast_equiv"])
        self.assertGreaterEqual(res["runs"], 50, "the test run ended before enough calls were made beside it")
        self.assertEqual(res["stage_rows"], res["runs"], "one stage row per counted call")
        # wall is recorded, not gated: on a loaded machine a fork's wait for a CPU says nothing about the hook's code
        print(f"T-4780 one-line hook beside test_guard + test_fast_equiv: wall p50/p99 {res['wall']['p50']}/"
              f"{res['wall']['p99']} ms, hook's own total p99 {res['stages']['total']['p99']} ms, CPU p99 "
              f"{res['cpu']['p99']} ms, load {res['load']}, pressure {res['pressure']}%")
        for k in ("start", "imports", "state", "parse", "check", "rules", "asks", "snapshot", "after"):
            self.assertIn(k, res["stages"])
        # the cause the numbers name: the Python start and imports, CPU-bound, not a wait in the guard (the p50 sum,
        # judged on a quiet machine only)
        ok, why = bench_hooks.stage_ok(res, 1000, sum_p50=50)
        self.assertTrue(ok, f"{why}: {res}")

    def test_the_bench_counts_only_calls_made_while_the_test_run_lived(self):
        res = bench_hooks.stage_bench(runs=3, beside=["test_nonexistent_module_4780"])  # run.py exits at once
        self.assertLessEqual(res["runs"], 3)
        self.assertEqual(res["stage_rows"], res["runs"])

    def test_the_nested_run_is_its_own_session_and_a_nested_slot_run(self):
        seen = {}
        real = bench_hooks.subprocess.Popen

        def popen(*a, **kw):  # subprocess.run goes through Popen too: keep the run.py one
            if any(str(x).endswith("run.py") for x in a[0]):
                seen.update(kw)
            return real(*a, **kw)
        with unittest.mock.patch.object(bench_hooks.subprocess, "Popen", popen):
            bench_hooks.stage_bench(runs=1, beside=["test_nonexistent_module_4780"])
        self.assertTrue(seen.get("start_new_session"), "its own session: the group can be stopped whole")
        self.assertEqual(seen["env"].get("SAMPO_SLOT"), "1", "nested: it never takes the machine's real test slots")

    def test_stopping_the_nested_run_stops_what_it_started_too(self):
        import signal
        import subprocess
        import sys
        import time
        code = ("import subprocess,sys,time\n"
                "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
                "print(p.pid, flush=True); time.sleep(120)")
        proc = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True, start_new_session=True)
        grand = int(proc.stdout.readline())
        bench_hooks._stop_group(proc)
        for _ in range(50):
            try:
                os.kill(grand, 0)
            except OSError:
                break
            time.sleep(0.1)
        else:
            os.kill(grand, signal.SIGKILL)
            self.fail("the grandchild outlived the group's stop")


class Modules(unittest.TestCase):  # T-3139
    def test_a_hook_run_records_the_plugin_files_its_process_imported(self):
        got = bench_hooks.hook_modules(only=lambda n: n == "Stop")
        self.assertEqual(list(got), ["Stop"])
        self.assertIn("plugin/lib/sampo/hooks.py", got["Stop"])
        self.assertTrue(all(f.startswith("plugin/") for f in got["Stop"]), got["Stop"])

    def test_a_hook_run_cut_short_under_load_is_measured_again(self):  # T-3187
        # T-3139's close (load ~30) saw one hook child end without its dump; both untimed runs of one attempt lost it,
        # and the empty map was taken as the answer. A fresh attempt decides; only a dump that never comes is empty
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as t:
            fake = os.path.join(t, "hook")
            with open(fake, "w", encoding="utf-8") as f:
                f.write("#!/usr/bin/env python3\n"
                        "import json, os, sys\n"
                        "n = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs')\n"
                        "c = int(open(n).read()) if os.path.exists(n) else 0\n"
                        "open(n, 'w').write(str(c + 1))\n"
                        "if c < 2:\n"
                        "    sys.exit(1)  # cut short: no dump\n"
                        "with open(os.environ['SAMPO_HOOK_MODULES'], 'a') as fh:\n"
                        "    fh.write(json.dumps(['plugin/lib/sampo/hooks.py']) + '\\n')\n")
            os.chmod(fake, 0o755)
            with mock.patch.object(bench_hooks, "HOOK", fake):
                got = bench_hooks.hook_modules(only=lambda n: n == "Stop")
        self.assertIn("plugin/lib/sampo/hooks.py", got["Stop"], "the first attempt's two runs both lost the dump")

    def test_the_hook_dumps_nothing_unless_asked(self):
        src = open(os.path.join(bench_hooks.HOOK), encoding="utf-8").read()
        self.assertIn("SAMPO_HOOK_MODULES", src)

    def test_the_hook_writes_only_under_the_temp_dir(self):
        import json
        import subprocess
        import shutil
        t = bench_hooks.fixed_tmp_dir()  # T-4780: a fixed temp root, whatever TMPDIR is
        try:
            ok = os.path.join(t, "ok.jsonl")
            subprocess.run([bench_hooks.HOOK, "Stop"], input="{}", text=True, capture_output=True,
                           env=dict(os.environ, SAMPO_HOOK_MODULES=ok))
            self.assertTrue(json.loads(open(ok).readline()))
            # T-4780: TMPDIR comes from the same environment as the path: pointing it at a folder changes nothing
            elsewhere = os.path.expanduser("~/.sampo-modules-tmpdir-test")
            os.makedirs(elsewhere, exist_ok=True)
            try:
                subprocess.run([bench_hooks.HOOK, "Stop"], input="{}", text=True, capture_output=True,
                               env=dict(os.environ, TMPDIR=elsewhere, SAMPO_HOOK_MODULES=os.path.join(elsewhere, "x.jsonl")))
                self.assertFalse(os.path.exists(os.path.join(elsewhere, "x.jsonl")), "TMPDIR is not honoured")
                link = os.path.join(t, "link.jsonl")
                os.symlink(os.path.join(elsewhere, "target.jsonl"), link)
                subprocess.run([bench_hooks.HOOK, "Stop"], input="{}", text=True, capture_output=True,
                               env=dict(os.environ, SAMPO_HOOK_MODULES=link))
                self.assertFalse(os.path.exists(os.path.join(elsewhere, "target.jsonl")), "a link is not followed")
            finally:
                shutil.rmtree(elsewhere, ignore_errors=True)
        finally:
            shutil.rmtree(t, ignore_errors=True)
        bad = os.path.expanduser("~/.sampo-modules-dump-test")
        subprocess.run([bench_hooks.HOOK, "Stop"], input="{}", text=True, capture_output=True,
                       env=dict(os.environ, SAMPO_HOOK_MODULES=bad))
        self.assertFalse(os.path.exists(bad))


# a meta path finder that notes the first importer of each heavy module: up to three frames outside importlib
WHO = """class _Who:
    def find_spec(self, name, path=None, target=None):
        if name in HEAVY and name not in first:
            f, at = sys._getframe(1), []
            while f and len(at) < 3:
                if "importlib" not in f.f_code.co_filename and "<frozen" not in f.f_code.co_filename:
                    at.append(f.f_code.co_filename.rsplit("/", 1)[-1] + ":" + str(f.f_lineno))
                f = f.f_back
            first[name] = "<".join(at)
        return None
sys.meta_path.insert(0, _Who())
"""


class HotPathImports(unittest.TestCase):  # T-3577
    """PreToolUse and PostToolUse run on every tool call of every agent: a Bash allow and an edit's PostToolUse load
    none of these (each costs a hook 0.5-3 ms of CPU; tempfile brings shutil and its compression modules)."""
    # threading is not listed: T-5731's watchdog (hooks._watch_hook) imports it on every PreToolUse by design, about 1.7 ms
    # (python3 -X importtime); a signal-based watchdog would need `signal`, which is listed, and re-enters the hook's writes
    HEAVY = ("tempfile", "shutil", "hashlib", "subprocess", "statistics", "socket", "bz2", "lzma",
             "random", "signal", "heapq", "string", "contextlib")

    def test_the_hot_events_load_no_heavy_module(self):
        # before Python 3.14 the stdlib's own ast imports contextlib, and the guard needs ast: only Sampo's imports count
        ours = [(name, kept) for name, got in self._loaded() if (kept := [m for m in got if not m.startswith("contextlib@ast.py:")])]
        self.assertEqual(ours, [], "these events loaded heavy modules")

    def test_the_measurement_sees_what_the_interpreter_itself_imports_at_start(self):
        # T-5762: the control. A cached batch run of run.py puts a recording venv's python3 first on PATH, and the hook's
        # `#!/usr/bin/env python3` starts under it: what that interpreter imports in its .pth is counted against the
        # hook ("PreToolUse:Bash loaded contextlib@?", never alone). A venv planted to import statistics shows here
        seen = self._loaded(plant="statistics")
        self.assertEqual(len(seen), 4, f"two events, two runs each: {seen}")
        self.assertTrue(all("statistics@?" in got for _, got in seen), f"the plant went unseen: {seen}")

    def test_message_display_skips_fix_window_and_loop_advice_dependencies(self):
        self.assertEqual(self._loaded(events=("MessageDisplay",), heavy=("hmac", "bisect"), bare=True), [])

    def test_prompt_without_a_goal_skips_the_goal_reader(self):
        self.assertEqual(self._loaded(events=("UserPromptSubmit",), heavy=("sampo.mandate",), bare=True), [])

    def test_ordinary_prompt_does_not_import_gate_or_job_dependencies(self):
        # T-14327. Recording a prompt still signs it. Only a real job needs a subprocess or a temp tree.
        heavy = ("tempfile", "shutil", "subprocess", "random")
        self.assertEqual(self._loaded(events=("UserPromptSubmit",), heavy=heavy, bare=True), [])

    def test_edit_reporting_defers_python_ownership_parsing(self):
        self.assertEqual(self._loaded(events=("PostToolUse",), heavy=("ast", "bisect"), bare=True), [])

    def test_session_end_needs_no_thread_management(self):
        import _thread
        if hasattr(_thread, "_local"):
            self.assertEqual(self._loaded(events=("SessionEnd",), heavy=("threading",), bare=True), [])

    def test_stop_with_a_task_in_hand_skips_merge_execution(self):
        self.assertEqual(self._loaded(events=("Stop",), heavy=("sampo.train",), bare=True), [])

    def test_stop_reads_machine_cpu_without_loading_the_dashboard(self):
        self.assertEqual(self._loaded(events=("Stop",), heavy=("sampo.board",), bare=True), [])

    def test_stop_skips_unused_goal_publish_and_command_dependencies(self):
        # The routine Stop reads autonomy and available skills, without rebuilding a profile or writing commands.
        heavy = ("sampo.mandate", "sampo.rune", "getpass", "shutil", "secrets")
        self.assertEqual(self._loaded(events=("Stop",), heavy=heavy, bare=True, warm_only=True), [])

    def test_stop_in_a_terminal_pane_skips_the_session_manager_dependencies(self):
        # T-14694: only a Stop with TMUX_PANE reaches session.record_stop, so a run started in a pane failed the test above
        self.assertEqual(self._loaded(events=("Stop",), heavy=("shutil", "secrets"), bare=True, warm_only=True,
                                      extra={"TMUX_PANE": "%99"}), [])

    def test_stop_skips_lane_reads_on_a_repeat_without_workers(self):
        # The first Stop still runs the full periodic checks, including disk and orphaned worktrees.
        self.assertEqual(self._loaded(events=("Stop",), heavy=("sampo.lanes",), bare=True, warm_only=True), [])

    def _loaded(self, plant=None, events=("PreToolUse:Bash", "PostToolUse"), heavy=None, bare=False, warm_only=False,
                extra=None):
        """The heavy modules each hot event's process had at exit (a list of the lines, [] when none); plant: a module
        a venv's .pth imports, whose python3 runs the hook. For direct hook costs, bare omits the coverage venv. extra:
        variables added to the hook's environment."""
        import json
        import site as site_mod
        import subprocess
        import tempfile
        with open(os.path.join(bench_hooks.HERE, "fixtures", "hook_payloads.json")) as f:
            fixtures = json.load(f)
        lines = []
        with tempfile.TemporaryDirectory() as t:
            repo, env = bench_hooks._scratch_project(t)
            if plant:
                real, d = os.path.realpath(sys.executable), os.path.join(t, "plant")
                lib = site_mod.getsitepackages([d])[0]
                os.makedirs(lib)
                os.makedirs(os.path.join(d, "bin"))
                os.symlink(real, os.path.join(d, "bin", "python3"))
                with open(os.path.join(d, "pyvenv.cfg"), "w") as f:
                    f.write(f"home = {os.path.dirname(real)}\ninclude-system-site-packages = true\n")
                with open(os.path.join(lib, "plant.pth"), "w") as f:
                    f.write(f"import {plant}\n")
                env["PATH"] = os.path.join(d, "bin") + os.pathsep + env.get("PATH", os.defpath)
            site, out = os.path.join(t, "site"), os.path.join(t, "loaded")
            os.makedirs(site)
            with open(os.path.join(site, "sitecustomize.py"), "w") as f:  # what the hook's process had at exit, each
                # with where it was first imported (the CI runner's macOS has only this message to go on)
                f.write(f"import atexit, sys\nHEAVY, first = {tuple(heavy or self.HEAVY)!r}, {{}}\n" + WHO
                        + f"atexit.register(lambda: open({out!r}, 'a').write("
                        f"' '.join(m + '@' + first.get(m, '?') for m in HEAVY if m in sys.modules) + '\\n'))\n")
            # hermetic: the security plugin's state (a machine's real findings) must not decide what a hot event loads
            env.update(PYTHONPATH=site, FOREMAN_NO_BACKGROUND="1", SECURITY_WARNINGS_STATE_DIR=os.path.join(t, "no-state"))
            env.update(extra or {})
            if bare:
                env["FOREMAN_HOST"] = "load=1,cpus=8,mem_mb=8000"
                env["PATH"] = os.pathsep.join(d for d in env.get("PATH", os.defpath).split(os.pathsep)
                                             if not os.path.isfile(os.path.join(d, "..", "pyvenv.cfg")))
            for name in events:
                event = name.split(":")[0]
                body = json.dumps(dict({"session_id": "lazy", "cwd": repo, "hook_event_name": event},
                                       **json.loads(json.dumps(fixtures[name]).replace("{cwd}", repo))))
                for iteration in range(2):  # a later run reads what the first one wrote
                    if os.path.exists(out):
                        os.remove(out)
                    r = subprocess.run([bench_hooks.HOOK, event], input=body, capture_output=True, text=True,
                                       env=env, cwd=repo, timeout=120)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertNotIn('"deny"', r.stdout)
                    with open(out) as f:
                        got = f.read().split()
                    if iteration or not warm_only:
                        lines.append((name, got))
        return [(name, got) for name, got in lines if got] if not plant else lines

    def test_core_finds_tempfiles_folder_and_makes_its_files_without_loading_it(self):
        import subprocess
        import tempfile
        code = ("import os, sys; sys.path.insert(0, sys.argv[1]); from sampo import core\n"
                "d = core.gettempdir(); fd, path = core.mkstemp(d, '.x.', '.tmp'); mode = os.fstat(fd).st_mode & 0o777\n"
                "os.close(fd); os.unlink(path)\n"
                "loaded = 'tempfile' in sys.modules; import tempfile\n"
                "print(loaded, d == tempfile.gettempdir(), os.path.dirname(path) == os.path.abspath(d), oct(mode))")
        with tempfile.TemporaryDirectory() as t:
            shut = os.path.join(t, "shut")
            os.makedirs(shut, mode=0o500)
            for tmpdir in (t, os.path.join(t, "missing"), shut):  # usable, absent, unwritable: the same answer
                env = {k: v for k, v in os.environ.items() if k not in ("TEMP", "TMP")}
                r = subprocess.run([sys.executable, "-c", code, os.path.join(bench_hooks.PLUGIN, "lib")],
                                   env=dict(env, TMPDIR=tmpdir), capture_output=True, text=True, cwd=t, timeout=60)
                self.assertEqual(r.stdout.split(), ["False", "True", "True", "0o600"], r.stderr)


class ActiveMemo(SampoTestCase):  # T-3577
    """A PostToolUse asked for the active task 4 times, each a scan of every brief (~30 ms at 88 active ones): within
    a hook run the scan is reused while the tasks folder is unchanged, and a write since shows at once."""

    def test_a_hook_run_scans_once_and_sees_a_write_made_since(self):
        from unittest import mock
        from sampo import core as c
        self.fm("init")
        p = c.find_project(self.repo)
        for i in range(3):
            self.fm("task", "new", f"t{i}", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        self.fm("focus", "T-0002")
        b = c.find_brief(p, "T-0003")
        b.meta.update(status="active", lane="/elsewhere")  # another lane's active task
        c.save_brief(p, b)
        tdir, old = os.path.join(p.dir, "tasks"), time.time() - 10
        os.utime(tdir, (old, old))  # settled: not written in the last 2 s
        self.addCleanup(setattr, c, "_ACTIVE_MEMO", None)
        c._ACTIVE_MEMO = {}  # what hooks.run sets
        with mock.patch.object(c, "_active_hits", wraps=c._active_hits) as scan:
            first = c.active_brief_fast(p)
            first.meta["mark"] = "a caller's change"
            again, there = c.active_brief_fast(p), c.active_brief_fast(p, "/elsewhere")
            self.assertEqual((first.id, again.id, there.id, scan.call_count), ("T-0002", "T-0002", "T-0003", 1))
            self.assertNotIn("mark", again.meta, "each caller gets its own copy")
            b = c.find_brief(p, "T-0002")
            b.meta["status"] = "done"
            c.save_brief(p, b)  # the folder's times move
            self.assertIsNone(c.active_brief_fast(p))
            self.assertIsNone(c.active_brief_fast(p))
            self.assertEqual(scan.call_count, 3, "a folder written in the last 2 s is scanned each time")
        c._ACTIVE_MEMO = None
        self.assertIsNone(c.active_brief_fast(p), "outside a hook run: no memo")


class Watchdog(unittest.TestCase):  # T-8246: the marker fires just short of the harness's 20 s kill, not at 4.5 s
    def setUp(self):
        # Arming even a stubbed timer first sweeps old markers.
        state = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(unittest.mock.patch.dict(os.environ, FOREMAN_STATE=state))

    def test_the_watchdog_fires_near_the_harness_kill_not_at_the_old_4_5_s(self):
        from sampo import hooks
        self.assertGreaterEqual(hooks.HOOK_WATCH_S, 15, "a call that answers in 5-15 s writes and removes a marker")
        self.assertLess(hooks.HOOK_WATCH_S, 20, "it must fire before the harness kills the hook at 20 s")
        hooks._watch_hook("{}")  # no origin: the delay is the full HOOK_WATCH_S
        try:
            self.assertEqual(hooks._WATCH["timer"].interval, hooks.HOOK_WATCH_S)
        finally:
            hooks._unwatch_hook()

    def test_a_call_still_running_past_the_threshold_gets_its_row_from_the_real_timer(self):  # T-8316 review
        import threading
        from sampo import hooks
        fired, saved = threading.Event(), hooks._hook_killed
        hooks._hook_killed = lambda raw, lock: fired.set()  # the timer's body, stubbed: only that it runs is measured
        saved_s, saved_o = hooks.HOOK_WATCH_S, hooks._TIMING.pop("origin", None)  # no origin: the delay is the full s
        hooks.HOOK_WATCH_S = 0.05
        try:
            hooks._watch_hook("{}")
            self.assertTrue(fired.wait(5), "the armed timer never fired past HOOK_WATCH_S")
        finally:
            hooks.HOOK_WATCH_S = saved_s
            hooks._hook_killed = saved
            hooks._unwatch_hook()
            if saved_o is not None:
                hooks._TIMING["origin"] = saved_o

    def test_a_call_that_answers_before_the_threshold_never_fires(self):  # T-8316 review
        import threading
        from sampo import hooks
        fired, saved = threading.Event(), hooks._hook_killed
        hooks._hook_killed = lambda raw, lock: fired.set()
        saved_s, saved_o = hooks.HOOK_WATCH_S, hooks._TIMING.pop("origin", None)
        hooks.HOOK_WATCH_S = 0.5
        try:
            hooks._watch_hook("{}")
            hooks._unwatch_hook()  # the hook answered first: its timer is cancelled
            self.assertFalse(fired.wait(1.0), "a call that answered still wrote its hook_timeout row")
        finally:
            hooks.HOOK_WATCH_S = saved_s
            hooks._hook_killed = saved
            if saved_o is not None:
                hooks._TIMING["origin"] = saved_o


class BenchRetry(unittest.TestCase):  # T-9449: an over-budget hook is measured once more before it fails
    def _measure(self, *oks):
        readings = [({"ok": ok, "p95": 300.0 if not ok else 90.0}, [1.0]) for ok in oks]
        return unittest.mock.Mock(side_effect=readings)

    def test_a_one_off_spike_passes_on_the_second_reading_and_says_so(self):
        m = self._measure(False, True)
        row, _ = bench_hooks.judged_with_retry(m)
        self.assertTrue(row["ok"])
        self.assertTrue(row["retried"])
        self.assertEqual(row["first_p95"], 300.0)
        self.assertEqual(m.call_count, 2)

    def test_a_real_regression_is_over_budget_twice_and_still_fails(self):
        m = self._measure(False, False)
        row, _ = bench_hooks.judged_with_retry(m)
        self.assertFalse(row["ok"])
        self.assertTrue(row["retried"])
        self.assertEqual(m.call_count, 2)

    def test_a_hook_within_budget_is_measured_once(self):
        m = self._measure(True)
        row, _ = bench_hooks.judged_with_retry(m)
        self.assertTrue(row["ok"])
        self.assertNotIn("retried", row)
        self.assertEqual(m.call_count, 1)


class InjectionSizes(unittest.TestCase):  # T-2533: the per-call notes of a tool call's hooks, beside the session's
    KEYS = ("SessionStart", "UserPromptSubmit", "PreToolUse:Bash", "PostToolUse:Read", "PostToolUse:Bash")
    PARTS = ("UserPromptSubmit note", "UserPromptSubmit line")  # measured apart, each against its own limit (T-4169)

    def test_injection_sizes_report_per_call_notes(self):
        with unittest.mock.patch.object(bench_hooks, "HOOK", os.path.join(bench_hooks.PLUGIN, "no-such-hook")):
            missing = bench_hooks.injection_sizes()  # a hook that can't start measures 0 for every key
        self.assertEqual(missing, {k: 0 for k in self.KEYS})
        got = bench_hooks.injection_sizes()
        self.assertEqual(sorted(got), sorted(self.KEYS + self.PARTS))
        self.assertTrue(all(isinstance(v, int) and v >= 0 for v in got.values()), got)


if __name__ == "__main__":
    unittest.main()
