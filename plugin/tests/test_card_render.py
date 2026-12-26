"""T-5140. Confined cards hand the parent exact staged SVGs, never a command or browser path."""
# map-links: plugin/lib/sampo/cardrender.py plugin/lib/sampo/callcards.py
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from test_callcards import Base, confined
from sampo import callcards as cc, cardrender, shot, works


SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
       '<rect width="10" height="10"/><circle cx="5" cy="5" r="2"/>'
       + "".join(f'<rect x="{i}" y="{i}" width="1" height="2" fill="#{i}4{i}8{i}c"/>' for i in range(1, 9)) + "</svg>")  # T-12698: no blank
GEN = f'''import json, sys
stem = json.load(sys.stdin)["inputs"]["out"]
for palette in ("dark", "light"):
    with open(stem + "-" + palette + ".svg", "w") as f:
        f.write({SVG!r})
'''


@contextmanager
def rendered(fail=None, observe=None):
    """Script browser measurements. The real works judges and the parent decide whether these bytes can land."""
    paths = []

    def measure(browser, work, n):
        if observe:
            observe(work)
        paths.append(work["path"])
        dark = {"ratio": 10, "share": 65, "outside": 0}
        light = dict(dark, centre=n)
        if fail == "blank" and n == 0:
            dark["share"] = 0
        if fail == "clip" and n == 1:
            light["outside"] = 9
        return {"light": light, "dark": dark, "distinct": 3}

    with mock.patch.object(shot, "find_browser", return_value=("fake", None)), \
            mock.patch.object(works, "_browser"), mock.patch.object(works, "_render", measure), \
            mock.patch.object(works, "thumb", lambda w, h, n: bytes([255 * n]) * works.GRID ** 2):
        yield paths


@confined
class Post(Base):
    def fixture(self, name="pair", **kw):
        return self.card(name, gen=GEN, inputs={"type": "object", "required": ["out"], "properties": {
            "out": {"type": "string", "format": "newpath"}}}, files=[], creates=["$out-dark.svg", "$out-light.svg"],
                         picture=True, **{"check": "import json,sys; assert json.load(sys.stdin)['post']=='works'",
                                          "post": "works", **kw})

    def test_external_or_unknown_post_cannot_opt_in(self):
        self.fixture()
        self.assertIn("bundled", cc.cards(self.repo)[1]["pair"])
        with mock.patch.object(cc.c, "PLUGIN_ROOT", self.tmp):
            self.fixture("other", post="unknown")
            self.assertIn("post", cc.cards(self.repo)[1]["other"])

    def test_pair_before_apply_and_every_call_needs_a_render(self):
        def observe(work):
            self.assertFalse(list(Path(self.repo).glob("*.svg")))
            self.assertIn("<circle", work["svg"])

        with mock.patch.object(cc.c, "PLUGIN_ROOT", self.tmp):
            name = self.fixture()
            with rendered(observe=observe) as paths, mock.patch.object(cc, "_cache_get") as get:
                r = cc.call(name, {"out": "x"}, self.repo)
                get.assert_not_called()
            self.assertEqual(r["status"], "applied", r)
            self.assertEqual(paths, ["x-dark.svg", "x-light.svg"])
            for path in paths:
                self.assertEqual(self.read(path), SVG)
                Path(self.repo, path).unlink()
            with mock.patch.object(shot, "find_browser", return_value=(None, "no browser")):
                r = cc.call(name, {"out": "x"}, self.repo)
            self.assertEqual(r["status"], "environment", r)
            self.assertFalse(list(Path(self.repo).glob("*.svg")))

    def test_bad_or_partial_render_and_guard_refuse_the_whole_pair(self):
        with mock.patch.object(cc.c, "PLUGIN_ROOT", self.tmp):
            name = self.fixture()
            for gate in ("blank", "clip"):
                with rendered(gate):
                    r = cc.call(name, {"out": "x"}, self.repo)
                self.assertEqual(r["status"], "checker_failed", r)
                self.assertIn(gate, r["error"])
            with rendered(), mock.patch.object(works, "_judge"):
                self.assertEqual(cc.call(name, {"out": "x"}, self.repo)["status"], "environment")
            with rendered():
                r = cc.call(name, {"out": "x"}, self.repo, guard=lambda files: "deny")
                self.assertEqual(r["status"], "refused", r)
            self.assertFalse(list(Path(self.repo).glob("*.svg")))

    def test_source_refusal_and_plain_card_never_render(self):
        with mock.patch.object(cc.c, "PLUGIN_ROOT", self.tmp), rendered() as paths:
            name = self.fixture(check="raise SystemExit(1)")
            self.assertEqual(cc.call(name, {"out": "x"}, self.repo)["status"], "checker_failed")
            self.assertFalse(list(Path(self.repo).glob("*.svg")))
            self.assertEqual(cc.call(self.card("plain"), {"path": "a.txt"}, self.repo)["status"], "applied")
            files = {"x-dark.svg": SVG.encode()}
            self.assertEqual(cardrender.post_check({"out": "x"}, files)[0], "checker_failed")
            files["x-light.svg"] = b"broken"
            self.assertIn("xml", cardrender.post_check({"out": "x"}, files)[1])
            self.assertEqual(paths, [])


@confined
class Bundled(Base):
    def test_both_art_cards_require_the_second_palette_too(self):
        for name in ("art-abstract", "art-landscape"):
            inputs = {"out": name, "title": "test"}
            self.assertEqual(cc.cards(self.repo)[0][name]["post"], "works")
            pair = [f"{name}-{mode}.svg" for mode in ("dark", "light")]
            with rendered("clip") as paths:
                r = cc.call(name, inputs, self.repo)
            self.assertEqual(paths, pair, r)
            self.assertEqual(r["status"], "checker_failed", r)
            self.assertIn("clip", r["error"])
            self.assertFalse(any(Path(self.repo, p).exists() for p in pair))
            with rendered() as paths:
                r = cc.call(name, inputs, self.repo)
            self.assertEqual(paths, pair, r)
            self.assertEqual(r["status"], "applied", r)
            for path in pair:
                self.assertIn("<svg", self.read(path))
