"""SWE grading fixtures and assertion mixins. Concrete tests keep their original test_bench_swe IDs."""
import json
from unittest import mock

from sampo import bench_swe, dockershim

ROWS = [{"instance_id": f"fake__calc-{i}", "repo": r, "base_commit": "HEAD", "version": "1.0",
         "problem_statement": "calc.add subtracts instead of adding",
         "test_patch": "diff --git a/test_calc.py b/test_calc.py\nnew file mode 100644\n--- /dev/null\n+++ b/test_calc.py\n"
                       "@@ -0,0 +1,9 @@\n+import unittest\n+import calc\n+\n+\n+class T(unittest.TestCase):\n"
                       "+    def test_add(self):\n+        self.assertEqual(calc.add(2, 3), 5)\n"
                       "+    def test_zero(self):\n+        self.assertEqual(calc.add(0, 0), 0)\n",
         "FAIL_TO_PASS": json.dumps(["test_add (test_calc.T)"]), "PASS_TO_PASS": json.dumps(["test_zero (test_calc.T)"])}
        for i, r in enumerate(["fake/calc", "fake/calc", "other/lib"])]


class _Box:
    """A container stand-in: exec and exec_quiet answer a command by the first key its text contains. cmds records
    exec's commands, quiet exec_quiet's."""

    def __init__(self, answers):
        self.answers, self.cmds, self.quiet = answers, [], []

    def _answer(self, cmd):
        return next((v for k, v in self.answers.items() if k in cmd), (0, ""))

    def exec(self, cmd, seconds=None, stdin=None):
        self.cmds.append(cmd)
        return self._answer(cmd)

    def exec_quiet(self, cmd, seconds=None):
        self.quiet.append(cmd)
        return self._answer(cmd)

    def reap(self):  # T-9070: the run's first box call; logged in quiet so the order against _unhide shows
        self.quiet.append("reap")


def reset_names(box):
    """(restored, removed): the files the reset's git checkout and rm commands named, from the commands the run sent."""
    restored, removed = set(), set()
    for c in box.cmds:
        if c.startswith("git --literal-pathspecs checkout -q basesha1 -- "):
            restored |= set(c[len("git --literal-pathspecs checkout -q basesha1 -- "):].split())
        elif c.startswith("rm -f -- "):
            removed |= set(c[len("rm -f -- "):].split())
    return restored, removed


class ResetToBase:
    """T-8312 review: the test files are reset to the base commit, not HEAD, so a test file the model committed itself
    is restored to the base's copy before the test patch goes in."""

    def test_the_reset_checks_out_the_base_commit_not_head(self):
        box = _Box({"git ls-tree": (0, "test_calc.py\0")})
        bench_swe._run_tests(box, dict(ROWS[0], base_commit="basesha1"), lambda inst, files: "TESTCMD")
        reset = box.cmds[0]
        self.assertIn("git --literal-pathspecs checkout -q basesha1 -- test_calc.py", reset, reset)
        self.assertNotIn("HEAD", reset, reset)

    def test_a_file_the_base_tree_lacks_is_removed_not_checked_out(self):
        # a checkout of a path the base has no copy of fails the whole command, so the file is removed instead
        box = _Box({})
        bench_swe._run_tests(box, dict(ROWS[0], base_commit="basesha1"), lambda inst, files: "TESTCMD")
        self.assertEqual(reset_names(box), (set(), {"test_calc.py"}), box.cmds)

    def test_a_name_that_starts_with_a_dash_is_removed_as_a_file_not_read_as_an_option(self):
        # pilot review (edge): shlex.quote leaves -x_test.py bare, so rm without -- reads it as options and the reset fails
        box = _Box({})
        with mock.patch.object(bench_swe, "patch_files", return_value=["-x_test.py"]):
            bench_swe._run_tests(box, dict(ROWS[0], base_commit="basesha1"), lambda inst, files: "TESTCMD")
        self.assertIn("rm -f -- -x_test.py", box.cmds[0], box.cmds[0])

    def test_long_names_are_chunked_so_each_command_stays_under_the_argument_limit(self):
        # review (edge): one shell line over ~480 long paths exceeds Linux's 128 KiB argument limit (E2BIG)
        files = [f"pkg/{'x' * 290}_{i:04d}.py" for i in range(300)]
        box = _Box({"git ls-tree": (0, "\0".join(files) + "\0")})
        with mock.patch.object(bench_swe, "patch_files", return_value=files):
            bench_swe._run_tests(box, dict(ROWS[0], base_commit="basesha1"), lambda inst, files: "TESTCMD")
        resets = [c for c in box.cmds if c.startswith("git --literal-pathspecs checkout")]
        self.assertGreater(len(resets), 1)
        self.assertTrue(all(len(c.encode()) < 128 * 1024 for c in resets), [len(c) for c in resets])
        self.assertEqual(reset_names(box)[0], set(files))

    def test_a_reset_of_hundreds_of_files_is_a_few_git_commands_not_one_per_file(self):
        # review (operator): a django base tree has thousands of test files; two forks per file made every run slow
        files = [f"pkg/a_fairly_long_test_module_name_{i:04d}.py" for i in range(600)]
        box = _Box({"git ls-tree": (0, "\0".join(files) + "\0")})
        with mock.patch.object(bench_swe, "patch_files", return_value=files):
            bench_swe._run_tests(box, dict(ROWS[0], base_commit="basesha1"), lambda inst, files: "TESTCMD")
        resets = [c for c in box.cmds if c.startswith("git --literal-pathspecs checkout")]
        self.assertGreater(len(resets), 1)
        self.assertLess(len(box.cmds), 20, box.cmds[:5])
        self.assertTrue(all(len(c.encode()) < 128 * 1024 for c in resets))
        self.assertEqual(reset_names(box)[0], set(files))
        self.assertFalse(any("cat-file" in c for c in box.cmds), box.cmds[:5])


