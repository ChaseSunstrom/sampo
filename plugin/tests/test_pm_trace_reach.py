"""T-5086. A unique reach points to a boundary. Only an actual red there can blame a merge."""
# map-links: plugin/lib/sampo/lanes.py plugin/lib/sampo/train.py
from pathlib import Path
from unittest import mock

from test_postmerge import PmCase
from sampo import core as c, lanes


class TraceReach(PmCase):
    def batch(self, reach):
        red = "if test -f bad; then echo 'FAIL: test_x (test_mod.Cls.test_x)'; exit 1; fi"
        self.env(FM_POSTMERGE_CMD=red, FM_POSTMERGE_RERUN=red)
        self.shas, self.tasks = [], []
        for n, files in zip(("one", "bad", "three"), reach):
            self.lane(n)
            tid = self.task(n)
            sha = self.merge(n, tid)
            if files is not None:
                lanes.pm_record(self.p, sha, tid, self.repo, spawn=False, reach=files)
                self.assertEqual(self.rec(sha)["reach"], sorted(set(files)))
            self.tasks.append(tid)
            self.shas.append(sha)
        with mock.patch.object(lanes, "_pm_first_red", wraps=lanes._pm_first_red) as bisect:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([self.rec(s)["state"] for s in self.shas], ["green", "kept", "inherited"], "the red stays, and the next merge sits on it")
        self.assertTrue(Path(self.repo, "bad").exists())
        self.assertTrue(Path(self.repo, "three").exists())
        return bisect, c.find_brief(self.p, self.tasks[1]).section("Log")

    def test_unique_owner_on_proven_boundary_needs_no_search(self):
        bisect, log = self.batch([[], ["plugin/tests/test_mod.py"], ["test_other.py"]])
        bisect.assert_not_called()
        self.assertIn("pinned from recorded reach", log)

    def test_two_possible_owners_still_bisect(self):
        bisect, log = self.batch([["test_mod.py"], ["test_mod.py"], []])
        self.assertTrue(bisect.called)
        self.assertNotIn("pinned from recorded reach", log)

    def test_no_matching_owner_still_bisects(self):
        bisect, _ = self.batch([["test_more.py"], [], []])
        self.assertTrue(bisect.called)

    def test_missing_reach_is_unknown(self):
        bisect, _ = self.batch([None, ["test_mod.py"], []])
        self.assertTrue(bisect.called)

    def test_incorrect_unique_owner_is_rejected_by_parent_check(self):
        bisect, log = self.batch([[], [], ["test_mod.py"]])
        self.assertTrue(bisect.called)
        self.assertNotIn("pinned from recorded reach", log)
