"""T-5182 (child k14 of T-4338, Moons at scale): the Moons page filters by grounding and badges a drawn moon. The Grounding
select filters the kept moons with the other filters; a drawn moon's block is a badge; rows without ground or draw still
render; the new text goes in through textContent only."""
# map-links: site/genesis/genesis.js site/genesis/index.html site/genesis/genesis.css plugin/tests/genesis_page.js
import json
import os
import re
import shutil
import subprocess
import unittest

from helpers import read_text

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GDIR = os.path.join(ROOT, "site", "genesis")


class MoonsGrounding(unittest.TestCase):
    def test_the_select_offers_any_new_partial_and_built_inside_the_catalogue_bar(self):
        html = read_text(os.path.join(GDIR, "index.html"))
        m = re.search(r'<select id="cat-ground"[^>]*>(.*?)</select>', html, re.S)
        self.assertTrue(m, "a Grounding select sits in the catalogue bar")
        self.assertEqual(re.findall(r'<option value="([^"]*)"', m.group(1)), ["", "new", "partial", "built"])
        self.assertIn("Grounding<", html.replace("<label>", "").replace("\n", ""), "the control is labelled")
        bar = html[html.index('class="cat-bar"'):]
        self.assertLess(bar.index('id="cat-ground"'), bar.index('id="cat-fam"'), "it sits with the other filters")

    def test_the_grounding_filter_and_badge_are_wired_in_genesis_js_through_textcontent(self):
        js = read_text(os.path.join(GDIR, "genesis.js"))
        body = re.search(r"function moonsCatalogue\(\)(.*?)\n  }\n", js, re.S)
        self.assertTrue(body, "moonsCatalogue is there to read")
        text = body.group(1)
        self.assertNotIn("innerHTML", text, "the grounding text goes in through textContent only")
        self.assertIn('$("cat-ground")', text)
        self.assertIn('groundSel.addEventListener("change", apply)', text, "changing the select re-filters")
        self.assertIn("r.ground", text, "a row's ground filters the view")

    def test_the_page_filters_grounds_with_the_other_filters_and_badges_a_drawn_moon(self):
        if not shutil.which("node"):
            self.skipTest("no node to run the page")
        out = subprocess.run([shutil.which("node"), os.path.join(ROOT, "plugin", "tests", "genesis_page.js"), GDIR, "grounding"],
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(json.loads(out.stdout or "{}"), {"select": True, "markup": False, "any": True, "queued": True, "bare": True,
                                                         "new": True, "badge": True, "tier": True, "grid": True, "partial": True,
                                                         "reset": True}, out.stderr)


if __name__ == "__main__":
    unittest.main()
