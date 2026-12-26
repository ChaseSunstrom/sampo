"""T-14851: the words help of `sampo plugins` names every action it accepts, commands included."""
import argparse
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))

from helpers import ForemanTestCase  # noqa: E402


class PluginsWordsHelp(ForemanTestCase):
    def test_words_help_names_every_plugins_action(self):
        from sampo import cli
        sub = next(a for a in cli._build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        plugins = sub.choices["plugins"]
        action = next(a for a in plugins._actions if a.dest == "action")
        words = next(a for a in plugins._actions if a.dest == "words")
        missing = [name for name in action.choices
                   if not re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", words.help or "")]
        self.assertEqual(missing, [], "the words help must name every action it takes")
        self.assertIn("commands", words.help)


if __name__ == "__main__":
    unittest.main()
