"""T-5232. One Stop and its asynchronous observer share a foresight action."""
# map-links: plugin/lib/sampo/ahead.py plugin/lib/sampo/hooks.py
import json
import os
import subprocess
import time
from unittest import mock

from helpers import PLUGIN
from test_ahead import Ahead, MSG, book, stamp, transcript
from sampo import ahead, core as c, hooks


class Claims(Ahead):
    def setUp(self):
        super().setUp()
        self.pl = dict(session_id="s1", last_assistant_message=MSG, transcript_path=transcript(os.path.join(self.tmp, "t")))
        self.sd = dict(drive=True, paused=False)
        self.began = time.time() - 60
        self.gate = {"drive": {"s1": {"turn_at": self.began}}}
        book(self.p)

    def hold(self):
        return hooks._ahead_hold(self.p, self.sd, self.pl, self.gate)

    def actions(self):
        with open(os.path.join(self.p.dir, ahead.ROWS)) as f:
            return [e["how"] for e in map(json.loads, f) if e.get("event") == "acted"]

    def test_claim_lost_between_top_and_hold_never_prints_or_spends_another_turn(self):
        first, = self.rows()
        with mock.patch.object(ahead, "top", return_value=first):
            self.assertTrue(ahead.act(self.p, first["id"], "woke", session="s1", turn_at=self.began))
            self.assertIsNone(self.hold())
        self.assertNotIn("ahead_turn", self.gate["drive"]["s1"])
        book(self.p, "A-2")
        self.assertIsNone(self.hold(), "another row of this same user turn")
        self.assertEqual(self.actions(), ["woke"])
        self.gate["drive"]["s1"]["turn_at"] += 30
        self.assertIn("sampo doctor", self.hold())

    def test_wake_loses_to_synchronous_hold_across_sessions_and_rows(self):
        self.assertIn("sampo doctor", self.hold())
        self.assertFalse(ahead.act(self.p, "A-1", "woke", session="other", turn_at=self.began))
        book(self.p, "A-2")
        self.assertFalse(ahead.act(self.p, "A-2", "woke", session="s1", turn_at=self.began))
        self.assertEqual(self.actions(), ["continued"])


class WakeBase(Ahead):
    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.dict(os.environ, FOREMAN_AHEAD_WAKE_S="1", FOREMAN_NO_BACKGROUND="1"))
        self.began = time.time() - 5
        self.log = transcript(os.path.join(self.tmp, "t"))
        self.pl = dict(hook_event_name="Stop", session_id="s1", last_assistant_message=MSG, cwd=self.repo,
                       transcript_path=self.log, stop_hook_active=False)
        hooks._write_gate(self.p, {"drive": {"s1": {"turn_at": self.began}}, "evidence": []})
        self.ticket = ahead.spawn_detached(self.p, "s1", MSG)
        self.hits["unpushed"] = "pending"
        self.saved = ahead.say(self.p)

    def approve(self):
        ahead.approve_wake(self.p, self.ticket, self.began)

    def row(self, **kwargs):
        book(self.p, **kwargs)
        path = os.path.join(self.p.dir, ahead.ROWS)
        with open(path) as f:
            lines = f.readlines()
        row = dict(json.loads(lines[-1]), turn=self.saved["turn"], since=self.saved["at"])
        with open(path, "w") as f:
            f.writelines(lines[:-1] + [json.dumps(row) + "\n"])
        return row

    def wake(self, code=0, **kw):
        import io
        with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            self.assertEqual(ahead.wake(json.dumps(dict(self.pl, **kw))), code)
            if not code:
                self.assertFalse(err.getvalue())
            return err.getvalue()


