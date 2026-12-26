"""T-3641: `sampo task finish` refuses to close a task whose newest merge record is reverted (the post-merge verify
took it off trunk), naming the merge and the revert commit; a task that landed again, or never merged, closes as before."""
import json
import os
import subprocess
import unittest

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import lanes


class RevertedClose(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.fm_json("task", "new", "Feature", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                "--step", "s")["id"]
        self.p = c.find_project(self.repo)

    def put(self, text):
        with open(os.path.join(self.repo, "feat.py"), "w") as f:
            f.write(text)

    def git(self, *a):
        return subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True, check=True).stdout.strip()

    def merge_then_revert(self):
        self.put("x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "feature")
        sha = self.git("rev-parse", "HEAD")
        self.git("revert", "--no-edit", "HEAD")
        os.makedirs(lanes._pm_dir(self.p), exist_ok=True)
        c.write_atomic(os.path.join(lanes._pm_dir(self.p), f"{sha}.json"), json.dumps(
            {"sha": sha, "task": self.tid, "state": "reverted", "run_at": sha, "n": 1, "at": c.now(),
             "note": "test_feat.Feat failed"}))
        return sha

    def test_post_merge_revert_close_is_refused_naming_the_merge_and_the_revert(self):
        sha = self.merge_then_revert()
        line = cli._reverted_merge(self.p, self.tid)
        self.assertIn(sha[:9], line)
        self.assertIn(self.git("rev-parse", "--short", "HEAD"), line)
        out = self.fm("task", "finish", self.tid, "--audit", "x", check=False)
        self.assertIn(sha[:9], out.stdout + out.stderr)
        self.assertEqual(c.find_brief(self.p, self.tid).status, "planned")

    def test_post_merge_revert_a_later_landing_or_no_record_closes(self):
        self.assertIsNone(cli._reverted_merge(self.p, self.tid))
        sha = self.merge_then_revert()
        self.put("x = 2\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "feature again")
        sha2 = self.git("rev-parse", "HEAD")
        c.write_atomic(os.path.join(lanes._pm_dir(self.p), f"{sha2}.json"), json.dumps(
            {"sha": sha2, "task": self.tid, "state": "green", "run_at": sha2, "n": 2, "at": c.now()}))
        self.assertIsNone(cli._reverted_merge(self.p, self.tid))
        self.assertIsNotNone(sha)


if __name__ == "__main__":
    unittest.main()
