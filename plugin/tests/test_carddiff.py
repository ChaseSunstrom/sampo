"""T-5136. The second generator gets a specification, never the incumbent implementation or cases."""
# map-links: plugin/lib/sampo/carddiff.py plugin/lib/sampo/callcards.py
import json
import os
from pathlib import Path
from unittest import mock

from test_callcards import Base, UPPER, confined
from sampo import callcards as cc, carddiff, core, models


SLUG = """import json, sys
x = json.load(sys.stdin)["inputs"]["text"]
print(json.dumps("-".join(x.lower().split())))
"""
CHECK = """import json, sys
x = json.load(sys.stdin)
assert x["facts"] == "-".join(x["inputs"]["text"].lower().split())
"""


class Differential(Base):
    def slug(self, name, wrong=False):
        gen = SLUG.replace('"-".join', '"_".join') if wrong else SLUG
        check = CHECK.replace('"-".join', '"_".join') if wrong else CHECK
        self.card(name, gen=gen, check=check, read=True, files=[], purpose="Slugify text with lowercase and hyphens",
                  examples=["nimbus slugify text"], inputs={"type": "object", "required": ["text"],
                  "properties": {"text": {"type": "string", "minLength": 1}}},
                  tests=[{"inputs": {"text": "Fixture"}, "expect": "facts", "facts": "fixture"}])
        return cc.cards()[0][name]

    @confined
    def test_shared_wrong_rule_fails_on_a_schema_probe_and_cannot_win_top_one(self):
        wrong, right = self.slug("nimbus-slugify", True), self.slug("simple-slug")
        self.assertTrue(all(not failures for _, failures in cc.run_tests(wrong)))
        writer = mock.Mock(return_value=SLUG)
        bad = carddiff.run(wrong, writer)
        self.assertEqual(bad["status"], "provisional")
        self.assertEqual(bad["cases"], 1)
        self.assertGreater(bad["generated"], 0)
        self.assertEqual(bad["reason"], "disagreement")
        spec = writer.call_args.args[0]
        self.assertEqual(set(spec), {"name", "purpose", "inputs", "read", "files", "creates"})
        self.assertNotIn("Fixture", str(spec))
        again = carddiff.run(wrong, lambda _: SLUG.replace('"-".join', '"_".join'))
        self.assertEqual(again, bad, "a second draw cannot erase a discrepancy")
        good = carddiff.run(right, writer)
        self.assertEqual(good["status"], "proven")
        self.assertGreater(good["generated"], 0)
        query = "nimbus slugify text"
        self.assertEqual(cc.rank(query, 1)[0][1]["name"], wrong["name"])
        self.assertEqual(cc.pick(query, 1)["cards"][0]["name"], right["name"])
        self.assertEqual([x["name"] for x in cc.pick(query)["cards"][:2]], [right["name"], wrong["name"]])
        with mock.patch.object(cc, "_held_back", return_value={right["name"]}):
            self.assertEqual(cc.pick(query, 1)["cards"][0]["name"], wrong["name"])
        stored = cc._offer_state("provisional.json", {})
        self.assertNotIn("Fixture", str(stored))
        self.assertNotIn("import json", str(stored))
        self.assertEqual(stored[wrong["name"]]["digest"], wrong["digest"])

    @confined
    def test_a_reference_fact_settles_a_writer_that_disagrees_only_on_the_reference(self):  # T-4926
        odd = SLUG.replace('print(json.dumps("-".join(x.lower().split())))',
                           'print(json.dumps("odd" if x == "Fixture" else "-".join(x.lower().split())))')
        self.assertEqual(carddiff.run(self.slug("simple-slug"), lambda _: odd)["status"], "proven",
                         "the card matches the reference fact, so the writer's answer there does not hold it")
        self.assertEqual(carddiff.run(self.slug("nimbus-slugify", True), lambda _: odd)["status"], "provisional",
                         "a generated probe has no reference and still holds a wrong card")

    @confined
    def test_a_reference_fact_does_not_settle_a_writer_whose_facts_match_and_whose_writes_differ(self):  # T-4926 review
        # The second writer has the card's facts everywhere and one extra write, only at the reference input. The
        # reference cannot settle a write difference, so the proof is withheld. Runs are faked: the writes are the point.
        card = self.slug("simple-slug")
        def run_in(cd, inputs, *_a, **_k):
            text = inputs["text"]
            writes = ["stray.txt"] if cd["dir"] != card["dir"] and text == "Fixture" else []
            return {"ok": True, "status": "facts", "facts": "-".join(text.lower().split()), "writes": writes}
        with mock.patch.object(cc, "_run_in", side_effect=run_in):
            self.assertEqual(carddiff.run(card, lambda _: SLUG)["status"], "provisional",
                             "the reference facts agree with the writer: its differing writes are not settled")

    @confined
    def test_failing_tests_and_a_writer_without_valid_output_cannot_prove_anything(self):
        card = self.slug("a-slug")
        with mock.patch.object(cc, "run_tests", return_value=[("fixture", ["wrong"])]):
            writer = mock.Mock()
            self.assertEqual(carddiff.run(card, writer)["status"], "provisional")
            writer.assert_not_called()
        self.assertEqual(carddiff.run(card, lambda _: "not python !")["status"], "provisional")
        Path(card["dir"], "gen.py").write_text(SLUG + "# source changed\n")
        with self.assertRaises(ValueError):
            carddiff.run(card, lambda _: SLUG)

    @confined
    def test_writes_are_compared_in_scratch_and_never_applied_to_the_project(self):
        self.card("upper-check", tests=[{"files": {"a.txt": "small"}, "inputs": {"path": "a.txt"},
                                        "after": {"a.txt": "SMALL"}}])
        card = cc.cards()[0]["upper-check"]
        self.assertEqual(carddiff.run(card, lambda _: UPPER)["status"], "proven")
        self.assertEqual(carddiff.run(card, lambda _: "pass")["status"], "provisional")
        self.assertEqual(self.read("a.txt"), "hello world\n")

    def test_confinement_is_mandatory_and_no_unverified_input_counts_as_proof(self):
        card = self.slug("blocked-slug")
        writer = mock.Mock()
        with mock.patch.object(cc, "confinement", return_value=(False, "unavailable")):
            self.assertEqual(carddiff.run(card, writer)["status"], "provisional")
        writer.assert_not_called()

    @confined
    def test_verify_verb_marks_a_wrong_card_provisional_and_pick_offers_the_proven_card_first(self):  # T-4316
        import argparse
        import contextlib
        import io
        wrong, right = self.slug("nimbus-slugify", True), self.slug("simple-slug")

        def verify(name, model="local-writer", js=False):
            args = argparse.Namespace(action="verify", name=name, rest=[], json=js, model=model)
            out = io.StringIO()
            with mock.patch.object(carddiff, "write", return_value=SLUG) as writer, contextlib.redirect_stdout(out):
                code = cc.cmd_card(args)
            return code, out.getvalue(), writer
        code, text, writer = verify(wrong["name"])
        self.assertEqual((code, text.strip()), (1, "nimbus-slugify: provisional (disagreement)"))
        self.assertEqual(writer.call_args.args[1], "local-writer", "the named profile is the second writer")
        self.assertEqual(verify(right["name"])[0], 0)
        query = "nimbus slugify text"
        self.assertEqual(cc.pick(query)["cards"][0]["name"], right["name"])
        from sampo import cli
        with self.assertRaises(cli.UsageError):
            verify(right["name"], model="a,b")  # a list of profiles names no writer
        with self.assertRaises(cli.UsageError):
            verify("no-such-card")


