"""T-6516 (batch with T-6515 under T-6855): every panel kind gets drawing treatments on top of its one drawing. A treatment
is laid over the panel's svg text by panels.treat(): sketch (a pencil hatch of fine diagonal strokes, each nudged by
the seed), isometric (a projected view), blueprint (a fine grid), flat (the drawing as it is), editorial (a rule along
the top), shaded (bands of shadow toward the foot, in the ink colour so they darken on both schemes). Each keeps the
panel's labels and the kit's gates, uses only the theme's colours, and draws a different picture from the others."""
import json
import os
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from types import SimpleNamespace

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)

from sampo import cli, panels

kit = panels.kit()
SVG = "{http://www.w3.org/2000/svg}"
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
SAMPLE = kit.sample_spec("board")["panels"]


def theme(scheme="dark", style="board"):
    return kit.theme(style, scheme)


def colours(text):
    return {c.lower() for c in HEX.findall(text)}


def allowed(T):
    return {c.lower() for c in (T.bg, T.panel, T.line, T.ink, T.muted, *T.accents)}


class Treatments(unittest.TestCase):
    def test_six_treatments_are_named_and_a_flat_one_is_the_drawing(self):
        self.assertEqual(panels.TREATMENTS, ("sketch", "isometric", "blueprint", "flat", "editorial", "shaded"))
        T = theme()
        text = kit.panel_svg(SAMPLE[0], T, 1, "p1")
        self.assertEqual(panels.treat(text, "flat", T, "p1"), text)
        self.assertEqual(panels.treat(text, None, T, "p1"), text)

    def test_an_unknown_treatment_is_refused(self):
        T = theme()
        with self.assertRaises(ValueError):
            panels.treat(kit.panel_svg(SAMPLE[0], T, 1, "p1"), "neon", T, "p1")

    def test_every_treatment_keeps_each_panel_well_formed_and_gated(self):
        for scheme in ("dark", "light"):
            T = theme(scheme)
            for i, p in enumerate(SAMPLE, 1):
                text = kit.panel_svg(p, T, i, f"p{i}")
                for name in panels.TREATMENTS:
                    out = panels.treat(text, name, T, f"p{i}")
                    self.assertEqual(kit.check_svg(out), [], (p["kind"], name, scheme))
                    root = ET.fromstring(out)
                    self.assertEqual(root.get("role"), "img")
                    self.assertEqual(root.get("viewBox"), text.split('viewBox="')[1].split('"')[0], name)
                    self.assertIsNotNone(root.find(SVG + "title"), (p["kind"], name))

    def test_every_treatment_uses_only_the_theme_tokens(self):
        for scheme in ("dark", "light"):
            T = theme(scheme)
            for i, p in enumerate(SAMPLE, 1):
                text = kit.panel_svg(p, T, i, f"p{i}")
                for name in panels.TREATMENTS:
                    out = panels.treat(text, name, T, f"p{i}")
                    self.assertLessEqual(colours(out), allowed(T) | colours(text), (p["kind"], name, scheme))

    def test_treatments_draw_differently_from_each_other_and_from_plain(self):
        T = theme()
        for p in SAMPLE:
            text = kit.panel_svg(p, T, 1, "p1")
            outs = {name: panels.treat(text, name, T, "p1") for name in panels.TREATMENTS}
            self.assertEqual(len(set(outs.values())), len(outs), p["kind"])
            self.assertGreater(len(outs["sketch"]), len(text), p["kind"])

    def test_treatments_are_deterministic(self):
        T = theme()
        text = kit.panel_svg(SAMPLE[1], T, 2, "p2")
        for name in panels.TREATMENTS:
            self.assertEqual(panels.treat(text, name, T, "p2"), panels.treat(text, name, T, "p2"), name)

    def test_the_treatment_ids_do_not_clash_within_one_sheet(self):
        T = theme()
        ids = []
        for i, p in enumerate(SAMPLE, 1):
            ids += re.findall(r'id="([^"]+)"', panels.treat(kit.panel_svg(p, T, i, f"p{i}"), "blueprint", T, f"p{i}"))
        self.assertEqual(len(ids), len(set(ids)))

    def test_the_isometric_view_keeps_its_frame(self):
        T = theme()
        text = kit.panel_svg(SAMPLE[0], T, 1, "p1")
        out = panels.treat(text, "isometric", T, "p1")
        self.assertIn("matrix(", out)
        self.assertEqual(out.count("<svg"), 1)

    def test_the_isometric_view_stays_inside_the_frame_at_sheet_proportions(self):
        # T-6855 visual check: a fixed scale clipped the rotated sheet at its left and right edges
        T = theme()
        for W, H in ((640, 400), (1400, 1000), (1000, 1400)):
            text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img"><title>t</title>'
                    f'<desc>d</desc><rect x="0" y="0" width="{W}" height="{H}"/></svg>')
            out = panels.treat(text, "isometric", T, "p1")
            s = float(re.search(r"scale\(([\d.]+)\)", out).group(1))
            a, b, c, d = (float(v) for v in re.search(r"matrix\(([^)]*)\)", out).group(1).split()[:4])
            cx, cy = W / 2, H / 2
            for x, y in ((-cx, -cy), (cx, -cy), (-cx, cy), (cx, cy)):
                X, Y = a * x + c * y, b * x + d * y  # read from the emitted transform, not a copy of its constants
                self.assertLessEqual(abs(X) * s, cx + 1e-6, (W, H))
                self.assertLessEqual(abs(Y) * s, cy + 1e-6, (W, H))

    def test_shaded_bands_are_ink_so_they_darken_on_both_schemes(self):
        # T-6855 review: bands filled with the background lightened a light panel; ink darkens it on either scheme
        for scheme in ("dark", "light"):
            T = theme(scheme)
            text = kit.panel_svg(SAMPLE[0], T, 1, "p1")
            out = panels.treat(text, "shaded", T, "p1")
            bands = re.findall(r'<rect x="0" y="[^"]*" width="[^"]*" height="[^"]*" fill="([^"]+)" opacity="', out)
            self.assertEqual(len(bands), 6, scheme)
            self.assertEqual({b.lower() for b in bands}, {T.ink.lower()}, scheme)
            W, H = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text).groups())
            for y, h in re.findall(r'<rect x="0" y="([^"]*)" width="[^"]*" height="([^"]*)"', out):
                self.assertLessEqual(float(y) + float(h), H + 0.01, "a shaded band runs past the frame")  # T-6855: H + 0.5 before
            ys = [(float(y), float(h)) for y, h in re.findall(r'<rect x="0" y="([^"]*)" width="[^"]*" height="([^"]*)"', out)][-6:]
            for (y0, h0), (y1, _) in zip(ys, ys[1:]):  # the bands tile the lower half: no overlap, no gap
                self.assertLessEqual(abs((y0 + h0) - y1), 0.01, scheme)  # T-6855 review: 0.5 overlap at every seam before

    def test_the_sketch_is_hatch_strokes_drawn_with_the_line_colour(self):
        T = theme()
        text = kit.panel_svg(SAMPLE[0], T, 1, "p1")
        out = panels.treat(text, "sketch", T, "p1")
        self.assertIn(f'<path d="M', out)
        self.assertIn(f'stroke="{T.line}" stroke-width=".6" opacity=".28"', out)

    def test_every_sketch_stroke_stays_inside_the_frame(self):  # T-6855: an uncut stroke ran past the viewBox (work check: clip)
        T = theme()
        for i, p in enumerate(SAMPLE, 1):
            text = kit.panel_svg(p, T, i, f"p{i}")
            W, H = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text).groups())
            hatch = panels.treat(text, "sketch", T, f"p{i}")
            d = re.search(r'<path d="([^"]+)" fill="none" stroke="' + re.escape(T.line) + r'" stroke-width=".6"', hatch).group(1)
            for x, y in re.findall(r"([-\d.]+) ([-\d.]+)", d):
                self.assertTrue(-0.01 <= float(x) <= W + 0.01 and -0.01 <= float(y) <= H + 0.01, (p["kind"], x, y))


