"""T-6515 (batch with T-6516 under T-6855): the procedural art engine. Seven generators (flow field, noise terrain,
L-system, voronoi, particle trails, isometric block scene, illustrated mechanism) draw one picture each from a seed taken from the subject's own text, so the same
subject draws the same picture and another subject another. Each test draws through artkit the way a card's gen.py
does: the body inside artkit.document(), checked by artkit.source_problems()."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cards", "_lib"))
import artkit  # noqa: E402
import panelkit  # noqa: E402

from sampo import panels  # noqa: E402

kit = panels.kit()
SUBJECTS = ["harbour at dusk", "Iron Mill No. 4", "a quiet orchard"]
SVG = "{http://www.w3.org/2000/svg}"
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def draw(kind, subject, scheme="dark", density=5, style="board"):
    """(body, full svg document) for one engine kind: the theme's own tokens, the body inside the frame."""
    T = kit.theme(style, scheme)
    body, desc = artkit.engine_body(kind, subject, T, density=density)
    doc = artkit.document({"title": subject}, T, body, "", "", desc)
    return body, doc, T


def theme_colours(T):
    return {T.bg, T.panel, T.line, T.ink, T.muted, *T.accents}


class Seeds(unittest.TestCase):
    def test_seed_is_stable_and_ignores_case_and_spacing(self):
        self.assertEqual(artkit.subject_seed("Iron  Mill"), artkit.subject_seed("iron mill"))
        self.assertNotEqual(artkit.subject_seed("iron mill"), artkit.subject_seed("iron mills"))
        self.assertGreaterEqual(artkit.subject_seed("x"), 0)

    def test_an_empty_subject_is_refused(self):
        with self.assertRaises(ValueError):
            artkit.subject_seed("   ")


