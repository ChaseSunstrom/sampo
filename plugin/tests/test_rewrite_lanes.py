"""T-5667: sampo rewrite OLD NEW --lanes K splits the files to change into K disjoint groups that cover every file, and
--apply files one task per group instead of writing the files itself."""
import json
import os
import unittest

from helpers import ForemanTestCase

from sampo import change
from sampo import core as c


class DisjointCover(unittest.TestCase):
    def test_disjoint_cover_three_groups_over_nine_files(self):
        files = [(f"m{i}.py", 10 + i) for i in range(9)]
        groups = change.lane_groups(files, 3)
        flat = [f for g in groups for f in g]
        self.assertEqual(len(groups), 3)
        self.assertEqual(sorted(flat), sorted(f for f, _ in files), "every file in a group")
        self.assertEqual(len(flat), len(set(flat)), "no file in two groups")

    def test_disjoint_cover_never_makes_more_groups_than_files(self):
        self.assertEqual(change.lane_groups([("a.py", 1), ("b.py", 1)], 5), [["a.py"], ["b.py"]])


class RewriteLanesFiles(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_disjoint_cover_rewrite_lanes_files_one_task_per_group_and_writes_nothing(self):
        for i in range(9):
            with open(os.path.join(self.repo, f"m{i}.py"), "w", encoding="utf-8") as f:
                f.write("def old_fn():\n    return old_fn()\n")
        out = json.loads(self.fm("rewrite", "old_fn", "new_fn", "--lanes", "3", "--apply", "--json").stdout)
        flat = [f for g in out["groups"] for f in g]
        self.assertEqual(len(out["groups"]), 3)
        self.assertEqual(sorted(flat), sorted(f"m{i}.py" for i in range(9)), "the groups cover every file")
        self.assertEqual(len(flat), len(set(flat)), "the groups are disjoint")
        self.assertEqual(len(out["tasks"]), 3, "one task per group")
        self.assertTrue(all(out["tasks"]), out["tasks"])
        with open(os.path.join(self.repo, "m0.py"), encoding="utf-8") as f:
            self.assertIn("old_fn", f.read(), "--lanes files tasks, it does not write the rename itself")

    def test_each_filed_task_holds_its_group_as_its_scope(self):  # T-5667: the lanes stay apart by their scopes
        for i in range(3):
            with open(os.path.join(self.repo, f"m{i}.py"), "w", encoding="utf-8") as f:
                f.write("def old_fn():\n    return old_fn()\n")
        out = json.loads(self.fm("rewrite", "old_fn", "new_fn", "--lanes", "3", "--apply", "--json").stdout)
        p = c.find_project(self.repo)
        for group, tid in zip(out["groups"], out["tasks"]):
            self.assertEqual(sorted(c.find_brief(p, tid).meta.get("scope") or []), sorted(group), tid)

    def test_convert_with_lanes_is_refused_not_ignored(self):  # T-5667: --convert would be silently dropped
        with open(os.path.join(self.repo, "m0.py"), "w", encoding="utf-8") as f:
            f.write("def old_fn():\n    return old_fn()\n")
        r = self.fm("rewrite", "old_fn", "new_fn", "--lanes", "2", "--convert", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--convert", r.stdout + r.stderr)
        with open(os.path.join(self.repo, "m0.py"), encoding="utf-8") as f:
            self.assertIn("old_fn", f.read(), "nothing was written")


if __name__ == "__main__":
    unittest.main()
