"""T-11207: the Factory UI's design system (plugin/web/factory/design), the Sight glass direction. Static checks on
DESIGN.md (the template, the six directions drafted, the pick and why), the tokens (one set of roles in both themes,
JSON and CSS agreeing, every text pair at its floor over the blurred-backdrop budget, accents clear of status hues),
the fallbacks (reduced motion, more contrast, reduced transparency, forced colours, no backdrop-filter, a phone's
lighter blur), components drawn from tokens only, motion on the compositor only, a gallery inside the strict CSP with
recorded real data. Then the gallery in a real Chromium: every component in both themes at desktop and phone width,
reduced motion landing values at once, the light following focus, a row opening its sheet (by click and by key, as a
shared-element move with and without the View Transitions API), rows streaming in, the command bar, toasts, short or
missing data said as such, and the frame budget at phone width."""
import json
import os
import re
import sys
import threading
import time
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from helpers import PLUGIN, headless_chrome

sys.path.insert(0, os.path.join(PLUGIN, "lib"))
from sampo import design, img  # noqa: E402  the WCAG contrast, OKLCH hue and PNG reader the rest of Sampo uses

WEB = os.path.join(PLUGIN, "web")
DS = os.path.join(WEB, "factory", "design")
# No tank: cac17976ff (T-11327) took the lead machine's panel and its two tanks out of the gallery, and no other page draws one
COMPONENTS = ("nav", "panel", "card", "counter", "table", "chart", "cmd", "toast", "sheet", "chip", "button",
              "ring", "spark", "timeline", "bars", "swatch")
TEMPLATE = ("Point of view", "Interview", "Direction", "Knobs", "Tokens", "Signature moves", "Banned", "Allowed exceptions")
CARD_FIELDS = ("Feels like", "Palette", "Type", "Layout", "Motion", "Signature move", "Audacity", "Fits because")
STATUS = ("error", "warning", "success")
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")


def text(name):
    with open(os.path.join(DS, name), encoding="utf-8") as f:
        return f.read()


def direction_section(md):
    """T-14223: the '## Directions considered' section, up to the next '## ' heading, so prose after it cannot add a card."""
    start = md.index("## Directions considered")
    nxt = re.compile(r"(?m)^## ").search(md, start + 1)
    return md[start:nxt.start() if nxt else len(md)]


def tokens():
    with open(os.path.join(DS, "tokens.json"), encoding="utf-8") as f:
        return json.load(f)


def rgba(value):
    """'#RRGGBB' or 'rgba(r,g,b,a)' -> (r, g, b, a)."""
    v = value.strip()
    if v.startswith("#"):
        return tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (1.0,)
    m = re.fullmatch(r"rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)", v)
    if not m:
        raise ValueError(f"not a colour: {value}")
    return int(m[1]), int(m[2]), int(m[3]), float(m[4])


def over(top, under):
    """top composited over an opaque under: the colour the eye gets."""
    r, g, b, a = rgba(top)
    u = rgba(under)
    return "#" + "".join(f"{round(a * x + (1 - a) * y):02X}" for x, y in zip((r, g, b), u[:3]))


def mix(a, b, t):
    """t of b over a: a blurred backdrop holding t of b's ink."""
    r, g, bl, _ = rgba(b)
    return over(f"rgba({r},{g},{bl},{t})", a)


def ratio(a, b):
    """WCAG contrast of two opaque hex colours, by sampo.design (the brand's own measure)."""
    return design.contrast(design.parse_colour(a), design.parse_colour(b))


def hue(hexv):
    """OKLCH hue, as the brand's own test measures it (test_sampo_design)."""
    return design.oklch_of(design.parse_colour(hexv))[2]


def gap(h1, h2):
    d = abs(h1 - h2) % 360
    return min(d, 360 - d)


def png_size(path):
    """A PNG's width and height from its header (sampo.img; ValueError for a file that is not a PNG)."""
    i = img.info(path)
    return i["width"], i["height"]


def png_pixels_distinct(path):
    """How many byte values the decoded RGBA pixels use: a flat or stub image uses few, a real render most. sampo.img
    decodes the whole frame, so a cut or broken file fails here too."""
    return len(set(img.load(path).rgba))


def css_vars(block):
    return dict(re.findall(r"(--fx-[a-z0-9-]+)\s*:\s*([^;]+?)\s*;", block))


def block(css, selector):
    """The declarations of the first rule whose selector is exactly `selector` (no nesting inside)."""
    i = css.find(selector + "{")
    if i < 0:
        return ""
    j = css.index("{", i)
    return css[j + 1:css.index("}", j)]


def expected_css():
    """tokens.json as the custom properties tokens.css must declare: theme roles as --fx-NAME, shared as --fx-GROUP-NAME."""
    t = tokens()
    shared = {f"--fx-{g}-{n}": v["$value"] for g, grp in t["shared"].items() for n, v in grp.items() if not n.startswith("$")}
    themes = {th: {f"--fx-{n}": v["$value"] for n, v in roles.items() if not n.startswith("$")} for th, roles in t["theme"].items()}
    return shared, themes


