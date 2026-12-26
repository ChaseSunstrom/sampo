"""T-4308. Trace an interaction through the front gate and the actual merged-tree verifier."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/lanes.py plugin/lib/sampo/livegate.py
from pathlib import Path

from test_train_live import FrontCase
from test_reach_needs import commit
from sampo import core as c, lanes, train


class OneInteraction(FrontCase):
    def test_a_green_lane_only_runs_the_intersection_then_all_deferred_checks_on_its_merge(self):
        task = self.make(1)
        commit(self.repo, {"src/trunk.py": "T = 3\n"}, "concurrent trunk change")
        trace = Path(self.tmp, "observed-merge")
        after = f"git rev-parse HEAD >> {trace}"
        c.update_meta(self.p, checks=["sh suite.sh", self.front, self.other, after])
        result = train._run(self.p, self.repo, [task], defer_verify=True)
        tip = result["tip"]
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)
        self.assertEqual(self.writes.read_text().splitlines(), ["front"])
        self.assertFalse(trace.exists())
        selected, = self.gate_args()
        self.assertCountEqual(selected.split(), ["test_doctor", "test_rename_aliases", "test_both"])
        row = lanes.pm_records(self.p)[tip]
        self.assertEqual(row["state"], "pending")
        self.assertIn("test_left.py", row["reach"])
        # The selected tests prove only the intersection. The full suite remains due until it runs on the merge.
        self.assertEqual(row["behind"], ["sh suite.sh", self.other, after])
        self.assertEqual(len(Path(self.suite).read_text().splitlines()), 1)
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(lanes.pm_records(self.p)[tip]["state"], "green")
        self.assertEqual(trace.read_text().splitlines(), [tip])
        self.assertEqual(self.writes.read_text().splitlines(), ["front", "behind"])
        self.assertEqual(len(Path(self.suite).read_text().splitlines()), 2)
        self.assertTrue(Path(self.suite).read_text().splitlines()[-1].endswith(" "))

    def test_a_green_check_for_an_older_tip_cannot_exclude_a_private_test(self):
        task = self.make(1)
        b = c.find_brief(self.p, task)
        b.meta["check_tip"] = self.git("rev-parse", "HEAD")
        c.save_brief(self.p, b)
        self.assertEqual(train._run(self.p, self.repo, [task], defer_verify=True)["merged"], [task])
        selected, = self.gate_args()
        self.assertIn("test_left", selected.split())
