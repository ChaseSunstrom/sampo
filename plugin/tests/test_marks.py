"""T-1555: fm marks: the icon set shares one 24 grid and one stroke, the empty states are built from it, the wordmark is
valid SVG with its name escaped, and the font shelf marks the vetted pairings installed here."""
import json
import os
import re
import unittest
import xml.etree.ElementTree as ET

from helpers import ForemanTestCase

from sampo import marks

SVG = "{http://www.w3.org/2000/svg}"


class Marks(ForemanTestCase):
    def test_icons_share_one_grid_and_one_stroke(self):
        out = os.path.join(self.tmp, "icons")
        got = json.loads(self.fm("marks", "icons", "--out", out, "--json").stdout)
        self.assertEqual(len(got["files"]), len(marks.ICONS) + 1)
        for name in marks.ICONS:
            root = ET.parse(os.path.join(out, f"{name}.svg")).getroot()
            self.assertEqual((root.get("viewBox"), root.get("stroke-width"), root.get("fill"), root.get("stroke"),
                              root.get("stroke-linecap")), ("0 0 24 24", "2", "none", "currentColor", "round"), name)
            self.assertEqual([el.tag for el in root], [SVG + "path"], name)
            nums = [float(x) for x in re.findall(r"-?\d*\.?\d+", root[0].get("d"))]
            self.assertTrue(all(-21 <= n <= 23 for n in nums), (name, nums))
        sprite = ET.parse(os.path.join(out, "icons.svg")).getroot()
        self.assertEqual([s.get("id") for s in sprite], list(marks.ICONS))
        self.fm("marks", "icons", "--out", out, "--stroke", "1.5")
        self.assertEqual(ET.parse(os.path.join(out, "home.svg")).getroot().get("stroke-width"), "1.5")
        self.assertNotEqual(self.fm("marks", "icons", "--stroke", "9", check=False).returncode, 0)

    def test_empty_states_are_drawn_from_the_icons(self):
        out = os.path.join(self.tmp, "empty")
        self.fm("marks", "empty", "--out", out)
        for name, (icon, title, line) in marks.EMPTY.items():
            self.assertLessEqual(len(line), marks.LINE, name)  # it fits the 240 width
            root = ET.parse(os.path.join(out, f"{name}.svg")).getroot()
            g = root.find(SVG + "g")
            self.assertEqual(g[0].get("d"), marks.ICONS[icon])
            self.assertAlmostEqual(float(g.get("stroke-width")) * 3, 2.0, places=3)  # the icons' stroke, scaled back
            self.assertIn(title, [t.text for t in root.iter(SVG + "text")])

    def test_the_wordmark_is_valid_svg_and_the_same_for_the_same_name(self):
        text = self.fm("marks", "wordmark", "R&D <Lab>").stdout
        root = ET.fromstring(text)
        self.assertEqual(root.get("aria-label"), "R&D <Lab>")
        self.assertEqual([t.text for t in root.iter(SVG + "text")], ["R", "R&D <Lab>"])
        self.assertEqual(marks.wordmark("R&D <Lab>"), marks.wordmark("R&D  <Lab>"))
        self.assertNotEqual(marks.wordmark("Atlas"), marks.wordmark("Beacon"))

    def test_the_font_shelf_marks_what_is_installed(self):
        rows = marks.shelf({"Inter", "Noto Sans", "Noto Serif"})
        self.assertEqual(rows[0]["have"], [True, False])
        self.assertIn({"heading": "Noto Sans", "body": "Noto Serif", "have": [True, True]},
                      [{k: r[k] for k in ("heading", "body", "have")} for r in rows])
        self.assertEqual(self.fm("marks", "fonts", check=False).returncode, 0)
        try:
            import fontTools  # noqa: F401
        except ImportError:
            p = self.fm("marks", "fonts", "--subset", "x.ttf", "--text", "abc", "--out", "y.woff2", check=False)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("fontTools", p.stderr + p.stdout)


