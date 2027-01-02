"""T-5229. Use measured wait times as earlier deadlines, never as extensions."""
# map-links: plugin/lib/sampo/hooks.py, plugin/lib/sampo/selfcheck.py
import contextlib
import io
import json
import os
from pathlib import Path
import signal
import time
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, hooks as h, selfcheck as sc


class TypicalWait(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = int(time.time())
        self.gate = Path(self.p.dir, "gate.json")
        self.sid = "fixture"
        # T-14058: a builder's limit follows the machine's load, whose own test is test_hooks'; these measure the deadline on a quiet one
        self.enterContext(mock.patch.object(h, "_load_scale", return_value=1.0))

    def test_measure_only_jobs_being_waited_on_and_store_no_command(self):
        for n in (25, 50, 75):
            c.log_event(self.p, "check_run", data={"results": [{"cmd": "unique command", "s": n, "exit": 0}]})
            c.log_event(self.p, "land_train", data={"lanes": ["T-0001"], "seconds": n + 30})
            c.log_event(self.p, "ship_test", data={"s": n + 10, "exit": 0})
        jobs = [dict(id=k, command="unique command") for k in ("one", "two", "gone")]
        jobs += [dict(id="ship", kind="ship"), dict(id="gate", kind="check"), dict(id="other", command="new")]
        since = dict.fromkeys(["one", "two", "train", "ship", "gate", "other"], self.now)
        with mock.patch.object(sc, "typical_of", wraps=sc.typical_of) as read:
            w = h._wait_record(self.p, since, self.now, {"train": "train"}, jobs)
        self.assertEqual(w["typ"], {"one": 50, "two": 50, "ship": 60, "train": 80, "gate": 50})
        self.assertNotIn("unique command", json.dumps(w))
        self.assertEqual(sum(m.kwargs.get("cmd") == "unique command" for m in read.call_args_list), 1)

    def test_event_only_jobs_use_one_history_read_and_no_stopped_or_unrelated_data(self):
        for n in (25, 50, 75):
            c.log_event(self.p, "check_run", data={"results": [dict(cmd=cmd, s=n, exit=0)
                                                                for cmd in ("first", "second", "third")]})
        tags = {cmd: sc.command_tag(cmd) for cmd in ("first", "second", "third")}
        since = {"first": self.now, "second": self.now - 60}
        with mock.patch.object(c, "ledger_events", wraps=c.ledger_events) as rows:
            w = h._wait_record(self.p, since, self.now, {}, None, tags=tags,
                               starts={"first": self.now - 70, "second": self.now + 1})
        self.assertEqual(w["typ"], {"first": 50, "second": 50})
        self.assertEqual(w["since"], {"first": self.now - 70, "second": self.now - 60})
        self.assertEqual(since["first"], self.now)
        self.assertEqual(rows.call_count, 1)

    def test_both_overrun_conditions_are_strict_and_bad_samples_do_not_wake(self):
        for typ, age in [(30, 90), (100, 160), (200, 300), (None, 600), (True, 600), (-3, 600),
                         (float("nan"), 600), ("invalid", 600)]:
            line = h.wait_wake({"j": self.now - age}, self.now, None, self.now, typ={"j": typ})
            self.assertIsNone(line, (typ, age))
        line = h.wait_wake({"j": self.now - 161}, self.now, None, self.now, typ={"j": 100}, returns_to="T-0001")
        self.assertIn("161 s", line)
        self.assertIn("typical 100 s", line)
        self.assertIn("T-0001", line)
        self.assertNotIn("20 min", line)

    def run_timer(self, typ, cancel="", kind=None, record=None):
        w = record or dict(since={"job": self.now - 10}, at=self.now, typ={"job": typ}, kinds={"job": kind})
        d = {"wait_jobs": w}
        def save():
            self.gate.write_text(json.dumps({"drive": {self.sid: d}}))
        save()
        start = self.now
        def sleep(seconds):
            self.now += seconds
            if seconds and cancel:
                if cancel == "turn":
                    d["turn_at"] = self.now
                else:
                    w["at"] = self.now
                save()
        raw = json.dumps({"session_id": self.sid, "cwd": self.repo})
        with mock.patch.object(signal, "signal"), mock.patch.dict(os.environ, FOREMAN_WAIT_SETTLE_S="0"), \
                mock.patch.object(time, "time", side_effect=lambda: self.now), mock.patch.object(time, "sleep", sleep), \
                contextlib.redirect_stderr(io.StringIO()) as stderr:
            code = h.wait_timer(raw)
        return code, stderr.getvalue(), self.now - start

    def test_measured_wake_is_early_once_only(self):
        code, line, elapsed = self.run_timer(100)
        self.assertEqual(code, 2)
        self.assertAlmostEqual(elapsed, 150, delta=1)
        self.assertIn("typical 100 s", line)
        self.assertEqual(self.run_timer(100)[0], 0)

    def test_a_wake_for_a_session_that_has_ended_is_no_failure(self):  # T-11968
        with mock.patch.object(h, "print", side_effect=BrokenPipeError, create=True), \
                mock.patch.object(h, "log_error") as failed:
            self.assertEqual(self.run_timer(100)[0], 0)
        failed.assert_not_called()

    def test_a_longer_history_does_not_extend_the_kind_deadline(self):
        code, line, elapsed = self.run_timer(5000, kind="ci")
        self.assertEqual(code, 2)
        self.assertAlmostEqual(elapsed, h.job_limit("ci") - 10, delta=1)
        self.assertIn("CI watch", line)

    def test_the_builder_deadline_checks_ownership_before_suggesting_a_stop(self):
        age = h.job_limit("builder")
        since = {"worker": self.now - age}
        kinds = {"worker": "builder"}
        self.assertIsNone(h.wait_wake(since, self.now, None, self.now - 1, kinds=kinds))
        line = h.wait_wake(since, self.now, None, self.now, kinds=kinds, returns_to="T-1234")
        self.assertIn("typical 30 min for a builder", line)
        self.assertIn("may be stuck", line)
        self.assertIn("workflow", line)
        self.assertIn("jobs you control", line)
        self.assertIn("TaskOutput", line)
        self.assertIn("TaskStop", line)
        self.assertIn("return to T-1234", line)

    def test_a_mixed_wait_keeps_the_manual_job_inspection_and_its_own_limit(self):
        since = {"worker": self.now - 250, "manual": self.now - h.LONG_JOB_S}
        kinds = {"worker": "builder"}
        line = h.wait_wake(since, self.now, None, self.now, kinds=kinds)
        self.assertIn("manual", line)
        self.assertIn("stop it (TaskStop)", line)
        self.assertNotIn("workflow", line)
        both = h.wait_wake(since, self.now, None, self.now, kinds=kinds, typ={"worker": 100})
        for word in ("manual", "worker", "typical 100 s", "workflow", "TaskOutput", "TaskStop"):
            self.assertIn(word, both)

    def builder_wait(self, age=3540):
        began = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.now - 3540))
        b = mock.Mock(id="T-0420", status="active", meta={"builder": began, "lane": self.repo + "/agent-worker"})
        starts = {"worker": self.now - age} if age else {}
        return h._wait_record(self.p, {"worker": self.now - 3540}, self.now, {"worker": "builder"}, [], [b], starts=starts)

    def test_builder_wake_reports_one_matching_cpu_slot_wait_only_at_the_deadline(self):
        record = self.builder_wait()
        result = dict(cmd="private-command", exit=0, s=900, wait_s=600)
        c.log_event(self.p, "check_run", task="T-0420", session=self.sid,
                    data={"results": [result, result]})  # parallel results must not be summed
        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())), \
                mock.patch.object(c, "gate_history", wraps=c.gate_history) as read:
            code, line, elapsed = self.run_timer(None, record=record)
            self.assertEqual((code, elapsed), (2, 60))
            self.assertIn("T-0420", line)
            self.assertIn("600 s waiting for a CPU slot", line)
            self.assertIn("40 min including", line)  # 30 min plus one 10 min check wait
            self.assertNotIn("50 min", line)
            self.assertNotIn("private-command", line + json.dumps(record))
            self.assertIn("TaskOutput", line)
            self.assertEqual(self.run_timer(None, record=record)[0], 0)
            read.assert_called_once()

    def test_each_builder_gets_only_its_own_slot_wait_and_history_is_never_inflated(self):
        record = self.builder_wait()
        record["since"]["worker"] = record["builder_starts"]["worker"] = self.now - 3600
        record["since"]["other"] = record["builder_starts"]["other"] = self.now - 3601
        record["kinds"]["other"] = "builder"
        record["lanes"]["T-0421"] = self.repo + "/agent-other"
        record["typ"]["other"] = 1500  # observed wall time may already include wait
        for task, wait in (("T-0420", 615), ("T-0421", 300)):
            c.log_event(self.p, "check_run", task=task, session=self.sid,
                        data={"results": [dict(cmd="check", exit=0, s=900, wait_s=wait)]})
        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())), \
                mock.patch.object(c, "gate_history", wraps=c.gate_history) as read:
            code, line, elapsed = self.run_timer(None, record=record)
        self.assertEqual((code, elapsed), (2, 0))
        read.assert_called_once_with(self.p, limit=64, cap=256 << 10)
        other, worker = line.split("worker still running")
        self.assertIn("typical 1500 s", other)
        self.assertIn("300 s waiting for a CPU slot", other)
        self.assertNotIn("including", other)
        self.assertIn("40 min 15 s including", worker)
        self.assertIn("T-0420", worker)
        self.assertIn("615 s waiting for a CPU slot", worker)

    def test_multiple_tasks_naming_one_builder_cannot_attribute_a_cpu_wait(self):
        record = self.builder_wait()
        record["lanes"]["T-0421"] = record["lanes"]["T-0420"]
        c.log_event(self.p, "check_run", task="T-0420", session=self.sid,
                    data={"results": [dict(exit=0, s=900, wait_s=600)]})
        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())):
            code, line, elapsed = self.run_timer(None, record=record)
        self.assertEqual((code, elapsed), (2, 60))
        self.assertIn("typical 30 min for a builder", line)
        self.assertNotIn("CPU slot", line)

    def test_a_resume_after_arming_keeps_the_deadline_but_discards_the_earlier_wait(self):
        record = self.builder_wait()
        c.log_event(self.p, "check_run", task="T-0420", session=self.sid,
                    data={"results": [dict(exit=0, s=900, wait_s=600)]})
        resumed = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.now + 30))

        def running(sid, every, stopped):
            if self.now > record["at"]:
                every["worker"] = resumed

        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())), \
                mock.patch.object(h, "_running", running):
            code, line, elapsed = self.run_timer(None, record=record)
        self.assertEqual((code, elapsed), (2, 60))
        self.assertIn("TaskOutput", line)
        self.assertNotIn("CPU slot", line)

    def test_wait_before_a_builder_resume_is_never_charged_to_the_new_run(self):
        record = self.builder_wait(age=30)
        c.log_event(self.p, "check_run", task="T-0420", session=self.sid,
                    data={"results": [dict(cmd="check", exit=0, s=900, wait_s=600)]})
        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())):
            code, line, elapsed = self.run_timer(None, record=record)
        self.assertEqual((code, elapsed), (2, 60))
        self.assertNotIn("CPU slot", line)

    def test_an_unobserved_builder_keeps_the_inspection_without_reading_history(self):
        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())), \
                mock.patch.object(c, "gate_history", return_value=[]) as read:
            code, line, elapsed = self.run_timer(None, record=self.builder_wait(age=None))
        self.assertEqual((code, elapsed), (2, 60))
        self.assertIn("TaskOutput", line)
        read.assert_not_called()

    def test_an_unreadable_receipt_does_not_swallow_a_claimed_builder_wake(self):
        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())), \
                mock.patch.object(c, "gate_history", side_effect=OSError("unreadable")):
            code, line, elapsed = self.run_timer(None, record=self.builder_wait())
        self.assertEqual((code, elapsed), (2, 60))
        self.assertIn("TaskOutput", line)
        self.assertNotIn("CPU slot", line)

    def test_load_other_gates_or_invalid_measurements_cannot_explain_a_builder_wait(self):
        record = self.builder_wait()
        result = dict(cmd="other", exit=0, s=900, wait_s=600)
        for tid, sid, age, row in (("T-0420", "other", 0, result), ("T-0050", self.sid, 0, result),
                                   ("T-0420", self.sid, 3600, result), ("T-0420", self.sid, -120, result),
                                   ("T-0420", self.sid, 0, dict(result, wait_s=True)),
                                   ("T-0420", self.sid, 0, dict(result, wait_s=901)),
                                   ("T-0420", self.sid, 0, dict(result, wait_s="600"))):
            c.log_event(self.p, "check_run", task=tid, session=sid,
                        ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.now - age)),
                        data={"load": 90, "results": [row]})
        with mock.patch.object(h, "_builder_watch", return_value=([], [], set())), \
                mock.patch.dict(os.environ, FOREMAN_HOST="load=80,cpus=16"):
            code, line, elapsed = self.run_timer(None, record=record)
        self.assertEqual((code, elapsed), (2, 60))
        self.assertNotIn("CPU slot", line)
        self.assertIn("may be stuck", line)

    def test_turn_or_new_stop_cancels_the_measured_wake(self):
        for why in ("turn", "stop"):
            code, line, elapsed = self.run_timer(20, cancel=why)
            self.assertEqual((code, line), (0, ""))
            self.assertAlmostEqual(elapsed, 70, delta=1)
