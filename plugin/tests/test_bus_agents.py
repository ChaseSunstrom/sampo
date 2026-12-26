"""T-5212. Task mail is scoped at send time. Only a Smith turn that shows the note acknowledges it."""
# map-links: plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/smith.py
import json
import os
import subprocess
from types import SimpleNamespace
from unittest import mock

from helpers import FM
from test_bus import Base
from sampo import bus, core as c, smith


class TaskMail(Base):
    def setUp(self):
        super().setUp()
        self.p = self.project()
        self.tid = c.active_brief_fast(self.p, self.p.lane).id
        self.who = "fm-code-" + self.tid
        self.run_ = smith.Run(SimpleNamespace(max_steps=3), self.repo, os.path.join(self.p.dir, "code"))
        self.run_.tid, self.run_.slug = self.tid, self.p.slug
        self.enterContext(mock.patch.dict(os.environ, CLAUDE_CODE_SESSION_ID="parent-session",
                                          FOREMAN_SESSION_ID="old-session", FOREMAN_HOME=self.home))

    def submit(self, text):
        raw = self.fm("bus", "send", self.tid, text, "--json", env={"CLAUDE_CODE_SESSION_ID": "parent-session"})
        return json.loads(raw.stdout)

    def test_task_expands_to_live_project_sessions_and_a_locked_run_once(self):
        self.snap("active-session")
        self.snap("unrelated", project="other-project")
        smith._hold(self.run_)
        self.addCleanup(self.run_.lock.close)
        sent = self.submit("use the parser")
        self.assertEqual(set(sent["targets"]), {"active-session", self.who})
        self.assertEqual([m["text"] for m in bus.unread("active-session")], ["use the parser"])
        self.assertFalse(bus.unread("active-session-extra"))
        self.assertFalse(bus.unread("unrelated"))
        self.assertFalse(bus.unread(self.who + "0"))
        self.assertFalse(bus.unread(self.who, project="other-project"))
        self.assertEqual(len(bus.unread(self.who, project=self.p.slug, mark=False)), 1)
        self.assertFalse(bus.read_receipt(self.who, sent["t"]))
        rows = json.loads(self.fm("bus", "receipt", "--json",
                                  env={"CLAUDE_CODE_SESSION_ID": "parent-session"}).stdout)["receipts"]
        self.assertEqual({r["to"]: r["read"] for r in rows}, {"active-session": True, self.who: False})

        bus.unread(self.who, project=self.p.slug)
        self.assertTrue(bus.read_receipt(self.who, sent["t"]))

    def test_live_builder_receives_mail_for_its_lease_with_another_task_in_focus(self):
        self.snap("builder-session")
        self.tid = self.task("Write CLI", focus=False)
        bus.take_scope(self.p, self.tid, [("mod.py", "*")], me="builder-session")
        self.assertEqual(self.submit("where is the test?")["targets"], ["builder-session"])
        self.assertEqual(bus.unread("builder-session")[0]["text"], "where is the test?")

    def test_two_notes_in_one_clock_tick_have_separate_receipts(self):
        with mock.patch.object(bus.time, "time", return_value=1_800_000_000.0):
            one, two = [bus.send(self.who, text, sender="parent-session") for text in ("one", "two")]
        bus.delivered(self.who, [one])
        self.assertTrue(bus.read_receipt(self.who, one["t"]))
        self.assertFalse(bus.read_receipt(self.who, two["t"]))
        self.assertEqual([m["text"] for m in bus.unread(self.who)], ["two"])
        bus.delivered(self.who, [one])
        self.assertTrue(bus.read_receipt(self.who, two["t"]))

    def test_an_unowned_task_cannot_degrade_to_a_session_prefix_or_a_broadcast(self):
        result = self.fm("bus", "send", self.tid, "private task note", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(bus.unread(self.tid + "elsewhere"))

    def test_guard_does_not_eat_mail_and_a_run_command_has_its_own_identity(self):
        original = bus.send(self.who, "parser update", sender="sender")
        bus.send("parent-session", "private parent update", sender="sender")
        self.run_.guard("Bash", {"command": "pwd"})
        self.assertFalse(bus.read_receipt(self.who, original["t"]))
        env = self.run_.env()
        self.assertEqual(env["FOREMAN_SESSION_ID"], self.who)
        self.assertNotIn("CLAUDE_CODE_SESSION_ID", env)
        def cli(*args):
            proc = subprocess.run([FM, "bus", *args, "--json"], env=env, cwd=self.repo, check=True,
                                  timeout=20, capture_output=True, text=True)
            return json.loads(proc.stdout)
        self.assertEqual([m["text"] for m in cli("read")["messages"]], ["parser update"])
        self.assertTrue(bus.read_receipt(self.who, original["t"]))
        self.assertEqual(cli("send", "sender", "ack")["from"], self.who)
        self.assertIn(self.who, bus.render(bus.unread("sender")))
        self.assertEqual([m["text"] for m in bus.unread("parent-session")], ["private parent update"])

    def phase(self, answer, local=True):
        profile = dict(kind="openai", name="fixture", tools=False,
                       base_url="http://127.0.0.1:1" if local else "https://unavailable.invalid")
        self.run_.msgs["step:1"] = [dict(role="user", content="Fix the parser")]
        with mock.patch.object(smith, "complete_retrying", side_effect=answer), \
                mock.patch.object(self.run_, "step", side_effect=RuntimeError("action reached")), \
                mock.patch.object(self.run_, "usage"), mock.patch.object(self.run_, "sight", side_effect=lambda n, m, p: m):
            self.run_.phase("step:1", profile, "Fix the parser")

    def test_local_turn_sees_fenced_mail_and_acknowledges_only_the_delivered_snapshot(self):
        first = bus.send(self.who, "check the parser", sender="parent-session")
        later, before, prompts = [], [], []
        def answer(run, profile, messages, **kw):
            prompts.append(json.dumps(messages))
            before.append(bus.read_receipt(self.who, first["t"]))
            later.append(bus.send(self.who, "newer note", sender="parent-session"))
            return dict(text='{"action":"read","path":"README.md"}', stop="stop", usage={}, tool_calls=[])
        with self.assertRaisesRegex(RuntimeError, "action reached"):
            self.phase(answer)
        self.assertEqual(before, [False])
        self.assertIn("check the parser", prompts[0])
        self.assertIn("<data-", prompts[0])
        self.assertTrue(bus.read_receipt(self.who, first["t"]))
        self.assertFalse(bus.read_receipt(self.who, later[0]["t"]))
        self.assertEqual([m["text"] for m in bus.unread(self.who, mark=False)], ["newer note"])

    def test_handoff_proof_identity_is_distinct_from_the_locked_tasks_mailbox(self):
        sid = "run-" + "b" * 32
        self.run_._handoff_session = (self.tid, sid)
        self.assertEqual(self.run_.env()["FOREMAN_SESSION_ID"], sid)
        smith._hold(self.run_)
        self.addCleanup(self.run_.lock.close)
        msg = self.submit("check this handoff")
        self.assertIn(self.who, msg["targets"])
        def answer(run, profile, messages, **kw):
            self.assertIn("check this handoff", json.dumps(messages))
            return dict(text='{"action":"read","path":"README.md"}', stop="stop", usage={}, tool_calls=[])
        with self.assertRaisesRegex(RuntimeError, "action reached"):
            self.phase(answer)
        self.assertFalse(bus.unread(self.who, project=self.p.slug, mark=False))
        self.assertFalse(bus.read_receipt(sid, msg["t"]))

    def test_an_unsent_failed_or_truncated_prompt_never_counts_as_delivery(self):
        msg = bus.send(self.who, "verify locally", sender="parent-session")
        def unavailable(run, profile, messages, **kw):
            self.assertNotIn("verify locally", json.dumps(messages))
            raise RuntimeError("unavailable")
        with self.assertRaisesRegex(RuntimeError, "unavailable"):
            self.phase(unavailable, local=False)
        with self.assertRaisesRegex(RuntimeError, "offline"):
            self.phase(RuntimeError("offline"))
        with mock.patch.object(smith, "check_truncated", side_effect=smith.CodeError("cut")):
            with self.assertRaisesRegex(smith.CodeError, "cut"):
                self.phase(lambda *a, **k: dict(text="{}", stop="stop", usage={}, tool_calls=[]))
        self.assertFalse(bus.read_receipt(self.who, msg["t"]))

    def test_a_message_removed_by_context_fitting_is_still_pending(self):
        msg = bus.send(self.who, "check the parser", sender="parent-session")
        def fit(run, profile, messages, use):
            self.assertIn("check the parser", str(messages))
            return [dict(role="user", content="Shortened task")]
        with mock.patch.object(smith, "fit", side_effect=fit), self.assertRaisesRegex(RuntimeError, "action reached"):
            self.phase(lambda *a, **k: dict(text='{"action":"read","path":"README.md"}', stop="stop",
                                            usage={}, tool_calls=[]))
        self.assertFalse(bus.read_receipt(self.who, msg["t"]))

    def test_run_id_is_exact_and_excess_notes_wait_for_a_later_turn(self):
        for i in range(5):
            bus.send(self.who, str(i) + " body" * 250, sender="parent-session")
        self.assertFalse(bus.unread(self.who + "0"))
        with self.assertRaisesRegex(RuntimeError, "action reached"):
            self.phase(lambda *a, **k: dict(text='{"action":"read","path":"README.md"}', stop="stop",
                                            usage={}, tool_calls=[]))
        pending = bus.unread(self.who, mark=False)
        self.assertLess(len(pending), 5)
        self.assertGreater(len(pending), 0)
        self.assertTrue(pending[-1]["text"].startswith("4 body"))
