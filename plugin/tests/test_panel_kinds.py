"""T-5149 (child k13 of T-4327): the tiles kind. A tile per item coloured by its state, the tiles sized to fill the panel
below a count of each state. Each test draws the kind through the kit, the way a card or `sampo panels` does."""
import copy
import math
import re
import unittest
import xml.etree.ElementTree as ET

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)
from sampo import panels, works

kit = panels.kit()
SVG = "{http://www.w3.org/2000/svg}"
STATES = ["ok", "busy", "warn", "fail", "idle"]
SIZES = ((kit.MIN_W - 2 * kit.PAD, kit.MIN_H - kit.HEAD - 12), (kit.DEF_W - 2 * kit.PAD, kit.DEF_H - kit.HEAD - 12),
         (1400, 900))


def body(data, W, H, T):
    """The kind's drawn elements as an element tree: its rects and texts can be read back, as a reader would see them."""
    text = "\n".join(kit.KINDS["tiles"]["draw"](data, W, H, T))
    return ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{text}</svg>')


def tiles_of(root):
    return [r for r in root.iter(SVG + "rect") if r.get("data-state")]


def items(n, state_cycle=STATES):
    return [{"label": f"svc-{i:02d}", "state": state_cycle[i % len(state_cycle)]} for i in range(n)]


class Registry(unittest.TestCase):
    def test_tiles_is_registered_with_a_schema_a_sample_and_a_brief(self):
        k = kit.KINDS["tiles"]
        self.assertTrue(callable(k["draw"]) and k["brief"] and k["sample"])
        self.assertEqual(kit.check_data("tiles", k["sample"]), [])
        self.assertEqual(k["schema"]["properties"]["tiles"]["items"]["properties"]["state"]["enum"], STATES)

    def test_the_schema_names_a_bad_state_and_an_empty_or_oversized_list(self):
        d = copy.deepcopy(kit.KINDS["tiles"]["sample"])
        d["tiles"][2]["state"] = "bogus"
        self.assertTrue(any("data.tiles[2].state" in e for e in kit.check_data("tiles", d)), kit.check_data("tiles", d))
        self.assertTrue(any("data.tiles has 0 items" in e for e in kit.check_data("tiles", {"tiles": []})))
        most = kit.KINDS["tiles"]["schema"]["properties"]["tiles"]["maxItems"]
        self.assertGreaterEqual(most, 24)
        self.assertTrue(any(f"has {most + 1} items" in e for e in
                            kit.check_data("tiles", {"tiles": items(most + 1)})))


