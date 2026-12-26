"""sampo page atlas (T-14708): the visual dictionary built from Sampo's own cards, and its search from the command line."""
import importlib
import json
import os
import re
import shutil
import subprocess
import unittest
from unittest import mock

from helpers import ForemanTestCase, read_text

from sampo import atlas, taste

ASKS = ("dots that dodge the mouse", "like an old map", "cards pile up", "stop everything", "glowing edges",
        "feels like a swimming pool", "make it bouncy", "which change broke it", "northern lights", "café",
        "old account book", "show me the proof", "", "zzqx")
LOOK = """---
name: look-test-card
title: "Look: Test card"
area: looks
tags: [look, style, palette, violin, varnish]
related: [look-lido, shader-halftone, typography]
---
A violin maker's bench <b>at dusk</b> (late): amber varnish on dark wood.

## Palette
| Role | Hex |
|---|---|
| `--surface` | #201208 |
| `--text` | #F6E7CF |
| `--text-muted` | #B99F7C |
| `--border` | #6A4A2A |
| `--accent` | #D98324 |
| `--on-accent` | #201208 |

## Suits
Workshops and instrument makers.
Not for: banks.
"""
SHADER = """---
name: shader-test-drift
title: "Shader: Test drift"
area: looks
tags: [shader, glsl, webgl, kelp]
related: []
---
Kelp leaning in a slow current.

## Shader
```glsl
#version 300 es
uniform vec3 uFloor;
void main() {}
```

## Sketch
The sketchbook's preset: `uIntensity=1 uOrigin=0.2,0.4 uFloor=0,0.5,1`

## Suits
Aquariums. Not for: deserts.
"""


def data(page):
    """The entries a written page carries."""
    return json.loads(re.search(r"how:HOW,stop:STOPS,syn:SYN\}=(\{.*?\}),STOP=", page, re.S).group(1))


