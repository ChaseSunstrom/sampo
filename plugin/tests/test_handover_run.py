"""T-5213. Only a worker that really starts takes a hand addressed to run."""
# map-links: plugin/lib/sampo/handover.py plugin/lib/sampo/serve.py plugin/lib/sampo/bus.py
from unittest import mock

from test_runner import RunnerBrief
from sampo import bus, core as c, handover as hand, serve


class RunHands(RunnerBrief):
    def pick(self, *skip):
        return serve._next_runnable(self.p, set(skip), set()).id

    def planned(self, title):
        return self.fm_json("task", "new", title, "--type", "CLEAN", "--tier", "S", "--scope", title + ".py",
                            "--ac", "works", "--step", "write example")["id"]

    def test_take_only_after_successful_launch_then_reply_on_done(self):
        first, later = self.planned("first"), self.planned("later")
        self.assertEqual(self.pick(), first)
        link = hand.give(self.p, later, "run", "owner-a")
        self.assertEqual(self.pick(), later)
        self.assertEqual(self.pick(later), first)
        self.assertFalse(bus.unread("run"))
        with mock.patch.object(serve.subprocess, "Popen", side_effect=OSError), self.assertRaises(OSError):
            serve._launch_session(self.p, later, ["true"])
        self.assertEqual(hand.rows(self.p)[0]["state"], "sent")
        self.assertFalse(bus.read_receipt("run", link["t"]))
        with mock.patch.object(serve.subprocess, "Popen") as child:
            self.assertIs(serve._launch_session(self.p, later, ["true"]), child.return_value)
        self.assertTrue(bus.read_receipt("run", link["t"]))
        self.assertEqual(hand.rows(self.p)[0]["state"], "taken")
        self.assertFalse(bus.unread("owner-a"))
        self.assertEqual(self.pick(), first)
        self.fm("task", "step", later, "done", "1", "--evidence", "test", "ok")
        self.fm("task", "ac", later, "check", "1", "--evidence", "test", "passed")
        self.fm("task", "audit", later, "self", "checklist", "ok")
        self.fm("task", "done", later)
        note, = bus.unread("owner-a")
        self.assertEqual(note["from"], "run")
        self.assertIn(f"{later} done", note["text"])

    def test_no_receipt_or_priority_for_blocked_or_unrelated_hands(self):
        first, blocked, later = [self.planned(name) for name in ("first", "blocked", "later")]
        self.set_meta(blocked, depends_on=[first])
        a = hand.give(self.p, blocked, "run", "owner-a")
        hand.give(self.p, later, "runway", "owner-b")
        self.assertEqual(self.pick(), first)
        b = hand.give(self.p, later, "run", "owner-b")
        self.assertEqual(self.pick(), later)
        with mock.patch.object(serve, "_requested_task", return_value=first):
            self.assertEqual(self.pick(), first)
        with c.lock(self.p.dir), mock.patch.object(serve.subprocess, "Popen"):
            serve._launch_session(self.p, later, ["true"], locked=True)
        self.assertTrue(bus.read_receipt("run", b["t"]))
        self.assertFalse(bus.read_receipt("run", a["t"]))
        self.assertEqual([x["state"] for x in hand.rows(self.p)], ["sent", "sent", "taken"])

    def test_receipt_error_keeps_worker_under_supervision(self):
        tid = self.planned("one")
        hand.give(self.p, tid, "run", "owner-a")
        with mock.patch.object(hand, "take", side_effect=OSError), mock.patch.object(serve.subprocess, "Popen") as child:
            self.assertIs(serve._launch_session(self.p, tid, ["true"]), child.return_value)
            child.assert_called_once()
        self.assertEqual(hand.rows(self.p)[0]["state"], "sent")
