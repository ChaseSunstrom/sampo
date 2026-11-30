"""T-5748: a merged or parked lane whose audit says changes needed, with no builder to recover, has a route to a fix:
`sampo lane recover ID` merges trunk into the kept lane and prints a builder brief carrying each asking audit verbatim,
and `sampo next` names that recovery. Temporary repos only."""
import json
import os
import subprocess

from helpers import ForemanTestCase

FINDING = "changes needed: LOW — app.txt:1 — the fix misses the empty input case"


class LaneRecoverChanges(ForemanTestCase):
    def git(self, *a, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *a], check=True, capture_output=True, text=True).stdout

    def put(self, root, rel, text):
        with open(os.path.join(root, rel), "w") as f:
            f.write(text)

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.put(self.repo, "app.txt", "old\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.tid = json.loads(self.fm("task", "new", "fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                      "--step", "s", "--json").stdout)["id"]
        self.lane = json.loads(self.fm("lane", "new", self.tid, "--json").stdout)["path"]
        self.put(self.lane, "app.txt", "new\n")
        self.git("add", "-A", cwd=self.lane)
        self.git("commit", "-qm", "fix", cwd=self.lane)
        self.put(self.repo, "trunk.txt", "moved on\n")  # trunk moves after the lane forked
        self.git("add", "-A")
        self.git("commit", "-qm", "trunk moves")
        self.fm("task", "audit", self.tid, "edge", "reviewed the lane tip", FINDING)

    def test_recover_changes_brief_merges_trunk_and_carries_the_findings(self):
        r = self.fm("lane", "recover", self.tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(FINDING, r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.lane, "trunk.txt")), "trunk is merged into the kept lane")
        from sampo import core as c
        brief = os.path.join(c.find_project(self.repo).dir, "audits", f"{self.tid}.changes.md")
        self.assertIn(FINDING, open(brief, encoding="utf-8").read())
        nxt = self.fm("next", check=False)
        self.assertIn(self.tid, nxt.stdout + nxt.stderr)
        self.assertIn(f"fm lane recover {self.tid}", nxt.stdout + nxt.stderr)

    def test_the_sweep_does_not_merge_trunk_into_a_changes_needed_lane(self):
        # the sweep (lane recover --all) launches every stop cause it reads: this route is the explicit recover's, not its
        self.fm("lane", "recover", "--all", check=False)
        self.assertFalse(os.path.exists(os.path.join(self.lane, "trunk.txt")), "the sweep left the lane as it was")

    def test_recover_changes_brief_merges_trunk_when_main_is_detached(self):
        self.git("checkout", "-q", "--detach")  # main's HEAD is a sha: `merge HEAD` would merge the lane into itself
        r = self.fm("lane", "recover", self.tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.lane, "trunk.txt")), "trunk's commit is merged into the lane")


if __name__ == "__main__":
    import unittest
    unittest.main()
