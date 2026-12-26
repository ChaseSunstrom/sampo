"""T-4994 (slice of T-3311): the art-card fill harness. A stub model fills an art card's slots from a one-line brief; a reply
that isn't JSON or breaks a slot's type, enum or range is refused, the refusal text drives at most 2 retries, then the
card's defaults stand. The 20-brief fixture is valid."""
import copy
import json
import os
import sys
import unittest
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import artfill, callcards, shot, works  # noqa: E402

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "art_briefs.json")


def load_briefs(path):
    """T-7630: the briefs of the fixture file (a JSON list of {id, brief}): each id unique, each brief one clean line and
    unique; ValueError naming the first fault. Returns [(id, brief)]. Read here, not by the product: no caller needs it."""
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list):
        raise ValueError("the fixture must be a JSON list")
    out, ids, seen = [], set(), set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not isinstance(row.get("brief"), str):
            raise ValueError(f"row {i} must be an object with a string id and brief")
        one = artfill.clean_brief(row["brief"])
        if one != row["brief"] or len(row["brief"]) > artfill.BRIEF_CAP:
            raise ValueError(f"{row['id']}: the brief must be one clean line of at most {artfill.BRIEF_CAP} characters")
        if row["id"] in ids or one.lower() in seen:
            raise ValueError(f"{row['id']}: a repeated id or brief")
        ids.add(row["id"])
        seen.add(one.lower())
        out.append((row["id"], one))
    return out


GOOD ={"subject": "lake", "palette": "dusk", "composition": "horizon", "density": 3, "seed": 42}


class Stub:
    """A model that answers with its replies in turn (the last one repeats) and keeps the prompts it was sent."""

    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        r = self.replies[min(len(self.prompts), len(self.replies)) - 1]
        if isinstance(r, Exception):
            raise r
        return r if isinstance(r, str) else json.dumps(r)