class Design(unittest.TestCase):
    def test_design_md_has_the_template_and_the_pick_with_why(self):
        md = text("DESIGN.md")
        heads = re.findall(r"^## (.+)$", md, re.M)
        self.assertEqual([h for h in heads if h in TEMPLATE], list(TEMPLATE), "the playbook's headings, in order")
        direction = md[md.index("## Direction"):md.index("## Knobs")]
        self.assertRegex(direction, r"own: Sight glass, audacity bold\.", "the pick and its audacity")
        self.assertRegex(direction, r"Runner-up: Eyepiece[^\n]*because", "the runner-up and why it lost")
        self.assertRegex(direction, r"(?i)why[^\n]{40,}", "why the pick won")
        self.assertRegex(md, r"(?m)^1\. Who and when: .+\((user|assumed)\)$")
        self.assertRegex(md, r"(?m)^3\. Never: .+\((user|assumed)\)$")
        self.assertIn("## Frame budget", md, "the measured frame budget is recorded")
        self.assertRegex(md[md.index("## Frame budget"):], r"\d+(\.\d+)? ms", "a measured number, not a promise")
        frame = md[md.index("## Frame budget"):]
        self.assertIn("Where the long frames come from (T-11214", frame, "the long frames of the gallery demo are traced and the cost recorded")
        self.assertRegex(frame, r"(?s)ThreadTime.{0,1200}0\.\d+ of a thread", "the main thread's own share is a measured number")

    def test_six_directions_were_drafted_as_full_cards_with_a_table_and_renders(self):
        md = text("DESIGN.md")
        drafts = direction_section(md)
        cards = re.split(r"(?m)^### ", drafts)[1:]
        self.assertEqual(len(cards), 6, "six directions")
        names = []
        for card in cards:
            names.append(card.split("\n", 1)[0])
            for field in CARD_FIELDS:
                self.assertIn(f"**{field}:**", card, f"{names[-1]}: {field}")
            self.assertRegex(card, r"\d+(\.\d+)?:1", f"{names[-1]}: a measured contrast")
            self.assertRegex(card, r"\*\*Audacity:\*\* (safe|bold|wild)")
        self.assertEqual(len(set(names)), 6)
        sources = [re.search(r"\(([^)]+)\)", n)[1] for n in names]
        self.assertGreaterEqual(sum(1 for s in sources if s.startswith(("bank", "look-"))), 4, "four or more from the bank or the looks")
        self.assertLessEqual(sum(1 for s in sources if s == "own"), 2)
        auds = set(re.findall(r"\*\*Audacity:\*\* (safe|bold|wild)", drafts))
        self.assertEqual(auds, {"safe", "bold", "wild"}, "each audacity at least once")
        rows = re.findall(r"(?m)^\| [1-6] [^|]+\|", drafts)
        self.assertEqual(len(rows), 6, "the comparison table: one row per direction")
        # each sheet's shape: six 16:10 renders 3 by 2; the gallery as four views a row (1440 and 390 wide, both themes,
        # each 1440 view at half size beside the phone views), the plain page over the same with its overlays open
        for shot, aspect, what in (("shots/directions.png", 3 * 1.6 / 2, "the six renders as a 3 by 2 sheet of 16:10 views"),
                                   ("shots/gallery.png", (2 * 720 + 2 * 200) / 900, "the gallery: four views a row, plain over open")):
            path = os.path.join(DS, shot)
            self.assertIn(shot, md, f"DESIGN.md shows {shot}")
            w, h = png_size(path)
            self.assertGreaterEqual(w, 1000, shot)
            self.assertAlmostEqual(w / h, aspect, delta=0.25, msg=f"{shot}: {what}")
            self.assertLess(os.path.getsize(path), 900_000, f"{shot}: the repo carries a contact sheet, not raw shots")
            self.assertGreaterEqual(png_pixels_distinct(path), 128, f"{shot}: a render, not a flat or stub image")

    def test_prose_after_the_directions_section_does_not_add_a_card(self):  # T-14223
        md = text("DESIGN.md")

        def cards(s):
            return re.split(r"(?m)^### ", direction_section(s))[1:]
        self.assertEqual(len(cards(md)), 6)
        self.assertEqual(len(cards(md + "\n## Notes\n\n### Not a direction\nProse that names six directions.\n")), 6)

    def test_a_removed_card_is_counted_out(self):  # T-14223: the six-card check then fails
        md = text("DESIGN.md")
        section = direction_section(md)
        starts = [m.start() for m in re.finditer(r"(?m)^### ", section)]
        cut = section[:starts[1]] + section[starts[2]:]
        self.assertEqual(len(re.split(r"(?m)^### ", direction_section(md.replace(section, cut)))[1:]), 5)

    def test_tokens_json_and_css_agree_in_both_themes(self):
        shared, themes = expected_css()
        css = text("tokens.css")
        self.assertEqual(set(themes), {"dark", "light"})
        self.assertEqual(set(themes["dark"]), set(themes["light"]), "one set of roles in both themes")
        root = css_vars(block(css, ":root"))  # light at the root, the way sampo design extract reads a sheet
        for name, value in {**shared, **themes["light"]}.items():
            self.assertEqual(root.get(name), value, f":root {name}")
        dark = css_vars(block(css, ':root[data-fx-theme="dark"]'))
        auto = css_vars(block(css, ':root:not([data-fx-theme="light"])'))
        self.assertIn("@media(prefers-color-scheme:dark){:root:not([data-fx-theme=\"light\"]){", re.sub(r"\s+", "", css),
                      "the system's dark scheme picks dark unless the viewer chose light")
        for name, value in themes["dark"].items():
            self.assertEqual(dark.get(name), value, f"dark {name}")
            self.assertEqual(auto.get(name), value, f"dark by the system's scheme {name}")
        for need in ("ground", "text", "text-muted", "accent", "on-accent", "focus", "light", "glass-1", "glass-2", "glass-3",
                     "glass-edge", "glass-top", "solid-1", "solid-2", "solid-3", "shadow-1", "shadow-2", "shadow-3", *STATUS):
            self.assertIn(f"--fx-{need}", themes["dark"], need)
        for group in ("font", "size", "space", "radius", "blur", "duration", "ease", "z"):
            self.assertTrue(any(k.startswith(f"--fx-{group}-") for k in shared), group)

    def test_every_text_pair_holds_its_floor_over_the_blurred_backdrop_budget(self):
        t = tokens()
        c = t["contrast"]
        self.assertGreaterEqual(c["budget"], 0.3, "the budget assumes at least 30% of a backdrop's brightest ink survives the blur")
        for th, roles in t["theme"].items():
            v = {n: r["$value"] for n, r in roles.items() if not n.startswith("$")}
            for n in (1, 2, 3):
                self.assertEqual(v[f"solid-{n}"].upper(), over(v[f"glass-{n}"], v["ground"]).upper(),
                                 f"{th}: solid-{n} is glass-{n} over the ground, the opaque fallback")
            for pair in c["pairs"]:
                floor = pair["min"]
                fg, bg = v[pair["fg"]], v[pair["bg"]]
                if bg.startswith("rgba"):  # glass: over the ground and over each worst backdrop the blur can leave
                    under = [v["ground"]] + [mix(v["ground"], w, c["budget"]) for w in c["worst"][th]]
                    got = min(ratio(fg, over(bg, u)) for u in under)
                else:
                    got = ratio(fg, bg)
                self.assertGreaterEqual(got, floor, f"{th}: {pair['fg']} on {pair['bg']} {got:.2f}:1 under {floor}:1")
        names = {(p["fg"], p["bg"]) for p in c["pairs"]}
        for fg in ("text", "text-muted", "accent", *STATUS):
            for bg in ("glass-1", "glass-2", "glass-3", "ground"):
                self.assertIn((fg, bg), names, f"{fg} on {bg} is measured")

    def test_the_frame_budget_on_a_busy_host_is_not_measured_and_with_the_switch_that_is_a_miss_not_a_pass(self):
        from unittest import mock
        with mock.patch("os.getloadavg", return_value=(41.0, 40.0, 38.0)), mock.patch("os.cpu_count", return_value=16):
            with self.assertRaises(unittest.SkipTest) as skipped:
                Gallery.skip_on_a_busy_host()
            self.assertTrue(str(skipped.exception).startswith("not measured: load 41.0"), str(skipped.exception))
            with mock.patch.dict(os.environ, {"FOREMAN_REQUIRE_FRAME_BUDGET": "1"}):
                with self.assertRaises(AssertionError) as missed:
                    Gallery.skip_on_a_busy_host()
            self.assertTrue(str(missed.exception).startswith("not measured: load 41.0"), str(missed.exception))
        with mock.patch("os.getloadavg", return_value=(2.0, 2.0, 2.0)), mock.patch("os.cpu_count", return_value=16), \
                mock.patch.dict(os.environ, {"FOREMAN_REQUIRE_FRAME_BUDGET": "1"}):
            Gallery.skip_on_a_busy_host()  # a quiet host measures either way

    def test_the_frame_budget_skips_a_busy_host_on_its_1_or_5_minute_load(self):
        from unittest import mock
        cases = (((1.0, 40.0, 0.0), True, "busy for 5 minutes, a quiet last minute: still busy"),
                 ((40.0, 1.0, 0.0), True, "a burst in the last minute"),
                 ((2.0, 2.0, 2.0), False, "quiet: measured"),
                 (OSError("no load average"), False, "no load average (a platform without one): measured"))
        for load, skips, why in cases:
            arg = {"side_effect": load} if isinstance(load, Exception) else {"return_value": load}
            with mock.patch("os.getloadavg", **arg), mock.patch("os.cpu_count", return_value=16):
                try:
                    Gallery.skip_on_a_busy_host()
                    skipped = False
                except unittest.SkipTest as e:
                    skipped = True
                    self.assertIn("per core", str(e), why)
            self.assertEqual(skipped, skips, why)

    def test_accents_and_lights_sit_30_degrees_from_the_status_hues(self):
        for th, roles in tokens()["theme"].items():
            v = {n: r["$value"] for n, r in roles.items() if not n.startswith("$")}
            for a in ("accent", "light", "bronze"):
                for s in STATUS:
                    self.assertGreaterEqual(gap(hue(v[a]), hue(v[s])), 30, f"{th}: {a} {v[a]} vs {s} {v[s]}")
            self.assertFalse(270 <= hue(v["accent"]) <= 310, f"{th}: the accent {v['accent']} is not indigo or violet "
                             f"(OKLCH hue {hue(v['accent']):.0f}; #6366F1 sits at 277)")

    def test_fallbacks_for_motion_contrast_transparency_forced_colours_and_no_blur(self):
        css = text("tokens.css") + text("components.css")
        flat = re.sub(r"\s+", "", css)
        self.assertIn("@media(prefers-reduced-motion:reduce)", flat)
        self.assertIn("@media(prefers-contrast:more)", flat)
        self.assertIn("@media(prefers-reduced-transparency:reduce)", flat)
        self.assertIn("@media(forced-colors:active)", flat)
        self.assertRegex(flat, r"@supportsnot\(\(backdrop-filter:blur\(1px\)\)or\(-webkit-backdrop-filter:blur\(1px\)\)\)")
        for q in ("prefers-contrast:more", "prefers-reduced-transparency:reduce", "@supportsnot"):
            seg = flat[flat.index(q):][:600]
            self.assertIn("--fx-glass-1:var(--fx-solid-1)", seg, f"{q}: glass turns opaque")
        rm = flat[flat.index("@media(prefers-reduced-motion:reduce)"):][:500]
        self.assertRegex(rm, r"--fx-duration-(move|enter):0", "reduced motion: no movement time")
        phone = flat[flat.index("@media(max-width:700px)"):][:400]
        self.assertRegex(phone, r"--fx-blur-1:var\(--fx-blur-phone\)", "a phone blurs less: its GPU")

    def test_components_exist_and_take_colour_from_tokens_only(self):
        css = text("components.css")
        for c in COMPONENTS:
            self.assertRegex(css, rf"\.fx-{c}[\s,{{:.\[]", c)
        no_comments = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", no_comments), [], "no raw hex: colour comes from tokens")
        self.assertEqual(re.findall(r"rgba?\(\s*\d", no_comments), [], "no raw rgb(a): colour comes from tokens")
        defined = set(css_vars(text("tokens.css"))) | set(re.findall(r"(--fx-[a-z0-9-]+)\s*:", css))
        used = set(re.findall(r"var\((--fx-[a-z0-9-]+)", css + text("gallery.css")))
        self.assertEqual(sorted(used - defined), [], "every token used is defined")
        radii = set(re.findall(r"border-radius:\s*var\((--fx-radius-[a-z]+)\)", css))
        self.assertGreaterEqual(len(radii), 4, "radius per element class, not one radius everywhere")

    def test_every_token_has_a_consumer(self):
        declared = set(css_vars(text("tokens.css")))
        files = "".join(text(f) for f in ("tokens.css", "components.css", "gallery.css", "motion.js", "gallery.js"))
        used = set(re.findall(r"var\((--fx-[a-z0-9-]+)", files)) | set(re.findall(r"[\"'](--fx-[a-z0-9-]+)[\"']", files))
        self.assertEqual(sorted(declared - used), [], "a token no component, fallback, the gallery or motion.js reads")

    def test_motion_runs_on_the_compositor_only(self):
        css = text("components.css") + text("gallery.css")
        for name, body in re.findall(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", css):
            props = set(re.findall(r"([a-z-]+)\s*:", body))
            self.assertLessEqual(props, {"transform", "opacity", "offset"}, f"@keyframes {name} animates {props - {'transform', 'opacity'}}")
        for prop in re.findall(r"transition(?:-property)?:\s*([^;}]+)", css):
            for part in prop.split(","):
                word = part.strip().split()[0]
                self.assertIn(word, ("transform", "opacity", "none", "background-color", "border-color", "color", "box-shadow"),
                              f"transition on {word}: layout or blur in motion costs the frame budget")
        js = text("motion.js")
        for keys in re.findall(r"\.animate\(\s*\[([^\]]*)\]", js):
            props = set(re.findall(r"([a-zA-Z]+)\s*:", keys))
            self.assertLessEqual(props, {"transform", "opacity", "offset", "easing"}, f"WAAPI animates {props}")

    def test_motion_js_honours_reduced_motion_and_names_its_parts(self):
        js = text("motion.js")
        self.assertIn('matchMedia("(prefers-reduced-motion: reduce)")', js)
        exported = re.search(r"window\.fx = Object\.freeze\(\{([^}]*)\}\)", js)[1].replace(" ", "").split(",")
        self.assertEqual(set(exported), {"reduced", "spring", "exit", "counter", "stream", "light", "share", "toast", "draw", "meter"})
        for part in exported:
            self.assertRegex(js, rf"\bfunction {part}\(|\bconst {part} = ", f"{part} is defined")
        md = text("DESIGN.md")
        motion = md[md.index("## Motion"):md.index("## Frame budget")]
        for part in exported:  # the doc names every part motion.js exposes, so none is a surprise
            self.assertRegex(motion, rf"`{part}\(", f"DESIGN.md's Motion section names fx.{part}")
        self.assertNotRegex(js, r"\beval\(|new Function|innerHTML\s*=|setAttribute\(\s*[\"']style", "inside the CSP and no HTML from data")

    def test_the_gallery_carries_its_csp_in_a_meta_tag(self):  # T-11327: a page served without the header is still bound
        page = text("gallery.html")
        meta = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)"', page)
        self.assertIsNotNone(meta, "gallery.html has a CSP meta")
        header_only = ("frame-ancestors",)  # a meta cannot carry these; the header in the test server does
        self.assertEqual(meta.group(1).split("; "), [d for d in CSP.split("; ") if not d.startswith(header_only)])
        self.assertNotIn("data-g=\"load-value\"", page, "the lead machine panel is gone with its data")
        self.assertNotIn("machine", json.loads(text("gallery-data.json")), "the snapshot ships no machine block")

    def test_the_gallery_stays_inside_the_strict_csp(self):
        page = text("gallery.html")
        self.assertNotRegex(page, r"<script(?![^>]*\bsrc=)", "no inline script")
        self.assertNotRegex(page, r"<style", "no inline style")
        self.assertNotRegex(page, r"\son[a-z]+\s*=", "no inline handlers")
        self.assertNotRegex(page, r"\sstyle\s*=", "no style attributes")
        for f in ("gallery.html", "gallery.js", "gallery.css", "tokens.css", "components.css", "motion.js"):
            self.assertNotRegex(text(f), r"(?i)(https?:)?//[a-z0-9.-]+\.[a-z]{2,}/", f"{f}: no outside host")
        for src in re.findall(r'(?:src|href)="([^"#][^"]*)"', page):  # a fragment (#g-main) is this page
            self.assertTrue(os.path.exists(os.path.normpath(os.path.join(DS, src))), f"{src} is a file here")
        js = text("gallery.js")
        self.assertNotRegex(js, r"innerHTML\s*=|insertAdjacentHTML|\beval\(", "text from data goes in as text")
        self.assertNotIn("aria-haspopup", js, "a table row may not carry aria-haspopup (ARIA: not on role row)")
        self.assertNotIn("aria-pressed", page + js, "the theme button names its action; a pressed state on it would contradict the name")

    def test_the_gallery_data_is_sample_data_and_says_so(self):
        """It was a recorded snapshot of this project until the third browser reading (2026-12-22): a hub serves the file with
        no sign-in, so real titles, ids and ledger events may not be in it."""
        data = json.loads(text("gallery-data.json"))
        self.assertRegex(data["recorded"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertEqual(data["project"], "sample-shop")
        self.assertRegex(data["source"], r"^Invented for this page")
        ids = {r.get("id") or r["task"] for k in ("queue", "lanes", "events") for r in data[k]}
        self.assertEqual([i for i in ids if not re.fullmatch(r"T-[12]\d\d", i)], [], "a sample id, not one of the queue's")
        self.assertEqual([t["id"] for t in data["queue"] if t["type"] == "SECURITY"], [])
        self.assertGreater(len(data["queue"]), 5)
        self.assertGreater(len(data["closes_per_day"]), 5)
        self.assertGreater(len(data["events"]), 10)
        js = text("gallery.js")
        self.assertIn("gallery-data.json", js)
        self.assertRegex(js, r"const when = new Date\(data\.recorded\)", "the recorded time is read from the data")
        self.assertRegex(js, r'\$\("recorded"\)\.textContent = `Sample data, invented for this page: [^`]*\$\{when\} UTC', "the page says that its data is a sample")
        page = text("gallery.html")
        counters = re.findall(r'data-fx-component="counter"[^>]*>([^<]*)<', page)
        self.assertEqual(len(counters), 4)
        for shown in counters:  # before the data loads, or when it never does, a counter shows no number it doesn't have
            self.assertNotRegex(shown, r"\d", "a counter starts as a dash, not an invented 0")
        # a bare HH:MM reads as local time: every time on the page carries its zone (the ledger's line and the sheet
        # use utc(), which appends it; hhmm is only ever called inside it)
        self.assertEqual(len(re.findall(r"\.slice\(11, 16\)", js)), 1, "one place cuts HH:MM from a recorded time")
        self.assertIn('const utc = (at) => hhmm(at) + " UTC";', js)
        self.assertEqual(re.findall(r"\bhhmm\((\w+(?:\.\w+)?)\)", js), ["at"], "a bare HH:MM only in utc()")
        self.assertNotIn("hhmm(e.at)", js, "no ledger time without its zone")
        # the queue shows real titles, so the palette and the table read as a queue; a SECURITY task's title is left out
        # by type (the page under plugin/web publishes no open weakness), never a whole list of "title withheld"
        self.assertEqual([t["id"] for t in data["queue"] if "title withheld" in t["title"]], [],
                         "no queue row is a withheld title: the list shows real titles")
        for t in data["queue"]:
            self.assertGreater(len(t["title"]), 12, f"{t['id']}: a title to read, not a stub")


class Quiet(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=WEB, **kw)

    def do_GET(self):
        if getattr(self.server, "no_data", False) and self.path.split("?")[0].endswith("/gallery-data.json"):
            self.send_error(404)  # the snapshot gone: the page must say so and draw nothing in its place
            return
        super().do_GET()

    def end_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


PROBE = """(() => { const g = window.fxGallery || {}; const out = {ready: !!g.ready, errors: (g.errors || []).slice(),
  theme: document.documentElement.getAttribute("data-fx-theme"), reduced: !!(window.fx && fx.reduced()),
  ground: getComputedStyle(document.body).backgroundColor, comps: {}, wide: document.scrollingElement.scrollWidth,
  inner: innerWidth, small: []};
 for (const el of document.querySelectorAll("[data-fx-component]")) { const r = el.getBoundingClientRect();
   const k = el.getAttribute("data-fx-component"); out.comps[k] = Math.max(out.comps[k] || 0, Math.round(r.width * r.height)); }
 const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
 while (walk.nextNode()) { const n = walk.currentNode, p = n.parentElement; if (!n.data.trim() || !p || !p.offsetParent) continue;
   const fs = parseFloat(getComputedStyle(p).fontSize); if (fs < 11) out.small.push(n.data.trim().slice(0, 30) + " " + fs); }
 out.counters = [...document.querySelectorAll("[data-fx-component=counter]")].map(e => [e.textContent.trim(), e.getAttribute("data-fx-to")]);
 return out; })()"""


ORIGIN = ("", "0", "0px", "0%", "0% 0%")  # a light coordinate that sits at the pane's corner: never placed
# the sheet's two rest states, waited for by Gallery.until: open, and closed with the page awake and focus on a row
OPEN = 'document.querySelector("[data-fx-component=sheet]").getAttribute("data-open") === "1"'
CLOSED = """(() => { const s = document.querySelector("[data-fx-component=sheet]"), f = document.activeElement;
  return s.getAttribute("data-open") !== "1" && !document.querySelector("main").inert && !!f && f.hasAttribute("data-id"); })()"""


class Gallery(unittest.TestCase):
    """The gallery in a real Chromium under the strict CSP. No browser fails, unless FOREMAN_CHROME=none opts out (the
    parallel CI suite; CI's own browser job runs this class alone with Chrome)."""

    def setUp(self):
        self.browser = headless_chrome()
        if not self.browser:
            # A silent skip would let the acceptance command pass with no browser check run: skip only on the
            # explicit FOREMAN_CHROME=none opt-out, else fail.
            if os.environ.get("FOREMAN_CHROME") == "none":
                self.skipTest("no headless Chromium; FOREMAN_CHROME=none opts the browser checks out")
            self.fail("no headless Chromium that starts (FOREMAN_CHROME, chrome-headless-shell, chromium, google-chrome "
                      "or Playwright's download); set FOREMAN_CHROME=none to skip the browser checks")
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
        self.srv.daemon_threads = True
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def open(self, size, scheme="dark", reduced=True, until="window.fxGallery && fxGallery.ready", within=30):
        from sampo import shot
        b = shot.shared(self.browser, size, reduced=reduced)
        errs = []
        b.on["Runtime.exceptionThrown"] = lambda p: errs.append("exception: " + json.dumps(p.get("exceptionDetails"))[:400])
        b.on["Runtime.consoleAPICalled"] = lambda p: p.get("type") in ("error", "assert", "warning") and errs.append(
            "console: " + json.dumps(p.get("args"))[:400])
        b.on["Log.entryAdded"] = lambda p: p["entry"].get("level") in ("error", "warning") and errs.append(
            "log: " + p["entry"].get("text", "") + " " + p["entry"].get("url", ""))
        b.call("Runtime.enable", b.sid)
        b.call("Log.enable", b.sid)
        b.call("Emulation.setEmulatedMedia", b.sid, features=[{"name": "prefers-color-scheme", "value": scheme}]
               + ([{"name": "prefers-reduced-motion", "value": "reduce"}] if reduced else []))
        shot.load(b, f"http://127.0.0.1:{self.srv.server_address[1]}/factory/design/gallery.html")
        deadline = time.monotonic() + within
        while not self.js(b, until) and time.monotonic() < deadline:
            self.settle(b, 0.2)
        # from a page at rest: the panes' arrival, the chart's draw and the first raster done, then two frames drawn, so
        # a measure or a roll times what it means to and not the page still coming in (up to `within` more seconds)
        self.js(b, f"""Promise.race([new Promise(r => setTimeout(r, {within * 1000})), Promise.all(document.getAnimations()
          .filter(a => isFinite(a.effect.getComputedTiming().endTime)).map(a => a.finished.catch(() => 0)))])
          .then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))""", wait=True)
        return b, errs

    @staticmethod
    def js(b, expr, wait=False):
        r = b.call("Runtime.evaluate", b.sid, expression=expr, returnByValue=True, awaitPromise=wait)
        return r["result"].get("value")

    @staticmethod
    def settle(b, seconds):
        """Let the page run for `seconds`, the browser's messages still read (a wait on an event that never comes)."""
        b.wait("fx-test.never", seconds)

    def until(self, b, expr, within=10):
        """Let the page run until `expr` holds or `within` seconds pass, then return its value: a state change waited
        for, not a fixed sleep a busy host outlasts (a sheet's close ran past 0.6 s at load 65 on 16 CPUs)."""
        deadline = time.monotonic() + within
        while not (got := self.js(b, expr)) and time.monotonic() < deadline:
            self.settle(b, 0.1)
        return got

    def test_every_component_renders_in_both_themes_at_desktop_and_phone(self):
        want = {"dark": tokens()["theme"]["dark"]["ground"]["$value"], "light": tokens()["theme"]["light"]["ground"]["$value"]}
        for scheme in ("dark", "light"):
            for size in ((1280, 900), (390, 844)):
                where = f"{scheme} at {size[0]}x{size[1]}"
                b, errs = self.open(size, scheme)
                try:
                    got = self.js(b, PROBE)
                    self.js(b, "fxGallery.openAll()")  # the command bar, a toast and a sheet: drawn, then measured
                    self.settle(b, 0.4)
                    opened = self.js(b, PROBE)
                finally:
                    b.close()
                self.assertEqual(errs, [], where)
                self.assertTrue(got["ready"], where)
                self.assertEqual(got["errors"], [], where)
                self.assertEqual(got["theme"], scheme, where)
                r, g, bl = (int(x) for x in re.findall(r"\d+", got["ground"])[:3])
                self.assertEqual(f"#{r:02X}{g:02X}{bl:02X}", want[scheme].upper(), f"{where}: the ground is the token")
                for c in COMPONENTS:
                    self.assertGreater(opened["comps"].get(c, 0), 0, f"{where}: {c} is drawn")
                self.assertLessEqual(got["wide"], got["inner"], f"{where}: no sideways scroll")
                self.assertEqual(got["small"], [], f"{where}: no text under 11px")
                for shown, to in got["counters"]:
                    self.assertEqual(shown.replace(",", ""), to, f"{where}: reduced motion lands the counter at once")

    MOVING = """document.getAnimations().filter(a => a.playState === "running" &&
      (a.effect && a.effect.getKeyframes ? a.effect.getKeyframes() : []).some(k => k.transform && k.transform !== "none")).length"""

    def test_reduced_motion_moves_nothing(self):
        counts = {}
        for reduced in (True, False):  # the second is the control: the same probe sees motion when motion is allowed
            b, errs = self.open((1280, 900), "dark", reduced=reduced)
            try:
                self.assertEqual(self.js(b, "fx.reduced()"), reduced)
                self.js(b, "fxGallery.openAll()")
                counts[reduced] = self.js(b, self.MOVING)
            finally:
                b.close()
            self.assertEqual(errs, [], f"reduced={reduced}")
        self.assertEqual(counts[True], 0, "under reduced motion nothing moves; opacity alone may fade")
        self.assertGreater(counts[False], 0, "the control: with motion allowed the toast and the panes move")

    def test_the_light_follows_focus_and_a_row_opens_its_sheet(self):
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            self.js(b, """(() => { const st = document.startViewTransition.bind(document); window.__vt = 0;
              document.startViewTransition = (cb) => { window.__vt++; return st(cb); }; })()""")
            lit = self.js(b, """(() => { const btn = document.querySelector("[data-fx-component=panel] button");
              btn.focus(); const p = btn.closest("[data-fx-component=panel]");
              return [p.hasAttribute("data-fx-lit"), p.style.getPropertyValue("--fx-lx"), p.style.getPropertyValue("--fx-ly")]; })()""")
            other = self.js(b, """(() => { const btns = [...document.querySelectorAll("[data-fx-component=panel] button")];
              const last = btns[btns.length - 1]; last.focus(); const p = last.closest("[data-fx-component=panel]");
              return [p.style.getPropertyValue("--fx-lx"), p.style.getPropertyValue("--fx-ly")]; })()""")
            row = self.js(b, """(() => { const r = document.querySelector("[data-fx-component=table] tbody tr");
              r.click(); return r.getAttribute("data-id"); })()""")
            self.until(b, f"""{OPEN} && document.querySelector("[data-fx-component=sheet]").contains(document.activeElement)""")
            sheet = self.js(b, """(() => { const s = document.querySelector("[data-fx-component=sheet]");
              return [s.getAttribute("data-open") === "1", s.textContent, document.activeElement && s.contains(document.activeElement), window.__vt]; })()""")
            trapped = self.js(b, """(() => { const was = document.activeElement.getAttribute("data-g");
              document.activeElement.dispatchEvent(new KeyboardEvent("keydown", {key: "Tab", shiftKey: true, bubbles: true, cancelable: true}));
              return [was, document.activeElement.getAttribute("data-g"), document.querySelector("main").inert, document.querySelector(".fx-nav").inert]; })()""")
            self.js(b, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape", bubbles: true}))')
            self.until(b, CLOSED)
            back = self.js(b, """(() => { const s = document.querySelector("[data-fx-component=sheet]");
              return [s.getAttribute("data-open") === "1", document.activeElement && document.activeElement.getAttribute("data-id"),
                      document.querySelector("main").inert]; })()""")
            keyed = []
            for key in ("Enter", " "):  # the row is a button to the keyboard too: Enter and Space open it from focus
                self.js(b, f"""document.activeElement.dispatchEvent(new KeyboardEvent("keydown", {{key: {json.dumps(key)}, bubbles: true}}))""")
                self.until(b, OPEN)
                keyed.append(self.js(b, """(() => { const s = document.querySelector("[data-fx-component=sheet]");
                  return [s.getAttribute("data-open") === "1", document.querySelector("[data-g=sheet-id]").textContent]; })()"""))
                self.js(b, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape", bubbles: true}))')
                self.until(b, CLOSED)
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertTrue(lit[0], "the focused panel is lit")
        self.assertFalse(lit[1] in ORIGIN and lit[2] in ORIGIN, f"the light sits where focus is, not at the corner: {lit}")
        self.assertNotEqual([lit[1], lit[2]], other, "the light moves when focus moves to another panel")
        self.assertTrue(sheet[0], "a row opens its sheet")
        self.assertIn(row, sheet[1], "the sheet holds that row")
        self.assertTrue(sheet[2], "focus moves into the sheet")
        self.assertEqual(sheet[3], 1, "the sheet opens from its row as one view transition (a shared-element move)")
        self.assertEqual(trapped, ["sheet-title", "sheet-close", True, True], "Shift+Tab from the sheet's heading stays inside; the page behind is inert")
        self.assertEqual(back, [False, row, False], "Escape closes it, the page wakes and focus returns to the row")
        self.assertEqual(keyed, [[True, row], [True, row]], "Enter and Space on the focused row open its sheet")

    def test_the_sheet_moves_from_its_row_by_hand_without_view_transitions(self):
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            # a browser without the View Transitions API: share() measures both rects and moves the sheet itself
            got = self.js(b, """(() => { document.startViewTransition = undefined;
              const r = document.querySelector("[data-fx-component=table] tbody tr"); r.click();
              const s = document.querySelector("[data-fx-component=sheet]");
              const moves = s.getAnimations().map(a => a.effect.getKeyframes()[0].transform || "");
              return {moves, open: s.getAttribute("data-open")}; })()""")
            # the move is finite: wait for it to land (a loop that never ends times out here and fails below)
            self.until(b, """!document.querySelector("[data-fx-component=sheet]").getAnimations()
              .some(a => a.playState === "running")""")
            after = self.js(b, """(() => { const s = document.querySelector("[data-fx-component=sheet]");
              return [s.getAttribute("data-open"), s.getAnimations().filter(a => a.playState === "running").length]; })()""")
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertEqual(got["open"], "1", "the change is made at once")
        self.assertEqual(len(got["moves"]), 1, f"one move by hand: {got}")
        self.assertRegex(got["moves"][0], r"translate3d\(-?[\d.]+px, ?-?[\d.]+px, ?0(px)?\) scale\(", "from the row's rect, scaled to it")
        self.assertEqual(after, ["1", 0], "the move lands and the sheet stays open")

    def test_a_second_open_skips_the_first_transition_without_an_error(self):
        """Two opens before the first transition animates (a double click, a fast Escape and Enter): the browser skips
        the first, whose ready promise rejects; the page catches it, the sheet holds the last row and nothing is left
        named for the next transition."""
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            ids = self.js(b, """(() => { const rows = [...document.querySelectorAll("[data-fx-component=table] tbody tr")];
              rows[0].click(); rows[1].click(); return [rows[0].getAttribute("data-id"), rows[1].getAttribute("data-id")]; })()""")
            self.until(b, OPEN)
            # Wait through slow frames until the second transition has released its shared name.
            self.until(b, """![...document.querySelectorAll("*")].some(n => n.style && n.style.viewTransitionName)""")
            self.settle(b, 0.1)  # let an unhandled rejection reach the browser's event stream
            got = self.js(b, """(() => [document.querySelector("[data-g=sheet-id]").textContent,
              [...document.querySelectorAll("*")].filter(n => n.style && n.style.viewTransitionName).length])()""")
        finally:
            b.close()
        self.assertEqual(errs, [], "no uncaught rejection from the skipped transition")
        self.assertEqual(got, [ids[1], 0], "the sheet holds the second row; no element keeps a transition name")

    def test_a_throw_in_a_shared_moves_change_reaches_its_caller(self):
        """A skip is quiet (above); a real error in the swap is not: share() rejects with it on the View Transitions
        path as on the hand path, and leaves no element named."""
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            got = {}
            for path in ("api", "hand"):
                got[path] = self.js(b, f"""(() => {{ if ({json.dumps(path)} === "hand") document.startViewTransition = undefined;
                  const a = document.createElement("div"), z = document.createElement("div");
                  for (const n of [a, z]) {{ n.style.cssText = "width:40px;height:40px"; document.body.append(n); }}
                  return fx.share(a, z, () => {{ throw new Error("swap failed"); }}).then(() => "resolved", (e) => e.message)
                    .then((m) => [m, [a, z].filter((n) => n.style.viewTransitionName).length]); }})()""", wait=True)
        finally:
            b.close()
        self.assertEqual(got, {"api": ["swap failed", 0], "hand": ["swap failed", 0]})

    def test_rows_stream_in_one_a_frame_and_a_hidden_tab_keeps_only_the_newest(self):
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            got = self.js(b, """new Promise(res => { const ul = document.createElement("ul"); document.querySelector("#g-events").append(ul);
              const rows = [...Array(5)].map((_, i) => { const li = document.createElement("li"); li.textContent = "r" + i; return li; });
              const moved = [];
              Promise.all(rows.map((r, i) => fx.stream(ul, r, 3).then(() => { if (r.isConnected) moved.push(r.getAnimations().some(a =>
                (a.effect.getKeyframes()[0].transform || "").startsWith("translate3d"))); })))
                .then(() => res({rows: [...ul.children].map(c => c.textContent), moved, washed: ul.firstChild.classList.contains("fx-new")})); })""", wait=True)
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertEqual(got["rows"], ["r4", "r3", "r2"], "newest on top; five streamed into a three-row list keep the last three")
        self.assertEqual(got["moved"], [True, True, True], "each row that arrives slides in on a transform")
        self.assertTrue(got["washed"], "the newest row carries the gold wash")

    AXIS = """(() => { const labs = [...document.querySelectorAll("[data-g=chart-axis] span")].map(l => l.getBoundingClientRect());
      return {n: labs.length, last: document.querySelector("[data-g=chart-axis] span:last-child").textContent,
              overlap: labs.some((r, i) => i && r.left < labs[i - 1].right)}; })()"""

    def test_the_parts_say_when_data_is_short_or_missing(self):
        b, errs = self.open((1280, 900), "dark", reduced=True)
        try:
            got = self.js(b, """(() => { const g = fxGallery, d = JSON.parse(JSON.stringify(g.data)), out = {};
              const text = (k) => document.querySelector(`[data-g=${k}]`).textContent;
              g.fill(Object.assign({}, d, {closes_per_day: []})); out.none = text("chart-text");
              g.fill(Object.assign({}, d, {closes_per_day: [d.closes_per_day[0]]})); out.one = text("chart-text");
              const many = [...Array(60)].map((_, i) => [new Date(Date.UTC(2026, 9, 1 + i)).toISOString().slice(0, 10), i % 7]);
              const bad = Object.assign({}, d); delete bad.events; bad.counters = {queued: 1, closed_today: 1, closed_10d: 1, lanes_run: 1};
              try { g.fill(bad); out.bad = "drawn"; } catch (e) { out.bad = e.message; }
              const row = Object.assign({}, d, {counters: bad.counters, queue: [Object.assign({}, d.queue[0], {steps: undefined})]});
              try { g.fill(row); out.badRow = "drawn"; } catch (e) { out.badRow = e.message; }
              out.after = text("queued");
              g.fill(Object.assign({}, d, {closes_per_day: many}));
              return out; })()""")
            wide = self.js(b, self.AXIS)
            # the same sixty days after the window narrows to a phone's: the labels are thinned again, not left to overlap
            b.call("Emulation.setDeviceMetricsOverride", b.sid, width=390, height=844, deviceScaleFactor=1, mobile=False)
            self.settle(b, 0.5)
            narrow = self.js(b, self.AXIS)
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertEqual(got["none"], "No closes in the recorded ledger tail.", "no days: the chart says so")
        self.assertIn("Only one day recorded", got["one"], "one day: said, not drawn as a line")
        for axis in (wide, narrow):
            self.assertEqual(axis["last"], "29", f"the newest day is always named (Nov 29): {axis}")
            self.assertFalse(axis["overlap"], f"sixty days: the labels thin out, never overlap: {axis}")
        self.assertLess(narrow["n"], wide["n"], f"a narrower plot names fewer days: {wide} then {narrow}")
        self.assertEqual(got["bad"], "the snapshot has no events (array)", "a snapshot missing a part is refused before drawing")
        self.assertEqual(got["badRow"], "the snapshot's queue[0] has no steps (array)", "so is one whose row lacks a field")
        self.assertNotEqual(got["after"], "1", "and nothing of either was drawn")

    def test_the_toasts_and_errors_are_capped(self):  # T-11327: a loop of toasts or errors cannot grow the page
        b, errs = self.open((1280, 900), "dark", reduced=True)
        try:
            got = self.js(b, """(() => {
              for (let i = 0; i < 10; i++) fx.toast(`note ${i}`, "live");
              const toasts = document.querySelectorAll("[data-fx-region=toasts] [data-fx-component=toast]").length;
              for (let i = 0; i < 30; i++) window.dispatchEvent(new ErrorEvent("error", {message: `boom ${i}`}));
              const e = fxGallery.errors;
              return {toasts, errors: e.length, last: e[e.length - 1]};
            })()""")
        finally:
            b.close()
        self.assertEqual(got["toasts"], 4, "ten toasts leave the newest four on screen")
        self.assertEqual(got["errors"], 20, "thirty errors leave the last twenty")
        self.assertEqual(got["last"], "boom 29", "the newest error is kept")

    def test_a_missing_snapshot_draws_nothing_in_its_place(self):
        self.srv.no_data = True
        b, errs = self.open((1280, 900), "dark", reduced=True, until="window.fxGallery && fxGallery.errors.length > 0")
        try:
            # the parts that act on the data, used with none: they do nothing rather than throw
            self.js(b, """(() => { for (const k of ["toast", "sheet", "demo"]) document.querySelector(`[data-g=${k}]`).click();
              fxGallery.openAll(); })()""")
            self.settle(b, 0.3)
            got = self.js(b, """(() => ({lede: document.querySelector("[data-g=recorded]").textContent, ready: fxGallery.ready,
              errors: fxGallery.errors.slice(), toasts: document.querySelectorAll("[data-fx-component=toast]").length,
              counters: [...document.querySelectorAll("[data-fx-component=counter]")].map(c => c.textContent.trim())}))()""")
        finally:
            b.close()
        self.assertTrue(all("404" in e for e in errs), f"only the missing file is reported: {errs}")
        self.assertEqual(len(got["errors"]), 1, f"the failed load and nothing else: {got['errors']}")
        self.assertEqual(got["toasts"], 0, "no toast about data there is none of")
        self.assertFalse(got["ready"])
        self.assertIn("did not load", got["lede"])
        self.assertEqual(got["counters"], ["—"] * 4, "the counters keep their dash: no invented zero")

    def test_the_command_bar_opens_on_ctrl_k_filters_and_closes(self):
        b, errs = self.open((1280, 900), "light", reduced=True)
        try:
            self.js(b, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "k", ctrlKey: true, bubbles: true}))')
            self.settle(b, 0.3)
            first = self.js(b, """(() => { const c = document.querySelector("[data-fx-component=cmd]");
              const i = c.querySelector("input"); return [c.getAttribute("data-open"), document.activeElement === i,
              c.querySelectorAll("[role=option]").length]; })()""")
            tab = self.js(b, """(() => { const i = document.querySelector("[data-fx-component=cmd] input");
              const ev = new KeyboardEvent("keydown", {key: "Tab", bubbles: true, cancelable: true}); i.dispatchEvent(ev);
              return [ev.defaultPrevented, document.activeElement === i, document.querySelector("main").inert]; })()""")
            after = self.js(b, """(() => { const c = document.querySelector("[data-fx-component=cmd]"); const i = c.querySelector("input");
              i.value = fxGallery.data.queue[0].id; i.dispatchEvent(new Event("input", {bubbles: true}));
              return [...c.querySelectorAll("[role=option]")].filter(o => !o.hidden).length; })()""")
            self.js(b, 'document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape", bubbles: true}))')
            closed = self.js(b, 'document.querySelector("[data-fx-component=cmd]").getAttribute("data-open")')
            toast = self.js(b, """(() => { const t = document.querySelector("[data-fx-region=toasts]");
              return [t.getAttribute("aria-live"), t.getAttribute("role")]; })()""")
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertEqual(first[0], "1")
        self.assertTrue(first[1], "the field takes focus")
        self.assertEqual(tab, [True, True, True], "Tab stays in the field (arrows move through options); the page behind is inert")
        self.assertGreater(first[2], 5)
        self.assertGreaterEqual(after, 1)
        self.assertLess(after, first[2], "typing filters")
        self.assertNotEqual(closed, "1", "Escape closes it")
        self.assertEqual(toast, ["polite", "status"], "toasts are announced")

    # The frame budget (DESIGN.md Frame budget), measured in headless Chromium emulating a phone (390x844, DPR 3, mobile,
    # touch), not on a device: 60 fps is a median frame interval within 17 ms (one 60 Hz frame, 16.7, plus clock jitter)
    # with 95 in 100 frames within 20 ms. At 4x CPU slowdown (a mid-range phone's main thread) the median must hold and
    # frames keep coming; its p95 and long frames are printed, not gated: a probe of its long animation frames found no
    # main-thread work in them (blockingDuration 0), only waits on software raster under the host's load (T-11214).
    # Each measure is the best of up to three runs: another session's burst on a shared host is not the page's cost,
    # while a page that cannot hold 60 fps fails all three.
    PHONE = {"med": 17.0, "p95": 20.0}
    LOAD_PER_CORE = 0.5  # above this the host is busy and the budget is not measured: skip with the load said (T-11214)
    PHONE_4X = {"med": 17.5}

    @staticmethod
    def host_load():
        """The higher of the 1- and 5-minute load averages (a host busy for minutes is busy though its last minute
        dipped; doctor reads it the same way), or None where the platform has none (os.getloadavg, not /proc: macOS
        too)."""
        try:
            return max(os.getloadavg()[:2])
        except (OSError, AttributeError):
            return None

    @classmethod
    def skip_on_a_busy_host(cls):
        """The frame budget is measured on a quiet machine only (T-11214): when the 1- or 5-minute load per core is over
        LOAD_PER_CORE the run skips and says so, so a busy host does not fail every land. A quiet host, or one with
        no load average, still measures and fails a missed budget."""
        load, cores = cls.host_load(), os.cpu_count() or 1
        if load is not None and load / cores > cls.LOAD_PER_CORE:
            said = (f"not measured: load {load:.1f} on {cores} cores ({load / cores:.2f} per core) is over "
                    f"{cls.LOAD_PER_CORE}: the frame budget measures a quiet machine (T-11214, T-12432)")
            if os.environ.get("FOREMAN_REQUIRE_FRAME_BUDGET") == "1":  # a gate on an idle node: unmeasured is a miss
                raise AssertionError(said)
            raise unittest.SkipTest(said)

    @staticmethod
    def over(m, budget, frames):
        """What a meter reading misses of a budget: [] when it holds."""
        return ([f"{m['frames']} frames, under {frames}"] if m["frames"] <= frames else []) + [
            f"{k} {m[k]} ms over {v} ms" for k, v in budget.items() if m[k] > v]

    def phone_run(self):
        b, errs = self.open((390, 844), "dark", reduced=False)
        try:
            # a phone, not a resized desktop: mobile metrics and touch emulation on top of the 390 px width
            b.call("Emulation.setDeviceMetricsOverride", b.sid, width=390, height=844, deviceScaleFactor=3, mobile=True)
            b.call("Emulation.setTouchEmulationEnabled", b.sid, enabled=True)
            idle = self.js(b, "fxGallery.demo().then(() => fx.meter(1500))", wait=True)
            during = self.js(b, "Promise.all([fxGallery.demo(), fx.meter(1500)]).then(r => r[1])", wait=True)
            b.call("Emulation.setCPUThrottlingRate", b.sid, rate=4)
            try:
                slow = self.js(b, "Promise.all([fxGallery.demo(), fx.meter(1500)]).then(r => r[1])", wait=True)
            finally:
                b.call("Emulation.setCPUThrottlingRate", b.sid, rate=1)
        finally:
            b.close()
        self.assertEqual(errs, [])
        return idle, during, slow

    def test_the_frame_budget_at_phone_width(self):
        self.skip_on_a_busy_host()
        runs = []
        for _ in range(3):
            idle, during, slow = self.phone_run()
            missed = self.over(during, self.PHONE, 60) + [f"4x: {x}" for x in self.over(slow, self.PHONE_4X, 40)]
            runs.append(missed)
            load = self.host_load()
            sys.stderr.write(f"\nT-11207 frame budget at 390x844 (load {load}) while the demo runs: {during}; at 4x CPU "
                             f"slowdown: {slow}; idle after: {idle}{'; missed: ' + ', '.join(missed) if missed else ''}\n")
            if not missed:
                break
        self.assertEqual(runs[-1], [], f"60 fps at phone width in none of three runs: {runs}")

    def test_the_light_follows_the_pointer_inside_the_frame_budget(self):  # it repaints a gradient: measured, not assumed
        self.skip_on_a_busy_host()
        runs = []
        for _ in range(3):  # the best of three, as the phone budget
            lit, at0, got = self.pointer_run()
            missed = self.over(got, self.PHONE, 30)
            runs.append(missed)
            sys.stderr.write(f"\nT-11207 the light following the pointer across the queue pane at 1280x900: {got}"
                             f"{'; missed: ' + ', '.join(missed) if missed else ''}\n")
            if not missed:
                break
        self.assertTrue(lit, "the pane under the pointer is lit")
        self.assertNotIn(got["at"], ORIGIN, "the light sits at a pointer position, not the corner")
        self.assertNotEqual(at0, got["at"], "the light moved with the pointer")
        self.assertEqual(runs[-1], [], f"the light's repaint keeps 60 fps in none of three runs: {runs}")

    # The frame budget that load does not move (T-12432, T-11214): the two tests above measure frame intervals, which a busy
    # host stretches with raster waits, so they skip there and the budget went unmeasured on a host at load 30 to 50. The main
    # thread's own CPU time (Performance.getMetrics ThreadTime, the thread's CPU seconds, not the wall clock) is what the page
    # controls and what a scheduler's waits do not add to. A phone's main thread is about 4x slower: the demo's CPU seconds per
    # wall second at 1x must leave room for that, so at most 4 x CPU_SHARE of the thread (0.5) is used at 4x.
    CPU_SHARE = 0.125

    def cpu_run(self):
        b, errs = self.open((390, 844), "dark", reduced=False)
        try:
            b.call("Emulation.setDeviceMetricsOverride", b.sid, width=390, height=844, deviceScaleFactor=3, mobile=True)
            b.call("Emulation.setTouchEmulationEnabled", b.sid, enabled=True)
            b.call("Performance.enable", b.sid)
            metrics = lambda: {m["name"]: m["value"] for m in b.call("Performance.getMetrics", b.sid)["metrics"]}
            self.js(b, "fxGallery.demo().then(() => fx.meter(1500))", wait=True)  # warm: the first run compiles and rasters
            before = metrics()
            meter = self.js(b, "Promise.all([fxGallery.demo(), fx.meter(1500)]).then(r => r[1])", wait=True)
            after = metrics()
        finally:
            b.close()
        self.assertEqual(errs, [])
        wall = after["Timestamp"] - before["Timestamp"]
        return round((after["ThreadTime"] - before["ThreadTime"]) / wall, 4), round(wall, 2), meter

    def test_the_frame_budget_main_thread_cost_of_the_demo_holds_at_any_host_load(self):
        runs = []
        for _ in range(3):  # the best of three: a burst on a shared host (cache, clock) is not the page's cost
            share, wall, meter = self.cpu_run()
            runs.append(share)
            sys.stderr.write(f"\nT-12432 main-thread CPU at 390x844 while the demo runs (load {self.host_load()}): {share} of a "
                             f"thread over {wall} s, budget {self.CPU_SHARE}; frame intervals {meter}\n")
            if share <= self.CPU_SHARE:
                break
        self.assertLessEqual(runs[-1], self.CPU_SHARE, f"the demo's main-thread CPU share in none of three runs: {runs}")

    def test_the_frame_budget_cpu_measure_reads_thread_time_not_the_wall_clock(self):
        b, errs = self.open((390, 844), "dark", reduced=False)
        try:
            b.call("Performance.enable", b.sid)
            names = {m["name"] for m in b.call("Performance.getMetrics", b.sid)["metrics"]}
        finally:
            b.close()
        self.assertLessEqual({"ThreadTime", "Timestamp"}, names, "this Chromium reports the thread's CPU seconds")

    def pointer_run(self):
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            # one pointer move per frame across the widest pane, from inside the page (CDP input stalls the frame loop)
            got = self.js(b, """(() => { const p = document.querySelector("#g-queue"); p.scrollIntoView({block: "center"});
              const row = p.querySelector("tbody tr"), r = p.getBoundingClientRect(); let i = 0, stop = false;
              const at0 = p.style.getPropertyValue("--fx-lx");
              const move = () => { if (stop) return; const x = r.left + 20 + (r.width - 40) * ((i % 60) / 59);
                row.dispatchEvent(new PointerEvent("pointermove", {clientX: x, clientY: r.top + r.height / 2, bubbles: true, pointerType: "mouse"}));
                i++; requestAnimationFrame(move); };
              requestAnimationFrame(move);
              return fx.meter(1200).then(m => { stop = true; m.lit = p.hasAttribute("data-fx-lit"); m.moves = i;
                m.at = p.style.getPropertyValue("--fx-lx"); m.at0 = at0; return m; }); })()""", wait=True)
            lit = got.pop("lit")
            at0 = got.pop("at0")
        finally:
            b.close()
        self.assertEqual(errs, [])
        return lit, at0, got

    def test_counters_roll_from_their_start_when_motion_is_allowed(self):
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            # Sample the real roll on a controlled frame clock. A busy runner may deliver only
            # two paint callbacks in the entire 500 ms roll. A separate test awaits live frames.
            seen = self.js(b, """(() => {
              const el = document.querySelector("[data-fx-component=counter]");
              const request = window.requestAnimationFrame, cancel = window.cancelAnimationFrame;
              let now = performance.now(), frame = null;
              const vals = [];
              try {
                window.requestAnimationFrame = cb => { frame = cb; return -1; };
                window.cancelAnimationFrame = id => { if (id === -1) frame = null; else cancel.call(window, id); };
                performance.now = () => now;
                fx.counter(el, 0); fx.counter(el, 9000);
                for (let i = 0; frame && i < 100; i++) {
                  const tick = frame;
                  frame = null;
                  tick(now += 16);
                  vals.push(el.textContent.trim());
                }
                return vals;
              } finally {
                delete performance.now;
                window.requestAnimationFrame = request;
                window.cancelAnimationFrame = cancel;
              }
            })()""")
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertEqual(seen[-1], "9,000", f"the counter lands on its value and stays there: {seen[-5:]}")
        self.assertGreaterEqual(len(set(seen)), 4, f"the numeral rolls through values in between: {sorted(set(seen))[:8]}")
        self.assertLessEqual(max(int(v.replace(",", "")) for v in seen), 9000, "the spring moves the roll, never past the count")

    def test_a_superseded_counter_roll_still_settles_its_promise(self):
        """A roll cancelled by a newer one on the same numeral resolves its promise: an awaiter (the ?open=all overlay
        waits on its rolls) never hangs on a roll that was replaced."""
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            settled = self.js(b, """new Promise(res => { const el = document.querySelector("[data-fx-component=counter]");
              const first = fx.counter(el, 9000); fx.counter(el, 12000);
              Promise.race([first.then(() => "settled"), new Promise(r => setTimeout(() => r("hung"), 3000))]).then(res); })""",
                              wait=True)
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertEqual(settled, "settled", "the superseded roll's promise settles when a newer roll replaces it")

    def test_a_toast_holds_while_the_pointer_is_over_it_and_leaves_after_the_last_hold(self):
        b, errs = self.open((1280, 900), "dark", reduced=False)
        try:
            self.js(b, """(() => { const t = fx.toast("held", "ok"); window.__toast = t;
              t.dispatchEvent(new PointerEvent("pointerenter")); return true; })()""")
            self.settle(b, 6.5)  # past the 5 s life: a held toast stays
            held = self.js(b, "document.body.contains(window.__toast)")
            self.js(b, 'window.__toast.dispatchEvent(new PointerEvent("pointerleave")); true')
            gone = self.until(b, "!document.body.contains(window.__toast)", within=12)
        finally:
            b.close()
        self.assertEqual(errs, [])
        self.assertTrue(held, "a toast under the pointer is not removed at its 5 s life")
        self.assertTrue(gone, "a toast leaves once the last hold lets go")


if __name__ == "__main__":
    unittest.main()
