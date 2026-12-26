"""T-5147: the load kind: work by kind over 30 minutes as stacked bars against a dashed goal line, the cores busy now.
Each bar's parts stack on one scale, the goal sits on that scale, and the latest reading shows against the capacity."""
import copy
import re
import unittest
import xml.etree.ElementTree as ET

from helpers import SampoTestCase  # noqa: F401 (puts the sampo lib on the path)
from sampo import panels

kit = panels.kit()
SVG = "{http://www.w3.org/2000/svg}"
SIZES = ((kit.MIN_W, kit.MIN_H), (kit.DEF_W, kit.DEF_H))


def draw(data, style="board", scheme="dark", w=kit.DEF_W, h=kit.DEF_H):
    return kit.panel_svg(dict(kind="load", title="t", w=w, h=h, data=data), kit.theme(style, scheme), 1)


def tree(data, **kw):
    return ET.fromstring(draw(data, **kw))


def tagged(root, cls):
    return [e for e in root.iter() if cls in (e.get("class") or "").split()]


def texts(root):
    return [" ".join("".join(t.itertext()).split()) for t in root.iter(SVG + "text")]


def ys(e):
    """The y values of a path's points (an absolute M/L path)."""
    return [float(v) for v in re.findall(r"[ML]-?[\d.]+ (-?[\d.]+)", e.get("d"))]


def scale_of(root):
    """Pixels per unit of load, from the largest part (a small one's height is rounded too coarsely to measure by)."""
    h, v = max(((float(e.get("height")), float(e.get("data-value"))) for e in tagged(root, "part")), key=lambda p: p[1])
    return h / v


class Load(unittest.TestCase):
    def setUp(self):
        self.sample = copy.deepcopy(kit.KINDS["load"]["sample"])

    def test_load_is_registered_with_a_sample_that_checks(self):
        self.assertIn("load", kit.KINDS)
        self.assertTrue(kit.KINDS["load"]["brief"])
        self.assertEqual(kit.check_data("load", self.sample), [])

    def test_load_refuses_a_field_it_does_not_have(self):
        errs = kit.check_data("load", dict(self.sample, colour=3))
        self.assertTrue(any("colour" in e for e in errs), errs)

    def test_load_draws_dark_and_light_in_three_styles_at_min_and_default_size(self):
        for style in kit.STYLES_NAMES:
            for scheme in ("dark", "light"):
                for w, h in SIZES:
                    text = draw(self.sample, style, scheme, w, h)
                    where = f"{style} {scheme} {w}x{h}"
                    self.assertEqual(kit.check_svg(text), [], where)
                    self.assertIn(f'viewBox="0 0 {w} {h}"', text, where)
                    self.assertIn("stroke-dasharray", text, where)

    def test_the_bars_stack_each_part_on_one_scale_to_its_total(self):
        root = tree(self.sample)
        scale = scale_of(root)
        self.assertGreater(scale, 0)
        for part in tagged(root, "part"):
            v, h = float(part.get("data-value")), float(part.get("height"))
            self.assertAlmostEqual(h, v * scale, delta=0.15, msg=part.get("data-label"))
        for i, bar in enumerate(self.sample["bars"]):
            total = sum(p["value"] for p in bar["parts"])
            drawn = sum(float(p.get("height")) for p in tagged(root, "part") if p.get("data-bar") == str(i))
            self.assertAlmostEqual(drawn, total * scale, delta=0.15 * len(bar["parts"]) + 0.1, msg=f"bar {i}")

    def test_the_goal_line_is_dashed_and_sits_on_the_same_scale(self):
        root = tree(self.sample)
        scale = scale_of(root)
        goal, = tagged(root, "goal")
        self.assertEqual(goal.get("data-value"), f"{self.sample['goal']:g}")
        self.assertIn("stroke-dasharray", goal.attrib, "the goal line is dashed")
        base = max(float(p.get("y")) + float(p.get("height")) for p in tagged(root, "part") if p.get("data-bar") == "0")
        self.assertAlmostEqual(ys(goal)[0], base - self.sample["goal"] * scale, delta=0.6)

    def test_the_latest_reading_shows_the_cores_busy_against_the_capacity(self):
        root = tree(self.sample)
        now = sum(p["value"] for p in self.sample["bars"][-1]["parts"])
        drawn = texts(root)
        self.assertTrue(any(f"{now:g}" in s for s in drawn), (now, drawn))
        self.assertTrue(any(str(self.sample["cores"]) in s for s in drawn), drawn)

    def test_the_legend_names_each_kind_of_work(self):
        drawn = " ".join(texts(tree(self.sample)))
        labels = {p["label"] for b in self.sample["bars"] for p in b["parts"]}
        self.assertGreaterEqual(len(labels), 3, "the sample shows several kinds of work")
        for label in labels:
            self.assertIn(label, drawn)

    def test_every_label_stays_inside_the_content_box_at_the_minimum(self):
        d = copy.deepcopy(self.sample)
        d["bars"][0]["parts"][0]["label"] = "x" * 12
        d["bars"][-1]["label"] = "y" * 8
        W, H = kit.MIN_W - 2 * kit.PAD, kit.MIN_H - kit.HEAD - 12
        for t in tree(d, w=kit.MIN_W, h=kit.MIN_H).iter(SVG + "text"):
            s, x, y = "".join(t.itertext()), float(t.get("x")), float(t.get("y"))
            wd = len(s) * float(t.get("font-size")) * kit.GLYPH
            x0 = {"start": x, "middle": x - wd / 2, "end": x - wd}[t.get("text-anchor") or "start"]
            self.assertGreaterEqual(x0, -1.5, s)
            self.assertLessEqual(x0 + wd, W + 1.5, s)
            self.assertLessEqual(y, H + 3, s)

    def test_a_goal_above_the_capacity_stays_on_the_plot(self):
        d = copy.deepcopy(self.sample)
        d["cores"], d["goal"] = 8, 12
        d["bars"] = [{"label": "now", "parts": [{"label": "build", "value": 3}, {"label": "test", "value": 2}]}]
        goal, = tagged(tree(d), "goal")
        self.assertGreater(ys(goal)[0], 14, "the goal line sits below the legend row, not over it")
        self.assertLessEqual(ys(goal)[0], kit.DEF_H, "and inside the panel")

    def test_the_legend_counts_the_kinds_it_cannot_fit_at_the_minimum(self):
        names = ["build cache", "test sharding", "agent spawns", "index rebuild"]
        d = copy.deepcopy(self.sample)
        d["bars"] = [{"label": "now", "parts": [{"label": n, "value": 2} for n in names]}]
        drawn = texts(tree(d, w=kit.MIN_W, h=kit.MIN_H))
        named = [n for n in names if any(n in s for s in drawn)]
        more = [int(m.group(1)) for s in drawn for m in [re.fullmatch(r"AND (\d+) MORE", s)] if m]
        self.assertEqual(len(named) + sum(more), len(names), (named, drawn))


if __name__ == "__main__":
    unittest.main()
