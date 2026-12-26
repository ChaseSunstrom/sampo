"""T-10538. Chat and issue actions through the local fake, including held and refused messages."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from fixtures import fake_chat_issues as fci
from sampo.connectors import chat, gateway, issues, outbox, perms, registry  # chat and issues register their kinds on import
from test_connectors_gateway import as_person

FAKE = "placeholder-for-tests"


class Kinds(ForemanTestCase):
    def test_the_chat_kind_registers_channels_and_messages_as_read_and_send_as_send(self):
        kind = registry.kind("chat")
        self.assertEqual(kind.actions["channels"].access, "read")
        self.assertEqual(kind.actions["messages"].access, "read")
        self.assertEqual(kind.actions["messages"].params, ("channel",))
        self.assertEqual(kind.actions["send"].access, "send")
        self.assertEqual(kind.actions["send"].params, ("channel", "text"))

    def test_the_issues_kind_registers_list_and_read_as_read_and_create_and_comment_as_act(self):
        kind = registry.kind("issues")
        self.assertEqual(kind.actions["list"].access, "read")
        self.assertEqual(kind.actions["read"].access, "read")
        self.assertEqual(kind.actions["create"].access, "act")
        self.assertEqual(kind.actions["create"].params, ("title", "body"))
        self.assertEqual(kind.actions["comment"].access, "act")
        self.assertEqual(kind.actions["comment"].params, ("id", "body"))


class Service(ForemanTestCase):
    """Each test runs against its own local fake, with an empty store, and a connector pointed at it."""

    def setUp(self):
        super().setUp()
        as_person(self)
        self.server, self.base = fci.start()
        self.addCleanup(fci.stop, self.server)
        self.path = os.path.join(self.tmp, "connectors.json")
        self.env = {"TRACKER_CONN": FAKE}
        self.events = []

    def cfg(self, **over):
        cfg = {"url": self.base, "allow_private": True}
        cfg.update(over)
        return cfg

    def posts(self):
        return [r for r in fci.REQUESTS if r["method"] == "POST"]


class Chat(Service):
    def test_channels_and_messages_are_read_through_the_fake(self):
        kind = registry.kind("chat")
        out = kind.call("channels", {}, self.cfg(), self.env)
        self.assertEqual(out["ok"], True)
        self.assertEqual(out["channels"], ["general", "ops"])
        out = kind.call("messages", {"channel": "general"}, self.cfg(), self.env)
        self.assertEqual(out["messages"], [{"id": 1, "text": "hello"}])

    def test_a_post_is_held_as_a_draft_by_default_and_reaches_nobody(self):
        registry.add(self.path, "team", "chat", config=self.cfg())
        perms.set_rule(self.path, "team", "allow", "access:send")
        args = {"channel": "general", "text": "hi"}
        res = gateway.call(self.path, "team", "send", args, "task:T-10538")
        self.assertEqual(res.status, "draft")
        self.assertEqual(outbox.held(self.path)[0]["args"], args)
        self.assertEqual(self.posts(), [])
        with self.assertRaises(registry.ConnectorError):
            registry.get(self.path, "team").call("send", args, path=self.path, actor="task:T-10538")
        self.assertEqual(self.posts(), [])

    def test_a_refused_delivery_is_never_booked_as_sent(self):
        registry.add(self.path, "team", "chat", config=self.cfg())
        perms.set_rule(self.path, "team", "allow", "access:send")
        held = gateway.call(self.path, "team", "send", {"channel": "general", "text": "hi"}, "task:T-10538")
        with self.assertRaises(registry.ConnectorError):
            outbox.send(self.path, held.data["id"], person=lambda: False)
        self.assertEqual(len(outbox.held(self.path)), 1)
        self.assertEqual(self.posts(), [])

    def test_mode_send_auto_is_not_a_draft_the_kind_posts_at_once(self):
        """mode.send=auto (the outbox's, c6) means the send is delivered at once and recorded sent: the kind posts, or the
        outbox would record a send that reached nobody as sent."""
        out = registry.kind("chat").call("send", {"channel": "general", "text": "hi"},
                                         self.cfg(**{"mode.send": "auto"}), self.env)
        self.assertNotIn("draft", out)
        self.assertEqual(out["ok"], True)
        self.assertEqual(fci.CHANNELS["general"][-1]["text"], "hi")

    def test_draft_false_does_not_override_the_gateway_default(self):
        for value in (0, "false", "no", "off", False):
            with self.subTest(draft=value), self.assertRaises(registry.ConnectorError):
                registry.kind("chat").call("send", {"channel": "general", "text": "hi"},
                                           self.cfg(draft=value), self.env)
        self.assertEqual(self.posts(), [])

    def test_a_channel_name_with_a_slash_cannot_reach_another_path(self):
        out = registry.kind("chat").call("messages", {"channel": "general/../../issues"}, self.cfg(), self.env)
        self.assertEqual(out["ok"], False)
        self.assertEqual(out["status"], 404)
        self.assertTrue(all(r["path"].startswith("/channels/") for r in fci.REQUESTS))

    def test_a_dot_segment_as_a_channel_name_is_refused_before_it_is_sent(self):
        for name in (".", ".."):
            with self.assertRaisesRegex(registry.ConnectorError, "channel"):
                registry.kind("chat").call("messages", {"channel": name}, self.cfg(), self.env)
        self.assertEqual(fci.REQUESTS, [])

    def test_a_send_without_text_is_refused(self):
        for text in ("", "   "):
            with self.assertRaisesRegex(registry.ConnectorError, "text"):
                registry.kind("chat").call("send", {"channel": "general", "text": text}, self.cfg(), self.env)
        self.assertEqual(fci.REQUESTS, [])

    def test_a_held_send_through_the_gateway_is_drafted_after_a_yes_and_still_reaches_nobody(self):
        registry.add(self.path, "team", "chat", config=self.cfg())
        held = gateway.call(self.path, "team", "send", {"channel": "general", "text": "hi"}, "task:T-10538",
                            environ=self.env, ledger=self.events.append)
        self.assertEqual(held.status, "pending")
        self.assertEqual(self.posts(), [])
        done = gateway.answer(self.path, held.event_id, True, person=lambda: True, environ=self.env, ledger=self.events.append)
        self.assertEqual(done.status, "draft")
        self.assertEqual(outbox.held(self.path)[0]["id"], done.data["id"])
        self.assertTrue(done.data["draft"])
        self.assertEqual(self.posts(), [])


class Outbox(Service):
    """The outbox (c6 of T-10492) is the one gate on a send when the connector sets mode.send: auto delivers it at once
    and records sent, draft holds it until a person sends it. The chat kind must not draft a second time over that gate,
    or the outbox records a send that reached nobody as sent."""

    def add(self, **over):
        registry.add(self.path, "team", "chat", config=self.cfg(**over))
        perms.set_rule(self.path, "team", "allow", "access:send")

    def test_bad_message_values_are_refused_before_creating_or_replacing_a_draft(self):
        self.add()
        for args in ({"channel": "general", "text": " "}, {"channel": "..", "text": "hello"}):
            res = gateway.call(self.path, "team", "send", args, "task:T-10538")
            self.assertEqual(res.status, "failed")
        self.assertEqual(outbox.held(self.path), [])
        draft = outbox.submit(self.path, "team", "send", {"channel": "general", "text": "hi"}, "task:T-10538")
        with self.assertRaises(registry.ConnectorError):
            outbox.edit(self.path, draft["id"], {"text": ""})
        self.assertEqual(outbox.held(self.path)[0]["id"], draft["id"])
        self.assertEqual(self.posts(), [])

    def test_a_successful_http_status_alone_is_not_chat_delivery(self):
        self.add()
        message = {"id": 1, "text": "hi", "channel": "general"}
        for data, code, truncated in (({"ok": False, "message": message}, 200, False),
                                      ({"status": "held", "message": message}, 201, False),
                                      ({"message": message}, 202, False), ({"message": message}, 201, True),
                                      ({"message": dict(message, channel="elsewhere")}, 201, False),
                                      ({"message": dict(message, text="other")}, 201, False), ({}, 200, False)):
            receipt = {"ok": True, "status": code, "body": json.dumps(data), "truncated": truncated}
            with self.subTest(receipt=receipt), mock.patch.object(registry.kind("http"), "call", return_value=receipt) as post:
                draft = outbox.submit(self.path, "team", "send", {"channel": "general", "text": "hi"}, "task:T-10538")
                with self.assertRaisesRegex(registry.ConnectorError, "not confirmed"):
                    outbox.send(self.path, draft["id"], person=lambda: True)
                with self.assertRaisesRegex(registry.ConnectorError, "failed"):
                    outbox.send(self.path, draft["id"], person=lambda: True)
                post.assert_called_once()
        self.assertEqual(self.posts(), [])

    def test_an_auto_mode_send_is_delivered_and_its_record_is_true(self):
        self.add(**{"mode.send": "auto"})
        rec = outbox.submit(self.path, "team", "send", {"channel": "general", "text": "hi"}, "task:T-10538")
        self.assertEqual(rec["status"], outbox.SENT)
        self.assertEqual(fci.CHANNELS["general"][-1]["text"], "hi", "a recorded send reached the service")

    def test_a_person_sending_a_held_draft_reaches_the_service(self):
        self.add(**{"mode.send": "draft"})
        rec = outbox.submit(self.path, "team", "send", {"channel": "general", "text": "hi"}, "task:T-10538")
        self.assertEqual(rec["status"], outbox.HELD)
        self.assertEqual(self.posts(), [], "a held draft sends no request")
        done = outbox.send(self.path, rec["id"], self.env, person=lambda: True)
        self.assertEqual(done["status"], outbox.SENT)
        self.assertEqual(fci.CHANNELS["general"][-1]["text"], "hi", "the person's send reached the service")


class Issues(Service):
    def test_issues_are_listed_and_read_through_the_fake(self):
        kind = registry.kind("issues")
        out = kind.call("list", {}, self.cfg(), self.env)
        self.assertEqual([i["title"] for i in out["issues"]], ["first"])
        out = kind.call("read", {"id": 1}, self.cfg(), self.env)
        self.assertEqual(out["issue"]["title"], "first")

    def test_a_create_is_held_until_a_yes_and_then_the_issue_is_created(self):
        registry.add(self.path, "tracker", "issues", config=self.cfg(), secret_refs=("TRACKER_CONN",))
        args = {"title": "crash on start", "body": "steps attached"}
        held = gateway.call(self.path, "tracker", "create", args, "task:T-10538", environ=self.env,
                            ledger=self.events.append)
        self.assertEqual(held.status, "pending")
        self.assertEqual(sorted(fci.ISSUES), [1], "a held create creates nothing")
        done = gateway.answer(self.path, held.event_id, True, person=lambda: True, environ=self.env, ledger=self.events.append)
        self.assertEqual(done.status, "done")
        self.assertEqual(fci.ISSUES[2]["title"], "crash on start")
        self.assertEqual(fci.ISSUES[2]["body"], "steps attached")

    def test_a_no_to_a_held_create_leaves_the_tracker_unchanged(self):
        registry.add(self.path, "tracker", "issues", config=self.cfg(), secret_refs=("TRACKER_CONN",))
        held = gateway.call(self.path, "tracker", "create", {"title": "x"}, "task:T-10538", environ=self.env)
        res = gateway.answer(self.path, held.event_id, False, environ=self.env)
        self.assertEqual(res.status, "denied")
        self.assertEqual(sorted(fci.ISSUES), [1])

    def test_a_comment_is_an_act_and_needs_a_yes(self):
        registry.add(self.path, "tracker", "issues", config=self.cfg(), secret_refs=("TRACKER_CONN",))
        held = gateway.call(self.path, "tracker", "comment", {"id": 1, "body": "+1"}, "task:T-10538", environ=self.env)
        self.assertEqual(held.status, "pending")
        self.assertEqual(fci.ISSUES[1]["comments"], [])
        gateway.answer(self.path, held.event_id, True, person=lambda: True, environ=self.env)
        self.assertEqual(fci.ISSUES[1]["comments"], ["+1"])

    def test_an_allowed_read_runs_at_once_with_its_rule(self):
        registry.add(self.path, "tracker", "issues", config=self.cfg(), secret_refs=("TRACKER_CONN",))
        perms.set_rule(self.path, "tracker", "allow", "access:read")
        res = gateway.call(self.path, "tracker", "list", {}, "task:T-10538", environ=self.env)
        self.assertEqual(res.status, "done")
        self.assertEqual([i["title"] for i in res.data["issues"]], ["first"])

    def test_the_token_is_sent_only_in_its_header_and_never_in_a_result(self):
        out = registry.kind("issues").call("read", {"id": 1}, self.cfg(), self.env)
        self.assertEqual(fci.REQUESTS[-1]["headers"].get("Authorization"), "Bearer " + FAKE)
        self.assertNotIn(FAKE, repr(out))

    def test_an_issue_number_with_a_slash_cannot_reach_another_path(self):
        out = registry.kind("issues").call("read", {"id": "1/comments"}, self.cfg(), self.env)
        self.assertEqual(out["ok"], False)
        self.assertEqual(out["status"], 404)

    def test_a_create_without_a_title_or_a_real_body_is_refused_before_it_is_sent(self):
        for args in ({"title": "  ", "body": "b"}, {"title": "t"}, {"title": "t", "body": ""},
                     {"title": "t", "body": "   "}, {"title": "t", "body": 5}):
            with self.subTest(args=args):
                with self.assertRaisesRegex(registry.ConnectorError, "issue"):
                    registry.kind("issues").call("create", args, self.cfg(), self.env)
        self.assertEqual(fci.REQUESTS, [])

    def test_a_comment_with_a_blank_body_is_refused(self):
        for body in ("", "   "):
            with self.subTest(body=body):
                with self.assertRaisesRegex(registry.ConnectorError, "comment"):
                    registry.kind("issues").call("comment", {"id": 1, "body": body}, self.cfg(), self.env)
        self.assertEqual(fci.REQUESTS, [])
