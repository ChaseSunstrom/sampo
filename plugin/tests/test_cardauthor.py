"""T-4838 (T-3157 part 4): the calling-card authoring loop: a writer drafts a card for a request, local models first,
and the draft joins the store only when its own tests pass in the confined runner."""
import json
import os
import sys
import unittest
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import callcards, cardauthor  # noqa: E402
from sampo import core as c  # noqa: E402

confined = unittest.skipUnless(callcards.confinement()[0], "no confinement on this machine: cards don't run")

GEN = ("from cardkit import emit, read_input, source\n"
       "inp = read_input()[\"inputs\"]\n"
       "emit({\"path\": inp[\"path\"], \"words\": len(source(inp[\"path\"]).split())})\n")
CHECK = ("from cardkit import fail, read_input, source\n"
         "inp = read_input()\n"
         "f = inp[\"facts\"]\n"
         "if not isinstance(f, dict) or f.get(\"words\") != len(source(inp[\"inputs\"][\"path\"]).split()):\n"
         "    fail(\"the word count is wrong: \" + repr(f)[:80])\n")
CARD = {"name": "count-words", "kind": "py", "read": True, "deterministic": True,
        "purpose": "Count the words in a text file, split on whitespace.",
        "examples": ["how many words are in notes.txt", "count the words of a file", "word count of the readme"],
        "inputs": {"type": "object", "required": ["path"],
                   "properties": {"path": {"type": "string", "format": "path", "description": "the text file"}}},
        "files": ["$path"]}
TESTS = [{"name": "counts", "files": {"a.txt": "one two three\n"}, "inputs": {"path": "a.txt"}, "expect": "facts",
          "facts": {"path": "a.txt", "words": 3}},
         {"name": "a wrong count is refused", "files": {"a.txt": "one two\n"}, "inputs": {"path": "a.txt"},
          "inject_facts": {"path": "a.txt", "words": 9}, "expect": "checker_failed"}]


def reply(card=None, tests=None, **files):
    """A writer's reply: the card's files as one JSON object, in a fence as models often send it."""
    body = {"card.json": card or CARD, "gen.py": GEN, "check.py": CHECK, "tests.json": TESTS if tests is None else tests}
    body.update(files)
    return "Here is the card:\n```json\n" + json.dumps({"files": body}) + "\n```\n"


class Writer:
    """Stands in for the writers: hands out replies in order and keeps each (writer, prompt) it was asked."""

    def __init__(self, *replies):
        self.replies, self.asked = list(replies), []

    def __call__(self, system, prompt, writer, paid):
        self.asked.append((writer, prompt))
        r = self.replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return r, f"{writer}-model"


class Base(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.p = c.init_project(self.repo)
        env = mock.patch.dict(os.environ, {"FOREMAN_NO_LOCAL_MODELS": "1"})
        env.start()
        self.addCleanup(env.stop)

    def request(self, text, **kw):
        os.makedirs(os.path.dirname(callcards.requests_path()), exist_ok=True)
        c.append_line(callcards.requests_path(), json.dumps(dict({"at": c.now(), "text": text}, **kw)))


@confined
class Author(Base):
    def test_onefile_prompt_example_passes_the_actual_gate_and_keeps_the_catalogue(self):
        prompt = cardauthor._prompt({"text": "list words", "why": "repeat request"}, None, ["- existing: purpose"])
        self.assertIn("=== NAME.card.py", cardauthor.SYSTEM)
        self.assertIn("- existing: purpose", prompt)
        self.assertIn("Why it was filed: repeat request", prompt)
        example = prompt[prompt.index("=== "):prompt.index("The catalogue:")]
        self.assertLess(len(cardauthor.SYSTEM + prompt), 5500)
        writer = Writer(example)
        row = cardauthor.author(self.p, {"text": "list words"}, ask=writer, root=self.repo, writer="local")
        self.assertEqual(row["verdict"], "admitted", row)
        self.assertTrue(cardauthor.sealed(row["card"]))
        self.assertEqual(len(writer.asked), 1)

    def test_onefile_writer_follows_the_same_refusal_and_repair_path(self):
        bad = one_file(tests=[TESTS[0], TESTS[0]])
        writer = Writer(bad, one_file())
        row = cardauthor.author(self.p, {"text": "count words"}, ask=writer, root=self.repo, writer="local")
        self.assertEqual((row["verdict"], row["tries"]), ("admitted", 2), row)
        self.assertIn("must refuse", writer.asked[1][1])
        self.assertIn("=== count-words.card.py", writer.asked[1][1])
        self.assertIn("#@ tests.json", writer.asked[1][1])

    def test_author_admits_a_draft_whose_own_tests_pass(self):
        w = Writer(reply())
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo)
        self.assertEqual((r["verdict"], r["card"], r["tries"]), ("admitted", "count-words", 1), r)
        self.assertEqual([x for x, _ in w.asked], ["local"])
        self.assertTrue(os.path.isfile(os.path.join(cardauthor.store(), "count-words", "gen.py")))
        self.assertIn("count-words", callcards.cards(self.repo)[0])  # pick and call see it at once
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("a b c d\n")
        got = callcards.call("count-words", {"path": "notes.txt"}, self.repo, cache=False)
        self.assertEqual(got["facts"], {"path": "notes.txt", "words": 4}, got)
        row = cardauthor.outcomes()[cardauthor.request_id("count the words in a text file")]
        self.assertEqual((row["verdict"], row["card"]), ("admitted", "count-words"))

    def test_author_repairs_from_each_failure_then_falls_back_to_haiku(self):  # T-3156: haiku writes the cards, not sonnet
        w = Writer("not json at all", reply(tests=[TESTS[0], dict(TESTS[0], name="again")]), reply())
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo)
        self.assertEqual(r["verdict"], "admitted", r)
        self.assertEqual([x for x, _ in w.asked], ["local", "local", "haiku"])
        self.assertIn("no JSON object", w.asked[1][1])  # each retry reads why the draft before it failed
        self.assertIn("must refuse", w.asked[2][1])

    def test_author_keeps_a_rejected_request_with_its_reason_and_last_draft(self):
        bad = [dict(TESTS[0], facts={"path": "a.txt", "words": 4}), TESTS[1]]  # the draft's own test is wrong
        w = Writer(reply(tests=bad), reply(tests=bad), reply(tests=bad))
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo)
        self.assertEqual(r["verdict"], "rejected", r)
        self.assertIn("tests: counts", r["reason"])
        self.assertNotIn("count-words", callcards.cards(self.repo)[0])
        self.assertFalse(os.path.exists(os.path.join(cardauthor.store(), "count-words")))
        kept = os.path.join(cardauthor.base(), "rejected", cardauthor.request_id("count the words in a text file"))
        self.assertTrue(os.path.isfile(os.path.join(kept, "card.json")))
        self.assertEqual(cardauthor.outcomes()[r["request"]]["reason"], r["reason"])

    def test_author_takes_a_writers_unfit_verdict_and_keeps_the_last_reply(self):
        w = Writer('{"unfit": "a change to Sampo, not a tool over files"}',
                   '{"unfit": "a change to Sampo, not a tool over files"}')
        r = cardauthor.author(self.p, {"text": "FIX: the gate denied subagents"}, ask=w, root=self.repo)
        self.assertEqual((r["verdict"], r["tries"]), ("unfit", 2), r)  # T-4927: a second writer confirmed the decline
        self.assertEqual([x for x, _ in w.asked], ["local", "haiku"])
        self.assertIn("not a tool over files", r["reason"])
        self.request("FIX: the gate denied subagents")
        self.assertEqual(cardauthor.pending(self.repo), [])
        self.assertEqual(cardauthor.pending(self.repo, retry=True), [])  # --retry re-asks rejected drafts, not these
        w = Writer('{"files": {"card.json": null, "gen.py": null}}', "still nothing")
        r = cardauthor.author(self.p, {"text": "count the words"}, ask=w, root=self.repo, writer="local")
        self.assertIn("card.json is empty", w.asked[1][1])
        kept = os.path.join(cardauthor.base(), "rejected", r["request"], "reply.txt")
        with open(kept, encoding="utf-8") as f:
            self.assertEqual(f.read(), "still nothing")  # the raw reply, to read why a writer fails

    def test_author_takes_a_writers_covered_verdict_naming_a_card_that_does_it(self):
        cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=Writer(reply()), root=self.repo)
        w = Writer("=== covered\ncount-words\n", "=== covered\ncount-words\n")  # T-4927: a second writer confirms
        r = cardauthor.author(self.p, {"text": "how long is this essay in words"}, ask=w, root=self.repo)
        self.assertEqual((r["verdict"], r["card"], r["tries"]), ("covered", "count-words", 2), r)
        self.assertIn("count-words: Count the words", w.asked[0][1])  # the writer sees the catalogue
        self.request("how long is this essay in words")
        self.assertEqual(cardauthor.pending(self.repo, retry=True), [])
        w = Writer("=== covered\nno-such-card\n", "nope")
        r = cardauthor.author(self.p, {"text": "sum a column"}, ask=w, root=self.repo, writer="local")
        self.assertEqual(r["verdict"], "rejected")  # a card that isn't there covers nothing
        self.assertIn("no card named 'no-such-card'", w.asked[1][1])  # and the retry is told so

    def test_a_local_decline_is_not_final_a_second_writer_can_admit_the_card(self):  # T-4927
        w = Writer('{"unfit": "no"}', reply())
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo)
        self.assertEqual((r["verdict"], r["tries"]), ("admitted", 2), r)
        self.assertEqual([x for x, _ in w.asked], ["local", "haiku"])

    def test_a_local_decline_and_a_gate_refusal_by_the_second_writer_is_rejected_not_unfit(self):  # T-4927
        w = Writer('{"unfit": "no"}', '{"files": {"card.json": null, "gen.py": null}}')
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo)
        self.assertEqual(r["verdict"], "rejected", r)  # the second writer tried a real draft: a real attempt, kept to retry

    def test_a_local_only_decline_is_re_asked_by_retry_and_not_by_plain_grow(self):  # T-4927
        self.request("count the words")
        w = Writer('{"unfit": "no"}')
        r = cardauthor.author(self.p, {"text": "count the words"}, ask=w, root=self.repo, writer="local")
        self.assertEqual(r["verdict"], "unfit", r)  # no second writer to confirm it: the local answer stands for now
        self.assertEqual(cardauthor.pending(self.repo), [])
        self.assertEqual([q["text"] for q in cardauthor.pending(self.repo, retry=True)], ["count the words"])

    def test_a_decline_confirmed_by_a_second_writer_stands_even_with_retry(self):  # T-4927
        self.request("count the words")
        w = Writer('{"unfit": "no"}', '{"unfit": "no"}')
        cardauthor.author(self.p, {"text": "count the words"}, ask=w, root=self.repo)
        self.assertEqual(cardauthor.pending(self.repo, retry=True), [])

    def test_a_local_decline_the_second_writer_cannot_answer_is_no_verdict_yet(self):  # T-4927
        from sampo import models
        self.request("count the words")
        def ask(system, prompt, writer, paid):
            if writer == "local":
                return '{"unfit": "no"}', "m"
            raise models.ModelError("paid model outage")
        r = cardauthor.author(self.p, {"text": "count the words"}, ask=ask, root=self.repo)
        self.assertEqual(r["verdict"], "error", r)  # an unconfirmed decline is no final unfit: the request stays pending
        self.assertEqual([q["text"] for q in cardauthor.pending(self.repo)], ["count the words"])

    def test_a_call_budget_of_two_still_asks_the_second_opinion(self):  # T-4927
        w = Writer('{"unfit": "no"}', '{"unfit": "no"}')
        r = cardauthor.author(self.p, {"text": "count the words"}, ask=w, root=self.repo, max_calls=2)
        self.assertEqual([x for x, _ in w.asked], ["local", "haiku"], r)
        self.assertEqual(r["verdict"], "unfit", r)

    def test_retry_sorts_fresh_requests_ahead_of_re_asked_declines(self):  # T-4927
        self.request("count the words")
        self.request("sort the invoice lines")
        cardauthor.author(self.p, {"text": "count the words"}, ask=Writer('{"unfit": "no"}'), root=self.repo, writer="local")
        self.assertEqual([q["text"] for q in cardauthor.pending(self.repo, retry=True)],
                         ["sort the invoice lines", "count the words"])

    def test_author_asks_the_named_local_model_first(self):
        from sampo import moonscale
        with mock.patch.object(moonscale, "_ask", return_value=("=== unfit\nno\n", "m")) as a:
            cardauthor.author(self.p, {"text": "count the words"}, root=self.repo, model="big-coder")
        self.assertEqual(a.call_args.kwargs["profile"], "big-coder")

    def test_author_local_only_never_asks_a_paid_writer(self):
        w = Writer("nope", "nope")
        r = cardauthor.author(self.p, {"text": "count the words"}, ask=w, root=self.repo, writer="local")
        self.assertEqual([x for x, _ in w.asked], ["local", "local"])
        self.assertEqual(r["verdict"], "rejected")


