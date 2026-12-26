"""T-10539 (c7 of T-10492): the mail and calendar connector kinds. Mail: search and read reach the service (read); a reply is saved
as a draft (act), which reaches no one; a send takes a draft id and, in draft mode, the outbox holds it until a person sends it.
Calendar: list (read) and create (act), which the gateway holds until a person says yes. Every call runs against the local
fake service, never a real one, and nothing outside the fake is reached."""
import json
import os
import urllib.parse
from unittest import mock

from helpers import ForemanTestCase

from fixtures import fake_mail_calendar as fmc
from sampo.connectors import calendar, gateway, mail, outbox, perms, registry
from sampo.connectors.registry import ConnectorError
from test_connectors_gateway import as_person

TOKEN = fmc.TOKEN
ENV = {"MAIL_TOKEN": TOKEN}


class MailCalendar(ForemanTestCase):
    def setUp(self):
        super().setUp()
        as_person(self)
        self.server, self.base = fmc.start()
        fmc.reset()
        self.path = os.path.join(self.tmp, "connectors.json")
        self.cfg = {"url": self.base, "allow_private": True}
        self.events = []

    def tearDown(self):
        fmc.stop(self.server)
        super().tearDown()

    def add(self, name, kind, **over):
        cfg = {**self.cfg, **over}
        registry.add(self.path, name, kind, config=cfg, secret_refs=("MAIL_TOKEN",))

    def sent_paths(self):
        return [r["path"] for r in fmc.REQUESTS if r["method"] == "POST"]

    # kinds and their actions

    def test_the_kinds_register_with_their_actions_and_access(self):
        m = registry.kind("mail").actions
        self.assertEqual((m["search"].access, m["search"].params), ("read", ("query",)))
        self.assertEqual((m["read"].access, m["read"].params), ("read", ("id",)))
        self.assertEqual((m["draft"].access, m["draft"].params), ("act", ("to", "subject", "body", "in_reply_to")))
        self.assertEqual((m["send"].access, m["send"].params), ("send", ("draft_id",)))
        c = registry.kind("calendar").actions
        self.assertEqual((c["list"].access, c["list"].params), ("read", ("start", "end")))
        self.assertEqual((c["create"].access, c["create"].params), ("act", ("title", "start", "end")))

    # mail: search and read

    def test_search_returns_the_matching_messages(self):
        out = mail.Mail().call("search", {"query": "budget"}, dict(self.cfg), ENV)
        self.assertEqual(out["status"], 200)
        self.assertEqual([m["id"] for m in out["data"]["messages"]], ["m2"])
        out = mail.Mail().call("search", {"query": "lunch"}, dict(self.cfg), ENV)
        self.assertEqual({m["id"] for m in out["data"]["messages"]}, {"m1", "m2"})

    def test_a_query_with_markup_arrives_as_one_value(self):
        mail.Mail().call("search", {"query": "a&b=c"}, dict(self.cfg), ENV)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(fmc.REQUESTS[-1]["path"]).query)
        self.assertEqual(query, {"q": ["a&b=c"]}, "an & or = in a query stays inside its value")

    def test_read_returns_one_message(self):
        out = mail.Mail().call("read", {"id": "m1"}, dict(self.cfg), ENV)
        self.assertEqual(out["data"]["subject"], "Lunch on Friday")

    def test_an_id_that_could_leave_its_path_is_refused_and_nothing_is_sent(self):
        for bad in ("m1/../../drafts", "m1?x=1", "", "a b"):
            with self.subTest(bad=bad), self.assertRaisesRegex(ConnectorError, "id"):
                mail.Mail().call("read", {"id": bad}, dict(self.cfg), ENV)
        self.assertEqual(fmc.REQUESTS, [])

    # mail: draft and send

    def test_service_refusal_is_not_a_successful_mail_or_calendar_response(self):
        for body in ('{"ok": false}', '{"error": "rejected"}'):
            with self.subTest(body=body):
                result = mail.answer({"status": 200, "ok": True, "body": body})
                self.assertFalse(result["ok"])

    def test_a_reply_is_saved_as_a_draft_and_reaches_no_one(self):
        out = mail.Mail().call("draft", {"to": "ana@example.test", "subject": "Re: Lunch", "body": "Noon works.",
                                         "in_reply_to": "m1"}, dict(self.cfg), ENV)
        self.assertEqual(out["status"], 201)
        self.assertEqual(len(fmc.DRAFTS), 1)
        self.assertEqual(fmc.SENT, [], "a draft is saved, never sent")
        sent = fmc.REQUESTS[-1]
        self.assertEqual(sent["path"], "/drafts")
        self.assertIn('"in_reply_to": "m1"', sent["body"])

    def test_an_invalid_saved_draft_id_is_refused_before_it_is_held(self):
        self.add("mail", "mail")
        perms.set_rule(self.path, "mail", "allow", "access:send")
        res = gateway.call(self.path, "mail", "send", {"draft_id": "../messages"}, "task:T-10539", environ=ENV)
        self.assertEqual(res.status, "failed")
        self.assertEqual(outbox.held(self.path), [])
        self.assertEqual(self.sent_paths(), [])

    def test_a_mail_receipt_must_confirm_the_reviewed_draft_and_be_complete(self):
        self.add("mail", "mail")
        perms.set_rule(self.path, "mail", "allow", "access:send")
        for data, code, truncated in (({"sent": "other"}, 200, False), ({"sent": "d1", "ok": False}, 200, False),
                                      ({"sent": "d1", "draft": True}, 200, False), ({"sent": "d1"}, 202, False),
                                      ({"sent": "d1"}, 200, True), ({}, 200, False)):
            receipt = {"ok": True, "status": code, "body": json.dumps(data), "truncated": truncated}
            with self.subTest(receipt=receipt), mock.patch.object(mail, "via_http", return_value=receipt) as post:
                draft = outbox.submit(self.path, "mail", "send", {"draft_id": "d1"}, "task:T-10539", environ=ENV)
                with self.assertRaisesRegex(ConnectorError, "not confirmed"):
                    outbox.send(self.path, draft["id"], ENV, person=lambda: True)
                with self.assertRaisesRegex(ConnectorError, "failed"):
                    outbox.send(self.path, draft["id"], ENV, person=lambda: True)
                post.assert_called_once()
        self.assertEqual(self.sent_paths(), [])

    def test_a_send_takes_a_draft_id_and_sends_that_draft(self):
        did = mail.Mail().call("draft", {"to": "ana@example.test", "subject": "s", "body": "b"}, dict(self.cfg), ENV)["data"]["id"]
        self.add("mail", "mail")
        perms.set_rule(self.path, "mail", "allow", "access:send")
        args = {"draft_id": did}
        with self.assertRaisesRegex(ConnectorError, "gateway"):
            registry.get(self.path, "mail").call("send", args, ENV, path=self.path, actor="task:T-10539")
        draft = gateway.call(self.path, "mail", "send", args, "task:T-10539", environ=ENV)
        self.assertEqual(draft.status, "draft")
        with self.assertRaisesRegex(ConnectorError, "review"):
            outbox.send(self.path, draft.data["id"], environ=ENV)
        self.assertEqual(fmc.SENT, [])
        out = outbox.send(self.path, draft.data["id"], environ=ENV, person=lambda: True)
        self.assertEqual(out["result"]["status"], 200)
        self.assertEqual([d["id"] for d in fmc.SENT], [did])
        with self.assertRaisesRegex(ConnectorError, "draft"):
            mail.Mail().call("send", {"draft_id": "../messages"}, dict(self.cfg), ENV)

    def test_a_send_in_draft_mode_is_held_and_only_a_person_delivers_it(self):
        self.add("mail", "mail", **{"mode.send": "draft"})
        perms.set_rule(self.path, "mail", "allow", "access:send")
        perms.set_rule(self.path, "mail", "allow", "access:act")
        did = mail.Mail().call("draft", {"to": "ana@example.test", "subject": "s", "body": "b"}, dict(self.cfg), ENV)["data"]["id"]
        held = outbox.submit(self.path, "mail", "send", {"draft_id": did}, "task:T-10539", environ=ENV)
        self.assertEqual(held["status"], outbox.HELD)
        self.assertEqual(fmc.SENT, [], "a held send reaches nothing")
        self.assertFalse(any(p.endswith("/send") for p in self.sent_paths()))
        done = outbox.send(self.path, held["id"], environ=ENV, person=lambda: True)
        self.assertEqual(done["status"], outbox.SENT)
        self.assertEqual([d["id"] for d in fmc.SENT], [did])

    # calendar: list and create

    def test_list_returns_the_events_in_the_window(self):
        out = calendar.Calendar().call("list", {"start": "2026-12-10T00:00:00Z", "end": "2026-12-12T00:00:00Z"},
                                       dict(self.cfg), ENV)
        self.assertEqual([e["title"] for e in out["data"]["events"]], ["Standup"])

    def test_list_takes_a_time_with_an_offset_and_compares_it_in_utc(self):
        out = calendar.Calendar().call("list", {"start": "2026-12-11T05:00:00-04:00", "end": "2026-12-11T06:00:00-04:00"},
                                       dict(self.cfg), ENV)
        self.assertEqual([e["title"] for e in out["data"]["events"]], ["Standup"])

    def test_a_time_that_is_not_iso_8601_is_refused_and_nothing_is_sent(self):
        with self.assertRaisesRegex(ConnectorError, "ISO 8601"):
            calendar.Calendar().call("list", {"start": "tomorrow", "end": "2026-12-12T00:00:00Z"}, dict(self.cfg), ENV)
        self.assertEqual(fmc.REQUESTS, [])

    def test_create_with_an_end_before_its_start_is_refused_and_nothing_is_sent(self):
        with self.assertRaisesRegex(ConnectorError, "end"):
            calendar.Calendar().call("create", {"title": "x", "start": "2026-12-11T10:00:00Z",
                                                "end": "2026-12-11T09:00:00Z"}, dict(self.cfg), ENV)
        self.assertEqual(fmc.REQUESTS, [])

    def test_create_through_the_gateway_waits_for_a_yes(self):
        self.add("calendar", "calendar")
        perms.set_rule(self.path, "calendar", "allow", "access:read")
        perms.set_rule(self.path, "calendar", "allow", "access:act")
        args = {"title": "Dentist", "start": "2026-12-14T15:00:00Z", "end": "2026-12-14T16:00:00Z"}
        held = gateway.call(self.path, "calendar", "create", args, "task:T-10539", environ=ENV,
                            ledger=self.events.append)
        self.assertEqual(held.status, "pending")
        self.assertFalse(any(r["method"] == "POST" for r in fmc.REQUESTS), "nothing is created before a yes")
        self.assertFalse(any(e["title"] == "Dentist" for e in fmc.EVENTS))
        done = gateway.answer(self.path, held.event_id, True, person=lambda: True, environ=ENV, ledger=self.events.append)
        self.assertEqual(done.status, "done")
        self.assertTrue(any(e["title"] == "Dentist" for e in fmc.EVENTS))

    def test_a_wrong_token_is_refused_by_the_service_and_never_echoed(self):
        out = mail.Mail().call("search", {"query": "lunch"}, dict(self.cfg), {"MAIL_TOKEN": "wrong"})
        self.assertEqual(out["status"], 401)
        self.assertNotIn("wrong", repr(out))

    def test_auto_does_not_authorize_a_mail_send(self):
        self.add("mail", "mail", **{"mode.send": "auto"})
        perms.set_rule(self.path, "mail", "allow", "access:send")
        res = gateway.call(self.path, "mail", "send", {"draft_id": "d1"}, "task:T-10539", environ=ENV)
        self.assertEqual(res.status, "failed")
        self.assertEqual(fmc.REQUESTS, [])

    def test_header_line_breaks_are_refused_before_saving_a_draft(self):
        for changes in ({"to": "test@example.test\n"}, {"subject": "hello\r\nworld"}):
            args = {"to": "fixture@example.test", "subject": "example", "body": "hello", **changes}
            with self.assertRaises(ConnectorError):
                mail.Mail().call("draft", args, dict(self.cfg), ENV)
        self.assertEqual(fmc.REQUESTS, [])

    def test_subsecond_window_does_not_collapse_and_bad_offsets_are_refused(self):
        self.assertEqual(calendar._utc(calendar._when({"at": "2026-01-01T00:00:00.123Z"}, "at")),
                         "2026-01-01T00:00:00.123000Z")
        for bad in ("2026-01-01T00:00:00+00:60", "0001-01-01T00:00:00+01:00"):
            with self.assertRaises(ConnectorError):
                calendar._when({"at": bad}, "at")
