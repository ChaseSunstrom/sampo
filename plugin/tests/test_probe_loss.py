"""T-6744 (T-4731): a scratch tree that is gone (no .git) reads as lost, never as a red run: the probe and base-red checks
and the lane and ship verify trees all use the same loss detection. Pinned on the helpers those checks call."""
import inspect
import os
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)

from sampo import lanes, train


class ScratchLossDetection(unittest.TestCase):
    def test_scratch_loss_detection(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            gone = os.path.join(tmp, "gone")
            with self.assertRaises(train._Lost):
                train._lost_check(gone)
            self.assertTrue(lanes._tree_lost(gone))
            kept = os.path.join(tmp, "kept")
            os.makedirs(kept)
            with open(os.path.join(kept, ".git"), "w", encoding="utf-8") as f:
                f.write("gitdir: /nowhere\n")
            train._lost_check(kept)  # no raise
            self.assertFalse(lanes._tree_lost(kept))
        self.assertIn("_lost_check(", inspect.getsource(train._probe_once), "the probe checks its tree")
        self.assertIn("_lost_check(", inspect.getsource(train._base_red_once), "the base-red check reads its tree")
        self.assertIn("_tree_lost(", inspect.getsource(lanes.pm_verify), "the ship verify tree is checked")


if __name__ == "__main__":
    unittest.main()
