"""T-5153 (child k4 of T-4327): every moving kind moves by the kit's SMIL, one loop. Every registered kind declares moves
(what moves, or "still"); a moving kind carries animation made by the _anim, _ride and _spin helpers, every dur a whole
division of panelkit.LOOP_S so the loop closes; a quarter of the loop reads differently from its start; a still kind
carries no animation element. Each test draws the kind's own sample through the kit, the way a card does."""
import re
import unittest

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)
from sampo import panelmotion, panels

kit = panels.kit()
ANIM = re.compile(r"<(animate|animateMotion|animateTransform)\b")
DUR = re.compile(r'\bdur="([\d.]+)s"')


def drawn(name, scheme="dark"):
    p = dict(kind=name, title=name, data=kit.KINDS[name]["sample"], w=kit.DEF_W, h=kit.DEF_H)
    return kit.panel_svg(p, kit.theme("board", scheme), 1, "p")


class Declared(unittest.TestCase):
    def test_every_registered_kind_declares_what_moves_or_still(self):
        for name, k in kit.KINDS.items():
            self.assertIsInstance(k.get("moves"), str, name)
            self.assertTrue(k["moves"].strip(), name)

    def test_the_loop_is_a_whole_number_of_seconds_the_helpers_divide(self):
        self.assertEqual(kit.LOOP_S, 12)
        for n in (.1, .3, .7, 1.1, 1.8, 2.2, 3.6, 5, 9, 40, 100):
            for text in (kit._anim("x", "0;1", n), kit._ride("M0 0L1 1", n), kit._spin(0, 0, n)):
                dur = float(DUR.search(text).group(1))
                self.assertAlmostEqual(kit.LOOP_S / dur, round(kit.LOOP_S / dur), places=6, msg=f"{n} -> {dur}")


class Moves(unittest.TestCase):
    def test_a_moving_kind_carries_animation_whose_every_dur_divides_the_loop(self):
        for name, k in kit.KINDS.items():
            if k["moves"] == "still":
                continue
            for scheme in ("dark", "light"):
                svg = drawn(name, scheme)
                self.assertTrue(ANIM.search(svg), f"{name} says it moves ({k['moves']}) but draws no animation")
                for d in DUR.findall(svg):
                    r = kit.LOOP_S / float(d)
                    self.assertAlmostEqual(r, round(r), places=6, msg=f"{name}: dur {d}s does not divide {kit.LOOP_S}")

    def test_a_quarter_of_the_loop_differs_from_its_start_for_a_moving_kind(self):
        for name, k in kit.KINDS.items():
            if k["moves"] == "still":
                continue
            svg = drawn(name)
            self.assertNotEqual(panelmotion.frame(svg, 0.25, kit.LOOP_S), panelmotion.frame(svg, 0, kit.LOOP_S), name)

    def test_the_loop_closes_phase_one_is_phase_zero(self):
        for name, k in kit.KINDS.items():
            if k["moves"] == "still":
                continue
            svg = drawn(name)
            self.assertEqual(panelmotion.frame(svg, 1, kit.LOOP_S), panelmotion.frame(svg, 0, kit.LOOP_S), name)

    def test_a_still_kind_carries_no_animation_element(self):
        for name, k in kit.KINDS.items():
            if k["moves"] == "still":
                self.assertIsNone(ANIM.search(drawn(name)), name)

    def test_a_kind_that_moves_says_it_in_words_not_just_a_flag(self):
        for name, k in kit.KINDS.items():
            if k["moves"] != "still":
                self.assertGreaterEqual(len(k["moves"]), 8, name)


class NoPageMovers(unittest.TestCase):
    def test_no_kind_draws_a_data_p_data_drift_or_data_globe_mark(self):
        for name in kit.KINDS:
            svg = drawn(name)
            for mark in ("data-p=", "data-drift=", "data-globe=", "data-mer="):
                self.assertNotIn(mark, svg, f"{name} still leaves {mark} for a page script to move")


if __name__ == "__main__":
    unittest.main()
