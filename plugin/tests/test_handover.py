"""T-5211. A hand-off links real local task status and exact bus delivery."""
# map-links: plugin/lib/sampo/handover.py plugin/lib/sampo/bus.py plugin/lib/sampo/cli.py
from unittest import mock

from test_runner import RunnerBrief
from sampo import bus, handover as hand, serve


class Hands(RunnerBrief):
    def as_session(self, sid, *words):
        return self.fm_json("hand", *words, env={"CLAUDE_CODE_SESSION_ID": sid})

    def test_give_receipt_take_delegate_and_drop(self):
        first = self.task()
        link = self.as_session("giver-a", "give", first, "--to", "worker-b", "--why", "split the work")
        self.assertEqual(link["state"], "sent")
        self.assertFalse(bus.unread("worker-b-more"))
        self.assertTrue(bus.unread("worker-b", mark=False))
        self.assertEqual(hand.rows(self.p)[0]["state"], "sent")
        mail, = bus.unread("worker-b")
        self.assertEqual(mail["type"], "hand")
        self.assertIn(first, mail["text"])
        self.assertEqual(self.as_session("giver-a", "list")[0]["state"], "read")
        with self.assertRaises(ValueError):
            hand.take(self.p, link["id"], "worker-b-more")
        taken = self.as_session("worker-b", "take", link["id"])
        self.assertEqual(taken["state"], "taken")
        sub = self.task("a smaller piece")
        child = self.as_session("worker-b", "give", sub, "worker-c", "check code")
        self.assertEqual(child["parent"], link["id"])
        self.assertEqual(hand.tree(self.p)[0]["children"][0]["id"], child["id"])
        self.fm("task", "drop", sub, "no longer needed")
        hand.report(self.p, sub)
        note, = bus.unread("worker-b")
        self.assertEqual(note["type"], "note")
        self.assertIn("dropped", note["text"])
        self.assertEqual([r["state"] for r in hand.rows(self.p)], ["taken", "done"])
        self.assertFalse(bus.unread("giver-a"))
        with self.assertRaises(ValueError):
            hand.take(self.p, child["id"], "worker-c")

    def test_only_a_real_close_replies_and_replaying_does_not_repeat_it(self):
        tid = self.fm_json("task", "new", "explain the command", "--type", "CLEAN", "--tier", "S",
                           "--ac", "works", "--step", "write example")["id"]
        row = hand.give(self.p, tid, "worker-b", "giver-a")
        hand.take(self.p, row["id"], "worker-b")
        self.assertNotEqual(self.fm("task", "done", tid, check=False).returncode, 0)
        hand.report(self.p, tid)
        self.assertFalse(bus.unread("giver-a"))
        self.fm("task", "step", tid, "done", "1", "--evidence", "test", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "test", "passed")
        self.fm("task", "audit", tid, "self", "checklist", "ok")
        self.fm("task", "done", tid)
        self.assertEqual(hand.rows(self.p)[0]["state"], "done")
        hand.report(self.p, tid)
        note, = bus.unread("giver-a")
        self.assertIn(f"{tid} done", note["text"])
        self.assertFalse(bus.unread("giver-a-more"))

    def test_unaddressable_or_duplicate_hand_refused_and_receipt_survives_retry(self):
        tid = self.task()
        for target in ("all", "", "worker/other", "giver-a"):
            with self.assertRaises(ValueError):
                hand.give(self.p, tid, target, "giver-a")
        row = hand.give(self.p, tid, "worker-b", "giver-a")
        self.assertEqual(hand.give(self.p, tid, "worker-b", "giver-a")["id"], row["id"])
        with self.assertRaises(ValueError):
            hand.give(self.p, tid, "worker-b", "giver-a", "different reason")
        self.set_meta(tid, status="dropped")
        with mock.patch.object(hand, "_save", side_effect=OSError):
            hand.report(self.p, tid)
        hand.report(self.p, tid)
        self.assertEqual(len(bus.unread("giver-a")), 1)

    def test_no_ghost_mail_on_failed_intent_and_no_unsent_priority_on_failed_bus(self):
        prior = hand.give(self.p, self.task("existing"), "worker-b", "owner-a")
        tid = self.task()
        with mock.patch.object(hand, "_save", side_effect=OSError), self.assertRaises(OSError):
            hand.give(self.p, tid, "run", "owner-a")
        self.assertEqual([m["hand_id"] for m in bus._mail()], [prior["id"]])
        with mock.patch.object(bus, "hand_message", side_effect=OSError), self.assertRaises(OSError):
            hand.give(self.p, tid, "run", "owner-a")
        first, intent = hand.rows(self.p)
        self.assertEqual(first["id"], prior["id"])
        self.assertEqual(intent["state"], "pending")
        self.assertFalse(serve._run_hands(self.p))
        with self.assertRaises(ValueError):
            hand.take(self.p, intent["id"], "run")
        sent = hand.give(self.p, tid, "run", "owner-a")
        self.assertEqual(sent["id"], intent["id"])
        self.assertEqual(serve._run_hands(self.p), {tid: intent["id"]})
        self.assertEqual(len(bus._mail()), 2)

    def test_after_publication_before_final_save_the_original_link_is_visible_and_reused(self):
        tid = self.task()
        save = hand._save

        def interrupt(p, links):
            if links[-1]["t"] is not None:
                raise OSError("interrupted")
            save(p, links)

        with mock.patch.object(hand, "_save", interrupt), self.assertRaises(OSError):
            hand.give(self.p, tid, "worker-b", "owner-a")
        mail, = bus.unread("worker-b")
        self.assertIsNone(hand._records(self.p)[0]["t"])
        self.assertEqual(hand.rows(self.p)[0]["state"], "read")
        row = hand.give(self.p, tid, "worker-b", "owner-a")
        self.assertEqual(row["id"], mail["hand_id"])
        self.assertEqual(hand._records(self.p)[0]["t"], mail["t"])
        self.assertEqual(len(bus._mail()), 1)
        self.assertEqual(hand.take(self.p, row["id"], "worker-b")["state"], "taken")

    def test_only_explicit_hand_operations_reconcile_their_own_project(self):
        tid = self.task()
        link = hand.give(self.p, tid, "worker-b", "owner-a")
        self.set_meta(tid, status="done")
        with mock.patch.object(bus, "hand_message", side_effect=OSError):
            hand.report(self.p, tid)
        self.assertEqual(hand.tree(self.p)[0]["state"], "done")
        self.assertFalse(serve._run_hands(self.p))
        hand.report(self.p, "T-9999")
        other = self.repo_of_project()
        self.fm("hand", "list", cwd=other)
        self.assertFalse(bus.unread("owner-a"))
        self.as_session("owner-a", "list")
        self.as_session("owner-a", "list")
        note, = bus.unread("owner-a")
        self.assertEqual(note["hand_id"], link["id"])
        self.assertIn("done", note["text"])

    def repo_of_project(self):
        from pathlib import Path
        import subprocess
        other = Path(self.tmp, "second")
        subprocess.run(["git", "init", "-q", str(other)], check=True)
        self.fm("init", cwd=str(other))
        return str(other)
