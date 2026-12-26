"""T-5337 (slice of T-3312, Kalevala at any depth): the Kalevala section of the genesis page draws one ring for each level of
the stack, from the export's kalevala.levels: the level, its last round, and its last choice or "not enough signal". The page
is run under node against a stub DOM that is this test's own (it builds a real tree, so the rings can be found and counted).
No levels means nothing is drawn; a hostile choice, reason or level is text, never markup; junk entries and a long list are
bounded."""
# map-links: site/genesis/genesis.js, site/genesis/genesis.css
import json
import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GDIR = os.path.join(ROOT, "site", "genesis")

STUB = r"""
const fs = require("fs"), vm = require("vm"), dir = process.argv[1];
const data = JSON.parse(fs.readFileSync(dir + "/genesis.json", "utf8")), html = [];
function el(tag) {
  const e = {tag, children: [], className: "", classList: {add() {}, remove() {}, toggle() {}}, style: {}, dataset: {}, value: "",
    addEventListener() {}, setAttribute(k, v) { (this.attrs = this.attrs || {})[k] = String(v); }, getAttribute() { return null; },
    closest() { return null; }, querySelector() { return null; }, querySelectorAll() { return []; },
    appendChild(c) { if (!c || typeof c !== "object" || Array.isArray(c)) throw new TypeError("not a Node"); this.children.push(c); return c; },
    append(...c) { this.children.push(...c); }, scrollIntoView() {}};
  let text = "", inner = "";
  Object.defineProperty(e, "textContent", {get() { return text; }, set(x) { text = String(x); if (text === "") this.children = []; }});
  Object.defineProperty(e, "innerHTML", {get() { return inner; }, set(x) { inner = String(x); html.push(inner); }});
  return e;
}
const all = e => [e].concat(...e.children.map(all));
const words = e => all(e).map(x => x.textContent).filter(Boolean).join(" | ");
async function page(K) {
  html.length = 0;
  const D = Object.assign({}, data, {kalevala: K}), els = {}, loc = {hash: "", pathname: "/genesis/", search: ""};
  const ctx = {document: {documentElement: el("html"), getElementById: id => els[id] = els[id] || el("div"), querySelector: () => null,
    addEventListener() {}, createElement: el, createTextNode: t => ({textContent: t})}, location: loc, localStorage: {},
    history: {replaceState() {}}, matchMedia: () => ({matches: false}), AbortController, console, clearTimeout, setTimeout,
    fetch: async () => ({ok: true, json: async () => D})};
  vm.runInNewContext(fs.readFileSync(dir + "/genesis.js", "utf8"), ctx);
  await new Promise(r => setTimeout(r, 50));
  const body = els["k-body"] || el("div"), rings = all(body).filter(x => x.className.split(/\s+/).includes("kring"));
  return {rings: rings.map(words), heads: all(body).filter(x => x.tag === "h3").map(x => x.textContent), html: html.join("\n"),
    texts: words(body)};
}
const tower = {name: "api", aspect: "API", sealed: true, generation: 2, closed: 2, delta: 1, idle_h: 1, spend: 0, missions: 0,
  stuck: false, state: "improving", paused: null, trend: [1, 2], stage: {stage: "spec", gen: 1, action: "x", kind: "ok"}};
const base = {towers: [tower], gens: [], acts: [], halted: null, rounds: 3, spent_today: 0, share: 5};
const bad = "<img src=x onerror=alert(1)>";
(async () => {
  const lv = (level, o) => Object.assign({level, below: level - 1, round: 6, chosen: null, reason: "", spend: 0, at: "2026-12-01T00:00:00Z", cap: 60}, o);
  const out = {};
  out.some = await page(Object.assign({}, base, {levels: [lv(2, {round: 6, chosen: "k=5 " + bad, reason: "beat the live setup " + bad, spend: 0.5}),
    lv(3, {round: 9, chosen: null, reason: "not enough signal"})]}));
  out.none = await page(base);
  out.empty = await page(Object.assign({}, base, {levels: []}));
  out.notlist = await page(Object.assign({}, base, {levels: "level 2 " + bad}));
  out.junk = await page(Object.assign({}, base, {levels: [null, 7, "x", [], lv(2, {round: "NaN", spend: "lots", cap: {}})]}));
  out.long = await page(Object.assign({}, base, {levels: [lv(0), lv(99), lv(1), lv(1)].concat(Array.from({length: 40}, (_, i) => lv(i + 2)))}));
  console.log(JSON.stringify(out));
})();
"""


class GenesisRings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("no node to run the page")
        r = subprocess.run([node, "-e", STUB, GDIR], capture_output=True, text=True, timeout=120)
        try:
            cls.out = json.loads(r.stdout)
        except ValueError:
            raise AssertionError(r.stderr[-2000:])

    def test_one_ring_for_each_level_with_its_round_and_last_choice(self):
        rings = self.out["some"]["rings"]
        self.assertEqual(len(rings), 2)
        self.assertRegex(rings[0], r"level 2")
        self.assertRegex(rings[0], r"round 6")
        self.assertIn("k=5 <img src=x onerror=alert(1)>", rings[0])
        self.assertRegex(rings[1], r"level 3")
        self.assertRegex(rings[1], r"round 9")
        self.assertIn("not enough signal", rings[1])
        self.assertNotIn("not enough signal", rings[0])
        self.assertIn("Levels", " ".join(self.out["some"]["heads"]))

    def test_a_hostile_choice_or_reason_is_text_never_markup(self):
        self.assertNotIn("onerror", self.out["some"]["html"])
        self.assertNotIn("onerror", self.out["notlist"]["html"])

    def test_no_levels_draws_nothing(self):
        for k in ("none", "empty", "notlist"):
            self.assertEqual(self.out[k]["rings"], [], k)
            self.assertNotIn("Levels", " ".join(self.out[k]["heads"]), k)
        self.assertNotIn("level 2", self.out["notlist"]["texts"])

    def test_junk_entries_are_skipped_and_junk_numbers_are_zero(self):
        rings = self.out["junk"]["rings"]
        self.assertEqual(len(rings), 1)
        self.assertRegex(rings[0], r"level 2")
        self.assertRegex(rings[0], r"round 0")
        self.assertNotIn("NaN", rings[0])
        self.assertNotIn("[object", rings[0])

    def test_a_long_list_is_bounded(self):
        # The display bound matches the maximum supported depth, with no duplicate or out-of-range rings.
        rings = self.out["long"]["rings"]
        self.assertEqual(len(rings), 16)
        for i, ring in enumerate(rings, 1):
            self.assertIn(f"level {i} |", ring)

    def test_the_styles_cover_both_themes_and_the_phone_without_a_physical_origin(self):
        with open(os.path.join(GDIR, "genesis.css"), encoding="utf-8") as f:
            css = f.read()
        self.assertIn(".kring", css)
        rules = [ln for ln in css.splitlines() if ".kring" in ln]
        for ln in rules:
            self.assertNotRegex(ln, r"transform-origin:\s*(left|right|top|bottom)\b")
        self.assertRegex(css, r"@media \(max-width: ?\d+px\)\{[^\n]*\.kring")
        for ln in rules:  # colours come from the theme variables, so a light page is as readable as a dark one
            self.assertNotRegex(ln, r"#[0-9a-fA-F]{3,8}\b")


if __name__ == "__main__":
    unittest.main()
