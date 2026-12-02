"""fm task auto: evidence, then one finish that carries the commit, stopping on the first refused call (T-7934)."""
import os
import sys
import tempfile
import unittest

from helpers import ForemanTestCase

from sampo import auto_evidence
from sampo import core as c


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