class ModelTestCode:
    """T-9070 (review round 1, adversary HIGH and MEDIUM): the model's own edits to test code (a root conftest.py, a test
    file it changed) are put back to the base before the tests run, so they cannot report results or pass for the real
    test. Its source edits are not reset, and django's own test package is source, not test code."""

    LISTING = "conftest.py\0tests/test_x.py\0pkg/test_helpers.py\0django/test/utils.py\0calc.py\0"

    def run_with(self, listing, code=0, files=None, repo=None, base=None):
        # the base tree and the model's listing are the same answer here: every listed file has a base copy to restore
        box = _Box({"git ls-tree": (code, listing if base is None else base), "git ls-files": (code, listing)})
        if files is None:
            files = bench_swe.patch_files(ROWS[0]["test_patch"])
        with mock.patch.object(bench_swe, "patch_files", return_value=files):
            inst = dict(ROWS[0], base_commit="basesha1")
            if repo:
                inst["repo"] = repo
            _, _, why, _ = bench_swe._run_tests(box, inst, lambda inst, files: "TESTCMD")
        return box, why

    def test_only_the_current_repositories_testing_source_survives(self):
        packages = {"sympy/sympy": "sympy/testing/", "numpy/numpy": "numpy/testing/",
                    "matplotlib/matplotlib": "lib/matplotlib/testing/"}
        source = {r: prefix + "_private/utils.py" for r, prefix in packages.items()}
        listing = "\0".join(source.values()) + "\0"
        for repo in [*packages, "unknown/repo"]:
            with self.subTest(repo=repo):
                box, why = self.run_with(listing, repo=repo, files=[])
                self.assertEqual(why, "")
                self.assertEqual(reset_names(box), (set(source.values()) - {source.get(repo)}, set()))

    def test_package_exception_cannot_keep_test_inputs_or_new_imports(self):
        prefix = "sympy/testing/"
        reset = {prefix + tail for tail in ("tests/utils.py", "test_utils.py", "utils_test.py", "testing/helper.py",
                 "runtests.py", "runtests_pytest.py", "pytest.py", "conftest.py", "pytest/main.py", "pytest.ini",
                 "bin/test", "setup.cfg", "_pytest/main.py", "__init__.py", "helper/__init__.py", "case.py")}
        new = prefix + "new.py"
        base = "\0".join(reset) + "\0"
        box, why = self.run_with(base + new + "\0", repo="sympy/sympy", base=base, files=[prefix + "case.py"])
        self.assertEqual(why, "")
        self.assertEqual(reset_names(box), (reset, {new}))

    def test_the_models_edits_to_test_code_are_reset_before_the_tests_run(self):
        box, why = self.run_with(self.LISTING)
        self.assertEqual(why, "", why)
        restored, removed = reset_names(box)
        for f in ["conftest.py", "tests/test_x.py", "pkg/test_helpers.py"]:
            self.assertIn(f, restored)
        self.assertNotIn("django/test/utils.py", restored | removed)
        self.assertNotIn("calc.py", restored | removed)
        first_reset = next(i for i, c in enumerate(box.cmds) if c.startswith(("git --literal-pathspecs checkout", "rm -f --")))
        first_apply = next(i for i, c in enumerate(box.cmds) if c.startswith("git apply"))
        self.assertLess(first_reset, first_apply, box.cmds)

    def test_a_test_file_both_in_the_test_patch_and_edited_by_the_model_is_reset_once(self):
        box, _ = self.run_with("test_calc.py\0", files=["test_calc.py"])
        self.assertEqual([c for c in box.cmds if "test_calc.py" in c and c.startswith("git --literal-pathspecs checkout")],
                         ["git --literal-pathspecs checkout -q basesha1 -- test_calc.py"], box.cmds)

    def test_a_helper_the_run_loads_and_a_pytest_config_are_reset_too(self):
        # review (adversary MEDIUM): an edited helper (sympy's testing/ folder, pytest.ini) changes what the run reports
        box, _ = self.run_with("testing/pytest.py\0pytest.ini\0setup.cfg\0tox.ini\0pyproject.toml\0src/lib.py\0")
        restored, removed = reset_names(box)
        for f in ["testing/pytest.py", "pytest.ini", "setup.cfg", "tox.ini", "pyproject.toml"]:
            self.assertIn(f, restored)
        self.assertNotIn("src/lib.py", restored | removed)

    def test_the_reset_lists_ignored_and_force_added_files_too(self):
        # review (edge HIGH): a conftest.py the model ignored then force-added is tracked, not untracked, and an ignored one
        # is not listed by --exclude-standard: the reset listing takes the index and the ignored files as well
        box, _ = self.run_with("conftest.py\0")
        listing = next(c for c in box.quiet if "--cached --others" in c)
        self.assertIn("git ls-files -z --cached --others", listing, listing)
        self.assertNotIn("--exclude-standard", listing, listing)
        self.assertIn("conftest.py", reset_names(box)[0])

    def test_the_runners_the_test_commands_invoke_are_reset_too(self):
        # review (security-guidance): the sympy and django commands run bin/test and runtests.py; .pytest.ini is read by pytest
        box, _ = self.run_with("bin/test\0sympy/utilities/runtests.py\0.pytest.ini\0src/lib.py\0")
        restored, removed = reset_names(box)
        for f in ["bin/test", "sympy/utilities/runtests.py", ".pytest.ini"]:
            self.assertIn(f, restored)
        self.assertNotIn("src/lib.py", restored | removed)

    def test_the_listing_is_the_base_tree_not_a_diff_that_trusts_the_stat_cache(self):
        # review (adversary): git diff skips a same-size edit whose mtime was restored (core.trustctime=false), and a
        # renamed-away base file shows only its new name; the base tree's own files are listed, so neither gets through
        box, _ = self.run_with("")
        self.assertTrue(any("git ls-tree -r -z --name-only basesha1" in c for c in box.quiet), box.quiet)
        self.assertFalse(any("git diff" in c for c in box.quiet), box.quiet)

    def test_the_run_reaps_strays_and_clears_index_flags_before_it_resets_anything(self):
        # review (maintainer): deleting any of these calls from _run_tests must fail here, not only in the unit tests of each
        box = _Box({"git ls-files": (0, "calc.py\0")})
        bench_swe._run_tests(box, dict(ROWS[0], base_commit="basesha1"), lambda inst, files: "TESTCMD")
        self.assertEqual(box.quiet[0], "reap", box.quiet)
        self.assertIn(r"\( -type p -o -type s \) -exec rm", box.quiet[1], box.quiet)  # T-13929: pipes and sockets, before git
        self.assertEqual(box.quiet[2], "git ls-files -z", box.quiet)
        self.assertIn("--no-assume-unchanged", box.cmds[0], box.cmds)
        self.assertIn("--no-skip-worktree", box.cmds[0], box.cmds)
        self.assertTrue(box.cmds[0].startswith("git update-index"), box.cmds)  # the flags are cleared before any reset

    def test_a_run_that_exits_non_zero_is_not_resolved_though_its_lines_read_passed(self):
        # review (adversary HIGH): a PASS line is the model's to print; a non-zero exit with every line PASSED is not a pass
        box = _Box({"TESTCMD": (1, "test_add (test_calc.T) ... ok\ntest_zero (test_calc.T) ... ok\n")})
        inst = dict(ROWS[0], base_commit="basesha1")
        ok, _, _, why = bench_swe.grade(box, inst, lambda inst, files: "TESTCMD", seconds=5)
        self.assertFalse(ok)
        self.assertIn("exited non-zero", why)

    def test_a_non_zero_exit_from_a_test_that_does_not_count_still_resolves(self):
        # review (intent, edge HIGH): a base-failing P2P test left out by exclude, or a test in neither list, still
        # runs and fails, so the run exits 1; that failure is not the model's and does not unresolve the instance
        inst = dict(ROWS[0], base_commit="basesha1")
        lines = "test_add (test_calc.T) ... ok\ntest_zero (test_calc.T) ... ok\ntest_other (test_calc.T) ... FAIL\n"
        box = _Box({"TESTCMD": (1, lines)})
        ok, f2p, p2p, why = bench_swe.grade(box, inst, lambda inst, files: "TESTCMD", seconds=5)
        self.assertTrue(ok, why)
        self.assertEqual((f2p, p2p), ([1, 1], [1, 1]))

    def test_an_instance_with_no_f2p_test_says_so(self):
        # review (maintainer): it read "a P2P test broke" for a run whose every P2P test passed and exited 0
        inst = dict(ROWS[0], base_commit="basesha1", FAIL_TO_PASS="[]")
        box = _Box({"TESTCMD": (0, "test_zero (test_calc.T) ... ok\n")})
        ok, _, _, why = bench_swe.grade(box, inst, lambda inst, files: "TESTCMD", seconds=5)
        self.assertFalse(ok)
        self.assertEqual(why, "the instance has no F2P test")

    def test_a_listing_that_cannot_be_read_stops_the_run_before_any_test(self):
        box, why = self.run_with("", code=None)
        self.assertEqual(why, "the test files could not be reset (timed out)")
        self.assertFalse(any("TESTCMD" in c for c in box.cmds), box.cmds)
        self.assertFalse(any("git apply" in c for c in box.cmds), box.cmds)

    def test_a_base_test_file_the_model_removed_from_the_index_is_restored(self):
        # review (edge MEDIUM): git rm or git mv takes a base test file out of the index; the base tree still has it
        box = _Box({"git ls-tree": (0, "tests/gone.py\0calc.py\0"), "git ls-files": (0, "calc.py\0")})
        with mock.patch.object(bench_swe, "patch_files", return_value=[]):
            bench_swe._run_tests(box, dict(ROWS[0], base_commit="basesha1"), lambda inst, files: "TESTCMD")
        restored, removed = reset_names(box)
        self.assertIn("tests/gone.py", restored | removed, box.cmds)
        self.assertNotIn("calc.py", restored | removed)

    def test_a_docker_failure_under_the_run_is_not_a_timeout_or_a_result(self):
        # review (edge, operator): a docker failure during the run is code -1; it reads as the run not running, not as a timeout
        box = _Box({"TESTCMD": (-1, "docker: docker exec took over 1830 s")})
        inst = dict(ROWS[0], base_commit="basesha1")
        ok, _, _, why = bench_swe.grade(box, inst, lambda inst, files: "TESTCMD", seconds=5)
        self.assertFalse(ok)
        self.assertTrue(why.startswith("the tests could not run: docker:"), why)
        self.assertEqual(bench_swe.classify({"resolved": False, "reason": why, "error": ""}), "docker")


