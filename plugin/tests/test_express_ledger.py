"""T-5194 (child ledger of T-4310, The express lane): a land_train event names the express lanes of the train (the ids
train.is_express names among the merged ones) and the train's start (now minus its wall), so the express lane's
accept-to-landed time is read from the ledger and not from a log. A train of ordinary lanes writes an empty express."""
# map-links: plugin/lib/sampo/train.py
import time

from helpers import ForemanTestCase

from sampo import core as c
from sampo import train


class Brief:
    def __init__(self, type="FEATURE", priority="normal", accepted=None):
        self.type, self.priority = type, priority
        self.meta = {"accepted_at": accepted} if accepted else {}


class ExpressLedger(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def event(self):
        return next(e["data"] for e in reversed(c.ledger_tail(self.p, 20, ["land_train"])))

    def test_a_train_with_an_express_and_an_ordinary_lane_names_only_the_express_one(self):
        by = {"T-1": Brief(priority="urgent"), "T-2": Brief(), "T-3": Brief(type="SECURITY")}
        t0 = time.time()
        train._train_times(self.p, "L1", 4, {"merged": ["T-1", "T-2", "T-3"]}, by, 120.0)
        d = self.event()
        self.assertEqual(d["express"], ["T-1", "T-3"])
        self.assertAlmostEqual(d["start"], t0 - 120.0, delta=30)
        self.assertLessEqual(d["start"], d["at"] - 119)

    def test_a_train_of_ordinary_lanes_writes_an_empty_express_and_its_start(self):
        train._train_times(self.p, "L2", 1, {"merged": ["T-2"]}, {"T-2": Brief()}, 60.0)
        d = self.event()
        self.assertEqual(d["express"], [])
        self.assertIn("start", d)

    def test_a_pipeline_lane_is_express_whatever_its_type(self):
        train._train_times(self.p, "L3", 1, {"merged": ["T-2"]}, {"T-2": Brief()}, 60.0, pipes={"T-2"})
        self.assertEqual(self.event()["express"], ["T-2"])

    def test_a_train_that_landed_nothing_has_no_express(self):
        train._train_times(self.p, "L4", 1, {"merged": [], "left_out": []}, {}, 30.0)
        d = self.event()
        self.assertEqual(d["lanes"], [])
        self.assertEqual(d["express"], [])
        self.assertAlmostEqual(d["at"] - d["start"], 30.0, places=2)

    def test_metadata_alone_must_not_drop_the_event(self):
        from types import SimpleNamespace
        by = {t: SimpleNamespace(meta={}) for t in ("T-1", "T-2")}
        train._train_times(self.p, "L5", 1, {"merged": list(by)}, by, 60.0, pipes={"T-1"})
        d = self.event()
        self.assertEqual(d["lanes"], list(by))
        self.assertEqual(d["express"], ["T-1"])

    def test_a_lane_with_no_brief_is_not_express_and_the_event_is_still_written(self):
        train._train_times(self.p, "L5", 1, {"merged": ["T-9"]}, {}, 10.0)
        self.assertEqual(self.event()["express"], [])