class Atlas(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.entries = atlas.entries()
        self.ids = [e["id"] for e in self.entries]

    def test_every_look_backdrop_and_effect_card_has_an_entry_with_its_own_words(self):
        looks = sorted(n[:-3] for n in os.listdir(taste.LOOKS) if re.match(r"(look|shader)-.*\.md$", n))
        effects = sorted(n[:-5] for n in os.listdir(atlas.EFFECTS) if re.match(r"effect-.*\.html$", n))
        self.assertGreaterEqual((len(looks), len(effects)), (28, 20))
        gone = []
        self.assertEqual(atlas.entries(gone=gone), self.entries)
        self.assertEqual(gone, [], "atlas.json has words for a card that was renamed or deleted")
        self.assertEqual(len({e["s"] for e in self.entries}), len(self.entries), "one name each: the page finds them by it")
        self.assertEqual([e["s"] for e in self.entries if e["id"] and not e["id"].endswith("-" + e["s"])], [])
        self.assertEqual(sorted(i for i in self.ids if i), sorted(looks + effects))
        for e in self.entries:
            self.assertTrue(e["n"] and e["d"] and e["p"] and e["k"], e["s"])
            self.assertTrue(all(r in {x["s"] for x in self.entries} for r in e["r"]), e["r"])
        lido = next(e for e in self.entries if e["s"] == "lido")
        self.assertEqual(lido["pal"]["surface"], dict(re.findall(r"`--([\w-]+)` \| (#\w{6})", read_text(
            os.path.join(taste.LOOKS, "look-lido.md"))))["surface"], "the card's palette, never a copy")
        self.assertIn("void main", next(e for e in self.entries if e["s"] == "halftone")["glsl"])

    def test_a_new_card_appears_without_an_edit_of_the_page(self):
        folder, effects = os.path.join(self.tmp, "looks"), os.path.join(self.tmp, "effects")
        shutil.copytree(taste.LOOKS, folder)
        shutil.copytree(atlas.EFFECTS, effects, ignore=lambda d, names: [n for n in names if not n.startswith("effect-")])
        for name, text in (("look-test-card.md", LOOK), ("shader-test-drift.md", SHADER)):
            with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                f.write(text)
        with open(os.path.join(effects, "effect-test-fold.html"), "w", encoding="utf-8") as f:
            f.write("<!doctype html>\n<!-- Sampo's own template (written for Sampo). Card: x.md \"Paper fold\".\n"
                    "     A sheet that folds along the scroll. It stops at the end. -->\n<title>Paper fold</title>")
        # an effect with a look's name, and a look without its colours
        shutil.copy(os.path.join(effects, "effect-test-fold.html"), os.path.join(effects, "effect-lido.html"))
        with open(os.path.join(folder, "look-bare.md"), "w", encoding="utf-8") as f:
            f.write('---\nname: look-bare\ntitle: "Look: Bare"\n---\nA room with nothing in it.\n')
        os.remove(os.path.join(folder, "look-glacier.md"))
        gone = []
        with mock.patch.object(atlas, "LOOKS", folder), mock.patch.object(atlas, "EFFECTS", effects):
            got = atlas.entries(gone=gone)
            page = atlas.html(got)
            found = [e["s"] for e in atlas.find("varnish for a violin", got)]
        by = {e["s"]: e for e in got}
        self.assertNotIn("glacier", by, "no card, no entry")
        self.assertEqual(gone, ["look-glacier"], "and its words are named, not dropped in silence")
        self.assertEqual((len(by), by["lido"]["f"], by["effect-lido"]["id"]), (len(got), "looks", "effect-lido"))
        self.assertEqual(by["bare"]["pal"], atlas.PLAIN, "a picture needs every colour")
        self.assertNotIn("glacier", sum((e["r"] for e in got), []))
        new = by["test-card"]
        self.assertEqual((new["n"], new["f"], new["r"]), ("Test card", "looks", ["lido", "halftone"]))
        self.assertEqual(new["d"], "A violin maker's bench <b>at dusk</b>: amber varnish on dark wood.")
        self.assertEqual((new["x"]["use"], new["x"]["not"]), ("Workshops and instrument makers.", "Banks."))
        self.assertEqual(found[0], "test-card")
        drift = by["test-drift"]
        self.assertEqual(drift["x"]["u"], {"uIntensity": 1, "uOrigin": [0.2, 0.4], "uFloor": "#0080FF"})
        self.assertEqual((by["test-fold"]["n"], by["test-fold"]["d"]),
                         ("Paper fold", "A sheet that folds along the scroll."))
        self.assertNotIn("<b>at dusk</b>", page, "card text can't become markup in the page's script")
        self.assertEqual(len(data(page)["entries"]), len(got))

    def test_the_command_writes_one_page_with_everything_in_it(self):
        self.fm("init")
        out = os.path.join(self.tmp, "atlas.html")
        r = self.fm("page", "atlas", "--out", out)
        page = read_text(out)
        self.assertIn(f"{len(self.entries)} entries", r.stdout)
        self.assertEqual([e["s"] for e in data(page)["entries"]], [e["s"] for e in self.entries])
        self.assertNotRegex(page, r"__[A-Z]+__", "every placeholder filled")
        self.assertIn("prefers-reduced-motion", page)
        self.assertEqual(re.findall(r"""(?:src|href)\s*=\s*["'](https?://[^"'/]+)""", page), ["https://fonts.googleapis.com"],
                         "only the typefaces come from outside, and each has a fallback")
        self.assertEqual(self.fm("page", "atlas", "--out", out).returncode, 0, "it may write over its own page")
        with open(os.path.join(self.tmp, "mine.html"), "w") as f:
            f.write("<p>mine</p>")
        self.assertNotEqual(self.fm("page", "atlas", "--out", os.path.join(self.tmp, "mine.html"), check=False).returncode, 0)

    def test_a_description_finds_the_entry_from_the_command_line(self):
        self.fm("init")
        r = self.fm("page", "atlas", "--find", "dots that dodge the mouse")
        self.assertRegex(r.stdout, r"\AReactive dot grid \(effect-dot-grid\)\n", r.stdout)
        self.assertIn("dodge the cursor", r.stdout, "with the sentence to say")
        got = self.fm_json("page", "atlas", "--find", "like an old map")["found"]
        self.assertEqual((got[0]["id"], got[0]["field"]), ("look-cartographer", "Looks"))
        for ask in ("zzqx", ""):
            self.assertIn("plainer words", self.fm("page", "atlas", "--find", ask).stdout)
        both = os.path.join(self.tmp, "both.html")
        self.assertIn("not both", self.fm("page", "atlas", "--find", "map", "--out", both, check=False).stderr)
        self.assertFalse(os.path.exists(both))
        self.assertNotEqual(self.fm("page", "looks", "--find", "map", check=False).returncode, 0, "only the atlas searches")

    def test_the_old_import_path_is_the_same_module(self):
        self.assertIs(importlib.import_module("fm" + atlas.__name__.rpartition(".")[2]), atlas)

    @unittest.skipUnless(shutil.which("node"), "the page's own search runs in node")
    def test_the_page_and_the_command_line_find_the_same_entries(self):
        page = atlas.html(self.entries)
        search = re.search(r"/\* search \(sampo/atlas\.py.*?\*/\n(.*?)/\* end of search \*/", page, re.S).group(1)
        script = os.path.join(self.tmp, "find.js")
        with open(script, "w", encoding="utf-8") as f:
            f.write(f"const {{fields:FIELDS,entries:E,stop:STOPS,syn:SYN}}={json.dumps(data(page))},STOP=new Set(STOPS);\n{search}\n"
                    f"console.log(JSON.stringify({json.dumps(ASKS)}.map(q=>(find(q)||[]).map(e=>e.s))))")
        got = json.loads(subprocess.run(["node", script], capture_output=True, text=True, check=True, timeout=60).stdout)
        for ask, names in zip(ASKS, got, strict=True):
            self.assertEqual([e["s"] for e in atlas.find(ask, self.entries)], names, ask)
        self.assertEqual([x[0] for x in got[:4]], ["dot-grid", "cartographer", "sticky-stack", "pause"])


if __name__ == "__main__":
    unittest.main()
