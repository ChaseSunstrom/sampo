"""T-6762: helpers' key shim (the sitecustomize that hands every child Python the test key) is made in this process's own
scratch folder, OWN, beside every other name the harness makes. It was a bare sampo-keyshim-* in the shared temp root, which
broke T-4728's rule: a killed run left it for ever and a sweep of the root could not tell whose it was."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helpers  # noqa: E402


class KeyShimInTheProcessFolder(unittest.TestCase):
    def test_the_key_shim_is_made_inside_the_process_folder(self):
        self.assertEqual(os.path.dirname(helpers.KEY_SHIM), helpers.OWN, helpers.KEY_SHIM)


if __name__ == "__main__":
    unittest.main()
