"""fm task auto: evidence, then one finish that carries the commit, stopping on the first refused call (T-7934)."""
import argparse
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import auto_evidence
from sampo import core as c
from sampo import handclose


class SweepClosers(unittest.TestCase):
    """T-11609: the foreground step of sampo do sweep-lanes."""
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.p = argparse.Namespace(dir=root, lane=None)
        self.args = argparse.Namespace(id="", dry=False)
        self.ids = ["T-1", "T-2", "T-3"]
        self.enterContext(mock.patch.object(handclose, "enabled", return_value=True))
        self.enterContext(mock.patch.object(handclose, "backlog", return_value=self.ids))
        self.enterContext(mock.patch.object(handclose, "_width", return_value=2))
        self.enterContext(mock.patch.object(c, "launch_paused", return_value=False))
        self.enterContext(mock.patch("sampo.cli.out", side_effect=lambda _, data, text: (dict(data["results"]), text)))

    def sweep(self):
        return handclose.cmd(self.p, self.args, self.p.dir)

    def test_held_first_closer_neither_hides_a_free_slot_nor_extends_a_peers_budget(self):
        starts, stops = {}, {}
        clock = mock.Mock()
        now = [0.0]
        clock.monotonic.side_effect = lambda: now[0]

        def advance(seconds):
            self.assertGreater(seconds, 0)
            now[0] += seconds
            self.assertLessEqual(now[0], 10, "a hung process must time out")

        def spawn(argv, **kwargs):
            self.assertTrue(kwargs.get("start_new_session"))
            tid = argv[-1]
            starts[tid] = now[0]

            def wait(timeout=None):
                self.assertIsNotNone(timeout, "all waits must be bounded, including the final reap")
                if tid == "T-2":
                    handclose._write_result(self.p, tid, {"tid": tid, "closed": True})
                    return 0
                if tid in stops:
                    return -9
                if timeout:
                    advance(timeout)
                raise subprocess.TimeoutExpired(argv, timeout)
            return mock.Mock(tid=tid, wait=wait)

        clock.sleep.side_effect = advance
        with mock.patch.object(handclose, "VERB_WAIT", 10), mock.patch.object(handclose, "time", clock), \
                mock.patch("subprocess.Popen", side_effect=spawn), \
                mock.patch.object(handclose, "_kill_session", side_effect=lambda proc: stops.update({proc.tid: now[0]})):
            results, text = self.sweep()
        self.assertEqual(list(results), self.ids)
        self.assertTrue(results["T-2"]["closed"])
        self.assertEqual(starts["T-3"], 0.0)
        self.assertEqual(stops, {"T-1": 10, "T-3": 10})
        for tid in stops:
            self.assertFalse(results[tid]["closed"])
            self.assertIn("timed out", results[tid]["why"])
        self.assertIn("timed out", text.splitlines()[-1], "sampo do only prints the last line")

    def test_a_sweep_cannot_report_an_old_success_when_it_cannot_clear_the_receipt(self):
        self.ids[:] = ["T-1"]
        handclose._write_result(self.p, "T-1", {"tid": "T-1", "closed": True})
        with mock.patch.object(handclose.os, "unlink", side_effect=PermissionError), mock.patch("subprocess.Popen") as start:
            start.return_value.wait.return_value = 0
            results, text = self.sweep()
        self.assertFalse(results["T-1"]["closed"])
        self.assertIn("previous result", text)
        start.assert_not_called()

    def test_the_land_cannot_reuse_an_old_close_or_say_it_started_a_blocked_closer(self):
        handclose._write_result(self.p, "T-1", {"tid": "T-1", "closed": True})
        for sync in ("1", ""):
            got = {"hand": [("T-1", "no audit recorded: review it")]}
            with self.subTest(sync=sync), mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": sync}), \
                    mock.patch.object(handclose.os, "unlink", side_effect=PermissionError), \
                    mock.patch("subprocess.Popen") as start:
                start.return_value.returncode = 0
                line = handclose.after_land(self.p, self.p.dir, got)
                self.assertFalse(got.get("closed"))
                self.assertEqual(len(got["hand"]), 1)
                self.assertIn("previous result", got["hand"][0][1])
                self.assertNotIn("is closing 1", line)
                start.assert_not_called()

    def test_a_real_slow_closer_is_reaped_and_does_not_report_success(self):
        self.ids[:] = ["T-1"]
        child, spawn = [], subprocess.Popen

        def start(*args, **kwargs):
            child.append(spawn(*args, **kwargs))
            return child[-1]

        with mock.patch.object(handclose, "_argv", return_value=[sys.executable, "-c", "import time; time.sleep(5)"]), \
                mock.patch.object(handclose, "VERB_WAIT", 0.1), mock.patch("subprocess.Popen", side_effect=start):
            results, _ = self.sweep()
        self.assertFalse(results["T-1"]["closed"])
        self.assertIn("timed out", results["T-1"]["why"])
        self.assertEqual(child[0].returncode, -handclose.signal.SIGKILL)

    def test_an_interrupt_stops_and_reaps_all_started_closers(self):
        one, two = mock.Mock(), mock.Mock()
        one.wait.side_effect = [KeyboardInterrupt(), -9]
        two.wait.return_value = -9
        with mock.patch("subprocess.Popen", side_effect=[one, two]) as start, \
                mock.patch.object(handclose, "_kill_session") as stop, self.assertRaises(KeyboardInterrupt):
            self.sweep()
        self.assertEqual(start.call_count, 2)
        stop.assert_has_calls([mock.call(one), mock.call(two)], any_order=True)
        self.assertEqual(one.wait.call_count, 2)
        self.assertEqual(two.wait.call_count, 1)
        for proc in (one, two):
            self.assertGreater(proc.wait.call_args.kwargs["timeout"], 0)

    def test_a_failed_reap_stops_new_work_instead_of_overbooking_the_slot(self):
        self.ids[:] = ["T-1", "T-2"]
        proc = mock.Mock()
        proc.wait.side_effect = subprocess.TimeoutExpired("closer", 1)
        with mock.patch.object(handclose, "_width", return_value=1), mock.patch.object(handclose, "VERB_WAIT", 0), \
                mock.patch("subprocess.Popen", return_value=proc) as start, mock.patch.object(handclose, "_kill_session"):
            results, text = self.sweep()
        self.assertEqual(start.call_count, 1)
        self.assertFalse(results["T-1"]["closed"])
        self.assertIn("reap", text)
        self.assertIn("1 hand close", text)


