"""T-8317 (batch of T-6518, T-7379, T-7380, T-7382): the visual-variety layer, tested here so the shared panel suite
(test_panel_variety) stays as it was. The no-repeat memory picks a kind, style and density per subject from the recent
history; the scene-graph writer takes a model's pick only when it passes the
engine's own checks; the judge scores a picture and marks a blank or an alike one down. The two engine kinds added
after T-6855 (isometric, mechanism) draw real pictures; the art card that draws the engine takes its subject from its
own slots."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS_LIB = os.path.join(os.path.dirname(HERE), "cards", "_lib")
if CARDS_LIB not in sys.path:
    sys.path.insert(0, CARDS_LIB)
import artkit  # noqa: E402
import panelkit  # noqa: E402
import variety  # noqa: E402

kit = panelkit
SUBJECTS = ["harbour at dusk", "Iron Mill No. 4", "a quiet orchard", "tide tables", "the signal box",
            "copper kettle", "night ferry", "hill fort", "salt marsh", "glass works", "bell tower", "ropewalk",
            "cold store", "lamp room", "river lock", "wind farm", "paper mill", "stone quarry", "bee house",
            "mill race", "fish market", "signal lamp", "pit head"]


def draw(kind, subject, density=5, style="board"):
    T = kit.theme(style, "dark")
    body, desc = artkit.engine_body(kind, subject, T, density=density)
    return artkit.document({"title": subject}, T, body, "", "", desc)


class VisualVarietyNoRepeat(unittest.TestCase):
    def test_the_same_subject_and_history_pick_the_same_kind(self):
        a = variety.pick("harbour at dusk", [])
        b = variety.pick("harbour at dusk", [])
        self.assertEqual(a, b)
        self.assertIn(a["kind"], artkit.ENGINE_KINDS)
        self.assertIn(a["style"], variety.STYLES)
        self.assertIn(a["density"], variety.DENSITIES)

    def test_a_run_of_picks_never_repeats_back_to_back(self):
        history = []
        for s in SUBJECTS:
            p = variety.pick(s, history)
            if history:
                self.assertNotEqual(p["sig"], history[-1]["sig"], s)
            history.append(p)

    def test_twenty_one_picks_in_a_row_are_all_different(self):
        # 7 kinds x 3 styles x 3 densities: the penalty spreads the first picks over distinct combinations
        history = []
        for s in SUBJECTS[:21]:
            history.append(variety.pick(s, history))
        self.assertEqual(len({p["sig"] for p in history}), 21)

    def test_the_memory_round_trips_through_a_file_per_repo(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            self.assertEqual(variety.recent(path), [])
            p = variety.pick("harbour at dusk", [])
            variety.remember(path, p)
            got = variety.recent(path)
            self.assertEqual(len(got), 1)
            self.assertEqual(got[0]["sig"], p["sig"])
            self.assertTrue(path.startswith(os.path.join(repo, ".sampo", "state")))

    def test_a_damaged_memory_line_is_skipped(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            os.makedirs(os.path.dirname(path))
            with open(path, "w", encoding="utf-8") as f:
                f.write("not json\n")
                f.write(json.dumps({"kind": "flow", "style": "paper", "density": 3}) + "\n")
                f.write("[1, 2]\n")
            got = variety.recent(path)
            self.assertEqual([r["kind"] for r in got], ["flow"])

    def test_a_remembered_pick_steers_the_next_one_away(self):
        first = variety.pick("harbour at dusk", [])
        second = variety.pick("harbour at dusk", [first])
        self.assertNotEqual(first["sig"], second["sig"])

    def test_only_the_recent_window_counts(self):
        # picks older than WINDOW no longer steer: a long old run of one kind changes nothing
        tail = [{"kind": "terrain", "style": "paper", "density": 3}] * variety.WINDOW
        old = [{"kind": "flow", "style": "board", "density": 5}] * 40
        self.assertEqual(variety.pick("harbour", old + tail), variety.pick("harbour", tail))

    def test_a_document_with_a_doctype_is_refused_before_parsing(self):
        bad = '<!DOCTYPE svg [<!ENTITY x "y">]><svg xmlns="http://www.w3.org/2000/svg"/>'
        self.assertEqual(variety.judge(bad)["score"], 0.0)


class MemoryEdges(unittest.TestCase):
    def test_a_record_with_a_list_kind_is_skipped_and_pick_still_works(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            os.makedirs(os.path.dirname(path))
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps({"kind": ["x"], "style": "s"}) + "\n")
            self.assertEqual(variety.recent(path), [])
            self.assertIn("kind", variety.pick("harbour", variety.recent(path)))

    def test_a_symlinked_memory_file_is_refused(self):
        with tempfile.TemporaryDirectory() as repo:
            target = os.path.join(repo, "elsewhere.txt")
            open(target, "w").close()
            path = variety.memory_path(repo)
            os.makedirs(os.path.dirname(path))
            os.symlink(target, path)
            with self.assertRaises(ValueError):
                variety.remember(path, variety.pick("harbour", []))
            self.assertEqual(os.path.getsize(target), 0)

    def test_a_symlinked_state_or_sampo_directory_is_refused(self):
        with tempfile.TemporaryDirectory() as repo:
            elsewhere = os.path.join(repo, "elsewhere")
            os.makedirs(elsewhere)
            os.symlink(elsewhere, os.path.join(repo, ".sampo"))
            path = variety.memory_path(repo)
            with self.assertRaises(ValueError):
                variety.remember(path, variety.pick("harbour", []))
            self.assertEqual(os.listdir(elsewhere), [])

    def test_a_record_with_a_list_sig_is_skipped_and_pick_still_works(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            os.makedirs(os.path.dirname(path))
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps({"kind": "harbour", "style": "ink", "density": 3, "sig": ["x"]}) + "\n")
            self.assertEqual(variety.recent(path), [])
            self.assertIn("kind", variety.pick("harbour", variety.recent(path)))

    def test_the_file_is_trimmed_back_to_the_window(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            p = variety.pick("harbour", [])
            for _ in range(variety.WINDOW * 6):
                variety.remember(path, p)
            with open(path, encoding="utf-8") as f:
                self.assertLessEqual(len(f.readlines()), variety.WINDOW * 4)
            self.assertEqual(len(variety.recent(path)), variety.WINDOW)


class SceneGraphJudge(unittest.TestCase):
    def test_the_writer_without_a_model_is_deterministic(self):
        g = variety.writer("harbour at dusk")
        self.assertEqual(g["source"], "deterministic")
        self.assertEqual(g, variety.writer("harbour at dusk"))

    def test_a_valid_model_answer_is_taken(self):
        def ask(prompt):
            self.assertIn("harbour at dusk", prompt)
            return json.dumps({"kind": "isometric", "density": 7})
        g = variety.writer("harbour at dusk", ask=ask)
        self.assertEqual((g["source"], g["kind"], g["density"]), ("model", "isometric", 7))

    def test_an_invalid_model_answer_falls_back_with_the_reason(self):
        for raw, why in (("nope", "not JSON"), ('{"kind": "spiral", "density": 5}', "not an engine kind"),
                         ('{"kind": "flow", "density": 12}', "density"), ('{"kind": "flow", "density": true}',
                                                                          "density")):
            g = variety.writer("harbour", ask=lambda p, raw=raw: raw)
            self.assertEqual(g["source"], "deterministic", raw)
            self.assertIn(why, g["why"], raw)

    def test_a_model_that_raises_falls_back(self):
        def ask(prompt):
            raise TimeoutError("slow")
        g = variety.writer("harbour", ask=ask)
        self.assertEqual(g["source"], "deterministic")
        self.assertIn("TimeoutError", g["why"])

    def test_a_blank_picture_scores_zero(self):
        blank = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400"><rect width="640" height="400"/></svg>'
        self.assertEqual(variety.judge(blank)["score"], 0.0)

    def test_a_one_colour_picture_is_marked_flat(self):
        flat = "<svg xmlns='http://www.w3.org/2000/svg'>" + "".join(
            f"<circle cx='{i * 9}' cy='5' r='3' fill='#112233'/>" for i in range(12)) + "</svg>"
        j = variety.judge(flat)
        self.assertLess(j["score"], 0.01)
        self.assertTrue(any("flat" in r for r in j["reasons"]))

    def test_a_fresh_picture_scores_and_an_alike_one_is_marked_down(self):
        doc = draw("flow", "harbour at dusk")
        fresh = variety.judge(doc)
        self.assertGreater(fresh["score"], 0)
        self.assertEqual(fresh["reasons"], [])
        again = variety.judge(doc, [doc])
        self.assertLess(again["score"], fresh["score"])
        self.assertTrue(any("alike" in r for r in again["reasons"]))

    def test_a_model_judge_can_lower_a_score_but_never_raise_it(self):
        doc = draw("voronoi", "signal lamp")
        base = variety.judge(doc)["score"]
        self.assertLessEqual(variety.judge(doc, ask=lambda p: "0.01")["score"], base)
        self.assertEqual(variety.judge(doc, ask=lambda p: "1")["score"], base)


class IsometricMechanismKinds(unittest.TestCase):
    def test_the_engine_lists_the_isometric_and_mechanism_kinds(self):
        self.assertIn("isometric", artkit.ENGINE_KINDS)
        self.assertIn("mechanism", artkit.ENGINE_KINDS)

    def test_each_of_the_two_kinds_draws_a_valid_picture_for_every_density(self):
        for kind in ("isometric", "mechanism"):
            for density in (1, 5, 9):
                doc = draw(kind, "harbour at dusk", density=density)
                self.assertEqual(artkit.source_problems(doc.encode()), [], (kind, density))
                self.assertGreaterEqual(len(variety._shapes(variety._parse(doc))), variety.MIN_SHAPES, kind)

    def test_each_of_the_two_kinds_draws_another_picture_for_another_subject(self):
        for kind in ("isometric", "mechanism"):
            docs = {draw(kind, s) for s in SUBJECTS[:5]}
            self.assertEqual(len(docs), 5, kind)

    def test_the_isometric_and_mechanism_pictures_score_above_zero(self):
        for kind in ("isometric", "mechanism"):
            self.assertGreater(variety.judge(draw(kind, "copper kettle"))["score"], 0, kind)


class ArtCardEngineBody(unittest.TestCase):
    def test_the_art_abstract_card_offers_the_engine_composition(self):
        card = os.path.join(os.path.dirname(CARDS_LIB), "art-abstract", "card.json")
        with open(card, encoding="utf-8") as f:
            text = f.read()
        self.assertIn('"engine"', text)

    def test_its_engine_composition_draws_the_kind_the_subject_picks(self):
        # run the card as its runner does: slots on stdin, the pair written under a temp stem
        gen = os.path.join(os.path.dirname(CARDS_LIB), "art-abstract", "gen.py")
        env = dict(os.environ, PYTHONPATH=CARDS_LIB)
        for subject in SUBJECTS[:3]:
            with tempfile.TemporaryDirectory() as work:
                slots = {"inputs": {"out": "pic", "title": "Harbour", "subject": subject, "composition": "engine",
                                    "seed": 1, "density": 10, "motion": "none", "style": "board"}}
                run = subprocess.run([sys.executable, gen], input=json.dumps(slots), text=True, cwd=work, env=env,
                                     capture_output=True, timeout=60)
                self.assertEqual(run.returncode, 0, run.stderr)
                with open(os.path.join(work, "pic-dark.svg"), encoding="utf-8") as f:
                    svg = f.read()
                T = artkit.theme("board", "dark")
                kind = variety.pick(subject)["kind"]
                body, _ = artkit.engine_body(kind, f"{subject} 1", T, density=3)
                self.assertIn(body, svg, subject)


if __name__ == "__main__":
    unittest.main()
