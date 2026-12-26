"""T-4320, T-5227. A Stop sweep observes the final dependency even within a second of a prior review."""
# map-links: plugin/lib/sampo/blocked.py, plugin/lib/sampo/night.py, plugin/lib/sampo/foresight.py
import os
from unittest import mock

from test_hooks import HookCase
from sampo import blocked, core as c, foresight, lanes, models, night, selfcheck


class StopSweepUnblock(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = self.project()
        self.ids = [self.task(title, focus=False) for title in ("Define schema", "Build parser", "Join the results")]
        self.clock = self.enterContext(mock.patch.dict(os.environ, FOREMAN_NOW="2026-12-01T01:00:01Z",
                                                       FOREMAN_NO_NET="1", FOREMAN_NO_LOCAL_MODELS="1"))
        self.enterContext(mock.patch.object(foresight, "setup_now", return_value={}))
        self.enterContext(mock.patch.object(night, "liveness", return_value=[]))
        self.enterContext(mock.patch.object(models, "shadow_pass", return_value=None))
        self.enterContext(mock.patch.object(lanes, "idle_tick", return_value=[]))
        self.enterContext(mock.patch.object(selfcheck, "act", return_value=[]))
        self.ask = self.enterContext(mock.patch.object(blocked, "_ask", return_value=None))
        self.review = self.enterContext(mock.patch.object(blocked, "review", wraps=blocked.review))
        b = c.find_brief(self.p, self.ids[2])
        b.meta.update(status="blocked", depends_on=self.ids[:2])
        b.append_log("blocked")
        c.save_brief(self.p, b)
        c.log_event(self.p, "task_block", task=b.id)

    def close(self, tid):
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "dropped"
        c.save_brief(self.p, b)
        c.log_event(self.p, "task_drop", task=tid)

    def sweep(self, stamp, expected):
        self.clock["FOREMAN_NOW"] = "2026-12-01T" + stamp + "Z"
        foresight.refresh(self.p)
        self.assertEqual(self.review.call_count, expected)
        self.ask.assert_not_called()

    def test_last_close_is_seen_by_the_next_sweep_but_a_prior_same_second_block_is_not_replayed(self):
        self.assertLessEqual(foresight.SWEEP_EVERY, 600)
        self.sweep("01:00:01", 1)
        self.assertFalse(blocked.due(self.p))
        self.close(self.ids[0])
        self.sweep("01:10:01", 2)
        self.assertEqual(blocked.load(self.p)["waits"], {self.ids[2]: [self.ids[1]]})
        self.assertEqual(c.find_brief(self.p, self.ids[2]).status, "blocked")
        self.close(self.ids[1])
        self.sweep("01:20:01", 3)
        self.assertEqual(c.find_brief(self.p, self.ids[2]).status, "planned")
        self.sweep("01:30:01", 3)

    def test_unchanged_wait_retains_hourly_cadence_and_new_block_in_same_second_is_due(self):
        self.sweep("01:00:01", 1)
        self.sweep("01:10:01", 1)
        self.sweep("01:59:59", 1)
        self.sweep("02:00:01", 2)
        c.log_event(self.p, "task_block", task=self.ids[1])
        self.assertTrue(blocked.due(self.p))