class RoutineCalls(unittest.TestCase):
    def test_the_commit_rides_on_the_close_in_one_finish(self):
        # T-7934 review (edge): a second finish found the lane's auto "T-x: close" commit already made and failed
        calls = auto_evidence.routine_calls("T-1", 2, "python3 -m unittest", audit="self: ok", commit="T-1: msg")
        self.assertEqual(calls, [
            ["task", "evidence", "T-1", "--step=2", "--run=python3 -m unittest"],
            ["task", "finish", "T-1", "--audit=self: ok", "--commit=T-1: msg"],
        ])

    def test_two_calls_without_a_commit_and_docs_on_the_close(self):
        calls = auto_evidence.routine_calls("T-1", 1, "true", audit="a", docs="none: why")
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1], ["task", "finish", "T-1", "--audit=a", "--docs=none: why"])

    def test_the_run_string_stays_one_argument(self):
        calls = auto_evidence.routine_calls("T-1", 1, "echo a && echo b")
        self.assertEqual(calls[0][-1], "--run=echo a && echo b")

    def test_a_value_that_starts_with_a_dash_is_not_a_flag(self):
        # T-7934 review (edge): a separate "-m" would be read as a flag after the first finish has closed the task
        calls = auto_evidence.routine_calls("T-1", 1, "pytest", audit="self: ok", commit="-m odd msg")
        self.assertEqual(calls[1], ["task", "finish", "T-1", "--audit=self: ok", "--commit=-m odd msg"])


