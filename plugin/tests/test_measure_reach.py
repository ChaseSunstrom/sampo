"""T-5202. Delivery latency comes only from recorded events in a disposable project."""
# map-links: plugin/lib/sampo/measure.py
import json
import time
from pathlib import Path

from helpers import ForemanTestCase
from sampo import core as c, measure


class Reach(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = int(time.time())

    def log(self, kind, seconds, age=300, **data):
        c.log_event(self.p, kind, data=dict(data, seconds=seconds), ts=c.iso(self.now - age))

    def result(self, name, *args):
        r = self.fm("measure", name, "--json", *args, check=False)
        return r.returncode, json.loads(r.stdout)

    def test_session_seconds_are_per_merge_and_filtered_by_the_window(self):
        self.log("reach_sessions", 300, age=3 * 86400)
        self.log("reach_sessions", 30, told=100)
        self.log("reach_sessions", 90, told=1)
        self.log("reach_sessions", 0, told=0)
        self.log("reach_sessions", 0, age=-300)
        self.log("box_live", 800, status="updated")
        for junk in (True, None, -5, "90"):
            self.log("reach_sessions", junk)
        code, got = self.result("merge-to-sessions", "--max", "1")
        self.assertEqual((code, got["median_min"], got["count"]), (0, 1.0, 2))
        self.assertIn("median 1.0 min", self.fm("measure", "merge-to-sessions").stdout)
        self.assertEqual(self.result("merge-to-sessions", "--window", "4", "--max", "1")[0], 1)
        self.assertEqual(measure.summary(self.p, "merge-to-sessions", 4, self.now)["value"], 1.5)

    def test_current_and_updated_box_median_uses_the_raw_value_for_the_bound(self):
        self.log("box_live", 60, status="updated")
        self.log("box_live", 60.2, status="current")
        self.log("box_live", 500, status="refused", age=2 * 86400)
        code, got = self.result("merge-to-boxes", "--max", "1")
        self.assertEqual((code, got["median_min"], got["misses"], got["count"]), (1, 1, 0, 2))
        self.assertEqual(self.result("merge-to-boxes", "--max", "2")[0], 0)
        self.assertIn("median 1.0 min", self.fm("measure", "merge-to-boxes").stdout)

    def test_a_miss_with_no_bound_is_no_verdict_so_exits_1_as_a_short_read_does(self):  # T-14946
        self.log("box_live", 0, status="refused")
        self.log("box_live", 15, status="updated")
        code, got = self.result("merge-to-boxes")
        self.assertEqual((code, got["misses"], got["count"]), (1, 1, 1))
        self.assertIn("miss", got["verdict"])
        self.log("reach_sessions", .01, error="OSError", told=0)
        self.log("reach_sessions", 90, told=3)
        code, got = self.result("merge-to-sessions")
        self.assertEqual((code, got["misses"], got["count"]), (1, 1, 1))
        self.assertIn("miss", got["verdict"])

    def test_refused_or_unreachable_is_a_miss_never_a_fast_delivery(self):
        for status in ("unreachable", "refused"):
            self.log("box_live", 0, status=status)
        self.log("box_live", 15, status="updated")
        code, got = self.result("merge-to-boxes", "--max", "1")
        self.assertEqual((code, got["median_min"], got["count"], got["misses"]), (1, .25, 1, 2))
        self.assertIn("miss", got["verdict"])
        text = self.fm("measure", "merge-to-boxes", check=False).stdout  # T-14946: misses are no verdict, so exit 1
        self.assertIn("2 miss", text)
        self.assertIn("median", text)
        self.log("reach_sessions", .01, error="OSError", told=0)
        code, failed = self.result("merge-to-sessions", "--max", "1")
        self.assertEqual((code, failed["median_min"], failed["misses"]), (1, None, 1))

    def test_rolled_ledger_and_empty_window(self):
        for name in ("merge-to-boxes", "merge-to-sessions"):
            self.assertEqual(self.result(name, "--max", "1")[0], 1)
            self.assertEqual(self.result(name)[0], 0)
        ts = c.iso(self.now - 600)
        path = Path(self.p.dir, "archive", "ledger-" + ts[:7] + ".jsonl")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(dict(ts=ts, event="box_live", data=dict(seconds=75, status="updated"))) + "\n")
        self.assertEqual(measure.read(self.p, "merge-to-boxes", 1, self.now), ([75], ""))
