"""The CPU target has its own reader and unit. The landing measures keep theirs."""
import json
import unittest
from pathlib import Path
import time
from unittest import mock

from helpers import ForemanTestCase
from sampo import measure
from test_cpu_forecast import seed


class MeasureCpu(ForemanTestCase):
    def test_no_samples_fails_and_percent_uses_unrounded_value(self):
        self.fm("init")
        def read(*args):
            return self.fm("measure", "cpu-at-100", "--window", "1", "--json", *args, check=False)
        missing = read()
        self.assertEqual(missing.returncode, 1, missing.stderr)
        self.assertIsNone(json.loads(missing.stdout)["median"])
        seed(Path(self.home, "state"), int(time.time()) - 10)
        over = read("--max", "0.1")
        self.assertEqual(over.returncode, 1, over.stderr)
        got = json.loads(over.stdout)
        self.assertEqual(got["unit"], "% of machine")
        self.assertAlmostEqual(got["median"], round(13072 / 11520, 2), places=2)
        ok = read("--max", "1.2")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("% of machine", self.fm("measure", "cpu-at-100").stdout)

    def test_minutes_still_use_the_ledger(self):
        for name in ("accept-to-live", "accept-to-pushed"):
            with mock.patch.object(measure, "_events", return_value=([], 1, "")) as reader:
                measure.read(None, name, 1)
            reader.assert_called_once()
            self.assertEqual(measure._unit(name), ("min", 60.0))


class StatusLineDate(unittest.TestCase):
    """J-12 (T-7149): the status line's CPU trend is cached from the last self-check, so it names the day it was taken."""

    def test_status_line_names_the_day_its_values_were_taken(self):
        taken = 1766275200.0  # 2025-12-21 00:00 UTC
        values = {"cpu_line": "CPU per lane 25 core-min, trend up", "cpu_at": taken}
        with mock.patch.object(measure.targets, "_values", return_value=values):
            line = measure.status_line(None)
        self.assertEqual(line, "CPU per lane 25 core-min, trend up (as of 2025-12-21)")

    def test_no_line_stays_none(self):
        with mock.patch.object(measure.targets, "_values", return_value={}):
            self.assertIsNone(measure.status_line(None))
