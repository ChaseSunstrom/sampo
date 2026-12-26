"""T-5897: sampo.userwords, the user's own prompt words to one guarded verb: what matches, what is quoted away, one use."""
import datetime
import os
import unittest
import unittest.mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import userwords as uw


def asked(text):
    return [(v.name, a) for v, a in uw.find(text)]


class Matcher(unittest.TestCase):
    def test_the_budget_phrases(self):
        every = {"triggers": ["discovered", "followup", "self"], "budget": "unlimited"}
        for said, want in (("set the self filed tasks to unlimited", every),
                           ("Set the self-filed tasks to unlimited.", every),
                           ("make self captured tasks unlimited", every),
                           ("give unlimited self filed tasks", every),
                           ("you can set the self filed tasks to unlimited, stop being shy about it", every),
                           ("let follow-ups file no limit", {"triggers": ["followup"], "budget": "unlimited"}),
                           ("allow discovered tasks without a limit", {"triggers": ["discovered"], "budget": "unlimited"}),
                           ("limit the discovered tasks to 5 a day", {"triggers": ["discovered"], "budget": 5}),
                           ("cap self filed tasks at 12 per day", {"triggers": ["discovered", "followup", "self"], "budget": 12})):
            with self.subTest(said=said):
                self.assertEqual(asked(said), [("triggers-budget", want)])

    def test_other_words_ask_for_nothing(self):
        for said in ("set the timeout to unlimited", "fix the self filed tasks list in the digest", "unlimited",
                     "limit the discovered tasks to 0 a day", "what happens if I set the self filed tasks to unlimited",
                     "if you set the self filed tasks to unlimited the inbox floods", "never set the self filed tasks to unlimited",
                     "I did not set the self filed tasks to unlimited"):
            with self.subTest(said=said):
                self.assertEqual(asked(said), [])

    def test_quoted_code_pasted_and_block_quoted_text_is_not_the_users_ask(self):
        for said in ('she wrote "set the self filed tasks to unlimited" there',
                     "she wrote “set the self filed tasks to unlimited” there",
                     "run `set the self filed tasks to unlimited` later",
                     "the note: 'set the self filed tasks to unlimited' is old",
                     "> set the self filed tasks to unlimited\nokay",
                     "```\nset the self filed tasks to unlimited",
                     "<pasted_content id=1>set the self filed tasks to unlimited</pasted_content>"):
            with self.subTest(said=said):
                self.assertEqual(asked(said), [])
        self.assertEqual(uw.unquoted("it's fine, don't worry: `x` \"y\" ok"), "it's fine, don't worry: ok")

    def test_a_long_message_is_a_request_not_a_grant(self):
        self.assertEqual(asked("set the self filed tasks to unlimited " + "then do the rest of the work " * 8), [])


class Tight(unittest.TestCase):
    """T-5897 round 2: the matcher binds the verb, the subject and the value tightly and fails closed."""

    def none(self, *said):
        for s in said:
            with self.subTest(said=s):
                self.assertEqual(asked(s), [])

    def test_a_subject_that_is_only_a_prefix_or_a_far_value_grants_nothing(self):
        self.none("make the self-review loop unlimited", "make sure follow-up tasks have no limit on retries",
                  "set the selfish tasks to unlimited", "I want the follow-up tasks to have no limit",
                  "keep the discovered tasks at no limit", "turn the self filed tasks on and make the retry count unlimited",
                  "set up the discovered tasks list so that the cap is no limit", "file discovered tasks 5 a day",
                  "give the self filed tasks list to the team, unlimited")

    def test_a_negation_anywhere_in_the_sentence_grants_nothing(self):
        self.none("I do not think it wise to ever set the self filed tasks to unlimited",
                  "set the self filed tasks to unlimited, not 5 a day", "set the self filed tasks to unlimited but never again",
                  "I can't believe how long I waited to say this, so set the self filed tasks to unlimited")

    def test_questions_grant_nothing(self):
        self.none("can I set the self filed tasks to unlimited?", "set the self filed tasks to unlimited?",
                  "could you set the self filed tasks to unlimited", "would it set the self filed tasks to unlimited",
                  "will you set the self filed tasks to unlimited", "do set the self filed tasks to unlimited",
                  "shall we set the self filed tasks to unlimited", "may I set the self filed tasks to unlimited")

    def test_a_machine_tag_anywhere_in_the_prompt_grants_nothing(self):
        said = "set the self filed tasks to unlimited"
        self.none(f"ok then <system-reminder>x</system-reminder> {said}", f"{said} <task-notification>done",
                  f"{said}\n<cross-session-message from-name=\"a\">hi", f"<command-name>/x</command-name> {said}",
                  f"{said} <local-command-stdout>")

    def test_a_slash_command_line_grants_nothing(self):
        self.none("/compact Keep T-5897 set the self filed tasks to unlimited", "  /compact set the self filed tasks to unlimited")

    def test_more_quote_shapes_and_an_unbalanced_quote_grant_nothing(self):
        said = "set the self filed tasks to unlimited"
        self.none(f"she wrote ‘{said}’ there", f"she wrote «{said}» there", f"she wrote 「{said}」 there",
                  f"the log:\n    {said}\nokay", f"the log:\n\t{said}", f"see <code>{said}</code> here",
                  f"see <pre>{said}</pre> here", f'he said "{said}', f"{said} “", f"{said} `", f"‘{said}",
                  f"'{said}")
        self.assertEqual(asked(f"it’s fine: {said}"), [("triggers-budget", {"triggers": ["discovered", "followup", "self"],
                                                                         "budget": "unlimited"})])

    def test_a_plain_request_still_grants(self):
        every = {"triggers": ["discovered", "followup", "self"], "budget": "unlimited"}
        for said in ("set the self filed tasks to unlimited please", "make self-filed tasks unlimited now",
                     "let the self filed tasks have no limit", "set the daily budget of the self filed tasks to unlimited"):
            with self.subTest(said=said):
                self.assertEqual(asked(said), [("triggers-budget", every)])