class Wake(WakeBase):
    def test_escape_cancels_a_previously_approved_wake(self):
        self.approve()
        self.row()
        hooks.interrupt(dict(self.pl, source="user", reason="stop"))
        self.wake()
        self.assertEqual(self.calls, [])

    def test_reprobe_once_after_booking_then_one_lead_only(self):
        self.approve()
        self.row()
        self.assertIn("sampo doctor", self.wake(2))
        self.wake()
        self.assertEqual(self.rows()[0]["how"], "woke")
        self.assertEqual(self.calls, ["unpushed"])

    def test_rejects_a_changed_probe_or_new_turn_after_probe(self):
        self.approve()
        self.row()
        for state in (None, OSError("no reading")):
            self.hits["unpushed"] = state
            self.wake()
        self.assertEqual(self.calls, ["unpushed"] * 2)
        with mock.patch.dict(ahead.PROBES, unpushed=lambda *a: transcript(self.log, later="stop for now")):
            self.wake()
        self.assertFalse(self.rows()[0]["acted"])

    def test_unapproved_stop_paused_headless_off_asking_or_interrupted_is_silent(self):
        self.row()
        with mock.patch.object(ahead, "WAKE_S", .05):
            self.wake()
        self.approve()
        for patch in ({"paused": True}, {"drive": False, "paused": False}):
            c.update_meta(self.p, **patch)
            self.wake()
        c.update_meta(self.p, drive=True)
        with mock.patch.dict(os.environ, FOREMAN_DRIVE_TASK="T-1234"):
            self.wake()
        with mock.patch.object(hooks, "needs_user", return_value=True):
            self.wake()
        self.wake(stop_hook_active=True)
        self.wake(hook_event_name="SessionStart")
        transcript(self.log, later="please wait")
        self.wake()
        self.assertFalse(self.rows()[0]["acted"])
        self.assertFalse(self.calls)

    def test_absent_or_unfit_or_muted_or_claimed_rows_never_wake(self):
        self.approve()
        for i, kw in enumerate((dict(verdict="dropped"), dict(verdict="unchecked"), dict(what="echo anything"),
                                dict(kind="tell"), dict(acted=True), dict(session="s2"))):
            self.row(rid="X-" + str(i), **kw)
        self.wake()
        self.row()
        with mock.patch.object(ahead, "precision_ok", return_value=False):
            self.wake()
        self.assertFalse(self.calls)
        self.assertTrue(ahead.act(self.p, "A-1", "stale"))
        self.wake()
        self.assertFalse(self.calls)

    def test_foreign_handoff_or_completed_empty_memo_does_not_poll(self):
        self.approve()
        book(self.p)
        c.write_atomic(ahead._memo_path(self.p), json.dumps({"turn": self.saved["turn"]}))
        with mock.patch.object(time, "sleep", side_effect=AssertionError) as sleep:
            self.wake(last_assistant_message="another turn")
            self.wake()
        sleep.assert_not_called()

    def test_waiting_reads_unchanged_tail_only_once_and_stops_when_replaced(self):
        book(self.p, "x")
        self.approve()
        polls = []

        def replace(_):
            polls.append(True)
            if len(polls) == 2:
                self.wake(stop_hook_active=True)

        with mock.patch.object(time, "sleep", side_effect=replace), mock.patch.object(ahead, "rows", wraps=ahead.rows) as read:
            self.wake()
        self.assertEqual(len(polls), 2)
        read.assert_called_once()

    def test_pending_row_obeys_deadline_and_rechecks_after_waiting(self):
        book(self.p, "x")
        self.approve()
        with mock.patch.object(ahead, "WAKE_S", .05):
            start = time.monotonic()
            self.wake()
            self.assertLess(time.monotonic() - start, .7)
        with mock.patch.object(time, "sleep", side_effect=lambda _: self.row()) as sleeper:
            self.wake(2)
        sleeper.assert_called_once()


class Entry(WakeBase):
    def setUp(self):
        super().setUp()
        self.script = os.path.join(PLUGIN, "hooks", "ahead-wake")

    def run_script(self, raw):
        return subprocess.run([self.script], input=raw, capture_output=True, cwd=self.repo, timeout=8)

    def test_manifest_and_bad_input(self):
        with open(os.path.join(PLUGIN, "hooks", "hooks.json")) as f:
            entries = [h for g in json.load(f)["hooks"]["Stop"] for h in g["hooks"] if h.get("asyncRewake")]
        self.assertEqual([os.path.basename(h["command"]) for h in entries], ["wait-timer", "ahead-wake"])
        self.assertEqual(entries[-1]["args"], [])
        self.assertGreater(entries[-1]["timeout"], ahead.WAKE_S)
        for raw in (b"", b"{", b"[]", b"\xff"):
            p = self.run_script(raw)
            self.assertEqual((p.returncode, p.stdout, p.stderr), (0, b"", b""))

    def test_seeded_real_local_probe_wakes_once(self):
        # A local ref and an old fixture commit suffice for selfcheck.unshipped. No remote is configured.
        subprocess.run(["git", "update-ref", "refs/foreman/shipped", "HEAD"], cwd=self.repo, check=True)
        old = stamp(3)
        env = dict(os.environ, GIT_AUTHOR_DATE=old, GIT_COMMITTER_DATE=old)
        subprocess.run(["git", "commit", "-qm", "fixture", "--allow-empty"], env=env, cwd=self.repo, check=True)
        self.row()
        self.approve()
        raw = json.dumps(self.pl).encode()
        p = self.run_script(raw)
        self.assertEqual((p.returncode, p.stdout), (2, b""), p.stderr)
        self.assertIn(b"sampo doctor", p.stderr)
        self.assertEqual(self.run_script(raw).returncode, 0)
        self.assertEqual(self.rows()[0]["how"], "woke")

    def test_new_stop_ends_the_older_observer_without_signalling_processes(self):
        book(self.p)
        self.approve()
        marker = ahead._session_path(self.p, "s1", "watch")
        env = dict(os.environ, FOREMAN_AHEAD_WAKE_S="12")
        with subprocess.Popen([self.script], cwd=self.repo, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=env) as older:
            older.stdin.write(json.dumps(self.pl).encode())
            older.stdin.close()
            end = time.monotonic() + 6
            while not os.path.isfile(marker) and time.monotonic() < end and older.poll() is None:
                time.sleep(.05)
            self.assertTrue(os.path.isfile(marker))
            self.assertIsNone(older.poll())
            self.assertEqual(self.run_script(json.dumps(dict(self.pl, stop_hook_active=True)).encode()).returncode, 0)
            self.assertEqual(older.wait(timeout=4), 0)
            self.assertEqual(older.stderr.read(), b"")