class NightSweep(Base):  # T-4926: the comparison ran only when somebody named a card, and nobody did
    slug = Differential.slug

    @confined
    def test_the_night_compares_the_newest_authored_cards_once_and_holds_a_real_disagreement(self):
        import argparse
        import contextlib
        import io
        wrong, right = self.slug("nimbus-slugify", True), self.slug("simple-slug")
        with mock.patch.object(cc, "authored_dir", return_value=os.path.dirname(wrong["dir"])):
            self.assertEqual({x["name"] for x in carddiff.waiting(9)}, {wrong["name"], right["name"]})
            args = argparse.Namespace(action="verify", name=None, rest=[], json=True, model=None)
            out = io.StringIO()
            with mock.patch.object(carddiff, "default_writer", return_value="local-writer"), \
                    mock.patch.object(carddiff, "write", return_value=SLUG), contextlib.redirect_stdout(out):
                self.assertEqual(cc.cmd_card(args), 0)
            got = json.loads(out.getvalue())
            self.assertEqual({n: r["status"] for n, r in got.items()}, {wrong["name"]: "provisional", right["name"]: "proven"})
            self.assertEqual(carddiff.waiting(9), [], "a compared card is not asked about again")

    @confined
    def test_a_second_writer_whose_code_breaks_holds_no_card_back(self):
        card = self.slug("simple-slug")
        with mock.patch.object(cc, "authored_dir", return_value=os.path.dirname(card["dir"])):
            got = carddiff.sweep(lambda spec: "raise SystemExit(3)")
            self.assertEqual(got[card["name"]]["status"], "untested")
            self.assertEqual(carddiff.waiting(9), [])

    def test_the_night_lists_it_only_with_a_local_writer_and_a_card_to_compare(self):
        from sampo import night
        project = core.init_project(self.repo)
        for writer, cards, listed in (("w", ["card"], True), (None, ["card"], False), ("w", [], False)):
            with mock.patch.object(carddiff, "default_writer", return_value=writer), \
                    mock.patch.object(carddiff, "waiting", return_value=cards):
                self.assertEqual("card verify" in [j[0] for j in night.jobs(project)], listed)


class Roles(Base):
    def test_step_probe_and_explicit_writer_send_only_their_jobs(self):
        local = dict(name="local", kind="openai", base_url="http://127.0.0.1:1111/v1", model="local")
        with mock.patch.object(models, "_config", return_value=(None, {"local": local})), \
                mock.patch.object(models, "registry", return_value=[dict(local=True, profile=local)]), \
                mock.patch.object(models, "route", wraps=models.route) as route, \
                mock.patch.object(models, "complete", return_value={"text": SLUG}) as send:
            cc._ask({"output": {}}, "question")
            cc._answering(["local"])
            self.assertEqual(carddiff.write({"name": "slug"}, "local"), SLUG)
            self.assertEqual([x.kwargs["purpose"] for x in send.call_args_list], ["structured", "text", "code"])
            self.assertIn(mock.call("structured", [local]), route.call_args_list)
            self.assertIn(mock.call("code", [local]), route.call_args_list)

    def test_writer_refuses_cloud_price_key_excluded_job_and_pause_before_call(self):
        local = dict(name="local", kind="openai", base_url="http://127.0.0.1:1111/v1", model="local")
        with mock.patch.object(models, "complete") as send:
            for change in ({"price": {"in": 1}}, {"key_env": "KEY"}, {"avoid": ["code"]},
                           {"base_url": "https://example.org"}, {"purposes": ["text"]}, {"cli_fallback": True}):
                with mock.patch.object(models, "_config", return_value=(None, {"local": dict(local, **change)})), \
                        self.assertRaises(models.ModelError):
                    carddiff.write({}, "local")
            with mock.patch.object(core, "panicked", return_value=True), self.assertRaises(core.PolicyError):
                carddiff.write({}, "local")
            send.assert_not_called()
