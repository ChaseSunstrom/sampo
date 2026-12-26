"""T-10556. Local notify decisions are batched without turning them into approvals."""
# map-links: plugin/lib/sampo/hitl.py plugin/lib/sampo/cli.py
import io
import threading
import time
from unittest import mock

from test_hitl_policy import Fixture
from sampo import core as c, hitl, hooks


class NotifyDigest(Fixture):
    def event(self, stage="review"):
        self.assertIsNone(hitl.stage_hold(self.p, stage, None, "private-verb", "private-command"))

    def test_threshold_preview_and_human_delivery_only_once(self):
        self.project(review="notify", build="notify")
        self.assertEqual(self.fm("gate", "digest").stdout, "")
        for _ in range(4):
            self.event()
        self.assertFalse(self.fm_json("gate", "digest")["due"])
        self.event("build")
        got = self.fm_json("gate", "digest")
        self.assertEqual(got["stages"], {"review": 4, "build": 1})
        self.assertNotIn("private-", str(c.read_meta(self.p)))
        self.assertEqual(self.fm_json("gate", "digest"), got)
        with mock.patch.object(hitl, "agent_session", return_value=""), \
                mock.patch.object(hitl.sys.stdin, "isatty", return_value=True), \
                mock.patch.object(hitl.sys.stdout, "isatty", return_value=True):
            lines = []
            hitl.show_digest(self.p, lines.append)
            self.assertIn("review", lines[0])
            hitl.show_digest(self.p, lines.append)
            self.assertEqual(len(lines), 1)

    def test_urgent_delivery_failure_and_racing_event(self):
        self.project(outward="notify", review="notify")
        self.event("outward")
        with mock.patch.object(hitl, "agent_session", return_value=""), \
                mock.patch.object(hitl.sys.stdin, "isatty", return_value=True), \
                mock.patch.object(hitl.sys.stdout, "isatty", return_value=True):
            with self.assertRaises(BrokenPipeError):
                hitl.show_digest(self.p, mock.Mock(side_effect=BrokenPipeError))
            self.assertEqual(self.fm_json("gate", "digest")["stages"], {"outward": 1})
            hitl.show_digest(self.p, lambda _: self.event())
            self.assertEqual(self.fm_json("gate", "digest")["pending"], 1)

    def test_agent_and_unrelated_modes_never_consume_or_add(self):
        self.project(outward="notify", review="ask", plan="off")
        self.event("outward")
        self.event("intake")
        with mock.patch.object(hitl, "agent_session", return_value="agent"), \
                mock.patch.object(hitl.sys.stdin, "isatty", return_value=True), \
                mock.patch.object(hitl.sys.stdout, "isatty", return_value=True):
            for stage in ("review", "plan"):
                self.assertTrue(hitl.stage_hold(self.p, stage, None, "x", "y"))
            hitl.show_digest(self.p, mock.Mock())
        self.assertEqual(self.fm_json("gate", "digest")["pending"], 1)