class KeepPushedQuote(unittest.TestCase):
    """T-5938 review: the sentence the verb stores as the standing ship's quote is the sentence that asks, not the message."""

    def why(self, said):
        found = [a for v, a in uw.find(said) if v.name == "standing-ship"]
        return found[0]["why"] if found else None

    def test_the_quote_is_the_asking_sentence_alone(self):
        self.assertEqual(self.why("The train is slow today. Please keep pushing to main! Then rest."), "Please keep pushing to main!")
        self.assertEqual(self.why("Thanks for the fix; keep main pushed. Next, the docs."), "keep main pushed.")
        self.assertEqual(self.why("keep pushing to main"), "keep pushing to main")

    def test_a_dot_inside_a_word_does_not_end_the_sentence(self):
        self.assertEqual(self.why("on v1.2 keep pushing to origin/main"), "on v1.2 keep pushing to origin/main")


class PoliteShipAsk(unittest.TestCase):
    """T-6359: a polite request ("can you make sure to keep pushing to main?") is the user's standing-ship ask; a real
    question, a negation, a quote, a paste or a second question in the same message is still not."""

    def why(self, said):
        found = [a for v, a in uw.find(said) if v.name == "standing-ship"]
        return found[0]["why"] if found else None

    def test_the_user_recorded_wordings_are_the_ask(self):
        for said in ("and can you make sure to keep pushing to main?", "can you make sure to keep pushing to main?",
                     "could you keep pushing to main?", "would you keep main pushed?", "will you keep pushing to main?",
                     "can you keep main pushed please?", "please keep main pushed"):
            with self.subTest(said=said):
                self.assertIsNotNone(self.why(said))

    def test_the_quote_is_the_polite_sentence_with_its_question_mark(self):
        self.assertEqual(self.why("and can you make sure to keep pushing to main? thanks"),
                         "and can you make sure to keep pushing to main?")
        self.assertEqual(self.why("Thanks for the fix; can you keep main pushed?"), "can you keep main pushed?")
        self.assertEqual(self.why("why is main behind, can you keep pushing to main?"), None)

    def test_a_real_question_is_not_the_ask(self):
        for said in ("why is main not pushed?", "should we keep pushing to main?", "do you want me to keep pushing to main?",
                     "can I keep pushing to main?", "why is main behind the remote, keep pushing to main?",
                     "can you keep pushing to main? why is it behind?", "why is it behind? can you keep pushing to main?",
                     "please keep main pushed. why is it behind?"):
            with self.subTest(said=said):
                self.assertIsNone(self.why(said))

    def test_a_request_wrapping_an_information_question_is_not_the_ask(self):
        # T-6359 review (HIGH): the words between the request and the ask must be request words, not a question's
        for said in ("can you tell me whether we should keep pushing to main?", "can you explain why we should keep pushing to main?",
                     "can you check if we should keep pushing to main?", "could you tell me if main should keep pushing?"):
            with self.subTest(said=said):
                self.assertIsNone(self.why(said))

    def test_a_trailing_please_is_the_polite_form_unless_it_opens_a_question(self):
        self.assertEqual(self.why("keep pushing to main, please?"), "keep pushing to main, please?")
        self.assertIsNone(self.why("should we keep pushing to main, please?"))

    def test_a_negation_or_a_quote_or_a_paste_is_not_the_ask(self):
        for said in ("can you not keep pushing to main?", 'he said "can you make sure to keep pushing to main?"',
                     "“can you make sure to keep pushing to main?”",
                     "<pasted_content>can you keep pushing to main?</pasted_content>"):
            with self.subTest(said=said):
                self.assertIsNone(self.why(said))


