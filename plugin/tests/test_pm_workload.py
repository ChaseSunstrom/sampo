"""Size a whole verification from its own timings and effective concurrency without starting tests."""
# map-links: plugin/lib/sampo/lanes.py plugin/tests/run.py
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

import helpers  # makes the local sampo package importable

from sampo import core as c
from sampo import lanes


class RuntimePressure(unittest.TestCase):
    def test_memory_and_configured_apps_yield_without_changing_app_controls(self):
        from sampo import cpu
        rule = {"match": "game", "name": "game", "pct": 15}
        app = {"rules": [rule]}
        with mock.patch.object(cpu, "_app_state", return_value=("path", {}, app)), \
                mock.patch.object(cpu, "app_scan", return_value=(15, {}, ["game"])) as scan, \
                mock.patch.object(c, "_memory_short", return_value=None) as mem, contextlib.redirect_stderr(io.StringIO()):
            look = lanes._pm_pressure_watch()
            with self.assertRaisesRegex(lanes._PmPressure, "app"):  # at once, at the first look
                look()
            scan.assert_called_once_with([rule])
            app["override"] = "unlimited"
            self.assertFalse(look())
            self.assertEqual(scan.call_count, 1)
            mem.return_value = "memory full"
            self.assertTrue(look(), "short memory alone waits")

    def test_stop_before_launch_or_during_a_real_strict_probe_has_no_test_verdict(self):
        from types import SimpleNamespace
        sha = "2" * 40
        tree = "4" * 40
        p = SimpleNamespace(dir="ignored")
        for active in (True, False):
            with self.subTest(active=active), mock.patch.object(lanes, "_pm_strict_landing", return_value=True), \
                    mock.patch.object(lanes, "_pm_app_busy", side_effect=["busy"] if active else [None, "busy"]), \
                    mock.patch.object(c, "_memory_short", return_value=None), \
                    mock.patch.object(lanes, "cpu_env", return_value={}), \
                    mock.patch.object(lanes, "_pm_suite_limit", return_value=3600), \
                    mock.patch.object(lanes, "_git", return_value=SimpleNamespace(stdout=tree, returncode=0)), \
                    mock.patch.object(c, "_git_head", return_value=sha), mock.patch.object(c, "run_command") as run, \
                    mock.patch.object(c, "log_event") as log, mock.patch.dict(os.environ):
                os.environ.pop("FM_POSTMERGE_CMD", None)
                def launched(*args, **kw):
                    self.assertLessEqual(kw["watch_every"], 5)
                    with self.assertRaises(c.VerifyInterrupted) as stopped:
                        kw["watch"]()
                    raise stopped.exception
                run.side_effect = launched
                with self.assertRaises(lanes._PmEnded):
                    lanes._pm_first_run(p, "tree", sha, "python3 plugin/tests/run.py", 3600, {})
                self.assertEqual(run.call_count, int(not active))
                self.assertFalse(any(a.args[1] == "postmerge_first_failure" for a in log.call_args_list))

    def suite(self, before, during):
        """A strict suite on a fake host and clock: the memory readings before its start, then those while it runs, one
        every PM_WATCH_S. Returns (what ended it or None, the readings it took, stderr, whether it started)."""
        from types import SimpleNamespace
        now, left, err, began = [1000.0], [*before, *during], io.StringIO(), []
        tree = "4" * 40

        def reading(**_):
            return left.pop(0) if left else None

        def launched(*args, **kw):
            began.append(True)
            for _ in during:
                now[0] += kw["watch_every"]
                kw["watch"]()
            return 1, "red"
        taken = len(left)
        with mock.patch.object(lanes, "_pm_strict_landing", return_value=True), \
                mock.patch.object(lanes, "_pm_app_busy", return_value=None), \
                mock.patch.object(c, "_memory_short", side_effect=reading), \
                mock.patch.object(lanes.time, "monotonic", side_effect=lambda: now[0]), \
                mock.patch.object(lanes.time, "sleep", side_effect=lambda s: now.__setitem__(0, now[0] + s)), \
                mock.patch.object(lanes, "cpu_env", return_value={}), \
                mock.patch.object(lanes, "_pm_suite_limit", return_value=3600), \
                mock.patch.object(lanes, "_git", return_value=SimpleNamespace(stdout=tree, returncode=0)), \
                mock.patch.object(lanes, "_pm_failure_details", return_value={}), \
                mock.patch.object(c, "_git_head", return_value="2" * 40), mock.patch.object(c, "log_event"), \
                mock.patch.object(c, "run_command", side_effect=launched), mock.patch.dict(os.environ), \
                contextlib.redirect_stderr(err):
            os.environ.pop("FM_POSTMERGE_CMD", None)
            try:
                lanes._pm_first_run(SimpleNamespace(dir="ignored"), "tree", "2" * 40, "python3 plugin/tests/run.py", 3600, {})
                end = None
            except lanes._PmEnded as e:
                end = str(e)
        return end, taken - len(left), err.getvalue(), bool(began)

    def test_one_short_reading_ends_no_run_of_hours_and_sixty_seconds_of_them_do(self):  # T-16030
        short = "the host is short of memory (5000 MB available, floor 6144 MB)"
        full = int(lanes.PM_PRESSURE_LASTS_S / lanes.PM_WATCH_S)
        end, _, err, began = self.suite([None], [None, short, None, None])
        self.assertEqual((end, began), (None, True), "two builds at their peak for three seconds")
        self.assertEqual(err.count("the run ends only if that lasts 60 s"), 1)
        # 57 s, a good reading, 57 s again: never 60 s in a row
        end, _, err, _ = self.suite([None], [short] * full + [None] + [short] * full)
        self.assertIsNone(end)
        self.assertEqual(err.count("the run ends only if that lasts"), 1, "said once, not every three seconds")
        end, took, _, _ = self.suite([None], [short] * (full + 5))
        self.assertIn("5000 MB available", end)
        self.assertIn("at every reading for 60 s", end)
        self.assertEqual(took, 1 + full + 1, "ended at the reading that made it 60 s, not later")

    def test_an_app_that_cannot_be_checked_ends_a_run_only_when_that_lasts(self):  # T-16048: one unreadable process ended a check of three hours
        from sampo import cpu
        now, unread = [1000.0], ValueError("'utf-8' codec can't decode byte 0xff")
        steps = int(lanes.PM_PRESSURE_LASTS_S / lanes.PM_WATCH_S)
        with mock.patch.object(cpu, "_app_state", return_value=("path", {}, {"rules": [{"match": "game", "pct": 15}]})), \
                mock.patch.object(cpu, "app_scan", side_effect=unread) as scan, \
                mock.patch.object(c, "_memory_short", return_value=None), \
                mock.patch.object(lanes.time, "monotonic", side_effect=lambda: now[0]), contextlib.redirect_stderr(io.StringIO()):
            look = lanes._pm_pressure_watch()
            for _ in range(2):  # 57 s without an answer, then one: the count starts anew
                scan.side_effect = unread
                for _ in range(steps):
                    self.assertTrue(look())
                    now[0] += lanes.PM_WATCH_S
                scan.side_effect, scan.return_value = None, (None, {}, [])
                self.assertFalse(look())
            scan.side_effect = unread
            with self.assertRaisesRegex(lanes._PmPressure, "cannot check the foreground app reservation, at every reading for 60 s"):
                for _ in range(steps + 1):
                    look()
                    now[0] += lanes.PM_WATCH_S

    def test_short_memory_at_the_start_waits_for_a_good_reading_and_gives_up_after_sixty_seconds(self):  # T-16030
        end, _, _, began = self.suite(["short of memory"] * 4 + [None], [None])
        self.assertEqual((end, began), (None, True))
        end, _, _, began = self.suite(["short of memory"] * 40, [None])
        self.assertIn("at every reading for 60 s", end)
        self.assertFalse(began)


