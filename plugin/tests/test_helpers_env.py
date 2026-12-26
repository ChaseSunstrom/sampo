"""T-3185: an exported GIT_DIR must never steer the tests' git calls at a real repo.

At 02:54 on 2026-11-05 a test run inherited GIT_DIR and wrote core.bare=true and the fixture identity
t@example.com into the project's own .git/config; every merge into main then failed."""
import os
import pwd
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import SampoTestCase

HERE = os.path.dirname(os.path.abspath(__file__))
LEAKY = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")


class GitEnvIsolation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fm-gitenv-")
        self.real = os.path.join(self.tmp, "real")
        subprocess.run(["git", "init", "-q", self.real], check=True)

    def run_with(self, code):
        env = {**os.environ, "GIT_DIR": os.path.join(self.real, ".git"), "GIT_WORK_TREE": self.real,
               "PYTHONPATH": HERE}
        return subprocess.run([sys.executable, "-c", code], env=env, cwd=HERE, capture_output=True, text=True,
                              timeout=60)

    def real_config(self, key):
        return subprocess.run(["git", "-C", self.real, "config", "--local", "--get", key], capture_output=True,
                              text=True).stdout.strip()

    def test_importing_the_helpers_drops_every_variable_that_redirects_git(self):
        r = self.run_with("import os, helpers; print([k for k in %r if k in os.environ])" % (LEAKY,))
        self.assertEqual(r.stdout.strip(), "[]", r.stderr[-800:])

    def test_a_scratch_repo_made_under_an_exported_git_dir_leaves_the_real_repo_alone(self):
        r = self.run_with("import os, helpers; helpers.git_repo(%r)" % self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        self.assertEqual(self.real_config("user.email"), "")
        self.assertNotEqual(self.real_config("core.bare"), "true")


class LaneMarkers(unittest.TestCase):
    """T-14713: the fence around a close's test run sets both lane markers. A test that sets a budget cap then failed in
    every close and in no full check."""

    def test_a_test_started_inside_the_fence_sees_what_a_persons_shell_sees(self):
        code = ("import os, helpers\n"
                "class T(helpers.SampoTestCase):\n    def runTest(self): pass\n"
                "seen = lambda: [os.environ.get(k) for k in ('SAMPO_LANE_CHILD', 'FOREMAN_LANE_CHILD')]\n"
                "t = T(); was = seen(); t.setUp(); print('1' in was, seen()); t.tearDown(); t.doCleanups(); print(seen() == was)\n")
        env = {**os.environ, "SAMPO_LANE_CHILD": "1", "FOREMAN_LANE_CHILD": "1", "PYTHONPATH": HERE}
        r = subprocess.run([sys.executable, "-c", code], env=env, cwd=HERE, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.splitlines(), ["True [None, None]", "True"], r.stderr[-800:])


class PytestStandIn(unittest.TestCase):
    """A worker pod has no pytest: each setUp gives the test a stand-in, a second setUp in one test too (it removes the
    first one's folder), and PATH is as it was at the end."""

    def test_every_setup_of_a_test_finds_a_pytest_where_the_machine_has_none(self):
        bare = tempfile.mkdtemp(prefix="fm-nopytest-")
        self.addCleanup(shutil.rmtree, bare, True)
        for tool in ("git", "sh", "python3", "env"):
            os.symlink(shutil.which(tool), os.path.join(bare, tool))
        seen = []

        class T(SampoTestCase):
            def runTest(self):
                seen.append(shutil.which("pytest"))
                self.tearDown()
                self.setUp()
                seen.append(shutil.which("pytest"))
        with mock.patch.dict(os.environ, {"PATH": bare}):
            result = unittest.TestResult()
            T().run(result)
            self.assertEqual(os.environ["PATH"], bare)
        self.assertEqual((result.failures, result.errors), ([], []))
        self.assertEqual([os.path.basename(p or "") for p in seen], ["pytest", "pytest"])
        self.assertNotEqual(seen[0], seen[1])


class ScratchRepoCost(unittest.TestCase):
    """T-3581: every test's scratch repo cost 5 git processes (init, 2x config, add, commit), ~35,000 a suite."""

    def setUp(self):
        sys.path.insert(0, HERE)
        import helpers
        self.helpers, self.tmp = helpers, tempfile.mkdtemp(prefix="fm-repocost-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def git(self, root, *a):
        return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)

    def test_a_repo_after_the_processes_first_costs_one_git_process(self):
        self.helpers.git_repo(self.tmp, "warm")
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as run:
            self.helpers.git_repo(self.tmp, "app")
        self.assertEqual(run.call_count, 1, run.call_args_list)

    def test_each_repo_reads_clean_and_makes_its_own_init_commit_when_called(self):
        self.helpers.git_repo(self.tmp, "warm")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "@1000000000 +0000"}):
            root = self.helpers.git_repo(self.tmp, "app")
        self.assertEqual(self.git(root, "log", "--format=%ct %ae %an %s").stdout.split("\n")[0],
                         "1000000000 t@example.com t init")
        self.assertEqual(self.git(root, "rev-list", "--count", "HEAD").stdout.strip(), "1")
        self.assertEqual(self.git(root, "branch", "--show-current").stdout.strip(), "main")
        self.assertEqual(self.git(root, "config", "user.email").stdout.strip(), "t@example.com")
        self.assertEqual(self.git(root, "diff-files", "--quiet").returncode, 0, "a copied index reads dirty")
        self.assertEqual(self.git(root, "diff-index", "--quiet", "HEAD").returncode, 0)
        self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")
        with open(os.path.join(root, "README.md"), "w") as f:
            f.write("# APP\n")  # same size, same second: still seen
        self.assertEqual(self.git(root, "diff-files", "--name-only").stdout.strip(), "README.md")
        with open(os.path.join(self.tmp, "warm", "README.md")) as f:
            self.assertEqual(f.read(), "# app\n", "an edit in one repo reached another")

    def test_a_seeded_repo_is_init_then_its_seed_commit_made_now_in_one_git_process(self):
        # T-3678: a class's seed files (test_code's calc.py) ride in its template: 1 git process a test, not 3
        seed = ("seed the bug", (("calc.py", "def add(a, b):\n    return a - b\n"), ("pkg/t.py", "x = 1\n")))
        warm = self.helpers.git_repo(self.tmp, "warm", seed=seed)
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as run, \
                mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "@1000000000 +0000"}):
            root = self.helpers.git_repo(self.tmp, "app", seed=seed)
        self.assertEqual(run.call_count, 1, run.call_args_list)
        log = self.git(root, "log", "--format=%ct %s").stdout.split("\n")
        self.assertEqual((log[0], log[1].split(" ", 1)[1]), ("1000000000 seed the bug", "init"))
        self.assertEqual(self.git(root, "show", "--format=", "--name-only", "HEAD").stdout.split(), ["calc.py", "pkg/t.py"])
        self.assertEqual(self.git(root, "diff-files", "--quiet").returncode, 0, "a copied index reads dirty")
        self.assertEqual(self.git(root, "diff-index", "--quiet", "HEAD").returncode, 0)
        self.assertEqual(self.git(root, "status", "--porcelain").stdout, "")
        with open(os.path.join(root, "calc.py"), "w") as f:
            f.write("def add(a, b):\n    return a + b\n")  # same size, same second: still seen
        self.assertEqual(self.git(root, "diff-files", "--name-only").stdout.strip(), "calc.py")
        for other in (warm, self.helpers._repo_template(seed)):
            with open(os.path.join(other, "calc.py")) as f:
                self.assertIn("a - b", f.read(), "an edit in one repo reached another")
        self.assertNotIn("calc.py", os.listdir(self.helpers._repo_template()), "an unseeded repo gets no seed")

    def test_a_scratch_repos_commits_start_no_background_maintenance(self):
        # T-3678: each commit forked a detached `git maintenance run --auto` (a git process a commit), and the seeded
        # template's raced the next copy: its maintenance.lock vanished mid-copytree
        trace = os.path.join(self.tmp, "trace")
        with mock.patch.dict(os.environ, {"GIT_TRACE": trace}):
            root = self.helpers.git_repo(self.tmp, "app", seed=("s", (("a.py", "x\n"),)))
            self.git(root, "commit", "-q", "--allow-empty", "-m", "later")
        with open(trace) as f:
            said = f.read()
        self.assertIn("commit", said)
        self.assertNotIn("maintenance", said)


