"""T-6744 (T-4733): a train's scratch tree is made in the Sampo scratch folder (T-4735), not directly in the shared temp
root, so no remover of the temp root's sampo-train-* names can take it."""
import os
import shutil
import tempfile
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the import path)
from sampo import core as c


class SampoTrainRemover(unittest.TestCase):
    def test_sampo_train_remover(self):
        with tempfile.TemporaryDirectory() as repo:
            tree = c.scratch_tree("sampo-train-", repo)
            try:
                self.assertTrue(os.path.isdir(tree))
                base = os.path.realpath(c.scratch_base())
                self.assertTrue(os.path.realpath(tree).startswith(base + os.sep), (tree, base))
                self.assertNotEqual(os.path.realpath(os.path.dirname(tree)), os.path.realpath(tempfile.gettempdir()))
            finally:
                c.scratch_release(tree)
                shutil.rmtree(tree, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