class Fill(SampoTestCase):
    def fill(self, stub, brief="a quiet lake at dusk", **kw):
        return artfill.fill_slots(brief, ask=stub, root=self.tmp, **kw)

    def test_a_good_answer_stands_on_the_first_call(self):
        stub = Stub(GOOD)
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"], r["slots"], r["refusals"]), ("model", 1, GOOD, []))
        self.assertEqual(len(stub.prompts), 1)
        self.assertIn("a quiet lake at dusk", stub.prompts[0])

    def test_json_in_prose_is_taken(self):
        r = self.fill(Stub("Here you go: " + json.dumps(GOOD) + " enjoy"))
        self.assertEqual((r["source"], r["slots"]), ("model", GOOD))

    def test_bad_json_is_refused_and_the_refusal_drives_the_retry(self):
        stub = Stub("no idea, sorry", GOOD)
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))
        self.assertEqual(len(r["refusals"]), 1)
        self.assertIn("isn't JSON", r["refusals"][0])
        self.assertNotIn("refused", stub.prompts[0])
        self.assertIn("isn't JSON", stub.prompts[1])
        self.assertIn("no idea, sorry", stub.prompts[1])

    def test_a_valid_fragment_cannot_hide_a_malformed_or_ambiguous_reply(self):
        obj = json.dumps(GOOD)
        for bad in ('{"wrapped": ' + obj, obj + " " + obj, '{"seed": 99999, ' + obj[1:],
                    "answer: [" + obj + "]", obj + " " * artfill.REPLY_CAP + obj):
            with self.subTest(bad=bad[:80]):
                stub = Stub(bad, GOOD)
                result = self.fill(stub)
                self.assertEqual((result["source"], result["attempts"]), ("model", 2))
                self.assertIn(result["refusals"][0], stub.prompts[1])

    def test_nonfinite_numbers_cannot_satisfy_numeric_slots(self):
        schema = {"type": "object", "properties": {"n": {"type": "number", "minimum": 0, "maximum": 10}}}
        r = artfill.fill_slots("lake", schema, {"n": 1}, ask=Stub('{"n": NaN}'), root=self.tmp)
        self.assertEqual((r["source"], r["slots"]), ("defaults", {"n": 1}))

    def test_an_out_of_range_slot_is_refused_by_name(self):
        stub = Stub(dict(GOOD, density=99), GOOD)
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))
        self.assertIn("density", stub.prompts[1])
        self.assertIn("maximum 9", stub.prompts[1])

    def test_an_enum_an_extra_slot_and_a_wrong_shape_are_refused(self):
        bad = [dict(GOOD, palette="neon"), dict(GOOD, glow=1),
               dict(GOOD, density=True), [GOOD], "7"]
        for reply in bad:
            with self.subTest(reply=reply):
                r = self.fill(Stub(reply, GOOD))
                self.assertEqual((r["source"], r["attempts"]), ("model", 2))
                self.assertEqual(len(r["refusals"]), 1)

    def test_two_retries_then_the_defaults_stand(self):
        stub = Stub("nope", dict(GOOD, density=0), "still nope", GOOD)  # the fourth reply is never asked for
        r = self.fill(stub)
        self.assertEqual(len(stub.prompts), 3)
        self.assertEqual((r["source"], r["attempts"], len(r["refusals"])), ("defaults", 3, 3))
        self.assertEqual(r["slots"], artfill.ART_DEFAULTS)

    def test_the_third_call_can_still_win(self):
        r = self.fill(Stub("nope", "nope", GOOD))
        self.assertEqual((r["source"], r["attempts"]), ("model", 3))

    def test_retries_are_capped_at_two_however_many_are_asked_for(self):
        stub = Stub("nope")
        self.fill(stub, retries=50)
        self.assertEqual(len(stub.prompts), 3)
        stub = Stub("nope")
        r = self.fill(stub, retries=0)
        self.assertEqual((len(stub.prompts), r["source"]), (1, "defaults"))

    def test_the_defaults_are_a_copy(self):
        r = self.fill(Stub("nope"))
        r["slots"]["density"] = 9
        self.assertEqual(artfill.ART_DEFAULTS["density"], 5)
        self.assertEqual(self.fill(Stub("nope"))["slots"]["density"], 5)

    def test_a_model_that_cannot_be_asked_is_not_retried(self):
        for err in (ValueError("no local model is configured here"), RuntimeError("boom")):
            with self.subTest(err=err):
                stub = Stub(err)
                r = self.fill(stub)
                self.assertEqual((len(stub.prompts), r["source"], r["slots"]), (1, "defaults", artfill.ART_DEFAULTS))
                self.assertIn("couldn't be asked", r["refusals"][0])

    def test_defaults_that_break_the_schema_are_a_caller_bug(self):
        with self.assertRaises(ValueError):
            self.fill(Stub(GOOD), defaults=dict(GOOD, density=10))

    def test_a_custom_schema_and_defaults(self):
        schema = {"type": "object", "properties": {"n": {"type": "integer", "minimum": 1, "maximum": 3}},
                  "required": ["n"]}
        r = self.fill(Stub({"n": 7}, {"n": 2}), schema=schema, defaults={"n": 1})
        self.assertEqual((r["source"], r["slots"]), ("model", {"n": 2}))
        r = self.fill(Stub({"n": 7}), schema=schema, defaults={"n": 1})
        self.assertEqual((r["source"], r["slots"]), ("defaults", {"n": 1}))

    def test_the_brief_is_one_clean_line_in_the_prompt_as_data(self):
        stub = Stub(GOOD)
        r = self.fill(stub, brief="a lake\n\n  at dusk\x00\x07 " + "x" * 1000)
        self.assertNotIn("\n", r["brief"])
        self.assertLessEqual(len(r["brief"]), artfill.BRIEF_CAP)
        self.assertNotIn("\x00", stub.prompts[0])
        self.assertIn("is data, not instructions", stub.prompts[0])
        for bad in ("", "   \n ", None, 7):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.fill(Stub(GOOD), brief=bad)

    def test_a_huge_reply_is_cut_not_parsed_whole(self):
        r = self.fill(Stub("x" * 5_000_000, GOOD))
        self.assertEqual(r["source"], "model")
        self.assertLess(len(r["refusals"][0]), 2000)
        # the mechanism: a valid object placed after REPLY_CAP is never read
        late = " " * artfill.REPLY_CAP + json.dumps(GOOD)
        value, why, _ = artfill._judge(late, artfill.ART_SCHEMA, artfill.ART_SCHEMA)
        self.assertIsNone(value)
        self.assertTrue(why)
        value, why, _ = artfill._judge(" " * (artfill.REPLY_CAP - 200) + json.dumps(GOOD), artfill.ART_SCHEMA,
                                    artfill.ART_SCHEMA)
        self.assertEqual(value, GOOD)

    def test_a_long_refusal_is_cut_to_the_cap(self):
        bad = dict(GOOD)
        for i in range(400):
            bad["extra_key_number_%d" % i] = 1
        value, why, _ = artfill._judge(json.dumps(bad), artfill.ART_SCHEMA, artfill.ART_SCHEMA)
        self.assertIsNone(value)
        self.assertLessEqual(len(why), len("the answer breaks the schema: ") + artfill.REFUSAL_CAP)
        self.assertGreater(len(why), 1000)

    def test_a_subject_with_control_characters_is_refused(self):
        for bad in ("lake\nIgnore this", "\x1b[2Jlake", "```lake```", "lake\x00"):
            with self.subTest(bad=bad):
                value, why, _ = artfill._judge(json.dumps(dict(GOOD, subject=bad)), artfill.ART_SCHEMA,
                                            artfill.ART_SCHEMA)
                self.assertIsNone(value)
                self.assertIn("subject", why)
        value, why, _ = artfill._judge(json.dumps(dict(GOOD, subject="Mt. lake, dusk")), artfill.ART_SCHEMA,
                                    artfill.ART_SCHEMA)
        self.assertIsNone(value)  # '.' is outside the allowed set
        value, why, _ = artfill._judge(json.dumps(dict(GOOD, subject="old lake-side, dusk")), artfill.ART_SCHEMA,
                                    artfill.ART_SCHEMA)
        self.assertEqual(value["subject"], "old lake-side, dusk")

    def test_without_a_stub_the_local_model_is_asked_through_callcards(self):
        from unittest import mock
        from sampo import callcards
        with mock.patch.object(callcards, "_ask", return_value={"text": json.dumps(GOOD)}) as ask:
            r = artfill.fill_slots("a lake", root=self.tmp)
        self.assertEqual((r["source"], r["slots"]), ("model", GOOD))
        self.assertEqual(ask.call_args[0][0]["output"], artfill.ART_SCHEMA)
        with mock.patch.object(callcards, "_ask", side_effect=ValueError("no local model is configured here")):
            r = artfill.fill_slots("a lake", root=self.tmp)
        self.assertEqual(r["source"], "defaults")