class GateKeyIsolation(unittest.TestCase):
    def test_an_in_process_gate_signs_with_the_tests_own_key_not_the_users(self):
        # T-3195: test_lanes.SelfChangeGate read the real ~/.config/sampo/selfgate.key
        sys.path.insert(0, HERE)
        from helpers import SampoTestCase
        from sampo import critic, selfgate

        class T(SampoTestCase):
            def runTest(self):
                pass
        t = T()
        t.setUp()
        try:
            self.assertTrue(selfgate._keyfile().startswith(t.tmp + os.sep), selfgate._keyfile())
            # T-12484 round 4: the verdict key is the test's own too, never the account's ~/.config/sampo/critic.key
            self.assertTrue(critic._keyfile().startswith(t.tmp + os.sep), critic._keyfile())
        finally:
            t.doCleanups()
            t.tearDown()


class CpuScale(unittest.TestCase):
    def test_a_slow_runner_scales_a_cpu_bound_and_a_quiet_box_does_not(self):
        # T-4758: CI runs measured 1.4 to 2.1 times the bounds written on a quiet box
        sys.path.insert(0, HERE)
        import helpers
        clock = iter([0, 0.021, 0, 0.021, 0, 0.021])
        with mock.patch.object(helpers.time, "process_time", lambda: next(clock)):
            self.assertEqual(helpers.cpu_scale(), 1.0)  # a quiet box: the bound as written
        clock = iter([0, 0.063, 0, 0.063, 0, 0.9])
        with mock.patch.object(helpers.time, "process_time", lambda: next(clock)):
            self.assertAlmostEqual(helpers.cpu_scale(), 3.0)  # the median of three, so one spike does not widen it
        clock = iter([0, 5.0] * 3)
        with mock.patch.object(helpers.time, "process_time", lambda: next(clock)):
            self.assertEqual(helpers.cpu_scale(), 12.0)  # capped: a real regression still fails
        self.assertGreaterEqual(helpers.cpu_scale(), 1.0)


