"""Pilot decisions at a single tip, independent of the full train fixtures."""
# map-links: plugin/lib/sampo/lanes.py plugin/lib/sampo/pilotsig.py
import os
from types import SimpleNamespace

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes


class PilotOrder(ForemanTestCase):
    def test_acceptance_only_releases_earlier_lenses_at_the_accepted_tip(self):
        self.fm("init")
        project = c.find_project(self.repo)
        tip = "a" * 40
        brief = SimpleNamespace(id="T-1", path=os.path.join(project.dir, "tasks", "T-1.md"), meta={})

        def ask():
            c.log_event(project, "pilot_lens", task=brief.id,
                        data={"lens": "intent", "tip": tip[:12], "verdict": "changes needed"})

        def accept(at, task=brief.id):
            c.log_event(project, "pilot_done", task=task, data={"outcome": "accepted", "tip": at})

        def held():
            return lanes._pilot_says_changes(brief, tip, "tree")

        ask()
        brief.meta["accepted_tip"] = tip
        self.assertTrue(held(), "a self accept cannot resolve a pilot finding")
        accept("b" * 12)
        accept(tip[:12], task="T-2")
        self.assertTrue(held(), "another revision or task cannot release this one")
        accept(tip[:12])
        self.assertFalse(held(), "the pilot accepted this tip after the lens")
        ask()
        self.assertTrue(held(), "a new finding after acceptance still holds")
