"""T-13849: class results depend on their runner even when the class never reads that file."""
# map-links: plugin/tests/run.py
import hashlib
from pathlib import Path
import unittest
from unittest import mock

import run


class RunnerDigest(unittest.TestCase):
    def test_the_embedded_sum_matches_the_actual_runner_bytes(self):
        expected = hashlib.sha1(Path(run.__file__).read_bytes()).hexdigest()
        self.assertEqual(run.RUNNER_SUM, expected)
        self.assertEqual(run._runner_sum(), expected)

    def test_an_unreadable_runner_has_an_explicit_sentinel(self):
        with mock.patch("builtins.open", side_effect=OSError("missing runner")):
            self.assertEqual(run._runner_sum(), "unreadable")

    def test_same_values_have_a_stable_digest_and_changed_inputs_invalidate_it(self):
        values = {"a.py": "one", "b.py": "two"}
        before = run.digest(sorted(values), values.get)
        self.assertEqual(before, run.digest(sorted(values), values.get))
        values["a.py"] = "changed"
        self.assertNotEqual(before, run.digest(sorted(values), values.get))

    def test_changed_runner_invalidates_a_class_that_reads_no_files(self):
        before = run.digest([], lambda path: self.fail(path))
        with mock.patch.object(run, "RUNNER_SUM", hashlib.sha1(b"different runner").hexdigest()):
            self.assertNotEqual(before, run.digest([], lambda path: self.fail(path)))
