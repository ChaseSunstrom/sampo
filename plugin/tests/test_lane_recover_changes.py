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

    # T-8869: a dead builder's uncommitted work is saved as a WIP commit (resume's rule), then the brief goes on as usual
    def test_recover_saves_a_dirty_lane_as_wip_then_briefs_it(self):
        self.put(self.lane, "app.txt", "new, half done\n")
        self.put(self.lane, "extra.txt", "left by the dead builder\n")
        r = self.fm("lane", "recover", self.tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(FINDING, r.stdout)
        self.assertEqual(self.git("status", "--porcelain", cwd=self.lane).strip(), "", "nothing is left uncommitted")
        self.assertTrue(os.path.exists(os.path.join(self.lane, "trunk.txt")), "trunk is merged into the lane")
        with open(os.path.join(self.lane, "extra.txt")) as f:
            self.assertEqual(f.read(), "left by the dead builder\n")
        log = self.git("log", "--format=%s", cwd=self.lane)
        self.assertIn(f"WIP: {self.tid}", log)
        files = self.git("log", "--format=", "--name-only", "--grep", "^WIP:", cwd=self.lane).split()
        self.assertEqual(sorted(files), ["app.txt", "extra.txt"], "the files ride in the branch history")
        from sampo import core as c
        with open(c.find_brief(c.find_project(self.repo), self.tid).path, encoding="utf-8") as f:
            self.assertIn("saved as WIP commit", f.read(), "the task log records the save")

    def test_recover_of_a_clean_lane_makes_no_wip_commit(self):
        r = self.fm("lane", "recover", self.tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("WIP:", self.git("log", "--format=%s", cwd=self.lane))

    def refused(self, *names):
        before = self.git("rev-parse", "HEAD", cwd=self.lane)
        r = self.fm("lane", "recover", self.tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        for n in names:
            self.assertIn(n, r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.lane), before, "nothing was committed")
        self.assertFalse(os.path.exists(os.path.join(self.lane, "trunk.txt")), "trunk was not merged")
        for n in names:
            self.assertTrue(os.path.exists(os.path.join(self.lane, n)), f"{n} is still there")
        return r

    def test_recover_dirty_lane_refuses_a_secret_looking_file(self):
        self.put(self.lane, "server.pem", "-----BEGIN KEY-----\n")
        self.put(self.lane, "extra.txt", "work\n")
        r = self.refused("server.pem")
        self.assertTrue(os.path.exists(os.path.join(self.lane, "extra.txt")), "the rest of the work stays too")
        self.assertIn("secret-looking", r.stdout + r.stderr)
        self.assertEqual(self.git("diff", "--cached", "--name-only", cwd=self.lane).strip(), "", "the index is as it was")

    def test_recover_dirty_lane_refuses_conflict_markers(self):
        self.put(self.lane, "app.txt", "<<<<<<< HEAD\nnew\n=======\nother\n>>>>>>> main\n")
        r = self.refused("app.txt")
        self.assertIn("conflict markers", r.stdout + r.stderr)
        self.assertEqual(self.git("diff", "--cached", "--name-only", cwd=self.lane).strip(), "", "the index is as it was")

    def test_recover_cannot_commit_a_resolved_but_unfinished_revert(self):
        # A hand resolution removes all conflict stages before the operator continues the revert.
        change = self.git("rev-parse", "HEAD", cwd=self.lane).strip()
        self.put(self.lane, "app.txt", "later\n")
        self.git("commit", "-qam", "another change", cwd=self.lane)
        r = subprocess.run(["git", "-C", self.lane, "revert", "--no-edit", change], capture_output=True)
        self.assertNotEqual(r.returncode, 0)
        self.put(self.lane, "app.txt", "manual decision\n")
        self.git("add", "app.txt", cwd=self.lane)
        self.assertEqual(self.git("ls-files", "-u", cwd=self.lane), "")
        def snapshot():
            return (self.git("rev-parse", "HEAD", "REVERT_HEAD", cwd=self.lane),
                    self.git("ls-files", "--stage", cwd=self.lane), self.git("diff", cwd=self.lane))
        before = snapshot()
        self.assertIn(change, before[0])
        result = self.fm("lane", "recover", self.tid, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("REVERT_HEAD", result.stdout + result.stderr)
        self.assertEqual(snapshot(), before)

    def test_recover_dirty_lane_refuses_an_unfinished_merge(self):
        self.put(self.repo, "app.txt", "trunk's own\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "trunk edits app")
        r = subprocess.run(["git", "-C", self.lane, "merge", "--no-edit", "main"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0, "the lane's merge conflicts and is left unfinished")
        before = self.git("rev-parse", "HEAD", cwd=self.lane)
        r = self.fm("lane", "recover", self.tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unfinished merge", r.stdout + r.stderr)
        self.assertIn("app.txt", r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=self.lane), before)
        self.assertTrue(os.path.exists(os.path.join(self.lane, ".git")) and
                        self.git("diff", "--name-only", "--diff-filter=U", cwd=self.lane).strip() == "app.txt",
                        "the merge is still half done, for a person to finish")


if __name__ == "__main__":
    import unittest
    unittest.main()
