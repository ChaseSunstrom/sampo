"""T-6123: a long tool result is shrunk for the model and its original kept under a folder; a result that cannot be encoded
or stored is sent whole, never ending the run."""
import shutil
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo import toolcompress


class Shrink(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="toolcompress-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def test_a_lone_surrogate_is_stored_and_the_shrunk_result_is_still_fetched(self):  # T-6123 review: a JSON \ud800 escape
        text = "log line \ud800 " * 40
        with mock.patch.object(toolcompress, "_shrinker", return_value=lambda t, ref: "short"):
            out, sid = toolcompress.shrink(text, self.root)
        self.assertEqual(out, "short")
        self.assertIn("log line", toolcompress.fetch(self.root, sid))

    def test_a_result_that_cannot_be_stored_is_sent_whole(self):  # T-6123 review: a full disk ends no run
        with mock.patch.object(toolcompress, "_shrinker", return_value=lambda t, ref: "short"), \
                mock.patch.object(toolcompress, "_store", side_effect=OSError("disk full")):
            self.assertEqual(toolcompress.shrink("x" * 500, self.root), (None, None))
