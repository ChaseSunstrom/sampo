"""T-4392: the closing look (T-4295) and the per-function review (T-4388) read the functions no test names through one
helper, and the functions this run changed come first and are labelled, so a look reads the untouched ones after them
as well. No model is called: the helper is fm find's own reader, the same one funcreview.FuncTree.leads() uses."""
import os
import shutil
import tempfile
import unittest

import helpers  # noqa: F401 — puts plugin/lib on sys.path

from sampo import funcreview, smith  # noqa: E402

CALC = "def add(a, b):\n    return a - b\n\n\ndef mul(a, b):\n    return a * b\n\n\ndef div(a, b):\n    return a / b\n"
TEST = "import calc\n\n\ndef test_add():\n    assert calc.add(2, 3) == 5\n"


class ClosingLookUntested(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="t4392-")
        self.addCleanup(shutil.rmtree, self.root, True)
        for rel, text in (("calc.py", CALC), ("test_calc.py", TEST)):
            with open(os.path.join(self.root, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
        self.names = sorted(os.listdir(self.root))

    def rows(self, changed=()):
        return smith._untested_list(self.root, self.names, changed).split("\n")

    def test_the_look_reads_the_same_untested_functions_as_the_review(self):  # one helper for both, not two
        survey = funcreview.FuncTree(self.root)
        want = [f"{r['file']}: {r['symbol']}" for r in survey.leads()[0]]
        self.assertEqual(self.rows(), want)
        self.assertIn("calc.py: mul", self.rows())
        self.assertNotIn("calc.py: add", self.rows(), "test_calc.py names add")

    def test_the_functions_this_run_changed_come_first_and_are_labelled(self):
        got = self.rows(changed={"calc.py"})
        self.assertEqual(got[0].split(" (")[0], "calc.py: mul")
        self.assertTrue(all(r.endswith("(in a file this run changed)") for r in got[:2]), got)
        self.assertFalse(any(r.endswith("(in a file this run changed)") for r in got[2:]), got)

    def test_a_tree_with_no_test_file_has_no_list_and_the_look_has_the_rest(self):
        only = tempfile.mkdtemp(prefix="t4392-nt-")
        self.addCleanup(shutil.rmtree, only, True)
        with open(os.path.join(only, "calc.py"), "w", encoding="utf-8") as fh:
            fh.write(CALC)
        self.assertEqual(smith._untested_list(only, ["calc.py"]), "")