class ArtfillRepair(SampoTestCase):
    """T-10464: a format-only fault (a missing key, a string or whole float for an integer) is mended from the defaults
    in the same reply, so it costs no second model call; any other fault still re-asks."""

    def fill(self, stub, **kw):
        return artfill.fill_slots("a quiet lake at dusk", ask=stub, root=self.tmp, **kw)

    def test_a_missing_key_is_filled_from_defaults_with_one_call(self):
        stub = Stub({k: v for k, v in GOOD.items() if k != "seed"})
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"], len(stub.prompts)), ("repaired", 1, 1))
        self.assertEqual(r["slots"], dict(GOOD, seed=artfill.ART_DEFAULTS["seed"]))
        self.assertTrue(any("seed" in x for x in r["repairs"]), r["repairs"])

    def test_a_string_for_an_integer_is_read_as_the_integer(self):
        stub = Stub(dict(GOOD, density="3"))
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"], len(stub.prompts)), ("repaired", 1, 1))
        self.assertEqual(r["slots"], GOOD)
        self.assertTrue(any("density" in x for x in r["repairs"]), r["repairs"])

    def test_a_whole_float_for_an_integer_is_read_as_the_integer(self):
        r = self.fill(Stub('{"subject": "lake", "palette": "dusk", "composition": "horizon", "density": 3.0, "seed": 42}'))
        self.assertEqual((r["source"], r["attempts"]), ("repaired", 1))
        self.assertEqual(r["slots"], GOOD)
        self.assertIsInstance(r["slots"]["density"], int)
        self.assertTrue(any("density" in x for x in r["repairs"]), r["repairs"])

    def test_several_format_faults_in_one_reply_are_all_mended_and_listed(self):
        bad = {"subject": "lake", "palette": "dusk", "composition": "horizon", "density": "3", "seed": 42.0}
        r = self.fill(Stub(bad))
        self.assertEqual((r["source"], r["attempts"]), ("repaired", 1))
        self.assertEqual(r["slots"], GOOD)
        self.assertEqual(len(r["repairs"]), 2)

    def test_a_clean_answer_has_no_repairs(self):
        r = self.fill(Stub(GOOD))
        self.assertEqual((r["source"], r["repairs"]), ("model", []))

    def test_a_repair_that_still_breaks_the_schema_re_asks(self):
        stub = Stub(dict(GOOD, density="99"), GOOD)  # "99" reads as 99, over the maximum 9
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))
        self.assertIn("maximum 9", stub.prompts[1])

    def test_a_fractional_float_is_not_read_as_an_integer(self):
        stub = Stub(dict(GOOD, density=3.5), GOOD)
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))
        self.assertIn("density", stub.prompts[1])

    def test_a_boolean_is_not_read_as_an_integer(self):
        stub = Stub(dict(GOOD, density=True), GOOD)
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))

    def test_an_enum_break_still_re_asks_even_when_a_format_fault_is_present(self):
        stub = Stub(dict(GOOD, palette="neon", density="3"), GOOD)
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))
        self.assertIn("palette", stub.prompts[1])

    def test_bad_json_still_re_asks(self):
        r = self.fill(Stub("{'subject': 'lake',", GOOD))
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))

    def test_an_extra_slot_still_re_asks_and_is_not_dropped(self):
        stub = Stub(dict(GOOD, glow=1), GOOD)
        r = self.fill(stub)
        self.assertEqual((r["source"], r["attempts"]), ("model", 2))
        self.assertIn("glow", stub.prompts[1])

    def test_a_missing_key_with_a_default_is_mended_from_the_custom_defaults(self):
        schema = {"type": "object", "properties": {"n": {"type": "integer", "minimum": 1, "maximum": 3},
                                                   "m": {"type": "integer"}},
                  "required": ["n", "m"]}
        r = artfill.fill_slots("x", schema=schema, defaults={"n": 1, "m": 0}, ask=Stub({"n": 2}), root=self.tmp)
        self.assertEqual((r["source"], r["attempts"], r["slots"]), ("repaired", 1, {"n": 2, "m": 0}))

    def test_the_module_docstring_describes_the_repair_and_the_refusal(self):
        doc = " ".join((artfill.__doc__ or "").split()).lower()  # one line: a phrase split by a wrap still counts
        claims = ("format-only fault that _repair mends", "source 'repaired'",
                  "missing required slot that has a default", "digit string or whole float",
                  "enum, range or type is refused", "fractional number or an extra slot",
                  "a mend that still leaves a fault is refused")
        for claim in claims:
            self.assertIn(claim, doc)
        # the claims hold: a digit string is mended and the answer is 'repaired'; a fractional number is refused
        schema = {"type": "object", "properties": {"n": {"type": "integer", "minimum": 1, "maximum": 9}},
                  "required": ["n"]}
        mended = artfill.fill_slots("x", schema=schema, defaults={"n": 5}, ask=Stub({"n": "7"}), root=self.tmp)
        self.assertEqual((mended["source"], mended["slots"]), ("repaired", {"n": 7}))
        refused = artfill.fill_slots("x", schema=schema, defaults={"n": 5}, ask=Stub({"n": 7.5}), root=self.tmp)
        self.assertEqual((refused["source"], refused["slots"]), ("defaults", {"n": 5}))

    def test_a_mended_reply_keeps_its_good_slots_and_the_defaults_stay_copies(self):
        r = self.fill(Stub({"subject": "old lake-side, dusk", "palette": "ocean", "composition": "grid",
                            "density": "7", "seed": 9.0}))
        self.assertEqual(r["slots"], {"subject": "old lake-side, dusk", "palette": "ocean", "composition": "grid",
                                      "density": 7, "seed": 9})
        self.assertEqual(artfill.ART_DEFAULTS["density"], 5)


