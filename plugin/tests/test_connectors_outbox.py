"""T-10534 (c6 of T-10492): the outbox. A send in draft mode is held and nothing reaches the fake service; a person lists it,
edits it, sends it once or discards it; a send in auto mode is delivered at once. Runs against the fake kind only."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo.connectors import cmd as connect_cmd, fake, outbox, perms, registry
from sampo.connectors.registry import ConnectorError


class MessageDrafts(ForemanTestCase):
    def setUp(self):
        super().setUp()
        from sampo.connectors import gateway
        from test_connectors_gateway import as_person
        as_person(self)
        self.gateway = gateway
        self.path = os.path.join(self.tmp, "connectors.json")
        fake.reset()
        self.kind = registry.kind("fake")
        modes = mock.patch.object(self.kind, "send_modes", ("draft", "ask", "off"))
        modes.start()
        self.addCleanup(modes.stop)
        self.delivery = mock.patch.object(self.kind, "deliver", create=True, return_value={"ok": True})
        self.post = self.delivery.start()
        self.addCleanup(self.delivery.stop)
        self.args = {"to": "team", "text": "hello"}
        registry.add(self.path, "chat", "fake")
        perms.set_rule(self.path, "chat", "allow", "access:send")

    def submit(self, **opts):
        return self.gateway.call(self.path, "chat", "send", self.args, "task:T-1", **opts)

    def auto(self):
        self.kind.send_modes = ("draft", "ask", "auto", "off")
        os.remove(self.path)
        registry.add(self.path, "chat", "fake", config={"mode.send": "auto"})
        perms.set_rule(self.path, "chat", "allow", "access:send")

    def test_a_pending_yes_is_never_an_automatic_delivery(self):
        self.auto()
        with mock.patch.object(self.gateway, "_bounded") as invoke:
            req = self.submit(trusted=False)
            self.assertEqual(req.status, "pending")
            draft = self.gateway.answer(self.path, req.event_id, True, person=lambda: True)
            instant = self.submit(trusted=False, asker=lambda entry: True)
            self.assertEqual((draft.status, instant.status), ("draft", "draft"))
            self.assertNotEqual(req.event_id, draft.data["id"])
            self.assertEqual(len(outbox.held(self.path)), 2)
            invoke.assert_not_called()
        self.post.assert_not_called()

    def test_an_auto_send_needs_a_real_receipt_and_cannot_run_from_a_lane(self):
        self.auto()
        with mock.patch.object(self.gateway, "_bounded", return_value=("ok", {"ok": True, "held": True})) as invoke:
            self.assertEqual(self.submit().status, "failed")
            invoke.return_value = ("ok", {"ok": True})
            self.assertEqual(self.submit().status, "done")
            with mock.patch.object(perms, "in_lane", return_value=True):
                self.assertEqual(self.submit().status, "failed")
                with self.assertRaisesRegex(ConnectorError, "lane"):
                    registry.get(self.path, "chat").call("send", self.args, path=self.path, actor="task:T-1")
            self.assertEqual(invoke.call_count, 2)
        self.assertEqual(fake.CALLS, [])

    def test_replacing_a_connector_cannot_turn_a_pending_or_held_draft_into_a_send(self):
        req = self.submit(trusted=False)
        draft = self.submit().data["id"]
        self.auto()
        with mock.patch.object(self.gateway, "_bounded") as invoke:
            result = self.gateway.answer(self.path, req.event_id, True, person=lambda: True)
            self.assertEqual(result.status, "failed")
            self.assertEqual(self.gateway.pending(self.path)[0]["id"], req.event_id)
            invoke.assert_not_called()
        with self.assertRaisesRegex(ConnectorError, "changed"):
            outbox.send(self.path, draft, person=lambda: True)
        self.kind.send_modes = ()  # downgrading to a legacy kind cannot remove the approval gate
        with self.assertRaisesRegex(ConnectorError, "changed"):
            outbox.send(self.path, draft)
        self.assertEqual(outbox.held(self.path)[0]["id"], draft)
        self.assertEqual(fake.CALLS, [])
        self.post.assert_not_called()

    def test_an_out_of_band_draft_edit_invalidates_approval(self):
        ident = self.submit().data["id"]
        path = outbox.outbox_path(self.path)
        data = outbox._load(path)
        data["drafts"][ident]["args"]["to"] = "different"
        outbox._save(path, data)
        with self.assertRaisesRegex(ConnectorError, "changed"):
            outbox.send(self.path, ident, person=lambda: True)
        self.post.assert_not_called()

    def test_the_cli_checks_the_current_draft_id_and_no_other_yes_releases_it(self):
        old = self.submit().data["id"]
        now = outbox.edit(self.path, old, {"text": "changed"})["id"]
        project = object()
        with (mock.patch.object(connect_cmd, "_path", return_value=self.path),
              mock.patch("sampo.cli.resolve", return_value=project), mock.patch("sampo.cli.out"),
              mock.patch.object(self.gateway, "_signed_yes", side_effect=lambda p, ident: ident == old) as proof):
            with self.assertRaisesRegex(ConnectorError, "review"):
                outbox.cmd_outbox(None, ["send", now])
            proof.assert_called_once_with(project, now)
            self.post.assert_not_called()
            proof.side_effect = lambda p, ident: ident == now
            self.assertEqual(outbox.cmd_outbox(None, ["send", now]), 0)
            self.post.assert_called_once()

    def test_an_auto_send_cannot_forward_the_connector_secret(self):
        self.kind.send_modes = ("draft", "auto")
        registry.add(self.path, "box", "fake", config={"mode.send": "auto"}, secret_refs=("BOX_ACCESS",))
        perms.set_rule(self.path, "box", "allow", "access:send")
        with mock.patch.object(self.gateway, "_bounded") as invoke:
            res = self.gateway.call(self.path, "box", "send", {"to": "ops", "text": "contains private-value"},
                                    "task:T-1", environ={"BOX_ACCESS": "private-value"})
            self.assertEqual(res.status, "failed")
            self.assertNotIn("private-value", res.error)
            invoke.assert_not_called()

    def test_missing_secret_keeps_a_reviewed_message_held(self):
        registry.add(self.path, "box", "fake", secret_refs=("BOX_ACCESS",))
        perms.set_rule(self.path, "box", "allow", "access:send")
        with self.assertRaisesRegex(ConnectorError, "BOX_ACCESS"):
            outbox.submit(self.path, "box", "send", self.args, "task:T-1", environ={})
        self.assertEqual(outbox.held(self.path), [])
        draft = outbox.submit(self.path, "box", "send", self.args, "task:T-1",
                              environ={"BOX_ACCESS": "present-only-when-drafting"})
        with self.assertRaisesRegex(ConnectorError, "BOX_ACCESS"):
            outbox.send(self.path, draft["id"], {}, person=lambda: True)
        self.assertEqual(outbox.held(self.path)[0]["id"], draft["id"])
        self.post.assert_not_called()

    def test_a_draft_waits_for_a_person_edits_invalidate_approval_and_send_is_once(self):
        events = []
        res = self.submit(ledger=events.append)
        self.assertEqual((res.status, len(events), fake.CALLS), ("draft", 1, []))
        before = res.data["id"]
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, before)
        changed = outbox.edit(self.path, before, {"text": "updated"})
        self.assertNotEqual(changed["id"], before)
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, before, person=lambda: True)
        self.post.assert_not_called()
        sent = outbox.send(self.path, changed["id"], person=lambda: True)
        self.assertEqual(sent["status"], outbox.SENT)
        self.assertEqual(self.post.call_args.args[1]["text"], "updated")
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, changed["id"], person=lambda: True)
        self.post.assert_called_once()

    def test_a_denied_or_untrusted_call_cannot_queue_a_send(self):
        self.assertEqual(self.submit(trusted=False).status, "pending")
        perms.set_rule(self.path, "chat", "deny", "access:send")
        self.assertEqual(self.submit().status, "denied")
        self.assertEqual(outbox.held(self.path), [])
        self.post.assert_not_called()

    def test_a_failed_delivery_is_never_recorded_as_sent_or_retried(self):
        ident = self.submit().data["id"]
        self.post.return_value = {"ok": False, "status": 503}
        with self.assertRaisesRegex(ConnectorError, "not confirmed"):
            outbox.send(self.path, ident, person=lambda: True)
        with self.assertRaisesRegex(ConnectorError, "failed"):
            outbox.send(self.path, ident, person=lambda: True)
        self.post.assert_called_once()


class Outbox(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.path = os.path.join(self.tmp, "connectors.json")
        fake.reset()
        registry.add(self.path, "mail", "fake", config={"mode.send": "draft"})
        perms.set_rule(self.path, "mail", "allow", "access:send")

    def send_args(self, text="hello"):
        return {"to": "ana", "text": text}

    def test_a_draft_send_is_held_and_nothing_reaches_the_service(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-10534")
        self.assertEqual(rec["status"], outbox.HELD)
        self.assertEqual(fake.CALLS, [], "a draft never reaches the fake service")
        self.assertEqual([r["id"] for r in outbox.held(self.path)], [rec["id"]])

    def test_list_shows_held_drafts_only(self):
        a = outbox.submit(self.path, "mail", "send", self.send_args("one"), "task:T-1")
        b = outbox.submit(self.path, "mail", "send", self.send_args("two"), "task:T-1")
        outbox.discard(self.path, a["id"])
        self.assertEqual([r["id"] for r in outbox.held(self.path)], [b["id"]])

    def test_send_delivers_once_and_never_twice(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        out = outbox.send(self.path, rec["id"])
        self.assertEqual(out["status"], outbox.SENT)
        self.assertEqual(len(fake.CALLS), 1)
        self.assertEqual(fake.CALLS[0]["args"], {"to": "ana", "text": "hello"})
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, rec["id"])
        self.assertEqual(len(fake.CALLS), 1, "a second send of a sent draft delivers nothing")
        self.assertEqual(outbox.held(self.path), [])

    def test_discard_drops_the_draft_and_a_discarded_one_is_never_sent(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        self.assertEqual(outbox.discard(self.path, rec["id"])["status"], outbox.DISCARDED)
        self.assertEqual(outbox.held(self.path), [])
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, rec["id"])
        self.assertEqual(fake.CALLS, [])

    def test_a_draft_edited_before_sending_sends_the_edited_text(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args("draft"), "task:T-1")
        edited = outbox.edit(self.path, rec["id"], {"text": "final"})
        self.assertEqual(edited["args"], {"to": "ana", "text": "final"})
        outbox.send(self.path, rec["id"])
        self.assertEqual(fake.CALLS[0]["args"]["text"], "final")

    def test_an_edit_that_breaks_the_arguments_is_refused_and_keeps_the_draft(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        with self.assertRaises(ConnectorError):
            outbox.edit(self.path, rec["id"], {"bogus": "x"})
        self.assertEqual(outbox.held(self.path)[0]["args"], self.send_args())

    def test_auto_mode_delivers_at_once(self):
        registry.add(self.path, "chat", "fake", config={"mode.send": "auto"})
        perms.set_rule(self.path, "chat", "allow", "access:send")
        rec = outbox.submit(self.path, "chat", "send", self.send_args("now"), "task:T-1")
        self.assertEqual(rec["status"], outbox.SENT)
        self.assertEqual(rec["result"], {"ok": True, "sent": {"to": "ana", "text": "now"}})
        self.assertEqual(len(fake.CALLS), 1)
        self.assertEqual(outbox.held(self.path), [], "an auto send is recorded, not held")

    def test_a_send_without_a_rule_is_not_delivered_in_auto_mode(self):
        registry.add(self.path, "chat", "fake", config={"mode.send": "auto"})
        with self.assertRaises(ConnectorError):
            outbox.submit(self.path, "chat", "send", self.send_args(), "task:T-1")
        self.assertEqual(fake.CALLS, [])

    def test_a_denied_send_is_refused_and_nothing_is_stored(self):
        perms.set_rule(self.path, "mail", "deny", "access:send")
        with self.assertRaises(ConnectorError):
            outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        self.assertEqual(outbox.held(self.path), [])

    def test_a_non_send_action_or_an_unset_mode_is_refused(self):
        registry.add(self.path, "plain", "fake")
        with self.assertRaises(ConnectorError):
            outbox.submit(self.path, "mail", "read", {"key": "k"}, "task:T-1")
        with self.assertRaises(ConnectorError):
            outbox.submit(self.path, "plain", "send", self.send_args(), "task:T-1")
        self.assertEqual(outbox.held(self.path), [])

    def test_a_secret_value_in_the_arguments_is_refused_before_anything_is_stored(self):
        secret = "sk-live-0123456789abcdefABCDEF"  # pragma: allowlist secret
        with self.assertRaises(ConnectorError) as cm:
            outbox.submit(self.path, "mail", "send", {"to": "ana", "text": secret}, "task:T-1")
        self.assertNotIn(secret, str(cm.exception))
        self.assertEqual(outbox.held(self.path), [])
        if os.path.exists(outbox.outbox_path(self.path)):
            with open(outbox.outbox_path(self.path), encoding="utf-8") as f:
                self.assertNotIn(secret, f.read())

    def test_a_draft_id_that_is_not_a_draft_is_refused(self):
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, "not-an-id")
        with self.assertRaises(ConnectorError):
            outbox.discard(self.path, "0123456789ab")

    def test_a_legacy_connector_reporting_a_draft_or_a_failed_delivery_is_not_sent(self):
        for result in ({"draft": True}, {"status": "held"}, {"held": True}, {"ok": False}, {}, {"ok": 0},
                       {"ok": True, "sent": False}, {"ok": True, "sent": "false"}, {"ok": True, "sent": ["pending"]},
                       {"ok": True, "sent": {"to": "wrong", "text": "hello"}},
                       {"ok": True, "status": "PENDING"}, {"ok": True, "status": 202},
                       {"ok": True, "error": "refused"}, {"ok": True, "status": 500}, {"ok": True, "pending": True}):
            with self.subTest(result=result):
                rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
                with mock.patch.object(fake.Fake, "call", return_value=result):
                    with self.assertRaisesRegex(ConnectorError, "not confirmed"):
                        outbox.send(self.path, rec["id"])
                with self.assertRaisesRegex(ConnectorError, "failed"):
                    outbox.send(self.path, rec["id"])

    def test_a_kind_that_fails_after_starting_marks_the_draft_failed_and_it_is_not_resent(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        with mock.patch.object(fake.Fake, "call", side_effect=RuntimeError("boom")):
            with self.assertRaises(ConnectorError):
                outbox.send(self.path, rec["id"])
        self.assertEqual(outbox.held(self.path), [])
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, rec["id"])

    def test_a_kind_that_delivers_then_answers_badly_is_never_sent_again(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        real = fake.Fake.call

        def delivers_then_answers_a_string(self_, action, args, cfg, env):
            real(self_, action, args, cfg, env)
            return "not a mapping"

        with mock.patch.object(fake.Fake, "call", delivers_then_answers_a_string):
            with self.assertRaises(ConnectorError):
                outbox.send(self.path, rec["id"])
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, rec["id"])
        self.assertEqual(len(fake.CALLS), 1, "a draft whose delivery already ran is never delivered again")
        self.assertEqual(outbox.held(self.path), [])

    def test_a_write_that_fails_after_delivery_never_lets_a_second_delivery(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        real, writes = outbox.c.write_atomic, []

        def second_write_fails(path, text, **kw):
            writes.append(path)
            if len(writes) == 2:  # the write that records the delivery
                raise OSError("disk full")
            return real(path, text, **kw)

        with mock.patch.object(outbox.c, "write_atomic", side_effect=second_write_fails):
            with self.assertRaises(ConnectorError):
                outbox.send(self.path, rec["id"])
        self.assertEqual(len(fake.CALLS), 1)
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, rec["id"])
        self.assertEqual(len(fake.CALLS), 1, "a draft whose delivery ran is never delivered again, even unrecorded")
        self.assertEqual(outbox.held(self.path), [])

    def test_an_auto_send_whose_record_fails_after_delivery_is_not_held(self):
        registry.add(self.path, "chat", "fake", config={"mode.send": "auto"})
        perms.set_rule(self.path, "chat", "allow", "access:send")
        real, writes = outbox.c.write_atomic, []

        def second_write_fails(path, text, **kw):
            writes.append(path)
            if len(writes) == 2:
                raise OSError("disk full")
            return real(path, text, **kw)

        with mock.patch.object(outbox.c, "write_atomic", side_effect=second_write_fails):
            with self.assertRaises(ConnectorError):
                outbox.submit(self.path, "chat", "send", self.send_args("auto"), "task:T-1")
        self.assertEqual(len(fake.CALLS), 1)
        self.assertEqual(outbox.held(self.path), [], "a delivered auto send is never offered as a held draft")

    def test_an_interrupt_during_a_send_marks_the_draft_failed_not_held(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        with mock.patch.object(fake.Fake, "call", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                outbox.send(self.path, rec["id"])
        self.assertEqual(outbox.held(self.path), [])
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, rec["id"])

    def test_an_extra_argument_name_is_shown_safely_in_the_refusal(self):
        with self.assertRaises(ConnectorError) as cm:
            outbox.submit(self.path, "mail", "send", {"to": "a", "text": "b", "evil\x1b[2J": "c"}, "task:T-1")
        self.assertNotIn("\x1b", str(cm.exception))

    def test_terminal_records_are_pruned_and_a_pruned_draft_is_still_never_sent(self):
        with mock.patch.object(outbox, "MAX_TERMINAL", 3):
            ids = []
            for i in range(6):
                rec = outbox.submit(self.path, "mail", "send", self.send_args(str(i)), "task:T-1")
                outbox.discard(self.path, rec["id"])
                ids.append(rec["id"])
        with open(outbox.outbox_path(self.path), encoding="utf-8") as f:
            self.assertLessEqual(len(json.load(f)["drafts"]), 3)
        with self.assertRaises(ConnectorError):
            outbox.send(self.path, ids[0])
        self.assertEqual(fake.CALLS, [])

    def test_the_connect_verb_lists_sends_and_discards(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args("cli"), "task:T-1")
        with mock.patch("sampo.connectors.cmd._path", return_value=self.path):
            with mock.patch("sampo.cli.out") as out:
                self.assertEqual(outbox.cmd_outbox(None, ["list"]), 0)
                self.assertIn(rec["id"], out.call_args.args[2], "sampo connect outbox list shows the held draft")
                with mock.patch.object(perms, "in_lane", return_value=True):
                    with self.assertRaises(ConnectorError):
                        outbox.cmd_outbox(None, ["send", rec["id"]])
                self.assertEqual(fake.CALLS, [], "a lane's session cannot send a draft")
                self.assertEqual(outbox.cmd_outbox(None, ["discard", rec["id"]]), 0)
        self.assertEqual(outbox.held(self.path), [])
        self.assertEqual(fake.CALLS, [])

    def test_a_lane_session_cannot_send_or_edit_through_the_functions_either(self):
        rec = outbox.submit(self.path, "mail", "send", self.send_args(), "task:T-1")
        with mock.patch.object(perms, "in_lane", return_value=True):
            with self.assertRaises(ConnectorError):
                outbox.send(self.path, rec["id"])
            with self.assertRaises(ConnectorError):
                outbox.edit(self.path, rec["id"], {"text": "changed"})
        self.assertEqual(fake.CALLS, [], "a lane's session cannot send a draft through the library call")
        self.assertEqual(outbox.held(self.path)[0]["args"], self.send_args(), "a refused edit leaves the draft unchanged")

    def test_a_lane_session_cannot_deliver_an_auto_mode_send(self):
        registry.add(self.path, "chat", "fake", config={"mode.send": "auto"})
        perms.set_rule(self.path, "chat", "allow", "access:send")
        with mock.patch.object(perms, "in_lane", return_value=True):
            with self.assertRaises(ConnectorError):
                outbox.submit(self.path, "chat", "send", self.send_args("now"), "task:T-1")
        self.assertEqual(fake.CALLS, [], "a lane's session cannot deliver an auto send")

    def test_held_drafts_are_capped_by_bytes_so_the_file_never_passes_the_read_cap(self):
        with mock.patch.object(registry, "MAX_BYTES", 4000):
            big = "x" * 400
            held_count = 0
            with self.assertRaises(ConnectorError) as cm:
                for _ in range(100):
                    outbox.submit(self.path, "mail", "send", self.send_args(big), "task:T-1")
                    held_count += 1
            self.assertIn("bytes", str(cm.exception))
            self.assertGreater(held_count, 0)
            self.assertLessEqual(os.path.getsize(outbox.outbox_path(self.path)), 4000)
            self.assertEqual(len(outbox.held(self.path)), held_count, "every draft accepted is still readable")


if __name__ == "__main__":
    import unittest
    unittest.main()