class BackgroundAndWith(unittest.TestCase):  # T-9633: parity with typed evidence --background and finish --with
    def test_background_starts_the_check_then_waits_for_it_before_the_finish(self):
        calls = auto_evidence.routine_calls("T-1", 1, "pytest", audit="a", commit="m", background=True)
        self.assertEqual(calls, [
            ["task", "evidence", "T-1", "--step=1", "--run=pytest", "--background"],
            ["task", "wait", "T-1"],
            ["task", "finish", "T-1", "--audit=a", "--commit=m"],
        ])

    def test_with_files_ride_on_the_finish_after_the_commit(self):
        calls = auto_evidence.routine_calls("T-1", 1, "true", commit="T-1: msg", with_files=("a.md", "b.py"))
        self.assertEqual(calls[1], ["task", "finish", "T-1", "--commit=T-1: msg", "--with=a.md", "--with=b.py"])

    def test_without_background_the_check_runs_in_the_foreground_as_before(self):
        self.assertEqual(auto_evidence.routine_calls("T-1", 1, "true")[0], ["task", "evidence", "T-1", "--step=1", "--run=true"])

    def fake(self, codes, receipt='{"launch": "42"}'):
        seen = []

        def runner(argv, **kw):
            seen.append(argv)
            return type("R", (), {"returncode": codes[len(seen) - 1], "stdout": receipt})()
        return runner, seen

    def test_the_wait_is_repeated_while_the_check_still_runs(self):
        # task wait exits 124 while the backgrounded check runs: the routine waits again, then closes on its pass
        runner, seen = self.fake([0, 124, 124, 0, 0])
        code, ran = auto_evidence.run_routine("T-1", 1, "true", audit="a", background=True, runner=runner)
        self.assertEqual(code, 0)
        self.assertEqual([a[2] for a in seen], ["evidence", "wait", "wait", "wait", "finish"])  # a[0:2] is sampo task

        for wait in seen[1:-1]:
            self.assertIn("--bg-launch=42", wait, "a different check cannot authorize this close")

    def test_a_missing_or_invalid_receipt_never_reaches_wait_or_finish(self):
        for receipt in ("", "null", "{}", '{"launch": "../bad"}'):
            runner, seen = self.fake([0], receipt)
            code, _ = auto_evidence.run_routine("T-1", 1, "true", background=True, runner=runner)
            self.assertNotEqual(code, 0)
            self.assertEqual(len(seen), 1)

    def test_after_three_pending_waits_the_check_is_left_running_without_a_finish(self):
        runner, seen = self.fake([0, 124, 124, 124])
        code, _ = auto_evidence.run_routine("T-1", 1, "true", background=True, runner=runner)
        self.assertEqual(code, 124)
        self.assertEqual([a[2] for a in seen], ["evidence", "wait", "wait", "wait"])

    def test_a_failed_background_check_stops_before_the_finish(self):
        runner, seen = self.fake([0, 1])
        code, _ = auto_evidence.run_routine("T-1", 1, "false", audit="a", background=True, runner=runner)
        self.assertEqual(code, 1)
        self.assertEqual(len(seen), 2, "no finish after a red check")

    def test_with_without_a_commit_is_refused_before_any_call(self):
        runner, seen = self.fake([])
        code, _ = auto_evidence.run_routine("T-1", 1, "true", audit="a", with_files=("a.md",), runner=runner)
        self.assertEqual(code, 2)
        self.assertEqual(seen, [])

    def test_an_empty_with_is_refused_before_any_call(self):
        runner, seen = self.fake([])
        code, _ = auto_evidence.run_routine("T-1", 1, "true", commit="m", with_files=(" ",), runner=runner)
        self.assertEqual(code, 2)
        self.assertEqual(seen, [])


class SelfCommand(unittest.TestCase):
    def test_a_launcher_file_runs_under_this_python(self):
        argv0 = sys.argv
        try:
            sys.argv = [__file__]
            self.assertEqual(auto_evidence.self_command(), [sys.executable, os.path.realpath(__file__)])
        finally:
            sys.argv = argv0

    def test_no_launcher_file_falls_back_to_sampo_on_path(self):
        argv0 = sys.argv
        try:
            sys.argv = ["no-such-launcher-T-7934"]
            self.assertEqual(auto_evidence.self_command(), ["sampo"])
        finally:
            sys.argv = argv0

    def test_a_bare_sampo_typed_from_a_shell_ignores_a_file_named_sampo_in_the_cwd(self):
        # T-7934 review (edge): a cloned repo's regular file named sampo was taken as the launcher
        argv0, cwd = sys.argv, os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "sampo"), "w").close()
            try:
                os.chdir(d)
                sys.argv = ["sampo"]
                self.assertEqual(auto_evidence.self_command(), ["sampo"])
            finally:
                os.chdir(cwd)
                sys.argv = argv0


