"""T-6632 (batch of T-3295 and T-6304): two lanes that each add a map entry to MASTER.md or a docs/map shard are not held
apart by the lane scheduler. The map files merge by their key-aware driver (T-5472, T-7339), so they are hubs: a lease
or a scope on them never makes a second lane wait for the first."""
# map-links: plugin/lib/sampo/serve.py plugin/lib/sampo/mapmerge.py
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import mapmerge, serve


class MapEntriesHoldNoLane(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("MASTER.md merge=sampo-map\ndocs/map/*.md merge=sampo-map\n")
        mapmerge.ensure(self.repo)  # the driver the merge runs: a git config the lane worktrees share

    def task(self, title, *scopes):
        args = [x for s in scopes for x in ("--scope", s)]
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", *args, "--ac", "ok :: true", "--step", "a")

    def test_T3295_two_lanes_that_each_add_a_map_entry_are_not_held_apart(self):
        self.task("Map entry one", "MASTER.md", "docs/map/files-lib-4.md")
        self.task("Map entry two", "MASTER.md", "docs/map/files-lib-4.md")
        p = c.find_project(self.repo)
        first, second = c.find_brief(p, "T-0001"), c.find_brief(p, "T-0002")
        self.assertEqual([b.id for b in serve._batch(p, first, set(), 3)], ["T-0001", "T-0002"],
                         "a shared map file is a hub under its merge driver, not a lease the second lane waits on")
        self.assertEqual([b.id for b in serve._batch(p, second, {first.id}, 3, [first])], ["T-0002"],
                         "a running lane on the same map files does not hold the second one back")


if __name__ == "__main__":
    import unittest

    unittest.main()
