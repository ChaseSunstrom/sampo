"""T-1642: fm critique URL|FILE takes a computed-style census of a page (every colour, font, size, radius, shadow and
spacing value in use, with counts) from a browser already here, or from a census JSON file, and critiques it against
DESIGN.md's tokens: values no token names, near-duplicates and outliers. --why SELECTOR prints the cascade behind one
element's look. Census and Cascade run on canned data; InABrowser on a real one when there is one."""
import json
import os
import pathlib
import unittest

from helpers import ForemanTestCase, headless_chrome

from sampo import critique
from sampo import shot as sshot

DESIGN = """# DESIGN.md

## Tokens

| Token | Kind | Light | Dark | Source |
|---|---|---|---|---|
| `--ink` | colour | `#1a1a1a` #1A1A1A |  | ui/t.css:2 |
| `--paper` | colour | `#ffffff` #FFFFFF | `#111111` #111111 | ui/t.css:3 |
| `--accent` | colour | `oklch(0.5 0.15 260)` #3366CC |  | ui/t.css:4 |
| `--font-body` | font | `Inter, sans-serif` |  | ui/t.css:5 |
| `--font-size-base` | font | `1rem` |  | ui/t.css:6 |
| `--radius` | length | `8px` |  | ui/t.css:7 |
| `--space-2` | length | `0.5rem` |  | ui/t.css:8 |
| `--space-4` | length | `16px` |  | ui/t.css:9 |
| `--shadow-1` | shadow | `0 1px 2px rgba(0,0,0,.1)` |  | ui/t.css:10 |
"""

CENSUS = {"url": "https://example.test/", "elements": 120, "values": {
    "colour": {"rgb(26, 26, 26)": 80, "rgb(255, 255, 255)": 40, "rgb(51, 102, 204)": 12, "rgb(52, 102, 205)": 3,
               "rgb(225, 29, 72)": 1},
    "font": {"Inter, sans-serif": 100, "\"Comic Sans MS\", cursive": 1},
    "size": {"16px": 90, "15px": 4},
    "radius": {"8px": 10, "8px 4px": 3, "calc(1px + 2px)": 3},
    "shadow": {"rgba(0, 0, 0, 0.1) 0px 1px 2px 0px": 5},
    "spacing": {"8px": 30, "16px": 20, "13px": 2}}}


class Case(ForemanTestCase):
    def setUp(self):
        super().setUp()
        with open(os.path.join(self.repo, "DESIGN.md"), "w") as f:
            f.write(DESIGN)

    def census_file(self, data=CENSUS, name="census.json"):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as f:
            json.dump(data, f)
        return path


