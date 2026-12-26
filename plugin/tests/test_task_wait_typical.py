"""T-5230. Background evidence wait times use the command's passing history."""
# map-links: plugin/lib/sampo/cli.py, plugin/lib/sampo/selfcheck.py
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import time
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c, selfcheck as sc


class EvidenceTime(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = json.loads(self.fm("task", "new", "Time an evidence check", "--type", "PERFORMANCE",
                                     "--tier", "S", "--ac", "works :: true", "--step", "measure", "--json").stdout)["id"]
        self.root = Path(cli._bg_dir(self.p, self.tid))
        self.root.mkdir(parents=True)
        self.now = time.time()
        self.cmd = "python3 -m unittest test_proof"

    def plant(self, key=1, age=180):
        path = self.root / f"{key}.json"
        path.write_text(json.dumps(dict(pid=os.getpid(), start=cli._bg_start(os.getpid()), step=key, cmd=self.cmd,
                                        started=self.now - age)))
        return path

    def history(self):
        for s in (90, 110, 100):
            c.log_event(self.p, "evidence", task=self.tid, data=dict(cmd=self.cmd, result="exit 0", s=s))
        c.log_event(self.p, "check_run", data=dict(results=[dict(cmd=self.cmd, exit=1, s=9)]))

    def read_wait(self, as_json=False):
        args = argparse.Namespace(id=self.tid, timeout=0, json=as_json)
        with mock.patch.object(time, "time", return_value=self.now), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.task_wait(self.p, args), 124)
        return out.getvalue()

    def test_no_history_prints_elapsed_only(self):
        self.plant()
        line = self.read_wait()
        self.assertIn("180 s so far", line)
        self.assertNotIn("typical", line)
        self.assertNotIn("stop", line)
        self.assertNotIn(".log", line)

    def test_past_both_bounds_names_the_log_and_stop_method_without_claiming_the_run(self):
        self.history()
        original = self.plant()
        before = original.read_bytes()
        line = self.read_wait()
        for item in ("180 s so far", "typical 100 s", "past its usual time", str(self.root / "1.log"),
                     "stop", str(os.getpid())):
            self.assertIn(item, line)
        self.assertEqual(original.read_bytes(), before)
        got = json.loads(self.read_wait(True))
        self.assertEqual((got["done"], got["pending"]), ([], 1))
        self.assertEqual(got["running"][0]["typical_s"], 100)
        self.assertTrue(got["running"][0]["late"])

    def test_only_strictly_past_both_limits_is_late_and_one_history_read_per_command(self):
        self.history()
        self.plant(1, 160)
        self.plant(2, 130)
        with mock.patch.object(sc, "typical_of", wraps=sc.typical_of) as typical:
            line = self.read_wait()
        self.assertEqual(typical.call_count, 1)
        self.assertEqual(line.count("typical 100 s"), 2)
        self.assertNotIn("past its usual", line)
        self.assertNotIn(".log", line)