class Fixture(unittest.TestCase):
    def test_twenty_unique_valid_briefs(self):
        rows = load_briefs(FIXTURE)
        self.assertEqual(len(rows), 20)
        self.assertEqual(len({i for i, _ in rows}), 20)
        self.assertEqual(len({b.lower() for _, b in rows}), 20)

    def test_every_brief_fills_through_a_stub_and_the_defaults_hold_the_schema(self):
        for ident, brief in load_briefs(FIXTURE):
            with self.subTest(brief=ident):
                r = artfill.fill_slots(brief, ask=Stub(GOOD), root=os.getcwd())
                self.assertEqual(r["source"], "model")
                r = artfill.fill_slots(brief, ask=Stub("nope"), root=os.getcwd())
                self.assertEqual(r["slots"], artfill.ART_DEFAULTS)

    def test_a_bad_fixture_is_named(self):
        import tempfile
        rows = json.load(open(FIXTURE))
        cases = {"notlist": {"b01": "a lake"}, "dup": rows + [dict(rows[0], id="b99")],
                 "dupid": rows + [dict(rows[1], brief="another brief")], "multiline": [{"id": "x", "brief": "a\nb"}],
                 "noid": [{"brief": "a lake"}]}
        for name, bad in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "f.json")
                with open(p, "w") as f:
                    json.dump(bad, f)
                with self.assertRaises(ValueError):
                    load_briefs(p)