class Census(Case):
    def test_a_canned_census_lists_the_styles_in_use_and_flags_what_design_md_does_not_name(self):
        r = self.fm("critique", self.census_file(), check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)  # findings: exit 1
        out = r.stdout
        self.assertIn("#1A1A1A ×80 --ink", out)  # the census, each value with its count and the token naming it
        self.assertIn("16px ×90", out)
        unnamed = out.split("Not named by DESIGN.md")[1].split("\n\n")[0]
        self.assertIn("#E11D48", unnamed)
        self.assertIn("comic sans ms", unnamed)
        self.assertIn("15px", unnamed)
        self.assertIn("13px", unnamed)
        listed = {ln.strip().split(" ", 1)[1].rsplit(" ×", 1)[0] for ln in unnamed.splitlines()[1:]}
        for named in ("#1A1A1A", "#3366CC", "inter", "16px", "8px"):  # 0.5rem and 1rem are 8px and 16px
            self.assertNotIn(named, listed)
        self.assertNotIn("shadow", unnamed)  # the computed form of --shadow-1 is still --shadow-1

    def test_findings_in_json(self):
        data = json.loads(self.fm("critique", self.census_file(), "--json", check=False).stdout)
        unnamed = {(u["kind"], u["value"]) for u in data["unnamed"]}
        self.assertEqual(unnamed, {("colour", "#3466CD"), ("colour", "#E11D48"), ("font", "comic sans ms"),
                                   ("size", "15px"), ("spacing", "13px"), ("radius", "8px 4px"),
                                   ("radius", "calc(1px + 2px)")})  # read as text, never as a length
        near = {(n["kind"], n["a"], n["b"]) for n in data["near"]}
        self.assertIn(("colour", "#3366CC", "#3466CD"), near)
        self.assertIn(("size", "16px", "15px"), near)
        self.assertNotIn(("spacing", "16px", "13px"), near)
        rare = {(o["kind"], o["value"]) for o in data["outliers"]}
        self.assertEqual(rare, {("colour", "#E11D48"), ("font", "comic sans ms"), ("spacing", "13px")})
        self.assertEqual(data["tokens"], 9)

    def test_without_design_md_it_still_finds_near_duplicates_and_outliers(self):
        os.unlink(os.path.join(self.repo, "DESIGN.md"))
        data = json.loads(self.fm("critique", self.census_file(), "--json", check=False).stdout)
        self.assertEqual(data["unnamed"], [])
        self.assertIn("no DESIGN.md", " ".join(data["notes"]))
        self.assertTrue(data["near"])

    def test_page_text_is_cleaned_and_capped(self):
        evil = {"url": "https://x.test/\x1b[2J", "elements": 1, "values": {
            "font": {"\x1b]0;pwned\x07Evil" + "x" * 5000: 1},
            "colour": {f"rgb({i % 256}, {i // 256}, 0)": 1 for i in range(5000)}}}
        r = self.fm("critique", self.census_file(evil), check=False)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("\x1b", r.stdout)
        self.assertNotIn("\x07", r.stdout)
        self.assertLess(len(r.stdout), 20000)
        self.assertNotIn("x" * 200, r.stdout)

    def test_a_clean_census_exits_0(self):
        clean = {"url": "file:///p.html", "elements": 3, "values": {"colour": {"rgb(26, 26, 26)": 3},
                                                                    "spacing": {"8px": 4, "16px": 4}}}
        r = self.fm("critique", self.census_file(clean))
        self.assertIn("clean", r.stdout)

    def test_a_malformed_census_is_refused(self):
        for bad in ([1, 2], {"values": {"colour": {"red": "many"}}}, {"values": "x"}):
            r = self.fm("critique", self.census_file(bad), check=False)
            self.assertEqual(r.returncode, 2, bad)
            self.assertIn("census", r.stderr)
        r = self.fm("critique", self.census_file(CENSUS), "--why", "p", check=False)
        self.assertEqual(r.returncode, 2)  # --why needs a page, not a census

    def test_no_browser_says_not_run(self):
        page = os.path.join(self.repo, "p.html")
        with open(page, "w") as f:
            f.write("<p>hi</p>")
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        env = {"FOREMAN_CHROME": "", "PATH": empty, "HOME": empty, "PLAYWRIGHT_BROWSERS_PATH": empty}
        r = self.fm("critique", page, env=env, check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("not run", r.stdout)
        self.assertIn("no browser", r.stdout)

    def test_only_files_and_localhost_unless_any_url(self):
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        env = {"FOREMAN_CHROME": "", "PATH": empty, "HOME": empty, "PLAYWRIGHT_BROWSERS_PATH": empty}
        for url in ("https://example.com/", "javascript:alert(1)", "http://user@localhost/", "data:text/html,x"):
            r = self.fm("critique", url, env=env, check=False)
            self.assertEqual(r.returncode, 2, url)
            self.assertNotIn("not run", r.stdout, url)  # refused before any browser is looked for
            self.assertIn("localhost", r.stderr, url)
        r = self.fm("critique", "https://example.com/", "--any-url", env=env, check=False)
        self.assertIn("not run", r.stdout)  # allowed: it got as far as looking for a browser

    def test_an_explicit_design_that_cannot_be_read_exits_2(self):
        r = self.fm("critique", self.census_file(), "--design", os.path.join(self.tmp, "nope.md"), check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("nope.md", r.stderr)
        bare = os.path.join(self.tmp, "BARE.md")
        with open(bare, "w") as f:
            f.write("# DESIGN.md\n\n## Direction\n\nCalm.\n")
        r = self.fm("critique", self.census_file(), "--design", bare, check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("## Tokens", r.stderr)

    def test_no_tokens_says_not_checked_against_design_md(self):
        with open(os.path.join(self.repo, "DESIGN.md"), "w") as f:
            f.write("# DESIGN.md\n\n## Direction\n\nCalm.\n")
        clean = {"url": "file:///p.html", "elements": 3, "values": {"colour": {"rgb(26, 26, 26)": 3}}}
        r = self.fm("critique", self.census_file(clean))
        last = r.stdout.strip().splitlines()[-1]
        self.assertIn("not checked against DESIGN.md", last)

    def test_values_the_page_dropped_are_noted(self):
        data = json.loads(self.fm("critique", self.census_file(dict(CENSUS, dropped={"colour": 5, "font": 2})),
                                  "--json", check=False).stdout)
        self.assertIn("7 more value(s)", " ".join(data["notes"]))

    def test_near_duplicates_use_a_relative_bound_and_keep_the_true_count(self):
        res = critique.critique(critique.load({"values": {"spacing": {"1px": 9, "2px": 9, "100px": 5,
                                                                            "106px": 5, "120px": 1}}}))
        self.assertEqual({(n["a"], n["b"]) for n in res["near"]}, {("100px", "106px")})
        many = {"values": {"colour": {f"rgb(100, 100, {100 + i})": 1 for i in range(40)}}}
        res = critique.critique(critique.load(many))
        self.assertEqual(len(res["near"]), critique.MAX_NEAR)
        self.assertGreater(res["near_total"], critique.MAX_NEAR)


class Pseudo(unittest.TestCase):
    def test_longer_bracketed_and_placeholders_kept(self):
        for s in ("Save changes", "Hello {name}, you have %d items", "Delete %(n)s files <b>now</b> ${x}", "{0} of {1}",
                  "Terms &amp; conditions&nbsp;&#169; &#x2014;"):  # entities stay entities
            p = critique.pseudo(s)
            self.assertGreaterEqual(len(p), len(s) * 1.3, s)
            self.assertTrue(p.startswith("[") and p.endswith("]"), p)
            for ph in critique.PLACEHOLDER.findall(s):
                self.assertIn(ph, p)
        self.assertNotIn("Save", critique.pseudo("Save changes"))
        p = critique.pseudo("Terms &amp; conditions&nbsp;&#169; &#x2014;")
        for ent in ("&amp;", "&nbsp;", "&#169;", "&#x2014;"):
            self.assertIn(ent, p)

    def test_empty_and_huge(self):
        self.assertEqual(critique.pseudo(""), "")
        self.assertLessEqual(len(critique.pseudo("a" * 10**6)), critique.MAX_STRESS * 2 + 20)

    def test_profiles(self):
        for name, p in critique.PROFILES.items():
            self.assertTrue(p["width"] > 0 and p["height"] > 0 and p["scale"] > 0, name)
        self.assertEqual(set(critique.PROFILES), {"tv", "eink", "car", "wrist"})


class Url(unittest.TestCase):  # T-1652: a page path with a folder in it was opened under that folder twice
    def test_a_relative_page_path_opens_that_page(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "sub", "page.html")
            os.makedirs(os.path.dirname(page))
            open(page, "w").close()
            url, root = critique._url(os.path.relpath(page) + "?a=1/../2#x", False)
            self.assertEqual(url, pathlib.Path(os.path.realpath(page)).as_uri() + "?a=1/../2#x")
            self.assertEqual(os.path.realpath(root), os.path.realpath(os.path.dirname(page)))


class Clean(unittest.TestCase):
    def test_format_and_private_characters_are_stripped(self):
        for ch in ("\U000E0041", "⁠", "⁤", "﻿", "­", "؜", "", "‮", "\x1b", "\x85"):
            self.assertNotIn(ch, critique.clean(f"a{ch}b"), repr(ch))
            self.assertNotIn(ch, sshot.safe(f"a{ch}b"), repr(ch))
        self.assertEqual(critique.clean("Inter Ünïcode"), "Inter Ünïcode")


class Cascade(unittest.TestCase):
    """CSS.getMatchedStylesForNode's answer, cut down: rules lowest precedence first, inline style last."""
    MATCHED = {
        "inlineStyle": {"cssProperties": [{"name": "padding-top", "value": "2px"}]},
        "matchedCSSRules": [
            {"rule": {"origin": "user-agent", "selectorList": {"selectors": [{"text": "p"}]},
                      "style": {"cssProperties": [{"name": "margin-top", "value": "1em"},
                                                  {"name": "display", "value": "block"}]}}, "matchingSelectors": [0]},
            {"rule": {"origin": "regular", "selectorList": {"selectors": [{"text": ".x"}, {"text": ".card p"}]},
                      "style": {"styleSheetId": "s1", "range": {"startLine": 11},
                                "cssProperties": [{"name": "margin-top", "value": "0", "important": True},
                                                  {"name": "padding-top", "value": "9px"},
                                                  {"name": "color", "value": "red", "parsedOk": False}]}},
             "matchingSelectors": [1]},
            {"rule": {"origin": "regular", "selectorList": {"selectors": [{"text": "p"}]},
                      "style": {"cssProperties": [{"name": "margin-top", "value": "4px"}]}}, "matchingSelectors": [0]}],
        "inherited": [{"matchedCSSRules": [
            {"rule": {"origin": "regular", "selectorList": {"selectors": [{"text": "body"}]},
                      "style": {"cssProperties": [{"name": "color", "value": "var(--ink)"},
                                                  {"name": "margin-left", "value": "3px"}]}},
             "matchingSelectors": [0]}]}]}

    def test_the_winning_declaration_per_property(self):
        win = {w["property"]: w for w in critique.cascade(self.MATCHED)["winners"]}
        self.assertEqual(win["margin-top"]["value"], "0")  # !important beats the later 4px
        self.assertEqual(win["margin-top"]["selector"], ".card p")
        self.assertEqual(win["padding-top"]["selector"], "style attribute")  # inline beats a rule
        self.assertEqual(win["display"]["origin"], "user-agent")
        self.assertEqual(win["color"]["value"], "var(--ink)")  # unparsed red skipped; inherited from body
        self.assertTrue(win["color"]["inherited"])
        self.assertNotIn("margin-left", win)  # margins don't inherit
        rules = critique.cascade(self.MATCHED)["rules"]
        self.assertEqual([r["selector"] for r in rules], ["style attribute", "p", ".card p", "p"])  # winner first
        self.assertEqual(rules[2]["line"], 12)

    def test_stylesheet_sources_and_layers(self):
        sheets = {"s1": {"sourceURL": "https://x.test/css/site.css?v=2", "isInline": False, "startLine": 0}}
        res = critique.cascade(self.MATCHED, sheets=sheets)
        self.assertEqual(res["rules"][2]["source"], "site.css:12")
        self.assertEqual(res["notes"], [])
        layered = json.loads(json.dumps(self.MATCHED))
        layered["matchedCSSRules"][1]["rule"]["layers"] = [{"text": "base"}]
        self.assertIn("@layer", " ".join(critique.cascade(layered)["notes"]))

    def test_the_report_is_capped(self):
        rules = [{"selector": f".r{i}", "origin": "regular", "line": i, "source": None, "inherited": False}
                 for i in range(50)]
        winners = [dict(rules[0], property=f"--p{i}", value="1", important=False, computed=None) for i in range(100)]
        text = critique.why_report({"rules": rules, "winners": winners, "notes": []}, "file:///p", "p", [])
        self.assertIn(f"… {50 - critique.WHY_RULES} more (--json)", text)
        self.assertIn(f"… {100 - critique.WHY_WINNERS} more (--json)", text)
        self.assertLess(len(text.splitlines()), critique.WHY_RULES + critique.WHY_WINNERS + 10)


SLOP = {"url": "slop.html", "elements": 200, "values": {
    "colour": {"rgb(17, 24, 39)": 60, "rgb(255, 255, 255)": 40, "rgb(99, 102, 241)": 12, "rgb(107, 114, 128)": 9,
               "rgb(229, 231, 235)": 8, "rgb(243, 244, 246)": 6},
    "font": {"Inter, sans-serif": 120},
    "size": {"16px": 90, "14px": 20, "18px": 6},
    "radius": {"8px": 30, "9999px": 2},
    "shadow": {"rgba(0, 0, 0, 0.1) 0px 1px 3px 0px": 14},
    "spacing": {"16px": 40, "8px": 12, "24px": 8}}}
VARIED = {"url": "varied.html", "elements": 90, "values": {
    "colour": {"rgb(40, 30, 20)": 50, "rgb(250, 244, 230)": 30, "rgb(196, 80, 30)": 8},
    "font": {"Fraunces, serif": 60, "\"IBM Plex Mono\", monospace": 10},
    "size": {"13px": 20, "16px": 40, "24px": 8, "40px": 2},
    "radius": {"2px": 6, "12px": 4},
    "shadow": {},
    "spacing": {"4px": 10, "12px": 9, "20px": 8, "32px": 6}}}


class Bingo(Case):
    def test_a_templated_census_scores_a_line_and_a_varied_one_none(self):
        res = critique.bingo(critique.load(SLOP))
        self.assertEqual({t for t, why in res["tells"].items() if why},
                         {"generic-font", "violet-accent", "stock-greys", "one-radius", "same-shadow", "one-gap",
                          "flat-scale"})
        self.assertIn(["generic-font", "violet-accent", "stock-greys"], res["lines"])
        self.assertIn(["stock-greys", "same-shadow", "flat-scale"], res["lines"])  # the anti-diagonal
        r = self.fm("critique", self.census_file(SLOP), "--bingo", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("■ generic-font (inter)", r.stdout)
        self.assertIn("BINGO: generic-font + violet-accent + stock-greys", r.stdout)
        r = self.fm("critique", self.census_file(VARIED), "--bingo", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no bingo: 0 of 9 tells", r.stdout)

    def test_sprawl_and_drift(self):
        many = dict(SLOP, values=dict(SLOP["values"], size={f"{10 + 3 * i}px": 5 for i in range(10)},
                                      colour={"rgb(10, 10, 10)": 9, "rgb(11, 10, 10)": 3, "rgb(10, 11, 10)": 2,
                                              "rgb(10, 10, 11)": 2}))
        t = critique.bingo(critique.load(many))["tells"]
        self.assertEqual((bool(t["size-sprawl"]), bool(t["flat-scale"]), bool(t["near-drift"])), (True, False, True))


def png(path, w, h, paint):
    """A w×h PNG, white but where paint(x, y) gives an (r, g, b)."""
    from sampo import img
    px = bytearray()
    for y in range(h):
        for x in range(w):
            px += bytes(paint(x, y) or (255, 255, 255)) + b"\xff"
    img.save(path, w, h, bytes(px))
    return img.load(path)


def ring(x0, y0, x1, y1, rgb=(200, 30, 30)):
    """paint(x, y) for a 2-pixel rectangle outline from (x0, y0) to (x1, y1)."""
    def paint(x, y):
        inside = x0 <= x <= x1 and y0 <= y <= y1
        edge = x - x0 < 2 or x1 - x < 2 or y - y0 < 2 or y1 - y < 2
        return rgb if inside and edge else None
    return paint


class Marks(Case):
    def test_strokes_red_only_on_the_marked_shot_become_boxes_in_reading_order(self):
        loop = ring(40, 20, 91, 50)
        dot = lambda x, y: (220, 0, 0) if 10 <= x <= 12 and 70 <= y <= 72 else None  # noqa: E731
        page_red = lambda x, y: (230, 20, 20) if 100 <= x <= 110 and 5 <= y <= 15 else None  # noqa: E731
        fresh = png(os.path.join(self.tmp, "f.png"), 128, 96, page_red)
        marked = png(os.path.join(self.tmp, "m.png"), 128, 96, lambda x, y: loop(x, y) or dot(x, y) or page_red(x, y)
                     or ((210, 0, 0) if (x, y) == (5, 5) else None))
        boxes = critique.find_marks(marked, fresh)
        # the page's own red block and a 1-pixel speck are not marks; the ring is one mark
        self.assertEqual([(b["x"], b["y"], b["w"], b["h"]) for b in boxes], [(40, 20, 52, 31), (10, 70, 3, 3)])

    def test_a_marks_file_is_checked_before_any_browser(self):
        bad = os.path.join(self.tmp, "m.json")
        for body in ("[{\"x\": 1}]", "{", "[]", "[{\"x\": 1, \"y\": 1, \"w\": 0, \"h\": 2}]"):
            with open(bad, "w") as f:
                f.write(body)
            r = self.fm("critique", os.path.join(self.repo, "nope.html"), "--marks", bad, check=False)
            self.assertEqual((r.returncode, "--marks" in r.stderr), (2, True), body + r.stdout + r.stderr)
        r = self.fm("critique", os.path.join(self.repo, "nope.html"), "--marks", "missing.png", check=False)
        self.assertEqual(r.returncode, 2, r.stderr)
        r = self.fm("critique", self.census_file(), "--marks", bad, check=False)
        self.assertEqual((r.returncode, "needs a page" in r.stderr), (2, True), r.stderr)
        for flags, said in ((["--bingo", "--why", "p"], "one at a time"), (["--note", "x"], "--note goes with"),
                            (["--marks", bad, "--note", "x"], "--note goes with")):
            r = self.fm("critique", self.census_file(), *flags, check=False)
            self.assertEqual((r.returncode, said in r.stderr), (2, True), r.stderr)
        r = self.fm("critique", "--stress", "x", "--bingo", check=False)
        self.assertEqual(r.returncode, 2, r.stderr)


class Brief(Case):
    def test_quoted_phrases_from_the_brief_less_its_verify_commands(self):
        from sampo import core as c
        self.fm("task", "new", "Add the export menu", "--type", "FEATURE", "--tier", "S",
                "--ac", "the menu says \"Export as CSV\" and “Copy link” :: fm critique p.html --brief \"x y\"",
                "--step", "build the export menu in p.html", "--focus")
        b = c.find_brief(c.find_project(self.repo), "T-0001")
        self.assertEqual(critique.phrases(b), ["Export as CSV", "Copy link"])
        self.assertEqual(critique.built("Menu\n  export   AS csv", ["Export as CSV", "Copy link"]),
                         [{"phrase": "Export as CSV", "found": True}, {"phrase": "Copy link", "found": False}])
        self.fm("task", "new", "Tidy the code", "--type", "CLEAN", "--tier", "S", "--ac", "clean :: true",
                "--step", "x")
        r = self.fm("critique", os.path.join(self.repo, "p.html"), "--brief", "T-0002", check=False)
        self.assertEqual((r.returncode, "quotes no phrases" in r.stderr), (2, True), r.stderr)
        r = self.fm("critique", os.path.join(self.repo, "p.html"), "--brief", "T-0099", check=False)
        self.assertEqual((r.returncode, "no task T-0099" in r.stderr), (2, True), r.stderr)


@unittest.skipUnless(headless_chrome(), "no headless Chromium here")
class InABrowser(Case):
    def test_marks_brief_and_bingo_on_a_real_page(self):
        from sampo import core as c
        from sampo import img
        page = os.path.join(self.repo, "m.html")
        with open(page, "w") as f:
            f.write("<style>body{margin:0;font:16px Inter,sans-serif;background:#fff} button{position:absolute;"
                    "left:100px;top:100px;width:120px;height:40px}</style><input placeholder='Search rows'>"
                    "<button id=go aria-label='Export as CSV'>Export</button>")
        path, _ = sshot.find_browser("test")
        b = sshot.Browser(path, (320, 200))
        try:
            critique._open(b, pathlib.Path(page).as_uri(), self.repo, False)
            shot = img.decode(b.png())
        finally:
            b.close()
        loop, px = ring(95, 95, 225, 145), bytearray(shot.rgba)
        for y in range(shot.height):
            for x in range(shot.width):
                if loop(x, y):
                    px[(y * shot.width + x) * 4:(y * shot.width + x) * 4 + 3] = bytes((200, 30, 30))
        marked = os.path.join(self.tmp, "marked.png")
        img.save(marked, shot.width, shot.height, bytes(px))
        self.fm("task", "new", "Build the toolbar", "--type", "FEATURE", "--tier", "S", "--ac",
                "it has \"Search rows\" and \"Undo\" :: true", "--step", "x", "--focus")
        data = json.loads(self.fm("critique", page, "--marks", marked, "--note", "Make it bigger", "--json").stdout)
        (m,) = data["marks"]
        self.assertEqual((m["selector"], m["new"]), ("#go", True), data)
        t = c.find_brief(c.find_project(self.repo), m["task"])
        self.assertEqual((t.type, t.meta.get("scope")), ("FIX", ["m.html"]))
        self.assertIn("Make it bigger (#go on m.html)", t.title)
        again = json.loads(self.fm("critique", page, "--marks", marked, "--note", "Make it bigger", "--json").stdout)
        self.assertEqual((again["marks"][0]["task"], again["marks"][0]["new"]), (m["task"], False))
        r = self.fm("critique", page, "--brief", check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("✓ \"Search rows\"", r.stdout)
        self.assertIn("✗ \"Undo\": not on the page", r.stdout)
        r = self.fm("critique", page, "--bingo", check=False)
        self.assertIn("■ generic-font (", r.stdout, r.stderr)  # Inter, or the button's and input's own system font
        self.assertEqual((r.returncode, "no bingo:" in r.stdout), (0, True), r.stdout)

    def test_a_surface_is_recorded_as_on_the_kit_only_when_a_kit_panel_is_on_its_page(self):  # T-4236
        from sampo import core
        spec = json.loads(self.fm("panels", "sample").stdout)
        with open(os.path.join(self.repo, "spec.json"), "w") as f:
            json.dump(dict(spec, panels=spec["panels"][:2]), f)
        self.fm("panels", "sheet", "spec.json", "--out", os.path.join(self.repo, "sheet"))
        with open(os.path.join(self.repo, "sheet-dark.svg"), encoding="utf-8") as f:
            drawn = f.read()
        for name, body in (("kit.html", drawn), ("own.html", "<svg role=img aria-labelledby=t><desc>bars: a, b</desc></svg>")):
            with open(os.path.join(self.repo, name), "w", encoding="utf-8") as f:
                f.write(f"<style>body{{margin:0}}</style>{body}")
        self.fm("critique", "kit.html", "--surface", "live page", check=False)
        got = json.loads(self.fm("critique", "own.html", "--surface", "Board", "--json", check=False).stdout)
        self.assertEqual(got["surface"]["kit"], [])
        p = core.find_project(self.repo)
        kit = [e["data"]["surface"] for e in core.ledger_events(p, ["surface_kit"])]
        self.assertEqual(kit, ["live page"])
        self.assertEqual([e["data"]["surface"] for e in core.ledger_events(p, ["surface_critique"])], ["live page", "Board"])
        r = self.fm("measure", "surfaces-off-kit", "--max", "0", check=False)
        self.assertEqual(r.returncode, 1, "a surface with no record is off the kit")
        self.assertIn("surfaces-off-kit: ", r.stdout)
        self.assertNotEqual(self.fm("critique", "own.html", "--surface", "a wall", check=False).returncode, 0)

    def test_the_live_page_is_on_the_kit_by_its_own_pictures(self):  # T-6732: it asks for them by name, not by file
        from sampo import live
        from test_panel_feed import snapshot
        self.assertEqual(critique.kit_drawings(["live tests", "live nothing", "live null", "", "file /api/panel?key=tests"]), ["tiles"])
        path = os.path.join(self.repo, "snap.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snapshot(3), f)
        with live.recorded(path) as url:
            got = json.loads(self.fm("critique", url + "#view=board", "--surface", "Board", "--json", check=False).stdout)
        self.assertIn("cluster", got["surface"]["kit"], got["surface"])

    def test_a_real_page_census_and_why(self):
        page = os.path.join(self.repo, "p.html")
        with open(page, "w") as f:
            f.write("<style>:root{--ink:#1a1a1a} body{color:var(--ink);font-family:Inter,sans-serif;margin:16px}"
                    ".card{padding:8px;border-radius:8px;background:#e11d48} .card p{margin:0 !important}"
                    "p{margin:4px}</style><div class=card><p id=t>hi</p></div>")
        data = json.loads(self.fm("critique", page, "--json", check=False).stdout)
        self.assertIn("#E11D48", {u["value"] for u in data["unnamed"]}, data)
        self.assertEqual(data["census"]["values"]["colour"]["#1A1A1A"], 1)
        why = self.fm("critique", page, "--why", "#t").stdout
        self.assertIn(".card p", why)
        self.assertIn("margin-top: 0px !important  ← .card p", why)  # the longhand, beating the later p's 4px
        self.assertNotIn("style attribute", why)  # #t has none
        self.assertIn("color: var(--ink)", why)
        self.assertIn("p.html:1", why)  # the rule's stylesheet: the page's own <style>
        r = self.fm("critique", page, "--why", "#nope", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("matches nothing", r.stdout + r.stderr)

    def test_frozen_before_the_census_blocked_requests_and_a_moved_page_noted(self):
        page = os.path.join(self.repo, "a.html")
        with open(page, "w") as f:
            f.write("<style>@keyframes k{from{background:#ff0000}to{background:#00ff00}}"
                    "div{height:40px;animation:k 30s forwards}</style><div></div>"
                    "<img src='http://example.com/x.png'><script>history.replaceState(null, '', '#moved')</script>")
        data = json.loads(self.fm("critique", page, "--json", check=False).stdout)
        colours = data["census"]["values"]["colour"]
        self.assertIn("#00FF00", colours, colours)  # the finite animation finished, as fm shot --frozen holds it
        self.assertNotIn("#FF0000", colours)
        notes = " ".join(data["notes"])
        self.assertIn("blocked http://example.com/x.png", notes)
        self.assertIn("#moved", notes)  # location.href differs from the URL asked for


if __name__ == "__main__":
    unittest.main()
