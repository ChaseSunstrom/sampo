"""T-5331 (slice of T-4339, Depth): a setup is one generation process (k, share, caps_max, stage_model) with an id hashed
from its knobs and its parent. Variants change one knob to a neighbouring allowed value and never repeat a known setup;
an unknown knob or a value outside its allowed values is refused; adopt makes a setup the live process of a level as a
kalevala act whose undo restores the parent; live reads it back (the defaults when none); history gives the spans in order."""
# map-links: plugin/lib/sampo/kalevala_setups.py
import os
import unittest

from helpers import CLEAN_READER, ForemanTestCase
from sampo import core as c
from sampo import kalevala
from sampo import kalevala_setups as ks


def setUpModule():
    os.environ["PATH"] = CLEAN_READER + os.pathsep + os.environ["PATH"]


def tearDownModule():
    os.environ["PATH"] = os.environ["PATH"].replace(CLEAN_READER + os.pathsep, "", 1)


MID = {"k": 4, "share": 0.3, "caps_max": 30, "stage_model": "sonnet"}


class Knobs(unittest.TestCase):
    def test_id_is_stable_by_knob_content_and_parent(self):
        a = ks.make({"k": 4, "share": 0.3})
        b = ks.make({"share": 0.3, "k": 4})  # key order does not matter
        self.assertEqual(a["id"], b["id"])
        self.assertNotEqual(a["id"], ks.make({"k": 4, "share": 0.4})["id"])
        self.assertNotEqual(a["id"], ks.make({"k": 4, "share": 0.3}, parent="abc123")["id"])

    def test_missing_knobs_take_the_defaults(self):
        s = ks.make({})
        self.assertEqual(s["knobs"], ks.DEFAULTS)
        self.assertIsNone(s["parent"])
        self.assertEqual(ks.DEFAULTS["caps_max"], kalevala.CAPS_MAX)

    def test_unknown_knob_is_refused(self):
        with self.assertRaises(ValueError):
            ks.make({"bogus": 1})

    def test_value_outside_its_allowed_values_is_refused(self):
        for bad in ({"k": 7}, {"k": 0}, {"k": True}, {"share": 0.9}, {"caps_max": 0},
                    {"stage_model": "gpt"}, {"k": "4"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ks.make(bad)

    def test_variants_change_one_knob_to_a_neighbour(self):
        s = ks.make(MID)
        vs = ks.variants(s)
        self.assertEqual(len(vs), 8)  # two neighbours for each of the four knobs
        for v in vs:
            changed = [n for n in ks.KNOBS if v["knobs"][n] != s["knobs"][n]]
            self.assertEqual(len(changed), 1, v)
            n = changed[0]
            allowed = ks.KNOBS[n]
            self.assertEqual(abs(allowed.index(v["knobs"][n]) - allowed.index(s["knobs"][n])), 1)

    def test_variants_point_at_their_parent(self):
        s = ks.make(MID)
        self.assertTrue(all(v["parent"] == s["id"] for v in ks.variants(s)))

    def test_edge_value_has_only_the_neighbour_inside_the_range(self):
        s = ks.make({"k": 1, "share": 0.5, "caps_max": 10, "stage_model": "haiku"})
        vs = ks.variants(s)
        self.assertEqual(len(vs), 4)  # k 1 -> 2, share 0.5 -> 0.4, caps_max 10 -> 20, stage_model haiku -> sonnet
        self.assertNotIn(0, [v["knobs"]["k"] for v in vs])

    def test_variants_never_repeat_a_known_setup(self):
        s = ks.make(MID)
        twin = ks.make(dict(MID, k=5))  # a known setup that is also one step from s
        vs = ks.variants(s, known=[twin])
        self.assertEqual(len(vs), 7)
        self.assertNotIn(twin["knobs"], [v["knobs"] for v in vs])
        self.assertEqual(len(ks.variants(s, known=[s])), 8)  # s itself is never one of its own variants

    def test_tampered_setup_is_refused_by_check(self):
        s = dict(ks.make(MID), knobs=dict(MID, k=9))
        with self.assertRaises(ValueError):
            ks.check(s)


    def test_float_knob_and_extra_keys_are_not_canonical(self):
        s = ks.make(MID)
        with self.assertRaises(ValueError):
            ks.check(dict(s, knobs=dict(MID, k=5.0)))  # 5.0 == 5 in Python, but not the stored form
        self.assertEqual(set(ks.check(dict(s, extra="x"))), {"id", "parent", "knobs"})


class Live(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo, create=False)
        self.defaults = ks.make({})

    def test_live_gives_the_defaults_when_none(self):
        lv = ks.live(self.p, 2)
        self.assertEqual(lv["id"], self.defaults["id"])
        self.assertEqual(lv["knobs"], ks.DEFAULTS)
        self.assertEqual(ks.history(self.p, 2), [])

    def test_adopt_makes_it_live_as_an_act(self):
        s = ks.variants(self.defaults)[0]
        act = ks.adopt(self.p, 2, s, reason="beat the defaults")
        self.assertEqual(ks.live(self.p, 2)["id"], s["id"])
        self.assertEqual(ks.live(self.p, 2)["knobs"], s["knobs"])
        self.assertEqual(act["act"], "setup")
        self.assertTrue(act["undo"])
        self.assertIn(act["id"], [a.get("id") for a in kalevala.acts(self.p)])

    def test_undo_restores_the_parent_and_appends_its_span(self):
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason="first")
        s2 = ks.variants(s1)[0]
        ks.adopt(self.p, 2, s2, reason="second")
        ks.undo(self.p, 2)
        self.assertEqual(ks.live(self.p, 2)["id"], s1["id"])
        spans = ks.history(self.p, 2)
        self.assertEqual(len(spans), 3)
        self.assertTrue(spans[-1]["undo"])
        ks.undo(self.p, 2)
        self.assertEqual(ks.live(self.p, 2)["id"], self.defaults["id"])
        self.assertEqual(len(ks.history(self.p, 2)), 4)

    def test_undo_with_nothing_adopted_is_refused(self):
        with self.assertRaises(ValueError):
            ks.undo(self.p, 2)

    def test_undo_verb_restores_the_parent_and_prints_it(self):  # T-4339: `sampo kalevala undo --level N`
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason="first")
        r = self.fm("kalevala", "undo", "--level", "2")
        self.assertIn(self.defaults["id"], r.stdout)
        self.assertEqual(ks.live(self.p, 2)["id"], self.defaults["id"])
        self.assertIn("sampo kalevala undo --level 2", ks.UNDO_LINE.format(level=2))

    def test_undo_verb_without_a_level_is_refused(self):  # T-4339: the level is named, never guessed
        r = self.fm("kalevala", "undo", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("needs the level", r.stderr + r.stdout)

    def test_adopt_refuses_a_setup_that_is_not_a_child_of_the_live_one(self):
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason="first")
        stray = ks.variants(ks.make({"k": 6}))[0]  # its parent is not s1
        with self.assertRaises(ValueError):
            ks.adopt(self.p, 2, stray, reason="stray")
        self.assertEqual(ks.live(self.p, 2)["id"], s1["id"])

    def test_adopt_refuses_tampered_knobs(self):
        s = dict(ks.variants(self.defaults)[0])
        s["knobs"] = dict(s["knobs"], share=0.9)
        with self.assertRaises(ValueError):
            ks.adopt(self.p, 2, s, reason="bad")
        self.assertEqual(ks.live(self.p, 2)["id"], self.defaults["id"])

    def test_history_gives_the_spans_in_order(self):
        s1 = ks.variants(self.defaults)[0]
        s2 = ks.variants(s1)[0]
        ks.adopt(self.p, 2, s1, reason="a")
        ks.adopt(self.p, 2, s2, reason="b")
        self.assertEqual([sp["setup"]["id"] for sp in ks.history(self.p, 2)], [s1["id"], s2["id"]])
        ats = [sp["at"] for sp in ks.history(self.p, 2)]
        self.assertEqual(ats, sorted(ats))

    def test_levels_keep_their_own_live_setup(self):
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason="a")
        self.assertEqual(ks.live(self.p, 3)["id"], self.defaults["id"])
        self.assertEqual(ks.history(self.p, 3), [])

    def test_known_lists_every_setup_adopted_at_a_level(self):
        s1 = ks.variants(self.defaults)[0]
        s2 = ks.variants(s1)[0]
        ks.adopt(self.p, 2, s1, reason="a")
        ks.adopt(self.p, 2, s2, reason="b")
        self.assertEqual({s["id"] for s in ks.known(self.p, 2)}, {s1["id"], s2["id"]})

    def test_undo_back_to_the_defaults_then_refused(self):
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason="first")
        ks.undo(self.p, 2)
        self.assertEqual(ks.live(self.p, 2)["id"], self.defaults["id"])
        with self.assertRaises(ValueError):
            ks.undo(self.p, 2)

    def test_a_torn_last_line_is_ignored_and_the_next_span_starts_its_own_line(self):
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason="first")
        with open(ks._path(self.p), "a", encoding="utf-8") as f:
            f.write('{"level": 2, "setu')  # a crash mid-append
        self.assertEqual(ks.live(self.p, 2)["id"], s1["id"])
        s2 = ks.variants(s1)[0]
        ks.adopt(self.p, 2, s2, reason="second")
        self.assertEqual([sp["setup"]["id"] for sp in ks.history(self.p, 2)], [s1["id"], s2["id"]])

    def test_a_bad_line_that_is_not_the_last_is_refused(self):
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason="first")
        with open(ks._path(self.p), "a", encoding="utf-8") as f:
            f.write("not json\n")
            f.write('{"level": 2}\n')
        with self.assertRaises(ValueError):
            ks.live(self.p, 2)

    def test_reason_is_redacted_before_it_is_written(self):
        token = "sk-ant-api03-" + "A" * 30  # pragma: allowlist secret (fake test fixture)
        self.assertNotEqual(c.redact(token), token)  # the redactor knows this shape
        s1 = ks.variants(self.defaults)[0]
        ks.adopt(self.p, 2, s1, reason=f"beat it with {token}")
        with open(ks._path(self.p), encoding="utf-8") as f:
            self.assertNotIn(token, f.read())