class DigestAndAbsence(Fixture):
    """T-10556: a due digest goes out once over the stage's channels; a person away gets one note, and the asks are kept."""

    def setUp(self):
        super().setUp()
        self.sent, self.down = [], False
        patcher = mock.patch.dict(hitl.CHANNELS)
        patcher.start()
        self.addCleanup(patcher.stop)

        def fake(p, card, text):
            if self.down:
                raise OSError("down")
            self.sent.append(text)
        hitl.register("fake", fake)

    def event(self, stage="review"):
        self.assertIsNone(hitl.stage_hold(self.p, stage, None, "x", "y"))

    def hold(self, stage):
        with mock.patch.object(hitl, "agent_session", return_value="agent"):
            return hitl.stage_hold(self.p, stage, None, f"{stage} it", f"sampo {stage}")

    def test_one_digest_goes_out_when_the_queue_clears_its_bar_and_none_before(self):
        self.project(review={"mode": "notify", "channels": ["fake"]}, outward={"mode": "notify", "channels": ["fake"]})
        self.assertEqual(hitl.send_digest(self.p), [], "an empty queue sends nothing")
        for _ in range(4):
            self.event()
        self.assertEqual(self.sent, [])
        self.event()
        self.assertEqual(self.sent, [f"Sampo, {self.p.slug}: Notify decisions review 5"])
        self.event()
        self.assertEqual(len(self.sent), 1, "the queue started again from nothing")
        self.event("outward")
        self.assertEqual(self.sent[1:], [f"Sampo, {self.p.slug}: Notify decisions review 1, outward 1"], "an urgent stage clears the bar alone")

    def test_a_digest_no_channel_took_stays_queued(self):
        self.project(review={"mode": "notify", "channels": ["fake"]})
        self.down = True
        for _ in range(5):
            self.event()
        self.assertEqual(self.fm_json("gate", "digest")["pending"], 5)
        self.down = False
        self.event()
        self.assertEqual(self.sent, [f"Sampo, {self.p.slug}: Notify decisions review 6"])

    def test_away_the_asking_stages_pause_with_one_note_and_a_prompt_resumes_them(self):
        self.project(land={"mode": "ask", "channels": ["fake"]}, ship={"mode": "ask", "channels": ["fake"]})
        c.log_event(self.p, "prompt", data={"text": "a program's", "headless": False}, session="s-2")  # unsigned: nobody's
        self.assertIsNone(hitl.last_heard(self.p))
        c.log_event(self.p, "prompt", data={"text": "carry on", "mode": "default", "headless": False}, session="s-1",
                    seal=c.prompt_sealer()[0])
        self.assertIn("told over fake", self.hold("land"))
        start = time.time()
        with mock.patch.object(hitl.time, "time", return_value=start + 60):
            self.assertIn("told already", self.hold("land"))
        with mock.patch.object(hitl.time, "time", return_value=start + hitl.TIMEOUT_DEFAULT - 60), \
                mock.patch.object(hitl, "ABSENT_S", 1000):
            self.assertIn("you are away", self.hold("ship"))
            self.assertIn("you are away", self.hold("ship"))
            self.assertIn("held:", self.hold("land"), "an absence approves nothing")
        self.assertEqual(len(self.sent), 2, self.sent)  # the first ask, then one note
        self.assertIn("1 ask(s) kept", self.sent[1])
        with mock.patch.object(hitl.time, "time", return_value=start + 5 * 86400):
            self.assertEqual(len(hitl.pending_asks(self.p)), 1, "kept past its own time")
        out = self.hook("UserPromptSubmit", {"prompt": "I am back", "session_id": "s-1"}).stdout
        self.assertIn("1 ask(s) were kept while you were away", out)
        self.assertNotIn("stage_absent", c.read_meta(self.p))
        self.assertIn("told over fake", self.hold("ship"))

    def test_only_the_persons_own_prompt_ends_an_absence(self):
        self.project(land={"mode": "ask", "channels": ["fake"]})
        with mock.patch.object(hitl, "last_heard", return_value=time.time() - hitl.ABSENT_S):
            self.hold("land")
        c.log_event(self.p, "ask_answered", data={"answer": "yes"})  # a row of the ledger is not the person
        self.hook("UserPromptSubmit", {"prompt": "<task-notification>done</task-notification>", "session_id": "s-1"})
        self.assertIn("stage_absent", c.read_meta(self.p))
        self.assertIn("you are away", self.hold("land"))
        for who, more in {"a worker": {"env": {"FOREMAN_WORKER_OF": "T-0001"}}, "a claude inside a claude": {"flags": [], "nested": True}}.items():
            self.hook("UserPromptSubmit", {"prompt": "hello again", "session_id": "s-1"}, **more)
            self.assertIn("stage_absent", c.read_meta(self.p), who)
        with mock.patch.object(hooks, "_hook_claude", return_value=(1, "", ["claude"])), mock.patch.object(hooks, "_claude_id", return_value="cid"), \
                mock.patch.object(hooks, "_sent_by_program", return_value=False), mock.patch.object(hooks, "_nested_claude", return_value=False), \
                mock.patch.object(hooks, "_not_typed", return_value=("", "")):
            for typed in ({"pane": 1}, None):  # a program that types into a terminal, then the person
                with mock.patch.object(c, "typed_refuse", return_value=typed):
                    hooks._user_prompt_submit({"session_id": "s-1", "cwd": self.repo, "prompt": "hello again"})
                self.assertEqual("stage_absent" in c.read_meta(self.p), bool(typed))

    def test_a_digest_that_can_not_go_out_never_stops_the_verb(self):
        self.project(outward={"mode": "notify", "channels": ["fake"]})
        err = io.StringIO()
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable("x")), mock.patch.object(hitl.sys, "stderr", err):
            self.event("outward")
        self.assertIn("the digest was not sent (PrivateTermsUnreadable)", err.getvalue())
        self.assertEqual((self.sent, self.fm_json("gate", "digest")["pending"]), ([], 1))

    def test_a_digest_sent_while_another_session_holds_the_lock_goes_out_once(self):
        self.project(outward={"mode": "notify", "channels": ["slow"]})
        held, threads = threading.Event(), []

        def busy():
            with c.lock(self.p.dir):
                held.set()
                time.sleep(0.8)

        def slow(p, card, text):
            self.sent.append(text)
            if not threads:
                threads.append(threading.Thread(target=busy))
                threads[0].start()
                held.wait(10)
        hitl.register("slow", slow)
        self.event("outward")
        threads[0].join(10)
        self.assertEqual((len(self.sent), self.fm_json("gate", "digest")["pending"]), (1, 0))

    def test_an_absence_is_judged_again_under_the_lock(self):
        self.project(land={"mode": "ask", "channels": ["fake"]}, ship={"mode": "ask", "channels": ["fake"]})
        away = time.time() - hitl.ABSENT_S
        with mock.patch.object(hitl, "last_heard", side_effect=[away, time.time()]):
            self.assertIn("told over fake", self.hold("land"), "the person's prompt came between the look and the lock")
        self.assertNotIn("stage_absent", c.read_meta(self.p))
        real = c.lock

        def second(folder, *a, **k):  # another verb held at the same moment paused the stages first
            c.write_meta(self.p, dict(c.read_meta(self.p), stage_absent=1.0))
            return real(folder, *a, **k)
        with mock.patch.object(hitl, "last_heard", return_value=away), mock.patch.object(c, "lock", second):
            self.assertIn("you are away", self.hold("ship"))
        self.assertEqual((len(self.sent), c.read_meta(self.p)["stage_absent"]), (1, 1.0), "one note, the first verb's")

    def test_an_away_note_that_can_not_be_told_pauses_nothing(self):
        self.project(land={"mode": "ask", "channels": ["fake"]})
        with mock.patch.object(hitl, "last_heard", return_value=time.time() - hitl.ABSENT_S), \
                mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable("x")):
            self.assertIn("the ask was not sent", self.hold("land"))
        self.assertNotIn("stage_absent", c.read_meta(self.p))
