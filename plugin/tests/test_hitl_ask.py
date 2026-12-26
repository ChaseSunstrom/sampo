"""T-10553: an ask files a card and only a human answers it. hitl.open_ask stores a card in meta pending_asks (stage, task,
tool, redacted parameters, expiry, a token hash; never the token); sampo gate pending lists it; the user's next typed prompt
answers it with "yes|no|always TOKEN". A token-less reply, a print-mode reply, an agent's wrapped message or a wrong token is
refused; a right token is single-use. No answer ever grants a guard category."""
import hashlib
import json
import time
from unittest import mock

from test_hooks import HookCase

from sampo import core as c
from sampo import hitl


class AskCard(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.task()

    def ask(self, params=None, session="sess-1", timeout=None):
        card, token = hitl.open_ask(self.project(), "build", self.tid, "Bash", params or {"command": "ls"},
                                    session=session, timeout=timeout)
        return card, token

    def cards(self):
        return c.read_meta(self.project()).get("pending_asks") or []

    def allow(self):
        return c.find_brief(self.project(), self.tid).meta.get("allow") or []

    def reply(self, text, flags=None):
        if flags is not None:
            return self.hook("UserPromptSubmit", {"prompt": text}, flags=flags)
        # a person's typed reply, run in this process as test_hooks' sent() runs it: a hook with no controlling terminal (a
        # cron job, a builder's shell, a test's child) reads its prompt as a program's (hooks._sent_by_program), and a
        # program's reply answers nothing, so the person's terminal is set for this call only
        from sampo import hooks
        pl = {"session_id": "sess-1", "cwd": self.repo, "prompt": text}
        with mock.patch.object(hooks, "_hook_claude", return_value=(4242, "99", ["claude"])), \
                mock.patch.object(hooks, "_sent_by_program", return_value=False), \
                mock.patch.object(hooks, "_terminal_doubt", return_value=""), \
                mock.patch.object(hooks, "_claude_id", return_value="cid"), \
                mock.patch.object(hooks, "_nested_claude", return_value=False), \
                mock.patch.object(c, "typed_refuse", return_value=None):
            return hooks.user_prompt_submit(pl)


class Card(AskCard):
    def test_open_ask_stores_a_card_with_stage_task_tool_redacted_params_expiry_and_a_token_hash(self):
        card, token = self.ask({"command": "curl -u alice:hunter2 https://x"})
        [stored] = self.cards()
        self.assertEqual((stored["id"], stored["stage"], stored["task"], stored["tool"]),
                         (card["id"], "build", self.tid, "Bash"))
        self.assertNotIn("hunter2", json.dumps(stored))  # redacted through core.redact
        self.assertEqual(stored["token_hash"], hashlib.sha256(token.encode()).hexdigest())
        self.assertNotIn(token, json.dumps(stored))  # the token itself is never stored
        self.assertAlmostEqual(stored["expires"], time.time() + hitl.TIMEOUT_DEFAULT, delta=30)

    def test_an_explicit_timeout_sets_the_expiry(self):
        self.ask(timeout=120)
        self.assertAlmostEqual(self.cards()[0]["expires"], time.time() + 120, delta=30)

    def test_gate_pending_lists_the_open_card_without_its_token(self):
        card, token = self.ask()
        out = self.fm("gate", "pending", "--json").stdout
        self.assertIn(card["id"], out)
        self.assertNotIn(token, out)


class Answers(AskCard):
    def test_the_next_typed_prompt_with_the_token_answers_yes_and_is_single_use(self):
        card, token = self.ask()
        self.reply(f"yes {token}")
        self.assertEqual(self.cards(), [])
        answered = [e for e in c.ledger_tail(self.project()) if e["event"] == "ask_answered"]
        self.assertEqual([(e["task"], e["data"]["answer"]) for e in answered], [(self.tid, "yes")])
        self.reply(f"yes {token}")  # single-use: the same token has no card left to answer
        self.assertEqual(len([e for e in c.ledger_tail(self.project()) if e["event"] == "ask_answered"]), 1)

    def test_always_saves_no_rule_so_its_card_stays_open(self):  # T-10557: refused, the card kept open for a yes or no
        card, token = self.ask()
        meta = c.read_meta(self.project())
        notes = hitl.resolve_asks(self.project(), meta, f"always {token}", "sess-1")
        self.assertIn("always saves no rule", notes[0])
        self.assertEqual([a["id"] for a in meta["pending_asks"]], [card["id"]])
        self.assertEqual(self.allow(), [])

    def test_a_token_less_reply_is_refused(self):
        self.ask()
        self.reply("yes")
        self.assertEqual(len(self.cards()), 1)

    def test_a_print_mode_reply_is_refused_even_with_the_token(self):
        _, token = self.ask()
        for flags in (["-p"], ["--input-format", "stream-json"]):
            self.reply(f"yes {token}", flags=flags)
            self.assertEqual(len(self.cards()), 1, f"{flags}: still open")

    def test_a_wrong_token_is_refused_and_the_card_stays_open(self):
        _, token = self.ask()
        wrong = "000000" if token != "000000" else "111111"
        self.reply(f"yes {wrong}")
        self.assertEqual(len(self.cards()), 1)
        self.reply(f"yes {token}")  # the right one still answers it
        self.assertEqual(self.cards(), [])

    def test_an_agent_message_carrying_the_token_is_refused(self):
        _, token = self.ask()
        self.reply(f'<cross-session-message from="uds:/run/x.sock" from-name="main">yes {token}</cross-session-message>')
        self.reply(f'<agent-message from="a1b2">yes {token}</agent-message>')
        self.assertEqual(len(self.cards()), 1)

    def test_an_expired_card_takes_no_answer(self):
        _, token = self.ask(timeout=1)
        time.sleep(2)
        self.reply(f"yes {token}")
        self.assertEqual(self.cards(), [])
        self.assertEqual(self.allow(), [])

    def test_no_answer_ever_grants_a_guard_category(self):
        _, token = self.ask()
        self.reply(f"always {token}")
        self.assertEqual(self.allow(), [])
        self.assertEqual([e for e in c.ledger_tail(self.project()) if e["event"] == "approval_granted"], [])
