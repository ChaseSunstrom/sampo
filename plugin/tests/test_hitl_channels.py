"""T-10555. Inspect real channel settings and local readiness without sending a test message."""
# map-links: plugin/lib/sampo/hitl.py plugin/lib/sampo/cli.py
import io
import json
import os
from unittest import mock

from helpers import after
from test_hitl_policy import Fixture
from sampo import core as c, hitl


class ChannelReadiness(Fixture):
    def test_order_and_unavailable_channels_visible_with_no_command_or_card(self):
        self.project(review={"mode": "ask", "channels": ["other", "terminal", "notify-command", "page"]})
        got = self.fm_json("gate", "channels")
        self.assertEqual(got["stages"]["review"], ["other", "terminal", "notify-command", "page"])
        self.assertEqual(got["channels"]["other"]["status"], "unknown")
        self.assertEqual(got["channels"]["notify-command"]["status"], "unset")
        self.assertEqual(got["channels"]["page"]["status"], "unavailable")
        for name in ("other", "notify-command", "page"):
            proc = self.fm("gate", "test", name, "--json", check=False)
            self.assertEqual(proc.returncode, 1)
            self.assertFalse(json.loads(proc.stdout)["ready"])
        self.assertEqual(self.fm("gate", "test", check=False).returncode, 1)
        self.assertEqual(self.fm("gate", "test", "terminal", "--channel", "page", check=False).returncode, 1)

    def test_configured_command_stays_private_and_is_not_executed(self):
        c.update_meta(self.p, notify="private-configured-command")
        before = c.read_meta(self.p)
        with mock.patch("sampo.serve._notify", side_effect=AssertionError("external action")):
            got = hitl.channel_status(self.p, "notify-command")
        self.assertEqual(got["status"], "configured")
        self.assertFalse(got["accepts_approval"])
        out = self.fm("gate", "test", "notify-command", "--json").stdout
        self.assertNotIn("private-configured-command", out)
        self.assertEqual(json.loads(out), got)
        self.assertEqual(c.read_meta(self.p), before)

    def test_agent_with_terminal_still_cannot_answer_and_readiness_does_not_ask(self):
        with mock.patch.object(hitl, "agent_session", return_value="agent"), \
                mock.patch.object(hitl.sys.stdin, "isatty", return_value=True), \
                mock.patch.object(hitl, "_terminal_yes", side_effect=AssertionError("must not prompt")):
            self.assertFalse(hitl.channel_status(self.p, "terminal")["ready"])
            self.project(land={"mode": "ask", "channels": ["notify-command", "terminal"]})
            self.assertIsNotNone(hitl.stage_hold(self.p, "land", None, "land", "sampo land"))


