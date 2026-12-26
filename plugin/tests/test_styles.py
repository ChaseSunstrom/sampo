"""T-6514: style packs composed from the axes (type pairing, palette family, surface, density, corner and stroke, motion),
each checked for contrast in both themes and catalogued with a preview; seeded per run, so a run never repeats a pack
another run made."""
import copy
import unittest
import xml.etree.ElementTree as ET

from helpers import PLUGIN  # noqa: F401: puts plugin/lib on sys.path for sampo

from sampo import design, styles  # noqa: E402

SVG = "{http://www.w3.org/2000/svg}"


class StylePacks(unittest.TestCase):
    def test_packs_compose_from_the_axes(self):
        got = styles.packs(1, 12)
        self.assertEqual(len(got), 12)
        for p in got:
            self.assertEqual(set(p["axes"]), set(styles.AXES), p["id"])
            for axis, choice in p["axes"].items():
                self.assertIn(choice, styles.AXES[axis], (axis, choice))
            self.assertEqual(p["surface"]["name"], p["axes"]["surface"])
            self.assertEqual(p["palette"]["seed"].lower(), styles.FAMILIES[p["axes"]["palette"]])

    def test_hundreds_of_distinct_packs_are_possible(self):
        self.assertGreaterEqual(styles.space_size(), 300)
        got = styles.packs(2, 300)
        self.assertEqual(len(got), 300)
        self.assertEqual(len({p["id"] for p in got}), 300)

    def test_every_pack_passes_contrast_in_both_themes(self):
        for p in styles.packs(3, 40):
            self.assertEqual(styles.failures(p["palette"]), [], p["id"])
            self.assertEqual({pr["theme"] for pr in p["palette"]["proofs"]}, {"light", "dark"}, p["id"])

    def test_a_pack_that_fails_dark_is_refused(self):
        pal = copy.deepcopy(design.palette("#1d4ed8"))
        pal["dark"]["text"] = dict(pal["dark"]["surface"])  # text the colour of its own surface: 1:1 in dark
        bad = styles.failures(pal)
        self.assertIn(("dark", "text", "surface"), [(f["theme"], f["fg"], f["bg"]) for f in bad])
        self.assertTrue(all(f["ratio"] < f["need"] for f in bad))
        with self.assertRaises(ValueError):
            styles.build(styles.packs(1, 1)[0]["axes"], palette=pal)

    def test_two_seeded_runs_do_not_repeat_a_pack(self):
        first = styles.packs(1, 60)
        second = styles.packs(2, 60, avoid=[p["id"] for p in first])
        self.assertEqual(len({p["id"] for p in second}), 60)
        self.assertEqual({p["id"] for p in first} & {p["id"] for p in second}, set())

    def test_default_runs_with_different_seeds_do_not_repeat_a_pack(self):
        first = styles.packs(11, 300)
        second = styles.packs(12, 300)
        self.assertEqual({p["id"] for p in first} & {p["id"] for p in second}, set())

    def test_the_same_seed_gives_the_same_packs(self):
        self.assertEqual([p["id"] for p in styles.packs(5, 20, avoid=())],
                         [p["id"] for p in styles.packs(5, 20, avoid=())])
        self.assertNotEqual([p["id"] for p in styles.packs(5, 20, avoid=())],
                            [p["id"] for p in styles.packs(6, 20, avoid=())])

    def test_each_pack_has_a_preview_that_is_svg(self):
        for p in styles.packs(4, 3):
            root = ET.fromstring(p["preview"])
            self.assertEqual(root.tag, SVG + "svg", p["id"])
            self.assertIn(p["palette"]["light"]["surface"]["hex"], p["preview"])
            self.assertIn(p["palette"]["dark"]["surface"]["hex"], p["preview"])


if __name__ == "__main__":
    unittest.main()