class FixtureRuntime(unittest.TestCase):
    def test_headless_fixtures_request_a_private_directory_before_replacing_home(self):
        from sampo import ideas

        class Fixture(SampoTestCase):
            def runTest(self):
                pass

        with mock.patch.dict(os.environ), tempfile.TemporaryDirectory() as approved:
            os.environ.pop("XDG_RUNTIME_DIR", None)
            before = os.environ.get("HOME")
            directories = []
            for _ in range(2):
                homes = []

                def parent():
                    homes.append(os.environ.get("HOME"))
                    return approved

                case = Fixture()
                self.addCleanup(case.doCleanups)
                with mock.patch.object(ideas, "safe_root", parent):
                    case.setUp()
                self.assertEqual(homes, [before])
                path = os.environ["XDG_RUNTIME_DIR"]
                self.assertEqual(os.path.dirname(path), approved)
                self.assertEqual(os.stat(path).st_mode & 0o777, 0o700)
                self.assertNotEqual(os.environ["HOME"], before)
                directories.append(path)
                case.doCleanups()
                self.assertFalse(os.path.lexists(path))
                self.assertNotIn("XDG_RUNTIME_DIR", os.environ)
            self.assertNotEqual(*directories)

    def test_a_runtime_that_lost_its_proof_falls_back_before_the_home_move(self):
        from sampo import ideas

        class Fixture(SampoTestCase):
            def runTest(self):
                pass

        with mock.patch.dict(os.environ, XDG_RUNTIME_DIR="/run/user/fixture"), tempfile.TemporaryDirectory() as approved:
            before = os.environ.get("HOME")
            homes = []

            def parent():
                homes.append(os.environ.get("HOME"))
                return approved

            case = Fixture()
            try:
                with mock.patch.object(ideas, "safe_root", parent):
                    case.setUp()
                self.assertEqual(homes, [before])
                chosen = os.environ["XDG_RUNTIME_DIR"]
                self.assertEqual(os.path.dirname(chosen), approved)
                self.assertEqual(os.stat(chosen).st_mode & 0o777, 0o700)
            finally:
                case.doCleanups()
            self.assertEqual(os.environ["XDG_RUNTIME_DIR"], "/run/user/fixture")
            self.assertFalse(os.path.lexists(chosen))

    def test_existing_runtime_is_preserved_and_refusal_never_promotes_tmp(self):
        from sampo import ideas

        class Fixture(SampoTestCase):
            def runTest(self):
                pass

        for value, approved in (("/caller/runtime", True), ("/caller/runtime", False), (None, False)):
            with self.subTest(value=value, approved=approved), mock.patch.dict(os.environ):
                if value:
                    os.environ["XDG_RUNTIME_DIR"] = value
                else:
                    os.environ.pop("XDG_RUNTIME_DIR", None)
                case = Fixture()
                self.addCleanup(case.doCleanups)
                with mock.patch.object(ideas, "safe_root", return_value=value,
                                       side_effect=None if approved else OSError("unsafe")) as parent:
                    case.setUp()
                parent.assert_called_once_with()
                self.assertEqual(os.environ.get("XDG_RUNTIME_DIR"), value)
                case.doCleanups()


