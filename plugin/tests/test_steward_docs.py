"""The steward guide covers actual parser choices, classifiers and measurements."""
# map-links: plugin/lib/sampo/steward.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/measure.py
import argparse
from pathlib import Path
import re
import unittest

from helpers import PLUGIN
from sampo import cli, measure, steward_head


class Guide(unittest.TestCase):
    def test_guide_examples_cover_real_actions_heads_and_measures(self):
        guide = (Path(PLUGIN).parent / "docs" / "steward.md").read_text()
        parser = cli.build_parser()
        sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
        actions = next(a.choices for a in sub.choices["steward"]._actions if a.dest == "action")
        self.assertEqual(set(actions), set(re.findall(r"`sampo steward ([a-z]+)", guide)))
        for use in steward_head.HEADS:
            self.assertIn(f"`{use}`", guide)
        self.assertEqual({m for m in measure.MEASURES if m.startswith("steward-")},
                         set(re.findall(r"`sampo measure (steward-[a-z-]+)", guide)))
