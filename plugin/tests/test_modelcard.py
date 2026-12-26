"""T-5134, T-5137: the model-tags card and `sampo models tag`. The card reads a model's own card (the README its makers
publish) and answers the jobs it was built for (purposes), the jobs it is weak at (avoid) and the sampling its makers ask
for (body); its output schema is over models.PURPOSES and its checker holds each sampling number to a number the card
text says. `models tag NAME FILE` writes the answer into that profile of models.json, keeping every other key, and models.route
then leaves a job off the profiles whose avoid names it. `models tag` with no NAME lists each profile's tags and exits 1
when a local one has none. A stub model stands in for the server: no network."""
# map-links: plugin/lib/sampo/modelcard.py plugin/lib/sampo/models.py plugin/lib/sampo/modelup.py
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)

from sampo import callcards, modelcard, models, modelup

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "model_cards")
CARD_DIR = os.path.join(os.path.dirname(__file__), "..", "cards", "model-tags")
CODER = {"purposes": ["tools", "structured", "agent"], "avoid": ["reasoning", "text"],
         "body": {"temperature": 0.2, "top_p": 0.95, "top_k": 40, "repeat_penalty": 1.05}}
THINKER = {"purposes": ["reasoning", "text"], "avoid": ["tools"], "body": {"temperature": 0.6, "top_p": 0.95}}
STUB = {"coder-7b.md": CODER, "thinker-9b.md": THINKER}
confined = unittest.skipUnless(callcards.confinement()[0], "no confinement on this machine: cards refuse to run")


def text_of(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as f:
        return f.read()


class Env(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.home, self.state = os.path.join(self.tmp, "home"), os.path.join(self.tmp, "state")
        os.makedirs(self.home)
        os.makedirs(self.state)
        env = mock.patch.dict(os.environ, {"FOREMAN_HOME": self.home, "FOREMAN_STATE": self.state,
                                           "FOREMAN_NO_LOCAL_MODELS": "1"})
        env.start()
        self.addCleanup(env.stop)
        self.path = os.path.join(self.home, "models.json")

    def write(self, profiles):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"default": "a", "profiles": profiles}, f)

    def read(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)


