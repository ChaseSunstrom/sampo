"""Rendered faults exercise the full QA command with no graphics service."""
import contextlib
import io
import json
import os
import re
import unittest
import xml.etree.ElementTree as ET
from argparse import Namespace
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import panels, panelqa


class Gate(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.k = panels.kit()
        self.spec = self.k.sample_spec(names=["cluster"])
        self.path = Path(self.repo, "qa.json")
        self.path.write_text(json.dumps(self.spec))
        self.args = Namespace(target=str(self.path), root=self.repo, action="qa", json=True, live=False,
                              stats=False, out=None, term=False, html=False, width=None, treatment=None, style=None, feed=None)

    def fails(self, name, renderer):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as exc:
            panels.cmd_panels(self.args)
        self.assertEqual(1, exc.exception.code)
        got = json.loads(out.getvalue())
        row = next(f for f in got["faults"] if f["fault"] == name)
        self.assertEqual(row["renderer"], renderer)
        self.assertEqual(row["kind"], "cluster")
        self.assertTrue(all(k in row for k in ("size", "theme", "style", "phase")))
        return row

    def test_clean_cli(self):
        result = self.fm_json("panels", "qa", str(self.path))
        self.assertEqual(0, result["count"])
        self.assertGreaterEqual(result["checks"], 72)

    def test_svg_faults(self):
        text = self.k.txt
        label = self.spec["panels"][0]["data"]["clusters"][0]["label"]
        for fault, draw in (
                ("empty content", lambda d, w, h, t: []),
                ("text outside", lambda d, w, h, t: [text(w, h, "outside", t.ink)]),
                ("overlap", lambda d, w, h, t: [text(5, 25, "one", t.ink), text(8, 27, "two", t.ink)]),
                ("cut without ellipsis", lambda d, w, h, t: [text(5, 25, label[:-1], t.ink)]),
                ("contrast", lambda d, w, h, t: [text(5, 25, label, t.panel)])):
            with self.subTest(fault=fault), mock.patch.dict(self.k.KINDS["cluster"], draw=draw):
                self.fails(fault, "svg")


    def test_identical_stills_are_rasterized_once_per_width(self):
        from sampo import panelcells
        with mock.patch.object(panelcells, "grid", wraps=panelcells.grid) as grid:
            out = panelqa.check({"panels": [{"kind": "cluster", "title": "Idle", "empty": "Waiting"}]})
        self.assertEqual(out["count"], 0)
        self.assertEqual(out["checks"], 216)
        self.assertEqual(grid.call_count, 36)

    def test_cells_faults(self):
        from sampo import panelcells
        for name, text in (("blank panel", "  "), ("wide row", "界"*41), ("cut without ellipsis", "order")):
            with self.subTest(name=name), mock.patch.object(panelcells, "grid", return_value=([[(text, None, None)]],)):
                self.assertIn(self.fails(name, "cells")["width"], (80, 160))


class Drawings(SampoTestCase):
    def test_registered_drawings_and_board_variants(self):
        from sampo import panelfeed
        from test_panel_feed import snapshot
        for spec in (panels.kit().sample_spec(), panelfeed.spec({}),
                     panelfeed.spec(snapshot(3)), panelfeed.spec(snapshot(120))):
            # CLI runs the full product. Here use all SVG cases and a covering set of terminal coordinates.
            cases = {("min", "board", "light", 0), ("default", "blueprint", "dark", .25),
                     ("double", "paper", "light", .5), ("default", "board", "dark", .75)}
            result = panelqa.check(spec, cell_cases=cases)
            self.assertEqual(0, result["count"], result["faults"][:2])
            self.assertEqual(result["checks"], (72 + 2 * len(cases)) * len(spec["panels"]))

    @unittest.skipUnless(os.environ.get("FM_PANELS_QA"), "minutes long: FM_PANELS_QA=1 runs it, before a kit release")
    def test_every_terminal_drawing_of_every_kind_passes(self):  # T-5160: all 72 combinations, at both widths
        from sampo import panelfeed
        from test_panel_feed import snapshot
        for name, spec in (("samples", panels.kit().sample_spec()), ("empty", panelfeed.spec({})),
                           ("typical", panelfeed.spec(snapshot(3))), ("huge", panelfeed.spec(snapshot(120)))):
            with self.subTest(name):
                result = panelqa.check(spec)
                self.assertEqual((0, 216 * len(spec["panels"])), (result["count"], result["checks"]), result["faults"][:5])

    def recorded(self, more=1):
        """The Board's panels for the recorded day, with today's five-digit task ids and counts `more` times as large."""
        from sampo import boardkit
        text = (Path(__file__).parent / "fixtures/live/snap-3.json").read_text()
        snap = json.loads(re.sub(r"\bT-(\d{4})\b", r"T-1\1", text))
        moons = snap["stats"]["moons"]
        moons["candidates"] *= more
        for row in moons["stages"].values():
            row.update({name: n * more for name, n in row.items()})
        return [json.loads(boardkit._sources[e["key"], e["hash"]]) for e in boardkit.panels(snap)]

    def card(self, k, panel, theme, w, h):
        """What the page gets for a card, on the ground and at the place panelqa reads a body from."""
        svg = k.panel_svg(panel, theme, 1, "c", nested=True, body_only=True, body=(w, h))
        W, H = w + 2 * k.PAD, h + k.HEAD + k.FOOT
        tag, rest = svg.split(">", 1)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
                f'<g transform="translate({k.PAD} {k.HEAD})">' + rest.removesuffix("</svg>") + "</g></svg>")

    def drawn(self, still, k):
        """(cut labels, labels a later box lies on) of one drawing."""
        cut, covered, texts = set(), set(), []
        ctx = dict(aff=panelqa.term._IDENT, fill=(0., 0., 0.), fs=16., op=1., fop=1., sop=1., anchor="start")
        for el, state in panelqa._walk(ET.fromstring(still), ctx):
            tag, num = panelqa.term._tag(el), lambda name, el=el: panelqa.term._num(el, name)
            x, y = num("x") + state["aff"][4], num("y") + state["aff"][5]
            label = "".join(el.itertext()).strip() if tag == "text" else ""
            if label:
                wide = k.tw(label, state["fs"], num("letter-spacing"))
                x -= wide * {"middle": .5, "end": 1}.get(state["anchor"], 0)
                texts.append((label, x, y - state["fs"] * .7, x + wide, y))
                if label.endswith("…"):
                    cut.add(label)
            elif tag == "rect" and state["fill"][0] and state["op"] * state["fop"] > .5:
                right, low = x + num("width"), y + num("height")
                covered |= {t for t, l, top, r, b in texts if x + 1 < r and right - 1 > l and y + 1 < b and low - 1 > top}
        return cut, covered

    def words(self, k, kind, data, w, h):
        svg = k.panel_svg({"kind": kind, "title": "t", "data": data}, k.theme("board", "dark"), 1, "c", nested=True,
                          body_only=True, body=(w, h))
        return [("".join(el.itertext()), float(el.get("font-size"))) for el in ET.fromstring(svg).iter()
                if panelqa.term._tag(el) == "text"]

    def test_a_time_line_without_room_leaves_off_the_oldest_labels_and_says_how_many(self):
        k = panels.kit()
        names = [f"T-1299{i} 18:3{i}" for i in range(8)]
        data = {"events": [{"label": name, "lane": 2 * (i % 2)} for i, name in enumerate(names)]}
        self.assertEqual({t for t, _ in self.words(k, "river", data, 432, 256)}, set(names), "all have a place at 1440 px")
        self.assertEqual({t for t, _ in self.words(k, "river", data, 284, 202)}, set(names), "and on the narrowest phone")
        flat = next(h for h in range(200, 100, -4) if len(self.words(k, "river", data, 284, h)) < 8 or
                    "more" in self.words(k, "river", data, 284, h)[0][0])  # flatter than any card
        more, *seen = [t for t, _ in self.words(k, "river", data, 284, flat)]
        self.assertEqual(more, f"+{8 - len(seen)} more")
        self.assertGreaterEqual(len(seen), 5)
        self.assertIn(names[-1], seen, "the newest keeps its label")

    def test_a_cut_model_name_is_whole_in_its_title(self):
        k, theme = panels.kit(), panels.kit().theme("board", "dark")
        for panel in self.recorded():
            whole = {"Models": "jarvis/gemma3:27b", "Benchmarks": "nomic-embed-text"}.get(panel["title"])
            if whole:
                titles = [el.text for el in ET.fromstring(self.card(k, panel, theme, 432, 256)).iter() if panelqa.term._tag(el) == "title"]
                self.assertIn(whole, titles)
                self.assertNotIn("opus", titles, "a whole label needs none")

    def test_few_rows_take_the_space_of_their_card(self):
        k = panels.kit()
        one = self.words(k, "cluster", {"clusters": [{"label": "shop", "n": 1, "detail": "idle"}]}, 432, 256)
        self.assertGreaterEqual(min(size for _, size in one), 18)
        rows = {"command": "sampo live", "columns": ["Measure", "Reading"], "rows": [["Cards", "1894"], ["Builders", "2"]]}
        self.assertGreaterEqual(dict(self.words(k, "terminal", rows, 432, 256))["1894"], 16)
        self.assertEqual({size for _, size in self.words(k, "terminal", dict(rows, rows=[["Cards", "1"]] * 8), 432, 224)}, {k.SZ})

    def test_a_terminal_leaves_off_no_row_its_window_has_room_for(self):  # a share of 28.8 px was read as four rows of five
        k, lost = panels.kit(), []
        for n in range(1, 9):
            data = {"command": "shop check", "columns": ["Measure", "Reading"], "rows": [[f"row{i}", "1"] for i in range(n)]}
            for h in range(60 + 12 * (n + 1), 400):
                seen = {t for t, _ in self.words(k, "terminal", data, 612, h)}
                lost += [(n, h)] * (not {f"row{i}" for i in range(n)} <= seen)
        self.assertEqual(lost, [], "(rows, height) with a row missing")

    def test_the_drawings_stay_whole_in_the_shapes_of_real_cards(self):  # T-5174: the page asks for these, not the kind's own
        from sampo import boardkit, panelfeed
        from test_panel_feed import snapshot
        k, found = panels.kit(), []
        theme = k.theme("board", "dark")
        feeds = {"3 rows": panelfeed.spec(snapshot(3))["panels"], "120 rows": panelfeed.spec(snapshot(120))["panels"],
                 "recorded": self.recorded(), "large counts": self.recorded(13)}
        bodies = [(w, h) for h in (224, 256, 320) for w in (  # one, two and three columns wide on the page at
            288, 312, 336, 360,  # 700, 360, 390 and 1200 px
            480, 432, 456, 912, 1368, 600, 1200, 1824, 816, 1656, 2496)] + [(528, 736)]  # 1024, 1440, 1920 and 2560 px
        for name, feed in feeds.items():
            for i, panel in enumerate(feed, 1):
                own, _ = self.drawn(panelqa.term.still(k.panel_svg(panel, theme, i, f"o{i}"), 0), k)
                for body in bodies:
                    w, h = boardkit._shaped(k, body)
                    svg = self.card(k, panel, theme, w, h)
                    still = panelqa.term.still(svg, 0)
                    cut, covered = self.drawn(still, k)
                    # as the browser shows it, fitted into the card
                    size = min(map(float, re.findall(r'font-size="([\d.]+)"', svg)), default=k.SZ) * min(body[0] / w, body[1] / h)
                    least = 12 if 300 < body[0] < 400 else 11
                    faults = [*([f"text of {size:.1f} px"] if size < least - .05 else []),
                              *panelqa.svg_faults(still, panel, theme), *(f"cut shorter here: {t}" for t in sorted(cut)
                                if name != "120 rows" and not t.startswith(tuple(o[:-1] for o in own))),  # 120 are cut to fit anywhere
                              *(f"a cut number: {t}" for t in sorted(cut) if re.fullmatch(r"[\d/.,]+…", t)),
                              *(f"covered: {t}" for t in sorted(covered))]
                    found += [f"{panel['title']} ({name}) {body}: {x}" for x in faults]
        self.assertFalse(found, "\n" + "\n".join(found))
