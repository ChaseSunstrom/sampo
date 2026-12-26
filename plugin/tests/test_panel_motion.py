"""T-5148: panelmotion.frame(svg, t, loop_s) evaluates the kit's SMIL subset at phase t of a loop into a static svg: animate
(numeric values, keyTimes, discrete), animateMotion (a path with keyPoints), animateTransform (rotate, translate, scale),
begin offsets as phase shifts. Anything outside the subset is refused by name."""
import math
import re
import time
import unittest
from fractions import Fraction

from helpers import SampoTestCase  # noqa: F401 (puts the sampo package on the path)

from sampo import panelmotion, panelterm, panels

kit = panels.kit()
THEME = kit.theme("board", "dark")


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100" width="200" height="100">{body}</svg>'


def at(body, t, loop=1.0):
    return panelmotion.frame(svg(body), t, loop)


def anim(tag, attrs, inner=""):
    return f"<{tag} {attrs} repeatCount=\"indefinite\">{inner}</{tag}>" if inner else f"<{tag} {attrs} repeatCount=\"indefinite\"/>"


class Forms(unittest.TestCase):
    def test_animate_values_interpolate_linearly_across_the_loop(self):
        body = '<rect x="0" y="0" width="10" height="5">' + anim("animate", 'attributeName="width" values="10;50;10" dur="2s"') + "</rect>"
        self.assertIn('width="30"', at(body, .25, 2), "a quarter of the loop is halfway up the first segment")
        self.assertIn('width="50"', at(body, .5, 2), "the middle key is reached at half the loop")

    def test_key_times_place_the_keys_and_values_stay_numbers(self):
        body = ('<circle cx="0" cy="0" r="1">' + anim("animate", 'attributeName="r" values="0;100;100" keyTimes="0;.2;1" dur="1s"')
                + "</circle>")
        self.assertIn('r="50"', at(body, .1))
        self.assertIn('r="100"', at(body, .6))

    def test_discrete_steps_hold_each_value(self):
        body = ('<rect x="0" y="0" width="4" height="4">'
                + anim("animate", 'attributeName="y" values="0;1" calcMode="discrete" dur="1s"') + "</rect>")
        self.assertIn('y="0"', at(body, .25))
        self.assertIn('y="1"', at(body, .75))

    def test_animate_motion_follows_the_path_by_distance(self):
        body = '<circle cx="0" cy="0" r="3">' + anim("animateMotion", 'path="M0 0L100 0" dur="2s"') + "</circle>"
        self.assertIn('transform="translate(50 0)"', at(body, .5, 2), "half the loop along a 100 unit path")
        self.assertIn('transform="translate(25 0)"', at(body, .25, 2))

    def test_key_points_pick_where_on_the_path_each_key_time_is(self):
        path = "M0 0L100 0L100 100"  # 200 units: the corner is at 0.5
        body = ('<circle cx="0" cy="0" r="3">'
                + anim("animateMotion", f'path="{path}" keyPoints="0;.5;1" keyTimes="0;.5;1" dur="2s"') + "</circle>")
        self.assertIn('transform="translate(50 0)"', at(body, .25, 2))
        self.assertIn('transform="translate(100 50)"', at(body, .75, 2))

    def test_a_relative_path_is_the_same_path(self):
        a = '<circle cx="0" cy="0" r="3">' + anim("animateMotion", 'path="M0 0L100 0L100 100" dur="2s"') + "</circle>"
        b = '<circle cx="0" cy="0" r="3">' + anim("animateMotion", 'path="m0 0l100 0 l0 100" dur="2s"') + "</circle>"
        for t in (0, .3, .7):
            self.assertEqual(at(a, t, 2), at(b, t, 2))

    def test_animate_transform_rotate_turns_about_its_centre(self):
        body = ('<g><rect x="0" y="0" width="1" height="1"/>'
                + anim("animateTransform", 'attributeName="transform" type="rotate" from="0 30 15" to="360 30 15" dur="4s"')
                + "</g>")
        self.assertIn('transform="rotate(90 30 15)"', at(body, .25, 4))

    def test_animate_transform_translate_uses_its_values_and_key_times(self):
        body = ('<g transform="translate(4 6)"><rect x="0" y="0" width="1" height="1"/>'
                + anim("animateTransform", 'attributeName="transform" type="translate" values="0 0;30 0;0 0" keyTimes="0;.5;1" dur="3s"')
                + "</g>")
        self.assertIn('transform="translate(15 0)"', at(body, .25, 3), "SMIL's default additive=replace drops the base translate")

    def test_additive_sum_adds_the_animated_transform_to_the_base(self):
        body = ('<g transform="translate(4 6)"><rect x="0" y="0" width="1" height="1"/>'
                + anim("animateTransform", 'attributeName="transform" type="translate" values="0 0;30 0;0 0" keyTimes="0;.5;1" '
                       'dur="3s" additive="sum"')
                + "</g>")
        self.assertIn('transform="translate(19 6)"', at(body, .25, 3), "the base translate and the animated one add up")

    def test_motion_is_added_after_the_element_own_transform(self):
        body = ('<g><circle cx="0" cy="0" r="3" transform="translate(4 6)">'
                + anim("animateMotion", 'path="M0 0L100 0" dur="2s"') + "</circle></g>")
        self.assertIn('transform="translate(54 6)"', at(body, .5, 2))

    def test_scale_animates_its_factor(self):
        body = ('<g><rect x="0" y="0" width="1" height="1"/>'
                + anim("animateTransform", 'attributeName="transform" type="scale" values="1;3;1" dur="2s"') + "</g>")
        self.assertIn('transform="scale(2 2)"', at(body, .25, 2), "a quarter of the way from 1 to 3 is 2, on both axes")

    def test_begin_holds_the_base_value_until_it_then_is_a_phase_shift(self):  # T-13892: as SVG plays a positive begin
        base = '<rect x="0" y="0" width="0" height="1">' + anim("animate", 'attributeName="width" values="0;10" dur="2s"') + "</rect>"
        late = '<rect x="0" y="0" width="0" height="1">' + anim("animate", 'attributeName="width" values="0;10" dur="2s" begin="1s"') + "</rect>"
        self.assertIn('width="0"', at(base, 0, 2))
        self.assertIn('width="0"', at(late, 0.5, 2), "before its begin an animation shows the element's base value")
        self.assertIn('width="5"', at(late, 2, 2), "one second past its begin is halfway through a 2 second value cycle")
        self.assertEqual(at(late, 2, 2), at(late.replace('begin="1s"', 'begin="3s"'), 4, 2), "a whole cycle of begin changes nothing")
        self.assertEqual(at(late, 2, 2), at(late.replace('begin="1s"', 'begin="-1s"'), 2, 2))

    def test_phase_zero_and_one_are_the_same_frame_when_every_dur_divides_the_loop(self):
        body = ('<g transform="translate(4 6)"><rect x="0" y="0" width="10" height="5">'
                + anim("animate", 'attributeName="width" values="10;50;10" dur="2s" begin="-.5s"')
                + anim("animate", 'attributeName="opacity" values=".8;0" dur="1s"') + "</rect>"
                + anim("animateMotion", 'path="M0 0L9 0" dur="2s"') + "</g>")
        self.assertEqual(at(body, 0, 4), at(body, 1, 4))

    def test_the_output_has_no_animation_element_left(self):
        body = '<rect x="0" y="0" width="1" height="1">' + anim("animate", 'attributeName="width" values="1;2" dur="1s"') + "</rect>"
        out = at(body, .3)
        self.assertNotRegex(out, r"<\s*/?\s*animate")
        self.assertTrue(out.startswith("<svg"))


