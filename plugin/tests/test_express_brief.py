"""T-5024: an express brief passes both merge holds even with real finished worktrees."""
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


class ExpressBrief(ForemanTestCase):
    stopped_builder = test_lanes.Lanes.stopped_builder
    finished_builder = test_lanes.Lanes.finished_builder
    second_task = test_lanes.Lanes.second_task

    def test_only_express_briefs_pass_a_full_unmerged_queue_but_never_the_builder_cap(self):
        self.fm("init")
        self.fm("lane", "max", "2")
        p = c.find_project(self.repo)
        for path in ("one.py", "two.py"):
            tid, wt = self.finished_builder(wip=path)
            done = c.find_brief(p, tid)
            # The train counts only reviewed tips. A builder's return alone cannot fill this queue.
            done.meta.update(accepted_tip=c._git(wt, "rev-parse", "HEAD").strip(), builder_returned=c.now())
            c.save_brief(p, done)
        with mock.patch.dict(os.environ, SAMPO_UNMERGED_MAX="2", SAMPO_LAND_BACKLOG="1"):
            for field in ("type=FEATURE", "type=PERFORMANCE", "type=SECURITY", "priority=urgent"):
                with self.subTest(field=field):
                    tid = self.second_task()
                    self.fm("task", "set", tid, field)
                    brief = c.find_brief(p, tid)
                    args = argparse.Namespace(model=None, json=False)
                    with contextlib.redirect_stderr(io.StringIO()) as err:
                        if field == "type=FEATURE":
                            with self.assertRaisesRegex(c.PolicyError, "2 finished lanes wait unmerged"):
                                lanes.builder_brief(p, brief, args)
                            self.assertNotIn("briefed past", err.getvalue())
                        elif field == "priority=urgent":  # two working express builders already fill the host cap
                            with self.assertRaisesRegex(c.PolicyError, "2 builders are still working"):
                                lanes.builder_brief(p, brief, args)
                        else:
                            lanes.builder_brief(p, brief, args)
                            reason = field.split("=")[1]
                            self.assertIn(f"{tid} is {reason}: briefed past the unmerged cap "
                                          "(2 finished lanes wait, the cap is 2)", err.getvalue())
                            self.assertEqual(err.getvalue().count("briefed past"), 1)
