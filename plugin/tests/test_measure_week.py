"""T-5260. The weekly landing percentage uses mature user requests and the first week of each request."""
# map-links: plugin/lib/sampo/measure.py
import json
import time
from pathlib import Path

from helpers import ForemanTestCase
from sampo import concerns, core as c, measure


class Week(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = int(time.time())

    def log(self, n, event, ago_days, **data):
        c.log_event(self.p, event, task=f"T-{n:04d}", data=data, ts=c.iso(self.now - ago_days * measure.DAY))

    def result(self, *args):
        proc = self.fm("measure", "week-landed", "--json", *args, check=False)
        return proc.returncode, json.loads(proc.stdout)

    def test_user_sources_only_and_closes_from_capture_through_day_seven(self):
        self.log(1, "capture", 10, source="user")
        self.log(1, "task_done", 3)
        self.log(1, "task_done", 2)
        self.log(2, "task_done_in", 6, host="T-0001")  # out-of-order events
        self.log(2, "capture", 8, source="intake")
        self.log(3, "capture", 10, source="steer")
        self.log(3, "task_drop", 9)
        self.log(4, "capture", 10, source="user")
        self.log(4, "task_done", 2)
        self.log(5, "capture", 6, source="user")  # recent, even a fast close must wait
        self.log(5, "task_done", 5)
        self.log(6, "capture", 10, source="discovered")
        self.log(7, "capture", 22, source="user")
        self.log(7, "task_done", 16)
        code, got = self.result("--window", "14", "--min", "50")
        self.assertEqual((code, got["median"], got["unit"]), (0, 50, "percent"))
        self.assertEqual((got["landed"], got["eligible"]), (2, 4))
        self.assertEqual(self.result("--window", "14", "--min", "50.01")[0], 1)
        self.assertIn("50%", self.fm("measure", "week-landed", "--window", "14").stdout)
        self.assertEqual(measure.summary(self.p, "week-landed", 14, self.now)["value"], 50)

    def test_a_full_week_old_counts_and_no_closing_event_before_capture_can_help(self):
        self.log(1, "capture", 7, source=concerns.USER_SOURCES[0])
        self.log(1, "task_done", 8)
        self.log(1, "task_done", -1)
        self.log(2, "capture", 7, source="user")
        self.log(2, "task_done", 0)
        self.log(3, "capture", 6.999, source="user")
        self.assertEqual(measure.read(self.p, "week-landed", 7, self.now), ([50.0], ""))
        self.assertEqual(self.result("--window", "6", "--min", "0")[0], 1)

    def test_across_ledger_rotation_default_has_mature_requests_and_landing_minutes_are_unchanged(self):
        ts = c.iso(self.now - 10 * measure.DAY)
        path = Path(self.p.dir, "archive", "ledger-" + ts[:7] + ".jsonl")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(dict(ts=ts, event="capture", task="T-0001", data=dict(source="user"))) + "\n")
        self.log(1, "task_done_in", 4)
        self.assertEqual(self.result("--min", "100")[0], 0)
        self.assertEqual(measure.summary(self.p, "week-landed", now=self.now)["value"], 100)
        at = self.now - 300
        self.log(1, "land_train", 0, at=at, accepted={"T-0001": at - 90})
        live = self.fm_json("measure", "accept-to-live")
        self.assertEqual((live["unit"], live["median_min"]), ("min", 1.5))
