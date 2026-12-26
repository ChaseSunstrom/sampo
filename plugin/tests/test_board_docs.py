"""T-4328. The documented index follows actual Board titles, kit kinds and snapshot reads."""
from pathlib import Path
import re

from helpers import SampoTestCase
from sampo import boardkit, boardspecs, panelfeed, panels
from test_boardkit import readings
from test_panel_feed import snapshot


class Index(SampoTestCase):
    def test_modern_index_matches_entries_and_fields(self):
        doc = (Path(panels.ROOT) / "docs/board.md").read_text()
        rows = re.findall(r"^\| ([a-z]+) \| ([^|]+) \| ([a-z]+) \| (.+) \|$", doc, re.M)
        snap = snapshot(3)
        snap.update(readings())
        entries = boardkit.panels(snap)
        self.assertCountEqual([(k, t, kind) for k, t, kind, _ in rows],
                              [(r["key"], r["title"], r["kind"]) for r in entries])
        extras = {spec["key"]: spec["build"] for spec in boardspecs.discover()}

        class Reads(dict):
            def __init__(self, prefix, data):
                super().__init__(data)
                self.prefix = prefix

            def get(self, key, *args):
                seen.add(self.prefix + key)
                return super().get(key, *args)

        snap["board"] = Reads("board.", snap["board"])
        snap["stats"] = Reads("stats.", snap["stats"])
        tracked = Reads("", snap)
        for key, _, _, fields in rows:
            seen = set()
            if key in extras:
                extras[key](tracked, dict(clean=str, machine=Reads("machine.", {"projects": []})))
            else:
                panelfeed._Feed(tracked).panel(key)
                seen.discard("project")  # shared provenance tag
            seen.difference_update({"board", "stats", "all"})
            self.assertTrue(seen, key)
            self.assertLessEqual(seen, set(re.findall(r"`([a-z_.]+)`", fields)), key)

    def test_how_each_view_draws_is_documented(self):
        """T-5175: the board doc says how All, Network and the Forge look draw, and the fallbacks."""
        doc = (Path(panels.ROOT) / "docs/board.md").read_text()
        self.assertIn("## How each view draws", doc)
        section = doc.split("## How each view draws", 1)[1].split("\n## ", 1)[0]
        for view in ("**All**", "**Network**", "**Forge look**"):
            self.assertIn(view, section)
        all_line = next(l for l in section.splitlines() if l.startswith("- **All**"))
        self.assertIn("one kit picture per panel", all_line)
        self.assertIn("sensitive", all_line)
        self.assertIn("name only", all_line)
        net_line = next(l for l in section.splitlines() if l.startswith("- **Network**"))
        self.assertIn("kit picture", net_line)
        self.assertIn("as text", net_line)
        self.assertIn("canvas", net_line)
        forge_line = next(l for l in section.splitlines() if l.startswith("- **Forge look**"))
        self.assertIn("canvas", forge_line)
