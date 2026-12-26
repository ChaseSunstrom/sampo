"""One bounded representation for all trained decisions, stable across UTF-8 inputs."""
# map-links: plugin/lib/sampo/steward_head.py, plugin/lib/sampo/steward.py
import unittest

from helpers import PLUGIN
from sampo import steward, steward_head as head


class Features(unittest.TestCase):
    def test_each_head_trains_the_same_bounded_features_and_keeps_no_prose(self):
        text = "tarkistus ääkkönen update timeout " * 5000
        features = steward._features(text)
        self.assertGreater(len(features), 1)
        self.assertLessEqual(sum(features.values()), 2 * steward.MAX_TOKENS)
        self.assertTrue(all(0 <= k < steward.DIM for k in features))
        self.assertEqual(features, steward._features(text[:steward.MAX_CLIP]))
        for use, classes in head.HEADS.items():
            model = head.train([(text, classes[0]), (text, "invalid")], classes)
            self.assertTrue(head._valid(model, use))
            self.assertEqual(model["docs"], {classes[0]: 1})
            self.assertEqual(model["words"][classes[0]], {str(k): v for k, v in features.items()})
            self.assertIsNone(head.predict(model, ""))