class SplitPromptInputs(unittest.TestCase):
    """T-14788. Inert replies and a mocked admission gate. No card or model runs."""

    req = {"text": "Return the named sample.", "why": "sample purpose"}
    fixed = {"check.py": "sample checker label\n", "tests.json": '[{"facts":"sample answer label"}]\n'}
    fill = '=== card.json\n{"kind":"py","name":"sample"}\n=== gen.py\nsample draft label\n'

    def test_fill_request_is_independent_of_answer_contents(self):
        messages = cardauthor._split_prompt(self.req, [], self.fixed, None)
        other = {"check.py": "other checker", "tests.json": "other cases"}
        self.assertEqual(messages, cardauthor._split_prompt(self.req, [], other, None))
        system, prompt = messages
        self.assertIn("read_input", system)
        self.assertIn(self.req["text"], prompt)
        self.assertIn(self.req["why"], prompt)
        self.assertIn("'=== card.json' and '=== gen.py'", prompt)

    def test_retry_uses_only_the_fill_draft_and_preserves_fixed_bytes_for_admission(self):
        from sampo import models, moonscale
        ask = mock.Mock(side_effect=[(cardauthor._as_blocks(self.fixed), "first"),
                                     (self.fill, "second"), (self.fill, "second")])
        outcomes = [(None, "sample diagnostic label", None), ("sample", "", None)]
        with mock.patch.object(moonscale, "_LOCAL_ONLY", False), mock.patch.object(models, "local_only", return_value=False), \
                mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(callcards, "cards", return_value=({}, {})), \
                mock.patch.object(cardauthor, "_try", side_effect=outcomes) as gate, mock.patch.object(cardauthor, "_record"):
            row = cardauthor.author(None, self.req, ask=ask, split=True)
        self.assertEqual(row["verdict"], "admitted")
        self.assertEqual([item.args[2] for item in ask.call_args_list], ["haiku", "local", "local"])
        self.assertEqual(gate.call_count, 2)
        for item in gate.call_args_list:
            self.assertEqual(item.kwargs["fixed"], self.fixed)
            for name, expected in self.fixed.items():
                self.assertEqual(item.args[0][name], expected)
        self.assertIn("sample draft label", ask.call_args_list[-1].args[1])
        for item in ask.call_args_list[1:]:
            for message in item.args[:2]:
                for label in ("sample diagnostic label", "sample checker label", "sample answer label"):
                    self.assertNotIn(label, message)

    def test_fill_retry_names_the_collision_and_restores_only_relevant_catalogue_entries(self):
        from sampo import models, moonscale
        ask = mock.Mock(side_effect=[(cardauthor._as_blocks(self.fixed), "first"),
                                     (self.fill, "second"), (self.fill, "second")])
        deck = {"sample": {"purpose": "An existing card."}, "other": {"purpose": "Unrelated section."}}
        deck.update({f"named-{n}": {"purpose": "named sample " * 14} for n in range(120)})
        why = "name: a card named 'sample' exists. sample diagnostic label"
        with mock.patch.object(moonscale, "_LOCAL_ONLY", False), mock.patch.object(models, "local_only", return_value=False), \
                mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(callcards, "cards", return_value=(deck, {})), \
                mock.patch.object(cardauthor, "_try", side_effect=[(None, why, None), ("renamed", "", None)]) as gate, \
                mock.patch.object(cardauthor, "_record"):
            row = cardauthor.author(None, self.req, ask=ask, split=True, max_calls=3)
        self.assertEqual((row["verdict"], gate.call_count), ("admitted", 2))
        self.assertEqual([item.args[2] for item in ask.call_args_list], ["haiku", "local", "local"])
        first, retry = [item.args[1] for item in ask.call_args_list[1:]]
        self.assertNotIn("An existing card.", first)
        self.assertIn("Choose a different card name", retry)
        self.assertIn("- sample: An existing card.", retry)
        self.assertIn("- named-", retry)
        self.assertNotIn("Unrelated section.", retry)
        self.assertLessEqual(retry.count("\n- "), 5)
        self.assertLess(len(retry) - len(first) - len(self.fill), 800)
        self.assertIn("sample draft label", retry)
        for label in ("sample diagnostic label", "sample checker label", "sample answer label"):
            self.assertNotIn(label, retry)

    def test_retry_filters_function_words_and_prioritizes_a_colliding_name_without_keyword_overlap(self):
        deck = ["- unrelated: The first option.", "- sample: Distinct work.", "- words: Count words."]
        req = {"text": "Count the words."}
        _, prompt = cardauthor._split_prompt(req, deck, True, (self.fill, "name: sample diagnostic label"))
        self.assertNotIn("- unrelated:", prompt)
        self.assertLess(prompt.index("- sample:"), prompt.index("- words:"))
        self.assertNotIn("sample diagnostic label", prompt)

    def test_retry_uses_only_fixed_category_hints_without_the_grading_diagnostic(self):
        for prefix, expected in (("load:", "Check the card.json manifest"), ("tests:", "independent test cases"),
                                 ("name:", "Choose a different card name"), ("unclassified", "independent validation")):
            with self.subTest(prefix=prefix):
                def messages(detail):
                    return cardauthor._split_prompt(self.req, [], True, (self.fill, prefix + " " + detail))
                before = messages("sample diagnostic label")
                self.assertEqual(before, messages("sample answer label"))
                self.assertIn(expected, before[1])
                self.assertNotIn("sample diagnostic label", before[1])

    def test_format_feedback_does_not_forward_a_rejected_block(self):
        draft = self.fill + "=== check.py\nrejected sample label\n"
        _, prompt = cardauthor._split_prompt(self.req, [], self.fixed, (draft, "invalid reply"))
        self.assertIn("write only card.json and gen.py", prompt)
        self.assertNotIn("rejected sample label", prompt)


