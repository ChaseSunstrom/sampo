"""T-3979: a mission pack stays under the 2,000-word target (the 4,700-5,000-word packs of T-1331 and T-1382 paid for every
lens and round), and a pack still over it after trimming fails loud."""
import argparse
import json
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase, read_text


class WordTarget(ForemanTestCase):
    def test_a_big_project_gets_a_pack_under_the_target(self):
        os.makedirs(os.path.join(self.repo, "research"), exist_ok=True)
        with open(os.path.join(self.repo, "README.md"), "w") as f:
            f.write("# Big\n" + " ".join(f"word{i}" for i in range(5000)) + "\n")
        self.fm("init")
        for i in range(60):  # open work far past what a pack lists
            self.fm("capture", f"open work item {i} " + " ".join(f"part{i}x{j}" for j in range(40)))  # no near-duplicates
        res = json.loads(self.fm("mission", "--json").stdout)
        words = len(read_text(res["pack"]).split())
        self.assertLessEqual(words, 2000, f"the pack is {words} words, over the 2,000-word target")
        self.assertIn("## Open work", read_text(res["pack"]))

    def test_a_pack_still_over_the_target_fails_loud(self):
        from sampo import cli, ideas, mission
        self.fm("init")
        os.chdir(self.repo)
        p = cli.resolve(argparse.Namespace(project=None), create=False)
        with mock.patch.object(ideas, "PACK_WORDS", 10):
            with self.assertRaises(cli.UsageError) as ctx:
                mission.compose(p, "make it better")
        self.assertIn("over its 10-word target", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
