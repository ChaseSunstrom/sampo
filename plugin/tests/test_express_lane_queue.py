"""The queue and the builder brief use the same definition of priority."""
# map-links: plugin/lib/sampo/lanes.py plugin/lib/sampo/train.py
import argparse
import contextlib
import io
import os
from unittest import mock

from helpers import ForemanTestCase
import test_lanes

from sampo import core as c
from sampo import lanes
from sampo import train


class ExpressAdmission(ForemanTestCase):
    second_task = test_lanes.Lanes.second_task

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_every_express_type_can_be_briefed_at_both_queue_limits(self):
        with mock.patch.dict(os.environ, SAMPO_UNMERGED_MAX="3", SAMPO_LAND_BACKLOG="1"):
            for field in ("type=PERFORMANCE", "type=SECURITY", "priority=urgent", "type=FEATURE"):
                for count in (2, 3):
                    with self.subTest(field=field, count=count):
                        tid = self.second_task()
                        self.fm("task", "set", tid, field)
                        brief = c.find_brief(self.p, tid)
                        wait = [f"T-{9001 + i}" for i in range(count)]
                        args = argparse.Namespace(model=None, json=False)
                        with mock.patch.object(lanes, "_slots", return_value=([], wait, [])), \
                                contextlib.redirect_stderr(io.StringIO()) as err:
                            if train.is_express(brief):
                                lanes.builder_brief(self.p, brief, args)
                                self.assertIn("briefed past", err.getvalue())
                            else:
                                with self.assertRaisesRegex(c.PolicyError, "leave .* planned"):
                                    lanes.builder_brief(self.p, brief, args)
                                self.assertEqual(c.find_brief(self.p, tid).status, "planned")

    def test_performance_label_does_not_bypass_a_usage_hold(self):
        tid = self.second_task()
        self.fm("task", "set", tid, "type=PERFORMANCE")
        with mock.patch.object(lanes, "weekly_cutoff_hold", return_value=(0.1, 5.0, 30, 5)):
            with self.assertRaisesRegex(c.PolicyError, "weekly cap"):
                lanes._launch_holds(self.p, c.find_brief(self.p, tid), argparse.Namespace(), None, ["T-9999"])