class LogoMarks(unittest.TestCase):
    """T-6517: seeded marks (monogram, geometric, pixel, emblem, wordmark, abstract glyph) built from a name and its
    meaning, many variants per run, each checked at favicon (16) and hero (256) size, in colour and mono, in both
    themes; the best of N is judged."""

    def test_every_kind_builds_valid_svg_from_a_name_and_meaning(self):
        for kind in marks.MARK_KINDS:
            svg = marks.seeded_mark("Atlas", "a map of the night sky", seed=1, kind=kind)
            root = ET.fromstring(svg)
            self.assertEqual(root.tag, SVG + "svg", kind)
            self.assertIsNotNone(root.get("viewBox"), kind)

    def test_the_same_seed_gives_the_same_mark_and_another_seed_a_variant(self):
        for kind in marks.MARK_KINDS:
            a = marks.seeded_mark("Atlas", "a map of the night sky", seed=7, kind=kind)
            self.assertEqual(a, marks.seeded_mark("Atlas", "a map of the night sky", seed=7, kind=kind), kind)
            variants = {marks.seeded_mark("Atlas", "a map of the night sky", seed=s, kind=kind) for s in range(1, 9)}
            self.assertGreater(len(variants), 1, kind)

    def test_the_name_and_meaning_shape_the_mark(self):
        a = marks.seeded_mark("Atlas", "a map of the night sky", seed=1, kind="geometric")
        self.assertNotEqual(a, marks.seeded_mark("Beacon", "a lighthouse on the coast", seed=1, kind="geometric"))
        self.assertNotEqual(a, marks.seeded_mark("Atlas", "a map of the night sky", seed=1, kind="pixel"))

    def test_every_variant_passes_favicon_hero_mono_and_both_themes(self):
        for kind in marks.MARK_KINDS:
            for seed in range(1, 6):
                svg = marks.seeded_mark("Atlas", "a map of the night sky", seed=seed, kind=kind)
                self.assertEqual(marks.checks(svg), [], (kind, seed))
                self.assertEqual(marks.checks(svg, mono=True), [], (kind, seed, "mono"))

    def test_the_checks_refuse_a_mark_that_is_illegible(self):
        pale = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M2 2h20v20H2z" fill="#f4f4f5"/>'
                '</svg>')
        self.assertIn("light", " ".join(marks.checks(pale)))  # a near-white mark vanishes on the light page
        thin = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M2 12h20" stroke="#000" '
                'stroke-width="0.2"/></svg>')
        self.assertIn("16", " ".join(marks.checks(thin)))  # a hairline under a pixel at favicon size

    def test_a_colour_inherited_from_a_group_is_measured(self):
        grouped = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><g fill="#f4f4f5">'
                   '<path d="M2 2h20v20H2z"/></g></svg>')
        self.assertIn("light", " ".join(marks.checks(grouped)))

    def test_a_style_attribute_or_stylesheet_is_refused_as_unmeasured(self):
        styled = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M2 2h20v20H2z" '
                  'style="fill:#f4f4f5"/></svg>')
        sheeted = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><style>path{fill:#f4f4f5}</style>'
                   '<path d="M2 2h20v20H2z"/></svg>')
        self.assertNotEqual(marks.checks(styled), [])
        self.assertNotEqual(marks.checks(sheeted), [])

    def test_a_zero_size_ground_does_not_hide_a_white_element_on_the_ground(self):
        hidden_ground = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
                         '<rect data-role="ground" width="0" height="0" fill="#000000"/>'
                         '<path d="M2 2h20v20H2z" fill="#ffffff" data-on="ground"/></svg>')
        self.assertNotEqual(marks.checks(hidden_ground), [])

    def test_best_of_n_returns_a_passing_mark_and_its_judgement(self):
        best = marks.best_of("Atlas", "a map of the night sky", n=8, seed=3, kind="emblem")
        self.assertEqual(best["candidates"], 8)
        self.assertEqual(best["checks"], [])
        self.assertTrue(best["svg"].startswith("<svg"))
        self.assertGreaterEqual(best["score"], 0)
        self.assertEqual(best, marks.best_of("Atlas", "a map of the night sky", n=8, seed=3, kind="emblem"))

    def test_best_of_by_default_is_not_one_kind(self):
        kinds = {marks.best_of("Atlas", "a map of the night sky", seed=s)["kind"] for s in range(1, 11)}
        self.assertGreater(len(kinds), 1, kinds)

    def test_the_meaning_alone_changes_every_kind(self):
        base = "a map of the night sky"
        family = marks._hash("meaning", base) % 3
        other = next(m for m in ("a lighthouse on the coast", "a loom", "a tide table", "a seed bank")
                     if marks._hash("meaning", m) % 3 != family)  # the meaning's only input is its shape family
        for kind in marks.MARK_KINDS:
            a = marks.seeded_mark("Atlas", base, seed=1, kind=kind)
            self.assertNotEqual(a, marks.seeded_mark("Atlas", other, seed=1, kind=kind), kind)

    def test_a_meaning_in_the_same_family_gives_the_same_mark(self):
        base = "a map of the night sky"
        family = marks._hash("meaning", base) % 3
        same = next(m for m in ("a lighthouse on the coast", "a loom", "a tide table", "a seed bank", "a fern")
                    if marks._hash("meaning", m) % 3 == family)
        for kind in marks.MARK_KINDS:
            self.assertEqual(marks.seeded_mark("Atlas", base, seed=1, kind=kind),
                             marks.seeded_mark("Atlas", same, seed=1, kind=kind), kind)

    def test_a_name_with_control_characters_still_makes_valid_svg(self):
        for kind in marks.MARK_KINDS:
            ET.fromstring(marks.seeded_mark("A\x01B", seed=1, kind=kind))  # XML 1.0 forbids the control character

    def test_an_unknown_or_empty_kind_and_no_candidates_are_refused(self):
        for kind in ("nope", ""):
            with self.assertRaises(ValueError, msg=kind):
                marks.seeded_mark("Atlas", seed=1, kind=kind)
        with self.assertRaises(ValueError):
            marks.best_of("Atlas", n=0)

    def test_the_wordmark_is_wide_enough_for_its_name(self):
        name = "W" * 40
        root = ET.fromstring(marks.seeded_mark(name, seed=1, kind="wordmark"))
        self.assertGreaterEqual(float(root.get("viewBox").split()[2]), 56 + 0.6 * 26 * len(name))

    def test_the_checks_measure_colour_inherited_from_a_group_or_set_by_style(self):
        grouped = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><g fill="#f4f4f5">'
                   '<path d="M2 2h20v20H2z"/></g></svg>')
        self.assertNotEqual(marks.checks(grouped), [])  # the path's fill is the group's near-white
        styled = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
                  '<path d="M2 2h20v20H2z" style="fill:#f4f4f5"/></svg>')
        self.assertNotEqual(marks.checks(styled), [])  # a style attribute can hide any colour
        sheeted = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><style>path{fill:#f4f4f5}</style>'
                   '<path d="M2 2h20v20H2z" fill="#0b0d12"/></svg>')
        self.assertNotEqual(marks.checks(sheeted), [])  # a stylesheet can override the attribute

    def test_a_zero_size_ground_does_not_hide_a_white_element(self):
        flat = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'
                '<rect data-role="ground" x="0" y="0" width="0" height="0" fill="#0b0d12"/>'
                '<text data-on="ground" x="24" y="33" fill="#ffffff">A</text></svg>')
        self.assertNotEqual(marks.checks(flat), [])  # the ground is not drawn, so white on it is on the light page

    def test_the_checks_refuse_a_viewbox_that_is_not_a_size(self):
        nan = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 nan nan"><path d="M2 12h20" stroke="#6b7280" '
               'stroke-width="1000"/></svg>')  # a colour that clears 3:1 on both pages, so only the size is wrong
        self.assertNotEqual(marks.checks(nan), [])


if __name__ == "__main__":
    unittest.main()
