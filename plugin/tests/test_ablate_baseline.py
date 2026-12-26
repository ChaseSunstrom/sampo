"""T-14309: distinguish failed, unavailable and interrupted scratch checks under T-14532's shared deadline."""
from types import SimpleNamespace
from unittest import mock

import test_hunks as hunks

# f changed alone: one hunk, so the proof is 1/1 or nothing
F_ONLY = "def f():\n    return 2\n\n\nX = 0\n\n\ndef g():\n    return 1\n"


class AblateBaseline(hunks._Case):
    def setUp(self):
        super().setUp()
        self.fm("task", "set", self.tid, "--section", "Regression test", "--text", "none: scratch repo")

    def finish(self, env):
        self.fm("check", "affected", "python3 {tests}")
        return self.fm("task", "finish", self.tid, "--audit", "self", "--docs", "none: test", "--lesson", "x",
                       "--ablate", "--run", "true", check=False, env=dict(env, PYTHONDONTWRITEBYTECODE="1"))

    def test_a_slow_unchanged_tree_does_not_use_up_the_hunks_budget(self):
        # T-14532 reserves half the remaining time for mutations. A three-second control cannot
        # fit a one-second proof budget. This optional S-tier audit must leave that hunk unproved.
        self.write("calc.py", F_ONLY)
        self.write("test_calc.py", "import calc, time\nif calc.f() == 2:\n    time.sleep(3)\nassert calc.f() == 2\n")
        p = self.finish({"FM_ABLATE_BUDGET": "1"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("didn't finish", p.stdout)
        self.assertIn("no hunk proved", p.stdout)
        self.assertNotIn("fails on the unchanged tree", p.stdout)
        self.assertNotIn("1/1 hunks proven", p.stdout)

    def test_a_long_explicit_finish_timeout_leaves_room_for_control_and_reversal(self):
        import os
        import time
        from sampo import cli, core as c

        self.write("calc.py", F_ONLY)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        for requested, sized, override, control in (
                (900, False, None, 900), (600, True, None, 300), (15, False, None, 15),
                (900, False, "90", 45), (86400, False, None, 43200)):
            args = SimpleNamespace(json=True, timeout=requested, timeout_sized=sized, ablate=True)
            clock = mock.Mock(wraps=time)
            clock.time.return_value = 1000

            def check(root, cmd, limit, **kw):
                if clock.time.return_value == 1000:
                    clock.time.return_value += control
                    return 0, "OK"
                return 1, "FAIL"

            with (self.subTest(requested=requested, override=override), mock.patch.dict(os.environ),
                  mock.patch.object(cli, "time", clock), mock.patch.object(cli, "affected", return_value=(hunks.CHECK, [], [])),
                  mock.patch.object(c, "run_command", side_effect=check) as run):
                os.environ.pop("FM_ABLATE_BUDGET", None)
                if override:
                    os.environ["FM_ABLATE_BUDGET"] = override
                cli._ablate(p, b, args)
                self.assertEqual([call.args[2] for call in run.call_args_list], [control, control], args.ablation)
                self.assertEqual(args.ablation.get("proven"), 1, args.ablation)

    def test_a_completed_control_and_a_failed_reversal_prove_one_hunk(self):
        self.write("calc.py", F_ONLY)
        self.write("test_calc.py", "import calc\nassert calc.f() == 2\n")
        p = self.finish({"FM_ABLATE_BUDGET": "60"})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("1/1 hunks proven", p.stdout)

    def test_unavailable_and_interrupted_controls_cannot_start_mutations(self):
        from sampo import cli, core as c
        self.write("calc.py", F_ONLY)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        snapshot = cli._proof_snapshot(p, b)
        for code, output, reason in (
                (127, "python3: command not found", "baseline unavailable"),
                (2, "python3: can't open file 'test_calc.py'", "no test_calc.py"),
                (1, "run.py: no test matches test_calc.Wrong", "runner rejected a test selector"),
                (5, "no tests ran in 0.01s", "no tests ran"),
                (143, "run.py: ended from outside (SIGTERM)", "didn't finish"),
                (0, "INCOMPLETE (stopped at its deadline)", "didn't finish")):
            args = SimpleNamespace(quiet=True, run="python3 test_calc.py", timeout=30, max=10)
            with self.subTest(code=code), mock.patch.object(c, "run_command", return_value=(code, output)) as run:
                with self.assertRaises(cli.UsageError) as error:
                    cli.task_prove_hunks(p, b, args, snapshot=snapshot)
                run.assert_called_once()
                self.assertIn(reason, str(error.exception))
                self.assertIn("no hunk proved", str(error.exception))
                self.assertNotIn("fails on the unchanged tree", str(error.exception))
                self.assertFalse(hasattr(args, "hunks_result"))

    def test_masked_interrupt_is_a_skipped_reversal_and_nested_output_is_harmless(self):
        from sampo import cli, core as c
        self.write("calc.py", F_ONLY)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        args = SimpleNamespace(quiet=True, run=hunks.CHECK, timeout=30, max=10)
        interrupted = "INCOMPLETE (ended from outside)"
        calls = [(0, "[test output] " + interrupted + "\nOK"), (0, interrupted)]
        with mock.patch.object(c, "run_command", side_effect=calls) as run:
            self.assertEqual(cli.task_prove_hunks(p, b, args, snapshot=cli._proof_snapshot(p, b)), 1)
            self.assertEqual(run.call_count, 2)
        self.assertEqual(args.hunks_result["proven"], 0)
        self.assertEqual(args.hunks_result["unproven"], [])
        self.assertIn("didn't finish", args.hunks_result["skipped"][0])

    def test_a_cut_baseline_is_not_a_red_check(self):
        from sampo import cli
        msg = cli._unchanged_red(124, "run.py: stopped at its deadline\n", 600)
        self.assertIn("didn't finish", msg)
        self.assertNotIn("fails on the unchanged tree", msg)

    def test_a_kill_at_the_limit_is_a_cut_even_with_failure_lines(self):
        from sampo import cli
        out = "  failed class: test_calc.Calc\n"  # a killed run can print the classes that failed before the kill
        msg = cli._unchanged_red(124, out, 600)
        self.assertIn("didn't finish", msg)

    def test_classes_the_deadline_stopped_are_not_run_not_red(self):
        from sampo import cli
        out = "not run (deadline): 1\n  not run class: test_lanes.PmJudgeTimeout\nINCOMPLETE (stopped at its deadline)\n"
        msg = cli._unchanged_red(124, out, 600)  # run.py ends a stopped run with no failed class at 124 (T-2944)
        self.assertIn("didn't finish", msg)
        self.assertNotIn("fails on the unchanged tree", msg)

    def test_a_class_killed_at_its_cap_is_a_cut_not_a_failure(self):
        from sampo import cli
        out = ("run.py: test_calc.Slow still running after 480s: killed (T-1808)\n"
               "  failed class: test_calc.Slow\nFAILED (1 classes: test_calc.Slow)\n")
        msg = cli._unchanged_red(1, out, 600)
        self.assertIn("didn't finish", msg)
        self.assertNotIn("fails on the unchanged tree", msg)

    def test_a_real_failure_beside_a_killed_class_is_still_red(self):
        from sampo import cli
        out = ("run.py: test_calc.Slow still running after 480s: killed (T-1808)\n"
               "  failed class: test_calc.Calc\n  failed class: test_calc.Slow\nFAILED (2 classes: test_calc.Calc)\n")
        msg = cli._unchanged_red(1, out, 600)
        self.assertIn("fails on the unchanged tree", msg)
        self.assertIn("test_calc.Calc", msg)
        self.assertNotIn("test_calc.Slow", msg.split("failing:")[-1])

    def test_a_red_unchanged_tree_names_its_failing_class(self):
        from sampo import cli
        out = ("  failed class: test_calc.Calc\n  not run class: test_calc.Other\n"
               "FAILED (1 classes: test_calc.Calc)\n")
        msg = cli._unchanged_red(1, out, 600)
        self.assertIn("fails on the unchanged tree", msg)
        self.assertIn("test_calc.Calc", msg)
        self.assertNotIn("didn't finish", msg)