class Workload(unittest.TestCase):
    command = "python3 plugin/tests/run.py"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        folder = self.root / "plugin" / "tests"
        folder.mkdir(parents=True)
        shutil.copyfile(Path(__file__).with_name("run.py"), folder / "run.py")
        # Whole-suite estimates use live declarations. Orphan timings in an
        # otherwise empty module are correctly ignored as deleted jobs.
        (folder / "test_example.py").write_text(
            "raise AssertionError('estimates never import tests')\n"
            "import unittest\n"
            "class First(unittest.TestCase):\n"
            "    def test_first(self): pass\n"
            "class Second(unittest.TestCase):\n"
            "    def test_case(self): pass\n")
        times = self.root / "times.json"
        times.write_text(json.dumps({"test_example.First": 6000, "test_example.Second.test_case": 3000,
                                     "test_missing.Deleted": 90000}))
        self.env = dict(os.environ, FM_TEST_TIMES=str(times), SAMPO_SLOTS="2")
        patch = mock.patch.object(c, "load_scaled", side_effect=lambda s: s)
        patch.start()
        self.addCleanup(patch.stop)

    def limit(self, cmd=None):
        return lanes._pm_suite_limit(str(self.root), cmd or self.command, self.env)

    def test_uses_recorded_work_per_worker_and_respects_lower_job_count(self):
        self.assertEqual(self.limit(self.command + " -j 1"), 40500)  # 9000 s of work: 3 times it, then SIZED_MARGIN
        self.assertIn(self.limit(), [20250, 40500])  # one or two available CPUs
        self.assertEqual(self.limit("SAMPO_CACHE_FULL=1 " + self.command), self.limit())

    def test_a_low_load_at_the_start_does_not_shorten_the_whole_suites_limit(self):  # T-16033
        for factor in (1, 2, 30):  # the load as the run starts; load_scaled is what reads it
            with self.subTest(factor=factor), mock.patch.object(c, "load_scaled", side_effect=lambda s: s * factor):
                self.assertEqual(self.limit(self.command + " -j 1"), 40500)

    def test_removing_the_timed_cases_restores_the_minimum_even_if_the_file_survives(self):
        cmd = self.command + " -j 1"
        self.assertEqual(self.limit(cmd), 40500)
        (self.root / "plugin/tests/test_example.py").write_text("raise AssertionError('no import')\n")
        self.assertEqual(self.limit(cmd), 3600)

    def test_cold_whole_run_uses_the_class_count_without_importing_the_suite(self):
        module = self.root / "plugin/tests/test_example.py"
        module.write_text("raise AssertionError('do not import')\n" +
                          "".join(f"class Example{i}(object): pass\n" for i in range(3000)))
        times = Path(self.env["FM_TEST_TIMES"])
        times.write_text("{}")
        self.assertEqual(self.limit(self.command + " -j 2"), 27000)
        self.assertEqual(self.limit(self.command + " -j 1"), 54000)
        times.write_text(json.dumps({"test_example.Example0": 0.01}))
        self.assertGreater(self.limit(self.command + " -j 2"), 26700, "one tiny class cannot represent the rest")

    def test_cap_and_missing_or_bad_timings(self):
        for seconds, want in ((None, 3600), (0, 3600), (float("nan"), 3600), (999999, 86400)):
            with self.subTest(seconds=seconds):
                Path(self.env["FM_TEST_TIMES"]).write_text(json.dumps({"test_example.First": seconds}))
                self.assertEqual(self.limit(), want)

    def test_never_start_a_custom_command_or_an_older_runner_for_sizing(self):
        (self.root / "plugin/tests/run.py").write_text("open('ran', 'w').close()\n")
        for command in [self.command, "touch ran", self.command + " && touch ran", self.command + " test_example"]:
            self.assertEqual(self.limit(command), 3600)
            self.assertFalse((self.root / "ran").exists())