@confined
class Split(Base):
    """T-5641: --split: a paid writer writes the checker once, a local writer fills gen.py and card.json against it."""

    def checker(self):
        return f"=== check.py\n{CHECK}=== tests.json\n{json.dumps(TESTS)}\n"

    def fill(self):
        return "=== card.json\n" + json.dumps(CARD) + "\n=== gen.py\n" + GEN

    def test_split_asks_the_paid_writer_for_the_checker_only_then_a_local_one_for_the_rest(self):
        w = Writer(self.checker(), self.fill())
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo, split=True)
        self.assertEqual((r["verdict"], r["card"], r["tries"]), ("admitted", "count-words", 2), r)
        self.assertEqual([x for x, _ in w.asked], ["haiku", "local"])
        self.assertIn("Reply with the blocks '=== check.py' and '=== tests.json'.", w.asked[0][1])
        self.assertNotIn(CHECK, w.asked[1][1])
        self.assertNotIn(json.dumps(TESTS), w.asked[1][1])
        with open(os.path.join(cardauthor.store(), "count-words", "check.py"), encoding="utf-8") as f:
            self.assertEqual(f.read(), CHECK)  # byte-identical to the paid writer's reply

    def test_split_refuses_a_checker_reply_that_names_gen_and_asks_no_local_writer(self):
        w = Writer(self.checker().replace("=== tests.json", "=== gen.py\nprint(1)\n=== tests.json"))
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo, split=True)
        self.assertEqual((r["verdict"], r["writers"]), ("rejected", ["haiku-model"]), r)  # one paid call, no local
        self.assertIn("write only check.py and tests.json", r["reason"])

    def test_split_fill_may_not_rewrite_the_checker(self):
        w = Writer(self.checker(), self.fill().replace("=== gen.py", f"=== check.py\nx = 1\n=== gen.py"),
                   self.fill())
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo, split=True)
        self.assertEqual(r["verdict"], "admitted", r)
        self.assertIn("the reply holds check.py: write only card.json and gen.py", w.asked[2][1])  # the retry is told
        with open(os.path.join(cardauthor.store(), "count-words", "check.py"), encoding="utf-8") as f:
            self.assertEqual(f.read(), CHECK)

    def draft(self, ask, **kwargs):
        return cardauthor.author(self.p, {"text": "count words"}, ask=ask, root=self.repo, split=True, **kwargs)

    def test_split_preserves_both_files_byte_for_byte_after_checker_mutations_and_accounts_for_each_writer(self):
        check = "\r\n" + CHECK.replace("\n", "\r\n") + "\r\n"
        cases = json.dumps(TESTS) + "  \r\n"
        first = f"=== check.py\r\n{check}=== tests.json\r\n{cases}"
        ask = mock.Mock(side_effect=Writer(first, self.fill()))
        row = self.draft(ask, writer="sonnet", max_calls=2)
        self.assertEqual(row["verdict"], "admitted", row)
        self.assertEqual([(a.args[2], a.args[3]) for a in ask.call_args_list], [("sonnet", 0), ("local", 1)])
        self.assertEqual(row["writers"], ["sonnet-model", "local-model"])
        for name, expected in (("check.py", check), ("tests.json", cases)):
            self.assertNotIn(expected, ask.call_args_list[1].args[1])
            with open(os.path.join(cardauthor.store(), "count-words", name), "rb") as f:
                self.assertEqual(f.read(), expected.encode())
        self.assertIsNone(callcards._tampered(callcards.cards(self.repo)[0]["count-words"]))

    def test_split_never_asks_on_local_only_sensitive_or_insufficient_budget(self):
        from sampo import moonscale
        ask = mock.Mock(side_effect=AssertionError("no writer is authorized"))
        for options in ({"writer": "local"}, {"max_calls": 1}, {"max_calls": 0}, {"_queued_id": "0" * 12}):
            with self.assertRaises(ValueError):
                self.draft(ask, **options)
        for patch in (mock.patch.dict(os.environ, {"SAMPO_LOCAL_ONLY": "1"}),
                      mock.patch.object(moonscale, "_LOCAL_ONLY", True),
                      mock.patch.object(c, "read_meta", return_value={"sensitive": True})):
            with patch, self.assertRaises(ValueError):
                self.draft(ask)
        with mock.patch.object(cardauthor, "_ask", return_value=ask), self.assertRaises(ValueError):
            self.draft(None)  # no local models in this fixture
        ask.assert_not_called()

    def test_split_no_smaller_budget_or_paid_fallback_after_a_refusal(self):
        from sampo import budget, moonscale
        paid = Writer(budget.BudgetError("no room"))
        with self.assertRaises(budget.BudgetError):
            self.draft(paid)
        self.assertEqual([w for w, _ in paid.asked], ["haiku"])
        for replies in ((ValueError("down"),), (self.checker(), moonscale.LocalOnly("unavailable")),
                        (self.checker(), "=== unfit\nno\n"), ("=== unfit\nno\n",)):
            ask = Writer(*replies)
            row = self.draft(ask)
            self.assertEqual((row["verdict"], row["tries"]), ("error", len(replies)), row)
            self.assertEqual([w for w, _ in ask.asked], ["haiku", "local"][:len(replies)])
        self.assertEqual(cardauthor.outcomes(), {})

    def test_split_duplicate_checker_names_and_oversized_replies_stop_before_the_fill(self):
        for first in ("=== check.py\npass\n" + self.checker(), self.checker() + " " * cardauthor.REPLY_CAP):
            ask = Writer(first)
            row = self.draft(ask)
            self.assertEqual((row["verdict"], row["tries"]), ("rejected", 1))
            self.assertEqual([w for w, _ in ask.asked], ["haiku"])

    def test_split_same_author_under_a_thinking_suffix_does_not_establish_independence(self):
        ask = mock.Mock(side_effect=[(self.checker(), "same"), (self.fill(), "same+nothink")])
        row = self.draft(ask)
        self.assertNotEqual(row["verdict"], "admitted")
        self.assertNotIn("count-words", callcards.cards(self.repo)[0])

    def test_split_bad_local_generation_does_not_get_an_extra_attempt_or_replace_the_checker_tests(self):
        attempt = self.fill() + "=== tests.json\n[]\n"
        writer = Writer(self.checker(), attempt, self.fill())
        row = self.draft(writer, max_calls=2)
        self.assertEqual((row["verdict"], row["tries"]), ("rejected", 2))
        self.assertIn("tests.json", row["reason"])
        self.assertNotIn("count-words", callcards.cards(self.repo)[0])

    def test_split_detects_a_checker_change_after_validation_and_before_publication(self):
        original = cardauthor._gate

        def changed(d, existing):
            card, why = original(d, existing)
            self.assertIsNotNone(card, why)
            with open(os.path.join(d, "check.py"), "a") as f:
                f.write("# changed\n")
            return card, why

        with mock.patch.object(cardauthor, "_gate", side_effect=changed):
            row = self.draft(Writer(self.checker(), self.fill()), max_calls=2)
        self.assertEqual(row["verdict"], "rejected")
        self.assertIn("check.py", row["reason"])
        self.assertNotIn("count-words", callcards.cards(self.repo)[0])

    def test_split_json_fields_are_unambiguous_for_both_writers(self):
        for reply, names in ((self.checker().replace('"name":', '"name":"other","name":', 1), ("check.py", "tests.json")),
                             (self.fill().replace('"name":', '"name":"other","name":', 1), ("card.json", "gen.py")),
                             (self.fill().replace('"read": true', '"read": NaN'), ("card.json", "gen.py"))):
            with self.subTest(names=names), self.assertRaisesRegex(ValueError, "invalid JSON"):
                cardauthor._split_files(reply, names)

    def test_split_an_excluded_remote_or_down_filler_prevents_even_the_checker(self):
        from sampo import models, moonscale
        local = dict(name="fixture", kind="openai", base_url="http://127.0.0.1/", purposes=["code"])
        profiles = (dict(local, purposes=["text"]), dict(local, base_url="https://example.invalid/", own=True), local)
        for profile in profiles:
            with self.subTest(profile=profile), mock.patch.object(models, "local_off", return_value=False), \
                    mock.patch.object(models, "resolve", return_value=profile), \
                    mock.patch.object(moonscale, "_usable", return_value=None), \
                    mock.patch.object(moonscale, "_ask", side_effect=AssertionError("no approved route")) as ask:
                with self.assertRaises(ValueError):
                    self.draft(None, model="fixture")
                ask.assert_not_called()

    def test_split_routes_only_the_fill_to_the_preflighted_code_profile_and_keeps_the_owner(self):
        from sampo import models, moonscale
        local = dict(name="fixture", kind="openai", base_url="http://127.0.0.1/", purposes=["code"])
        responses = [(self.checker(), "haiku"), (self.fill(), "fixture")]
        with mock.patch.object(models, "local_off", return_value=False), \
                mock.patch.object(models, "resolve", return_value=local), \
                mock.patch.object(moonscale, "_usable", return_value=local), \
                mock.patch.object(callcards, "_usage_owner", return_value=(self.p, "T-0001")), \
                mock.patch.object(moonscale, "_ask", side_effect=responses) as ask:
            row = self.draft(None, model="fixture", max_calls=2)
        self.assertEqual(row["verdict"], "admitted", row)
        first, second = [call.kwargs for call in ask.call_args_list]
        self.assertEqual((first["writer"], first["paid"], first.get("loopback_only", False)), ("haiku", 0, False))
        self.assertEqual((second["writer"], second["paid"], second["profile"], second["loopback_only"]),
                         ("local", 1, "fixture", True))
        for options in (first, second):
            self.assertEqual((options["role"], options["purpose"], options["task"]), ("card", "code", "T-0001"))

    def test_split_rechecks_locality_at_use_and_never_falls_back_to_an_owned_remote(self):
        from sampo import models, moonscale
        local = dict(name="fixture", kind="openai", base_url="http://127.0.0.1/", purposes=["code"])
        remote = dict(local, own=True, base_url="https://example.invalid/")
        with mock.patch.object(models, "local_off", return_value=False), \
                mock.patch.object(models, "resolve", side_effect=[local, remote, local]), \
                mock.patch.object(moonscale, "_usable", side_effect=lambda profile, sensitive: profile), \
                mock.patch.object(moonscale, "_locals", side_effect=AssertionError("no fallback")), \
                mock.patch.object(moonscale, "_mark_down"), mock.patch.object(moonscale.budget, "estimate") as paid, \
                mock.patch.object(models, "complete", side_effect=[{"text": "ok"}, models.ModelError("offline")]) as send:
            def ask():
                return moonscale._ask(self.p, "system", "prompt", writer="local", profile="fixture",
                                      purpose="code", loopback_only=True)
            self.assertEqual(ask()[0], "ok")
            with self.assertRaises(moonscale.LocalOnly):
                ask()
            with self.assertRaises(moonscale.LocalOnly):
                ask()
            self.assertEqual([a.args[0] for a in send.call_args_list], [local, local])
            paid.assert_not_called()

    def test_split_cli_is_explicit_and_only_for_direct_authoring(self):
        from sampo import cli
        parser = cli.build_parser()
        args = parser.parse_args(["card", "author", "count words", "--split", "--max-calls", "2", "--json"])
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(callcards, "_root", return_value=self.repo), \
                mock.patch.object(cardauthor, "author", return_value={"verdict": "admitted"}) as author, mock.patch("builtins.print"):
            self.assertEqual(callcards.cmd_card(args), 0)
            self.assertTrue(author.call_args.kwargs["split"])
            self.assertEqual(author.call_args.kwargs["max_calls"], 2)
        with self.assertRaisesRegex(cli.UsageError, "author"):
            callcards.cmd_card(parser.parse_args(["card", "grow", "--split"]))


