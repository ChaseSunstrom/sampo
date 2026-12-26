"""T-6462: the `sampo panels` help text names how many kinds of mechanism the panel kit draws; it said 29 while the kit has
30 (the load kind). The count in the help must be the kit's count, so a new kind cannot leave the help behind again."""
import os
import re
import unittest

from helpers import ForemanTestCase

CLI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "sampo", "cli.py")


class HelpKinds(ForemanTestCase):
    def test_mechanism_kinds_in_the_help_match_the_panel_kit(self):  # T-6462
        kinds = [line for line in self.fm("panels", "kinds").stdout.splitlines() if line.strip()]  # one row per kind
        with open(CLI, encoding="utf-8") as f:
            said = re.search(r"(\d+) kinds of mechanism", f.read())
        self.assertIsNotNone(said, "the panels help names its kinds of mechanism")
        self.assertEqual(int(said.group(1)), len(kinds), "the help's count is the kit's count")


if __name__ == "__main__":
    unittest.main()