class ExecQuiet:
    """review (maintainer): exec_quiet is the stderr-free path for listings and patches; its error mapping is pinned."""

    def container(self):
        c = dockershim.Container.__new__(dockershim.Container)
        c.name, c.workdir, c.run_seconds, c.up = "n", "/w", 60, True
        return c

    def test_exec_quiet_returns_stdout_with_the_code_and_maps_a_timeout_to_none(self):
        c, calls = self.container(), []

        def docker(*argv, **kw):  # T-13929: _sh bounds every script, so the bound is read where docker gets it
            calls.append(argv[-1])
            return (124, "partial") if "sleep" in argv[-1] else (0, "listing\0")

        with mock.patch.object(dockershim, "docker", docker):
            self.assertEqual(c.exec_quiet("git ls-files", seconds=5), (0, "listing\0"))
            self.assertTrue(calls[0].startswith("timeout -k 5 5 bash -c "), calls[0])
            self.assertEqual(c.exec_quiet("sleep 9", seconds=5), (None, "partial"))

    def test_a_docker_failure_in_exec_quiet_is_a_failed_code_not_a_timeout(self):
        # review (edge): a docker failure read as None was reported as "the test files could not be reset (timed out)"
        c = self.container()

        def boom(script, seconds=60):
            raise dockershim.DockerError("docker is down")

        c._sh = boom
        self.assertEqual(c.exec_quiet("git ls-files"), (-1, "docker: docker is down"))

    def test_exec_reads_a_docker_failure_as_a_failed_code_too(self):
        # review (intent, edge MEDIUM): exec returned (None, '') here, which every caller reads as the time limit
        c, c.prefix = self.container(), ""
        with mock.patch.object(dockershim, "docker", side_effect=dockershim.DockerError("docker is down")):
            self.assertEqual(c.exec("git apply -"), (-1, "docker: docker is down"))

    def test_a_fractional_time_limit_is_not_truncated_to_no_limit(self):
        # review (maintainer): int(0.5) is 0, and GNU timeout reads 0 as no limit at all
        c, calls = self.container(), []
        with mock.patch.object(dockershim, "docker", lambda *argv, **kw: (calls.append(argv[-1]), (0, ""))[1]):
            c.exec_quiet("true", seconds=0.5)
        self.assertTrue(calls[0].startswith("timeout -k 5 0.5 bash -c "), calls[0])