class Deliveries(Fixture):
    """T-10555: a held stage is told over the channels its setting names, in order. A channel tells and never takes an answer:
    no text that goes out holds the ask's token or its command, and nothing posted back changes anything."""

    TOKEN = "abc123"

    def setUp(self):
        super().setUp()
        self.sent = []
        for patcher in (mock.patch.dict(hitl.CHANNELS), mock.patch.object(hitl.secrets, "token_hex", side_effect=self.hexes)):
            patcher.start()
            self.addCleanup(patcher.stop)
        hitl.register("fake", lambda p, card, text: self.sent.append(text))

        def broken(p, card, text):
            raise OSError("the service is down")
        hitl.register("broken", broken)

    def hexes(self, n=32):
        return self.TOKEN if n == 3 else os.urandom(n).hex()  # open_ask makes the token of 3 bytes

    def hold(self, stage="land", verb="lane land", command="sampo lane land T-0001 --why hunter2word"):
        with mock.patch.object(hitl, "agent_session", return_value="agent"):
            return hitl.stage_hold(self.p, stage, ["T-0001"], verb, command)

    def test_an_ask_goes_to_each_channel_in_order_and_a_failed_one_is_on_record(self):
        self.project(land={"mode": "ask", "channels": ["broken", "nosuch", "fake", "inbox-file"]})
        held = self.hold()
        self.assertIn("held: the land stage asks", held)
        self.assertIn("told over fake, inbox-file", held)
        (card,) = hitl.pending_asks(self.p)
        self.assertIn(f"{self.p.slug}: ask {card['id']}: lane land waits at the land stage (T-0001).", self.sent[0])
        self.assertIn("Answer in your own terminal on that machine: sampo gate pending", self.sent[0])
        (row,) = c.ledger_events(self.p, ["ask_sent"])
        self.assertEqual(row["data"]["sent"], ["fake", "inbox-file"])
        self.assertEqual(row["data"]["failed"], {"broken": "the service is down", "nosuch": "no such channel"})
        self.assertIn("told already", self.hold(), "a loop that meets the same hold tells nothing again")
        self.assertEqual((len(self.sent), len(hitl.pending_asks(self.p))), (1, 1))
        self.assertIn("sampo lane land T-0001", self.fm("gate", "pending").stdout, "the command is named on this machine only")

    def test_what_a_channel_said_when_it_failed_is_kept_without_the_users_private_words(self):  # T-10555 review
        terms = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        with open(terms, "w") as f:
            json.dump(["orchardhost"], f)

        def broken(p, card, text):
            raise OSError("no route from /home/someone/x to orchardhost")

        def spoils(p, card, text):
            with open(terms, "w") as f:
                f.write("{")  # the list goes bad while the message is out
            raise OSError("no route to orchardhost")
        hitl.register("broken", broken)
        hitl.register("spoils", spoils)
        self.project(land="ask")
        card = {"id": "x", "stage": "land", "task": None, "expires": after(600)}
        out = dict(hitl.deliver(self.p, card, "hello", ["broken", "spoils"]))
        os.remove(terms)
        (row,) = c.ledger_events(self.p, ["ask_sent"])
        self.assertEqual(row["data"]["failed"], out)
        self.assertIn("no route from ~/x to ", out["broken"])
        self.assertNotIn("orchardhost", json.dumps(out))
        self.assertIn("private-term list cannot be read", out["spoils"])

    def test_a_stage_left_on_the_terminal_files_and_sends_nothing(self):
        self.project(land="ask")
        self.assertTrue(self.hold().endswith("types yes at the prompt"))
        self.assertEqual((hitl.pending_asks(self.p), c.ledger_events(self.p, ["ask_sent"])), ([], []))

    def test_a_person_at_the_terminal_answers_there_and_a_yes_closes_the_ask(self):
        self.project(land={"mode": "ask", "channels": ["fake"]})
        at_terminal = mock.Mock(isatty=lambda: True)
        with mock.patch.object(hitl, "agent_session", return_value=""), mock.patch.object(hitl.sys, "stdin", at_terminal):
            with mock.patch.object(hitl, "_terminal_yes", return_value=False):
                self.assertIn("held:", hitl.stage_hold(self.p, "land", ["T-0001"], "lane land", "x"))
            self.assertEqual((self.sent, hitl.pending_asks(self.p)), ([], []), "who did not say yes here is not told elsewhere")
            self.hold()
            with mock.patch.object(hitl, "_terminal_yes", return_value=True):
                self.assertIsNone(hitl.stage_hold(self.p, "land", ["T-0001"], "lane land", "x"))
        self.assertEqual(hitl.pending_asks(self.p), [])

    def test_no_text_that_goes_out_holds_the_token_or_the_command(self):
        from sampo import live
        out = os.path.join(self.tmp, "told")
        c.update_meta(self.p, notify=f"printf %s \"$1\" > {out}")
        self.project(land={"mode": "ask", "channels": ["terminal", "notify-command", "inbox-file", "page", "fake"]})
        err = io.StringIO()
        with mock.patch.object(hitl, "confinement", return_value=""), mock.patch.object(hitl.sys, "__stderr__", err), \
                mock.patch.dict(os.environ, CLAUDECODE="1", SAMPO_FACTORY_HUB_URL="http://127.0.0.1:8787"):
            held = self.hold()
            self.assertIn("told over terminal, notify-command, inbox-file, page, fake", held)
            self.assertTrue(hitl.channel_status(self.p, "page")["ready"])
        self.assertNotIn("token_hash", hitl.pending_asks(self.p)[0], "no text shows a token, so no card holds one to find")
        meta = c.read_meta(self.p)
        for typed in ("yes, go on", f"yes {self.TOKEN}"):
            self.assertEqual(hitl.resolve_asks(self.p, meta, typed), [], "and no prompt is asked for one")
        self.assertEqual(len(meta["pending_asks"]), 1)
        with open(hitl.inbox_path(self.p), encoding="utf-8") as f, open(out, encoding="utf-8") as g, \
                open(hitl._page_path(self.p), encoding="utf-8") as h:
            texts = {"terminal": err.getvalue(), "inbox": f.read(), "notify": g.read(), "page file": h.read(), "fake": self.sent[0]}
        texts["report"] = json.dumps(live._asks_feed([self.p]))
        for where, text in texts.items():
            self.assertIn("lane land waits", text, where)
            for secret in (self.TOKEN, "hunter2word", "sampo lane land"):
                self.assertNotIn(secret, text, where)
        self.assertNotIn(self.TOKEN, held + json.dumps(c.ledger_events(self.p, ["ask_sent"])))

    def test_nothing_that_comes_back_over_a_channel_answers(self):
        from sampo.factory import collab
        self.project(land={"mode": "ask", "channels": ["inbox-file", "fake"]})
        self.hold()
        with open(hitl.inbox_path(self.p), "a", encoding="utf-8") as f:
            f.write(f"yes {self.TOKEN}\n")
        page = {"messages": [{"seq": 1, "to_session": "sampo-asks", "text": f"yes {self.TOKEN}", "from": "m1"}]}
        mail = []
        collab.agent_tick(mock.Mock(post=lambda path, body: page), {"machine_id": "m"}, lambda to, text, **k: mail.append(to),
                          os.path.join(self.tmp, "cursor"))
        before = c.read_meta(self.p)
        self.fm("gate", "pending")
        self.hold()
        self.assertEqual(mail, ["sampo-asks"], "a line to that name is mail like any other")
        self.assertEqual(c.read_meta(self.p), before)
        self.assertEqual((len(hitl.pending_asks(self.p)), c.ledger_events(self.p, ["ask_answered"])), (1, []))

    def test_a_private_word_never_leaves_and_an_unreadable_list_stops_the_message(self):
        self.project(land={"mode": "ask", "channels": ["fake"]}, ship={"mode": "ask", "channels": ["fake"]})
        with mock.patch.object(c, "private_terms", return_value=["wombat"]):
            self.hold(verb=f"lane wombat in {os.path.expanduser('~')}/x\nnext")
        self.assertEqual(len(self.sent), 1)
        for word in ("wombat", os.path.expanduser("~"), "\n"):
            self.assertNotIn(word, self.sent[0])
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable("x")):
            self.assertIn("the ask was not sent", self.hold("ship"))
        self.assertEqual(len(self.sent), 1)

    def test_asks_told_to_the_page_at_once_are_all_kept(self):
        import threading
        import time
        real = hitl.page_asks

        def slowly(p):
            rows = real(p)
            time.sleep(0.05)
            return rows
        with mock.patch.dict(os.environ, SAMPO_FACTORY_HUB_URL="http://127.0.0.1:8787"), mock.patch.object(hitl, "page_asks", slowly):
            asks = [threading.Thread(target=hitl._page_deliver, args=(self.p, {"id": f"n{i}", "expires": after(600), "note": True}, "x"))
                    for i in range(4)]
            for t in asks:
                t.start()
            for t in asks:
                t.join(30)
        self.assertEqual(sorted(r["id"] for r in real(self.p)), ["n0", "n1", "n2", "n3"])

    def test_a_sensitive_project_sends_nothing(self):
        from sampo import live
        self.project(land={"mode": "ask", "channels": ["fake", "page", "inbox-file"]}, outward={"mode": "notify", "channels": ["fake"]})
        with mock.patch.dict(os.environ, SAMPO_FACTORY_HUB_URL="http://127.0.0.1:8787"):
            self.hold()
            self.assertEqual(len(live._asks_feed([self.p])), 1)
            c.update_meta(self.p, sensitive=True, pending_asks=[])
            self.assertIn("held:", self.hold())
            self.assertIsNone(hitl.stage_hold(self.p, "outward", None, "x", "y"))
        self.assertEqual((len(self.sent), hitl.pending_asks(self.p), live._asks_feed([self.p])), (1, [], []))

    def test_a_terminal_and_a_notify_command_that_reach_nobody_say_so(self):
        self.project(land={"mode": "ask", "channels": ["terminal", "notify-command"]})
        with mock.patch.dict(os.environ, CLAUDECODE=""), mock.patch.object(hitl.sys, "stdin", None):
            self.assertIn("no channel took the ask", self.hold())
