"""T-10497: the bigmodel how-to (docs/bigmodel.md) names the three actions and the follow-ups, and every flag it shows is a
flag `sampo bigmodel --help` lists."""
import os
import re

from helpers import ForemanTestCase

DOC = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "bigmodel.md")


def read_doc():
    with open(DOC, encoding="utf-8") as f:
        return f.read()


class HowTo(ForemanTestCase):
    def test_the_how_to_names_fit_route_and_squeeze(self):
        text = read_doc()
        for action in ("fit", "route", "squeeze"):
            self.assertRegex(text, rf"sampo bigmodel {action}\b", action)

    def test_the_how_to_names_the_two_follow_ups_by_id_and_by_what_they_are(self):
        text = read_doc()
        self.assertRegex(text, r"T-10488[^\n]*\n?[^\n]*[Ss]peculative decoding")
        self.assertRegex(text, r"T-10489[^\n]*\n?[^\n]*[Dd]istillation")
        self.assertIn("frontier", text)

    def test_every_flag_the_how_to_shows_is_a_flag_of_the_verb(self):
        help_text = self.fm("bigmodel", "--help").stdout
        flags = set(re.findall(r"(?<![\w-])--[a-z][a-z-]+", read_doc()))
        self.assertTrue({"--target", "--runner", "--margin", "--nvme"} <= flags)
        self.assertEqual(sorted(f for f in flags if f not in help_text), [])

    def test_help_lists_all_three_actions(self):
        h = self.fm("bigmodel", "--help").stdout
        self.assertIn("{fit,route,squeeze}", h)
        for word in ("route", "squeeze", "--runner", "--margin"):
            self.assertIn(word, h)