class Flags(unittest.TestCase):
    def test_a_treatment_is_refused_where_it_would_be_silently_dropped(self):
        # T-6855 review: --treatment was ignored by --html, --term, plan, kinds and sample; now it is a usage error
        base = dict(action="render", target="x.json", root=None, style=None, out=None, json=False, treatment="sketch",
                    html=False, term=False, feed=None, width=None)
        for change in ({"action": "kinds"}, {"action": "sample"}, {"action": "plan"}, {"html": True}, {"term": True}):
            args = SimpleNamespace(**{**base, **change})
            with self.assertRaises(cli.UsageError, msg=str(change)):
                panels.cmd_panels(args)


class Render(unittest.TestCase):
    def test_render_writes_every_panel_with_the_treatment_laid_over_it(self):
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with tempfile.TemporaryDirectory() as tmp:
            spec = os.path.join(tmp, "spec.json")
            with open(spec, "w", encoding="utf-8") as f:
                json.dump(kit.sample_spec("board"), f)
            out = os.path.join(tmp, "out")
            res = panels.render(root, spec, out, "board", "isometric")
            self.assertEqual(res["failed"], [])
            self.assertEqual(len(res["files"]), 2 * len(SAMPLE))
            for path in res["files"]:
                with open(path, encoding="utf-8") as f:
                    self.assertIn("matrix(", f.read(), path)
            plain = panels.render(root, spec, os.path.join(tmp, "plain"), "board")
            with open(plain["files"][0], encoding="utf-8") as f:
                self.assertNotIn("matrix(", f.read())

    def test_sheet_refuses_private_text_as_render_does(self):  # T-6855 review: sheet wrote a spec render would refuse
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        spec = kit.sample_spec("board")
        spec["panels"][0]["title"] = "key sk-ant-" + "a1b2" * 6
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "spec.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(spec, f)
            stem = os.path.join(tmp, "sheet")
            with self.assertRaises(ValueError):
                panels.sheet(root, path, stem)
            self.assertFalse(os.path.exists(stem + "-dark.svg"))


if __name__ == "__main__":
    unittest.main()
