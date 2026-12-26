"""T-4309. One content cache and one failure record across linked checkouts."""
# map-links: plugin/lib/sampo/core.py plugin/lib/sampo/measure.py plugin/tests/run.py plugin/lib/sampo/train.py plugin/lib/sampo/release.py
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from helpers import ForemanTestCase
from test_run_cache import MON, git, outer
from sampo import core as c, lanes, measure, release, train

CMD = "python3 plugin/tests/run.py"


class LinkedReceipts(ForemanTestCase):
    RUNS_TEST_RUNNER = True

    def setUp(self):
        super().setUp()
        self.repo = Path(self.repo)
        self.tests = self.repo / "plugin/tests"
        self.tests.mkdir(parents=True)
        for name in ("run.py", "runcover.py"):
            shutil.copy(Path(__file__).with_name(name), self.tests / name)
        self.enterContext(mock.patch.dict(os.environ, XDG_CACHE_HOME=str(Path(self.tmp, "cache"))))

    def linked(self):
        git(self.repo, "add", "plugin")
        git(self.repo, "commit", "-qm", "small suite")
        lane = Path(self.tmp, "lane")
        git(self.repo, "worktree", "add", "--detach", str(lane), "HEAD")
        self.assertEqual(measure.runs_folder(lane), measure.runs_folder(self.repo))
        return lane

    def suite(self, where, stamp, *modules, origin='builder'):
        return subprocess.run([sys.executable, "plugin/tests/run.py", *modules], cwd=where,
                              env=outer(SAMPO_TEST_RUN_ID=stamp, SAMPO_RUN_ORIGIN=origin, FOREMAN_SLOTS="0"), text=True,
                              timeout=60, capture_output=True)

    def test_train_ship_and_verify_read_the_first_failure_without_starting_the_runner_again(self):
        # The standalone runner deliberately suppresses tracebacks without a local redactor.
        shutil.copy(Path(__file__).with_name("_run_sampo.py"), self.tests)
        lib = self.repo / "plugin/lib/sampo"
        lib.mkdir(parents=True)
        (lib / "__init__.py").write_text("")
        (lib / "core.py").write_text("def redact(s): return s if 'original failure' in s else ''\n")
        (self.tests / "test_bug.py").write_text("import unittest\nclass Math(unittest.TestCase):\n"
                                                "    def test_one(self): self.fail('original failure')\n")
        lane = self.linked()
        first = self.suite(lane, "first", "test_bug")
        self.assertEqual(first.returncode, 1, first.stderr)
        self.assertIn("original failure", first.stderr)
        folder = Path(measure.runs_folder(self.repo))
        row = c.run_record(lane, CMD, "first")
        self.assertIsNotNone(row)
        self.assertEqual(row["failed"][0]["class"], "test_bug.Math")
        (folder / ("9" * 20 + "-123.json")).write_text("{")
        other = {"run_id": "another", "ok": True}
        (folder / ("8" * 20 + "-123.json")).write_text(json.dumps(other))
        with mock.patch.object(subprocess, "run", side_effect=AssertionError("started a second runner")):
            info = train._first_failures(lane, CMD, "first")
            self.assertIn("test_bug.Math", info, (info, row["failed"]))
            self.assertIn("original failure", info["test_bug.Math"][0][1])
            self.assertIn("original failure", release._red_tests(self.repo, "", CMD, "first")[0][2])
            self.assertIn("original failure", lanes._pm_failure_details(lane, CMD, "first")["first_failures"][0])
            self.assertIsNone(c.run_record(lane, CMD, "missing"))

    @unittest.skipUnless(MON, "function tracing requires sys.monitoring")
    def test_builder_and_land_share_unchanged_functions_but_shipping_still_runs_the_whole_suite(self):
        hub = self.tests / "hub.py"
        hub.write_text("def left(): return 10\n\ndef right(): return 20\n")
        for side in ("left", "right"):
            (self.tests / f"test_{side}.py").write_text(
                "import unittest, hub\nclass Read(unittest.TestCase):\n"
                f"    def test_value(self): self.assertGreater(hub.{side}(), 0)\n")
        lane = self.linked()
        run = self.suite(self.repo, "builder", "test_left", "test_right")
        self.assertEqual(run.returncode, 0, run.stderr)
        changed = lane / "plugin/tests/hub.py"
        changed.write_text(hub.read_text().replace("return 10", "return 101"))
        result = self.suite(lane, "train", origin="land")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = c.run_record(lane, CMD, "train")
        self.assertEqual((row["ran"], row["cached"], row["reused"]), (1, 1, ["test_right.Read"]), result.stderr)
        result = self.suite(lane, "ship", origin="ship")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = c.run_record(lane, CMD, "ship")
        self.assertEqual((row["ran"], row["cached"], row["whole"]), (2, 0, True))

    def test_unrelated_record_from_a_legacy_lookup_is_never_used(self):
        for stamp in ("different", ""):
            (self.tests / "run.py").write_text(
                "import json\nflags = ['--last', '--run-id']\nprint(json.dumps(" +
                repr({"ok": False, "failed": [{"class": "Wrong"}], "run_id": stamp}) + "))\n")
            self.assertIsNone(c.run_record(self.repo, CMD, "wanted"))
