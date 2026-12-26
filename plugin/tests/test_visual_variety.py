"""T-8317 (batch of T-6518, T-7379, T-7380, T-7382): the visual-variety layer, tested here so the shared panel suite
(test_panel_variety) stays as it was. The no-repeat memory picks a kind, style and density per subject from the recent
history; the scene-graph writer takes a model's pick only when it passes the
engine's own checks; the judge scores a picture and marks a blank or an alike one down. The two engine kinds added
after T-6855 (isometric, mechanism) draw real pictures; the art card that draws the engine takes its subject from its
own slots."""
import fcntl
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = os.path.join(os.path.dirname(HERE), "cards")
CARDS_LIB = os.path.join(CARDS, "_lib")
REPO = os.path.dirname(os.path.dirname(HERE))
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


class VarietyEdgesFollowUp(unittest.TestCase):
    """T-6518 (the open T-8861 review findings): the ring is safe at its edges."""

    def test_recent_of_zero_is_empty(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            for s in SUBJECTS[:3]:
                variety.remember(path, variety.pick(s, []))
            self.assertEqual(variety.recent(path, 0), [])
            self.assertEqual(len(variety.recent(path, 2)), 2)
            self.assertEqual(len(variety.recent(path)), 3)

    def test_a_record_after_a_ring_with_no_final_newline_stays_a_whole_line(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            os.makedirs(os.path.dirname(path))
            with open(path, "w", encoding="utf-8") as f:  # another tool's last write was cut before its newline
                f.write(json.dumps({"kind": "flow", "style": "paper", "density": 3}))
            variety.remember(path, variety.pick("harbour", []))
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertEqual([json.loads(ln)["kind"] for ln in lines][0], "flow")
            self.assertEqual(len(variety.recent(path)), 2)

    def test_a_whitespace_only_subject_picks_without_raising(self):
        for s in ("", " ", "  \t\n "):
            p = variety.pick(s)
            self.assertIn(p["kind"], artkit.ENGINE_KINDS, repr(s))
            self.assertEqual(p, variety.pick(" "), repr(s))  # one fallback subject, so one pick
            self.assertEqual(variety.writer(s)["source"], "deterministic")

    def test_remember_waits_for_a_lock_another_writer_holds(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            os.makedirs(os.path.dirname(path))
            fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
            self.addCleanup(os.close, fd)
            fcntl.flock(fd, fcntl.LOCK_EX)  # a trim by another writer is under way
            t = threading.Thread(target=variety.remember, args=(path, variety.pick("harbour", [])))
            t.start()
            t.join(0.4)
            self.assertTrue(t.is_alive(), "a writer must wait for the lock, not append through a trim")
            fcntl.flock(fd, fcntl.LOCK_UN)
            t.join(10)
            self.assertFalse(t.is_alive())
            self.assertEqual(len(variety.recent(path)), 1)

    def test_a_trim_keeps_the_lines_other_writers_append(self):
        with tempfile.TemporaryDirectory() as repo:
            path = variety.memory_path(repo)
            per, writers = 60, 4  # 240 records: well past 4 * WINDOW, so trims run while the others append

            def write(n):
                for i in range(per):
                    variety.remember(path, {"kind": f"t{n}", "style": f"i{i}", "density": 3})
            threads = [threading.Thread(target=write, args=(n,)) for n in range(writers)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(60)
            with open(path, encoding="utf-8") as f:
                rows = [json.loads(ln) for ln in f.read().splitlines()]  # a torn line would raise
            self.assertLessEqual(len(rows), 4 * variety.WINDOW)
            for n in range(writers):
                mine = [int(r["style"][1:]) for r in rows if r["kind"] == f"t{n}"]
                self.assertEqual(mine, list(range(mine[0], per)) if mine else [], f"thread {n} lost an append")


class ProducerWiring(unittest.TestCase):
    """T-6518: choose(root, subject) is the one call a producer makes."""

    def test_two_calls_for_one_subject_in_one_repo_draw_different_picks(self):
        with tempfile.TemporaryDirectory() as repo:
            a = variety.choose(repo, "harbour at dusk")
            b = variety.choose(repo, "harbour at dusk")
            self.assertNotEqual(a["sig"], b["sig"])
            got = variety.recent(variety.memory_path(repo))
            self.assertEqual([r["sig"] for r in got], [a["sig"], b["sig"]])

    def test_a_repo_with_no_memory_draws_what_pick_draws(self):
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            for s in SUBJECTS[:4]:
                self.assertEqual(variety.choose(one, s), variety.pick(s))
                os.remove(variety.memory_path(one))
            self.assertEqual(variety.choose(two, "harbour at dusk"), variety.choose(one, "harbour at dusk"))

    def test_the_memory_is_per_repo(self):
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            variety.choose(one, "harbour at dusk")
            self.assertFalse(os.path.exists(variety.memory_path(two)))
            self.assertEqual(variety.choose(two, "harbour at dusk"), variety.pick("harbour at dusk"))

    def test_a_memory_that_cannot_be_written_still_gives_the_deterministic_pick(self):
        with tempfile.TemporaryDirectory() as repo:
            elsewhere = os.path.join(repo, "elsewhere")
            os.makedirs(elsewhere)
            os.symlink(elsewhere, os.path.join(repo, ".sampo"))  # remember refuses a symlinked .sampo
            self.assertEqual(variety.choose(repo, "harbour"), variety.pick("harbour"))
            self.assertEqual(os.listdir(elsewhere), [])

    def test_clean_drops_what_is_not_a_pick(self):
        good = {"kind": "flow", "style": "paper", "density": 3}
        self.assertEqual(variety.clean([1, "x", None, {"kind": ["a"], "style": "s"}, good]), [good])
        self.assertEqual(variety.clean("not a list"), [])
        self.assertEqual(variety.clean(None), [])


def _stub_card(cards_dir, name, gen, **spec):
    d = os.path.join(cards_dir, name)
    os.makedirs(d)
    body = {"name": name, "purpose": f"{name}: write one picture's signature", "examples": ["draw a picture"],
            "kind": "py", "deterministic": True, "creates": ["$out"],
            "inputs": {"type": "object", "additionalProperties": False, "required": ["out", "subject"],
                       "properties": {"out": {"type": "string", "format": "newpath"},
                                      "subject": {"type": "string", "maxLength": 80}}}, **spec}
    for fn, text in (("card.json", json.dumps(body)), ("gen.py", gen), ("check.py", "")):
        with open(os.path.join(d, fn), "w", encoding="utf-8") as f:
            f.write(text)
    return name


PICTURE_GEN = '''import json, os, sys
import variety
d = json.load(sys.stdin)
p = variety.pick(d["inputs"]["subject"], d["recent"])
os.makedirs(os.path.dirname(d["inputs"]["out"]), exist_ok=True)
with open(d["inputs"]["out"], "w") as f:
    f.write(p["sig"])
print(json.dumps({"pick": p}))
'''
PLAIN_GEN = '''import json, os, sys
d = json.load(sys.stdin)
os.makedirs(os.path.dirname(d["inputs"]["out"]), exist_ok=True)
with open(d["inputs"]["out"], "w") as f:
    f.write(str("recent" in d))
'''


class RunnerPassesRecent(SampoTestCase):
    """T-6518: the card runner (outside the jail) reads and writes the repo's memory; the card only sees the picks."""

    def setUp(self):
        super().setUp()
        from sampo import callcards
        self.cc = callcards
        if not callcards.confinement()[0]:
            self.skipTest("no confinement on this machine: calls refuse")
        self.cards_dir = os.path.join(self.tmp, "cards")
        os.makedirs(self.cards_dir)
        env = mock.patch.dict(os.environ, {"SAMPO_CALLCARDS": self.cards_dir, "FOREMAN_NO_LOCAL_MODELS": "1"})
        env.start()
        self.addCleanup(env.stop)
        self.path = variety.memory_path(self.repo)

    def read(self, rel):
        with open(os.path.join(self.repo, rel), encoding="utf-8") as f:
            return f.read()

    def test_the_second_call_for_the_same_inputs_draws_another_picture(self):
        name = _stub_card(self.cards_dir, "pic-one", PICTURE_GEN, picture=True)
        ins = {"out": "img/p.txt", "subject": "harbour at dusk"}
        first = self.cc.call(name, ins, self.repo, record=False)
        self.assertTrue(first["ok"], first)
        self.assertEqual(self.read("img/p.txt"), variety.pick("harbour at dusk")["sig"])  # no memory: pick(subject)
        self.assertEqual(len(variety.recent(self.path)), 1)
        os.remove(os.path.join(self.repo, "img", "p.txt"))
        second = self.cc.call(name, ins, self.repo, record=False)
        self.assertTrue(second["ok"], second)
        self.assertFalse(second["cached"], "the cache key holds the recent picks: one picture twice is not a hit")
        self.assertNotEqual(self.read("img/p.txt"), variety.pick("harbour at dusk")["sig"])
        self.assertEqual([r["sig"] for r in variety.recent(self.path)][1], self.read("img/p.txt"))

    def test_the_same_recent_picks_hit_the_cache_and_are_remembered_again(self):
        name = _stub_card(self.cards_dir, "pic-two", PICTURE_GEN, picture=True)
        ins = {"out": "img/p.txt", "subject": "harbour at dusk"}
        self.cc.call(name, ins, self.repo, record=False)
        want = self.read("img/p.txt")
        os.remove(os.path.join(self.repo, "img", "p.txt"))
        os.remove(self.path)  # the same (empty) memory: the same key
        again = self.cc.call(name, ins, self.repo, record=False)
        self.assertTrue(again["cached"], again)
        self.assertEqual(self.read("img/p.txt"), want)
        self.assertEqual([r["sig"] for r in variety.recent(self.path)], [want])

    def test_a_card_without_the_flag_is_unchanged(self):
        name = _stub_card(self.cards_dir, "pic-plain", PLAIN_GEN)
        r = self.cc.call(name, {"out": "img/q.txt", "subject": "x"}, self.repo, record=False)
        self.assertTrue(r["ok"], r)
        self.assertEqual(self.read("img/q.txt"), "False")  # the payload has no recent key
        self.assertFalse(os.path.exists(self.path))
        self.assertNotIn("pick", r)

    def test_a_card_that_prints_no_pick_still_applies_and_remembers_nothing(self):
        gen = PICTURE_GEN.replace("print(json.dumps({\"pick\": p}))", "print('done')")
        name = _stub_card(self.cards_dir, "pic-quiet", gen, picture=True)
        r = self.cc.call(name, {"out": "img/r.txt", "subject": "x"}, self.repo, record=False)
        self.assertTrue(r["ok"], r)
        self.assertFalse(os.path.exists(self.path))

    def test_a_failed_call_remembers_nothing(self):
        name = _stub_card(self.cards_dir, "pic-bad", PICTURE_GEN + "sys.exit(3)\n", picture=True)
        r = self.cc.call(name, {"out": "img/s.txt", "subject": "x"}, self.repo, record=False)
        self.assertFalse(r["ok"], r)
        self.assertFalse(os.path.exists(self.path))

    def test_a_picture_flag_that_is_not_a_boolean_breaks_the_card(self):
        _stub_card(self.cards_dir, "pic-odd", PICTURE_GEN, picture="yes")
        found, broken = self.cc.cards(self.repo)
        self.assertNotIn("pic-odd", found)
        self.assertIn("picture", broken["pic-odd"])


def run_card(card, inputs, recent=None):
    """(the pick the card reports, {scheme: svg text}, the check's return code and stderr) for one run of a card's gen.py
    as the runner makes it: the payload on stdin, cwd a scratch folder, the shared helpers on the path."""
    payload = {"inputs": dict(inputs, out="pic")}
    if recent is not None:
        payload["recent"] = recent
    env = dict(os.environ, PYTHONPATH=CARDS_LIB)
    with tempfile.TemporaryDirectory() as work:
        run = subprocess.run([sys.executable, os.path.join(CARDS, card, "gen.py")], input=json.dumps(payload),
                             text=True, cwd=work, env=env, capture_output=True, timeout=120)
        assert run.returncode == 0, run.stderr
        svgs = {}
        for scheme in ("dark", "light"):
            with open(os.path.join(work, f"pic-{scheme}.svg"), encoding="utf-8") as f:
                svgs[scheme] = f.read()
        pick = json.loads(run.stdout.strip().splitlines()[-1])["pick"]
        chk = subprocess.run([sys.executable, os.path.join(CARDS, card, "check.py")],
                             input=json.dumps({"inputs": payload["inputs"]}), text=True, cwd=work, env=env,
                             capture_output=True, timeout=120)
        return pick, svgs, (chk.returncode, chk.stderr)


class CardsAvoidRecent(unittest.TestCase):
    """T-6518: art_main and card_main use the picks the runner passes."""

    def test_art_abstract_engine_draws_another_kind_the_second_time(self):
        ins = {"title": "Harbour", "subject": "harbour at dusk", "composition": "engine", "seed": 1}
        first, svgs, _ = run_card("art-abstract", ins)
        self.assertEqual(first["kind"], variety.pick("harbour at dusk")["kind"])  # no memory: what pick draws
        second, svgs2, _ = run_card("art-abstract", ins, recent=[first])
        self.assertNotEqual(second["kind"], first["kind"])
        self.assertNotEqual(svgs["dark"], svgs2["dark"])
        T = artkit.theme(second["style"], "dark")
        body, _ = artkit.engine_body(second["kind"], "harbour at dusk 1", T, density=3)
        self.assertIn(body, svgs2["dark"])
        for scheme in svgs2:
            self.assertEqual(artkit.source_problems(svgs2[scheme].encode()), [], scheme)

    def test_art_abstract_and_landscape_draw_another_style_the_second_time(self):
        for card, ins in (("art-abstract", {"title": "Orbits", "composition": "orbits"}),
                          ("art-landscape", {"title": "Hills at dusk", "time": "dusk"})):
            first, svgs, _ = run_card(card, ins)
            self.assertEqual(first["style"], "board", card)  # no memory: the card's default
            second, svgs2, _ = run_card(card, ins, recent=[first])
            self.assertNotEqual(second["style"], first["style"], card)
            self.assertNotEqual(svgs["dark"], svgs2["dark"], card)
            for scheme in svgs2:
                self.assertEqual(artkit.source_problems(svgs2[scheme].encode()), [], (card, scheme))

    def test_a_style_the_caller_names_is_kept(self):
        ins = {"title": "Orbits", "composition": "orbits", "style": "blueprint"}
        first, _, _ = run_card("art-abstract", ins)
        second, _, _ = run_card("art-abstract", ins, recent=[first])
        self.assertEqual((first["style"], second["style"]), ("blueprint", "blueprint"))

    def test_panel_cards_draw_another_style_the_second_time_and_pass_their_check(self):
        for name in ("arch", "funnel", "radar"):
            ins = {"title": name, "data": json.loads(json.dumps(panelkit.KINDS[name]["sample"]))}
            first, svgs, chk = run_card(f"panel-{name}", ins)
            self.assertEqual((first["kind"], first["style"], chk[0]), (name, "board", 0), chk)
            second, svgs2, chk2 = run_card(f"panel-{name}", ins, recent=[first])
            self.assertNotEqual(second["style"], first["style"], name)
            self.assertNotEqual(svgs["dark"], svgs2["dark"], name)
            self.assertEqual(chk2[0], 0, chk2[1])

    def test_a_recent_that_is_not_picks_does_not_break_a_card(self):
        junk = [1, "x", None, {"kind": ["a"], "style": 3}, {"kind": "flow"}]
        pick, _, _ = run_card("art-abstract", {"title": "T", "composition": "engine"}, recent=junk)
        self.assertEqual(pick["kind"], variety.pick("T")["kind"])

    def test_every_art_and_panel_card_sets_the_picture_flag_and_no_other_does(self):
        flagged, plain = [], []
        for d in sorted(os.listdir(CARDS)):
            path = os.path.join(CARDS, d, "card.json")
            if not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as f:
                (flagged if json.load(f).get("picture") is True else plain).append(d)
        want = sorted(["art-abstract", "art-landscape"] + [f"panel-{k}" for k in panelkit.KINDS])
        self.assertEqual(flagged, want)
        self.assertEqual([p for p in plain if p.startswith(("art-", "panel-"))], [])
        for k in panelkit.KINDS:  # the generator of the panel card.json files says it too
            self.assertIs(panelkit.card_json(k)["picture"], True, k)


class VarietyDocsNameProducers(unittest.TestCase):
    def read(self, rel):
        with open(os.path.join(REPO, rel), encoding="utf-8") as f:
            return f.read()

    def test_capabilities_names_the_no_repeat_memory_and_what_stays_outside_it(self):
        text = self.read("docs/capabilities.md")
        self.assertIn("no-repeat", text.lower())
        for word in ("art-abstract", "art-landscape", "panel", "model-written", "pages", "decks", "logos"):
            self.assertIn(word, text, word)

    def test_the_map_names_the_layer_its_entry_points_and_the_producers_left_out(self):
        text = self.read("docs/map/files-lib-2.md")
        for word in ("variety", "choose", "art_main", "card_main", "picture", "model-written"):
            self.assertIn(word, text, word)


class BlankPictureRefused(unittest.TestCase):  # T-12698: the parent's judge refuses a blank SVG before it lands
    def test_a_blank_svg_is_refused_and_a_drawn_one_passes(self):
        from sampo import callcards
        blank = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400"><rect width="640" height="400"/></svg>'
        reason = callcards._blank_picture({"art-dark.svg": blank.encode()})
        self.assertIn("art-dark.svg is a blank picture", reason)
        drawn = draw(artkit.ENGINE_KINDS[0], SUBJECTS[0]).encode()
        self.assertIsNone(callcards._blank_picture({"art-dark.svg": drawn}), "a drawn picture is not blank")
        self.assertIsNone(callcards._blank_picture({"notes.txt": b"no picture here"}))


if __name__ == "__main__":
    unittest.main()