class OneUse(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def grants(self):
        return [e for e in c.ledger_events(self.p, ["user_grant"])]

    def test_apply_runs_the_verb_logs_the_prompt_and_is_spent_for_the_expiry(self):
        from sampo import triggers
        now = datetime.datetime.now(datetime.timezone.utc)
        said = "set the self filed tasks to unlimited"
        lines = uw.apply(self.p, said, session="s1", now=now)
        self.assertEqual(len(lines), 1)
        self.assertIn("unlimited", lines[0])
        self.assertEqual(triggers.row(self.p, "self")["budget"], "unlimited")
        rows = self.grants()
        self.assertEqual([r["data"]["verb"] for r in rows], ["triggers-budget"])
        self.assertIn(said, rows[0]["data"]["prompt"])
        self.assertEqual(rows[0]["data"]["expires_s"], uw.EXPIRY_S)
        again = uw.apply(self.p, said, session="s1", now=now)  # the newest grant: spent, and it says so
        self.assertEqual(len(again), 1)
        self.assertIn("already on the ledger", again[0])
        self.assertEqual(len(self.grants()), 1)
        later = now + datetime.timedelta(seconds=uw.EXPIRY_S + 5)  # the row is older than the expiry: a new grant
        self.assertEqual(len(uw.apply(self.p, said, session="s1", now=later)), 1)

    def test_unlimited_then_a_number_then_unlimited_applies_the_third(self):
        from sampo import triggers
        now = datetime.datetime.now(datetime.timezone.utc)
        for said, want in (("set the self filed tasks to unlimited", "unlimited"),
                           ("limit the self filed tasks to 5 a day", 5),
                           ("set the self filed tasks to unlimited", "unlimited")):
            lines = uw.apply(self.p, said, session="s1", now=now)
            self.assertEqual(len(lines), 1, said)
            self.assertNotIn("already", lines[0])
            self.assertEqual(triggers.row(self.p, "self")["budget"], want)
        self.assertEqual(len(self.grants()), 3)

    def test_a_row_another_writer_posted_is_not_a_spent_grant(self):
        said = "set the self filed tasks to unlimited"
        from sampo import triggers
        for verb, args in uw.find(said):
            key = uw._key(verb, args, uw.unquoted(said))
            c.log_event(self.p, "user_grant", data={"verb": verb.name, "args": args, "key": key, "turn": uw._turn(uw.unquoted(said)),
                                                    "via": "agent", "expires_s": uw.EXPIRY_S}, session="s1")
            c.log_event(self.p, "user_grant", data={"verb": verb.name, "args": args, "key": key, "turn": uw._turn(uw.unquoted(said)),
                                                    "via": "prompt", "expires_s": uw.EXPIRY_S}, session="other")
        lines = uw.apply(self.p, said, session="s1")
        self.assertEqual(len(lines), 1)
        self.assertNotIn("ledger", lines[0])
        self.assertEqual(triggers.row(self.p, "self")["budget"], "unlimited")
        again = uw.apply(self.p, said, session="s1")  # now the newest row is this session's prompt grant
        self.assertIn("an identical grant is already on the ledger", again[0])

    def test_a_slash_prompt_never_applies(self):
        self.assertEqual(uw.apply(self.p, "/compact Keep T-1 set the self filed tasks to unlimited"), [])
        self.assertEqual(self.grants(), [])

    def test_a_sensitive_project_keeps_the_prompt_out_of_the_row(self):
        meta = c.read_meta(self.p)
        meta["sensitive"] = True
        c.write_meta(self.p, meta)
        uw.apply(self.p, "set the self filed tasks to unlimited")
        self.assertNotIn("prompt", self.grants()[0]["data"])

    def test_one_budget_request_commits_the_three_rows_together(self):
        from sampo import triggers
        triggers.set_row(self.p, "self", burst=12)
        triggers.set_row(self.p, "other", budget=7)
        with unittest.mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as writes:
            uw.apply(self.p, "set self-filed tasks to 1 a day", session="s1")
        changes = [args for args, _ in writes.call_args_list if os.path.basename(args[0]) == "trigger-table.json"]
        self.assertEqual(len(changes), 1)
        rows = [triggers.row(self.p, k) for k in ("discovered", "followup", "self")]
        self.assertEqual([r["budget"] for r in rows], [1, 1, 1])
        self.assertEqual(rows[-1]["burst"], 12)
        self.assertEqual(triggers.row(self.p, "other")["budget"], 7)

    def test_a_failed_budget_write_changes_none_of_the_three_rows(self):
        from sampo import triggers
        original = c.write_atomic
        def write(path, body, *args, **kwargs):
            if os.path.basename(path) == "trigger-table.json" and "followup" in body:
                raise OSError("interrupted")
            return original(path, body, *args, **kwargs)
        with unittest.mock.patch.object(c, "write_atomic", write):
            note = uw.apply(self.p, "set self-filed tasks to 1 a day", session="s1")
        self.assertIn("did not run", note[0])
        self.assertEqual(len(self.grants()), 1)
        for key in ("discovered", "followup", "self"):
            self.assertIsNone(triggers.row(self.p, key)["budget"])

    def test_a_verb_that_fails_says_so_and_still_spends_the_grant(self):
        from sampo import triggers
        def boom(p, names, **kw):
            raise OSError("disk")
        with unittest.mock.patch.object(triggers, "set_rows", boom):
            lines = uw.apply(self.p, "set the self filed tasks to unlimited")
        self.assertIn("did not run", lines[0])
        self.assertEqual(len(self.grants()), 1)


class XOfX(unittest.TestCase):  # T-3318: "X of X" is a layer on top of X; each depth applies X to the one before
    def test_x_of_x(self):
        self.assertEqual(uw.of_of("when I said kalevala of kalevala, I mean it"), ("kalevala", 2))
        self.assertEqual(uw.of_of("kalevala\tof\tkalevala"), ("kalevala", 2))  # any whitespace between the words
        self.assertEqual(uw.of_of("Genesis of genesis of GENESIS"), ("genesis", 3))
        self.assertIsNone(uw.of_of("kalevala of genesis"))
        self.assertIsNone(uw.of_of("the kalevala epic"))
        self.assertEqual(uw.layers("kalevala", 3), [{"depth": 1, "applies": "kalevala", "to": None},
                                                    {"depth": 2, "applies": "kalevala", "to": 1},
                                                    {"depth": 3, "applies": "kalevala", "to": 2}])
        self.assertEqual(uw.layers("kalevala", 0), uw.layers("kalevala", 1))  # never fewer than the base layer


class ClassifyIncoming(unittest.TestCase):  # T-4104: a small unit joins the active task it touches, not a new one
    active = [{"id": "T-1", "scope": ["plugin/lib/sampo/away.py"]}]

    def test_classify_incoming(self):
        small = ["plugin/lib/sampo/away.py"]
        for kind in ("subtask", "follow-up", "finding"):
            with self.subTest(kind=kind):
                self.assertEqual(uw.classify_incoming(kind, small, self.active), {"kind": kind, "merge_into": "T-1"})
        self.assertEqual(uw.classify_incoming("task", small, self.active), {"kind": "task", "merge_into": "T-1"})  # S-tier size
        self.assertEqual(uw.classify_incoming("task", small + ["a.py", "b.py"], self.active),
                         {"kind": "task", "merge_into": None})  # a 3-file task keeps its own record
        self.assertEqual(uw.classify_incoming("request", small, self.active), {"kind": "request", "merge_into": None})
        self.assertEqual(uw.classify_incoming("finding", ["docs/x.md"], self.active), {"kind": "finding", "merge_into": None})
        with self.assertRaises(ValueError):
            uw.classify_incoming("chore", small, self.active)

    def test_kind_of_maps_sources(self):  # T-4104: a user's ask is a request; the other sources file as their kinds
        self.assertEqual({s: uw.kind_of(s) for s in ("user", "followup", "discovered", "self", "cross-project")},
                         {"user": "request", "followup": "follow-up", "discovered": "finding", "self": "task",
                          "cross-project": "task"})


class PushGrantTable(unittest.TestCase):
    """T-6590: a push to main is granted only by one plain affirmative steer. The steer reader's word tests moved to
    test_core (T-4918: the grant is the explicit field); the prompt verb (find_keep_pushed) is still tested here."""

    def test_the_prompt_verb_grants_only_a_plain_keep_pushed_sentence(self):
        def why(said):
            found = [a for v, a in uw.find(said) if v.name == "standing-ship"]
            return found[0]["why"] if found else None
        self.assertIsNotNone(why("keep pushing to main."))
        for said in ("keep pushing to main, it is forbidden", "keep pushing to main unless the build is red",
                     "keep pushing to main if the build is green", "keep pushing to main once the tests pass",
                     "never keep main pushed", "keep pushing to main, no exceptions",
                     'The spec says "keep pushing to main" is fine.', "“Keep main pushed” is what the spec says."):
            with self.subTest(said=said):  # T-6590: a quoted ask is the words, not the user's ask
                self.assertIsNone(why(said))


class UserSaid(ForemanTestCase):  # T-11810: a user-only switch is said in plain words, and each refusal names that sentence
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_every_user_only_switch_has_a_sentence_or_a_written_reason(self):
        import fmguard
        for sub in fmguard.USER_ONLY_FM:
            self.assertTrue(sub in fmguard.USER_WORDS or fmguard.NO_USER_WORDS.get(sub), f"{sub}: no sentence, no reason")
        self.assertEqual(sorted(set(fmguard.USER_WORDS) - set(fmguard.USER_ONLY_FM)), [])
        self.assertEqual(sorted(set(fmguard.NO_USER_WORDS) & set(fmguard.USER_WORDS)), [])

    def test_each_sentence_a_refusal_names_is_read_back_to_its_own_verb(self):
        import fmguard
        for sub, (_, sentence) in fmguard.USER_WORDS.items():
            if sentence:
                self.assertEqual([v.name for v, _ in uw.find(sentence)], ["project-switch"], sentence)
        self.assertEqual(fmguard._said("posture", ["lite"]), "sampo posture lite")
        self.assertIsNone(fmguard._said("claude-bench", ["worker", "x"]), "a worker declaration is not the switch")
        for rest in (["set", "discovered", "--budget", "5"], ["set", "self", "--budget", "unlimited"]):
            said = fmguard._said("triggers", rest)
            self.assertEqual([v.name for v, _ in uw.find(said)], ["triggers-budget"], said)
        self.assertIsNone(fmguard._said("triggers", ["set", "discovered", "--route", "inbox"]))
        # only the switch's own plain form is offered a sentence: another word, --project or -C is a different grant
        self.assertEqual(fmguard._said("posture", ["lite", "--json"]), "sampo posture lite")
        self.assertIsNone(fmguard._said("posture", ["lite", "--project", "x"]))
        self.assertIsNone(fmguard._said("posture", ["lite", "-C", "x"]))
        self.assertIsNone(fmguard._said("claude-bench", ["worker", "on"]))
        self.assertIsNone(fmguard._said("triggers", ["set", "discovered", "--budget", "5", "--project", "x"]))

    def test_a_switch_said_in_plain_words_is_set_and_logged_and_other_words_are_not(self):
        self.assertIn("Posture lite", uw.apply(self.p, "sampo posture lite", session="s1")[0])
        self.assertEqual(c.read_meta(self.p).get("posture"), "lite")
        uw.apply(self.p, "sampo approve-reads on", session="s1")
        self.assertTrue(c.read_meta(self.p).get("approve_reads"))
        self.assertEqual(uw.find("please run sampo posture lite now"), [])
        self.assertEqual(uw.find("should I run sampo posture lite?"), [])
        self.assertEqual(uw.find("sampo posture full"), [])

    def test_a_prompt_on_the_command_line_is_not_taken_as_a_persons_typing(self):  # T-11810 review: claude "sampo posture lite"
        from sampo import hooks
        self.assertTrue(hooks._argv_carries((1, "s", ["claude", "sampo posture lite"]), "sampo posture lite"))
        self.assertTrue(hooks._argv_carries((1, "s", ["claude", "--model", "x", "Sampo posture lite."]), "sampo posture lite"))
        self.assertFalse(hooks._argv_carries((1, "s", ["claude", "--model", "opus"]), "sampo posture lite"))
        self.assertFalse(hooks._argv_carries((1, "s", ["claude"]), "sampo posture lite"))
        self.assertTrue(hooks._argv_carries(None, "sampo posture lite"), "no Claude Code found: refused, not given")


if __name__ == "__main__":
    unittest.main()