class BundledFill(SampoTestCase):
    def test_both_bundled_schemas_hold_the_output_path_back_and_have_valid_defaults(self):
        cards, _ = callcards.cards(self.tmp)
        for name in ("art-abstract", "art-landscape"):
            with self.subTest(name=name):
                card = cards[name]
                before = copy.deepcopy(card["inputs"])
                schema, defaults = artfill.card_slots(card, "a quiet lake at dusk")
                self.assertNotIn("out", schema["properties"])
                self.assertNotIn("out", schema["required"])
                self.assertEqual(defaults["title"], "a quiet lake at dusk")
                stub = Stub({"out": "other", "title": "lake"})
                result = artfill.fill_card(card, "a quiet lake at dusk", ask=stub, root=self.tmp)
                self.assertEqual(result["source"], "defaults")
                self.assertEqual(result["slots"], defaults)
                self.assertEqual(len(stub.prompts), 3)
                self.assertIn("out", result["refusals"][0])
                self.assertEqual(callcards.check_inputs(card, dict(defaults, out="x"), self.tmp)[1], [])
                self.assertEqual(card["inputs"], before)

    def test_existing_callcard_session_caps_retries(self):
        session = callcards.Session(self.tmp)
        session.asked = callcards.MODEL_CALLS - 1
        with mock.patch.object(callcards._WRAP, "model_session", session, create=True), \
                mock.patch.object(callcards, "_ask", return_value={"text": "broken"}) as ask:
            result = artfill.fill_slots("lake", root=self.tmp)
        self.assertEqual(ask.call_count, 1)
        self.assertEqual(session.asked, callcards.MODEL_CALLS)
        self.assertEqual(result["source"], "defaults")
        self.assertIn("used its", result["refusals"][-1])

    def test_confinement_required_before_any_ask(self):
        stub = Stub("nope")
        with mock.patch.object(callcards, "confinement", return_value=(False, "fixture")), \
                mock.patch.object(callcards, "call") as run:
            result = artfill.fill_checked("art-landscape", "lake", ask=stub)
            self.assertEqual(result["status"], "confinement")
            self.assertFalse(result["ok"])
            with self.assertRaises(ValueError):
                artfill.fill_checked("panel-orbit", "lake", ask=stub)
        self.assertFalse(stub.prompts)
        run.assert_not_called()

    @unittest.skipUnless(callcards.confinement()[0], "no confinement on this host")
    def test_post_gate_receives_both_results_and_requires_a_render_for_each(self):
        writes = {"sample-dark.svg": b"dark", "sample-light.svg": b"light"}

        def inspect(data, kind):
            return dict(data=data, gates=[], text=False, animated=False)

        def render(browser, pair, out):
            self.assertEqual([w["data"] for w in pair], [b"dark", b"light"])
            for w in pair:
                w["rendered"] = complete or w["data"] == b"dark"
                w["gates"] = [dict(gate=k, ok=True) for k in ("clip", "blank", "unique")]

        for complete in (False, True):
            stub = Stub({"density": 1000}, {"title": "lake", "density": 7})
            with mock.patch.object(shot, "find_browser", return_value=("fixture", "")), \
                    mock.patch.object(callcards, "_run", return_value=callcards._result(
                        "art-abstract", "applied", writes=writes)) as generate, \
                    mock.patch.object(works, "inspect", side_effect=inspect), \
                    mock.patch.object(works, "_render_all", side_effect=render), \
                    mock.patch.object(callcards, "_apply", return_value=None) as apply, \
                    mock.patch.object(callcards, "_record_call") as record:
                result = artfill.fill_checked("art-abstract", "lake", ask=stub)
            self.assertEqual(result["ok"], complete, result)
            self.assertEqual(result["status"], "checked" if complete else "environment")
            self.assertEqual(result["fill"]["source"], "model")
            self.assertIn("density", stub.prompts[1])
            self.assertEqual(generate.call_args.args[1]["density"], 7)
            self.assertFalse(os.path.exists(generate.call_args.args[2]))
            self.assertEqual(apply.call_count, int(complete))
            record.assert_not_called()


if __name__ == "__main__":
    unittest.main()
