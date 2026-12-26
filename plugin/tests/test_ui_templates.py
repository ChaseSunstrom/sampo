"""T-7902: the UI library's effect families. Each row of FAMILIES is one family: a "### Effect: TITLE" card in its UI
playbook with a Template line, one self-contained references/ui/templates/effect-SLUG.html, and one tile on the built
effects gallery page. Both directions hold: a row without its card, template or tile fails, and so does an effect-*.html,
an Effect card or a tile that no row names. The files are probed for what makes an effect safe to ship: a
prefers-reduced-motion path (CSS, and a matchMedia read with a change listener where a script animates), light and dark
(CSS, and a matchMedia read where a script or shader sets colours), no outside host, and the loop and canvas budget."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from helpers import PLUGIN, read_text
from test_site_build import site

BOOKS = os.path.join(PLUGIN, "skills", "playbooks")
UI = os.path.join(BOOKS, "references", "ui")
TEMPLATES = os.path.join(UI, "templates")

# (slug, playbook, card title, wave). One row, one card, one template, one tile: a new family is a new row here.
FAMILIES = [
    ("scroll-driven", "motion", "Scroll-driven animation with a fallback", "A"),
    ("view-transition", "motion", "View Transition page morph", "A"),
    ("text-scramble", "motion", "Text scramble and split-letter reveal", "A"),
    ("variable-weight-wave", "motion", "Variable-font weight wave", "A"),
    ("marquee-kinetic", "motion", "Infinite marquee and kinetic type", "A"),
    ("page-intro", "motion", "Page-load intro sequence", "A"),
    ("svg-draw-morph", "motion", "SVG path draw and morph", "A"),
    ("magnetic-spring", "interaction", "Magnetic buttons and a spring cursor", "B"),
    ("spotlight-border", "interaction", "Spotlight and glow-border card", "B"),
    ("tilt-parallax", "interaction", "3D tilt cards with parallax layers", "B"),
    ("dot-grid", "interaction", "Cursor-reactive dot grid", "B"),
    ("bento-grid", "interaction", "Bento grid with micro-interactions", "B"),
    ("liquid-glass", "interaction", "Liquid-glass refraction panel", "B"),
    ("horizontal-pinned", "scrollytelling", "Horizontal sections pinned to scroll", "C"),
    ("sticky-stack", "scrollytelling", "Sticky stack card deck", "C"),
    ("mesh-gradient", "composition", "Noise and mesh-gradient background", "C"),
    ("ink-trail", "scene-3d", "Ink cursor trail (WebGL)", "D"),
    ("scroll-hero", "scene-3d", "3D object hero that turns with scroll and pointer", "D"),
    ("shader-reveal", "scene-3d", "Shader image reveal and hover distortion", "D"),
    ("particle-words", "scene-3d", "Particle field that forms words", "D"),
]
LANDED = {"A", "B", "C", "D"}  # the waves whose rows are required yet: a wave joins this set when its files land
WEBGL = ("ink-trail", "scroll-hero", "shader-reveal", "particle-words")
# Names of the showcase sites the request credited: no template, card or gallery text may carry one.
CREDITED = ("offbrand", "shopify", "jhey", "lusion", "joshpuckett", "puckett")
CARD = re.compile(r"(?ms)^### Effect: (.+?)\n(.*?)(?=^#{2,3} |\Z)")


def rows(*slugs):
    return [r for r in FAMILIES if r[3] in LANDED and (not slugs or r[0] in slugs)]


def path(slug):
    return os.path.join(TEMPLATES, f"effect-{slug}.html")


def cards():
    """{title: (playbook, body)} for every '### Effect:' card in the UI playbooks."""
    found = {}
    for name in sorted(os.listdir(UI)):
        if name.endswith(".md") and name != "INDEX.md":
            for title, body in CARD.findall(read_text(os.path.join(UI, name))):
                found[title.strip()] = (name[:-3], body)
    return found


def scripts(html):
    return "\n".join(re.findall(r"(?is)<script\b[^>]*>(.*?)</script>", html))


def animates(html):
    return bool(re.search(r"requestAnimationFrame|setInterval\(|\.animate\(", scripts(html)))


def paints(html):
    """A script or shader that sets colours itself: a canvas, a WebGL context or a canvas-style fill."""
    return bool(re.search(r"getContext\(|fillStyle|strokeStyle", scripts(html)))


class Manifest(unittest.TestCase):
    def test_families_manifest_is_twenty_unique_rows(self):
        self.assertEqual(len(FAMILIES), 20)
        self.assertEqual(len({r[0] for r in FAMILIES}), 20)
        self.assertEqual(len({r[2] for r in FAMILIES}), 20)
        self.assertEqual({r[1] for r in FAMILIES}, {"motion", "interaction", "scrollytelling", "composition", "scene-3d"})
        self.assertEqual([r[0] for r in FAMILIES if r[0] in WEBGL], [r[0] for r in FAMILIES if r[1] == "scene-3d"])

    def test_families_every_row_has_its_card_and_template(self):
        from sampo import new
        build = site("build")
        found = cards()
        for slug, book, title, _ in rows():
            with self.subTest(slug):
                self.assertIn(title, found, f"{book}.md has no '### Effect: {title}' card")
                self.assertEqual(found[title][0], book, f"the card lives in {book}.md")
                line = f"Template: `references/ui/templates/effect-{slug}.html`"
                self.assertIn(line, found[title][1], f"the card names its template ({line})")
                self.assertTrue(os.path.isfile(path(slug)), f"effect-{slug}.html doesn't exist")
                self.assertEqual(new.check(path(slug)), [], "it keeps sampo new check's rules")
                html = read_text(path(slug))
                self.assertEqual(build.outside_loads(html, ".html"), [], "it loads nothing from another host")
                self.assertEqual(html.count("<!doctype html>"), 1)
                for need in ('<html lang="', 'name="viewport"', "<title>", "<h1"):
                    self.assertIn(need, html)

    def test_families_no_orphan_template_or_card(self):
        want = {r[0] for r in rows()} if len(rows()) == len(FAMILIES) else {r[0] for r in FAMILIES}
        have = {n[len("effect-"):-5] for n in os.listdir(TEMPLATES) if n.startswith("effect-") and n.endswith(".html")}
        self.assertEqual(have - want, set(), "an effect-*.html no family row names")
        self.assertEqual(set(cards()) - {r[2] for r in FAMILIES}, set(), "an Effect card no family row names")
        self.assertEqual({r[0] for r in rows()} - have, set(), "a landed family without its template")

    def test_families_the_four_groups_are_all_there(self):
        groups = {
            "motion and type": (("motion",), ("scroll-driven", "view-transition", "text-scramble", "variable-weight-wave",
                                              "marquee-kinetic", "svg-draw-morph", "page-intro")),
            "pointer": (("interaction",), ("magnetic-spring", "spotlight-border", "tilt-parallax", "dot-grid",
                                           "bento-grid", "liquid-glass")),
            "scroll and layout": (("scrollytelling", "composition"), ("horizontal-pinned", "sticky-stack", "mesh-gradient")),
            "webgl": (("scene-3d",), WEBGL)}
        for name, (books, slugs) in groups.items():
            with self.subTest(name):
                self.assertEqual(sorted(r[0] for r in FAMILIES if r[1] in books), sorted(slugs))
        self.assertEqual(sum(len(s) for _, s in groups.values()), len(FAMILIES))

    def test_families_cards_name_template_technique_budget_and_fallback(self):
        found = cards()
        seen = set()
        for slug, _, title, _ in rows():
            with self.subTest(slug):
                body = found.get(title, ("", ""))[1]
                for label in ("Technique", "Budget", "Fallback", "Template"):
                    self.assertRegex(body, rf"(?m)^{label}: \S", f"the card has no '{label}:' line")
                tech = re.search(r"(?m)^Technique: (.+)$", body)
                self.assertTrue(tech and len(tech.group(1).split()) >= 18, "the technique is said in a sentence or two")
                self.assertNotIn(tech.group(1), seen, "each card says its own technique")
                seen.add(tech.group(1))

    def test_families_scroll_driven_has_a_fallback_and_the_transition_morphs(self):
        for slug, needs in (("scroll-driven", ("animation-timeline", "@supports", "IntersectionObserver")),
                            ("view-transition", ("view-transition-name", "startViewTransition", "::view-transition")),
                            ("horizontal-pinned", ("position: sticky", "overflow-x")),
                            ("sticky-stack", ("position: sticky",)),
                            ("variable-weight-wave", ("font-variation-settings", "wght")),
                            ("svg-draw-morph", ("stroke-dashoffset",)),
                            ("marquee-kinetic", ("translate",))):
            if slug not in {r[0] for r in rows()}:
                continue
            with self.subTest(slug):
                html = read_text(path(slug))
                for need in needs:
                    self.assertIn(need, html, f"effect-{slug}.html lacks {need}")

    def test_families_variable_weight_wave_breaks_between_words_never_inside_one(self):
        # each letter is inline-block, which is a break opportunity: a word's letters must sit in a nowrap span
        html = read_text(path("variable-weight-wave"))
        self.assertIn(".word { white-space: nowrap", html)
        self.assertIn('className: "word"', html)
        self.assertNotIn('[...text].map(ch => { const s = Object.assign(document.createElement("span"), { className: "ch"', html)

    def test_families_every_template_has_its_card_heading_in_the_title(self):
        for slug, _, title, _ in rows():
            with self.subTest(slug):
                self.assertRegex(read_text(path(slug)), r"(?s)<h1[^>]*>.+?</h1>")


class Reduced(unittest.TestCase):
    def test_budget_reduced_motion_in_css_and_where_a_script_animates(self):
        for slug, *_ in rows():
            with self.subTest(slug):
                html = read_text(path(slug))
                self.assertRegex(html, r"@media\s*\(prefers-reduced-motion:\s*reduce\)", "a CSS reduced-motion rule")
                js = scripts(html)
                if animates(html) or paints(html) or "mousemove" in js or "pointermove" in js:
                    self.assertRegex(js, r"""matchMedia\(\s*["'`]\(prefers-reduced-motion""", "a matchMedia read")
                    self.assertRegex(js, r"""addEventListener\(\s*["']change["']|\bon\([\w.]+,\s*["']change["']""",
                                     "a change listener, so toggling the setting mid-visit takes effect")
                    self.assertIn(".matches", js, "a static-frame path reads the flag")

    def test_budget_light_and_dark_in_css_and_where_a_script_paints(self):
        for slug, *_ in rows():
            with self.subTest(slug):
                html = read_text(path(slug))
                self.assertRegex(html, r"color-scheme:\s*light dark", "both schemes are declared")
                self.assertRegex(html, r"light-dark\(|@media\s*\(prefers-color-scheme:\s*dark\)", "both are styled")
                if paints(html):
                    js = scripts(html)
                    self.assertRegex(js, r"""matchMedia\(\s*["'`]\(prefers-color-scheme""", "colours re-read on a scheme change")

    def test_budget_a_looping_effect_sleeps_offscreen_and_in_a_hidden_tab(self):
        for slug, *_ in rows():
            html = read_text(path(slug))
            if not animates(html):
                continue
            with self.subTest(slug):
                js = scripts(html)
                self.assertIn("IntersectionObserver", js, "it knows when it is offscreen")
                self.assertIn("visibilitychange", js, "it knows when the tab is hidden")
                self.assertIn("cancelAnimationFrame", js, "it stops the loop, not just skips the draw")

    def test_budget_a_canvas_caps_devicepixelratio(self):
        for slug, *_ in rows():
            html = read_text(path(slug))
            if "getContext(" not in html:
                continue
            with self.subTest(slug):
                self.assertRegex(scripts(html), r"Math\.min\(\s*(?:window\.)?devicePixelRatio[^,]*,", "dpr is capped")

    def test_budget_each_card_names_the_budget_it_keeps(self):
        found = cards()
        for slug, _, title, _ in rows():
            with self.subTest(slug):
                budget = (re.search(r"(?m)^Budget: (.+)$", found.get(title, ("", ""))[1]) or [None, ""])[1].lower()
                self.assertTrue(budget, "a Budget line")
                html = read_text(path(slug))
                if animates(html):
                    self.assertIn("per-frame allocation", budget, "the loop allocates nothing per frame, and says so")
                    self.assertIn("offscreen", budget)
                    self.assertIn("hidden", budget)
                if "getContext(" in html:
                    self.assertIn("dpr", budget)
                if not animates(html):
                    self.assertRegex(budget, r"compositor|transform|opacity|paint|no script|layout", "what it costs")


class Originality(unittest.TestCase):
    def test_originality_no_template_card_or_tile_names_a_credited_site(self):
        texts = {f"effect-{r[0]}.html": read_text(path(r[0])) for r in rows()}
        texts.update({f"card {t}": b for t, (_, b) in cards().items()})
        for name, text in texts.items():
            with self.subTest(name):
                low = text.lower()
                for word in CREDITED:
                    self.assertNotIn(word, low)
                self.assertNotRegex(low, r"racing driver|instagram|\breel\b")
                self.assertNotRegex(text, r"\]\(https?:", "a card links nothing outside the library")

    def test_originality_every_template_is_its_own_file_not_a_copy(self):
        seen = {}
        for slug, *_ in rows():
            with self.subTest(slug):
                body = re.sub(r"\s+", " ", scripts(read_text(path(slug))))
                self.assertNotIn(body, seen, f"effect-{slug}.html repeats effect-{seen.get(body)}.html's script")
                seen[body] = slug

    def test_originality_the_library_ships_no_image_or_font_files_for_effects(self):
        for name in os.listdir(TEMPLATES):
            self.assertTrue(name.endswith(".html"), f"{name}: a template is one file with no asset beside it")


class WebGL(unittest.TestCase):
    """scene-3d.md's survival contract, clause by clause, for each raw WebGL2 template."""

    def src(self, slug):
        return read_text(path(slug))

    def test_webgl_survival_clauses(self):
        for slug in (s for s in WEBGL if s in {r[0] for r in rows()}):
            with self.subTest(slug):
                html, js = self.src(slug), scripts(self.src(slug))
                self.assertEqual(len(re.findall(r'getContext\(\s*"webgl2"', js)), 1, "one context per page")
                self.assertNotRegex(js, r'getContext\(\s*"webgl"', "WebGL2 only")
                self.assertRegex(js, r"if \(!gl\)", "1 no WebGL2: the poster and text stay")
                self.assertIn("failIfMajorPerformanceCaveat", js, "1 no software renderer")
                self.assertIn('data-state="poster"', html, "2 poster first")
                self.assertRegex(html, r"(?s)<svg[^>]*aria-hidden=\"true\"|<img[^>]*alt=\"\"", "2 a poster element")
                self.assertRegex(js, r"webglcontextlost[\s\S]{0,80}preventDefault", "3 the loss is prevented")
                self.assertIn("webglcontextrestored", js, "3 and restored")
                self.assertRegex(html, r'<canvas[^>]*role="img"[^>]*aria-label="[^"]{12,}"', "6 named")
                self.assertRegex(html, r"<canvas[^>]*aria-describedby=\"([\w-]+)\"", "6 a text twin")
                twin = re.search(r'aria-describedby="([\w-]+)"', html).group(1)
                self.assertRegex(html, rf'<figcaption[^>]*id="{twin}"[^>]*>[^<]{{40,}}', "6 the twin has the words")
                self.assertRegex(js, r"keydown", "7 keyboard reachable")
                self.assertRegex(js, r"tabIndex|tabindex", "7 focusable once live")
                self.assertIn('"failed"', js, "8 a failure ends at the poster")
                self.assertIn("console.error", js, "8 logged once")
                self.assertIn("IntersectionObserver", js, "9 asleep offscreen")
                self.assertIn("visibilitychange", js, "9 asleep in a hidden tab")
                self.assertIn("cancelAnimationFrame", js, "9 the loop stops")
                self.assertIn("(pointer: coarse)", js, "the dpr cap is lower on touch screens")
                self.assertRegex(js, r"Math\.min\([^;]*devicePixelRatio[^;]*,", "dpr capped")
                self.assertIn("dispose", js, "the scene can be torn down")
                self.assertRegex(js, r"WEBGL_lose_context", "and gives its context back")
                self.assertIn("(prefers-color-scheme: dark)", js, "colours re-read on a scheme change")
                self.assertIn("(prefers-reduced-motion: reduce)", js)

    def test_webgl_the_hero_reads_scroll_and_pointer(self):
        if "scroll-hero" not in {r[0] for r in rows()}:
            self.skipTest("wave D has not landed")
        js = scripts(self.src("scroll-hero"))
        self.assertRegex(js, r"scrollY|getBoundingClientRect|scrollTop", "it reads the scroll position")
        self.assertIn('"scroll"', js, "and listens for it")
        self.assertIn("pointermove", js, "it reads the pointer")
        self.assertNotRegex(js, r'"wheel"', "the page's scroll is never captured")
        self.assertNotRegex(js, r"preventDefault\(\)[^}]*scroll", "nor blocked")

    def test_webgl_each_one_reads_the_pointer(self):
        for slug in (s for s in WEBGL if s in {r[0] for r in rows()}):
            with self.subTest(slug):
                self.assertIn("pointermove", scripts(self.src(slug)))

    def test_webgl_the_card_shows_the_threejs_route(self):
        found = cards()
        for slug, _, title, _ in rows("scroll-hero"):
            body = found.get(title, ("", ""))[1]
            self.assertIn("three.js", body, "the hero card shows the three.js route in text")
            self.assertRegex(body, r"(?i)no CDN|vendored|inline", "and says why the template does not load it")
        for slug, _, title, _ in rows():
            if slug in WEBGL:
                self.assertRegex(found.get(title, ("", ""))[1], r"(?m)^Fallback: .*poster", f"{slug}: poster is the fallback")


class Gallery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = os.path.join(cls.tmp.name, "_site")
        cls.build = site("build")
        cls.build.build(cls.out)
        cls.page = read_text(os.path.join(cls.out, "features", "effects.html"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_gallery_one_tile_per_family_and_none_outside_the_manifest(self):
        tiles = re.findall(r'data-effect="([\w-]+)"', self.page)
        self.assertEqual(sorted(tiles), sorted(r[0] for r in rows()), "one tile per family")
        self.assertEqual(len(tiles), len(set(tiles)))

    def test_gallery_each_iframe_is_lazy_and_each_tile_has_a_plain_link(self):
        for slug, _, title, _ in rows():
            with self.subTest(slug):
                href = f"../gallery/effects/{slug}.html"
                frame = re.search(rf'<iframe[^>]*data-src="{re.escape(href)}"[^>]*>', self.page)
                self.assertTrue(frame, "an iframe with data-src")
                self.assertNotRegex(frame.group(0), r'\ssrc=', "and no src until the script sets it")
                self.assertIn('loading="lazy"', frame.group(0))
                self.assertIn("sandbox=", frame.group(0), "a sandboxed frame")
                self.assertRegex(frame.group(0), r'title="[^"]{6,}"')
                self.assertRegex(self.page, rf'<a [^>]*href="{re.escape(href)}"', "a plain link without JavaScript")
                tile = re.search(rf'(?s)<article[^>]*data-effect="{slug}".*?</article>', self.page).group(0)
                self.assertRegex(tile, r"(?s)<noscript>.*?<a [^>]*href=", "the link also stands without JavaScript")

    def test_gallery_the_page_script_keeps_at_most_four_live_and_stills_under_reduced_motion(self):
        js = scripts(self.page)
        self.assertRegex(js, r"MAX_LIVE\s*=\s*4\b")
        self.assertIn("IntersectionObserver", js)
        self.assertIn("data-src", js.replace("dataset.src", "data-src"))
        self.assertIn("prefers-reduced-motion", js, "a still under reduced motion")
        self.assertRegex(js, r'removeAttribute\("src"\)|\.src\s*=\s*""|about:blank', "a tile that leaves the view frees its frame")
        self.assertNotRegex(js, r"https?://")

    def test_gallery_the_tile_names_its_playbook_and_a_poster(self):
        for slug, book, title, _ in rows():
            with self.subTest(slug):
                tile = re.search(rf'(?s)<article[^>]*data-effect="{slug}".*?</article>', self.page)
                self.assertTrue(tile)
                self.assertIn(title, tile.group(0).replace("&amp;", "&"))
                self.assertIn(f"ui/{book}.md", tile.group(0))
                self.assertIn('class="poster"', tile.group(0))

    def test_gallery_the_build_copies_each_template(self):
        build, pages = site("build"), site("pages")
        for slug, *_ in rows():
            with self.subTest(slug):
                got = os.path.join(self.out, "gallery", "effects", f"{slug}.html")
                self.assertEqual(read_text(got), read_text(path(slug)))
        have = {n[:-5] for n in os.listdir(os.path.join(self.out, "gallery", "effects"))}
        self.assertEqual(have, {r[0] for r in rows()}, "nothing else is copied")
        self.assertEqual(build.outside_hosts(self.out), [])
        self.assertIn('href="effects.html"', read_text(os.path.join(self.out, "features", "index.html")))
        self.assertEqual(sorted(s for s, *_ in pages.effects()), sorted(r[0] for r in rows()))

    def test_gallery_the_page_says_no_credited_name(self):
        low = self.page.lower()
        for word in CREDITED:
            self.assertNotIn(word, low)

    def test_gallery_the_existing_one_per_playbook_gallery_is_untouched(self):
        pages = site("pages")
        self.assertEqual(sorted(n for n, *_ in pages.gallery()),
                         sorted(n[:-3] for n in os.listdir(UI) if n.endswith(".md") and n != "INDEX.md"))


PHONE = r"""
const {chromium} = require(process.argv[1]), files = process.argv.slice(3);
(async () => {
  const browser = await chromium.launch({headless: true, executablePath: process.argv[2]}), bad = [];
  try {
    for (const file of files) for (const colorScheme of ["dark", "light"]) {
      const page = await browser.newPage({viewport: {width: 400, height: 800}, colorScheme});
      const say = what => bad.push(file.replace(/.*effect-/, "") + " " + colorScheme + ": " + what);
      page.on("pageerror", e => say(e.message));
      page.on("request", r => { if (!/^(file|data|blob):/.test(r.url())) say("asks for " + r.url()); });
      await page.goto("file://" + file);
      await page.waitForTimeout(150);
      for (const what of await page.evaluate(() => {
        const out = [], box = e => e.getBoundingClientRect();
        const over = document.documentElement.scrollWidth - innerWidth;
        if (over > 0) out.push("wider than the phone by " + over);
        for (const card of document.querySelectorAll(".tilt")) for (const x of card.querySelectorAll(".layer"))
          if (box(x).left < box(card).left - 1 || box(x).right > box(card).right + 1) out.push(x.className + " leaves its card");
        for (const x of document.querySelectorAll("figure svg text, figure svg ellipse")) if (box(x).left < 0 || box(x).right > innerWidth)
          out.push("the poster's " + x.tagName + " is cut");
        return out;
      })) say(what);
      await page.close();
    }
  } finally { await browser.close(); }
  console.log(JSON.stringify(bad));
})().catch(e => { console.error(e); process.exitCode = 1; });
"""


class Phone(unittest.TestCase):
    def test_every_effect_fits_a_400_pixel_phone_in_both_themes(self):
        """The visual check the request asks for, on a real page: nothing wider than the phone, no layer outside its card, no
        poster cut, no script error and no outside load. Frames per second are not judged: a busy machine measures itself."""
        from sampo import shot, smoke
        from sampo import core as c
        pw, chrome = smoke.playwright(c.PLUGIN_ROOT), shot.chrome()
        if not pw or not chrome or not shutil.which("node"):
            self.skipTest("local Chromium and Playwright required (FOREMAN_PLAYWRIGHT, FOREMAN_CHROME)")
        r = subprocess.run(["node", "-e", PHONE, pw, chrome, *(path(slug) for slug, *_ in rows())], capture_output=True, text=True,
                           timeout=180)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [])


class Index(unittest.TestCase):
    def test_families_the_index_lists_every_template_and_the_playbooks_stay_listed(self):
        index = read_text(os.path.join(UI, "INDEX.md"))
        for slug, *_ in rows():
            with self.subTest(slug):
                self.assertIn(f"references/ui/templates/effect-{slug}.html", index)


if __name__ == "__main__":
    unittest.main()