@confined
class Gate(Base):
    def gate(self, text):
        return cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=Writer(text), root=self.repo,
                                 writer="sonnet")

    def test_gate_wants_a_real_run_and_a_refusal(self):
        self.assertIn("must refuse", self.gate(reply(tests=[TESTS[0], dict(TESTS[0], name="again")]))["reason"])
        self.assertIn("runs gen.py for real", self.gate(reply(tests=[TESTS[1], dict(TESTS[1], name="again")]))["reason"])
        self.assertIn("2 to 12", self.gate(reply(tests=[TESTS[0]]))["reason"])

    def test_gate_refuses_a_taken_name_a_bad_file_name_and_a_chain(self):
        self.assertTrue(self.gate(reply())["verdict"] == "admitted")
        self.assertIn("exists", self.gate(reply())["reason"])
        self.assertIn("file name", self.gate(reply(**{"../x.py": "print(1)"}))["reason"])
        chain = dict(CARD, name="two-counts", kind="chain", steps=[{"card": "count-words", "inputs": {"path": "$path"}}])
        self.assertIn("kind", self.gate(reply(card=chain))["reason"])

    def test_gate_a_draft_that_does_not_load_names_why(self):
        r = self.gate(reply(card=dict(CARD, name="Bad Name")))
        self.assertEqual(r["verdict"], "rejected")
        self.assertIn("name", r["reason"])

    def test_gate_wants_the_real_run_to_check_something(self):
        loose = {k: v for k, v in TESTS[0].items() if k != "facts"}  # a card that emits anything would pass it
        self.assertIn("checks nothing", self.gate(reply(tests=[loose, TESTS[1]]))["reason"])

    def test_gate_refuses_vacuous_assertions_on_a_real_run(self):
        loose = {k: v for k, v in TESTS[0].items() if k != "facts"}
        for i, check in enumerate(({"facts_has": []}, {"facts_has": [""]}, {"facts_lacks": []},
                                   {"after": {}}, {"after": loose["files"]})):
            with self.subTest(check=check):
                result = self.gate(reply(card=dict(CARD, name=f"counts-{i}"), tests=[dict(loose, **check), TESTS[1]]))
                self.assertEqual(result["verdict"], "rejected", result)
                self.assertIn("checks nothing", result["reason"])

    def test_gate_requires_the_result_for_this_kind_of_call(self):
        self.assertFalse(cardauthor._checks_output({"expect": "applied", "facts": None, "after": {}}))
        self.assertTrue(cardauthor._checks_output({"expect": "applied", "after": {"empty.txt": ""}}))
        self.assertTrue(cardauthor._checks_output({"expect": "facts", "facts": {}}))
        self.assertTrue(cardauthor._checks_output({"expect": "facts", "facts_has": ["total"]}))

    def test_gate_demands_a_deliberate_refusal_not_a_machine_failure(self):
        for refusal in ("environment", "timeout", "confinement"):
            odd = dict(TESTS[1], expect=refusal)
            with self.subTest(refusal=refusal):
                self.assertIn("must refuse", self.gate(reply(tests=[TESTS[0], odd]))["reason"])

    def test_gate_names_the_diff_between_the_expected_facts_and_the_checked_run(self):  # T-14517
        # 104 of 310 drafts died here: the writer's expected facts disagree with what gen.py emitted and check.py passed
        wrong = dict(TESTS[0], facts={"path": "a.txt", "words": 4})
        r = self.gate(reply(tests=[wrong, TESTS[1]]))
        self.assertEqual(r["verdict"], "rejected", r)
        self.assertIn("words: expected 4, got 3", r["reason"])
        self.assertNotIn("runpy", r["reason"])

    def test_gate_says_the_last_line_of_a_generator_traceback_not_the_runner_frames(self):  # T-14517
        broken = GEN + "raise ValueError('boom here')\n"
        r = self.gate(reply(tests=[TESTS[0], TESTS[1]], **{"gen.py": broken}))
        self.assertEqual(r["verdict"], "rejected", r)
        self.assertIn("ValueError: boom here", r["reason"])
        self.assertNotIn("runpy", r["reason"])

    def test_gate_says_a_missing_module_is_not_for_a_draft_to_install(self):  # T-14517: the writer cannot install
        r = self.gate(reply(tests=[TESTS[0], TESTS[1]], **{"gen.py": "import sampo_no_such_tool\n" + GEN}))
        self.assertEqual(r["verdict"], "rejected", r)
        self.assertIn("sampo_no_such_tool", r["reason"])
        self.assertIn("standard library", r["reason"])

    def test_diff_lists_the_keys_and_items_that_differ_in_order(self):  # T-14517
        d = callcards.facts_diff({"files": [{"p": "a"}], "count": 1}, {"files": [], "count": 1})
        self.assertEqual(d, ["files: expected 1 item, got 0"])
        self.assertEqual(callcards.facts_diff({"a": 1, "b": 2}, {"a": 1, "b": 3}), ["b: expected 2, got 3"])
        self.assertEqual(callcards.facts_diff({"a": 1}, {"a": 1}), [])
        self.assertIn("extra key", "; ".join(callcards.facts_diff({"a": 1}, {"a": 1, "x": 2})))

    def test_gate_never_reads_a_file_outside_the_case_folder(self):
        # review: a case's after keys name files to compare, and the mismatch quotes what was read; the reason goes to
        # the next writer (a paid one last), so a path out of the case's folder, or a link gen.py makes, reads nothing
        secret = os.path.join(self.tmp, "host-secret.txt")
        with open(secret, "w") as f:
            f.write("HOST-SECRET-TEXT\n")
        for after in ({secret: ""}, {"../host-secret.txt": ""}):
            with self.subTest(after=after):
                r = self.gate(reply(tests=[dict(TESTS[0], after=after), TESTS[1]]))
                self.assertEqual(r["verdict"], "rejected", r)
                self.assertNotIn("HOST-SECRET", r["reason"])
        link = GEN + "import os\nos.symlink(%r, 'out.txt')\n" % secret
        r = self.gate(reply(tests=[dict(TESTS[0], after={"out.txt": ""}), TESTS[1]], **{"gen.py": link}))
        self.assertEqual(r["verdict"], "rejected", r)
        self.assertNotIn("HOST-SECRET", r["reason"])

    def test_gate_survives_a_draft_nested_too_deep_to_parse(self):
        for name in ("tests.json", "card.json"):
            with self.subTest(name=name):
                r = self.gate(reply(**{name: "[" * 60000}))  # json's recursion limit: RecursionError, no ValueError
                self.assertEqual(r["verdict"], "rejected", r)

    def test_drafts_are_gated_one_at_a_time(self):
        # review: the staged folders calls can see are the process's; two drafts gated at once could each run the
        # other's gen.py (the same name), and one could be admitted on code its tests never ran
        import threading
        import time
        seen = []

        def gate(d, existing):
            seen.append(len(callcards._STAGED))
            time.sleep(0.2)
            return None, "stub"
        files = cardauthor.parse(reply())
        with mock.patch.object(cardauthor, "_gate", side_effect=gate):
            ts = [threading.Thread(target=cardauthor._try, args=(files, self.repo)) for _ in range(2)]
            for t in ts:
                t.start()
            for t in ts:
                t.join()
        self.assertEqual(seen, [1, 1])


@confined
class Mutants(Base):
    """T-5635: a draft whose check.py survives a flip (a changed comparison, operator or constant that no test notices)
    is rejected at admission; the flips run at most 20 at a time and 60 s, past which the draft is admitted."""
    def gate(self, text):
        return cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=Writer(text), root=self.repo,
                                 writer="sonnet")

    def test_mutant_survivor_rejects_the_draft(self):
        # the 1000000 cut-off is in no test: a flip to 1000001 survives, so the draft is rejected with the flip named
        check = CHECK + "if f.get(\"words\", 0) > 1000000:\n    fail(\"implausibly large\")\n"
        r = self.gate(reply(**{"check.py": check}))
        self.assertEqual(r["verdict"], "rejected", r)
        self.assertRegex(r["reason"], r"check\.py survives \d+ of \d+ flips", r)
        self.assertEqual(self.gate(reply())["verdict"], "admitted", "a checker every flip of which a test kills stands")

    def test_mutant_reason_names_every_surviving_line(self):  # T-6816 review: two unnoticed flips, two lines named
        check = CHECK + ("if f.get(\"words\", 0) > 1000000:\n    fail(\"implausibly large\")\n"
                         "if f.get(\"words\", 0) > 2000000:\n    fail(\"implausibly huge\")\n")
        r = self.gate(reply(**{"check.py": check}))
        self.assertEqual(r["verdict"], "rejected", r)
        self.assertGreaterEqual(r["reason"].count("line "), 2, r)

    def test_mutant_run_is_bounded_by_the_cap_inside_a_flip(self):  # T-6816 review: the deadline reaches each flip's run
        seen = []

        def fake(card, deadline=None):
            seen.append(deadline)
            return []
        check = CHECK + "if f.get(\"words\", 0) > 1000000:\n    fail(\"implausibly large\")\n"
        with mock.patch.object(cardauthor.cc, "run_tests", side_effect=fake):
            self.gate(reply(**{"check.py": check}))
        self.assertGreater(len(seen), 1, seen)
        self.assertTrue(all(d is not None for d in seen[1:]), "every flip's run carries the cap's deadline")

    def test_mutant_reason_keeps_every_surviving_line_past_300_characters(self):
        # T-6816 review: the reason was cut to 300 characters, so the later survivors' lines were lost from the reason
        # the writer's retry prompt quotes (the acceptance says the lines)
        src = CHECK + "".join(f"if f.get(\"words\", 0) > {10 ** 6 + i}:\n    fail(\"implausibly large {i}\")\n"
                             for i in range(6))
        want = [n for n, ln in enumerate(src.splitlines(), 1) if ln.startswith('if f.get("words", 0) > 10')]
        r = self.gate(reply(**{"check.py": src}))
        self.assertEqual(r["verdict"], "rejected", r)
        for n in want:
            self.assertIn(f"line {n} (", r["reason"], r["reason"])

    def test_mutant_survivor_lines_reach_the_local_retry(self):
        bad = CHECK + "if f.get('words') > 1000000:\n    fail('large')\n"
        writer = Writer(reply(**{"check.py": bad}), reply())
        r = cardauthor.author(self.p, {"text": "count the words"}, ask=writer, root=self.repo, writer="local")
        self.assertEqual(r["verdict"], "admitted", r)
        self.assertIn("check.py survives", writer.asked[1][1])
        self.assertIn("line 6 (", writer.asked[1][1])

    def test_mutant_rejects_accept_anything_even_with_three_passing_cases(self):
        cases = [TESTS[0], dict(TESTS[0], name="again"),
                 {"name": "invalid", "inputs": {}, "expect": "bad_input"}]
        r = self.gate(reply(tests=cases, **{"check.py": "pass\n"}))
        self.assertIn("check.py survives 1 of 1 flips", r["reason"], r)
        self.assertIn("line 1", r["reason"])

    def test_mutant_cap_keeps_known_survivors_and_cleans_staging(self):
        check = CHECK + "if f.get('words') > 1000000:\n    fail('large')\n"
        runs = [[], [], [(callcards.DEADLINE_CASE, [])]]
        with mock.patch.object(callcards, "run_tests", side_effect=runs), mock.patch("sys.stderr") as err:
            r = self.gate(reply(**{"check.py": check}))
        self.assertIn("check.py survives 1", r["reason"])
        self.assertIn("known survivor", str(err.write.call_args_list))
        self.assertEqual(callcards._STAGED, [])

    def test_mutant_cap_is_20_flips(self):
        # 30 comparisons on words, each a fresh constant no test reaches: far more than 20 flips, so 20 are run
        checks = "".join(f"if f.get('words') == {i + 1}000001:\n    fail('never')\n" for i in range(30))
        r = self.gate(reply(**{"check.py": CHECK + checks}))
        self.assertIn("of 20 flips", r["reason"], r)

    def test_mutant_timeout_admits_on_the_old_gate(self):
        check = CHECK + "if f.get(\"words\", 0) > 1000000:\n    fail(\"implausibly large\")\n"
        with mock.patch.object(cardauthor, "MUTANT_SECONDS", 0):
            r = self.gate(reply(**{"check.py": check}))
        self.assertEqual(r["verdict"], "admitted", r)
        cut = [x for x in cardauthor._rows(cardauthor.ledger()) if x.get("verdict") == "flips cut"]  # T-9241
        self.assertEqual([(x["card"], x["tried"], x["survived"]) for x in cut], [(r["card"], 0, 0)])
        self.assertGreater(cut[0]["flips"], 0)


