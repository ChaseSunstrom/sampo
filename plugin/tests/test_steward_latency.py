"""Time the full bounded feature and prediction step for every local classifier."""
# map-links: plugin/lib/sampo/steward_head.py
from statistics import median
import time
import unittest
from unittest import mock

from helpers import cpu_scale
from sampo import models, steward_head as head


class Latency(unittest.TestCase):
    def test_per_head_cpu_bound_includes_feature_extraction_and_abstention(self):
        bound = 5 * cpu_scale()
        for name, classes in head.HEADS.items():
            model = head.train([("parser restore runtime", classes[0]), ("diagram handbook", classes[1])] * 24, classes)
            samples = []
            with mock.patch.object(models, "complete", side_effect=AssertionError), \
                    mock.patch.object(models, "registry", side_effect=AssertionError):
                for i in range(41):
                    text = ("parser restore runtime " if i % 2 else "unrelated ") * 200
                    start = time.process_time()
                    guess = head.predict(model, text)
                    samples.append((time.process_time() - start) * 1000)
                    self.assertEqual(bool(guess), bool(i % 2))
            self.assertLess(median(samples), bound, name)
