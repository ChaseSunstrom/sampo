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

    def test_a_phase_shift_is_written_as_a_negative_begin_within_one_cycle(self):  # T-13892: the cycle runs from 0, so no base hold
        self.assertEqual(kit._begin(0, 2.0), "")
        self.assertEqual(kit._begin(1.0, 2.0), ' begin="-1s"', "one second into a 2 second cycle, already running at 0")

    def test_a_tile_title_names_its_label_and_its_state_word(self):  # T-13892: the hover title says both
        titles = [t.text for t in body(self.sample, 600, 300, self.T).iter(SVG + "title")]
        self.assertEqual(titles, [f"{i['label']}: {i['state']}" for i in self.sample["tiles"]])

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


class Brief(unittest.TestCase):  # T-5151 (child k2 of T-4327): the brief kind, for the Board's THE LOOP
    sample = kit.KINDS["brief"]["sample"]

    def test_it_is_registered_with_a_schema_a_sample_and_a_calling_card(self):
        k = kit.KINDS["brief"]
        self.assertTrue(callable(k["draw"]) and k["brief"])
        self.assertEqual(kit.check_data("brief", self.sample), [])
        import os
        self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(kit.__file__), "..", "panel-brief", "card.json")))

    def test_the_schema_names_a_bad_step_state_a_stage_out_of_range_and_a_confidence_off_the_scale(self):
        d = copy.deepcopy(self.sample)
        d["steps"][1]["state"] = "later"
        self.assertTrue(any("data.steps[1].state" in e for e in kit.check_data("brief", d)))
        d = copy.deepcopy(self.sample)
        d["stage"] = 9
        self.assertTrue(any("data.stage" in e for e in kit.check_data("brief", d)), kit.check_data("brief", d))
        d = copy.deepcopy(self.sample)
        d["confidence"] = 140
        self.assertTrue(any("data.confidence" in e for e in kit.check_data("brief", d)))

    def drawn(self, data, size=None):
        W, H = size or (kit.DEF_W - 2 * kit.PAD, kit.DEF_H - kit.HEAD - 12)
        text = "\n".join(kit.KINDS["brief"]["draw"](data, W, H, kit.theme()))
        return ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{text}</svg>')

    def words(self, root):
        return [t.text for t in root.iter(SVG + "text")]

    def test_it_draws_the_asked_words_the_criteria_the_steps_the_ring_and_the_stages(self):
        words = self.words(self.drawn(self.sample))
        for w in [self.sample["asked"], "CRITERIA 2 OF 3", "STEPS 1 OF 4", "85%", "CONFIDENCE",
                  *[k["text"] for k in self.sample["criteria"]], *[s["text"] for s in self.sample["steps"]],
                  *self.sample["stages"]]:
            self.assertIn(w, words)

    def test_the_current_step_is_lit_by_a_bar_behind_it_and_only_that_one(self):
        root = self.drawn(self.sample)
        bars = [r for r in root.iter(SVG + "rect") if float(r.get("height")) < 20 and float(r.get("width")) > 100]
        self.assertEqual(len(bars), 1)
        cur = next(t for t in root.iter(SVG + "text") if t.text == "format each train line")
        self.assertAlmostEqual(float(bars[0].get("y")) + float(bars[0].get("height")) / 2, float(cur.get("y")) - 4, delta=1.5)

    def test_the_ring_arc_follows_the_confidence_and_a_full_one_is_a_closed_circle(self):
        for conf, arcs in ((0, 0), (85, 1), (100, 0)):
            root = self.drawn(dict(self.sample, confidence=conf))
            self.assertEqual(sum(1 for p in root.iter(SVG + "path") if "A" in (p.get("d") or "")), arcs, conf)

    def test_every_style_and_scheme_draws_at_minimum_and_default_size_with_one_and_eight_rows(self):
        one = {"asked": "x", "criteria": [{"text": "c", "met": True}], "steps": [{"text": "s", "state": "current"}],
               "confidence": 0, "stages": ["a", "b"], "stage": 1}
        eight = dict(self.sample, criteria=[{"text": f"criterion {i}", "met": i % 2 == 0} for i in range(8)],
                     steps=[{"text": f"step {i}", "state": BRIEF_STATES[i % 3]} for i in range(8)],
                     stages=[f"stage {i}" for i in range(8)], stage=7)
        for style in kit.STYLES_NAMES:
            for scheme in ("dark", "light"):
                T = kit.theme(style, scheme)
                for data in (one, eight, self.sample):
                    for w, h in ((kit.MIN_W, kit.MIN_H), (kit.DEF_W, kit.DEF_H), (1000, 700)):
                        p = dict(kind="brief", title="brief", w=w, h=h, data=data)
                        text = kit.panel_svg(p, T, 1, "p")
                        where = f"{style} {scheme} {w}x{h}"
                        self.assertEqual(kit.check_svg(text), [], where)
                        bad = [g for g in works.inspect(text.encode(), "figure")["gates"] if g["ok"] is False]
                        self.assertEqual(bad, [], where)
                        self.assertEqual(text, kit.panel_svg(p, T, 1, "p"), "deterministic: " + where)


