"""T-5222. Exercise the measure CLI and its shared reader against a private steer book."""
# map-links: plugin/lib/sampo/measure.py plugin/lib/sampo/steermeter.py
import json
import os
import time
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, measure, steermeter


class SteerMeasures(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = int(time.time())

    def seed(self, rows):
        with open(os.path.join(self.p.dir, steermeter.STEERS), "w") as book:
            for uid, days, avoidable, unread in rows:
                row = dict(session="s", uuid=str(uid), at=c.iso(self.now - days * measure.DAY),
                           avoidable=avoidable, unread=unread, text=f"private steer {uid}")
                print(json.dumps(row), file=book)
            print('{"session":', file=book)

    def test_avoidable_steers_rate_uses_clean_rows_and_compares_before_rounding(self):
        self.seed([(1, 9, True, False), (2, 2, True, False), (2, 2, True, False),
                   (3, 1, False, False), (4, 1, True, True), (5, -1, True, False)])
        got = self.fm("measure", "avoidable-steers", "--window", "7", "--max", "0.14", "--json", check=False)
        self.assertEqual(got.returncode, 1)
        data = json.loads(got.stdout)
        self.assertEqual((data["median"], data["unit"], data["verdict"]), (0.14, "avoidable steers per day", "misses --max 0.14"))
        self.assertNotIn("private steer", got.stdout)
        line = self.fm("measure", "avoidable-steers", "--window", "7", "--max", "0.15").stdout
        self.assertIn("0.142857 avoidable steers per day", line)
        self.assertNotIn("tick", line)

    def test_avoidable_steers_change_uses_signed_bounds(self):
        self.seed([(1, 11, True, False), (2, 9, True, False), (3, 1, True, False)])
        args = ("measure", "avoidable-steers-change", "--window", "7")
        data = self.fm_json(*args, "--max", "-0.1")
        self.assertEqual((data["median"], data["unit"]), (-0.14, "avoidable steers per day"))
        miss = self.fm(*args, "--min", "-0.1", check=False)
        self.assertEqual(miss.returncode, 1)
        self.assertIn("misses --min -0.1", miss.stdout)

    def test_adjacent_half_open_windows_use_one_snapshot_and_no_ledger_read(self):
        self.seed([(1, 1, True, False), (2, 0.75, True, False), (3, 0.5, True, False), (4, 0, True, False)])
        with mock.patch.object(steermeter, "rows", wraps=steermeter.rows) as rows, \
                mock.patch.object(measure, "_events", side_effect=AssertionError("read ledger")):
            value = measure.summary(self.p, "avoidable-steers-change", 0.5, self.now)
        rows.assert_called_once_with(self.p)
        self.assertEqual((value["value"], value["count"]), (-2.0, 1))

    def test_no_reads_are_not_a_zero_rate_or_a_falling_week(self):
        self.seed([(1, 9, True, False), (2, 2, True, True)])
        for name in ("avoidable-steers", "avoidable-steers-change"):
            got = self.fm("measure", name, "--window", "7", "--max", "0", "--json", check=False)
            self.assertEqual(got.returncode, 1)
            self.assertIsNone(json.loads(got.stdout)["median"])
        self.seed([(3, 1, False, False)])
        self.assertEqual(measure.summary(self.p, "avoidable-steers", 7, self.now)["value"], 0)
        self.assertIsNone(measure.summary(self.p, "avoidable-steers-change", 7, self.now)["value"])