class Grow(Base):
    def test_grow_authors_pending_requests_most_repeated_first_in_batches(self):
        self.request("count the words in a text file")
        self.request("count the words in a text file")
        self.request("list the TODO lines of a file", source="mine", title="list the TODO lines of a file", count=1)
        self.request("reverse the lines of a file")
        todo = [q["text"] for q in cardauthor.pending(self.repo)]
        self.assertEqual(todo[0], "count the words in a text file")  # said twice
        self.assertEqual(len(todo), 3)
        w = Writer(*[reply(card=dict(CARD, name=n, purpose=f"{n} alone", examples=[n])) for n in
                     ("count-words", "list-todos", "reverse-lines")])
        r = cardauthor.grow(self.p, batch=2, ask=w, root=self.repo, mine=False, ideas=0)
        self.assertEqual((r["admitted"], r["rejected"], r["remaining"]), (["count-words", "list-todos"], 0, 1), r)
        r = cardauthor.grow(self.p, batch=2, ask=w, root=self.repo, mine=False, ideas=0)
        self.assertEqual((r["admitted"], r["remaining"]), (["reverse-lines"], 0), r)
        self.assertEqual(cardauthor.grow(self.p, ask=w, root=self.repo, mine=False, ideas=0)["admitted"], [])

    def test_grow_authors_as_many_at_once_as_it_has_workers(self):
        self.request("count the words in a text file")
        self.request("list the TODO lines of a file")
        w = Writer(*[reply(card=dict(CARD, name=n, purpose=f"{n} alone", examples=[n])) for n in ("count-words", "list-todos")])
        r = cardauthor.grow(self.p, batch=2, ask=w, root=self.repo, mine=False, ideas=0, workers=2)
        self.assertEqual((sorted(r["admitted"]), r["calls"], r["stopped"]), (["count-words", "list-todos"], 2, "done"), r)

    WORDS = ["alpaca", "badger", "cobra", "dingo", "egret", "ferret", "gecko", "heron", "ibex", "jackal", "koala", "lemur",
             "marten", "newt", "otter", "panda", "quokka", "raven", "stoat", "tapir", "urchin", "viper", "walrus", "xerus",
             "yak"]  # 25 distinct requests: each one card, none covers another

    def pending_25(self):
        """25 pending requests, the first asked for once more than the next (count i + 1): value order is the count."""
        texts = [f"sort the {w} records" for w in self.WORDS]
        for i, t in enumerate(texts):
            self.request(t, source="mine", title=t, count=i + 1)
        return texts

    def writer_for(self, n, start=0):
        """n replies, each a card of its own name (card-<start>...): a rerun's cards must not clash with the last run's."""
        return Writer(*[reply(card=dict(CARD, name=f"card-{i:02d}", purpose=f"card-{i:02d} alone", examples=[f"card-{i:02d}"]))
                        for i in range(start, start + n)])

    def test_grow_drain_answers_every_pending_request_in_value_order_across_batches(self):
        texts = self.pending_25()
        w, lines = self.writer_for(25), []
        r = cardauthor.grow(self.p, batch=10, ask=w, root=self.repo, mine=False, ideas=0, workers=1, drain=True,
                            log=lines.append)
        self.assertEqual((len(r["admitted"]), r["remaining"], r["stopped"], r["calls"]), (25, 0, "done", 25), r)
        batches = [x for x in lines if x.startswith("batch ")]
        self.assertEqual(len(batches), 3, "batches of 10, 10 and 5: one line each")
        self.assertTrue(batches[0].startswith("batch 1: 10 request(s)"), batches)
        order = [next(t for t in texts if t in p) for _, p in w.asked]
        self.assertEqual(order, list(reversed(texts)), "the most repeated first, across the batches")

    def test_grow_drain_a_rerun_after_a_crash_asks_no_request_already_answered(self):
        texts = self.pending_25()
        w1 = self.writer_for(12)
        r1 = cardauthor.grow(self.p, batch=10, ask=w1, root=self.repo, mine=False, ideas=0, workers=1, drain=True,
                             max_calls=12)
        self.assertEqual((len(r1["admitted"]), r1["remaining"], r1["stopped"]), (12, 13, "max_calls"), r1)
        answered = {next(t for t in texts if t in p) for _, p in w1.asked}
        w2 = self.writer_for(13, start=12)  # the run "crashed" here: a fresh run resumes from the store, not from memory
        r2 = cardauthor.grow(self.p, batch=10, ask=w2, root=self.repo, mine=False, ideas=0, workers=1, drain=True)
        asked_again = {next(t for t in texts if t in p) for _, p in w2.asked}
        self.assertEqual((len(r2["admitted"]), r2["remaining"], r2["stopped"]), (13, 0, "done"), r2)
        self.assertEqual((len(answered), answered & asked_again), (12, set()), "no answered request is asked again")

    def test_grow_drain_with_retry_needs_a_call_cap_or_it_is_refused(self):  # review: a rejected request is asked forever
        with self.assertRaises(ValueError) as cm:
            cardauthor.grow(self.p, batch=10, ask=Writer(), root=self.repo, mine=False, drain=True, retry=True)
        self.assertIn("--max-calls", str(cm.exception))
        r = cardauthor.grow(self.p, batch=10, ask=Writer(), root=self.repo, mine=False, drain=True, retry=True,
                            max_calls=1)
        self.assertIn("stopped", r, "with a cap the run is allowed")

    def test_grow_tops_up_a_short_queue_with_proposals(self):
        idea = json.dumps({"requests": [{"request": "count the words in a text file", "why": "docs"}]})
        w = Writer(idea, reply())
        r = cardauthor.grow(self.p, batch=3, ask=w, root=self.repo, mine=False)
        self.assertEqual((r["proposed"], r["admitted"], r["calls"]), (1, ["count-words"], 2), r)
        self.assertIn("Propose", w.asked[0][1])
        self.assertEqual(cardauthor.grow(self.p, batch=3, ask=Writer(), root=self.repo, mine=False, ideas=0)["calls"], 0)

    def test_grow_mines_new_requests_first_unless_told_not_to(self):
        from sampo import cardmine

        def mined(p, **kw):
            self.request("count the words in a text file", source="mine", title="count the words in a text file")
            return {"added": [{"title": "count the words in a text file"}], "found": 1, "covered": 0, "open": 0}
        with mock.patch.object(cardmine, "mine", side_effect=mined) as m:
            r = cardauthor.grow(self.p, batch=1, ask=Writer(reply()), root=self.repo)
            self.assertEqual((r["mined"], r["admitted"]), (1, ["count-words"]), r)
            cardauthor.grow(self.p, ask=Writer(), root=self.repo, mine=False, ideas=0)
        self.assertEqual(m.call_count, 1)
        with mock.patch.object(cardmine, "mine", side_effect=c.LockTimeout("busy")):  # a busy store: author what's filed
            self.assertIn("mine: busy", cardauthor.grow(self.p, ask=Writer(), root=self.repo, ideas=0)["error"])

    def test_dropped_samples_from_a_writer_reply_are_plain_text(self):
        got = cardauthor.propose(self.p, n=3, ask=Writer("no json \x1b[2J here"), root=self.repo)
        self.assertNotIn("\x1b", got["samples"][0]["text"], got)  # a local model's reply is printed by grow's line

    def test_grow_keeps_the_mine_error_when_a_proposal_chunk_runs_after_it(self):
        from sampo import cardmine, models
        proposal = json.dumps({"requests": [{"request": "list the alpha bravo charlie entries of the file", "why": "docs"}]})
        w = Writer(proposal, models.ModelError("down"), reply())  # chunk 1 adds one; chunk 2 errors; the author drafts it
        with mock.patch.object(cardmine, "mine", side_effect=c.LockTimeout("busy")):
            r = cardauthor.grow(self.p, batch=10, ideas=10, ask=w, root=self.repo)
        self.assertEqual(r["proposed"], 1, r)
        self.assertIn("mine: busy", r["error"], r)  # a later chunk's error must not erase it
        self.assertIn("propose: down", r["error"], r)  # and the later chunk's error is kept beside it

    def test_author_records_nothing_when_no_writer_answers(self):
        from sampo import models
        w = Writer(*[models.ModelError("connection refused")] * 3)  # an outage is no verdict on the request
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo)
        self.assertEqual(r["verdict"], "error", r)
        self.assertNotIn(r["request"], cardauthor.outcomes())
        self.request("count the words in a text file")
        self.assertEqual(len(cardauthor.pending(self.repo)), 1)  # asked again on the next run

    def test_grow_stops_when_the_writers_keep_failing_to_answer(self):
        from sampo import models
        for t in ("first request here", "second request here", "third request here", "fourth request here"):
            self.request(t)
        w = Writer(*[models.ModelError("down")] * 20)
        r = cardauthor.grow(self.p, batch=4, ask=w, root=self.repo, writer="local", mine=False, ideas=0)
        self.assertEqual((r["stopped"], r["rejected"]), ("errors", 0), r)
        self.assertEqual(len(cardauthor.pending(self.repo)), 4)

    def test_grow_stops_at_its_call_budget(self):
        for t in ("first request here", "second request here", "third request here"):
            self.request(t)
        w = Writer(*["nope"] * 9)
        r = cardauthor.grow(self.p, batch=3, max_calls=4, ask=w, root=self.repo, writer="local", mine=False, ideas=0)
        self.assertEqual((r["stopped"], r["calls"], r["rejected"]), ("max_calls", 4, 2), r)

    def test_grow_skips_a_request_a_card_already_covers(self):
        w = Writer(reply())
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=w, root=self.repo)
        self.assertEqual(r["verdict"], "admitted", r)  # the cover below needs the card in the store
        # count-words fits it now: a request worded as its own purpose (scores 0.69; a loose paraphrase scores 0.4-0.5,
        # under COVER_FLOOR, which is a follow-up for the cover check, not this test)
        self.request("Count the words in a text file, split on whitespace.")
        self.request("list the TODO lines of a text file")  # one shared word or two is no cover (the writer judges)
        self.assertEqual([q["text"] for q in cardauthor.pending(self.repo)], ["list the TODO lines of a text file"])