class ToolHomes(SampoTestCase):
    """T-14595: the test HOME moves (T-4333), and the toolchains and the browser cache live under the real home. The moved HOME
    hid rustup's default toolchain and Playwright's download, so every cargo-building and browser class went red (134 on
    2026-12-16). The tool locations are pinned to the real home before the move; the HOME itself stays the test's own."""

    def test_the_tool_locations_stay_on_the_real_home_while_home_moves(self):
        real = pwd.getpwuid(os.getuid()).pw_dir
        self.assertNotEqual(os.environ["HOME"], real, "the test HOME is its own folder")
        for name, rel in (("RUSTUP_HOME", ".rustup"), ("CARGO_HOME", ".cargo"), ("PLAYWRIGHT_BROWSERS_PATH", ".cache/ms-playwright")):
            value = os.environ.get(name)
            self.assertTrue(value, f"{name} is pinned for the tests")
            self.assertFalse(value.startswith(self.tmp + os.sep), f"{name} is not a test's own folder")
            self.assertEqual(value, os.path.join(real, rel), f"{name} resolves from the real home, not the moved one")

    def test_a_uid_with_no_passwd_entry_still_sets_up(self):  # T-14595 review 3: pwd.getpwuid raises KeyError for such a uid
        seen = {}

        class Probe(SampoTestCase):
            def setUp(self):
                seen["expected"] = os.path.expanduser("~")  # the HOME the fallback reads, before this setUp moves it
                super().setUp()

            def test_it(self):
                seen["rustup"] = os.environ.get("RUSTUP_HOME")

        result = unittest.TestResult()
        with mock.patch.dict(os.environ), mock.patch.object(pwd, "getpwuid", side_effect=KeyError("uid")):
            for name in ("RUSTUP_HOME", "CARGO_HOME", "PLAYWRIGHT_BROWSERS_PATH"):
                os.environ.pop(name, None)
            Probe("test_it").run(result)
        self.assertEqual(result.errors, [], "setUp must not raise for a uid with no passwd entry")
        self.assertEqual(result.failures, [])
        self.assertEqual(seen.get("rustup"), os.path.join(seen["expected"], ".rustup"), "the fallback is the account's HOME")


class WorkerTemp(unittest.TestCase):
    """helpers.worker_temp: a stand-in CLI under the worker's confinement can leave its trace wherever TMPDIR points."""
    NEEDS_VAR_TMP = True

    def ask(self, base):
        import helpers
        undo = []
        with mock.patch.object(tempfile, "tempdir", base), \
                mock.patch.object(unittest, "addModuleCleanup", side_effect=lambda f, *a, **kw: undo.append((f, a, kw))):
            helpers.worker_temp()
            got = tempfile.gettempdir()
            there = os.path.isdir(got)
            for f, a, kw in reversed(undo):
                f(*a, **kw)
            self.assertEqual(tempfile.gettempdir(), base, "put back when the module ends")
        return got, there

    @unittest.skipUnless(os.path.isdir("/var/tmp"), "no /var/tmp")
    def test_a_temp_folder_the_worker_may_not_write_is_replaced_by_one_it_may_and_taken_away_after(self):
        got, there = self.ask("/srv/a-runner-of-its-own")
        self.assertTrue(got.startswith("/var/tmp/fm-worker-"), got)
        self.assertTrue(there)
        self.assertFalse(os.path.exists(got))

    def test_a_temp_folder_the_worker_may_write_stays(self):
        self.assertEqual(self.ask("/tmp/fmtest-x")[0], "/tmp/fmtest-x")


if __name__ == "__main__":
    unittest.main()
