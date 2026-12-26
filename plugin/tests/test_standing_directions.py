"""T-7106 (T-8268 steps 13-16): one runnable check per standing direction recorded in T-6611 (each decision's --check points
here). The wording of each direction lives in plugin/templates/standing-directions.md; each check reads that line and
asserts its distinctive terms, so an edit that drops a direction turns its check red. Like test_standing_steers, the
checks prove the wording, not that the code honours it. Run: python3 plugin/tests/run.py test_standing_directions"""
import os
import re
import unittest

from helpers import PLUGIN, read_text

SOURCE = os.path.join(PLUGIN, "templates", "standing-directions.md")
# the eight directions, in T-6611's order: id, and the terms that must all appear in the direction's own line
DIRECTIONS = {
    "T-3136": ("GIL", "design constraint", "processes", "asyncio", "1-vs-N"),
    "T-3838": ("everything the user sends", "fast", "efficient", "cheap", "high quality", "newest message wins"),
    "T-3848": ("5-hour usage window", "Claude Code", "weekly, token, USD"),
    "T-3863": ("every surface", "callers", "tests", "docs", "config", "migrations", "evidence"),
    "T-3894": ("UI quality", "loading, empty, error, disabled, focus, overflow", "responsive", "accessible"),
    "T-5510": ("prevent conflicts", "inspect the target state first", "sync with base", "root causes and their siblings"),
    "T-5773": ("Sampo is the product", "Claude Code is one surface", "thin adapter", "non-Claude-Code path"),
    "T-6059": ("one tenth of native Claude Code cost", "every consumer", "a cost regression is a defect"),
}


def lines():
    """{id: the direction's line} read from the source, one line per 'Standing (T-N):' entry."""
    out = {}
    for line in read_text(SOURCE).splitlines():
        m = re.match(r"Standing \((T-\d+)\): (.+)", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


class StandingDirections(unittest.TestCase):
    def test_the_source_holds_exactly_the_eight_directions(self):
        self.assertEqual(sorted(lines()), sorted(DIRECTIONS))

    def test_T_3136_the_gil_is_a_design_constraint(self):
        self.assertIn("GIL", lines()["T-3136"])
        for term in DIRECTIONS["T-3136"][1:]:
            self.assertIn(term, lines()["T-3136"])

    def test_T_3838_build_the_direction_from_everything_the_user_sends(self):
        for term in DIRECTIONS["T-3838"]:
            self.assertIn(term, lines()["T-3838"])

    def test_T_3848_no_five_hour_window_for_claude_code(self):
        for term in DIRECTIONS["T-3848"]:
            self.assertIn(term, lines()["T-3848"])

    def test_T_3863_every_surface_of_a_change_is_mapped_and_proved(self):
        for term in DIRECTIONS["T-3863"]:
            self.assertIn(term, lines()["T-3863"])

    def test_T_3894_ui_quality_is_an_acceptance_criterion(self):
        for term in DIRECTIONS["T-3894"]:
            self.assertIn(term, lines()["T-3894"])

    def test_T_5510_conflicts_and_rework_are_prevented_inside_the_task(self):
        for term in DIRECTIONS["T-5510"]:
            self.assertIn(term, lines()["T-5510"])

    def test_T_5773_sampo_wide_not_claude_code_only(self):
        for term in DIRECTIONS["T-5773"]:
            self.assertIn(term, lines()["T-5773"])

    def test_T_6059_cost_is_one_tenth_of_native_claude_code(self):
        for term in DIRECTIONS["T-6059"]:
            self.assertIn(term, lines()["T-6059"])


if __name__ == "__main__":
    unittest.main()