class RunRoutine(unittest.TestCase):
    def fake(self, codes):
        seen = []
        self.kwargs = []

        def runner(argv, **kw):
            seen.append(argv)
            self.kwargs.append(kw)
            return type("R", (), {"returncode": codes[len(seen) - 1]})()
        return runner, seen

    def test_every_child_names_the_parent_project(self):
        runner, seen = self.fake([0, 0])
        auto_evidence.run_routine("T-1", 1, "true", audit="a", commit="m", command=["sampo"], project="proj-b",
                                  runner=runner)
        self.assertEqual([a[:3] for a in seen], [["sampo", "-p", "proj-b"]] * 2)
        self.assertEqual(seen[0][3:5], ["task", "evidence"])

    def test_no_project_adds_no_flag(self):
        runner, seen = self.fake([0, 0])
        auto_evidence.run_routine("T-1", 1, "true", audit="a", command=["sampo"], runner=runner)
        self.assertEqual(seen[0][:2], ["sampo", "task"])

    def test_quiet_sends_child_output_to_stderr(self):
        # T-7934 review: with --json the parent prints one JSON document on stdout; children must not write there
        runner, seen = self.fake([0, 0])
        auto_evidence.run_routine("T-1", 1, "true", audit="a", runner=runner, quiet=True)
        self.assertTrue(all(kw.get("stdout") is auto_evidence.sys.stderr for kw in self.kwargs))

    def test_not_quiet_leaves_child_output_alone(self):
        runner, seen = self.fake([0, 0])
        auto_evidence.run_routine("T-1", 1, "true", audit="a", runner=runner)
        self.assertTrue(all("stdout" not in kw for kw in self.kwargs))

    def test_all_calls_run_and_exit_zero(self):
        runner, seen = self.fake([0, 0])
        code, ran = auto_evidence.run_routine("T-1", 1, "true", audit="a", commit="m", command=["sampo"], runner=runner)
        self.assertEqual(code, 0)
        self.assertEqual(len(seen), 2)
        self.assertEqual(seen[0][:2], ["sampo", "task"])

    def test_stops_on_the_first_refused_finish(self):
        runner, seen = self.fake([0, 1, 0])
        code, ran = auto_evidence.run_routine("T-1", 1, "true", audit="a", commit="m", runner=runner)
        self.assertEqual(code, 1)
        self.assertEqual(len(seen), 2, "nothing runs after the refused close")
        self.assertEqual(ran[-1][1], 1)

    def test_stops_on_a_failed_evidence_run(self):
        runner, seen = self.fake([1, 0, 0])
        code, _ = auto_evidence.run_routine("T-1", 1, "false", audit="a", runner=runner)
        self.assertEqual(code, 1)
        self.assertEqual(len(seen), 1)

    def test_an_empty_commit_is_refused_before_any_call(self):
        # T-7934 review (edge): an empty --commit (an unset shell variable) was dropped and the routine exited 0
        runner, seen = self.fake([0, 0, 0])
        code, ran = auto_evidence.run_routine("T-1", 1, "true", audit="a", commit="", runner=runner)
        self.assertNotEqual(code, 0)
        self.assertEqual(seen, [])
        self.assertEqual(ran, [])

    def test_an_empty_audit_or_docs_is_refused_before_any_call(self):
        for kw in ({"audit": ""}, {"audit": "a", "docs": "  "}):
            runner, seen = self.fake([0, 0])
            code, _ = auto_evidence.run_routine("T-1", 1, "true", runner=runner, **kw)
            self.assertNotEqual(code, 0, kw)
            self.assertEqual(seen, [], kw)


