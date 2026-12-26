"""T-2688 (M-13's need): each AskUserQuestion answer is a ledger row, so what the user takes, overrides or dismisses
can be learned from. The ledger held 55 approvals and no refusal: chat-ask declines were logged, questions never."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import hooks


class QuestionAnswers(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def rows(self):
        path = os.path.join(self.p.dir, "ledger.jsonl")
        with open(path, encoding="utf-8") as f:
            return [row["data"] for row in map(json.loads, f) if row.get("event") == "question_answered"]

    def payload(self, answers):
        qs = [{"question": "Which store?", "header": "Store", "multiSelect": False,
               "options": [{"label": "SQLite (Recommended)"}, {"label": "Postgres"}]},
              {"question": "Ship now?", "header": "Ship", "multiSelect": False,
               "options": [{"label": "Yes"}, {"label": "No"}]},
              {"question": "Name?", "header": "Name", "multiSelect": False,
               "options": [{"label": "alpha"}, {"label": "beta"}]}]
        return {"tool_name": "AskUserQuestion", "tool_use_id": "q1", "session_id": "s", "cwd": self.repo,
                "tool_input": {"questions": qs, "answers": answers}, "tool_response": {}}

    def test_refusals_count_separately_from_questions_that_reached_the_user(self):
        self.fm("autonomy", "full")
        self.addCleanup(self.fm, "autonomy", "standard")
        pl = self.payload({})
        self.assertTrue(hooks._ask_denial(pl))
        refused, = c.ledger_events(self.p, ("question_refused",))
        self.assertNotIn("Which store", json.dumps(refused))
        self.assertNotIn("SQLite", json.dumps(refused))
        self.assertNotIn("Store", json.dumps(refused))
        hooks.post_tool_use_failure(dict(pl, error="blocked by hook"))
        report = self.fm_json("outcomes", "--questions")
        self.assertEqual((report["refused"], report["calls"], report["asked"], report["dismissed"]), (1, 0, 0, 0))
        self.assertEqual(self.fm("outcomes", "--questions", "--none").returncode, 0)
        self.assertEqual(self.fm_json("outcomes", "--questions", "--since", "2999-01-01")["refused"], 0)
        self.fm("autonomy", "standard")
        self.assertIsNone(hooks._ask_denial(pl))
        hooks.post_tool_use_failure(dict(pl, session_id="other", error="dismissed"))
        self.assertEqual(self.fm("outcomes", "--questions", "--none", check=False).returncode, 1)

    def test_an_unattended_run_never_asks_whatever_the_autonomy(self):  # T-8347
        pl = self.payload({})
        with mock.patch.object(hooks, "_headless", return_value=False), \
                mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": self.repo}):
            self.assertIsNone(hooks._ask_denial(pl), "standard autonomy with a person there: the prompt")
        with mock.patch.object(hooks, "_headless", return_value=True):
            for call in (pl, dict(pl, cwd=self.tmp)):
                self.assertIn("nobody can answer", hooks._ask_denial(call))
            self.assertIsNone(hooks._ask_denial(dict(pl, tool_name="Grep")))
        self.assertEqual(len(c.ledger_events(self.p, ("question_refused",))), 1)

    def test_a_cd_into_a_standard_project_does_not_bring_the_question_back(self):  # T-8347
        self.fm("autonomy", "full")
        self.addCleanup(self.fm, "autonomy", "standard")
        with mock.patch.object(hooks, "_headless", return_value=False):
            with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": self.repo}):
                self.assertIn("full autonomy", hooks._ask_denial(dict(self.payload({}), cwd=self.tmp)))
            with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": ""}):
                self.assertIsNone(hooks._ask_denial(dict(self.payload({}), cwd=self.tmp)))

    def test_a_failed_attempt_to_log_does_not_allow_the_question(self):
        with mock.patch.object(c, "project_autonomy", return_value="full"), \
                mock.patch.object(c, "log_event", side_effect=OSError("full disk")) as log:
            self.assertIn("refused", hooks._ask_denial(self.payload({})))
            self.assertIs(log.call_args.kwargs["wait"], False)

    def test_answers_split_into_default_other_and_typed(self):
        hooks.post_tool_use(self.payload({"Which store?": "SQLite (Recommended)", "Ship now?": "No",
                                            "Name?": "gamma, my own"}))
        (row,) = self.rows()
        self.assertEqual((row["asked"], row["default"], row["other"], row["typed"], row["dismissed"]),
                         (3, 1, 1, 1, False))
        self.assertEqual(row["headers"], ["Store", "Ship", "Name"])

    def test_a_dismissed_question_is_a_row(self):
        hooks.post_tool_use_failure(dict(self.payload({}), error="The user doesn't want to proceed"))
        (row,) = self.rows()
        self.assertEqual((row["asked"], row["dismissed"]), (3, True))

    def test_other_tools_log_nothing(self):
        hooks.post_tool_use({"tool_name": "Read", "tool_input": {"file_path": "x"}, "session_id": "s",
                               "cwd": self.repo})
        self.assertEqual(self.rows(), [])

    def test_outcomes_questions_counts_since_and_none_fails_when_any_was_asked(self):
        # T-2840: the 'stop asking me questions' steer (2026-11-03) needs a check fm decide --check can run
        self.assertEqual(self.fm("outcomes", "--questions", "--none").returncode, 0, "none asked yet")
        hooks.post_tool_use(self.payload({"Which store?": "SQLite (Recommended)", "Ship now?": "No"}))
        got = self.fm_json("outcomes", "--questions")
        self.assertEqual((got["calls"], got["asked"], got["default"], got["other"], got["dismissed"]), (1, 3, 1, 1, 0))
        self.assertEqual(self.fm("outcomes", "--questions", "--none", check=False).returncode, 1)
        later = self.fm_json("outcomes", "--questions", "--since", "2999-01-01")
        self.assertEqual(later["calls"], 0, "nothing at or after --since")

    def test_a_permission_prompt_is_an_ask_too(self):
        # T-2857: 'stop asking me for stuff' came two minutes after an fm ask's permission prompt
        c.log_event(self.p, "approval_granted", task="T-0001", data={"allow": ["core"], "via": "prompt"})
        c.log_event(self.p, "approval_declined", task="T-0001", data={"allow": ["destructive"]})
        got = self.fm_json("outcomes", "--questions")
        self.assertEqual((got["calls"], got["prompts"]), (0, 2))
        self.assertEqual(self.fm("outcomes", "--questions", "--none", check=False).returncode, 1)
        self.assertIn("2 permission prompt", self.fm("outcomes", "--questions", check=False).stdout)


class FullAutonomyAsks(ForemanTestCase):  # T-14920: under full autonomy no printed line names AskUserQuestion
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_an_urgent_ask_under_full_is_decided_and_standard_still_asks(self):
        self.fm("autonomy", "full")
        self.addCleanup(self.fm, "autonomy", "standard")
        out = self.fm("decide", "--ask", "Ship it?", "--default", "yes", "--urgent").stdout
        self.assertIn("Decided (full autonomy)", out)
        self.assertNotIn("Urgent", out)
        self.fm("autonomy", "standard")
        self.assertIn("Urgent: ask the user now", self.fm("decide", "--ask", "Ship it?", "--default", "yes", "--urgent").stdout)

    def test_the_digest_and_next_action_decide_under_full(self):
        self.fm("decide", "--ask", "Pick a name?", "--default", "alpha")  # standard: it waits in the ask digest
        self.assertIn("AskUserQuestion", self.fm("decide", "--digest").stdout)
        self.fm("autonomy", "full")
        self.addCleanup(self.fm, "autonomy", "standard")
        digest = self.fm("decide", "--digest").stdout
        self.assertIn("Under full autonomy, take each default", digest)
        self.assertNotIn("AskUserQuestion", digest)
        nxt = self.fm("next").stdout
        self.assertIn("take each default now", nxt)
        self.assertNotIn("AskUserQuestion", nxt)
        self.assertIn('--answer N', nxt, "the line names the form that records an answer")
        self.assertNotIn("record it (sampo decide --digest)", nxt, "--digest only lists the asks")

    def test_the_ideas_wording_follows_the_autonomy_level(self):
        self.assertEqual(c.ask_or_decide(self.p, "ASK", "DECIDE"), "ASK")
        with mock.patch.object(c, "effective_autonomy", return_value="full"):
            self.assertEqual(c.ask_or_decide(self.p, "ASK", "DECIDE"), "DECIDE")
