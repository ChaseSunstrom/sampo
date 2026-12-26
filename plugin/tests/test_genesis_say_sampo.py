"""T-5062. Render a raw next-action string, outside the exporter’s rename pass."""
# map-links: site/genesis/genesis.js, plugin/tests/genesis_page.js
import json
from pathlib import Path
import shutil
import subprocess
import unittest


class GenesisSaySampo(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "no node to run the page")
    def test_both_command_names_are_rewritten_at_word_boundaries(self):
        fixture = Path(__file__).with_name("genesis_page.js")
        page = fixture.parents[2] / "site" / "genesis"
        out = subprocess.run(["node", fixture, page, "say"], capture_output=True, text=True, timeout=30, check=True)
        rendered = json.loads(out.stdout)
        self.assertEqual(rendered["actions"], ["Try sampo rune spec, sampo rune check, sampo rune-like and sampo rune. "
                                               "Keep sampo genesis2. Also sampo decide, check.run and Sampo."])
        self.assertTrue(rendered["arm"])
