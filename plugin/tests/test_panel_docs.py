"""Keep the operator's kit guide in step with the registered drawings and Board map."""
import unittest
from pathlib import Path

from helpers import SampoTestCase  # noqa: F401
from sampo import panels, panelfeed


class Guide(unittest.TestCase):
    def test_drawing_and_feed_tables_match_registry(self):
        docs = Path(panels.ROOT, "docs")
        text = (docs / "panels.md").read_text()
        for name, entry in panels.kit().KINDS.items():
            self.assertIn(f"| {name} | {entry['brief']} | {entry['moves']} |", text)
        for part, kind in panelfeed.PARTS.items():
            self.assertIn(f"| {part} | {kind} |", text)
        for action in ("sample", "sheet", "render", "plan", "live", "kinds", "qa", "pin"):
            self.assertIn("sampo panels " + action, text)
        for name in ("KIT_VERSION", "panel_pins.json", "sampo measure kit-gaps --max 0", "empty",
                     "--cells", "--term", "animateTransform", "animateMotion", "4.5 to 1"):
            self.assertIn(name, text)
        section = (docs / "board.md").read_text().split("## The kit\n")[1].split("\n## ")[0]
        self.assertIn("(panels.md)", section)
