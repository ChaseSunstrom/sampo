"""T-13093. Each lane dashboard scan gets one view of unstamped builder returns."""
import os
import unittest
from types import SimpleNamespace
from unittest import mock

import helpers  # noqa: F401
from sampo import bus, core as c, lanes


class BuilderReturns(unittest.TestCase):
    NOW = 1_800_000_000

    def setUp(self):
        self.p = SimpleNamespace(lane=None, dir="/fixture")
        self.enterContext(mock.patch.dict(os.environ, FM_STALL_CACHE_S="0", FM_STALL_MIN="15"))
        self.enterContext(mock.patch.object(lanes, "_SUBAGENT_MEMO", {}))
        self.enterContext(mock.patch.object(lanes, "time", time=lambda: self.NOW, monotonic=lambda: 1000))
        self.enterContext(mock.patch.object(lanes, "_pilot_has_b", return_value=False))
        self.enterContext(mock.patch.object(lanes, "_newest", return_value=0))
        self.enterContext(mock.patch.object(lanes, "_cwds", return_value=set()))
        self.tail = self.enterContext(mock.patch.object(c, "ledger_tail", return_value=[]))
        self.archive = self.enterContext(mock.patch.object(c, "ledger_events", return_value=[]))

    def brief(self, n, age):
        return SimpleNamespace(id=f"T-{n}", status="active",
                               meta={"builder": c.iso(self.NOW - age), "lane": f"/fixture/lane-{n}"})

    def agent(self, n, age, kind="sampo:builder"):
        return {"event": "subagent", "task": f"T-{n}", "ts": c.iso(self.NOW - age), "data": {"agent_type": kind}}

    def test_705_distinct_launches_share_one_tail_and_one_history(self):
        work = [self.brief(i, 2500 + i) for i in range(1, 706)]
        self.tail.return_value = [self.agent(4, 1100)]
        self.archive.return_value = [self.agent(705, 3100), self.agent(1, 1800), self.agent(2, 1500, "reviewer"),
                                     self.agent(3, 1400), self.agent(3, 50), self.agent(4, 1100)]
        self.assertEqual(lanes.stopped(self.p, iter(work)), ["T-1", "T-4", "T-705"])
        self.assertEqual((self.tail.call_count, self.archive.call_count), (1, 1))
        self.assertEqual(self.archive.call_args.kwargs["since"], work[-1].meta["builder"])

    def test_stop_causes_uses_one_scan_and_rechecks_each_time(self):
        work = [self.brief(i, 2500 + i) for i in range(1, 14)]
        self.enterContext(mock.patch.object(os.path, "isdir", return_value=True))
        self.enterContext(mock.patch.object(bus, "proc_state", return_value="alive"))
        self.enterContext(mock.patch.object(lanes, "_LaneReads"))
        self.enterContext(mock.patch.object(lanes, "stalled", return_value={}))
        self.enterContext(mock.patch.object(lanes, "_stalled_ids", return_value=[]))
        for n in (1, 2):
            self.assertEqual(lanes.stop_causes(self.p, work, fresh=True), {})
            self.assertEqual((self.tail.call_count, self.archive.call_count), (n, n))

    def test_tail_covers_launch_and_explicit_resume_still_counts_as_work(self):
        work = [self.brief(1, 3000), self.brief(2, 2000)]
        work[0].meta["builder_resumed"] = c.iso(self.NOW - 1000)
        self.tail.return_value = [self.agent(3, 3001), self.agent(1, 1200)]
        self.assertEqual(lanes.stopped(self.p, work), [])
        self.assertEqual(self.tail.call_count, 1)
        self.archive.assert_not_called()
        self.tail.return_value = [self.agent(1, 1200), self.agent(2, 1100)]
        self.assertEqual(lanes.stopped(self.p, work), ["T-2"])
        self.archive.assert_not_called()

    def test_project_scopes_the_return_memo_even_when_lane_stamps_match(self):
        os.environ["FM_STALL_CACHE_S"] = "60"
        work = [self.brief(1, 3000)]
        self.tail.return_value = [self.agent(1, 1500)]
        self.assertEqual(lanes.stopped(self.p, work), ["T-1"])
        self.tail.return_value = []
        self.assertEqual(lanes.stopped(self.p, work), ["T-1"])
        self.assertEqual(lanes.stopped(SimpleNamespace(dir="/other"), work), [])
        self.assertEqual(self.tail.call_count, 2)

    def test_a_newer_unreadable_stamp_is_no_proof_of_a_return(self):
        work = [self.brief(1, 3000)]
        self.archive.return_value = [self.agent(1, 1200), {**self.agent(1, 100), "ts": "unreadable"}]
        self.assertEqual(lanes.stopped(self.p, work), [])

    def test_no_read_for_fresh_or_closed_builders(self):
        fresh, closed = self.brief(1, 30), self.brief(2, 3600)
        closed.status = "done"
        self.assertEqual(lanes.stopped(self.p, [fresh, closed]), [])
        self.tail.assert_not_called()
        self.archive.assert_not_called()
