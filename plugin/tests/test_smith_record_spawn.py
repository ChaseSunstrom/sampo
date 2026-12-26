"""T-12358: a run record that can't be written does not stop the run; the worker's pid is still kept (smith's spawn hook)."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/bus.py
from types import SimpleNamespace
from unittest import TestCase, mock

import helpers  # noqa: F401  (puts plugin/lib on the import path)
from sampo import bus, smith


class RecordSpawn(TestCase):
    def fresh_run(self):
        run = object.__new__(smith.Run)
        run.slug, run.tid, run.log_rows = "proj", "T-1234", []
        run.log = lambda **rec: run.log_rows.append(rec)
        return run

    def test_a_failed_record_write_keeps_the_worker_and_the_run_going(self):
        run = self.fresh_run()
        with mock.patch.object(bus, "record_run", side_effect=OSError("disk full")):
            run._record_spawn(SimpleNamespace(pid=4321))  # must not raise: the worker is already running
        self.assertEqual(run.wpid, 4321)
        self.assertEqual([r["kind"] for r in run.log_rows], ["run_record"])

    def test_a_written_record_gets_the_worker_pid_and_logs_nothing(self):
        run = self.fresh_run()
        with mock.patch.object(bus, "record_run") as record:
            run._record_spawn(SimpleNamespace(pid=4321))
        record.assert_called_once_with("proj", "T-1234", 4321)
        self.assertEqual(run.log_rows, [])


class RunOutcome(TestCase):
    """A failed command can be useful evidence. The action log must still report the failure."""

    def outcome(self, code, expected, *, refused=False, guided=False):
        run = object.__new__(smith.Run)
        run.only_done = run.read_only = False
        run.small, run.own_endpoint = guided, False
        run.world, run.step_edited = None, True
        run.green, run.verifies = set(), lambda: [{"verify": "check"}]
        run.target, run.tree = lambda *_: None, lambda: "unchanged"
        run.redact, run.repeat = lambda text: text, lambda *_: ("key", True)
        run.judge_run, run.record = lambda *_: "same", mock.Mock()
        run.emit, run.log = mock.Mock(), mock.Mock()

        def command(cmd):
            if refused:
                return "refused by the guard"
            run.code, run.ran = code, "command output"
            return ("timed out after 10 s" if code is None else f"exit {code}") + "\n" + run.ran

        run.run_cmd = command
        result, finished = run.do("run", {"cmd": "check"})
        event, message = run.emit.call_args.args
        self.assertEqual((event, run.emit.call_args.kwargs["result"]), ("action", expected))
        run.log.assert_called_once_with(kind="action", action="run", result=expected)
        self.assertIn("check: " + expected, message)
        self.assertNotIn("command output", message)
        self.assertEqual(run.emit.call_args.kwargs["detail"], result)
        self.assertEqual((finished, run.green), (code == 0, {"check"} if code == 0 else set()))
        return message

    def test_a_failed_check_is_an_error_in_the_console_event_and_journal(self):
        for code in (1, 126, -9):
            with self.subTest(code=code):
                self.assertIn(f"exit {code}", self.outcome(code, "error"))

    def test_a_timeout_is_an_error_in_a_guided_run_too(self):
        self.assertIn("timed out", self.outcome(None, "error", guided=True))

    def test_a_refusal_stays_distinct_and_a_pass_can_finish_the_step(self):
        self.outcome(None, "refused", refused=True)
        self.outcome(0, "ok", guided=True)