class Draw(unittest.TestCase):
    def setUp(self):
        self.T = kit.theme()
        self.sample = kit.KINDS["tiles"]["sample"]

    def test_one_tile_per_item_in_order_each_coloured_by_its_state(self):
        root = body(self.sample, 600, 300, self.T)
        tiles = tiles_of(root)
        self.assertEqual([t.get("data-state") for t in tiles], [i["state"] for i in self.sample["tiles"]])
        fills = {}
        for t in tiles:
            fills.setdefault(t.get("data-state"), set()).add(t.get("fill"))
        for state, seen in fills.items():
            self.assertEqual(len(seen), 1, f"{state} tiles share one colour")
        self.assertEqual(len({next(iter(s)) for s in fills.values()}), len(fills), "each state its own colour")

    def test_tiles_sit_inside_the_content_box_and_never_overlap_at_any_size_or_count(self):
        most = kit.KINDS["tiles"]["schema"]["properties"]["tiles"]["maxItems"]
        for W, H in SIZES:
            for n in (1, 2, 5, 12, most):
                root = body({"tiles": items(n)}, W, H, self.T)
                rects = [(float(t.get("x")), float(t.get("y")), float(t.get("width")), float(t.get("height")))
                         for t in tiles_of(root)]
                self.assertEqual(len(rects), n, (W, H, n))
                for x, y, w, h in rects:
                    self.assertTrue(x >= -.5 and y >= -.5 and x + w <= W + .5 and y + h <= H + .5, (W, H, n, x, y, w, h))
                for i, (x, y, w, h) in enumerate(rects):
                    for x2, y2, w2, h2 in rects[i + 1:]:
                        overlap = min(x + w, x2 + w2) - max(x, x2) > .5 and min(y + h, y2 + h2) - max(y, y2) > .5
                        self.assertFalse(overlap, (W, H, n))

    def test_tiles_fill_the_panel_below_the_counts(self):
        for W, H in SIZES:
            for n in (2, 5, 12):
                rects = [tuple(float(t.get(k)) for k in ("x", "y", "width", "height"))
                         for t in tiles_of(body({"tiles": items(n)}, W, H, self.T))]
                top = min(y for _, y, _, _ in rects)
                covered = sum(w * h for _, _, w, h in rects)
                self.assertGreaterEqual(covered, .8 * W * (H - top), (W, H, n))
                self.assertLess(top, 40, "the count row sits above the tiles")

    def test_one_item_fills_the_whole_box_below_the_count_row(self):
        for W, H in SIZES:
            (tile,) = tiles_of(body({"tiles": items(1)}, W, H, self.T))
            self.assertAlmostEqual(float(tile.get("width")), W, delta=.5)
            self.assertAlmostEqual(float(tile.get("x")), 0, delta=.5)
            self.assertAlmostEqual(float(tile.get("y")) + float(tile.get("height")), H, delta=.5)

    def test_a_count_of_each_state_is_drawn_above_the_tiles(self):
        root = body(self.sample, 600, 300, self.T)
        tiles = tiles_of(root)
        top = min(float(t.get("y")) for t in tiles)
        texts = [(t.text, float(t.get("y"))) for t in root.iter(SVG + "text")]
        counts = {s: sum(1 for i in self.sample["tiles"] if i["state"] == s) for s in STATES}
        for state, count in counts.items():
            self.assertTrue(any(s == state for s, y in texts if y < top), state)
            self.assertIn(str(count), [s for s, y in texts if y < top], f"{state} count {count}")

    def test_a_long_label_is_cut_to_fit_its_tile(self):
        long = [{"label": "a-very-long-service-name-that-cannot-fit", "state": "ok"}] * 30
        root = body({"tiles": long}, kit.DEF_W - 2 * kit.PAD, 200, self.T)
        tiles = tiles_of(root)
        labels = [t for t in root.iter(SVG + "text") if t.get("text-anchor") == "middle" and "…" in (t.text or "")]
        self.assertTrue(labels, "a label too long for its tile is cut with an ellipsis")
        for lab in labels:
            x, y = float(lab.get("x")), float(lab.get("y"))
            tile = min(tiles, key=lambda t: abs(float(t.get("x")) + float(t.get("width")) / 2 - x)
                       + abs(float(t.get("y")) + float(t.get("height")) / 2 - y))
            self.assertLessEqual(len(lab.text) * kit.SZ * kit.GLYPH, float(tile.get("width")) + 1, lab.text)

    def test_every_style_and_scheme_draws_at_minimum_and_default_size_with_one_item_and_the_maximum(self):
        most = kit.KINDS["tiles"]["schema"]["properties"]["tiles"]["maxItems"]
        for style in kit.STYLES_NAMES:
            for scheme in ("dark", "light"):
                T = kit.theme(style, scheme)
                for data in ({"tiles": items(1)}, {"tiles": items(most)}, self.sample):
                    for w, h in ((kit.MIN_W, kit.MIN_H), (kit.DEF_W, kit.DEF_H), kit.KINDS["tiles"]["size"]):
                        p = dict(kind="tiles", title="tiles", w=w, h=h, data=data)
                        text = kit.panel_svg(p, T, 1, "p")
                        where = f"{style} {scheme} {w}x{h} {len(data['tiles'])}"
                        self.assertEqual(kit.check_svg(text), [], where)
                        bad = [g for g in works.inspect(text.encode(), "figure")["gates"] if g["ok"] is False]
                        self.assertEqual(bad, [], where)
                        self.assertIn(">TILES<", text, where)
                        self.assertEqual(text, kit.panel_svg(p, T, 1, "p"), "deterministic: " + where)


