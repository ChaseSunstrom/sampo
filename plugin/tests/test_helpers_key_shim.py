"""T-6762: helpers' key shim (the sitecustomize that hands every child Python the test key) is made in this process's own
scratch folder, OWN, beside every other name the harness makes. It was a bare sampo-keyshim-* in the shared temp root, which
broke T-4728's rule: a killed run left it for ever and a sweep of the root could not tell whose it was."""
import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helpers  # noqa: E402


class KeyShimInTheProcessFolder(unittest.TestCase):
    def test_the_key_shim_is_made_inside_the_process_folder(self):
        self.assertEqual(os.path.dirname(helpers.KEY_SHIM), helpers.OWN, helpers.KEY_SHIM)

    def test_a_command_a_test_starts_reads_compiled_modules_from_the_runs_folder(self):
        """T-14719: without it each compiled Sampo's modules again in a tree with no __pycache__ (a proof's fresh copy).
        The no-write setting stays: Sampo's other caches read it and would write into the checkout."""
        for folder, at in (("/runs:folder", "/runs:folder/t/lib/sampo"), ("", "/t/lib/sampo/__pycache__")):
            env = {"PATH": os.environ["PATH"], "PYTHONPATH": helpers.KEY_SHIM, "PYTHONDONTWRITEBYTECODE": "1",
                   "RUNPY_PYC": folder and folder + "\n/t/lib"}
            got = subprocess.run([sys.executable, "-c", "import json, os, sys, _frozen_importlib_external as e\n"
                                  "at = [os.path.dirname(e.cache_from_source(p)) for p in ('/t/lib/sampo/x.py', '/t/library/x.py')]\n"
                                  "print(json.dumps([*at, sys.dont_write_bytecode]))"],
                                 env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(got.returncode, 0, got.stderr)
            self.assertEqual(json.loads(got.stdout), [at, "/t/library/__pycache__", True], "only the library's go there")


if __name__ == "__main__":
    unittest.main()