class AutoVerb(ForemanTestCase):
    """The verb run as a user runs it: the routine's calls start the same launcher the test runs (self_command)."""

    def setUp(self):
        super().setUp()
        self.fm("init")

    def new_task(self):
        return self.fm_json("task", "new", "Tidy one", "--type", "CLEAN", "--tier", "S",
                            "--step", "Fix it and check it")["id"]

    def test_a_passing_routine_closes_the_task(self):
        tid = self.new_task()
        p = self.fm("task", "auto", tid, "--step", "1", "--run", "true", "--audit", "self: checked", check=False)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(self.fm_json("task", "show", tid)["status"], "done")

    def test_a_background_check_must_pass_before_one_finish(self):
        tid = self.new_task()
        args = ["task", "auto", tid, "--step", "1", "--background", "--audit", "self: checked", "--run"]
        failed = self.fm(*args, "false", check=False)
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        self.assertNotEqual(self.fm_json("task", "show", tid)["status"], "done")
        passed = self.fm_json(*args, "true")
        self.assertEqual([call.split()[1] for call in passed["calls"]], ["evidence", "wait", "finish"])
        self.assertEqual(self.fm_json("task", "show", tid)["status"], "done")

    def test_waiting_by_receipt_never_consumes_a_sibling_result(self):
        tid = self.new_task()
        for check in ("false", "true"):
            receipt = self.fm_json("task", "evidence", tid, "--step", "1", "--run", check, "--background")
        self.fm("task", "wait", tid, "--bg-launch=" + receipt["launch"])
        sibling = self.fm("task", "wait", tid, check=False)
        self.assertEqual(sibling.returncode, 1, sibling.stdout + sibling.stderr)
        self.assertIn("false", sibling.stdout)

    def test_a_wait_consumed_elsewhere_cannot_authorize_an_auto_close(self):
        tid = self.new_task()
        receipt = self.fm_json("task", "evidence", tid, "--step", "1", "--run", "true", "--background")
        # A different waiter may collect the result first. Plain wait is idempotent, auto requires its receipt.
        self.fm("task", "wait", tid)
        retry = self.fm("task", "wait", tid, "--bg-launch=" + receipt["launch"], check=False)
        self.assertEqual(retry.returncode, 1, retry.stdout + retry.stderr)
        self.assertIn("receipt", retry.stdout + retry.stderr)

    def test_with_requires_commit_even_from_the_cli_before_running_any_check(self):
        tid = self.new_task()
        p = self.fm("task", "auto", tid, "--step", "1", "--with", "a.py", "--audit", "self: checked",
                    "--run", "touch should-not-run", check=False)
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        self.assertIn("--with needs --commit", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "should-not-run")))

    def test_a_refused_finish_stops_the_routine_before_the_commit_finish(self):  # T-7934: the acceptance criterion
        tid = self.new_task()
        p = self.fm("task", "auto", tid, "--step", "1", "--run", "true", "--commit", "T-x: msg", check=False)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("--audit missing", p.stderr)
        self.assertNotEqual(self.fm_json("task", "show", tid)["status"], "done")

    def test_a_failed_evidence_run_stops_the_routine(self):
        tid = self.new_task()
        p = self.fm("task", "auto", tid, "--step", "1", "--run", "false", "--audit", "self: checked", "--commit",
                    "T-x: msg", check=False)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotEqual(self.fm_json("task", "show", tid)["status"], "done")

    def test_an_empty_commit_from_the_cli_is_refused_before_the_close(self):
        # T-7934 review (maintainer): the CLI must pass --commit through; a dropped one would let this close pass
        tid = self.new_task()
        p = self.fm("task", "auto", tid, "--step", "1", "--run", "true", "--audit", "self: checked", "--commit", "",
                    check=False)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotEqual(self.fm_json("task", "show", tid)["status"], "done")

    def test_an_empty_docs_from_the_cli_is_refused_before_the_close(self):
        tid = self.new_task()
        p = self.fm("task", "auto", tid, "--step", "1", "--run", "true", "--audit", "self: checked", "--docs", "",
                    check=False)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertNotEqual(self.fm_json("task", "show", tid)["status"], "done")

    def test_a_builders_task_with_a_live_lane_is_not_closed_from_the_main_checkout(self):
        # T-7934 review (adversary): the refusal keyed on the caller's cwd, so a builder run from the main checkout closed it
        tid = self.new_task()
        b = c.find_brief(c.find_project(self.repo), tid)
        b.meta["builder"] = c.now()
        b.meta["lane"] = self.repo  # a live lane: the directory exists
        c.save_brief(c.find_project(self.repo), b)
        p = self.fm("task", "finish", tid, "--audit", "self: checked", check=False)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("builder", p.stderr)
        self.assertNotEqual(self.fm_json("task", "show", tid)["status"], "done")


if __name__ == "__main__":
    unittest.main()