class Card(Env):
    def test_the_cards_purposes_are_models_purposes(self):
        with open(os.path.join(CARD_DIR, "card.json"), encoding="utf-8") as f:
            spec = json.load(f)
        props = spec["output"]["properties"]
        self.assertEqual(tuple(props["purposes"]["items"]["enum"]), models.PURPOSES)
        self.assertEqual(tuple(props["avoid"]["items"]["enum"]), models.PURPOSES)
        self.assertEqual((spec["name"], spec["kind"], spec.get("read")), ("model-tags", "model", True))

    def test_model_tagging_is_explicit_and_does_not_compete_with_repo_tasks(self):
        card = callcards.cards()[0]["model-tags"]
        self.assertEqual(callcards._fit_counts(".", {"model-tags": card}, ["README.md", "NOTES.txt"]), [])

    def test_the_cards_own_cases_pass(self):
        found, broken = callcards.cards()
        self.assertIn("model-tags", found, broken)
        self.assertEqual([x for x in callcards.run_tests(found["model-tags"]) if x[1]], [])

    @confined
    def test_each_fixture_card_gives_purposes_body_and_avoid_that_pass(self):
        for name, want in STUB.items():
            with self.subTest(name):
                facts, why = modelcard.tags(text_of(name), reply=json.dumps(want))
                self.assertIsNone(why)
                self.assertEqual(facts, want)
                self.assertTrue(set(facts["purposes"]) | set(facts["avoid"]) <= set(models.PURPOSES))

    @confined
    def test_the_models_prose_around_its_json_is_ignored(self):
        facts, why = modelcard.tags(text_of("thinker-9b.md"), reply="Here you go:\n" + json.dumps(THINKER) + "\nDone.")
        self.assertEqual((facts, why), (THINKER, None))

    @confined
    def test_a_number_stated_for_another_setting_is_refused(self):
        facts, why = modelcard.tags(text_of("coder-7b.md"), reply=json.dumps(dict(CODER, body={"temperature": 0.95})))
        self.assertIsNone(facts)
        self.assertIn("temperature", why)

    @confined
    def test_an_unknown_purpose_is_refused(self):
        for field in ("purposes", "avoid"):
            with self.subTest(field):
                facts, why = modelcard.tags(text_of("coder-7b.md"), reply=json.dumps(dict(CODER, **{field: ["tools", "poetry"]})))
                self.assertIsNone(facts)
                self.assertIn("poetry", why)

    @confined
    def test_a_purpose_in_both_lists_is_refused(self):
        facts, why = modelcard.tags(text_of("coder-7b.md"), reply=json.dumps(dict(CODER, avoid=["tools"])))
        self.assertIsNone(facts)
        self.assertIn("tools", why)
        self.assertIn("both", why)

    @confined
    def test_a_sampling_number_the_card_never_says_is_refused(self):
        facts, why = modelcard.tags(text_of("coder-7b.md"), reply=json.dumps(dict(CODER, body={"temperature": 0.7})))
        self.assertIsNone(facts)
        self.assertIn("0.7", why)

    @confined
    def test_a_sampling_key_the_schema_does_not_name_is_refused(self):
        facts, why = modelcard.tags(text_of("coder-7b.md"), reply=json.dumps(dict(CODER, body={"max_tokens": 40})))
        self.assertIsNone(facts)
        self.assertIn("max_tokens", why)

    @confined
    def test_a_reply_that_is_not_json_is_refused(self):
        facts, why = modelcard.tags(text_of("coder-7b.md"), reply="it is a coder")
        self.assertIsNone(facts)
        self.assertIn("JSON", why)

    def test_a_card_that_is_not_text_or_is_empty_is_refused_before_a_model_is_asked(self):
        with mock.patch.object(callcards, "_ask", side_effect=AssertionError("asked")):
            for bad in ("", "   \n", None, 5):
                facts, why = modelcard.tags(bad)
                self.assertIsNone(facts, repr(bad))
                self.assertTrue(why, repr(bad))

    @confined
    def test_a_long_card_is_cut_to_what_a_local_model_reads(self):
        reply = {"text": json.dumps(THINKER), "model": "stub", "usage": {}}
        with mock.patch.object(callcards, "_ask", autospec=True, return_value=reply) as ask:
            facts, why = modelcard.tags(text_of("thinker-9b.md") + "x" * 200_000)
        self.assertEqual((facts, why), (THINKER, None))
        ask.assert_called_once()
        prompt = ask.call_args.args[1]
        self.assertLess(len(prompt), callcards.PROMPT_CAP)
        self.assertIn("temperature=0.6", prompt)

    @confined
    def test_the_model_is_asked_through_the_cards_own_call(self):
        reply = {"text": json.dumps(CODER), "model": "stub", "usage": {}}
        with mock.patch.object(callcards, "_ask", autospec=True, return_value=reply) as ask:
            facts, why = modelcard.tags(text_of("coder-7b.md"))
        self.assertEqual((facts, why), (CODER, None))
        ask.assert_called_once()
        card, prompt = ask.call_args.args
        self.assertEqual(card["name"], "model-tags")
        self.assertIsNone(ask.call_args.kwargs["pinned"], "ordinary tagging uses no exam profile")
        self.assertGreater(ask.call_args.kwargs["budget"], 0)
        self.assertIn("temperature=0.2", prompt, "the card's text is in the prompt")


