"""Delivery failure events must survive the trip from detached worker to CLI verdict."""
# map-links: plugin/lib/sampo/measure.py, plugin/lib/sampo/reach.py
import json
import time
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, reach


class ReachVerdict(ForemanTestCase):
    def test_unconfirmed_head_or_worker_error_cannot_hide_behind_a_fast_delivery(self):
        self.fm("init")
        p = c.find_project(self.repo)
        policy = {"boxes": {"fixture": {}}}
        outcomes = [("updated", ""), ("failed", "update did not confirm landed head"), ValueError("bad result")]
        with mock.patch.object(reach, "_deploy", side_effect=outcomes):
            for key in "abc":
                reach._push_one(p, key * 40, time.time() - 12, policy, "fixture")
        got = self.fm("measure", "merge-to-boxes", "--max", "1", "--json", check=False)
        result = json.loads(got.stdout)
        self.assertEqual(result["count"], 1)
        self.assertAlmostEqual(result["median_min"], .2, delta=.05)
        self.assertEqual(result["misses"], 2)
        self.assertEqual(got.returncode, 1)

    def test_malformed_recipient_count_cannot_make_delivery_look_fast(self):
        self.fm("init")
        p = c.find_project(self.repo)
        for count in (-1, True, "0", 0, None):
            c.log_event(p, "reach_sessions", data={"seconds": 1, "told": count})
        c.log_event(p, "reach_sessions", data={"seconds": 90, "told": 3})
        response = self.fm("measure", "merge-to-sessions", "--max", "1", "--json", check=False)
        result = json.loads(response.stdout)
        self.assertEqual((result["count"], result["median_min"], response.returncode), (1, 1.5, 1))