class Refusals(unittest.TestCase):
    def assertRefused(self, body, name):
        with self.assertRaises(ValueError) as cm:
            at(body, 0)
        self.assertIn(name, str(cm.exception))

    def test_an_element_outside_the_subset_is_refused_by_name(self):
        self.assertRefused('<rect width="1" height="1">' + anim("animateColor", 'attributeName="fill" from="#000" to="#fff" dur="1s"')
                           + "</rect>", "animateColor")
        self.assertRefused('<rect width="1" height="1"><set attributeName="visibility" to="hidden" begin="1s"/></rect>', "set")

    def test_a_non_numeric_or_morphing_attribute_is_refused_by_name(self):
        self.assertRefused('<path d="M0 0L1 1">' + anim("animate", 'attributeName="d" values="M0 0L1 1;M0 0L2 2" dur="1s"') + "</path>", 'attributeName="d"')
        self.assertRefused('<rect width="1" height="1">' + anim("animate", 'attributeName="fill" values="red;blue" dur="1s"') + "</rect>", 'attributeName="fill"')

    def test_an_arc_in_a_motion_path_is_refused_by_name(self):
        self.assertRefused('<circle r="1">' + anim("animateMotion", 'path="M0 0A5 5 0 0 1 9 9" dur="1s"') + "</circle>", "A")

    def test_a_transform_type_outside_the_subset_is_refused_by_name(self):
        self.assertRefused('<g>' + anim("animateTransform", 'attributeName="transform" type="skewX" values="0;10" dur="1s"') + "</g>", "skewX")

    def test_a_count_of_repeats_or_a_bad_time_is_refused_by_name(self):
        self.assertRefused('<rect width="1" height="1"><animate attributeName="width" values="1;2" dur="1s" repeatCount="3"/></rect>', "repeatCount")
        self.assertRefused('<rect width="1" height="1">' + anim("animate", 'attributeName="width" values="1;2" dur="soon"') + "</rect>", "dur")

    def test_a_bad_loop_is_refused(self):
        with self.assertRaisesRegex(ValueError, "loop"):
            panelmotion.frame(svg(""), 0, 0)

    def test_a_doctype_or_entity_is_refused(self):
        with self.assertRaisesRegex(ValueError, "DOCTYPE"):
            panelmotion.frame('<!DOCTYPE svg><svg xmlns="http://www.w3.org/2000/svg"/>', 0)

    def test_an_attribute_the_subset_does_not_play_is_refused_by_name_not_ignored(self):
        for extra, name in (('end="1s"', "end"), ('min="0s"', "min"), ('max="2s"', "max"), ('restart="never"', "restart"),
                            ('fill="freeze"', "fill"), ('by="5"', "by"), ('href="#x"', "href"),
                            ('keySplines="0 0 1 1"', "keySplines")):
            with self.subTest(attr=name):
                self.assertRefused('<rect width="1" height="1">' + anim("animate", f'attributeName="width" values="1;2" dur="2s" {extra}')
                                   + "</rect>", name)

    def test_additive_sum_on_a_plain_animate_or_accumulate_sum_is_refused_by_name(self):
        self.assertRefused('<rect width="1" height="1">' + anim("animate", 'attributeName="width" values="1;2" dur="1s" additive="sum"')
                           + "</rect>", "additive")
        self.assertRefused('<g>' + anim("animateTransform", 'attributeName="transform" type="scale" values="1;2" dur="1s" accumulate="sum"')
                           + "</g>", "accumulate")

    def test_a_motion_takes_no_values_or_from_to(self):
        self.assertRefused('<circle r="1">' + anim("animateMotion", 'path="M0 0L9 0" values="0;9" dur="1s"') + "</circle>", "values")

    def test_a_duration_under_a_millisecond_is_refused(self):
        self.assertRefused('<rect width="1" height="1">' + anim("animate", f'attributeName="width" values="1;2" dur="0.{"0" * 309}1s"')
                           + "</rect>", "dur")

    def test_a_transform_with_the_wrong_number_of_numbers_is_refused_not_an_index_error(self):
        self.assertRefused('<g transform="translate()">' + anim("animateTransform", 'attributeName="transform" type="scale" values="1;2" dur="1s" additive="sum"')
                           + "</g>", "translate")

    def test_nesting_deeper_than_the_limit_is_refused_by_name(self):
        body = "<g>" * 300 + "</g>" * 300
        with self.assertRaisesRegex(ValueError, "nested"):
            at(body, 0)

    def test_namespaced_attributes_keep_their_prefix(self):
        body = ('<g xmlns:xlink="http://www.w3.org/1999/xlink"><text xml:space="preserve" x="0" y="5">a  b</text>'
                '<use xlink:href="#a"/></g>')
        out = at(body, 0)
        self.assertIn('xml:space="preserve"', out)
        self.assertIn('xlink:href="#a"', out)

    def test_text_after_an_animation_keeps_its_tail(self):
        out = at('<text x="0" y="10">Hi<animate attributeName="opacity" values="0;1" dur="1s" repeatCount="indefinite"/> there</text>', 0)
        self.assertIn("Hi there", out)

    def test_a_prefixed_animation_attribute_is_refused_not_read_as_unset(self):
        self.assertRefused('<g xmlns:p="urn:x"><rect width="1" height="1">'
                           + anim("animate", 'attributeName="width" values="1;2" dur="1s" p:calcMode="discrete"') + "</rect></g>", "calcMode")

    def test_a_non_finite_phase_is_refused(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            panelmotion.frame(svg(""), float("nan"))

    def test_a_long_whitespace_transform_is_refused_in_bounded_time(self):
        body = ('<g transform="' + " " * 30000 + 'x">'
                + anim("animateTransform", 'attributeName="transform" type="scale" values="1;2" dur="1s" additive="sum"') + "</g>")
        start = time.monotonic()
        with self.assertRaisesRegex(ValueError, "outside the subset"):
            at(body, 0)
        self.assertLess(time.monotonic() - start, 1.0)

    def test_base_scan_keeps_the_grammar(self):
        def names(v):
            return [name for name, _ in panelmotion._base(v)]
        self.assertEqual(names("translate(1 2), rotate(30)"), ["translate", "rotate"])
        self.assertEqual(names("translate(1 2),rotate(30),"), ["translate", "rotate"])
        self.assertEqual(names("translate(1 2),,rotate(30)"), ["translate", "rotate"])
        self.assertEqual(names("  translate(1 2)  "), ["translate"])
        self.assertEqual(names(""), [])
        for junk in ("translate(1 2) junk", "translate(1 2)x", ",", " , ,"):
            with self.assertRaisesRegex(ValueError, "outside the subset"):
                panelmotion._base(junk)


class Kinds(unittest.TestCase):
    def test_every_kit_kind_draws_through_frame_at_any_phase(self):
        spec = kit.sample_spec(names=list(kit.KINDS))
        for i, p in enumerate(spec["panels"], 1):
            s = kit.panel_svg(p, THEME, i, f"t{i}-")
            for t in (0, .25, .5, .75):
                self.assertNotRegex(panelmotion.frame(s, t, 2.0), r"<\s*/?\s*(animate|set)", p.get("kind"))
            self.assertTrue(panelterm.raster(s, 60, 24, "#101010"), p.get("kind"))

    def test_every_kit_kind_is_periodic_over_the_lcm_of_its_durations(self):
        # A kind whose durations share no loop under an hour would be skipped and named (T-5153: none is now; its common period was past what float
        # time keeps exact: a 3.7e10 s loop moves phases by ~5e-6, with durations drawn from two-decimal
        # values with no shared grid; the kit now puts every dur on the LOOP_S grid).
        spec = kit.sample_spec(names=list(kit.KINDS))
        skipped = []
        for i, p in enumerate(spec["panels"], 1):
            s = kit.panel_svg(p, THEME, i, f"t{i}-")
            durs = [Fraction(v) / (1000 if unit == "ms" else 1) for v, unit in re.findall(r'dur="([\d.]+)(ms|s)"', s)]
            if not durs:
                continue
            loop = Fraction(1)
            for d in durs:
                loop = Fraction(math.lcm(loop.numerator, d.numerator), math.gcd(loop.denominator, d.denominator))
            if loop > 3600:
                skipped.append(p.get("kind"))
                continue
            self.assertEqual(panelmotion.frame(s, 0, float(loop)), panelmotion.frame(s, 1, float(loop)),
                             f"{p.get('kind')} loop={loop} durs={sorted(set(map(str, durs)))}")
        self.assertEqual(skipped, [], "T-5153: every dur divides panelkit.LOOP_S, so every kind shares one loop of 12 s")


if __name__ == "__main__":
    unittest.main()