class ResumeTree(unittest.TestCase):  # T-16033: only the strict check of the whole suite asks run.py to go on after a cut
    def env_of(self, strict=True, cmd="python3 plugin/tests/run.py", override=None):
        """The environment the run got, started from a process that already had the variable."""
        from types import SimpleNamespace
        tree, sha, got = "4" * 40, "2" * 40, []

        def launched(*args, **kw):
            got.append(kw["env"])
            return 1, "red"
        inherited = {"SAMPO_RESUME_TREE": "9" * 40, "FOREMAN_RESUME_TREE": "9" * 40}
        with mock.patch.object(lanes, "_pm_strict_landing", return_value=strict), \
                mock.patch.object(lanes, "_pm_app_busy", return_value=None), \
                mock.patch.object(c, "_memory_short", return_value=None), \
                mock.patch.object(lanes, "cpu_env", return_value=dict(inherited)), \
                mock.patch.object(lanes, "_pm_suite_limit", return_value=3600), \
                mock.patch.object(lanes, "_git", return_value=SimpleNamespace(stdout=tree, returncode=0)), \
                mock.patch.object(lanes, "_pm_failure_details", return_value={}), \
                mock.patch.object(c, "_git_head", return_value=sha), mock.patch.object(c, "log_event"), \
                mock.patch.object(c, "run_command", side_effect=launched), mock.patch.dict(os.environ):
            os.environ.pop("FM_POSTMERGE_CMD", None)
            if override:
                os.environ["FM_POSTMERGE_CMD"] = override
            lanes._pm_first_run(SimpleNamespace(dir="ignored"), "tree", sha, cmd, 3600, {})
        return {k: v for k, v in got[0].items() if k.endswith("_RESUME_TREE")}

    def test_the_strict_native_run_names_its_tree_and_nothing_else_passes_the_variable_on(self):
        self.assertEqual(self.env_of(), {"SAMPO_RESUME_TREE": "4" * 40})
        self.assertEqual(self.env_of(strict=False), {})
        self.assertEqual(self.env_of(cmd="SAMPO_CACHE_FULL=1 python3 plugin/tests/run.py"), {})
        self.assertEqual(self.env_of(override="make check"), {})
