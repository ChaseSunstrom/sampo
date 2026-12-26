"""T-0985: a run that never reached the check (its command, file or test module didn't exist) doesn't lock the
criterion, so a wrong verify path is fixed with fm task ac edit instead of dropping and recreating the task (both
recorded demo sessions did that). A check that ran and failed stays locked (T-0342)."""
from helpers import ForemanTestCase


class NeverRanUnlocks(ForemanTestCase):
    def task(self, verify, step="s"):  # T-7342: a verify reading a file no step writes is refused, so a step names it
        self.fm("init")
        self.fm("task", "new", "x", "--type", "FIX", "--tier", "S", "--ac", f"works :: {verify}", "--step", step,
                "--focus")

    def edit(self):
        return self.fm("task", "ac", "T-0001", "edit", "1", "--verify", "true", check=False)

    def test_a_missing_test_module_or_file_or_command_does_not_lock(self):
        for verify in ("python3 -m unittest test_nowhere_x", "python3 tests/missing_test_x.py", "nosuchtool_x --check"):
            with self.subTest(verify=verify):
                self.setUp()
                self.task(verify, step="write tests/missing_test_x.py and test_nowhere_x.py")
                self.fm("task", "evidence", "T-0001", "--ac", "1", "--run", verify, check=False)
                r = self.edit()
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_a_check_that_ran_and_failed_stays_locked(self):
        self.task("python3 -c 'assert 1 == 2'")
        self.fm("task", "evidence", "T-0001", "--ac", "1", "--run", "python3 -c 'assert 1 == 2'", check=False)
        r = self.edit()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("already has evidence", r.stderr)

    def test_a_long_failure_frame_does_not_rescan_each_suffix_as_a_filename(self):
        import time
        from sampo import core as c
        # A snapshot assertion includes large unbroken encoded frames. CPU time excludes waiting for slots.
        out = 'Received: "' + 'A' * 32768 + '"\nbash: line 1: ./check.sh: No such file or directory'
        start = time.process_time()
        self.assertEqual(c.never_ran("./check.sh", 1, out), "no ./check.sh")
        self.assertLess(time.process_time() - start, 1.0)
        for prefix in ("", "tool:", "err ", "x\n", '"', "'"):
            self.assertEqual(c.never_ran("check.sh", 1, prefix + "check.sh: No such file or directory"), "no check.sh")
        self.assertIsNone(c.never_ran("check.sh", 1, "othercheck.sh: No such file or directory"))

    def test_a_run_that_found_no_tests_does_not_lock(self):
        # T-1128: a mistyped module name in run.py, unittest or pytest ran nothing and failed, and locked the criterion
        from sampo import core as c
        for out in ("Ran 0 tests in 0.2s (0 classes)\n\nNO TESTS RAN", "\nRan 0 tests in 0.000s\n\nNO TESTS RAN\n",
                    "======== no tests ran in 0.01s ========"):
            self.assertEqual(c.never_ran("python3 run.py test_x", 5, out), "no tests ran")
        self.assertIsNone(c.never_ran("python3 run.py test_x", 0, "Ran 0 tests\nNO TESTS RAN"), "a pass is a pass")
        self.assertIsNone(c.never_ran("make check", 1, "Ran 0 tests\nNO TESTS RAN\n" + "x\n" * 50 + "FAILED (failures=2)"),
                          "a later suite that ran and failed still locks")
        self.task("python3 plugin/tests/run.py test_nowhere_x", step="write plugin/tests/run.py")
        self.fm("task", "evidence", "T-0001", "--ac", "1", "--run", "python3 -m unittest -k zz_no_match_x", check=False)
        r = self.edit()
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_a_failing_test_in_a_class_named_FailedTest_is_not_an_import_error(self):
        # T-12238: never_ran dropped every FAIL line that quoted _FailedTest, so a failing test in a class named _FailedTest
        # counted as no test run and the import excuse took it. Only unittest's loader shape is an import failure
        # (cli's shape guard: the same loader pattern); a test named that way still ran and still locks.
        from unittest import mock
        from sampo import core as c
        out = ("ImportError while importing test module 'test_hooks'\n"
               "ModuleNotFoundError: No module named 'test_hooks_dep'\n"
               "FAIL: test_a (test_hooks._FailedTest.test_a)\nFAILED (failures=1)\n")
        with mock.patch.object(c, "_in_repo", return_value=True):
            self.assertIsNone(c.never_ran("python3 run.py test_hooks", 1, out), "a test that ran and failed locks")
            loader = out.replace("FAIL: test_a (test_hooks._FailedTest.test_a)",
                                 "ERROR: test_hooks (unittest.loader._FailedTest.test_hooks)")
            self.assertEqual(c.never_ran("python3 run.py test_hooks", 1, loader),
                             "the test module test_hooks couldn't import", "a loader failure is the environment's")

    def test_a_missing_package_script_does_not_lock(self):
        # T-1133: T-1045's `npm test` named a script the package doesn't have, and its criterion locked red
        from sampo import core as c
        for out in ('npm error Missing script: "test"\nnpm error\nnpm error To see a list of scripts, run:\nnpm error   npm run',
                    'npm ERR! Missing script: "test"', 'error Command "test" not found.',
                    ' ERR_PNPM_NO_SCRIPT  Missing script: test'):
            self.assertEqual(c.never_ran("cd web && npm test", 1, out), "no such script")
        self.assertIsNone(c.never_ran("npm test", 1, "FAIL src/a.test.ts\nTests: 1 failed"), "a real failure locks")