@confined
class Seal(Base):
    """T-5677: an admitted card is sealed by its folder's digest; a card whose files differ from it (a hand edit after
    admission) is refused as tampered, naming the card, and nothing runs."""

    def test_seal_refuses_edited(self):
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=Writer(reply()), root=self.repo)
        self.assertEqual(r["verdict"], "admitted", r)
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("a b c d\n")
        self.assertEqual(callcards.call("count-words", {"path": "notes.txt"}, self.repo, cache=False)["status"],
                         "facts", "an untouched admitted card runs")
        gen = os.path.join(cardauthor.store(), "count-words", "gen.py")
        with open(gen, "a", encoding="utf-8") as f:
            f.write("\n# edited by hand after admission\n")
        got = callcards.call("count-words", {"path": "notes.txt"}, self.repo, cache=False)
        self.assertEqual(got["status"], "refused", got)
        self.assertIn("tampered", got["error"])
        self.assertIn("count-words", got["error"], "the refusal names the card")

    def test_seal_follows_the_admitted_folder_when_the_manifest_name_changes(self):
        row = cardauthor.author(self.p, {"text": "count words"}, ask=Writer(reply()), root=self.repo)
        self.assertEqual(row["verdict"], "admitted", row)
        folder = os.path.join(cardauthor.store(), "count-words")
        c.write_atomic(os.path.join(folder, "card.json"), json.dumps(dict(CARD, name="changed-words")))
        c.write_atomic(os.path.join(self.repo, "notes.txt"), "one two\n")
        got = callcards.call("changed-words", {"path": "notes.txt"}, self.repo, cache=False)
        self.assertEqual(got["status"], "refused")
        self.assertIn("tampered", got["error"])
        self.assertIn("count-words", got["error"])
        self.assertIn("changed-words", got["error"])

    def test_a_redirected_admission_is_refused_but_legacy_folders_still_work(self):
        row = cardauthor.author(self.p, {"text": "count words"}, ask=Writer(reply()), root=self.repo)
        self.assertEqual(row["verdict"], "admitted", row)
        folder = os.path.join(cardauthor.store(), "count-words")
        target = os.path.join(self.tmp, "moved-card")
        c.write_atomic(os.path.join(self.repo, "notes.txt"), "one two\n")
        os.rename(folder, target)
        os.symlink(target, folder)
        got = callcards.call("count-words", {"path": "notes.txt"}, self.repo, cache=False)
        self.assertEqual(got["status"], "refused")
        self.assertIn("tampered", got["error"])
        os.unlink(folder)
        os.rename(target, folder)
        os.unlink(os.path.join(cardauthor.base(), "sealed.json"))
        got = callcards.call("count-words", {"path": "notes.txt"}, self.repo, cache=False)
        self.assertEqual(got["status"], "facts")

    def test_a_damaged_seal_value_is_not_a_legacy_unsealed_card(self):
        row = cardauthor.author(self.p, {"text": "count words"}, ask=Writer(reply()), root=self.repo)
        self.assertEqual(row["verdict"], "admitted", row)
        path = os.path.join(cardauthor.base(), "sealed.json")
        c.write_atomic(os.path.join(self.repo, "notes.txt"), "one two\n")
        for damaged in (None, False, "not-a-digest"):
            raw = json.dumps({"count-words": damaged})
            c.write_atomic(path, raw)
            got = callcards.call("count-words", {"path": "notes.txt"}, self.repo, cache=False)
            self.assertEqual(got["status"], "refused")
            self.assertIn("tampered", got["error"])
            with self.assertRaises(ValueError):
                cardauthor.seal("other", os.path.join(cardauthor.store(), "count-words"))
            with open(path, encoding="utf-8") as f:
                self.assertEqual(f.read(), raw)

    def test_an_interrupt_during_the_trial_leaves_no_staged_folder(self):  # T-13946: a KeyboardInterrupt is not a kept draft
        files = cardauthor.parse(reply())
        stage = os.path.join(cardauthor.base(), ".staging")
        with mock.patch.object(cardauthor, "_gate", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            cardauthor._try(files, self.repo)
        self.assertEqual(os.listdir(stage), [])

    def test_an_occupied_broken_folder_keeps_its_original_seal(self):
        row = cardauthor.author(self.p, {"text": "count words"}, ask=Writer(reply()), root=self.repo)
        self.assertEqual(row["verdict"], "admitted", row)
        folder = os.path.join(cardauthor.store(), "count-words")
        previous = cardauthor.sealed("count-words")
        c.write_atomic(os.path.join(folder, "card.json"), "{broken")
        files = cardauthor.parse(reply(**{"gen.py": GEN + "\n# another revision\n"}))
        name, why, _ = cardauthor._try(files, self.repo)
        self.assertIsNone(name)
        self.assertEqual(cardauthor.sealed("count-words"), previous)
        self.assertIn("exists", why)
        with open(os.path.join(folder, "card.json"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "{broken")

    def test_a_failed_admission_rename_restores_the_previous_seal(self):
        row = cardauthor.author(self.p, {"text": "count words"}, ask=Writer(reply()), root=self.repo)
        self.assertEqual(row["verdict"], "admitted", row)
        folder = os.path.join(cardauthor.store(), "count-words")
        # Keep the prior copy outside discovery while its name is free.
        os.rename(folder, os.path.join(self.tmp, "saved-card"))
        previous = cardauthor.sealed("count-words")
        files = cardauthor.parse(reply(**{"gen.py": GEN + "\n# another revision\n"}))
        rename = os.rename

        def interrupted(src, dst, *args, **kwargs):
            if dst == folder:
                raise OSError(5, "failed publication")
            return rename(src, dst, *args, **kwargs)

        with mock.patch.object(os, "rename", side_effect=interrupted):
            name, why, _ = cardauthor._try(files, self.repo)
        self.assertIsNone(name)
        self.assertIn("failed publication", why)
        self.assertFalse(os.path.exists(folder))
        self.assertEqual(cardauthor.sealed("count-words"), previous)

    def test_a_busy_publication_lock_never_installs_an_unsealed_card(self):
        os.makedirs(cardauthor.base(), exist_ok=True)
        lock = os.path.join(cardauthor.base(), "sealed.json.lock")
        wait = c.lock_wait
        with c.lock_hold(lock), mock.patch.object(c, "lock_wait", side_effect=lambda path, timeout: wait(path, 0)):
            name, why, _ = cardauthor._try(cardauthor.parse(reply()), self.repo)
        self.assertIsNone(name)
        self.assertIn("lock", why)
        self.assertIsNone(cardauthor.sealed("count-words"))
        self.assertFalse(os.path.exists(os.path.join(cardauthor.store(), "count-words")))

    def test_the_seal_is_visible_and_locked_until_the_checked_folder_moves(self):
        path = os.path.join(cardauthor.base(), "sealed.json")
        c.write_atomic(path, json.dumps({"older": "f" * 64}))
        target = os.path.join(cardauthor.store(), "count-words")
        seen = []
        rename = os.rename

        def publish(src, dst, *args, **kwargs):
            if dst == target:
                seen.append((c.lock_held(path + ".lock"), cardauthor.sealed("count-words")))
            return rename(src, dst, *args, **kwargs)

        with mock.patch.object(os, "rename", side_effect=publish):
            name, why, _ = cardauthor._try(cardauthor.parse(reply()), self.repo)
        self.assertEqual(name, "count-words", why)
        self.assertEqual(seen, [(True, callcards._digest(target).hexdigest())])
        self.assertEqual(cardauthor.sealed("older"), "f" * 64)
        self.assertFalse(c.lock_held(path + ".lock"))

    def test_seal_unreadable_record_refuses_and_is_never_rewritten_empty(self):
        r = cardauthor.author(self.p, {"text": "count the words in a text file"}, ask=Writer(reply()), root=self.repo)
        self.assertEqual(r["verdict"], "admitted", r)
        path = os.path.join(cardauthor.base(), "sealed.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write("{not json")
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("a b c d\n")
        got = callcards.call("count-words", {"path": "notes.txt"}, self.repo, cache=False)
        self.assertEqual(got["status"], "refused", got)
        self.assertIn("unreadable", got["error"])
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "{not json", "the record is left as it was")


class Propose(Base):
    def test_propose_files_new_requests_from_the_catalogue_and_its_outcomes(self):
        self.request("count the words in a text file")  # filed already
        cardauthor._record({"at": c.now(), "request": "r1", "text": "reply pong", "verdict": "unfit", "card": None,
                            "reason": "unfit: a chat, not a tool", "tries": 1, "writers": ["local"]})
        w = Writer("Ideas:\n" + json.dumps({"requests": [
            {"request": "Count the words in a text file.", "why": "docs"},
            {"request": "list the imports of a Python file", "why": "dep tasks read them"},
            {"request": "x", "why": ""},
            "not an object",
            {"request": "find bare except clauses in a Python file", "why": "bug tasks"},
            {"request": "list the imports of a python file!", "why": "a repeat"}]}))
        r = cardauthor.propose(self.p, n=5, ask=w, root=self.repo)
        self.assertEqual(r["added"], ["list the imports of a Python file", "find bare except clauses in a Python file"])
        self.assertEqual([x for x, _ in w.asked], ["local"])  # proposing is bulk work: local models only
        prompt = w.asked[0][1]
        self.assertIn("py-outline", prompt)  # the catalogue it must not repeat
        self.assertIn("a chat, not a tool", prompt)  # and what was turned down, so it proposes better
        self.assertIn("count the words in a text file", prompt)  # what is filed already
        got = {q["text"]: q for q in cardauthor.requests()}
        self.assertEqual(got["find bare except clauses in a Python file"]["source"], "propose")
        self.assertEqual(got["find bare except clauses in a Python file"]["why"], "bug tasks")

    def test_propose_fit_rules_and_admitted_examples_are_in_the_prompt(self):
        """T-5829: tonight's local grow admitted 0 of 13 (10 unfit): the proposer must know what a card fits."""
        w = Writer(json.dumps({"requests": []}))
        cardauthor.propose(self.p, n=3, ask=w, root=self.repo)
        system = cardauthor.PROPOSE_SYSTEM
        for rule in ("ONE file kind", "deterministic", "no cross-file judgement"):
            self.assertIn(rule, system)
        for card in ("py-outline", "py-none-guard"):  # two admitted examples, read from the shipped cards
            self.assertIn(card, w.asked[0][1])
        self.assertIn("Fit examples", w.asked[0][1])
        for ex in cardauthor.FIT_EXAMPLES:
            self.assertTrue(ex in w.asked[0][1])
        self.assertEqual(len(cardauthor.FIT_EXAMPLES), 2)
        for card in ("py-outline", "py-none-guard"):  # the examples name cards that still ship
            self.assertTrue(os.path.isdir(os.path.join(c.PLUGIN_ROOT, "cards", card)))

    def test_propose_drops_are_counted_by_reason_and_sampled(self):
        self.request("count the words in a text file")
        w = Writer(json.dumps({"requests": [
            {"request": "Count the words in a text file.", "why": "docs"},  # near a filed one
            {"request": "x", "why": ""},  # short
            "not an object",  # shape
            {"request": 5},  # shape
            {"request": "list the imports of a Python file", "why": "dep tasks"}]}))
        r = cardauthor.propose(self.p, n=5, ask=w, root=self.repo)
        self.assertEqual(r["added"], ["list the imports of a Python file"])
        self.assertEqual(r["dropped"], {"near": 1, "short": 1, "shape": 2})
        self.assertEqual(len(r["samples"]), 3)
        self.assertEqual(r["samples"][0]["reason"], "near a filed request")
        self.assertIn("Count the words", r["samples"][0]["text"])
        gone = cardauthor.propose(self.p, n=5, ask=Writer(json.dumps({"requests": "none"})), root=self.repo)
        self.assertEqual(gone["dropped"], {"shape": 1})  # a reply with no list of requests

    def test_propose_drops_reach_the_grow_line(self):
        self.request("count the words in a text file")
        w = Writer(json.dumps({"requests": [{"request": "count the words in a text file", "why": ""}, {"request": "y"}]}), "no json")
        r = cardauthor.grow(self.p, batch=3, max_calls=2, ask=w, root=self.repo, mine=False)
        self.assertEqual(r["proposed"], 0)
        self.assertEqual(r["dropped"], {"near": 1, "short": 1})
        line = cardauthor.grow_line(r)
        self.assertIn("proposed 0 (dropped: near 1, short 1; e.g. ", line)
        self.assertIn("near a filed request", line)
        self.assertEqual(r["dropped_samples"][0]["reason"], "near a filed request")

    def test_grow_chunks_the_ideas_ask_for_a_writer_that_answers_only_small_asks(self):
        """T-5863: tonight `--batch 30` asked one call for 30 ideas and got 0 with no reason; `--batch 5` rounds got 4-5."""
        words = "alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima mike november oscar papa".split()
        asked, made = [], []

        class Small(Writer):
            def __call__(self, system, prompt, writer, paid):
                if "Propose up to " not in prompt:
                    return "no card", "local-model"
                n = int(prompt.split("Propose up to ")[1].split(" ")[0])
                asked.append(n)
                if n > 5:  # a local model that loses the thread over a long list
                    return json.dumps({"requests": []}), "local-model"
                out = []
                for _ in range(n):
                    k = len(made)
                    made.append(k)
                    uniq = " ".join(words[(k * m + d) % 16] + str(k) for m, d in ((1, 0), (5, 3), (7, 9)))  # kin to no other
                    out.append({"request": f"list {uniq} entries", "why": "docs"})
                return json.dumps({"requests": out}), "local-model"

        r = cardauthor.grow(self.p, batch=30, ask=Small(), root=self.repo, mine=False)  # no --max-calls: chunks go on
        self.assertTrue(asked and max(asked) <= 5, asked)  # each ask is a chunk of at most 5
        self.assertGreaterEqual(r["proposed"], 10, r)
        self.assertEqual(r["proposed"], sum(asked), r)  # every chunk answered in full: nothing dropped as near

    def test_grow_chunks_stop_at_the_first_chunk_that_yields_nothing_and_say_why(self):
        w = Writer(json.dumps({"requests": []}), json.dumps({"requests": [{"request": "never asked for twice here"}]}))
        r = cardauthor.grow(self.p, batch=30, ask=w, root=self.repo, mine=False, ideas=30)
        self.assertEqual((r["proposed"], len(w.asked)), (0, 1), r)  # one empty chunk ends the ideas, no hammering
        self.assertEqual(r["dropped"], {"empty": 1})
        self.assertIn("proposed no requests", r["dropped_samples"][0]["reason"])
        self.assertIn("empty 1", cardauthor.grow_line(dict(r, remaining=0)))
        for reply_text in ("no json here", ""):  # an unparsable or blank answer is named too
            got = cardauthor.propose(self.p, n=3, ask=Writer(reply_text), root=self.repo)
            self.assertEqual(sum(got["dropped"].values()), 1, got)
            self.assertTrue(got["samples"][0]["reason"], got)

    def test_grow_chunks_keep_the_call_budget(self):
        good = lambda k: json.dumps({"requests": [{"request": f"list the zulu{k}{i} entries of text{k} file"} for i in range(5)]})  # noqa: E731
        w = Writer(good(1), good(2), good(3), good(4))
        r = cardauthor.grow(self.p, batch=30, max_calls=3, ask=w, root=self.repo, mine=False, ideas=30)
        ideas = [a for a in w.asked if "Propose up to" in a[1]]
        self.assertEqual(len(ideas), 2, r)  # under max_calls the ideas chunk on, up to max_calls - 1: one call stays for the drafts

    def test_grow_with_one_call_says_no_ideas_were_asked(self):
        w = Writer(json.dumps({"requests": []}))
        r = cardauthor.grow(self.p, batch=10, max_calls=1, ask=w, root=self.repo, mine=False)
        self.assertEqual(w.asked, [], r)  # the one call is the drafts', and none was pending
        self.assertIn("no ideas asked", r["error"], r)
        self.assertIn("no ideas asked", cardauthor.grow_line(dict(r, remaining=0)))

    def test_unfit_and_covered_reasons_are_plain_text(self):
        got = cardauthor.author(self.p, {"text": "rename the thing across the repo"}, ask=Writer("=== unfit\nno job \x1b[2J here", "=== unfit\nno job \x1b[2J here"), root=self.repo)
        self.assertEqual(got["verdict"], "unfit", got)
        self.assertNotIn("\x1b", got["reason"], got)  # a local writer's reason is printed by grow's line

    def test_propose_strips_control_characters_from_a_reply_and_from_the_filed_rows(self):
        """adversary: an ESC sequence in a reply was filed raw and read back raw into grow's log line."""
        bad = "list the red lines of a very long log file for the team \x1b[31mNOW\x1b[0m please"
        w = Writer(json.dumps({"requests": [{"request": bad, "why": "docs\x1b]0;evil\x07"}]}))
        got = cardauthor.propose(self.p, n=1, ask=w, root=self.repo)
        self.assertEqual(len(got["added"]), 1, got)
        self.assertNotIn("\x1b", got["added"][0])
        cc_path = callcards.requests_path()
        c.append_line(cc_path, json.dumps({"title": bad, "why": "x\x1b[2J", "source": "propose", "count": 1}))  # an old row
        for q in cardauthor.requests():
            self.assertNotIn("\x1b", q["text"] + q["why"])

    def test_propose_survives_a_writer_that_gives_nothing(self):
        r = cardauthor.propose(self.p, n=3, ask=Writer("no json here"), root=self.repo)
        self.assertEqual(r["added"], [])
        self.assertIn("no JSON", r["error"])


class Cli(Base):
    def test_card_grow_with_nothing_pending_calls_no_writer(self):
        r = json.loads(self.fm("card", "grow", "--json").stdout)
        self.assertEqual((r["admitted"], r["calls"], r["remaining"], r["stopped"]), ([], 0, 0, "done"))
        self.assertIn("0 request(s) left", self.fm("card", "grow").stdout)

    def test_card_author_needs_the_request_and_grow_a_batch(self):
        r = self.fm("card", "author", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sampo card author", r.stderr)
        self.assertIn("--batch", self.fm("card", "grow", "--batch", "0", check=False).stderr)


def one_file(tests=TESTS):
    return ("=== count-words.card.py\n#@ card.json\n" + json.dumps(CARD) + "\n#@ gen.py\n" + GEN
            + "#@ check.py\n" + CHECK + "#@ tests.json\n" + json.dumps(tests) + "\n")


class Parse(unittest.TestCase):
    def test_onefile_and_four_file_replies_hold_the_same_files(self):
        parts = cardauthor.parse(one_file())
        self.assertEqual(set(parts), {"card.json", "gen.py", "check.py", "tests.json"})
        self.assertEqual((json.loads(parts["card.json"]), parts["gen.py"], parts["check.py"], json.loads(parts["tests.json"])),
                         (CARD, GEN, CHECK, TESTS))
        self.assertEqual(parts, cardauthor.parse(one_file().replace("\n", "\r\n")))
        self.assertEqual(parts, cardauthor.parse(one_file().split("\n", 1)[1].replace("#@", "===")))

    def test_onefile_rejects_ambiguous_or_unsafe_parts_before_staging(self):
        good = one_file()
        for bad in (good.replace("#@ gen.py", "#@ ../gen.py"), good.replace("#@ gen.py", "#@ check.py"),
                    good.replace("count-words.card.py", "mismatch.card.py"),
                    good.replace("count-words.card.py", "../count-words.card.py"),
                    good + "=== covered\ncount-words\n", good + good, good + "#@ cardkit.py\npass\n",
                    good.replace(GEN, "x" * (65 << 10) + "\n"), good.replace(GEN, ""),
                    good.replace('"name":', '"name": "other", "name":', 1), good.replace("#@ tests.json", ""),
                    good.replace(json.dumps(CARD), "null"), good.replace(json.dumps(TESTS), "[NaN]")):
            with self.subTest(head=bad[:64]):
                with self.assertRaises(ValueError) as ctx:
                    cardauthor.parse(bad)
                self.assertNotIsInstance(ctx.exception, (cardauthor.Unfit, cardauthor.Covered))
    def test_parse_takes_the_files_object_and_writes_json_files_as_text(self):
        files = cardauthor.parse(reply())
        self.assertEqual(json.loads(files["card.json"])["name"], "count-words")
        self.assertIsInstance(json.loads(files["tests.json"]), list)
        self.assertEqual(files["gen.py"], GEN)

    def test_parse_takes_files_as_blocks_so_code_needs_no_escaping(self):
        text = ("Here it is.\n=== card.json\n" + json.dumps(CARD) + "\n=== gen.py\n```python\n" + GEN + "```\n"
                "=== check.py\n" + CHECK + "\n=== tests.json\n```json\n" + json.dumps(TESTS) + "\n```\n")
        files = cardauthor.parse(text)
        self.assertEqual(sorted(files), ["card.json", "check.py", "gen.py", "tests.json"])
        self.assertEqual(files["gen.py"], GEN)  # the fence a model wraps code in is not part of the file
        self.assertEqual(files["check.py"], CHECK)
        self.assertEqual(json.loads(files["tests.json"]), TESTS)
        with self.assertRaises(cardauthor.Unfit) as e:
            cardauthor.parse("=== unfit\na chat, not a tool\n")
        self.assertEqual(str(e.exception), "a chat, not a tool")
        with self.assertRaises(ValueError) as e:
            cardauthor.parse("=== gen.py\nprint(1)\n")
        self.assertIn("card.json", str(e.exception))

    def test_parse_takes_python_only_as_gen_and_check(self):
        # review: the card's folder comes first on the runner's path, so a draft's cardkit.py or json.py would stand
        # in for the real module (a check that never fails)
        for name in ("cardkit.py", "json.py", "helpers.py"):
            with self.subTest(name=name), self.assertRaises(ValueError) as e:
                cardauthor.parse(json.dumps({"files": {"card.json": CARD, "gen.py": "x", name: "x"}}))
            self.assertIn("file name", str(e.exception))

    def test_parse_refuses_what_is_not_a_card(self):
        for text, why in (("no braces", "no JSON object"), ('{"files": {"gen.py": "x"}}', "card.json"),
                          (json.dumps({"files": dict({"card.json": CARD}, **{f"f{i}.py": "x" for i in range(9)})}),
                           "files at most"),
                          (json.dumps({"files": {"card.json": CARD, "gen.py": "x" * (65 << 10)}}), "too big"),
                          ('{"files": {"card.json": null}}', "card.json is empty"),
                          (json.dumps({"files": {"card.json": CARD, "gen.py": "  "}}), "gen.py is empty")):
            with self.assertRaises(ValueError) as e:
                cardauthor.parse(text)
            self.assertIn(why, str(e.exception))


class FactsEquality(unittest.TestCase):  # T-14517 review (adversary): NaN is itself as JSON facts, and 1 is not true
    def test_a_nan_fact_equals_itself_and_one_is_not_true(self):
        self.assertTrue(callcards._same({"x": float("nan")}, {"x": float("nan")}))
        self.assertFalse(callcards._same({"a": 1}, {"a": True}))
        self.assertEqual(callcards.facts_diff({"a": 1}, {"a": True}), ["a: expected 1, got true"])


class ExportPrivacy(SampoTestCase):
    def setUp(self):
        super().setUp()
        from pathlib import Path
        self.src = Path(self.tmp, "count-words")
        self.src.mkdir()
        self.out = Path(self.tmp, "export")
        self.terms = Path(c.state_dir(), c.PRIVATE_TERMS)
        self.terms.parent.mkdir(parents=True, exist_ok=True)
        (self.src / "card.json").write_text(json.dumps(CARD))
        (self.src / "gen.py").write_bytes(GEN.replace("\n", "\r\n").encode())
        cards = mock.patch.object(callcards, "cards", return_value=({"count-words": {"dir": str(self.src)}}, {}))
        cards.start()
        self.addCleanup(cards.stop)

    def export(self):
        return cardauthor.export("count-words", str(self.out))

    def test_a_clean_export_copies_the_exact_source_and_digest_and_a_failed_replacement_changes_neither(self):
        result = self.export()
        self.assertEqual(result["digest"], callcards._digest(self.src).hexdigest())
        self.assertEqual((self.out / "count-words" / "gen.py").read_bytes(), (self.src / "gen.py").read_bytes())
        before = {p: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.terms.write_text(json.dumps(["*.node.invalid", 'Spool"Name']))
        for name, body in (("gen.py", "# /home/alpha/sample"), ("extra.md", "10.1.2.3"),
                           ("file.txt", "tx.node.invalid"), ("tests.json", json.dumps([{'Spool"Name': "data"}])),
                           ("card.json", json.dumps({"title": 'Spool"Name'}))):
            original = (self.src / name).read_bytes() if (self.src / name).exists() else None
            (self.src / name).write_text(body)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "^private content in card export$"):
                self.export()
            self.assertEqual({p: p.read_bytes() for p in self.out.rglob("*") if p.is_file()}, before)
            if original is None:
                (self.src / name).unlink()
            else:
                (self.src / name).write_bytes(original)

    def test_private_names_and_unreadable_terms_refuse_before_staging(self):
        (self.src / "card.json").write_text("{}")  # only the directory and file names carry these terms
        for forbidden in ("count-words", "gen.py"):
            self.terms.write_text(json.dumps([forbidden]))
            with self.subTest(term=forbidden), self.assertRaisesRegex(ValueError, "^private content in card export$"):
                self.export()
            self.assertFalse(self.out.exists())
        self.terms.write_text("{")
        with self.assertRaises(c.PrivateTermsUnreadable):
            self.export()
        self.assertFalse(self.out.exists())

    def test_auxiliary_json_is_screened_and_unknown_suffixes_never_reach_export(self):
        self.terms.write_text(json.dumps(["SpoolName"]))
        invalid = self.src / "cases.JsOn"
        invalid.write_text(r'{"label": "Spool\u004eame"}')
        with self.assertRaisesRegex(ValueError, "file name"):
            self.export()
        self.assertFalse(self.out.exists())
        invalid.unlink()
        path = self.src / "cases.json"
        for body, why in ((r'{"label": "Spool\u004eame"}', "private content in card export"),
                          ('{"bad"', "cannot screen JSON in card export")):
            path.write_text(body)
            with self.subTest(reason=why), self.assertRaisesRegex(ValueError, "^" + why + "$"):
                self.export()
            self.assertFalse(self.out.exists())
        path.write_text(r'{"label": "clean\u0021"}')
        self.export()
        self.assertEqual((self.out / "count-words" / path.name).read_bytes(), path.read_bytes())

    def test_a_duplicate_key_cannot_hide_an_escaped_term_and_broken_json_never_leaves_the_source(self):
        self.terms.write_text(json.dumps(["SpoolName"]))
        path = self.src / "tests.json"
        path.write_text(r'{"case":"Spool\u004eame","case":"clean"}')
        with self.assertRaisesRegex(ValueError, "^private content in card export$"):
            self.export()
        path.write_text('{"bad"')
        with self.assertRaisesRegex(ValueError, "^cannot screen JSON in card export$") as caught:
            self.export()
        self.assertIsNone(caught.exception.__context__)
        self.assertFalse(self.out.exists())


class ExportLinks(unittest.TestCase):  # T-14517 review 2: a link where the export writes a file is refused, never followed
    def test_a_link_at_an_export_file_is_refused_and_its_target_is_untouched(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, FOREMAN_STATE=tmp):
            src = os.path.join(tmp, "store", "count-words")
            os.makedirs(src)
            for fn, text in (("card.json", "{}"), ("gen.py", "x = 1\n")):
                with open(os.path.join(src, fn), "w") as f:
                    f.write(text)
            out = os.path.join(tmp, "out")
            dst = os.path.join(out, "count-words")
            os.makedirs(dst)
            victim = os.path.join(tmp, "victim.txt")
            with open(victim, "w") as f:
                f.write("keep me\n")
            os.symlink(victim, os.path.join(dst, "gen.py"))
            with mock.patch.object(callcards, "cards", return_value=({"count-words": {"dir": src}}, {})):
                with self.assertRaises(ValueError):
                    cardauthor.export("count-words", out)
            with open(victim) as f:
                self.assertEqual(f.read(), "keep me\n")


class Rubric(unittest.TestCase):  # T-14525: the three unfit reasons the calibration found wrong are said in the writer's rules
    def test_the_writer_is_told_a_new_tool_and_a_failed_draft_are_never_unfit(self):
        self.assertIn("never unfit for being new", cardauthor.SYSTEM)
        self.assertIn("failed test, never unfit", cardauthor.SYSTEM)
        self.assertIn("named from the catalogue", cardauthor.SYSTEM)


class ExportKeepsForeignFiles(unittest.TestCase):  # T-14517 review 3: a file the card and its manifest do not name is kept
    def test_a_hand_placed_file_in_the_export_folder_is_refused_and_kept(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, FOREMAN_STATE=tmp):
            src = os.path.join(tmp, "store", "count-words")
            os.makedirs(src)
            with open(os.path.join(src, "gen.py"), "w") as f:
                f.write("x = 1\n")
            with open(os.path.join(src, "card.json"), "w") as f:
                f.write("{}")
            out = os.path.join(tmp, "out")
            os.makedirs(os.path.join(out, "count-words"))
            note = os.path.join(out, "count-words", "notes.txt")
            with open(note, "w") as f:
                f.write("keep\n")
            with mock.patch.object(callcards, "cards", return_value=({"count-words": {"dir": src}}, {})):
                with self.assertRaises(ValueError):
                    cardauthor.export("count-words", out)
            with open(note) as f:
                self.assertEqual(f.read(), "keep\n")

    def test_a_file_the_previous_manifest_listed_is_removed_on_re_export(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, FOREMAN_STATE=tmp):
            src = os.path.join(tmp, "store", "count-words")
            os.makedirs(src)
            with open(os.path.join(src, "gen.py"), "w") as f:
                f.write("x = 1\n")
            with open(os.path.join(src, "card.json"), "w") as f:
                f.write("{}")
            with open(os.path.join(src, "old.txt"), "w") as f:
                f.write("old\n")
            out = os.path.join(tmp, "out")
            with mock.patch.object(callcards, "cards", return_value=({"count-words": {"dir": src}}, {})):
                cardauthor.export("count-words", out)
                os.unlink(os.path.join(src, "old.txt"))
                cardauthor.export("count-words", out)
            self.assertEqual(sorted(os.listdir(os.path.join(out, "count-words"))), ["card.json", "gen.py"])


class ReplyAndManifest(SampoTestCase):  # T-13894: a repeated block name, a FIFO manifest, control characters in a key
    def test_two_blocks_of_one_name_are_refused_not_last_one_wins(self):
        with self.assertRaises(ValueError):
            cardauthor.parse("=== gen.py\nprint(1)\n=== gen.py\nprint(2)\n")

    def test_a_pycache_folder_is_skipped_and_a_plain_file_of_that_name_is_refused(self):  # T-11837
        d = os.path.join(self.tmp, "card")
        os.makedirs(os.path.join(d, "__pycache__"))
        with open(os.path.join(d, "card.json"), "w") as f:
            f.write("{}")
        self.assertEqual(cardauthor._folder_files(d), {"card.json": "{}"})
        os.rmdir(os.path.join(d, "__pycache__"))
        with open(os.path.join(d, "__pycache__"), "w") as f:
            f.write("counted by the digest, so two folders that differ in it are not the same card")
        with self.assertRaisesRegex(ValueError, "__pycache__"):
            cardauthor._folder_files(d)

    def test_a_fifo_manifest_is_refused_without_hanging(self):
        folder = os.path.join(self.tmp, "fifo-card")
        os.makedirs(folder)
        os.mkfifo(os.path.join(folder, "manifest.json"))
        res = cardauthor.import_card(folder)
        self.assertEqual(res["verdict"], "rejected")
        self.assertTrue(res["reason"].startswith("manifest:"), res["reason"])

    def test_a_manifest_over_a_card_files_size_is_refused_after_a_capped_read(self):
        folder = os.path.join(self.tmp, "big-card")
        os.makedirs(folder)
        with open(os.path.join(folder, "manifest.json"), "wb") as f:
            f.truncate(8 << 30)  # a sparse 8 GB file: a whole read would fill the memory
        res = cardauthor.import_card(folder)
        self.assertEqual((res["verdict"], res["reason"]), ("rejected", "manifest: over 64 KB"))

    def test_a_control_character_in_a_manifest_key_never_reaches_the_reason(self):
        folder = os.path.join(self.tmp, "keyed-card")
        os.makedirs(os.path.join(folder, "count-words"))
        for fn in ("card.json", "gen.py"):  # a card folder must hold a card.json
            with open(os.path.join(folder, "count-words", fn), "w") as f:
                f.write("{}\n" if fn == "card.json" else "x\n")
        man = {"name": "count-words", "digest": "0" * 64,
               "files": {"gen.py": "0" * 64, "bad\x1b[2J.txt": "0" * 64}}
        with open(os.path.join(folder, "manifest.json"), "w") as f:
            json.dump(man, f)
        res = cardauthor.import_card(folder)
        self.assertEqual(res["verdict"], "rejected")
        self.assertIn("changed since the export", res["reason"])
        self.assertNotIn("\x1b", res["reason"])


class IdeasHelpNamesTheCap(unittest.TestCase):  # T-7305: the --ideas help says the --max-calls cap it is under
    def test_ideas_help_names_max_calls_and_the_chunk_split(self):
        import argparse
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        helps = [a.help for sp in sub.choices.values() for a in sp._actions if "--ideas" in a.option_strings]
        self.assertEqual(len(helps), 1, helps)
        self.assertIn("--max-calls", helps[0])
        self.assertIn("M-1 calls of 5 ideas", helps[0])


if __name__ == "__main__":
    unittest.main()