class Models(Env):
    def test_purposes_are_the_ten_jobs_in_order(self):
        self.assertEqual(models.PURPOSES, ("tools", "structured", "agent", "3d-scenes", "text", "reasoning",
                                          "code", "embeddings", "vision", "long-context"))

    def test_avoid_is_checked_like_purposes(self):
        for bad in ("tools", [], [""], ["a", 5]):
            with self.subTest(bad=bad), self.assertRaises(models.ModelError):
                models._profile("x", {"model": "a", "avoid": bad}, "t")
        self.assertEqual(models._profile("x", {"model": "a", "avoid": ["tools"]}, "t")["avoid"], ["tools"])
        self.assertNotIn("avoid", models._profile("x", {"model": "a"}, "t"))

    def test_route_leaves_a_job_off_the_profiles_whose_avoid_names_it(self):
        plain, coder, thinker = {"name": "p"}, {"name": "c", "avoid": ["reasoning"]}, {"name": "t", "avoid": ["tools"]}
        order = [coder, thinker, plain]
        self.assertEqual(models.route(order, "reasoning"), [thinker, plain])
        self.assertEqual(models.route(order, "tools"), [coder, plain])
        self.assertEqual(models.route(order, "text"), [coder, thinker, plain], "no one avoids it")
        self.assertEqual(models.route([coder], "reasoning"), [], "every profile avoids the job: none, never one that does")

    def test_complete_refuses_an_avoided_profile_that_names_no_job_or_an_unknown_one(self):
        # T-6666 adversary: a call with no purpose used to reach a profile whose avoid lists a job; no network here
        coder = {"name": "c", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "m", "avoid": ["reasoning"]}
        msgs = [{"role": "user", "content": "hi"}]
        for kw in ({}, {"purpose": None}, {"purpose": "Reasoning"}, {"deterministic": True}):
            with self.subTest(kw=kw), self.assertRaisesRegex(models.ModelError, "avoid"):  # not a connection error
                models.complete(coder, msgs, **kw)

    def test_route_still_sends_a_job_to_the_profiles_made_for_it(self):
        lfm, plain = {"name": "l", "purposes": ["tools"], "avoid": ["text"]}, {"name": "p"}
        self.assertEqual(models.route([lfm, plain], "tools"), [lfm])
        self.assertEqual(models.route([lfm, plain], "text"), [plain])
        self.assertEqual(models.route([lfm, plain], None), [plain])


