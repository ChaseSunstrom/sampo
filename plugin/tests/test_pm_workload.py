"""Size a whole verification from its own timings and effective concurrency without starting tests."""
# map-links: plugin/lib/sampo/lanes.py plugin/tests/run.py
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
                mock.patch.object(c, "_memory_short", return_value="low memory") as mem:
            self.assertEqual(lanes._pm_pressure(), "low memory")
            scan.assert_not_called()
            mem.return_value = None
            self.assertIn("app", lanes._pm_pressure())
            scan.assert_called_once_with([rule])
            app["override"] = "unlimited"
            self.assertIsNone(lanes._pm_pressure())
            self.assertEqual(scan.call_count, 1)
            mem.return_value = "memory full"
            self.assertEqual(lanes._pm_pressure(), "memory full")

    def test_stop_before_launch_or_during_a_real_strict_probe_has_no_test_verdict(self):
        from types import SimpleNamespace
        sha = "2" * 40
        tree = "4" * 40
        p = SimpleNamespace(dir="ignored")
        for active in (True, False):
            with self.subTest(active=active), mock.patch.object(lanes, "_pm_strict_landing", return_value=True), \
                    mock.patch.object(lanes, "_pm_pressure", side_effect=["busy"] if active else [None, "busy"]), \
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
        self.assertEqual(self.limit(self.command + " -j 1"), 13500)
        self.assertIn(self.limit(), [6750, 13500])  # one or two available CPUs
        self.assertEqual(self.limit("SAMPO_CACHE_FULL=1 " + self.command), self.limit())

    def test_removing_the_timed_cases_restores_the_minimum_even_if_the_file_survives(self):
        cmd = self.command + " -j 1"
        self.assertEqual(self.limit(cmd), 13500)
        (self.root / "plugin/tests/test_example.py").write_text("raise AssertionError('no import')\n")
        self.assertEqual(self.limit(cmd), 3600)

    def test_cold_whole_run_uses_the_class_count_without_importing_the_suite(self):
        module = self.root / "plugin/tests/test_example.py"
        module.write_text("raise AssertionError('do not import')\n" +
                          "".join(f"class Example{i}(object): pass\n" for i in range(3000)))
        times = Path(self.env["FM_TEST_TIMES"])
        times.write_text("{}")
        self.assertEqual(self.limit(self.command + " -j 2"), 9000)
        self.assertEqual(self.limit(self.command + " -j 1"), 18000)
        times.write_text(json.dumps({"test_example.Example0": 0.01}))
        self.assertGreater(self.limit(self.command + " -j 2"), 8900, "one tiny class cannot represent the rest")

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