BRIEF_STATES = ("done", "current", "todo")


class EmptyState(unittest.TestCase):  # T-5152 (child k15 of T-4327): a panel with nothing to draw says so in words
    def spec(self, **panel):
        return {"panels": [dict(kind="tiles", title="jobs", **panel)]}

    def test_a_panel_with_empty_words_and_no_data_passes_check_spec_for_every_kind(self):
        for name in kit.KINDS:
            s = {"panels": [{"kind": name, "title": name, "empty": "Nothing is running"}]}
            self.assertEqual(kit.check_spec(s), [], name)

    def test_a_panel_with_neither_data_nor_empty_is_refused_naming_its_path(self):
        errs = kit.check_spec(self.spec())
        self.assertTrue(any("panels[0]" in e and "data" in e and "empty" in e for e in errs), errs)

    def test_a_panel_with_data_still_needs_no_empty_and_one_with_both_draws_its_data(self):
        sample = kit.KINDS["tiles"]["sample"]
        self.assertEqual(kit.check_spec(self.spec(data=sample)), [])
        both = kit.panel_svg(dict(kind="tiles", title="jobs", data=sample, empty="Nothing is running"), kit.theme(), 1, "p")
        self.assertNotIn("Nothing is running", both, "data wins: the words are for a panel with none")

    def test_every_kind_draws_its_chrome_and_the_words_in_both_schemes_and_every_style(self):
        for name in kit.KINDS:
            for style in kit.STYLES_NAMES:
                for scheme in ("dark", "light"):
                    T = kit.theme(style, scheme)
                    p = dict(kind=name, title=name, empty="Nothing is running", w=kit.MIN_W, h=kit.MIN_H)
                    for q in (p, dict(p, w=kit.DEF_W, h=kit.DEF_H)):
                        text = kit.panel_svg(q, T, 1, "p")
                        where = f"{name} {style} {scheme} {q['w']}x{q['h']}"
                        self.assertEqual(kit.check_svg(text), [], where)
                        self.assertIn(f">{name.upper()}<", text, where)
                        self.assertIn("Nothing is running", text, where)
                        self.assertEqual(text, kit.panel_svg(q, T, 1, "p"), "deterministic: " + where)

    def test_long_words_wrap_inside_the_content_box(self):
        T = kit.theme()
        p = dict(kind="tiles", title="jobs", w=kit.MIN_W, h=kit.MIN_H, empty="No job is running on any project of this machine right now")
        root = ET.fromstring(kit.panel_svg(p, T, 1, "p"))
        words = [t for t in root.iter(SVG + "text") if t.get("data-empty") is not None]
        self.assertGreaterEqual(len(words), 2, "wrapped onto lines")
        for t in words:
            self.assertLessEqual(float(t.get("x")) + len(t.text) * kit.SZ * kit.GLYPH / 2, kit.MIN_W, t.text)

    def test_an_object_carrying_a_project_slug_passes_and_draws_as_without_one(self):
        T = kit.theme()
        for name, k in kit.KINDS.items():
            plain = copy.deepcopy(k["sample"])
            tagged = copy.deepcopy(plain)
            hit = [False]

            def tag(v):
                if isinstance(v, dict):
                    if not hit[0] and v:
                        v["project"] = "foreman-4a056f"
                        hit[0] = True
                    for x in list(v.values()):
                        tag(x)
                elif isinstance(v, list):
                    for x in v:
                        tag(x)
            tag(tagged)
            self.assertTrue(hit[0] or not plain, name)
            self.assertEqual(kit.check_spec({"panels": [{"kind": name, "title": name, "data": tagged}]}), [], name)
            a = kit.panel_svg(dict(kind=name, title=name, data=plain), T, 1, "p")
            b = kit.panel_svg(dict(kind=name, title=name, data=tagged), T, 1, "p")
            self.assertEqual(a, b, f"{name}: a project slug changes nothing drawn")

    def test_a_project_slug_that_is_not_text_is_refused(self):
        d = copy.deepcopy(kit.KINDS["tiles"]["sample"])
        d["tiles"][0]["project"] = 7
        errs = kit.check_spec({"panels": [{"kind": "tiles", "title": "t", "data": d}]})
        self.assertTrue(any("project" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
