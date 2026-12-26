"""T-4308. Reuse the completed HEAD retry while locating a failing merge, never for what becomes of it: a red
merge stays on trunk, kept with its FIX (47a4d30033)."""
# map-links: plugin/lib/sampo/lanes.py plugin/lib/sampo/train.py
from pathlib import Path
from unittest import mock

from test_postmerge import PmCase
from sampo import lanes


class PinLatest(PmCase):
    def settle(self, unique):
        red = "if test -f bad; then echo 'FAIL: test_x (test_mod.Cls.test_x)'; exit 1; fi"
        retry = "echo $(git rev-parse HEAD) >> " + self.mark + "; " + red
        self.env(FM_POSTMERGE_CMD=red, FM_POSTMERGE_RERUN=retry)
        tips = []
        for name in ("one", "two", "bad"):
            self.lane(name)
            tid = self.task(name)
            tips.append(self.merge(name, tid))
            reach = ["test_mod.py"] if name == "bad" or not unique else []
            lanes.pm_record(self.p, tips[-1], tid, self.repo, spawn=False, reach=reach)
        with mock.patch.object(lanes, "_pm_first_red", wraps=lanes._pm_first_red) as bisect:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(bisect.called, not unique)
        self.assertEqual([self.rec(tip)["state"] for tip in tips], ["green", "green", "kept"])
        self.assertEqual(self.rec(tips[-1])["classes"], ["test_mod.Cls"])
        self.assertTrue(self.rec(tips[-1])["fix"], "the red has its FIX")
        self.assertEqual([self.rec(tip).get("fix") or "" for tip in tips[:2]], ["", ""], "no merge before it is blamed")
        self.assertEqual(bool(self.rec(tips[-1]).get("pinned_from_reach")), unique)
        self.assertTrue(Path(self.repo, "bad").exists(), "nothing is taken back for a red check")
        self.assertTrue(Path(self.repo, "two").exists())
        # One isolated retry to find the boundary and one independent retry in the merge's own verify.
        self.assertEqual(self.ran().count(tips[-1]), 2, self.ran())

    def test_only_the_latest_merge_reaches_the_failure(self):
        self.settle(True)

    def test_shared_reach_still_searches_earlier_merges(self):
        self.settle(False)