class Engine(unittest.TestCase):
    def test_every_kind_is_listed_and_unknown_kinds_are_refused(self):
        self.assertEqual(artkit.ENGINE_KINDS, ("flow", "terrain", "lsystem", "voronoi", "particles", "isometric",
                                               "mechanism"))
        T = kit.theme("board", "dark")
        with self.assertRaises(ValueError):
            artkit.engine_body("spiral", "x", T)

    def test_density_is_one_to_nine(self):
        T = kit.theme("board", "dark")
        for bad in (0, 10, "5", 2.5):
            with self.assertRaises(ValueError, msg=repr(bad)):
                artkit.engine_body("flow", "x", T, density=bad)

    def test_the_same_subject_draws_the_same_bytes_for_every_kind(self):
        for kind in artkit.ENGINE_KINDS:
            for subject in SUBJECTS:
                a = draw(kind, subject)[1]
                b = draw(kind, subject)[1]
                self.assertEqual(a, b, f"{kind} {subject!r} is not deterministic")

    def test_another_subject_draws_another_picture(self):
        for kind in artkit.ENGINE_KINDS:
            docs = {draw(kind, s)[1] for s in SUBJECTS}
            self.assertEqual(len(docs), len(SUBJECTS), f"{kind}: two subjects drew the same picture")

    def test_density_changes_the_picture(self):
        for kind in artkit.ENGINE_KINDS:
            self.assertNotEqual(draw(kind, "harbour", density=1)[1], draw(kind, "harbour", density=9)[1], kind)

    def test_each_kind_is_a_valid_card_document_with_labels_and_shapes(self):
        for kind in artkit.ENGINE_KINDS:
            for scheme in ("dark", "light"):
                for subject in SUBJECTS:
                    for density in (1, 9):
                        _, doc, _ = draw(kind, subject, scheme, density)
                        self.assertEqual(artkit.source_problems(doc.encode()), [], (kind, scheme, subject, density))

    def test_the_shape_count_stays_inside_the_card_limit(self):
        for kind in artkit.ENGINE_KINDS:
            for subject in SUBJECTS:
                for density in (1, 5, 9):
                    body, _, _ = draw(kind, subject, density=density)
                    root = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')
                    shapes = sum(e.tag.rsplit("}", 1)[-1] in artkit.SHAPE_TAGS for e in root.iter())
                    self.assertTrue(1 <= shapes <= artkit.SHAPES[1], (kind, subject, density, shapes))
                    self.assertLess(len(body), artkit.SIZE_CAP * 3 // 4, (kind, density, len(body)))

    def test_colour_comes_only_from_the_theme_tokens(self):
        for kind in artkit.ENGINE_KINDS:
            for scheme in ("dark", "light"):
                for style in ("board", "blueprint", "paper"):
                    body, _, T = draw(kind, "harbour", scheme, style=style)
                    allowed = {c.lower() for c in theme_colours(T)}
                    found = {c.lower() for c in HEX.findall(body)}
                    self.assertTrue(found, kind)
                    self.assertLessEqual(found, allowed, f"{kind} {style} {scheme} uses a colour off the theme")

    def test_an_art_card_draws_an_engine_picture_when_asked(self):
        # T-6855 review: engine_body had no caller; art-abstract's "engine" composition now draws one through gen.py
        cards = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cards")
        gen = os.path.join(cards, "art-abstract", "gen.py")
        env = {**os.environ, "PYTHONPATH": os.path.join(cards, "_lib")}
        with tempfile.TemporaryDirectory() as tmp:
            inputs = {"out": "art/eng", "title": "harbour at dusk", "composition": "engine", "seed": 7, "motion": "none"}
            p = subprocess.run([sys.executable, gen], input=json.dumps({"inputs": inputs}), cwd=tmp, env=env,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(os.path.join(tmp, "art", "eng-dark.svg"), encoding="utf-8") as f:
                text = f.read()
            self.assertEqual(artkit.source_problems(text.encode()), [])
            self.assertIn("drawn from harbour at dusk", text)

    def test_an_engine_picture_never_claims_to_loop_because_the_engine_has_no_motion(self):  # T-6855 intent review
        cards = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cards")
        gen = os.path.join(cards, "art-abstract", "gen.py")
        env = {**os.environ, "PYTHONPATH": os.path.join(cards, "_lib")}
        with tempfile.TemporaryDirectory() as tmp:
            inputs = {"out": "art/eng", "title": "harbour at dusk", "composition": "engine", "seed": 7, "motion": "24s"}
            p = subprocess.run([sys.executable, gen], input=json.dumps({"inputs": inputs}), cwd=tmp, env=env,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(os.path.join(tmp, "art", "eng-dark.svg"), encoding="utf-8") as f:
                text = f.read()
            self.assertNotIn("keyframes", text)  # the engine moves nothing
            self.assertIn("still", text)
            self.assertNotIn("looping", text)

    def test_an_engine_picture_is_seeded_from_the_subject_text_when_given(self):  # T-6855 intent review
        cards = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cards")
        gen = os.path.join(cards, "art-abstract", "gen.py")
        env = {**os.environ, "PYTHONPATH": os.path.join(cards, "_lib")}
        bodies = []
        for subject in ("orchard rows", "tidal flats"):
            with tempfile.TemporaryDirectory() as tmp:
                inputs = {"out": "art/eng", "title": "harbour at dusk", "subject": subject,
                          "composition": "engine", "seed": 7, "motion": "none"}
                p = subprocess.run([sys.executable, gen], input=json.dumps({"inputs": inputs}), cwd=tmp, env=env,
                                   capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                with open(os.path.join(tmp, "art", "eng-dark.svg"), encoding="utf-8") as f:
                    bodies.append(re.findall(r'd="([^"]+)"', f.read()))
        self.assertNotEqual(bodies[0], bodies[1])

    def test_the_first_accent_follows_the_seed_and_the_card_says_so(self):
        # T-7556: the accent slot went when the card was kept to eight slots (T-3311); the seed picks the colour, and a person can read that
        cards = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cards")
        with open(os.path.join(cards, "art-abstract", "card.json"), encoding="utf-8") as f:
            slots = json.load(f)["inputs"]["properties"]
        self.assertNotIn("accent", slots)
        self.assertIn("first accent colour is number seed mod 6", slots["seed"]["description"])
        first = []
        for seed in (0, 1, 6):
            with tempfile.TemporaryDirectory() as tmp:
                p = subprocess.run([sys.executable, os.path.join(cards, "art-abstract", "gen.py")], cwd=tmp, capture_output=True, text=True,
                                   input=json.dumps({"inputs": {"out": "art/a", "title": "rings", "composition": "burst", "seed": seed, "motion": "none"}}),
                                   env={**os.environ, "PYTHONPATH": os.path.join(cards, "_lib")})
                self.assertEqual(p.returncode, 0, p.stderr)
                with open(os.path.join(tmp, "art", "a-dark.svg"), encoding="utf-8") as f:
                    first.append(re.findall(r'r="18" fill="(#\w+)"', f.read()))
        self.assertTrue(first[0], "the core of a burst is drawn in the first accent")
        self.assertEqual(first[0], first[2])
        self.assertNotEqual(first[0], first[1])

    def test_each_kind_draws_its_own_shapes(self):
        # a flow field draws lines, a voronoi draws cells, an L-system draws one branching path
        counts = {}
        for kind in artkit.ENGINE_KINDS:
            body, _, _ = draw(kind, "harbour", density=5)
            counts[kind] = (body.count("<path"), body.count("<rect"), body.count("<circle"))
        self.assertGreater(counts["voronoi"][1], 100)
        self.assertGreater(counts["flow"][0], 10)
        self.assertGreater(counts["particles"][0], counts["flow"][0] // 2)
        self.assertEqual(len({v for v in counts.values()}), len(counts), counts)

    def test_an_isometric_scene_stays_inside_the_frame(self):  # T-6515: isometric scenes
        for subject in SUBJECTS:
            body, _, _ = draw("isometric", subject, density=9)
            nums = [float(v) for pts in re.findall(r'points="([^"]+)"', body) for pair in pts.split(" ")
                    for v in pair.split(",")]
            xs, ys = nums[0::2], nums[1::2]
            self.assertTrue(xs and ys)
            self.assertTrue(0 <= min(xs) and max(xs) <= artkit.W, (subject, min(xs), max(xs)))
            self.assertTrue(0 <= min(ys) and max(ys) <= artkit.H, (subject, min(ys), max(ys)))
            self.assertGreaterEqual(body.count("<polygon"), 3 * 16)  # a 4x4 grid at the least, three faces a column

    def test_a_mechanism_draws_meshing_gears_a_crank_and_a_slider(self):  # T-6515: illustrated mechanism drawings
        for subject in SUBJECTS:
            for density in (1, 9):
                body, _, _ = draw("mechanism", subject, density=density)
                gears = body.count("<path")
                self.assertTrue(2 <= gears <= 5, (subject, density, gears))
                self.assertEqual(body.count("<rect"), 1)  # one slider
                self.assertEqual(body.count("stroke-dasharray"), 1)  # the guide it runs on
                self.assertEqual(body.count("<circle"), gears + 1)  # a hub per gear, plus the crank pin

    def test_the_engine_is_seeded_from_the_subject_not_a_template(self):
        # two subjects in the same kind share no body text: nothing is a fixed template with a number swapped in
        for kind in artkit.ENGINE_KINDS:
            a, _, _ = draw(kind, "harbour")
            b, _, _ = draw(kind, "orchard")
            self.assertNotEqual(a, b)
            self.assertLess(len(set(re.findall(r'd="([^"]+)"', a)) & set(re.findall(r'd="([^"]+)"', b))), 3, kind)


if __name__ == "__main__":
    unittest.main()