class Apply(Env):
    P = {"kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "coder:7b", "context": 32768, "tools": True,
         "slots": 2, "small": True}

    def setUp(self):
        super().setUp()
        self.write({"a": dict(self.P), "b": dict(self.P, model="thinker:9b", base_url="https://api.example.com/v1",
                                                 key_env="X_KEY", body={"options": {"num_ctx": 8192}})})

    def test_the_answer_is_written_into_that_profile_and_route_reads_it(self):
        modelcard.apply("a", CODER)
        got = self.read()
        self.assertEqual({k: got["profiles"]["a"][k] for k in ("purposes", "avoid", "body")},
                         {"purposes": CODER["purposes"], "avoid": CODER["avoid"], "body": CODER["body"]})
        self.assertEqual(got["default"], "a")
        profs = [p for _, p in sorted(models._config()[1].items())]
        self.assertEqual([p["name"] for p in models.route(profs, "reasoning")], ["b"])
        self.assertEqual([p["name"] for p in models.route(profs, "tools")], ["a", "b"][:1])

    def test_the_profiles_other_keys_and_the_other_profile_are_kept(self):
        modelcard.apply("a", CODER)
        got = self.read()["profiles"]
        self.assertEqual({k: v for k, v in got["a"].items() if k in self.P}, self.P)
        self.assertEqual(got["b"], self.read()["profiles"]["b"])
        self.assertEqual(got["b"]["body"], {"options": {"num_ctx": 8192}})
        self.assertNotIn("purposes", got["b"])

    def test_a_body_already_there_keeps_the_keys_the_answer_does_not_name(self):
        modelcard.apply("b", THINKER)
        self.assertEqual(self.read()["profiles"]["b"]["body"],
                         {"options": {"num_ctx": 8192}, "temperature": 0.6, "top_p": 0.95})

    def test_an_answer_with_nothing_to_avoid_drops_a_stale_avoid(self):
        modelcard.apply("a", CODER)
        modelcard.apply("a", dict(CODER, avoid=[]))
        self.assertNotIn("avoid", self.read()["profiles"]["a"])

    def test_an_unknown_profile_is_refused_and_the_file_is_not_touched(self):
        before = Path(self.path).read_text(encoding="utf-8")
        with self.assertRaises(models.ModelError) as e:
            modelcard.apply("c", CODER)
        self.assertIn("c", str(e.exception))
        self.assertIn("a, b", str(e.exception), "the profiles there are named")
        self.assertEqual(Path(self.path).read_text(encoding="utf-8"), before)

    def test_an_answer_that_is_not_the_cards_shape_is_refused_and_the_file_is_not_touched(self):
        before = Path(self.path).read_text(encoding="utf-8")
        for bad in (dict(CODER, purposes=["poetry"]), dict(CODER, purposes=[]), dict(CODER, avoid=["tools"]),
                    dict(CODER, body=[1]), {"purposes": ["tools"]}, None):
            with self.subTest(bad=bad), self.assertRaises(models.ModelError):
                modelcard.apply("a", bad)
        self.assertEqual(Path(self.path).read_text(encoding="utf-8"), before)

    def test_other_settings_writers_preserve_tags_and_refuse_broken_config(self):
        modelcard.apply("a", CODER)
        modelup._put("pin", "a")
        self.assertEqual(self.read()["profiles"]["a"]["avoid"], CODER["avoid"])
        Path(self.path).write_text("{broken")
        with self.assertRaises(models.ModelError):
            modelup._put("pin", "b")
        self.assertEqual(Path(self.path).read_text(), "{broken")

    def test_apply_wont_widen_a_private_file_or_follow_a_link(self):
        self.write({"a": self.P})
        os.chmod(self.path, 0o600)
        modelcard.apply("a", CODER)
        self.assertEqual(os.stat(self.path).st_mode & 0o777, 0o600)
        os.rename(self.path, self.path + ".original")
        os.symlink(self.path + ".original", self.path)
        with self.assertRaises(models.ModelError):
            modelcard.apply("a", CODER)
        self.assertTrue(os.path.islink(self.path))

    def test_direct_apply_rejects_bad_sampling_and_duplicate_jobs(self):
        self.write({"a": self.P})
        before = self.read()
        for facts in (dict(CODER, body={"temperature": float("nan")}), dict(CODER, body={"top_p": 2}),
                      dict(CODER, body={"top_k": 1.5}), dict(CODER, purposes=["agent", "agent"])):
            with self.assertRaises(models.ModelError):
                modelcard.apply("a", facts)
        self.assertEqual(self.read(), before)

    def test_no_models_json_is_refused(self):
        os.remove(self.path)
        with self.assertRaises(models.ModelError) as e:
            modelcard.apply("a", CODER)
        self.assertIn("models.json", str(e.exception))
        self.assertFalse(os.path.exists(self.path), "no file is made")

    def test_an_unreadable_models_json_is_refused(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{not json")
        with self.assertRaises(models.ModelError):
            modelcard.apply("a", CODER)
        self.assertEqual(Path(self.path).read_text(encoding="utf-8"), "{not json")


class Verb(Env):
    """sampo models tag NAME FILE, and sampo models tag."""
    P = Apply.P

    def setUp(self):
        super().setUp()
        self.write({"a": dict(self.P), "b": dict(self.P, base_url="https://api.example.com/v1", key_env="X_KEY")})
        self.card = os.path.join(self.tmp, "coder-7b.md")
        with open(self.card, "w", encoding="utf-8") as f:
            f.write(text_of("coder-7b.md"))

    def run_(self, *words):
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                modelup.cmd_models(argparse.Namespace(words=list(words), codex=False))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def ask(self, reply):
        return mock.patch.object(callcards, "_ask", autospec=True,
                                 return_value={"text": reply, "model": "stub", "usage": {}})

    @confined
    def test_an_edit_during_inference_prevents_publication(self):
        def changed(text):
            self.write({"a": dict(self.P, model="replacement")})
            return CODER, None
        with mock.patch.object(modelcard, "tags", side_effect=changed):
            code, _, err = self.run_("tag", "a", self.card)
        self.assertIn("changed", err)
        self.assertNotEqual(code, 0)
        self.assertNotIn("purposes", self.read()["profiles"]["a"])

    @confined
    def test_tag_writes_the_answer_into_the_profile(self):
        with self.ask(json.dumps(CODER)):
            code, out, err = self.run_("tag", "a", self.card)
        self.assertEqual((code, err), (0, ""), out)
        a = self.read()["profiles"]["a"]
        self.assertEqual((a["purposes"], a["avoid"], a["body"]), (CODER["purposes"], CODER["avoid"], CODER["body"]))
        self.assertEqual({k: a[k] for k in self.P}, self.P)
        self.assertIn("tools", out)
        self.assertIn("reasoning", out)

    @confined
    def test_tag_with_an_unknown_profile_exits_2_and_asks_no_model(self):
        with mock.patch.object(callcards, "_ask", side_effect=AssertionError("asked")):
            code, out, err = self.run_("tag", "zzz", self.card)
        self.assertEqual(code, 2)
        self.assertIn("zzz", err)
        self.assertIn("a, b", err)
        self.assertNotIn("purposes", self.read()["profiles"]["a"])

    def test_tag_with_a_file_that_is_not_there_exits_2_and_writes_nothing(self):
        code, out, err = self.run_("tag", "a", os.path.join(self.tmp, "no-such.md"))
        self.assertEqual(code, 2)
        self.assertIn("no-such.md", err)
        self.assertNotIn("purposes", self.read()["profiles"]["a"])

    def test_tag_with_a_name_and_no_file_or_too_many_words_exits_2(self):
        for words in (("tag", "a"), ("tag", "a", self.card, "extra")):
            with self.subTest(words=words):
                code, out, err = self.run_(*words)
                self.assertEqual(code, 2)
                self.assertIn("tag", err)

    @confined
    def test_a_refused_answer_exits_1_and_writes_nothing(self):
        with self.ask(json.dumps(dict(CODER, purposes=["poetry"]))):
            code, out, err = self.run_("tag", "a", self.card)
        self.assertEqual(code, 1)
        self.assertIn("poetry", err)
        self.assertNotIn("purposes", self.read()["profiles"]["a"])

    def test_with_no_local_model_to_ask_it_exits_1_and_writes_nothing(self):
        code, out, err = self.run_("tag", "a", self.card)
        self.assertEqual(code, 1)
        self.assertNotIn("purposes", self.read()["profiles"]["a"])

    def test_the_listing_names_each_profile_with_its_purposes_and_avoid(self):
        modelcard.apply("a", CODER)
        modelcard.apply("b", THINKER)
        code, out, err = self.run_("tag")
        self.assertEqual(code, 0, out + err)
        line = {ln.split()[0]: ln for ln in out.splitlines() if ln.strip()}
        self.assertIn("tools, structured, agent", line["a"])
        self.assertIn("reasoning, text", line["a"], "avoid")
        self.assertIn("reasoning, text", line["b"])
        self.assertIn("tools", line["b"])

    def test_the_listing_exits_1_when_a_local_profile_has_none(self):
        modelcard.apply("b", THINKER)  # b is remote, a is local and untagged
        code, out, err = self.run_("tag")
        self.assertEqual(code, 1)
        self.assertIn("a", out)
        self.assertIn("none", out)
        self.assertIn("a", err, "the untagged local profile is named")

    def test_the_listing_does_not_fail_for_an_untagged_remote_profile(self):
        modelcard.apply("a", CODER)
        code, out, err = self.run_("tag")
        self.assertEqual(code, 0)
        self.assertIn("b", out)

    def test_the_listing_with_no_profiles_says_so(self):
        os.remove(self.path)
        code, out, err = self.run_("tag")
        self.assertEqual(code, 0)
        self.assertIn("no profile", out)

    def test_the_usage_and_typo_lines_name_tag(self):
        code, out, err = self.run_("bogus")
        self.assertEqual(code, 2)
        self.assertIn("tag", err)


if __name__ == "__main__":
    unittest.main()
