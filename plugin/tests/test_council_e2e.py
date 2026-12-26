"""T-5215. Two scripted seats, one real Smith run and a hand-off in its disposable project."""
# map-links: plugin/lib/sampo/council.py plugin/lib/sampo/smith.py plugin/lib/sampo/bus.py plugin/lib/sampo/handover.py plugin/lib/sampo/serve.py
import sys
import json
from pathlib import Path
import subprocess
from unittest import mock

from helpers import FM
from test_code import FIX, CodeCase, call, plan
from test_council import reply
from test_council_smith import MARK
from sampo import bus, core as c, handover, serve


class CouncilRun(CodeCase):
    def test_review_mail_and_priority_handoff(self):
        p = c.find_project(self.repo)
        scratch = Path(self.repo, "scratch")
        scratch.mkdir()
        actions = [call("run", cmd="pwd"), call("run", cmd="rm -r scratch"), *FIX]
        actor = self.serve("openai", *actions, name="actor")
        planner = self.serve("openai", plan(), name="planner")
        planner.asides[MARK] = [reply(False, "retain the empty fixture"), reply(False)]
        tid, note = "T-0001", "Include the sign convention in the review"
        who = "fm-code-" + tid
        delivery, receipts = [], []
        original = actor.reply

        def observe(step):
            # Called after each HTTP prompt arrives and before it is answered. Inject the note just before
            # the first harmless tool call. Its guard cannot acknowledge the note on the model's behalf.
            if step is actions[0]:
                sent = subprocess.run([FM, "bus", "send", tid, note, "--json"], cwd=self.repo,
                                      env=self.env({"FOREMAN_SESSION_ID": "fixture-sender"}), timeout=15,
                                      capture_output=True, text=True)
                delivery.append(sent)
            if delivery and delivery[0].returncode == 0 and any(step is action for action in actions):
                receipts.append(bus.read_receipt(who, json.loads(delivery[0].stdout)["t"]))
            return original(step)

        with mock.patch.object(actor, "reply", side_effect=observe):
            self.code("fix add", "--model", "actor", "--planner", "planner")
        self.land()  # the follow-up below is closed here: its change is what trunk lacks
        sent, = delivery
        self.assertEqual(sent.returncode, 0, sent.stderr)
        self.assertIn(who, json.loads(sent.stdout)["targets"])
        self.assertEqual(receipts, [False, False, True, True])
        self.assertNotIn(note, actor.said(0))
        self.assertIn(note, actor.said(1))
        self.assertNotIn(note, actor.said(2))
        self.assertFalse(bus.unread(who, project=p.slug, mark=False))
        self.assertTrue(scratch.is_dir())
        self.assertEqual(self.task(tid)["status"], "done")
        self.assertIn("a + b", self.calc())

        checks = c.ledger_events(p, ("council",))
        self.assertEqual(len({e["data"]["run"] for e in checks}), 1)
        self.assertEqual([(e["data"]["point"], e["data"]["checker"], e["data"]["decision"]) for e in checks],
                         [("plan", "actor", "agree"), ("step", "planner", "refuse"), ("done", "planner", "agree")])
        report = self.fm_json("council")
        self.assertEqual(report["checks"], {"plan": 1, "step": 1, "done": 1})
        self.assertEqual(report["decisions"], {"agree": 2, "refuse": 1})

        def planned(name):
            return self.fm_json("task", "new", name, "--type", "CLEAN", "--tier", "S", "--scope", name + ".py",
                                "--ac", "works", "--step", "document the example")["id"]

        first, follow = planned("formatting"), planned("examples")
        self.assertEqual(serve._next_runnable(p, set(), set()).id, first)
        owner = "fixture-owner"
        link = handover.give(p, follow, "run", owner, "follow up on the reviewed addition")
        self.assertEqual(serve._next_runnable(p, set(), set()).id, follow)
        self.assertFalse(bus.read_receipt("run", link["t"]))
        with mock.patch.object(serve.subprocess, "Popen") as stub:
            self.assertIs(serve._launch_session(p, follow, [sys.executable]), stub.return_value)
            stub.assert_called_once()
        self.assertTrue(bus.read_receipt("run", link["t"]))
        self.assertEqual(handover.rows(p)[0]["state"], "taken")
        self.assertFalse(bus.unread(owner))
        self.fm("task", "step", follow, "done", "1", "--evidence", "test", "example verified")
        self.fm("task", "ac", follow, "check", "1", "--evidence", "test", "passed")
        self.fm("task", "audit", follow, "self", "checklist", "ok")
        self.fm("task", "done", follow)
        answer, = bus.unread(owner)
        self.assertEqual((answer["from"], answer["hand_id"]), ("run", link["id"]))
        self.assertIn(f"{follow} done", answer["text"])
        self.fm("hand", "list")
        self.assertFalse(bus.unread(owner), "reconciling an already closed hand-off must not reply twice")