class NewCharts(unittest.TestCase):  # T-3735: the waterfall (a bridge) and the heatmap (a grid shaded by value)
    NEW = ("waterfall", "heatmap")

    def body(self, name, data, W=600, H=300, T=None):
        text = "\n".join(kit.KINDS[name]["draw"](data, W, H, T or kit.theme()))
        return ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{text}</svg>')

    def test_T3735_both_are_registered_with_a_schema_a_sample_and_a_brief(self):
        for name in self.NEW:
            k = kit.KINDS[name]
            self.assertTrue(callable(k["draw"]) and k["brief"] and k["sample"], name)
            self.assertEqual(kit.check_data(name, k["sample"]), [], name)

    def test_T3735_the_schema_refuses_a_value_off_the_scale_and_a_bad_step(self):
        self.assertTrue(kit.check_data("heatmap", {"columns": ["a"], "rows": [{"label": "r", "values": [101]}]}))
        self.assertTrue(kit.check_data("waterfall", {"steps": [{"label": "only", "value": 1}]}))  # two steps at least
        self.assertTrue(kit.check_data("waterfall", {"steps": [{"label": "a", "value": "x"}, {"label": "b", "value": 1}]}))

    def test_T3735_waterfall_draws_a_bar_per_step_and_ends_each_on_the_level_before_the_next(self):
        sample = kit.KINDS["waterfall"]["sample"]
        root = self.body("waterfall", sample)
        bars = [r for r in root.iter(SVG + "rect") if r.get("data-bar") is not None]
        self.assertEqual(len(bars), len(sample["steps"]))
        connectors = [ln for ln in root.iter(SVG + "path") if ln.get("stroke-dasharray")]
        self.assertEqual(len(connectors), len(sample["steps"]) - 1)  # one between each pair of bars

    def test_T3735_waterfall_a_total_stands_at_its_value_and_the_steps_move_the_level(self):
        data = {"steps": [{"label": "a", "value": 10, "total": True}, {"label": "up", "value": 5},
                          {"label": "down", "value": -5}, {"label": "end", "value": 10, "total": True}]}
        root = self.body("waterfall", data)
        bars = [r for r in root.iter(SVG + "rect") if r.get("data-bar") is not None]
        self.assertEqual(bars[0].get("height"), bars[3].get("height"))  # both totals are 10 tall from zero
        texts = [t.text for t in root.iter(SVG + "text")]
        self.assertIn("10", texts)
        self.assertIn("+5", texts)
        self.assertIn("-5", texts)

    def test_T3735_waterfall_colours_a_rise_and_a_fall_apart_and_a_total_its_own(self):
        T = kit.theme()
        data = {"steps": [{"label": "a", "value": 10, "total": True}, {"label": "up", "value": 5},
                          {"label": "down", "value": -5}]}
        fills = [r.get("fill") for r in self.body("waterfall", data, T=T).iter(SVG + "rect") if r.get("data-bar") is not None]
        self.assertEqual(len(set(fills)), 3, fills)

    def test_T3735_heatmap_has_one_cell_per_value_and_a_hotter_cell_is_darker(self):
        data = {"columns": ["a", "b", "c"], "rows": [{"label": "x", "values": [0, 50, 100]}, {"label": "y", "values": [100, 0]}]}
        cells = [c for c in self.body("heatmap", data).iter(SVG + "rect") if c.get("data-value") is not None]
        self.assertEqual([c.get("data-value") for c in cells], ["0", "50", "100", "100", "0"])
        fill = {c.get("data-value"): c.get("fill") for c in cells}
        self.assertNotEqual(fill["0"], fill["100"])

    def test_T3735_every_style_and_scheme_draws_both_at_min_default_and_one_item(self):
        cases = {"waterfall": [kit.KINDS["waterfall"]["sample"], {"steps": [{"label": "a", "value": 1}, {"label": "b", "value": 1}]}],
                 "heatmap": [kit.KINDS["heatmap"]["sample"],
                             {"columns": ["c"], "rows": [{"label": "r", "values": [7]}]}]}
        for name, datas in cases.items():
            for style in kit.STYLES_NAMES:
                for scheme in ("dark", "light"):
                    T = kit.theme(style, scheme)
                    for data in datas:
                        for w, h in ((kit.MIN_W, kit.MIN_H), (kit.DEF_W, kit.DEF_H), kit.KINDS[name]["size"]):
                            p = dict(kind=name, title=name, w=w, h=h, data=data)
                            where = f"{name} {style} {scheme} {w}x{h}"
                            text = kit.panel_svg(p, T, 1, "p")
                            self.assertEqual(kit.check_svg(text), [], where)
                            bad = [g for g in works.inspect(text.encode(), "figure")["gates"] if g["ok"] is False]
                            self.assertEqual(bad, [], where)
                            self.assertIn(f">{name.upper()}<", text, where)
                            self.assertEqual(text, kit.panel_svg(p, T, 1, "p"), "deterministic: " + where)


if __name__ == "__main__":
    unittest.main()
