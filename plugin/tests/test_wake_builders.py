"""T-5226. Idle builder waits use current facts and a deterministic clock."""
# map-links: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py
import contextlib
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from unittest import mock

from test_hooks import HookCase
from sampo import bus, core as c, hooks as h, selfcheck


class BuilderTimer(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.task("Build without a display", focus=False)
        self.p = self.project()
        self.sid = "sess-1"
        self.aid = "agent007"
        self.lane = Path(self.repo, ".claude", "worktrees", "agent-" + self.aid)
        subprocess.run(["git", "worktree", "add", "-q", "-b", "fixture", str(self.lane)], cwd=self.repo, check=True)
        self.start = self.now = int(time.time())
        self.edit = self.lane / "file.py"
        self.edit.write_text("x = 1")
        self.change()
        self.update(builder=c.now(), lane=str(self.lane),
                    builder_proc=f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}")
        self.record = dict(since={self.aid: self.now}, at=self.now, kinds={self.aid: "builder"},
                           lanes={self.tid: str(self.lane)})
        self.drive = dict(wait_jobs=self.record)
        self.gate = Path(self.p.dir, "gate.json")

    def change(self):
        os.utime(self.edit, (self.now, self.now))

    def update(self, **fields):
        b = c.find_brief(self.p, self.tid)
        b.meta.update(fields)
        c.save_brief(self.p, b)

    def save(self):
        self.gate.write_text(json.dumps({"drive": {self.sid: self.drive}}))

    def stamp(self, age=0, **opts):
        params = dict(session=self.sid, agent=self.aid, command="private fixture text", cwd=str(self.lane / "child"))
        with mock.patch.object(time, "time", return_value=self.now - age):
            c.stamp_call("callid", **{**params, **opts})

    def timer(self, action=None, stall="0.5", call=45):
        self.save()
        sleeps = []
        def sleep(seconds):
            if seconds:
                self.now += seconds
                sleeps.append(seconds)
                if len(sleeps) > 300:
                    raise RuntimeError("unbounded timer")
                if action:
                    action(len(sleeps))
        env = dict(FOREMAN_WAIT_SETTLE_S="0", FM_STALL_MIN=stall, FOREMAN_WAIT_BUILDER_POLL_S="300")
        raw = json.dumps({"session_id": self.sid, "cwd": self.repo})
        # Only a timer sleep advances the simulation. Subprocess.wait also
        # sleeps while reaping git, and must never synthesize builder actions.
        clock = mock.Mock(wraps=time, sleep=sleep)
        with mock.patch.dict(os.environ, env), mock.patch.object(signal, "signal"), \
                mock.patch.object(time, "time", side_effect=lambda: self.now), mock.patch.object(h, "time", clock), \
                mock.patch.object(selfcheck, "STUCK_CALL_S", call), mock.patch.object(h, "log_error") as error, \
                contextlib.redirect_stderr(io.StringIO()) as stderr:
            os.environ.pop("DISPLAY", None)
            answer = h.wait_timer(raw)
        error.assert_not_called()
        return answer, stderr.getvalue(), sleeps

    def test_stalled_lane_uses_live_deadline_and_claim_not_cached_snapshot(self):
        Path(self.p.dir, "stalled.json").write_text("{}")
        self.record["since"] = {}
        code, line, sleeps = self.timer()
        self.assertEqual(code, 2)
        self.assertIn(self.tid, line)
        self.assertIn("stalled", line)
        self.assertIn(f"sampo lane recover {self.tid}", line)
        self.assertAlmostEqual(sum(sleeps), 30, delta=1)
        self.record["at"] = self.now
        self.assertEqual(self.timer()[:2], (0, ""))

    def test_real_edit_moves_deadline_then_a_return_cancels(self):
        def work(n):
            self.change() if n == 1 else self.update(builder_returned=c.now())
        code, line, sleeps = self.timer(work)
        self.assertEqual((code, line), (0, ""))
        self.assertEqual(len(sleeps), 2)
        self.assertAlmostEqual(sum(sleeps), 60, delta=1)

    def test_call_takes_precedence_over_stalled_lane_without_echoing_command(self):
        self.stamp(age=10)
        code, line, sleeps = self.timer()
        self.assertEqual(code, 2)
        self.assertIn(self.aid, line)
        self.assertIn("call", line)
        self.assertIn("TaskOutput", line)
        self.assertNotIn("private fixture text", line)
        self.assertNotIn("stalled", line)
        self.assertAlmostEqual(sum(sleeps), 35, delta=1)
        self.record["at"] = self.now
        self.assertEqual(self.timer()[:2], (0, ""))

    def test_ended_call_and_moved_lane_rearm_until_user_turn(self):
        self.stamp(age=40)
        def work(n):
            if n == 1:
                c.call_done("callid")
                self.change()
            else:
                self.drive["turn_at"] = self.now
                self.save()
        code, line, sleeps = self.timer(work)
        self.assertEqual((code, line), (0, ""))
        self.assertEqual(len(sleeps), 2)
        self.assertAlmostEqual(sum(sleeps), 35, delta=1)

    def test_foreign_or_sibling_call_does_not_suppress_lane_stall(self):
        self.stamp(age=400, cwd=str(self.lane) + "-other", agent="other", session="elsewhere")
        code, line, _ = self.timer()
        self.assertEqual(code, 2)
        self.assertIn("stalled", line)

    def test_a_return_here_needs_no_second_notification_or_stale_alarm(self):
        self.stamp(90)
        self.update(builder_returned=c.now())
        h._event(dict(kind="subagent_stop", agent_id=self.aid, session_id=self.sid))
        self.assertEqual(self.timer()[:2], (0, ""))

    def test_a_held_train_does_not_silence_an_earlier_call_deadline(self):
        self.record["since"]["train"] = self.now
        self.record["kinds"]["train"] = "train"
        self.stamp(40)
        with mock.patch.object(h, "_train_live", return_value=True):
            code, line, sleeps = self.timer()
        self.assertEqual(code, 2)
        self.assertIn("call", line)
        self.assertAlmostEqual(sum(sleeps), 5, delta=1)

    def test_moving_work_has_no_age_only_alarm_and_the_hook_stops_on_budget(self):
        code, line, sleeps = self.timer(lambda _: self.change(), stall="10")
        self.assertEqual((code, line), (0, ""))
        self.assertLess(sum(sleeps), 7500)
        self.assertGreater(sum(sleeps), 7200)

    def test_later_stop_cancels_before_a_wake(self):
        def cancel(_):
            self.record["at"] = self.now
            self.save()
        self.assertEqual(self.timer(cancel)[:2], (0, ""))

    def test_an_earlier_job_deadline_wins_even_beside_a_busy_builder(self):
        self.stamp(age=5)
        self.record["since"]["gate"] = self.now - 60
        self.record["typ"] = {"gate": 10}
        code, line, sleeps = self.timer()
        self.assertEqual(code, 2)
        self.assertIn("gate", line)
        self.assertAlmostEqual(sum(sleeps), 10, delta=1)

    def test_a_reassigned_lane_does_not_wake_for_the_previous_builder(self):
        self.stamp(age=40)
        self.update(lane=str(self.lane) + "-other")
        self.assertEqual(self.timer()[:2], (0, ""))

    def test_a_hung_call_from_an_unlaned_waited_builder_is_timed(self):
        self.record.pop("lanes")
        self.stamp(age=40, cwd=self.repo)
        code, line, sleeps = self.timer()
        self.assertEqual(code, 2)
        self.assertIn("call", line)
        self.assertAlmostEqual(sum(sleeps), 5, delta=1)
