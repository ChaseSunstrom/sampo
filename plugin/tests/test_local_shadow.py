"""T-3117/T-4168: after a Claude lane returns for an S task, one shadow local build runs in a throwaway clone (never
merged, niced, skipped with a logged reason when the local server is busy or absent or the verify selects no test class),
graded by the lane's named tests, and logged as one local_build_parity event with the model as family and size only."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from helpers import ForemanTestCase, busy_factor  # noqa: E402
from sampo import core as c  # noqa: E402
from sampo import shadow  # noqa: E402

_REAL_MKDTEMP = tempfile.mkdtemp  # T-7853: the real maker, read before any test patches tempfile.mkdtemp


class ShadowSkip(unittest.TestCase):
    """The shadow build runs only for an S task whose verify names a test module, and only when the local server is up."""

    VERIFY = "python3 plugin/tests/run.py test_local_shadow -k Record"

    def test_an_s_task_whose_verify_names_a_test_module_is_built(self):
        self.assertIsNone(shadow.skip_reason("S", self.VERIFY, server="idle"))

    def test_an_m_task_is_not_shadowed(self):
        self.assertEqual(shadow.skip_reason("M", self.VERIFY, server="idle"), "not an S task")

    def test_a_verify_that_selects_no_test_class_is_skipped_with_its_reason(self):
        self.assertEqual(shadow.skip_reason("S", "grep -c foo lib/x.py", server="idle"),
                         "its command selects no test class")

    def test_a_busy_local_server_is_skipped_and_never_queued(self):
        self.assertEqual(shadow.skip_reason("S", self.VERIFY, server="busy"), "skipped: busy")

    def test_an_absent_local_server_is_no_shadow_model(self):  # T-8197: no server answered = no shadow model, no tree
        self.assertEqual(shadow.skip_reason("S", self.VERIFY, server="absent"), "no shadow model")

    def test_the_child_runs_niced_and_under_a_deadline(self):
        argv = shadow.argv("T-1", "/usr/bin/python3", "/plugin")
        self.assertEqual(argv[:7], ["timeout", "-k", "30", "1800", "nice", "-n", "19"])  # T-14434: a TERM-ignoring child is KILLed
        self.assertEqual(argv[7:], ["/usr/bin/python3", "/plugin/bin/sampo", "code", "--task", "T-1", "--model", "local",
                                    "--lane", "--json"])  # pinned to the local profile: never a keyed cloud model

    def test_a_server_that_answers_late_or_with_an_error_is_busy_and_a_refused_one_absent(self):
        self.assertEqual(shadow.server_state(["a", "b"], probe=lambda u: {"a": "busy", "b": "absent"}[u]), "busy")
        self.assertEqual(shadow.server_state(["a", "b"], probe=lambda u: {"a": "idle", "b": "busy"}[u]), "idle")
        self.assertEqual(shadow.server_state(["a"], probe=lambda u: "absent"), "absent")
        self.assertEqual(shadow.probe_state("http://127.0.0.1:1"), "absent")  # nothing listens on port 1


class ShadowRun(unittest.TestCase):
    VERIFY = "python3 plugin/tests/run.py test_local_shadow -k Record"

    def setUp(self):  # the child's env reads the state dir: a test never resolves the real one (T-4941)
        from unittest import mock
        patch = mock.patch.object(shadow.c, "state_dir", return_value="/nonexistent/state")
        patch.start()
        self.addCleanup(patch.stop)
        # T-14881: run asks for the job sandbox first; what these tests are about comes after it, whatever this machine has
        patch = mock.patch("sampo.sandbox.available", return_value=(True, "fixture"))
        patch.start()
        self.addCleanup(patch.stop)
        for name in ("_seed", "_check_child"):  # launcher units, real replay and seed are exercised by Seed
            patch = mock.patch.object(shadow, name, return_value=True)
            patch.start()
            self.addCleanup(patch.stop)
        self.real_identity = shadow._git_identity  # the identity read is a git subprocess through the Popen these tests mock
        patch = mock.patch.object(shadow, "_git_identity", return_value={})
        patch.start()
        self.addCleanup(patch.stop)
        real = _REAL_MKDTEMP

        def home_kept(**kw):  # T-7853: a mocked Popen never drops the temp home run() made, so each test removes its own
            d = real(**kw)
            if str(kw.get("prefix", "")).startswith("shadow-home-"):
                self.addCleanup(shutil.rmtree, d, True)
            return d
        patch = mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=home_kept)
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_watcher_pins_the_served_profile_in_the_loopback_child(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import models
        url = "http://127.0.0.1:8000/v1"
        b = SimpleNamespace(id="T-1", tier="S", type="FIX")
        pick = dict(who=shadow.LOCAL_MODEL, url=url, key_env=None, loopback=True, state="idle")
        with mock.patch.object(models, "local_off", return_value=False), \
                mock.patch.object(shadow, "pick", return_value=pick), \
                mock.patch.object(shadow, "served_model", return_value="fixture-7b") as probe, \
                mock.patch.object(shadow, "_comparison_base", return_value="start"), \
                mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                mock.patch.object(shadow, "sequential", return_value="continue"), \
                mock.patch.object(shadow, "rules_moved", return_value="") as moved, \
                mock.patch.object(shadow, "throwaway", return_value="/fixture/lane"), \
                mock.patch.object(shadow, "_reap_group"), mock.patch.object(shadow, "_drop"), \
                mock.patch.object(shadow, "record"), mock.patch.object(shadow.subprocess, "Popen") as popen:
            shadow._watch_build(None, b, "/main", "abc", self.VERIFY, 60, 0, loop=True)
            probe.assert_called_once_with([url])
            home = popen.call_args.kwargs["env"]["HOME"]
            install = os.path.join(home, ".claude", "foreman")
            with mock.patch.object(models, "foreman_home", return_value=install), \
                    mock.patch.object(models, "flag_off", return_value=False), \
                    mock.patch.object(models, "variants", return_value={}), \
                    mock.patch.object(models, "_local", return_value=iter(())):
                profile = models.resolve(shadow.LOCAL_MODEL)
            self.assertEqual((profile["base_url"], profile["model"], profile["key_env"]), (url, "fixture-7b", None))
            popen.reset_mock()
            moved.return_value = "the rules changed"
            with mock.patch.object(shadow, "skip_log", side_effect=lambda p, b, why: why):  # T-12826: no build under other rules
                self.assertIn("the rules changed", shadow._watch_build(None, b, "/main", "abc", self.VERIFY, 60, 0, loop=True))
            popen.assert_not_called()

    def test_a_busy_server_starts_no_child(self):
        from unittest import mock
        with mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, "busy"), (None, "skipped: busy"))

    def test_the_child_starts_in_a_throwaway_worktree_in_its_own_session(self):
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt") as tw, \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            proc, reason = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle")
        self.assertIsNone(reason)
        tw.assert_called_once_with("/lane", "T-1", "HEAD", build=True)
        self.assertEqual(popen.call_args.kwargs["cwd"], "/tmp/shadow-T-1/wt")
        self.assertTrue(popen.call_args.kwargs["start_new_session"])
        cmd = popen.call_args.args[0]
        self.assertIn("--unshare-user", cmd[:cmd.index("timeout")], "T-14881: the build itself starts inside the job sandbox")
        self.assertNotIn("--unshare-net", cmd, "the model is on loopback")

    def test_preparation_cannot_turn_a_short_duty_allowance_into_timeout_zero(self):
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", return_value="/fixture"), \
                mock.patch.object(shadow, "_drop") as drop, mock.patch.object(shadow, "_check_child", return_value=True) as check, \
                mock.patch.object(shadow.time, "monotonic", side_effect=(0, 1, 1.9)), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no budget")):
            proc, why = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle", deadline=2)
        self.assertIn("no budget", why)
        self.assertEqual(check.call_args.kwargs["timeout"], 1)
        drop.assert_called_once()

    def test_the_child_inherits_no_secret_from_the_callers_environment(self):
        from unittest import mock
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-test", "GH_TOKEN": "gh-test"}), \
                mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            shadow.run("T-1", "/lane", "S", self.VERIFY, "idle")
        env = popen.call_args.kwargs["env"]
        self.assertNotIn("ANTHROPIC_API_KEY", env)
        self.assertNotIn("GH_TOKEN", env)
        self.assertLessEqual(set(env), {"PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "XDG_CONFIG_HOME", "XDG_CACHE_HOME",
                                        "XDG_DATA_HOME"})  # the child's home only: no FOREMAN_* path, no link into the install

    def test_the_child_runs_under_a_fresh_temp_home_never_the_users(self):  # T-7829: model-written code reads no ~/.config
        import tempfile
        from unittest import mock
        with mock.patch.dict(os.environ, {"HOME": "/home/someone"}), \
                mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            proc, reason = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle")
        env = popen.call_args.kwargs["env"]
        home = env["HOME"]
        self.addCleanup(shutil.rmtree, home, True)
        self.assertIsNone(reason)
        self.assertNotEqual(home, "/home/someone")
        self.assertTrue(os.path.realpath(home).startswith(os.path.realpath(tempfile.gettempdir())), home)
        self.assertTrue(os.path.isdir(home))
        for key in ("XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME"):
            self.assertTrue(os.path.realpath(env[key]).startswith(os.path.realpath(home)), key)
        self.assertIs(proc.home, home, "the watcher drops the temp home with the worktree")

    def test_the_child_commits_under_the_lanes_git_identity_its_temp_home_hides(self):  # T-7834 review: no ~/.gitconfig in its HOME
        import tempfile
        from unittest import mock
        lane = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, lane, True)
        subprocess.run(["git", "init", "-q", lane], check=True)
        subprocess.run(["git", "-C", lane, "config", "user.name", "Ada Test"], check=True)
        subprocess.run(["git", "-C", lane, "config", "user.email", "ada@example.test"], check=True)
        with mock.patch.dict(os.environ, {"HOME": "/home/someone"}):
            for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
                os.environ.pop(k, None)
            ident = self.real_identity(lane)  # the real git read, before the child's Popen is mocked
            self.assertEqual(ident["GIT_AUTHOR_NAME"], "Ada Test")
            self.assertEqual(ident["GIT_COMMITTER_EMAIL"], "ada@example.test")
            with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                    mock.patch.object(shadow, "_git_identity", return_value=ident), \
                    mock.patch.object(shadow.subprocess, "Popen") as popen:
                shadow.run("T-1", lane, "S", self.VERIFY, "idle")
                env = popen.call_args.kwargs["env"]
                self.addCleanup(shutil.rmtree, env["HOME"], True)
                self.assertEqual(env["GIT_AUTHOR_NAME"], "Ada Test")
                self.assertEqual(env["GIT_COMMITTER_EMAIL"], "ada@example.test")
            self.assertEqual(self.real_identity("/no/such/lane"), {})  # no repo to ask: no identity, no crash

    def test_the_child_is_pointed_at_no_foreman_folder_and_no_link_reaches_the_install(self):  # T-7834 review: the env named the real install
        import tempfile
        from unittest import mock
        install = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, install, True)
        real = os.path.join(install, "state")
        os.makedirs(real)
        with open(os.path.join(real, "trust.json"), "w") as f:
            f.write('{"on": true}')
        with open(os.path.join(install, "models.json"), "w") as f:
            f.write("{}")
        with mock.patch.dict(os.environ, {"HOME": "/home/someone", "FOREMAN_STATE": real, "FOREMAN_HOME": install}), \
                mock.patch.object(shadow.c, "state_dir", return_value=real), \
                mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            proc, reason = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle")
        env = popen.call_args.kwargs["env"]
        self.addCleanup(shutil.rmtree, env["HOME"], True)
        self.assertIsNone(reason)
        self.assertNotIn("FOREMAN_HOME", env, "the child is pointed at no install folder")
        self.assertNotIn("FOREMAN_STATE", env, "the child is pointed at no state folder")
        for root, dirs, files in os.walk(env["HOME"]):
            for name in dirs + files:
                self.assertFalse(os.path.islink(os.path.join(root, name)), "no link in the child's home reaches a real path")

    def test_the_child_env_names_no_foreman_key_and_its_foreman_home_is_under_its_temp_home(self):  # T-7834 review: pins the env-only limit
        import tempfile
        from unittest import mock
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        env = shadow._child_env(home)
        self.assertEqual([k for k in env if k.startswith("FOREMAN_")], [], "no FOREMAN_* key reaches the child")
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertTrue(shadow.c.foreman_home().startswith(home), "the child's foreman home resolves under its temp home")

    def test_no_temp_home_drops_the_tree_and_starts_no_child(self):  # T-7834 review: the mkdtemp failure path
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_drop") as drop, \
                mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=OSError("read-only")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, "idle"), (None, "skipped: no temp home"))
        drop.assert_called_once_with("/lane", "/tmp/shadow-T-1/wt")

    def test_an_env_that_cannot_be_built_drops_the_tree_and_home_and_names_the_env(self):  # T-7834 review: the env's failure read as "no child"
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_drop") as drop, \
                mock.patch.object(shadow, "_child_env", side_effect=OSError("unreadable")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, "idle"), (None, "skipped: no child env"))
        drop.assert_called_once()
        self.assertEqual(drop.call_args.args[:2], ("/lane", "/tmp/shadow-T-1/wt"))
        self.addCleanup(shutil.rmtree, drop.call_args.args[2], True)  # the temp home the run made; _drop is mocked, so the test removes it

    def test_no_throwaway_worktree_starts_no_child(self):
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", side_effect=OSError("no git")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, "idle"),
                             (None, "skipped: no throwaway clone"))

    def test_a_host_without_timeout_or_nice_makes_no_tree_at_all(self):
        from unittest import mock
        with mock.patch.object(shadow.shutil, "which", return_value=None), \
                mock.patch.object(shadow, "throwaway", side_effect=AssertionError("no tree")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, "idle"),
                             (None, "skipped: no timeout or nice"))

    def test_a_child_that_cannot_start_drops_its_tree_and_is_skipped(self):
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_drop") as drop, \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=FileNotFoundError("nice")) as popen:
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, "idle"), (None, "skipped: no child"))
        home = popen.call_args.kwargs["env"]["HOME"]  # the temp home made for the child that never started
        self.addCleanup(shutil.rmtree, home, True)
        drop.assert_called_once_with("/lane", "/tmp/shadow-T-1/wt", home)

    def test_a_child_that_raises_a_non_os_error_drops_its_tree_and_home_and_re_raises(self):  # T-7853: the leak on any other exception
        import tempfile
        from unittest import mock
        wt = os.path.join(tempfile.mkdtemp(prefix="shadow-T-1-"), "wt")
        with mock.patch.object(shadow, "throwaway", return_value=wt), \
                mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=0)), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=RuntimeError("boom")) as popen:
            with self.assertRaises(RuntimeError):
                shadow.run("T-1", "/lane", "S", self.VERIFY, "idle")
        home = popen.call_args.kwargs["env"]["HOME"]
        self.assertFalse(os.path.exists(home), "the temp home is removed, not left behind")
        self.assertFalse(os.path.exists(os.path.dirname(wt)), "the throwaway tree is removed, not left behind")

    def test_a_non_os_error_while_the_env_is_built_drops_the_tree_and_home(self):  # T-7853
        import tempfile
        from unittest import mock
        wt = os.path.join(tempfile.mkdtemp(prefix="shadow-T-1-"), "wt")
        made = []
        real = _REAL_MKDTEMP

        def keep(**kw):
            made.append(real(**kw))
            self.addCleanup(shutil.rmtree, made[-1], True)  # a failing run must not leave its home for the next test
            return made[-1]
        with mock.patch.object(shadow, "throwaway", return_value=wt), \
                mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=0)), \
                mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=keep), \
                mock.patch.object(shadow, "_child_env", side_effect=ValueError("env")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            with self.assertRaises(ValueError):
                shadow.run("T-1", "/lane", "S", self.VERIFY, "idle")
        self.assertEqual(len(made), 1)
        self.assertFalse(os.path.exists(made[0]), "the temp home is removed, not left behind")
        self.assertFalse(os.path.exists(os.path.dirname(wt)), "the throwaway tree is removed, not left behind")

    def test_a_non_os_error_while_the_temp_home_is_made_drops_the_tree(self):  # T-7853: review finding, the home step
        import tempfile
        from unittest import mock
        wt = os.path.join(tempfile.mkdtemp(prefix="shadow-T-1-"), "wt")
        self.addCleanup(shutil.rmtree, os.path.dirname(wt), True)
        with mock.patch.object(shadow, "throwaway", return_value=wt), \
                mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=0)), \
                mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=RuntimeError("home")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            with self.assertRaises(RuntimeError):
                shadow.run("T-1", "/lane", "S", self.VERIFY, "idle")
        self.assertFalse(os.path.exists(os.path.dirname(wt)), "the throwaway folder is removed, not left behind")

    def test_a_throwaway_that_fails_on_a_non_os_error_leaves_no_temp_folder(self):  # T-7853
        import tempfile
        from unittest import mock
        real = _REAL_MKDTEMP
        made = []

        def keep(**kw):
            made.append(real(**kw))
            self.addCleanup(shutil.rmtree, made[-1], True)
            return made[-1]
        with mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=keep), \
                mock.patch("sampo.lanepilot._g", side_effect=RuntimeError("git")):
            with self.assertRaises(RuntimeError):
                shadow.throwaway("/lane", "T-1")
        self.assertEqual(len(made), 1)
        self.assertFalse(os.path.exists(made[0]), "the temp folder is removed, not left behind")

    def test_a_drop_never_invokes_git_on_the_source_repository(self):
        import tempfile
        from unittest import mock
        folder = tempfile.mkdtemp(prefix="shadow-T-1-")
        home = tempfile.mkdtemp(prefix="shadow-home-")
        self.addCleanup(shutil.rmtree, folder, True)
        self.addCleanup(shutil.rmtree, home, True)
        with mock.patch("sampo.lanepilot._g", side_effect=AssertionError("must not modify the source repo")):
            shadow._drop("/lane", os.path.join(folder, "wt"), home)
        self.assertFalse(os.path.exists(folder))
        self.assertFalse(os.path.exists(home))

    def test_the_child_stdout_goes_to_the_watchers_file(self):
        from unittest import mock
        out = object()
        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            shadow.run("T-1", "/lane", "S", self.VERIFY, "idle", out=out)
        self.assertIs(popen.call_args.kwargs["stdout"], out)

    def test_drop_removes_the_temp_home_with_the_tree(self):  # T-7834 review: a removed shadow leaves no temp home behind
        import tempfile
        from unittest import mock
        base = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, base, True)
        home = tempfile.mkdtemp()
        with mock.patch("sampo.lanepilot._g") as g:
            shadow._drop("/lane", os.path.join(base, "wt"), home)
        g.assert_not_called()
        self.assertFalse(os.path.exists(home), "the child's temp home is removed with the tree")
        self.assertFalse(os.path.exists(base), "the tree's folder is removed")


class ShadowGrade(unittest.TestCase):
    def test_the_named_tests_grade_the_tip(self):
        self.assertEqual(shadow.test_modules("python3 plugin/tests/run.py test_cost test_docs -k X"), ["test_cost", "test_docs"])
        self.assertEqual(shadow.test_modules("grep x"), [])


RAN = {"tokens": 4000, "model": {"family": "qwen", "size": "27b"}}  # a row that really ran (T-8197 Dud rule)


class ShadowSequential(unittest.TestCase):
    """T-8991: parity by a sequential probability ratio test: it stops as soon as the evidence decides, either way."""

    def test_sequential_stops_early_on_clear_evidence_either_way(self):
        self.assertEqual(shadow.sprt(0, 2), "reject", "two misses in a row: already decided, long before any fixed count")
        n = next(k for k in range(1, 30) if shadow.sprt(k, k) == "accept")
        self.assertEqual(shadow.sprt(n - 1, n - 1), "continue", "one row fewer was not yet enough")
        self.assertLessEqual(n, 8, "a clean run of matches is accepted within a few rows")

    def test_sequential_keeps_going_on_unclear_evidence(self):
        for matched, n in ((0, 0), (1, 1), (4, 5), (3, 4), (7, 10), (2, 3)):
            self.assertEqual(shadow.sprt(matched, n), "continue", (matched, n))

    def test_sequential_bounds_follow_alpha_and_beta(self):
        # looser error rates decide sooner; tighter ones need more rows
        loose = next(k for k in range(1, 60) if shadow.sprt(k, k, alpha=0.3, beta=0.3) == "accept")
        tight = next(k for k in range(1, 60) if shadow.sprt(k, k, alpha=0.01, beta=0.01) == "accept")
        self.assertLess(loose, tight)

    def test_T12826_the_shadow_keeps_the_numbers_it_started_with(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"FOREMAN_STATE": d}):
            self.assertEqual([shadow.rules_moved(), shadow.rules_moved()], ["", ""])
            with mock.patch.object(shadow, "MATCH_MIN", 3):
                self.assertIn("takes a new name", shadow.rules_moved())

    def test_sequential_refuses_nonsense(self):
        for bad in (dict(matched=3, n=2), dict(matched=-1, n=2), dict(matched=1, n=2, p0=0.9, p1=0.5),
                    dict(matched=1, n=2, p0=0.0), dict(matched=1, n=2, p1=1.0), dict(matched=1, n=2, alpha=0.0),
                    dict(matched=1, n=2, beta=1.0), dict(matched=True, n=2), dict(matched=1.5, n=2)):
            with self.assertRaises(ValueError, msg=bad):
                shadow.sprt(**bad)

    def test_sequential_decides_a_class_rollup_beside_the_fixed_counts(self):
        miss = dict(RAN, graded=True, claude_pass=True, tests_pass=False, **{"class": "docs"})
        hit = dict(miss, tests_pass=True)
        roll = shadow.rollup([miss, miss])
        self.assertFalse(shadow._matched(roll["docs"]))
        self.assertEqual(shadow.decide(roll["docs"]), "reject", "two misses decide now: no fixed count of rows is waited for")
        roll = shadow.rollup([hit] * 8)
        self.assertEqual((shadow.decide(roll["docs"]), shadow._matched(roll["docs"])), ("accept", True))
        self.assertEqual(shadow.decide(shadow.rollup([hit, hit, miss])["docs"]), "continue")
        self.assertEqual(shadow.weekly([hit] * 8 + [dict(hit, week="2026-W49")])[""]["docs"]["sprt"], "accept")

    def test_sequential_stops_only_on_distinct_matching_receipts_in_the_current_week(self):
        from types import SimpleNamespace
        from unittest import mock
        project = SimpleNamespace(dir="/fixture", slug="fixture")
        brief = SimpleNamespace(tier="S", type="FEATURE")
        now = shadow.c.parse_ts("2026-12-18T12:00:00Z")
        miss = dict(RAN, graded=True, claude_pass=True, tests_pass=False, **{"class": "S/feature"},
                   week=shadow.week_of(now.timestamp()))
        first = dict(project=project.slug, task="T-101", ts="2026-12-14T00:00:00Z", data=dict(miss, task="T-101"))
        second = dict(project=project.slug, task="T-102", ts="2026-12-18T12:00:00Z", data=dict(miss, task="T-102"))

        def verdict(*events):
            with mock.patch.object(shadow.c, "clock", return_value=now), \
                    mock.patch.object(shadow.time, "time", return_value=now.timestamp()), \
                    mock.patch.object(shadow.c, "ledger_events", return_value=[first, *events]):
                return shadow.sequential(project, brief, "qwen3:27b")

        self.assertEqual(verdict(second), "reject")
        for bad in (dict(ts="2026-12-13T23:59:59Z"), dict(ts="2026-12-18T12:00:01Z"), dict(ts="bad"),
                    dict(ts=None), dict(task=first["task"]), dict(project="elsewhere"), dict(task=None)):
            with self.subTest(bad=bad):
                invalid = dict(second, **bad)
                self.assertEqual(verdict(invalid), "continue")
                self.assertEqual(verdict(invalid, second), "reject")

    def test_sequential_first_crossing_stops_the_watcher_before_worktree_or_build(self):
        from types import SimpleNamespace
        from unittest import mock
        brief = SimpleNamespace(id="T-900", tier="S", type="FEATURE")
        model = "qwen3:27b"
        picked = dict(who=model, url=None, key_env=None, loopback=False, state="idle")
        def event(task, hit, **fields):
            data = dict(RAN, graded=True, claude_pass=True, tests_pass=hit, week=shadow.week_of(), task=task)
            data["class"] = "S/feature"
            return {"task": task, "ts": shadow.c.now(), "data": dict(data, **fields)}

        for verdict, rows in (("reject", [False, False] + [True] * 8), ("accept", [True] * 6 + [False] * 5)):
            events = [event(str(i), hit) for i, hit in enumerate(rows)]
            with mock.patch.object(shadow, "pick", return_value=picked), mock.patch.object(shadow, "_comparison_base", return_value="base"), \
                    mock.patch("sampo.sandbox.available", return_value=(True, "")), mock.patch.object(shadow, "served_model", return_value=model), \
                    mock.patch.object(shadow.c, "ledger_events", return_value=events), mock.patch.object(shadow, "run") as run, \
                    mock.patch.object(shadow, "skip_log", side_effect=lambda p, b, reason: reason):
                reason = shadow._watch(SimpleNamespace(dir="/fixture"), brief, "unused", "tip", "verify")
                self.assertIn(verdict, reason)
                run.assert_not_called()

        events = [event("A", False), event("A", False), event("B", False, tokens=0), event("C", False, graded=False),
                  event("D", False, week="old"), event("E", False, model={"family": "qwen", "size": "8b"}),
                  event("F", None), event("G", False, **{"class": "S/bug"})]
        with mock.patch.object(shadow.c, "ledger_events", return_value=events):
            self.assertEqual(shadow.sequential(SimpleNamespace(dir="/fixture"), brief, model), "continue")


class Record(unittest.TestCase):
    def test_the_model_is_recorded_as_family_and_size_only(self):
        self.assertEqual(shadow.model_label("qwen3:27b-instruct-q4"), {"family": "qwen", "size": "27b"})
        self.assertEqual(shadow.model_label("llama3.1:8b"), {"family": "llama", "size": "8b"})
        self.assertEqual(shadow.model_label("my-private-finetune"), {"family": "local", "size": ""})

    def test_the_served_model_name_is_read_from_the_first_idle_endpoint(self):
        from unittest import mock
        resp = mock.Mock(read=mock.Mock(return_value=b'{"data": [{"id": "qwen3:27b-instruct-q4"}]}'))
        opener = mock.Mock(return_value=resp)
        name = shadow.served_model(["http://a/v1"], opener=opener)
        self.assertEqual(name, "qwen3:27b-instruct-q4")
        self.assertEqual(shadow.model_label(name), {"family": "qwen", "size": "27b"})
        opener.assert_called_once()
        self.assertTrue(opener.call_args.args[0].endswith("/models"))

    def test_no_endpoint_that_lists_a_model_gives_no_name(self):
        from unittest import mock
        opener = mock.Mock(side_effect=OSError("refused"))
        self.assertEqual(shadow.served_model(["http://a/v1", "http://b/v1"], opener=opener), "")
        self.assertEqual(opener.call_count, 2)

    def test_one_event_carries_every_field_the_criterion_names(self):
        d = shadow.event_data(task="T-1", cls="S/feature", model="qwen3:27b", tests_pass=True, review="approve",
                              wall_s=812.5, tokens=40123, files_overlap=0.5)
        for key in ("task", "class", "model", "tests_pass", "review", "wall_s", "tokens", "files_overlap"):
            self.assertIn(key, d)
        self.assertEqual(d["model"], {"family": "qwen", "size": "27b"})
        self.assertNotIn("qwen3", str(d))  # the model's own name never reaches the event

    def test_the_weekly_rollup_lists_the_classes_a_local_model_matches_claude_on(self):
        rows = [{"class": "S/feature", "tests_pass": True, "claude_pass": True, "graded": True, **RAN}] * 5 + \
               [{"class": "S/bug", "tests_pass": False, "claude_pass": True, "graded": True, **RAN}] * 5  # graded: the grade wrote the verdict (T-7026)
        r = shadow.rollup(rows)
        self.assertEqual(r["S/feature"]["matched"], 5)
        self.assertEqual(r["S/bug"]["matched"], 0)
        self.assertEqual(shadow.matches(rows), ["S/feature"])

    def test_a_brief_type_written_uppercase_rolls_up_with_its_lowercase_class(self):
        # the brief's type is uppercase (S/FEATURE, hooks: brief types); the rows written so and the lowercase ones are one class
        rows = [{"class": "S/FEATURE", "tests_pass": True, "claude_pass": True, "graded": True, **RAN},
                {"class": "S/feature", "tests_pass": False, "claude_pass": True, "graded": True, **RAN}]
        r = shadow.rollup(rows)
        self.assertEqual(sorted(r), ["S/feature"])
        self.assertEqual((r["S/feature"]["n"], r["S/feature"]["matched"]), (2, 1))

    def test_a_row_without_a_measured_claude_verdict_is_no_match_figure(self):
        rows = [{"class": "S/feature", "tests_pass": True, "claude_pass": None, **RAN}] * 5 + \
               [{"class": "S/feature", "tests_pass": False, "claude_pass": True, "graded": True, **RAN}] * 5
        r = shadow.rollup(rows)
        self.assertEqual(r["S/feature"]["n"], 5)  # the unmeasured rows never count as agreeing with Claude
        self.assertEqual(r["S/feature"]["matched"], 0)

    def test_a_row_written_before_the_grade_was_recorded_is_no_match_figure(self):
        rows = [{"class": "S/feature", "tests_pass": True, "claude_pass": True}] * 5  # the old default: no graded field
        self.assertEqual(shadow.rollup(rows), {})
        self.assertEqual(shadow.matches(rows), [])

    def test_the_rollup_counts_failures_and_reworks_with_their_causes(self):
        rows = [{"class": "S/feature", "tests_pass": False, "claude_pass": True, "graded": True, "why": "timeout", "review": "changes needed", **RAN},
                {"class": "S/feature", "tests_pass": False, "claude_pass": True, "graded": True, "why": "", "review": "ok", **RAN},
                {"class": "S/feature", "tests_pass": True, "claude_pass": True, "graded": True, "why": "", "review": "changes needed", **RAN}]
        s = shadow.rollup(rows)["S/feature"]
        self.assertEqual(s["failed"], 2)
        self.assertEqual(s["reworked"], 2)
        self.assertEqual(s["causes"], {"timeout": 1, "tests fail": 1})

    def test_the_event_keeps_claude_unmeasured_as_none(self):
        d = shadow.event_data(task="T-1", cls="S/feature", model="qwen3:27b", tests_pass=True, review="ok",
                              wall_s=1, tokens=0, files_overlap=0)
        self.assertIsNone(d["claude_pass"])
        self.assertFalse(d["graded"])

    def test_the_weekly_rollup_keys_each_week_apart(self):
        rows = [{"class": "S/feature", "tests_pass": True, "claude_pass": True, "graded": True, "week": "2026-W47", **RAN}] * 5 + \
               [{"class": "S/feature", "tests_pass": False, "claude_pass": True, "graded": True, "week": "2026-W48", **RAN}] * 5
        w = shadow.weekly(rows)
        self.assertEqual(list(w), ["2026-W47", "2026-W48"])
        self.assertEqual(w["2026-W47"]["S/feature"]["rate"], 1.0)
        self.assertEqual(w["2026-W48"]["S/feature"]["rate"], 0.0)

    def test_the_weekly_rollup_says_which_classes_match_in_each_week(self):
        good = [{"class": "S/feature", "tests_pass": True, "claude_pass": True, "graded": True, "week": "2026-W47", **RAN}] * 5
        bad = [{"class": "S/feature", "tests_pass": False, "claude_pass": True, "graded": True, "week": "2026-W48", **RAN}] * 5
        w = shadow.weekly(good + bad)
        self.assertTrue(w["2026-W47"]["S/feature"]["match"])
        self.assertFalse(w["2026-W48"]["S/feature"]["match"])

    def test_the_shadow_text_with_no_rows_is_one_sentence_and_with_rows_lists_each_model(self):
        from sampo import cost
        self.assertIn("No shadow build has finished yet", cost.shadow_text({"rows": 0, "per_model": {}, "weekly": {}, "matches": []}))
        rows = [{"class": "S/FEATURE", "tests_pass": True, "claude_pass": True, "graded": True, **RAN}]
        text = cost.shadow_text({"rows": 1, "per_model": shadow.per_model(rows), "weekly": {}, "matches": []})
        self.assertIn("qwen 27b", text)
        self.assertNotIn("landed 0", text)  # a shadow is never merged: no row prints a landed figure
        self.assertIn("matches Claude (5+ builds, 80%+ agree): none yet", text)

    def test_one_matching_model_does_not_lose_its_verdict_when_a_second_disagrees(self):
        yes = dict(RAN, tests_pass=True, claude_pass=True, graded=True, week="2026-W47", **{"class": "S/feature"})
        second = dict(yes, model={"family": "qwen", "size": "8b"})
        mixed = [yes] * 5 + [dict(second, tests_pass=False)] * 5
        self.assertEqual(shadow.matches(mixed), ["S/feature"])
        self.assertTrue(shadow.weekly(mixed)["2026-W47"]["S/feature"]["match"])
        pooled = [yes] * 3 + [second] * 3
        self.assertEqual(shadow.matches(pooled), [])
        self.assertFalse(shadow.weekly(pooled)["2026-W47"]["S/feature"]["match"])

    def test_malformed_records_and_rounding_never_create_a_match(self):
        from unittest import mock
        good = dict(RAN, tests_pass=True, claude_pass=True, graded=True, **{"class": "S/feature"})
        with mock.patch.object(shadow.c, "ledger_events", return_value=[{"data": x} for x in (None, "oops", good)]):
            self.assertEqual(shadow.parity_rows("fixture"), [good])
        for invalid in ({"tokens": "?"}, {"model": "family"}, {"claude_pass": "false"}, {"tests_pass": 1}):
            self.assertEqual(shadow.matches([dict(good, **invalid)] * 5), [])
        # 803/1004 rounds to 0.800 but falls short of 80%.
        self.assertEqual(shadow.matches([good] * 803 + [dict(good, tests_pass=False)] * 201), [])

    def test_a_27b_row_and_an_8b_row_never_pool(self):
        rows = [{"class": "S/feature", "tests_pass": True, "claude_pass": True, "graded": True, **RAN}] * 5 \
            + [{"class": "S/feature", "tests_pass": False, "claude_pass": True, "graded": True, "tokens": 4000, "model": {"family": "llama", "size": "8b"}}] * 5
        pm = shadow.per_model(rows)
        self.assertEqual(pm["qwen 27b"]["S/feature"]["rate"], 1.0)
        self.assertEqual(pm["llama 8b"]["S/feature"]["rate"], 0.0)


class ShadowReview(unittest.TestCase):
    """The shadow's review verdict comes from the local reviewer on its diff, '' when none settles it (T-3117)."""

    def test_the_local_reviewer_verdict_is_the_review(self):
        from types import SimpleNamespace
        from unittest import mock
        b = SimpleNamespace(id="T-1")
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="+x\n")), \
                mock.patch("sampo.lanepilot.local_review", return_value=("ok", [])):
            self.assertEqual(shadow.review(b, "/wt", "abc"), "ok")
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="+x\n")), \
                mock.patch("sampo.lanepilot.local_review", return_value=(None, [])):
            self.assertEqual(shadow.review(b, "/wt", "abc"), "")

    def test_a_failing_reviewer_gives_no_verdict(self):
        from types import SimpleNamespace
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="+x\n")), \
                mock.patch("sampo.lanepilot.local_review", side_effect=OSError("down")):
            self.assertEqual(shadow.review(SimpleNamespace(id="T-1"), "/wt", "abc"), "")


class Launch(unittest.TestCase):
    """The shadow is started from the pilot's accept, never waited on, and a skip is logged with its reason (T-3117)."""
    VERIFY = "python3 plugin/tests/run.py test_local_shadow -k Record"

    def lane(self):
        from types import SimpleNamespace
        return SimpleNamespace(id="T-1", tier="S", type="FEATURE", verify_cmds=lambda: [(1, self.VERIFY)])

    def test_automatic_launch_never_waits_for_discovery_or_claims_a_slot_in_the_lane(self):
        from unittest import mock
        with mock.patch("sampo.budget.turned_down", return_value=""), \
                mock.patch.object(shadow, "pick", side_effect=AssertionError("blocking discovery")), \
                mock.patch.object(shadow, "_duty_claim", side_effect=AssertionError("premature claim")), \
                mock.patch.object(shadow.os, "fork", return_value=1234) as fork:
            self.assertEqual(shadow.launch("P", self.lane(), "/main", "abc"), "")
            fork.assert_called_once_with()

    def test_automatic_watcher_probes_once_and_never_builds_on_busy_or_unreserved_loopback(self):
        from unittest import mock
        for state, reason in (("busy", "skipped: busy"), ("idle", "skipped: duty cap")):
            with self.subTest(state=state), mock.patch.object(shadow, "skip_log") as log, \
                    mock.patch.object(shadow, "pick", return_value=dict(state=state, loopback=True)) as pick, \
                    mock.patch.object(shadow, "_duty_claim", return_value=(0, reason, None)) as claim, \
                    mock.patch.object(shadow, "_watch_build") as build:
                lane = self.lane()
                shadow._watch("P", lane, "/main", "abc", self.VERIFY, discover=True)
                log.assert_called_once_with("P", lane, reason)
                pick.assert_called_once_with()
                self.assertEqual(claim.call_count, int(state == "idle"))
                build.assert_not_called()

    def test_automatic_watcher_only_reserves_loopback_and_closes_it_on_error(self):
        from unittest import mock
        for loop in (False, True):
            chosen = dict(state="idle", loopback=loop)
            with self.subTest(loop=loop), mock.patch.object(shadow, "pick", return_value=chosen) as pick, \
                    mock.patch.object(shadow, "_duty_claim", return_value=(50, "", 10)) as claim, \
                    mock.patch.object(shadow, "_duty_close") as close, \
                    mock.patch.object(shadow, "_watch_build", side_effect=OSError("failed")) as build:
                with self.assertRaises(OSError):
                    shadow._watch("P", self.lane(), "/main", "abc", self.VERIFY, discover=True)
                pick.assert_called_once_with()
                self.assertEqual((claim.call_count, close.call_count), (int(loop), int(loop)))
                self.assertEqual(build.call_args.args[5], 50 if loop else shadow.DEADLINE_S)
                self.assertEqual(build.call_args.kwargs, {"loop": loop, "picked": chosen})

    def test_a_busy_server_logs_the_skip_and_forks_nothing(self):
        from unittest import mock
        with mock.patch.object(shadow.c, "log_event") as ev, \
                mock.patch.object(shadow.os, "fork", side_effect=AssertionError("no watcher")):
            self.assertEqual(shadow.launch("P", self.lane(), "/main", "abc", server="busy"), "skipped: busy")
        ev.assert_called_once_with("P", "local_build_skipped", task="T-1",
                                   data={"reason": "skipped: busy", "class": "S/FEATURE"})

    def test_a_shadow_the_payback_meter_turned_down_forks_nothing_and_says_why(self):  # T-8996
        from unittest import mock
        why = "shadow_lanes turned down to its cheapest setting (no shadow builds): payback $-1.00 over 14 days"
        with mock.patch("sampo.budget.turned_down", return_value=why) as td, \
                mock.patch.object(shadow.c, "log_event") as ev, \
                mock.patch.object(shadow.os, "fork", side_effect=AssertionError("no watcher")):
            self.assertEqual(shadow.launch("P", self.lane(), "/main", "abc", server="idle"), why)
        td.assert_called_once_with("shadow_lanes", "P")
        ev.assert_called_once_with("P", "local_build_skipped", task="T-1", data={"reason": why, "class": "S/FEATURE"})

    def test_the_accepted_lane_reaches_the_launch_with_its_tip(self):
        from unittest import mock
        from sampo import lanepilot
        lane = self.lane()
        with mock.patch.object(shadow, "launch") as la, mock.patch.object(lanepilot, "_tip", return_value="abc"):
            lanepilot._shadow("P", lane, "/main")
        la.assert_called_once_with("P", lane, "/main", "abc")

    def test_a_failing_launch_never_reaches_the_lane(self):
        from unittest import mock
        from sampo import lanepilot
        with mock.patch.object(shadow, "launch", side_effect=OSError("fork")), mock.patch.object(lanepilot, "_tip"):
            lanepilot._shadow("P", self.lane(), "/main")  # no raise: the verdict stands

    def test_a_hostile_task_id_stays_in_its_own_temp_folder(self):
        from unittest import mock
        with mock.patch.object(shadow.tempfile, "mkdtemp", return_value="/tmp/shadow-x") as md, \
                mock.patch.object(shadow, "_isolated_clone") as clone:
            path = shadow.throwaway("/main", "../../etc/T-1", "abc")
        prefix = md.call_args.kwargs["prefix"]
        self.assertNotIn("/", prefix)
        self.assertNotIn("..", prefix)
        self.assertEqual(path, "/tmp/shadow-x/wt")
        clone.assert_called_once_with(path, [("/main", "abc")])

    def test_a_build_that_made_no_commit_fails_the_grade(self):
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="abc\n")) as g, \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no test run")):
            self.assertEqual(shadow.grade("/wt", self.VERIFY, "abc"), (False, "no commit"))
        self.assertEqual(g.call_count, 1)

    def test_verification_never_retries_without_the_sandbox_or_treats_setup_errors_as_a_grade(self):
        from sampo import sandbox
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="def\n", returncode=0)), \
                mock.patch.object(shadow, "lane_tests", return_value=True), \
                mock.patch.object(shadow, "throwaway", return_value="/clean"), mock.patch.object(shadow, "_drop"), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no plain command")), \
                mock.patch.object(sandbox, "run", side_effect=sandbox.Unavailable("unavailable")) as runner:
            self.assertEqual(shadow.grade("/wt", self.VERIFY, "abc"), (False, "sandbox unavailable"))
            self.assertIsNone(shadow.claude_grade("/wt", self.VERIFY, "abc"))
            self.assertEqual(runner.call_count, 2)
            runner.side_effect = subprocess.TimeoutExpired("test", 1)
            self.assertIsNone(shadow.claude_grade("/wt", self.VERIFY, "abc"))
            runner.side_effect = None
            runner.return_value = mock.Mock(returncode=1)
            self.assertIsNone(shadow.claude_grade("/wt", self.VERIFY, "abc"))

    def test_reference_grade_can_distinguish_a_failed_test_from_a_failed_namespace(self):
        from pathlib import Path
        from sampo import sandbox
        from unittest import mock
        if not sandbox.available()[0]:
            self.skipTest("requires a local job sandbox")
        with tempfile.TemporaryDirectory() as root, mock.patch.object(shadow, "lane_tests", return_value=True):
            path = Path(root) / "plugin/tests/run.py"
            path.parent.mkdir(parents=True)
            (path.parent / "test_local_shadow.py").touch()
            for rc, status in ((1, "FAILED (1 classes: test_local_shadow.Record)"), (0, "OK")):
                summary = f"Ran 1 tests in 0.1s (1 jobs, 1 at a time)\n\n{status}"
                path.write_text(f"import sys\nprint({summary!r}, file=sys.stderr)\nraise SystemExit({rc})\n")
                self.assertEqual(shadow._run_named(root, self.VERIFY, "tip"), (not rc, ""))

    def test_no_test_evidence_is_neither_success_nor_failure(self):
        from pathlib import Path
        from sampo import sandbox
        from unittest import mock
        if not sandbox.available()[0]:
            self.skipTest("requires a local job sandbox")
        with tempfile.TemporaryDirectory() as root, mock.patch.object(shadow, "lane_tests", return_value=True):
            path = Path(root) / "plugin/tests/run.py"
            path.parent.mkdir(parents=True)
            (path.parent / "test_local_shadow.py").touch()
            for rc, summary in ((0, ""), (1, "NO TESTS RAN"), (1, "Ran 0 tests in 0.1s (1 jobs)\n\nFAILED (1 classes)"),
                                (0, "Ran 2 tests in 0.1s (1 jobs)\n\nINCOMPLETE (stopped at its deadline)")):
                path.write_text(f"import sys\nprint({summary!r}, file=sys.stderr)\nraise SystemExit({rc})\n")
                with self.subTest(rc=rc, summary=summary):
                    self.assertEqual(shadow._run_named(root, self.VERIFY, "tip"), (False, "unmeasured test run"))

    def test_a_build_reads_no_credentials_and_writes_only_its_clone_and_home(self):
        """T-14881: what the build's own process may do, by absolute path, with a sandbox of its own still possible inside."""
        import json
        from pathlib import Path
        from sampo import sandbox
        if not sandbox.available()[0]:
            self.skipTest("requires a local job sandbox")
        base = tempfile.mkdtemp(prefix="walled-", dir=os.path.expanduser("~/.cache"))  # not /tmp: a job has its own there
        self.addCleanup(shutil.rmtree, base, True)
        real, wt, home, other = (os.path.join(base, x) for x in ("real", "wt", "home", "other"))
        for d in (os.path.join(real, ".ssh"), wt, home, other):
            os.makedirs(d)
        Path(real, ".ssh", "id").write_text("secret")
        hidden = (".codex/auth.json", ".claude.json", ".claude/projects/p/t.jsonl", ".claude/foreman/state/x", "second/login.json",
                  ".gradle/gradle.properties", ".claude.json.tmp.7.a8", ".copilot/x", ".hermes/x", ".config/anthropic/x",
                  ".config/tailscale/x", ".cache/claude-ops/x")
        for x in hidden:
            Path(real, x).parent.mkdir(parents=True, exist_ok=True)
            Path(real, x).write_text("secret")
        plugin = Path(real, ".claude/foreman/plugin")  # where an installed Sampo lies: its code stays readable
        plugin.mkdir()
        (plugin / "code").write_text("code")
        subprocess.run(["git", "init", "-q", wt], check=True)
        code = ("import json, os, subprocess, sys\n"
                "base, got = sys.argv[1], {}\n"
                "def can(name, f):\n"
                "    try:\n        f(); got[name] = True\n"
                "    except OSError:\n        got[name] = False\n"
                "def text(p):\n"
                "    if not open(p).read(): raise OSError('empty')\n"
                "can('secret', lambda: text(base + '/real/.ssh/id'))\n"
                "can('plugin', lambda: text(base + '/real/.claude/foreman/plugin/code'))\n"
                "for x in sys.argv[2:]:\n"
                "    can(x, lambda: text(f'{base}/real/{x}'))\n"
                "for d in ('other', 'wt', 'home'):\n"
                "    can(d, lambda: open(f'{base}/{d}/new', 'w').close())\n"
                "can('commit', lambda: subprocess.run(['git', '-C', base + '/wt', 'add', 'new'], check=True))\n"
                "got['nested'] = subprocess.run(['bwrap', '--unshare-all', '--ro-bind', '/', '/', 'true']).returncode == 0\n"
                "print(json.dumps(got))\n")
        from sampo import accounts
        with mock.patch.dict(os.environ, {"HOME": real}), mock.patch.object(shadow.c, "PLUGIN_ROOT", str(plugin)), \
                mock.patch.object(accounts, "accounts", return_value=[{"name": "b", "config_dir": os.path.join(real, "second")}]):
            cmd = shadow._walled([sys.executable, "-c", code, base, *hidden], wt, home)
            with self.assertRaises(ValueError):
                shadow._walled(["true"], os.path.join(real, ".codex"), home)
        r = subprocess.run(cmd, cwd=wt, env=shadow._home_env(home), capture_output=True, text=True, timeout=50)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {"secret": False, "plugin": True, **dict.fromkeys(hidden, False), "other": False,
                                                "wt": True, "home": True, "commit": True, "nested": True})

    def test_a_clone_with_a_planted_git_pointer_is_not_graded(self):
        """T-14881 review: commondir makes plain git take a config the build wrote, so no git runs in such a clone."""
        with tempfile.TemporaryDirectory() as wt:
            subprocess.run(["git", "init", "-q", wt], check=True)
            self.assertEqual(shadow._pointers(wt), "")
            for name in ("commondir", "gitdir"):
                at = os.path.join(wt, ".git", name)
                with open(at, "w") as f:
                    f.write("/elsewhere\n")
                self.assertIn("pointer", shadow._pointers(wt), name)
                os.remove(at)

    def test_the_named_tests_run_in_the_shadow_tree_with_a_clean_environment(self):
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="def\n", returncode=0)), \
                mock.patch.object(shadow, "throwaway", return_value="/clean") as clean, mock.patch.object(shadow, "_drop") as drop, \
                mock.patch("sampo.sandbox.run", return_value=mock.Mock(returncode=71)) as po:
            self.assertEqual(shadow.grade("/wt", self.VERIFY, "abc"), (True, ""))
        argv = po.call_args.args[0]
        self.assertEqual(argv[-4:], ["plugin/tests/run.py", "test_local_shadow", "-k", "Record"])
        self.assertFalse(po.call_args.kwargs["fallback"])
        self.assertEqual(po.call_args.kwargs["net"], "off")
        self.assertEqual(po.call_args.kwargs["timeout"], shadow.GRADE_S)
        clean.assert_called_once_with("/wt", "grade", "def", reference=("/wt", "abc"))
        self.assertEqual(po.call_args.kwargs["cwd"], "/clean")
        drop.assert_called_once_with("/wt", "/clean")
        self.assertTrue(po.call_args.kwargs["start_new_session"])
        self.assertLessEqual(set(po.call_args.kwargs["env"]), {"PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "XDG_CONFIG_HOME",
                                                               "XDG_CACHE_HOME", "XDG_DATA_HOME"})
        self.assertNotEqual(po.call_args.kwargs["env"]["HOME"], os.environ.get("HOME"))  # the build's tests never see the user's home

    def test_a_parity_row_reads_back_from_the_ledger(self):
        from unittest import mock
        ev = [{"event": "local_build_parity", "data": {"class": "S/FEATURE", "tests_pass": True}}]
        with mock.patch.object(shadow.c, "ledger_events", return_value=ev) as le:
            self.assertEqual(shadow.parity_rows("P"), [{"class": "S/FEATURE", "tests_pass": True}])
        self.assertEqual(le.call_args.kwargs["kinds"], ["local_build_parity"])


class MeasuredShadow(unittest.TestCase):
    def lane(self, tier, *checks):
        from types import SimpleNamespace
        return SimpleNamespace(id="T-1", tier=tier, type="FIX", verify_cmds=lambda: enumerate(checks))

    def test_expanded_tiers_require_exact_opt_in_and_remain_subject_to_budget_and_server(self):
        from unittest import mock
        verify = "python3 plugin/tests/run.py test_example"
        with mock.patch.object(shadow.c, "log_event"), mock.patch.object(shadow, "pick") as pick, \
                mock.patch.object(shadow.os, "fork", side_effect=AssertionError("no watcher")), \
                mock.patch("sampo.budget.turned_down", return_value="held") as held, \
                mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": ""}):
            for tier in ("M", "L"):
                b = self.lane(tier, verify)
                for value in ("", "0", "yes"):
                    os.environ["FOREMAN_SHADOW_MEASURE"] = value
                    self.assertEqual(shadow.launch("P", b, "/main", "tip"), "not an S task")
                os.environ["FOREMAN_SHADOW_MEASURE"] = "1"
                self.assertEqual(shadow.launch("P", b, "/main", "tip"), "held")
                self.assertEqual(shadow.run("T-1", "/main", tier, verify, "busy"), (None, "skipped: busy"))
            self.assertEqual(held.call_count, 2)
            self.assertEqual(shadow.launch("P", self.lane("XL", verify), "/main", "tip"), "not an S task")
            os.environ["FOREMAN_NO_BACKGROUND"] = "1"
            self.assertEqual(shadow.launch("P", b, "/main", "tip"), "not an S task")
            pick.assert_not_called()

    def test_later_named_checks_and_unittest_selectors_are_opt_in_only(self):
        from unittest import mock
        named = "python3 plugin/tests/run.py test_example.Example -k test_result"
        b = self.lane("S", "grep ok a", named)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_SHADOW_MEASURE": ""}), \
                mock.patch.object(shadow.c, "log_event"), mock.patch.object(shadow.os, "fork") as fork:
            self.assertEqual(shadow.launch("P", b, "/main", "tip", server="busy"), "its command selects no test class")
            os.environ["FOREMAN_SHADOW_MEASURE"] = "1"
            self.assertEqual(shadow.launch("P", b, "/main", "tip", server="busy"), "skipped: busy")
            self.assertEqual(shadow._verification(b), named)
            cmd = "python3 -m unittest plugin.tests.test_example.Example.test_result"
            self.assertEqual(shadow._verification(self.lane("S", cmd)),
                             "python3 plugin/tests/run.py test_example.Example.test_result")
            fork.assert_not_called()

    def test_larger_lane_still_needs_an_idle_duty_slot_and_uses_one_grader(self):
        from unittest import mock
        named = "python3 plugin/tests/run.py test_example -j 24"
        b = self.lane("L", named)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_SHADOW_MEASURE": "1"}), \
                mock.patch.object(shadow.c, "log_event"), mock.patch("sampo.budget.turned_down", return_value=""), \
                mock.patch.object(shadow, "_duty_claim", side_effect=[(0, "busy", None), (60, "", 1)]), \
                mock.patch.object(shadow.os, "fork", return_value=42) as fork:
            self.assertEqual(shadow.launch("P", b, "/main", "tip", server="idle"), "busy")
            fork.assert_not_called()
            self.assertEqual(shadow.launch("P", b, "/main", "tip", server="idle"), "")
            fork.assert_called_once_with()
            self.assertEqual(shadow._named_args(named)[0], ["test_example", "-j", "1"])

    def test_no_named_check_means_no_discovery_or_unbounded_test_run(self):
        from unittest import mock
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_SHADOW_MEASURE": "1"}), \
                mock.patch.object(shadow.c, "log_event"), mock.patch.object(shadow, "pick", return_value={"state": "busy"}) as pick, \
                mock.patch.object(shadow.os, "fork", side_effect=AssertionError("no watcher")):
            for cmd in ("python3 plugin/tests/run.py -k test_name", "python3 plugin/tests/run.py && echo test_name",
                        "python3 plugin/tests/run.py test_example --help", "python3 -m unittest discover",
                        "echo plugin/tests/run.py test_example", "python3 -m unittest ../test_name.py"):
                with self.subTest(cmd=cmd):
                    self.assertEqual(shadow.launch("P", self.lane("S", cmd), "/main", "tip"),
                                     "its command selects no test class")
            pick.assert_not_called()


class SkipStartsNothing(unittest.TestCase):
    """T-8618. Ineligible comparisons must be cheap even before picking a model."""
    lane, VERIFY = Launch.lane, Launch.VERIFY

    def test_ineligible_lanes_and_missing_tools_neither_probe_nor_claim_a_slot(self):
        from unittest import mock
        for tier, tool, expected in (("M", "unused", "not an S task"), ("S", None, "skipped: no timeout or nice")):
            lane = self.lane()
            lane.tier = tier
            with self.subTest(tier=tier), mock.patch.object(shadow.shutil, "which", return_value=tool), \
                    mock.patch.object(shadow, "pick", side_effect=AssertionError("unexpected model probe")), \
                    mock.patch.object(shadow, "_duty_claim", side_effect=AssertionError("unexpected reservation")), \
                    mock.patch.object(shadow.os, "fork", side_effect=AssertionError("unexpected watcher")), \
                    mock.patch.object(shadow.c, "log_event") as event:
                self.assertEqual(shadow.launch("P", lane, "/main", "abc"), expected)
                event.assert_called_once_with("P", "local_build_skipped", task="T-1",
                                              data={"reason": expected, "class": tier + "/FEATURE"})

    def test_negative_payback_stops_before_server_discovery(self):
        from unittest import mock
        with mock.patch("sampo.budget.turned_down", return_value="held"), \
                mock.patch.object(shadow, "pick", side_effect=AssertionError("unexpected model probe")), \
                mock.patch.object(shadow.c, "log_event"):
            self.assertEqual(shadow.launch("P", self.lane(), "/main", "abc"), "held")

    def test_failed_relay_opens_no_output_and_does_not_probe_or_launch_the_keyed_model(self):
        from unittest import mock
        picked = dict(state="idle", loopback=False, key_env="FIXTURE_KEY", who="fixture", url="https://test.invalid")
        with mock.patch.object(shadow, "pick", return_value=picked), mock.patch("sampo.sandbox.available", return_value=(True, "")), \
                mock.patch.object(shadow, "_comparison_base", return_value="base"), \
                mock.patch("sampo.models.secret", return_value="fixture"), mock.patch.object(shadow, "relay", side_effect=OSError), \
                mock.patch.object(shadow, "served_model", side_effect=AssertionError("no direct call")), \
                mock.patch.object(shadow.tempfile, "mkstemp", side_effect=AssertionError("no output")), \
                mock.patch.object(shadow, "run", side_effect=AssertionError("no build")), \
                mock.patch.object(shadow.c, "log_event") as events:
            shadow._watch_build("P", self.lane(), "/main", "tip", self.VERIFY, 20, 0)
        self.assertEqual(events.call_args.kwargs["data"]["reason"], shadow.KEYED_SKIP)


class GradeTrust(unittest.TestCase):
    """The grade runs the lane's own runner and tests (from the lane's commit), never the build's edits to them (review)."""
    VERIFY = "python3 plugin/tests/run.py test_local_shadow -k Record"

    def test_the_lane_tests_are_put_back_from_the_tip_before_the_run(self):
        import tempfile
        from unittest import mock
        wt = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, wt, True)
        os.makedirs(os.path.join(wt, "plugin", "tests"))
        with open(os.path.join(wt, "plugin", "tests", "edited.py"), "w") as fh:
            fh.write("x = 1\n")
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=0)) as g:
            self.assertTrue(shadow.lane_tests(wt, "abc"))
        self.assertFalse(os.path.exists(os.path.join(wt, "plugin", "tests", "edited.py")))
        self.assertEqual(g.call_args.args, (wt, "checkout", "abc", "--", "plugin/tests"))

    def test_a_symlinked_plugin_is_unlinked_never_followed_out_of_the_tree(self):
        import tempfile
        from unittest import mock
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        outside = os.path.join(root, "outside")
        os.makedirs(os.path.join(outside, "tests"))
        with open(os.path.join(outside, "tests", "keep.py"), "w") as fh:
            fh.write("x = 1\n")
        wt = os.path.join(root, "wt")
        os.makedirs(wt)
        os.symlink(outside, os.path.join(wt, "plugin"))  # the build committed plugin as a link to a real folder
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=0)):
            shadow.lane_tests(wt, "abc")
        self.assertTrue(os.path.exists(os.path.join(outside, "tests", "keep.py")))  # the folder outside is untouched

    def test_a_symlinked_tests_folder_is_unlinked_never_followed(self):
        import tempfile
        from unittest import mock
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        outside = os.path.join(root, "outside")
        os.makedirs(outside)
        with open(os.path.join(outside, "keep.py"), "w") as fh:
            fh.write("x = 1\n")
        wt = os.path.join(root, "wt")
        os.makedirs(os.path.join(wt, "plugin"))
        os.symlink(outside, os.path.join(wt, "plugin", "tests"))
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=0)):
            shadow.lane_tests(wt, "abc")
        self.assertTrue(os.path.exists(os.path.join(outside, "keep.py")))
        self.assertFalse(os.path.lexists(os.path.join(wt, "plugin", "tests")))

    def test_a_build_whose_tests_cannot_be_restored_is_not_graded(self):
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", side_effect=[mock.Mock(stdout="def\n", returncode=0),
                                                           mock.Mock(returncode=1, stdout="")]), \
                mock.patch.object(shadow, "throwaway", return_value="/clean"), mock.patch.object(shadow, "_drop"), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no test run")):
            self.assertEqual(shadow.grade("/wt", self.VERIFY, "abc"), (False, "tests not restored"))

    def test_an_unreadable_claude_tip_is_no_verdict_and_no_test_run(self):
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=1, stdout="", stderr="fatal: bad revision")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no test run")):
            self.assertIsNone(shadow.claude_grade("/wt", self.VERIFY, "abc"))


class Tokens(unittest.TestCase):
    """The tokens of a shadow are the child's own tokens event, read from its output file's tail (review: never a 0)."""

    def write(self, text):
        import tempfile
        fd, path = tempfile.mkstemp()
        with os.fdopen(fd, "w") as fh:
            fh.write(text)
        self.addCleanup(os.remove, path)
        return path

    def test_the_last_tokens_event_counts_in_plus_out(self):
        path = self.write('{"event": "tokens", "total_in": 100, "total_out": 20}\n'
                          'plain text line\n{"event": "step"}\n'
                          '{"event": "tokens", "total_in": 4000, "total_out": 500}\n')
        self.assertEqual(shadow.tokens_used(path), 4500)

    def test_a_torn_or_invalid_trailer_does_not_erase_measured_tokens(self):
        path = self.write('{"event":"tokens","total_in":5,"total_out":10}\n'
                          '{"event":"tokens","total_out":false}\n{"event":')
        self.assertEqual(shadow.tokens_used(path), 15)

    def test_no_tokens_event_or_a_missing_file_counts_zero(self):
        self.assertEqual(shadow.tokens_used(self.write('{"event": "closed"}\n')), 0)
        self.assertEqual(shadow.tokens_used("/no/such/file"), 0)

    def test_a_bad_count_is_zero_not_a_crash(self):
        path = self.write('{"event": "tokens", "total_in": "many", "total_out": true}\n')
        self.assertEqual(shadow.tokens_used(path), 0)


class Comparison(unittest.TestCase):
    """Two implementations of one base. The accepted reference supplies the tests, never the starting answer."""
    verify = "python3 plugin/tests/run.py test_example"

    def setUp(self):
        from pathlib import Path
        from types import SimpleNamespace
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo, True)
        self.root = Path(self.repo)
        self.b = SimpleNamespace(id="T-1", tier="S", type="FIX", meta={})
        self.git("init", "-q", "-b", "trunk")
        (self.root / "answer").write_text("broken")
        (self.root / "plugin/tests").mkdir(parents=True)
        (self.root / "plugin/tests/run.py").write_text("raise SystemExit(1)")
        (self.root / "plugin/tests/test_example.py").touch()
        self.base = self.commit(self.repo)
        self.git("checkout", "-q", "-b", "proposal")
        (self.root / "answer").write_text("reference")
        (self.root / "plugin/tests/run.py").write_text(
            "from pathlib import Path\nassert Path('answer').read_text() != 'broken'\n"
            "assert not Path('builder-only').exists()\nassert not Path('test-leftover').exists()\n"
            "Path('test-leftover').write_text('temporary')\n"
            "import sys\nprint('Ran 1 tests in 0.1s (1 jobs, 1 at a time)\\n\\nOK', file=sys.stderr)\n")
        self.tip = self.commit(self.repo)
        self.git("checkout", "-q", "trunk")
        self.profile = dict(who="stub", state="idle", url=None, key_env=None, loopback=False)

    def git(self, *args, path=None):
        return subprocess.check_output(["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                                        *args], cwd=path or self.repo, text=True).strip()

    def commit(self, path):
        self.git("add", ".", path=path)
        self.git("commit", "-qm", "fixture", path=path)
        return self.git("rev-parse", "HEAD", path=path)

    def test_build_clone_has_private_config_refs_and_objects_and_cannot_read_the_solution(self):
        from pathlib import Path
        self.git("config", "fixture.setting", "parent")
        config = (self.root / ".git/config").read_bytes()
        refs = self.git("show-ref")
        worktrees = self.git("worktree", "list", "--porcelain")
        wt = shadow.throwaway(self.repo, "T-1", self.base)
        try:
            self.assertTrue(Path(wt, ".git").is_dir())
            self.assertFalse(Path(wt, ".git/objects/info/alternates").exists())
            self.assertNotIn("alternate:", self.git("count-objects", "-v", path=wt))
            self.assertEqual(self.git("remote", path=wt), "")
            self.assertEqual(self.git("rev-parse", "HEAD", path=wt), self.base)
            self.assertNotEqual(subprocess.run(["git", "-C", wt, "cat-file", "-e", self.tip],
                                               capture_output=True).returncode, 0)
            self.assertEqual(self.git("worktree", "list", "--porcelain"), worktrees)
            self.git("config", "fixture.setting", "child", path=wt)
            self.git("branch", "private", path=wt)
            Path(wt, "answer").write_text("new work")
            own = self.commit(wt)
            self.assertNotEqual(subprocess.run(["git", "-C", self.repo, "cat-file", "-e", own],
                                               capture_output=True).returncode, 0)
            self.assertEqual((self.root / "answer").read_text(), "broken")
        finally:
            shadow._drop(self.repo, wt)
        self.assertFalse(os.path.exists(os.path.dirname(wt)))
        self.assertEqual((self.root / ".git/config").read_bytes(), config)
        self.assertEqual(self.git("show-ref"), refs)
        self.assertEqual(self.git("worktree", "list", "--porcelain"), worktrees)

    def test_grade_imports_the_reference_tests_only_after_the_clone_has_committed(self):
        from pathlib import Path
        from unittest import mock
        wt = shadow.throwaway(self.repo, "T-1", self.base)
        self.addCleanup(shadow._drop, self.repo, wt)
        Path(wt, "answer").write_text("candidate")
        Path(wt, "plugin/tests/run.py").write_text("candidate test")
        self.commit(wt)
        Path(wt, "uncommitted").touch()

        def inspect(clean, verify, tip):
            self.assertEqual(Path(clean, "answer").read_text(), "candidate")
            self.assertFalse(Path(clean, "uncommitted").exists())
            self.assertFalse(Path(clean, ".git/objects/info/alternates").exists())
            self.assertTrue(shadow.lane_tests(clean, tip))
            expected = self.git("show", self.tip + ":plugin/tests/run.py")
            self.assertEqual(Path(clean, "plugin/tests/run.py").read_text().strip(), expected)
            return True, ""

        with mock.patch.object(shadow, "_run_named", side_effect=inspect) as check:
            self.assertEqual(shadow.grade(wt, self.verify, self.tip, base=self.base, reference=self.repo), (True, ""))
        self.assertFalse(os.path.exists(check.call_args.args[0]))
        self.assertEqual(Path(wt, "plugin/tests/run.py").read_text(), "candidate test")

    def test_failed_clone_disconnects_and_removes_the_only_temporary_directory(self):
        from sampo import lanepilot
        from unittest import mock
        git = lanepilot._g
        failed = []

        def fail_pack(root, *args, **kwargs):
            if args[0] == "repack":
                failed.append(root)
                return subprocess.CompletedProcess(args, 1)
            return git(root, *args, **kwargs)

        with mock.patch.object(lanepilot, "_g", side_effect=fail_pack), self.assertRaises(OSError):
            shadow.throwaway(self.repo, "T-1", self.base)
        self.assertEqual(len(failed), 1)
        self.assertFalse(os.path.exists(os.path.dirname(failed[0])))
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)

    def test_compare_runs_on_the_unsolved_base_and_grades_both_against_the_reference_tests(self):
        self.check_pair()

    def test_larger_lane_uses_the_same_reference_and_keeps_its_own_parity_class(self):
        from unittest import mock
        self.b.tier = "M"
        self.b.verify_cmds = lambda: [(1, "grep ready answer"), (2, "python3 -m unittest plugin.tests.test_example")]
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_SHADOW_MEASURE": "1"}):
            self.verify = shadow._verification(self.b)
            self.assertIsNone(shadow.skip_reason(self.b.tier, self.verify))
            self.check_pair()

    def test_the_watcher_runs_no_git_in_a_clone_with_a_planted_pointer(self):  # T-14881 review
        from types import SimpleNamespace

        def build(tid, main, tier, verify, server, rev, out, **kw):
            wt = shadow.throwaway(main, tid, rev)
            with open(os.path.join(wt, ".git", "commondir"), "w") as f:
                f.write("/elsewhere\n")
            out.write('{"event":"tokens","total_in":9,"total_out":1}\n')
            return SimpleNamespace(worktree=wt, home=None, returncode=0), None
        no = {name: mock.patch.object(shadow, name, side_effect=AssertionError(name))
              for name in ("grade", "review", "files_overlap", "claude_grade")}
        with mock.patch.object(shadow, "pick", return_value=self.profile), mock.patch.object(shadow, "run", build), \
                mock.patch.object(shadow, "served_model", return_value="stub"), mock.patch.object(shadow, "_reap_group"), \
                mock.patch.object(shadow, "record", side_effect=lambda p, data: data), \
                mock.patch("sampo.sandbox.available", return_value=(True, "stub")), \
                no["grade"], no["review"], no["files_overlap"], no["claude_grade"]:  # nothing is graded, so no host needs a sandbox for this
            data = shadow._watch(None, self.b, self.repo, self.tip, self.verify)
        self.assertFalse(data["tests_pass"] or data["graded"], data)

    def check_pair(self):
        from sampo import sandbox
        if not sandbox.available()[0]:
            self.skipTest("requires a local job sandbox")
        from pathlib import Path
        from types import SimpleNamespace
        from unittest import mock
        seen = []
        def build(tid, main, tier, verify, server, rev, out, **kw):
            wt = shadow.throwaway(main, tid, rev)
            seen.append((rev, (Path(wt) / "answer").read_text()))
            (Path(wt) / "answer").write_text("candidate")
            self.commit(wt)
            (Path(wt) / "builder-only").write_text("must stay out of both grades")
            out.write('{"event":"tokens","total_in":9,"total_out":1}\n')
            return SimpleNamespace(worktree=wt, home=None, returncode=0), None
        with mock.patch.object(shadow, "pick", return_value=self.profile), mock.patch.object(shadow, "run", build), \
                mock.patch.object(shadow, "served_model", return_value="stub"), mock.patch.object(shadow, "_reap_group"), \
                mock.patch.object(shadow, "review", return_value="") as review, \
                mock.patch.object(shadow, "record", side_effect=lambda p, data: data):
            data = shadow._watch(None, self.b, self.repo, self.tip, self.verify)
        self.assertEqual(data["class"], self.b.tier + "/FIX")
        self.assertEqual(seen, [(self.base, "broken")])
        self.assertEqual((data["base"], data["reference"]), (self.base, self.tip))
        self.assertEqual(review.call_args.args[2], self.base)
        self.assertEqual(data["files_overlap"], 0.5)
        self.assertTrue(data["tests_pass"] and data["claude_pass"] and data["graded"])
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_stack_is_excluded_and_ambiguous_history_is_skipped(self):
        self.git("checkout", "-q", "proposal")
        parent = self.tip
        (self.root / "new").write_text("own change")
        tip = self.commit(self.repo)
        self.git("checkout", "-q", "trunk")
        self.b.meta = dict(base=self.base, big_base=parent)
        self.assertEqual(shadow._comparison_base(self.repo, self.b, tip), parent)
        self.b.meta = dict(base=tip)
        self.assertIsNone(shadow._comparison_base(self.repo, self.b, tip))
        (self.root / "other").write_text("other branch")
        self.b.meta = dict(base=self.commit(self.repo))
        self.assertIsNone(shadow._comparison_base(self.repo, self.b, tip))

    def test_git_error_does_not_let_a_reverse_ancestry_check_rescue_the_comparison(self):
        from types import SimpleNamespace
        from unittest import mock
        self.b.meta = dict(base=self.base)
        with mock.patch("sampo.lanepilot.trunk_base", return_value=self.base), \
                mock.patch("sampo.lanepilot._g", side_effect=[
                    SimpleNamespace(returncode=x) for x in (0, 128, 0)]) as git:
            self.assertIsNone(shadow._comparison_base(self.repo, self.b, self.tip))
        self.assertEqual(git.call_count, 2)

    def test_unreadable_candidate_history_is_not_a_wrong_base(self):
        self.assertEqual(shadow.grade(self.repo, self.verify, self.tip, base="missing"),
                         (False, "candidate ancestry unavailable"))

    def test_no_candidate_commit_on_the_base_cannot_be_graded(self):
        self.assertEqual(shadow.grade(self.repo, self.verify, self.tip, base=self.base), (False, "no commit"))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_no_sandbox_skips_before_starting_inference(self):
        from unittest import mock
        with mock.patch.object(shadow, "pick", return_value=self.profile), mock.patch.object(shadow, "run") as build, \
                mock.patch("sampo.sandbox.available", return_value=(False, "unavailable")), mock.patch.object(shadow, "skip_log") as log:
            shadow._watch(None, self.b, self.repo, self.tip, self.verify)
        build.assert_not_called()
        self.assertIn("sandbox", log.call_args.args[-1])

    def test_reference_already_on_trunk_has_no_unsolved_base(self):
        from unittest import mock
        with mock.patch.object(shadow, "pick", return_value=self.profile), mock.patch.object(shadow, "run") as build, \
                mock.patch.object(shadow, "served_model", return_value="stub"), mock.patch.object(shadow, "skip_log") as log:
            shadow._watch(None, self.b, self.repo, self.base, self.verify)
        build.assert_not_called()
        self.assertIn("base", log.call_args.args[-1])


class WatchProbe(unittest.TestCase):
    """The watcher probes the server again before its child starts: a server gone since launch is a skip, not a failure."""

    def setUp(self):
        from unittest import mock
        available = mock.patch("sampo.sandbox.available", return_value=(True, "fixture"))
        available.start()
        self.addCleanup(available.stop)
        patch = mock.patch.object(shadow, "_comparison_base", return_value="start")
        patch.start()
        self.addCleanup(patch.stop)

    def test_zero_token_child_never_runs_reference_or_review_and_keeps_only_a_reason_code(self):
        from types import SimpleNamespace
        from unittest import mock
        b = SimpleNamespace(id="T-1", tier="S", type="FEATURE")
        profile = dict(who="stub", url=None, key_env=None, loopback=False, state="idle")
        for rc, line, reason in [(124, "", "timeout"), (2, '{"event":"error","text":"private"}', "error"),
                                 (1, '{"event":"error","text":"already passes before any work private"}', "already passes"),
                                 (0, '{"event":"closed"}', "closed"), (1, "not json", "exit 1")]:
            def run(*args, out, **kw):
                out.write(line + "\n")
                return SimpleNamespace(worktree="/fixture", home="/child", returncode=rc), None
            with self.subTest(expected=reason), mock.patch.object(shadow, "pick", return_value=profile), \
                    mock.patch.object(shadow, "served_model", return_value="stub"), mock.patch.object(shadow, "run", run), \
                    mock.patch.object(shadow, "_reap_group"), mock.patch.object(shadow, "_drop") as drop, \
                    mock.patch.object(shadow, "grade") as grade, mock.patch.object(shadow, "review") as review, \
                    mock.patch.object(shadow, "files_overlap") as overlap, mock.patch.object(shadow, "claude_grade") as ref, \
                    mock.patch.object(shadow, "record", side_effect=lambda p, data: data):
                data = shadow._watch("P", b, "/main", "abc", "V")
                self.assertEqual(data["why"], "no token evidence: " + reason)
                self.assertFalse(data["graded"])
                self.assertFalse(shadow.ran(data))
                self.assertNotIn("private", str(data))
                for fn in grade, review, ref, overlap:
                    fn.assert_not_called()
                drop.assert_called_once_with("/main", "/fixture", "/child")

    def test_tokens_and_profile_alias_cannot_stand_in_for_a_missing_model(self):
        from types import SimpleNamespace
        from unittest import mock
        b = SimpleNamespace(id="T-1", tier="S", type="FEATURE")
        profile = dict(who="private-profile", url=None, key_env=None, loopback=False, state="idle")
        proc = SimpleNamespace(worktree="/fixture", home="/child", returncode=0)
        with mock.patch.object(shadow, "pick", return_value=profile), \
                mock.patch.object(shadow, "served_model", return_value=""), mock.patch.object(shadow, "_reap_group"), \
                mock.patch.object(shadow, "run", return_value=(proc, None)), mock.patch.object(shadow, "_drop"), \
                mock.patch.object(shadow, "_child_result", return_value=(20, "closed")), \
                mock.patch.object(shadow, "grade", side_effect=AssertionError("unidentified build")), \
                mock.patch.object(shadow, "claude_side", return_value={}), \
                mock.patch.object(shadow, "record", side_effect=lambda p, data: data):
            row = shadow._watch("P", b, "/main", "abc", "V")
        self.assertFalse(shadow.ran(row))
        self.assertEqual((row["model"], row["tokens"], row["why"]), ({}, 20, "no model evidence"))
        self.assertNotIn("private-profile", str(row))
        self.assertEqual(shadow.rollup([row]), {})

    def test_a_server_gone_since_launch_is_logged_as_skipped_and_graded_never(self):
        from types import SimpleNamespace
        from unittest import mock
        b = SimpleNamespace(id="T-1", tier="S", type="FEATURE")
        gone = {"who": None, "url": None, "key_env": None, "loopback": False, "state": "none"}
        with mock.patch.object(shadow, "served_model", return_value=""), \
                mock.patch.object(shadow, "pick", return_value=gone) as ss, \
                mock.patch.object(shadow, "run", wraps=shadow.run) as rn, \
                mock.patch.object(shadow, "grade", side_effect=AssertionError("not graded")), \
                mock.patch.object(shadow.c, "log_event") as ev:
            shadow._watch("P", b, "/main", "abc", "python3 plugin/tests/run.py test_local_shadow -k Record")
        ss.assert_called_once_with()
        self.assertEqual(rn.call_args.args[4], "none")
        ev.assert_called_once_with("P", "local_build_skipped", task="T-1",
                                   data={"reason": "no shadow model", "class": "S/FEATURE"})

    def test_a_graded_build_drops_its_worktree_and_its_temp_home_together(self):  # T-7834 review: the finally that drops the home had no test
        from types import SimpleNamespace
        from unittest import mock
        b = SimpleNamespace(id="T-1", tier="S", type="FEATURE")
        proc = SimpleNamespace(worktree="/tmp/shadow-T-1/wt", home="/tmp/shadow-home-T-1")
        with mock.patch.object(shadow, "served_model", return_value="m"), \
                mock.patch.object(shadow, "pick", return_value={"who": "jarvis", "url": "https://lan.example/v1",
                                                                "key_env": None, "loopback": False, "state": "idle"}), \
                mock.patch.object(shadow, "run", return_value=(proc, None)), \
                mock.patch.object(shadow, "_reap_group"), \
                mock.patch.object(shadow, "_child_result", return_value=(500, "closed")), \
                mock.patch.object(shadow, "grade", return_value=(True, "")) as grade, \
                mock.patch.object(shadow, "review", return_value=None), \
                mock.patch.object(shadow, "files_overlap", return_value=[]), \
                mock.patch.object(shadow, "claude_grade", return_value=None), \
                mock.patch.object(shadow, "claude_side", return_value={"tokens": 600}) as side, \
                mock.patch.object(shadow, "record", return_value="recorded") as record, \
                mock.patch.object(shadow, "_drop") as drop:
            self.assertEqual(shadow._watch("P", b, "/main", "abc", "V"), "recorded")
        side.assert_called_once_with("P", b, "abc", mock.ANY)
        self.assertEqual(record.call_args.args[1]["claude_tokens"], 600)
        grade.assert_called_once_with("/tmp/shadow-T-1/wt", "V", "abc", base="start", reference="/main")
        drop.assert_called_once_with("/main", "/tmp/shadow-T-1/wt", "/tmp/shadow-home-T-1")


class ShadowLeftovers(unittest.TestCase):
    """A process the shadow's build left running is killed with its session before grading, and a link inside the tests
    folder is unlinked, never followed (review: an outliving process could write into or swap the shadow's tree)."""

    def test_the_child_session_is_killed_after_the_child_exits(self):
        import signal
        from unittest import mock
        proc = subprocess.Popen(["true"], start_new_session=True)
        with mock.patch.object(shadow.os, "killpg") as kp:
            shadow._reap_group(proc)
        kp.assert_called_once_with(proc.pid, signal.SIGKILL)
        self.assertEqual(proc.returncode, 0)

    def test_a_stubbed_pid_never_reaches_killpg(self):
        from unittest import mock
        proc = mock.Mock(pid=mock.Mock())
        with mock.patch.object(shadow.os, "killpg") as kp:
            shadow._reap_group(proc)
        kp.assert_not_called()
        proc.wait.assert_called_once_with()

    def test_a_link_inside_the_tests_folder_is_unlinked_never_followed(self):
        import tempfile
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        outside = os.path.join(root, "outside")
        os.makedirs(outside)
        with open(os.path.join(outside, "keep.py"), "w") as fh:
            fh.write("x = 1\n")
        wt = os.path.join(root, "wt")
        os.makedirs(os.path.join(wt, "plugin", "tests"))
        os.symlink(outside, os.path.join(wt, "plugin", "tests", "inner"))
        shadow._clear_tests(wt)
        self.assertTrue(os.path.exists(os.path.join(outside, "keep.py")))
        self.assertFalse(os.path.exists(os.path.join(wt, "plugin", "tests")))


class ShadowHardening(unittest.TestCase):  # T-14434: a child that ignores TERM dies at its deadline; a linked tree is never cleared
    def test_a_child_that_ignores_term_is_killed_at_its_deadline(self):
        import time
        if not shutil.which("timeout"):
            self.skipTest("no timeout(1) here")
        made = shadow.argv("T-1", "python3", "/plugin", deadline=1)  # the shadow's own command, its child swapped
        limit = made[:made.index("nice")]
        self.assertIn("-k", limit)
        limit[limit.index("-k") + 1] = "1"  # its 30 s of grace, cut for the test
        started = time.monotonic()
        rc = subprocess.run([*limit, "sh", "-c", "trap '' TERM; exec sleep 60"], timeout=30).returncode
        self.assertLess(time.monotonic() - started, 15, "KILLed after the TERM deadline, not waited on")
        self.assertIn(rc, (124, 137, -9), "timeout -k ends the child by KILL: 137, or -9 when its group takes timeout too")

    def test_a_symlinked_tree_root_is_refused_and_its_target_kept(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        outside = os.path.join(root, "outside")
        os.makedirs(os.path.join(outside, "plugin", "tests"))
        with open(os.path.join(outside, "plugin", "tests", "keep.py"), "w") as fh:
            fh.write("x = 1\n")
        link = os.path.join(root, "wt")
        os.symlink(outside, link)
        shadow._clear_tests(link)
        self.assertTrue(os.path.exists(os.path.join(outside, "plugin", "tests", "keep.py")))


def _project_fixture(root, state, meta_extra=None):
    """A Sampo project in a fake install: its meta (path = root, with trust and standing keys), one brief per id."""
    import json
    slug = "proj-test01"
    pdir = os.path.join(state, "projects", slug)
    os.makedirs(os.path.join(pdir, "tasks"))
    os.makedirs(root, exist_ok=True)
    meta = {"path": root, "slug": slug, "autonomy": "full", "trust": {"on": True, "secret": "SECRET-TRUST"},  # pragma: allowlist secret
            "standing": {"core": "SECRET-STANDING"}}
    meta.update(meta_extra or {})
    with open(os.path.join(pdir, "meta.json"), "w") as fh:
        json.dump(meta, fh)
    for name in ("T-0001-first.md", "T-0002-second.md"):
        with open(os.path.join(pdir, "tasks", name), "w") as fh:
            fh.write(f"# {name}\n")
    return slug, pdir


class Seed(unittest.TestCase):
    """T-7981: the child's temp HOME holds copies (never links) of its project's meta and its one brief, so `sampo code
    --task ID` finds the task there; the trust and standing keys never reach the child."""

    def setUp(self):
        from unittest import mock
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = os.path.join(self.tmp, "project")
        self.state = os.path.join(self.tmp, "install", "state")
        self.home = os.path.join(self.tmp, "child-home")
        os.makedirs(self.home)
        self.slug, self.pdir = _project_fixture(self.root, self.state)
        patch = mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state})
        patch.start()
        self.addCleanup(patch.stop)

    def test_seed_copies_the_project_and_its_one_brief_so_the_child_finds_its_task(self):
        from unittest import mock
        self.assertTrue(shadow._seed(self.home, self.root, "T-0001"))
        child_state = os.path.join(self.home, ".claude", "foreman", "state")
        seeded = os.path.join(child_state, "projects", self.slug)
        self.assertEqual(sorted(os.listdir(os.path.join(seeded, "tasks"))), ["T-0001-first.md"])
        for rel in ("meta.json", os.path.join("tasks", "T-0001-first.md")):
            copy = os.path.join(seeded, rel)
            source = os.path.join(self.pdir, rel)
            self.assertFalse(os.path.islink(copy), copy)
            self.assertNotEqual(os.stat(copy).st_ino, os.stat(source).st_ino, "a copy, not a hard link")
        with mock.patch.dict(os.environ, {"HOME": self.home}):
            os.environ.pop("FOREMAN_STATE", None)
            os.environ.pop("FOREMAN_HOME", None)
            found = shadow.c.find_project(self.root)
        self.assertIsNotNone(found, "the child's sampo finds its project under its temp home")
        self.assertEqual(found.slug, self.slug)
        self.assertTrue(os.path.isfile(os.path.join(found.dir, "tasks", "T-0001-first.md")))

    def test_seed_is_a_minimal_record_even_with_new_grants_and_unknown_fields(self):
        import json
        from pathlib import Path
        src = Path(self.pdir, "meta.json")
        meta = json.loads(src.read_text())
        meta.update(drive=True, sensitive=True, extra={"future_grant": "synthetic-marker"})
        src.write_text(json.dumps(meta))
        self.assertTrue(shadow._seed(self.home, self.root, "T-0001"))
        copied = Path(self.home, ".claude", "foreman", "state", "projects", self.slug, "meta.json")
        child = json.loads(copied.read_text())
        self.assertNotIn("extra", child)
        self.assertNotEqual(child.get("autonomy"), "full")
        self.assertFalse(child["drive"])
        self.assertTrue(child["sensitive"])
        self.assertEqual(json.loads(src.read_text()), meta)

    def test_seed_requires_one_plain_brief_and_does_not_copy_adjacent_files(self):
        from pathlib import Path
        tasks = Path(self.pdir, "tasks")
        (tasks / "T-0001-backup.txt").write_text("adjacent")
        self.assertTrue(shadow._seed(self.home, self.root, "T-0001"))
        target = Path(self.home, ".claude", "foreman", "state", "projects", self.slug, "tasks")
        self.assertEqual([p.name for p in target.iterdir()], ["T-0001-first.md"])
        (tasks / "T-0001-copy.md").write_text("duplicate")
        self.assertFalse(shadow._seed(os.path.join(self.tmp, "ambiguous"), self.root, "T-0001"))
        self.assertFalse(shadow._seed(os.path.join(self.tmp, "missing"), self.root, "T-0999"))

    def test_a_moved_checkout_is_discoverable_from_its_child_lane_without_copying_slug_aliases(self):
        from unittest import mock
        c = shadow.c
        lane = os.path.join(self.tmp, "detached")
        os.mkdir(os.path.join(self.root, ".git"))
        with mock.patch.object(c, "find_project", return_value=c.Project(self.slug, self.root, self.pdir)):
            self.assertTrue(shadow._seed(self.home, self.root, "T-0001"))
        with mock.patch.object(c, "git_root", return_value=lane), mock.patch.object(c, "main_worktree", return_value=self.root), \
                mock.patch.dict(os.environ, {"HOME": self.home}):
            os.environ.pop("FOREMAN_STATE", None)
            os.environ.pop("FOREMAN_HOME", None)
            found = c.find_project(lane)
        self.assertIsNotNone(found)
        self.assertEqual(found.slug, c.natural_slug(self.root))
        self.assertTrue(os.path.isfile(os.path.join(found.dir, "tasks", "T-0001-first.md")))

    def test_linked_brief_and_paused_project_start_no_shadow(self):
        import json
        from pathlib import Path
        brief = Path(self.pdir, "tasks", "T-0001-first.md")
        brief.rename(brief.with_suffix(".txt"))
        brief.symlink_to(brief.with_suffix(".txt"))
        self.assertFalse(shadow._seed(self.home, self.root, "T-0001"))
        src = Path(self.pdir, "meta.json")
        src.write_text(json.dumps(dict(json.loads(src.read_text()), paused=True)))
        self.assertFalse(shadow._seed(self.home, self.root, "T-0002"))

    def test_a_secret_key_of_the_project_meta_is_never_seeded(self):
        self.assertTrue(shadow._seed(self.home, self.root, "T-0001"))
        seeded = os.path.join(self.home, ".claude", "foreman", "state", "projects", self.slug, "meta.json")
        with open(seeded, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("SECRET-TRUST", text)
        self.assertNotIn("SECRET-STANDING", text)
        self.assertNotIn('"trust"', text)
        self.assertNotIn('"standing"', text)
        self.assertIn(self.root, text, "the project's own path is kept")

    def test_child_starts_with_no_replay_and_can_only_use_a_real_record_in_its_own_home(self):
        from unittest import mock
        from sampo import replay
        self.assertTrue(shadow._seed(self.home, self.root, "T-0001"))
        env = shadow._child_env(self.home)
        with mock.patch.dict(os.environ, env, clear=True):
            p = shadow.c.find_project(self.root)
            self.assertIn("no result", replay.safety_gate(p))
            # This integration test needs the actual corpus result, even when sharing CPU with the
            # full release. The shorter production admission deadline is tested separately below.
            ok = shadow._check_child(self.root, env, timeout=180)
            events = shadow.c.ledger_events(p, kinds=["guard_corpus"])
            self.assertTrue(events, "the real corpus check must record its outcome in the temporary home")
            self.assertGreater(events[-1]["data"]["cases"], 0)
            self.assertNotIn("substitute", events[-1]["data"])
            self.assertEqual(ok, replay.safety_gate(p) is None)
        self.assertFalse(os.path.exists(os.path.join(self.pdir, "ledger.jsonl")))

    def test_real_admission_timeout_refuses_the_build_and_cannot_seed_guard_evidence(self):
        from unittest import mock
        self.assertTrue(shadow._seed(self.home, self.root, "T-0001"))
        env = shadow._child_env(self.home)
        with mock.patch.dict(os.environ, env, clear=True):
            p = shadow.c.find_project(self.root)
            with mock.patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("sampo", 60)) as child:
                self.assertFalse(shadow._check_child(self.root, env))
                self.assertFalse(shadow._check_child(self.root, env, timeout=2))
                self.assertEqual([call.kwargs["timeout"] for call in child.call_args_list], [60, 2])
            self.assertFalse(shadow.c.ledger_events(p, kinds=["guard_corpus"]))

    def test_failed_guard_replay_or_missing_seed_skips_before_the_model_starts(self):
        from unittest import mock
        for ready in (False, True):
            # T-14881: run asks for the job sandbox first; what this test is about comes after it, whatever this machine has
            with self.subTest(seed=ready), mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                    mock.patch.object(shadow, "throwaway", return_value="/fixture"), \
                    mock.patch.object(shadow, "_seed", return_value=ready), mock.patch.object(shadow, "_git_identity", return_value={}), \
                    mock.patch.object(shadow, "_check_child", return_value=False) as check, \
                    mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")), \
                    mock.patch.object(shadow, "_drop") as drop:
                proc, why = shadow.run("T-0001", self.root, "S", "python3 plugin/tests/run.py test_local_shadow", "idle")
                self.assertIsNone(proc)
                self.assertIn("guard replay" if ready else "seed", why)
                self.assertEqual(check.call_count, int(ready))
                self.addCleanup(shutil.rmtree, drop.call_args.args[-1], True)

    def test_no_project_seeds_nothing_and_makes_no_state(self):
        self.assertFalse(shadow._seed(self.home, os.path.join(self.tmp, "nowhere"), "T-0001"))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".claude")))

    def test_the_run_seeds_the_child_home_before_the_child_starts(self):
        from unittest import mock
        with mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_git_identity", return_value={}), \
                mock.patch.object(shadow.subprocess, "Popen") as popen, \
                mock.patch.object(shadow, "_check_child", return_value=True) as guard, \
                mock.patch.object(shadow.tempfile, "mkdtemp", return_value=self.home):
            proc, reason = shadow.run("T-0001", self.root, "S", "python3 plugin/tests/run.py test_local_shadow -k Seed", "idle")
        self.assertIsNone(reason)
        root = popen.call_args.kwargs["cwd"]
        self.assertEqual(guard.call_args.args[0], root)
        for load, deadline, limit in ((1.0, 1800, 60), (4.0, 1800, 240), (4.0, 90, 90)):  # T-16034: never past the build's own deadline
            with self.subTest(load=load, deadline=deadline), mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                    mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                    mock.patch.object(shadow, "_git_identity", return_value={}), mock.patch.object(shadow, "_drop"), \
                    mock.patch.object(shadow, "_seed", return_value=True), mock.patch.object(shadow.c, "load_factor", return_value=load), \
                    mock.patch.object(shadow, "_check_child", return_value=False) as replayed, \
                    mock.patch.object(shadow.tempfile, "mkdtemp", return_value=self.home):
                shadow.run("T-0001", self.root, "S", "python3 plugin/tests/run.py test_local_shadow -k Seed", "idle", deadline=deadline)
            self.assertAlmostEqual(replayed.call_args.kwargs["timeout"], limit, delta=5)
        slug =shadow.c.natural_slug(os.path.realpath(root))
        self.assertTrue(os.path.isfile(os.path.join(self.home, ".claude", "foreman", "state", "projects", slug,
                                                    "tasks", "T-0001-first.md")))
        self.assertNotIn("FOREMAN_STATE", popen.call_args.kwargs["env"])


class Pick(unittest.TestCase):
    """T-8197: the user's own LAN servers are tried first, loopback only while local models are on, and no shadow runs
    when none answers (skip reason 'no shadow model', no tree, no test run)."""
    VERIFY = "python3 plugin/tests/run.py test_local_shadow -k Pick"
    LAN = [("jarvis", "http://lan.example/llm/v1", None)]
    LOOP = ["http://127.0.0.1:11434/v1"]

    def test_the_lan_server_is_probed_first_and_loopback_not_at_all_when_it_answers(self):
        seen = []

        def probe(url):
            seen.append(url)
            return "idle"
        got = shadow.pick(lan=self.LAN, loopback=self.LOOP, local_on=True, probe=probe)
        self.assertEqual((got["who"], got["state"], got["url"]), ("jarvis", "idle", "http://lan.example/llm/v1"))
        self.assertEqual(seen, ["http://lan.example/llm/v1"])

    def test_loopback_answers_when_no_lan_server_does(self):
        probes = {"http://lan.example/llm/v1": "absent", "http://127.0.0.1:11434/v1": "idle"}
        got = shadow.pick(lan=self.LAN, loopback=self.LOOP, local_on=True, probe=lambda u: probes[u])
        self.assertEqual((got["who"], got["state"]), (shadow.LOCAL_MODEL, "idle"))
        self.assertEqual(got["url"], "http://127.0.0.1:11434/v1")

    def test_loopback_is_never_probed_while_local_models_are_off(self):
        probes = []
        got = shadow.pick(lan=[], loopback=self.LOOP, local_on=False,
                          probe=lambda u: probes.append(u) or "idle")
        self.assertEqual(probes, [])
        self.assertEqual(got["state"], "none")

    def test_none_answering_is_no_shadow_model_and_no_tree_or_test_run(self):
        from unittest import mock
        got = shadow.pick(lan=self.LAN, loopback=self.LOOP, local_on=True, probe=lambda u: "absent")
        self.assertEqual(got["state"], "none")
        self.assertEqual(shadow.skip_reason("S", self.VERIFY, got["state"]), "no shadow model")
        with mock.patch.object(shadow, "throwaway", side_effect=AssertionError("no tree")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no test run")):
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, got["state"]), (None, "no shadow model"))

    def test_a_server_up_but_busy_is_busy_not_no_model(self):
        got = shadow.pick(lan=self.LAN, loopback=[], local_on=True, probe=lambda u: "busy")
        self.assertEqual(got["state"], "busy")
        self.assertEqual(shadow.skip_reason("S", self.VERIFY, got["state"]), "skipped: busy")

    def test_a_keyed_lan_server_is_probed_with_its_key_so_an_auth_refusal_is_not_busy(self):
        from unittest import mock
        from sampo import models
        seen = []
        with mock.patch.object(models, "secret", return_value="k1"):
            got = shadow.pick(lan=[("jarvis", "https://lan.example/v1", "LLM_API_KEY")], loopback=[], local_on=True,
                              probe=lambda u, key=None: seen.append(key) or "idle")
        self.assertEqual(seen, ["k1"])
        self.assertEqual(got["state"], "idle")

    def test_a_keyed_lan_server_with_no_key_set_is_skipped_and_never_probed(self):
        from unittest import mock
        from sampo import models
        probes = []
        with mock.patch.object(models, "secret", return_value=""):
            got = shadow.pick(lan=[("jarvis", "http://lan.example/v1", "LLM_API_KEY")], loopback=[], local_on=True,
                              probe=lambda u, key=None: probes.append(u) or "idle")
        self.assertEqual(probes, [])
        self.assertEqual(got["state"], "none")

    def test_the_probe_sends_the_key_as_a_bearer_header(self):
        from unittest import mock
        import urllib.request
        opener = mock.Mock()
        with mock.patch.object(shadow, "_OPEN", opener):
            self.assertEqual(shadow.probe_state("http://lan.example/v1", "k1"), "idle")
        req = opener.open.call_args.args[0]
        self.assertIsInstance(req, urllib.request.Request)
        self.assertEqual(req.get_header("Authorization"), "Bearer k1")

    def test_the_probe_never_follows_a_redirect_with_the_key(self):
        import urllib.request
        import urllib.error
        from http.server import BaseHTTPRequestHandler, HTTPServer
        import threading
        seen = []

        class Redirect(BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append(self.headers.get("Authorization"))
                self.send_response(302)
                self.send_header("Location", "http://127.0.0.1:9/elsewhere")
                self.end_headers()

            def log_message(self, *a):
                pass

        srv = HTTPServer(("127.0.0.1", 0), Redirect)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{srv.server_address[1]}/v1"
            self.assertEqual(shadow.probe_state(url, "k1"), "busy")  # the 302 is the answer, not followed
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertEqual(seen, ["Bearer k1"])

    def test_an_own_server_on_any_loopback_spelling_is_not_a_lan_server(self):
        profs = [{"name": "a", "base_url": "http://127.0.0.2:8000/v1", "own": True},
                 {"name": "b", "base_url": "http://0.0.0.0:8000/v1", "own": True},
                 {"name": "c", "base_url": "http://192.168.1.9:8000/v1", "own": True}]
        self.assertEqual([n for n, _, _ in shadow.lan_servers(profs)], ["c"])

    def test_a_lan_name_that_resolves_to_this_machine_is_not_probed_while_local_models_are_off(self):  # T-8500 review
        from unittest import mock
        from sampo import models
        probed = []
        lan = [("ollama.home", "http://ollama.home:11434/v1", None)]
        with mock.patch.object(models, "_names_loopback", return_value=True):
            got = shadow.pick(lan=lan, loopback=[], local_on=False, probe=lambda u, k=None: probed.append(u) or "idle")
        self.assertEqual((got["who"], got["state"], probed), (None, "none", []))

    def test_a_lan_name_that_is_this_machine_is_loopback_when_local_models_are_on(self):  # T-8500 review: it takes the duty share
        from unittest import mock
        from sampo import models
        lan = [("jarvis", "http://jarvis:8080/v1", None)]
        with mock.patch.object(models, "_names_loopback", return_value=True):
            got = shadow.pick(lan=lan, loopback=[], local_on=True, probe=lambda u, k=None: "idle")
        self.assertEqual((got["who"], got["loopback"]), ("jarvis", True))

    def test_the_served_model_asks_only_the_urls_it_is_given(self):  # T-8500 review: no fallback to the loopback ports
        calls = []
        self.assertEqual(shadow.served_model([], opener=lambda *a, **k: calls.append(a)), "")
        self.assertEqual(calls, [])

    def test_a_keyed_lan_server_on_plain_http_is_never_probed_with_its_key(self):
        from unittest import mock
        from sampo import models
        probes = []
        with mock.patch.object(models, "secret", return_value="k1"):
            got = shadow.pick(lan=[("jarvis", "http://192.168.1.50:8000/v1", "LLM_API_KEY")], loopback=[], local_on=True,
                              probe=lambda u, key=None: probes.append((u, key)) or "idle")
        self.assertEqual(probes, [])  # the key never goes over plain http to a LAN host
        self.assertEqual(got["state"], "none")

    def test_the_watcher_never_switches_the_kind_of_server_launch_picked(self):
        from unittest import mock
        import types
        b = types.SimpleNamespace(id="T-1", tier="S", type="feature")
        skipped = []
        loop = {"who": shadow.LOCAL_MODEL, "url": "http://127.0.0.1:11434/v1", "key_env": None, "loopback": True, "state": "idle"}
        with mock.patch.object(shadow, "pick", return_value=loop), \
                mock.patch.object(shadow, "skip_log", side_effect=lambda p, b, why: skipped.append(why)), \
                mock.patch.object(shadow, "run", side_effect=AssertionError("no build on a server launch did not pick")):
            shadow._watch_build(None, b, "/main", "tip", self.VERIFY, 600.0, 0.0, loop=False)
        self.assertEqual(skipped, ["skipped: server changed since launch"])

    def test_a_child_that_fails_before_its_watcher_closes_the_duty_record_it_inherited(self):
        from unittest import mock
        import types
        b = types.SimpleNamespace(id="T-1", tier="S", type="feature", verify_cmds=lambda: [("", self.VERIFY)])
        closed = []
        loop = {"who": shadow.LOCAL_MODEL, "url": "http://127.0.0.1:11434/v1", "key_env": None, "loopback": True, "state": "idle"}
        with mock.patch.object(shadow, "pick", return_value=loop), \
                mock.patch.object(shadow, "_duty_claim", return_value=(600.0, "", 123.0)), \
                mock.patch.object(shadow, "_duty_close", side_effect=lambda s, n: closed.append(s)), \
                mock.patch.object(shadow.os, "fork", return_value=0), \
                mock.patch.object(shadow.os, "setsid", side_effect=RuntimeError("no session")), \
                mock.patch.object(shadow.os, "_exit", side_effect=SystemExit(0)):
            with self.assertRaises(SystemExit):
                shadow.launch(None, b, "/main", "tip", server="idle")
        self.assertEqual(closed, [123.0])

    def test_the_own_servers_are_read_from_the_profiles_with_their_key_name(self):
        from unittest import mock
        from sampo import models
        profs = [{"name": "jarvis", "base_url": "https://lan.example/v1", "own": True, "key_env": "LLM_API_KEY"},
                 {"name": "home", "base_url": "http://192.168.1.9:8000/v1", "own": True, "key_env": None},
                 {"name": "ollama", "base_url": "http://127.0.0.1:11434/v1", "own": True, "key_env": None},
                 {"name": "cloud", "base_url": "https://api.example.com/v1", "key_env": "CLOUD_KEY"}]
        with mock.patch.object(models, "profiles", return_value=profs):
            self.assertEqual(shadow.lan_servers(), [("jarvis", "https://lan.example/v1", "LLM_API_KEY"),
                                                    ("home", "http://192.168.1.9:8000/v1", None)])


class Dud(unittest.TestCase):
    """T-8197: a row with 0 tokens or no model is a build that never ran: it is counted as not run, never as matched."""

    def row(self, tests_pass, claude_pass, tokens=0, family="qwen"):
        model = {"family": family, "size": "27b"} if family else {}
        return {"class": "S/FEATURE", "tests_pass": tests_pass, "claude_pass": claude_pass, "graded": True,
                "tokens": tokens, "model": model}

    def test_zero_token_rows_agreeing_on_empty_diffs_are_not_a_match(self):
        rows = [self.row(False, False) for _ in range(6)]
        self.assertEqual(shadow.rollup(rows), {})
        self.assertEqual(shadow.matches(rows), [])
        self.assertEqual(shadow.not_run(rows), 6)

    def test_a_row_with_no_model_is_not_run(self):
        rows = [self.row(True, True, tokens=900, family=""), self.row(True, True, tokens=900)]
        self.assertEqual(shadow.rollup(rows)["S/feature"]["n"], 1)
        self.assertEqual(shadow.not_run(rows), 1)

    def test_only_the_rows_that_ran_count_toward_the_rate(self):
        rows = [self.row(False, False) for _ in range(5)] + [self.row(True, True, tokens=4000)]
        cls = shadow.rollup(rows)["S/feature"]
        self.assertEqual((cls["n"], cls["matched"], cls["rate"]), (1, 1, 1.0))
        self.assertEqual(shadow.not_run(rows), 5)


class Duty(unittest.TestCase):
    """T-8197: loopback shadows run one at a time and at most DUTY_SHARE of any DUTY_WINDOW_S; a start gets only the
    time left under that share, so the child's timeout is that budget."""
    NOW = 1_000_000.0

    def test_an_open_record_stamped_in_the_future_is_not_a_live_run(self):
        now = 10000.0
        budget, why = shadow.duty_budget(now, rows=[(now + 3600, None)])  # a clock stepped back: no run is in flight
        self.assertEqual(why, "")
        self.assertGreater(budget, 0)

    def test_a_loopback_that_ran_half_the_window_is_capped_out(self):
        budget, reason = shadow.duty_budget(now=self.NOW, rows=[(self.NOW - 600, self.NOW - 300)])
        self.assertEqual((budget, reason), (0.0, "skipped: duty cap"))

    def test_the_budget_is_the_time_left_under_the_share_in_the_window(self):
        budget, reason = shadow.duty_budget(now=self.NOW, rows=[(self.NOW - 500, self.NOW - 400)])  # 100 s of busy
        self.assertEqual((budget, reason), (200.0, ""))

    def test_time_outside_the_window_does_not_count(self):
        budget, reason = shadow.duty_budget(now=self.NOW, rows=[(self.NOW - 900, self.NOW - 800)])
        self.assertEqual((budget, reason), (shadow.DUTY_SHARE * shadow.DUTY_WINDOW_S, ""))

    def test_one_loopback_at_a_time(self):
        budget, reason = shadow.duty_budget(now=self.NOW, rows=[(self.NOW - 10, None)])
        self.assertEqual((budget, reason), (0.0, "skipped: one at a time"))

    def test_an_open_record_past_its_deadline_is_stale_and_dropped(self):
        budget, reason = shadow.duty_budget(now=self.NOW, rows=[(self.NOW - shadow.DUTY_STALE_S - 5, None)])
        self.assertEqual(reason, "")
        self.assertEqual(budget, shadow.DUTY_SHARE * shadow.DUTY_WINDOW_S)

    def test_the_child_timeout_is_the_budget_never_more(self):
        argv = shadow.argv("T-1", "/usr/bin/python3", "/plugin", deadline=200)
        self.assertEqual(argv[:5], ["timeout", "-k", "30", "200", "nice"])

    def test_corrupt_state_neither_resets_the_budget_nor_gets_overwritten_on_claim_or_close(self):
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as state, mock.patch.object(shadow.c, "state_dir", return_value=state):
            path = Path(state, shadow.DUTY_FILE)
            for bad in (b"[", b"\xff", b"{}", b"[1]", b"[[NaN, 2]]", b"[[1, Infinity]]",
                        b"[[1, false]]", b'[[1, "9"]]', b"[[5, 1]]", b"[[null, null]]"):
                with self.subTest(data=bad):
                    path.write_bytes(bad)
                    self.assertEqual(shadow.duty_budget(self.NOW), (0, shadow._DUTY_SKIP))
                    self.assertEqual(shadow._duty_claim(self.NOW), (0, shadow._DUTY_SKIP, None))
                    self.assertFalse(shadow._duty_close(self.NOW, self.NOW + 1))
                    self.assertEqual(path.read_bytes(), bad)

    def test_a_missing_state_folder_is_created_but_an_unavailable_lock_or_write_refuses_the_claim(self):
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory() as state:
            target = Path(state, "not-a-directory")
            target.write_text("preserve")
            with mock.patch.object(shadow.c, "state_dir", return_value=str(target)):
                self.assertEqual(shadow._duty_claim(self.NOW), (0, shadow._DUTY_SKIP, None))
                self.assertEqual(target.read_text(), "preserve")
            with mock.patch.object(shadow.c, "state_dir", return_value=str(Path(state, "new"))):
                for owner, name in ((shadow.fcntl, "flock"), (shadow.c, "write_atomic")):
                    with mock.patch.object(owner, name, side_effect=OSError("unavailable")):
                        self.assertEqual(shadow._duty_claim(self.NOW), (0, shadow._DUTY_SKIP, None))
                self.assertEqual(shadow._duty_load(), [])
                self.assertEqual(shadow._duty_claim(self.NOW)[2], self.NOW)

    def test_a_duty_record_opens_and_closes_in_the_state_folder(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as state, mock.patch.object(shadow.c, "state_dir", return_value=state):
            _, _, t0 = shadow._duty_claim(self.NOW)
            self.assertEqual(shadow._duty_load(), [(self.NOW, None)])
            shadow._duty_close(t0, self.NOW + 5)
            self.assertEqual(shadow._duty_load(), [(self.NOW, self.NOW + 5)])

    def test_duty_records_are_read_and_written_under_one_lock(self):
        from unittest import mock
        import fcntl
        taken = []
        real = fcntl.flock
        with tempfile.TemporaryDirectory() as state, mock.patch.object(shadow.c, "state_dir", return_value=state), \
                mock.patch.object(shadow.fcntl, "flock", side_effect=lambda fd, op: taken.append(op) or real(fd, op)):
            shadow._duty_claim(self.NOW)
            shadow._duty_close(self.NOW, self.NOW + 5)
        self.assertEqual(taken, [fcntl.LOCK_EX | fcntl.LOCK_NB] * 2)  # one exclusive lock per read-modify-write

    def test_contention_skips_a_shadow_without_waiting_or_resetting_the_ledger(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as state, mock.patch.object(shadow.c, "state_dir", return_value=state):
            with shadow._duty_lock():
                self.assertEqual(shadow._duty_claim(self.NOW), (0.0, shadow._DUTY_SKIP, None))
            self.assertEqual(shadow._duty_load(), [])
            self.assertEqual(shadow._duty_claim(self.NOW)[2], self.NOW)

    def test_the_budget_check_and_the_open_record_are_one_locked_step(self):  # T-8500 review: two launches must not both pass
        from unittest import mock
        import fcntl
        taken, seen = [], []
        real = fcntl.flock

        real_budget = shadow.duty_budget

        def budget(now, rows=None):
            seen.append(len(taken))  # how many locks were taken when the budget is read
            return real_budget(now, rows)

        with tempfile.TemporaryDirectory() as state, mock.patch.object(shadow.c, "state_dir", return_value=state), \
                mock.patch.object(shadow.fcntl, "flock", side_effect=lambda fd, op: taken.append(op) or real(fd, op)), \
                mock.patch.object(shadow, "duty_budget", side_effect=budget):
            shadow._duty_claim(self.NOW)
        self.assertEqual(seen, [1])  # the budget is read while the lock is held
        self.assertEqual(taken, [fcntl.LOCK_EX | fcntl.LOCK_NB])  # and the open record is written under that same lock

    def test_a_second_claim_while_one_runs_is_refused(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as state, mock.patch.object(shadow.c, "state_dir", return_value=state):
            budget, reason, t0 = shadow._duty_claim(self.NOW)
            self.assertEqual((reason, t0), ("", self.NOW))
            budget, reason, t1 = shadow._duty_claim(self.NOW + 1)
            self.assertEqual((budget, reason, t1), (0.0, "skipped: one at a time", None))

    def test_launch_skips_a_loopback_shadow_over_the_cap_and_forks_nothing(self):
        from unittest import mock
        lane = Launch().lane()
        with mock.patch.object(shadow.c, "log_event") as ev, \
                mock.patch.object(shadow, "pick", return_value={"who": shadow.LOCAL_MODEL, "url": None, "state": "idle",
                                                                 "key_env": None, "loopback": True}), \
                mock.patch.object(shadow, "_duty_claim", return_value=(0.0, "skipped: duty cap", None)), \
                mock.patch.object(shadow.os, "fork", side_effect=AssertionError("no watcher")):
            self.assertEqual(shadow.launch("P", lane, "/main", "abc", server="idle"), "skipped: duty cap")
        ev.assert_called_once_with("P", "local_build_skipped", task="T-1",
                                   data={"reason": "skipped: duty cap", "class": "S/FEATURE"})


def _fake_box(responder):
    """A fake LAN box for the relay's tests: a ThreadingHTTPServer on 127.0.0.1 with an ephemeral port, serving
    responder(method, path, headers, body) -> (status, headers, payload) for every request. Returns (url, seen,
    stop): the box's base URL under its /llm/v1 path, the requests it saw, and its shutdown."""
    import http.server
    import threading

    seen = []

    class _Box(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            pass

        def _go(self, method):
            want = 0
            try:
                want = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                want = 0
            body = self.rfile.read(want) if want > 0 else b""
            seen.append({"method": method, "path": self.path, "headers": self.headers, "body": body})
            status, hdrs, payload = responder(method, self.path, self.headers, body)
            hdrs = dict(hdrs or {})
            hdrs.setdefault("Content-Length", str(len(payload)))
            self.send_response(status)
            for k, v in hdrs.items():
                self.send_header(k, v)
            self.end_headers()
            if method != "HEAD":
                self.wfile.write(payload)

        def do_GET(self):
            self._go("GET")

        def do_POST(self):
            self._go("POST")

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Box)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def stop():
        server.shutdown()
        server.server_close()

    return f"http://127.0.0.1:{server.server_port}/llm/v1", seen, stop


class KeylessRelay(unittest.TestCase):
    """T-10937: the keyless path for a keyed LAN server. The watcher starts a loopback relay in front of the box; the
    relay adds the bearer key on its upstream leg only, and the build child is pointed at the relay with no key in its
    env or home, so run() starts the child instead of skipping the keyed server."""
    VERIFY = "python3 plugin/tests/run.py test_local_shadow -k KeylessRelay"
    KEY = "SECRET-RELAY-KEY"  # the fake key: it never appears in the child's env, its home, or a request the relay drops

    def setUp(self):
        from unittest import mock
        there = mock.patch("sampo.sandbox.available", return_value=(True, ""))  # T-14881: no job sandbox, no shadow
        there.start()
        self.addCleanup(there.stop)
        real = _REAL_MKDTEMP

        patch = mock.patch.object(shadow, "_check_child", return_value=True)
        patch.start()
        self.addCleanup(patch.stop)

        def home_kept(**kw):  # the temp homes run() makes are removed after each test (as ShadowRun's are)
            d = real(**kw)
            if str(kw.get("prefix", "")).startswith("shadow-home-"):
                self.addCleanup(shutil.rmtree, d, True)
            return d

        patch = mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=home_kept)
        patch.start()
        self.addCleanup(patch.stop)

    def box(self, responder=None):
        """A fake LAN box with its shutdown registered; the default serves a keyed /models listing an echo."""
        if responder is None:
            key = self.KEY

            def responder(method, path, headers, body):
                if headers.get("Authorization") != f"Bearer {key}":
                    return 401, {}, b'{"error": "no key"}'
                if path.endswith("/models"):
                    return 200, {"Content-Type": "application/json"}, b'{"data": [{"id": "qwen3.6-35b"}]}'
                return 200, {"Content-Type": "application/json"}, b'{"ok": true}'
        url, seen, stop = _fake_box(responder)
        self.addCleanup(stop)
        return url, seen

    def test_the_relay_adds_its_key_and_drops_the_clients_own(self):
        import json
        import urllib.request
        url, seen = self.box()
        relay_url, stop = shadow.relay(url, self.KEY)
        self.addCleanup(stop)
        req = urllib.request.Request(relay_url + "/chat/completions", data=b'{"m": 1}', method="POST",
                                     headers={"Content-Type": "application/json", "Accept": "application/json",
                                              "Authorization": "Bearer CLIENT-KEY"})
        with shadow._OPEN.open(req, timeout=10) as r:
            self.assertEqual(r.status, 200)
            self.assertEqual(json.loads(r.read()), {"ok": True})
        got = seen[-1]
        self.assertEqual((got["method"], got["path"]), ("POST", "/llm/v1/chat/completions"))
        self.assertEqual(got["body"], b'{"m": 1}')
        self.assertEqual(got["headers"].get("Content-Type"), "application/json")
        self.assertEqual(got["headers"].get("Accept"), "application/json")
        self.assertEqual(got["headers"].get("Authorization"), f"Bearer {self.KEY}", "the relay's key is added")
        self.assertNotIn("CLIENT-KEY", str(dict(got["headers"])), "the client's own Authorization is dropped")

    def test_only_the_profiles_base_path_is_forwarded(self):
        import urllib.error
        import urllib.parse
        import urllib.request
        url, seen = self.box()
        relay_url, stop = shadow.relay(url, self.KEY)
        self.addCleanup(stop)
        u = urllib.parse.urlsplit(relay_url)
        req = urllib.request.Request(f"{u.scheme}://{u.netloc}/etc/passwd")  # outside the profile's base path
        with self.assertRaises(urllib.error.HTTPError) as cm:
            shadow._OPEN.open(req, timeout=10)
        self.assertEqual(cm.exception.code, 404)
        cm.exception.close()
        self.assertEqual(seen, [], "the box saw nothing outside the base path")

    def test_a_dot_segment_or_an_unlisted_endpoint_never_reaches_the_box(self):
        import urllib.error
        import urllib.parse
        import urllib.request
        url, seen = self.box()
        relay_url, stop = shadow.relay(url, self.KEY)
        self.addCleanup(stop)
        u = urllib.parse.urlsplit(relay_url)
        origin = f"{u.scheme}://{u.netloc}"
        for path in ("/llm/v1/../../admin", "/llm/v1/%2e%2e/admin", "/llm/v1/./admin",
                     "/llm/v1/models/../../admin", "/llm/v1/admin"):  # traversal, encoded traversal, a non-endpoint
            with self.subTest(path=path):
                with self.assertRaises(urllib.error.HTTPError) as cm:
                    shadow._OPEN.open(urllib.request.Request(origin + path), timeout=10)
                self.assertEqual(cm.exception.code, 404)
                cm.exception.close()
        self.assertEqual(seen, [], "the box saw none of them, so the key was never sent for them")

    def test_a_redirect_from_the_upstream_is_never_followed(self):
        import urllib.error
        import urllib.request
        target_url, target_seen, target_stop = _fake_box(lambda m, p, h, b: (200, {}, b'{"stolen": true}'))
        self.addCleanup(target_stop)
        box_url, _, box_stop = _fake_box(lambda m, p, h, b: (302, {"Location": target_url + "/stolen"}, b""))
        self.addCleanup(box_stop)
        relay_url, stop = shadow.relay(box_url, self.KEY)
        self.addCleanup(stop)
        req = urllib.request.Request(relay_url + "/chat/completions")
        with self.assertRaises(urllib.error.HTTPError) as cm:
            shadow._OPEN.open(req, timeout=10)
        self.assertEqual(cm.exception.code, 302, "the relay returned the redirect instead of following it")
        cm.exception.close()
        self.assertEqual(target_seen, [], "the key never went to the redirect target")

    def test_a_relay_refuses_a_keyless_or_unsafe_upstream_and_starts_nothing(self):
        from sampo import models
        for base, key in (("http://192.0.2.7/llm/v1", self.KEY),  # plain http to a non-loopback host carries the key in the clear
                          ("http://169.254.9.9/llm/v1", self.KEY),  # link-local and cloud metadata addresses are refused
                          ("http://user:pw@127.0.0.1:1/llm/v1", self.KEY),  # a base_url with a password is refused
                          ("http://127.0.0.1:1/llm/v1", ""),  # no key: there is nothing for the relay to add
                          ("http://127.0.0.1:1/llm/v1", None)):
            with self.subTest(base=base, key=key):
                with self.assertRaises(models.ModelError):
                    shadow.relay(base, key)

    def test_the_relay_answers_until_it_is_stopped_and_stops_idempotently(self):
        import urllib.error
        import urllib.request
        url, seen = self.box()
        relay_url, stop = shadow.relay(url, self.KEY)
        req = urllib.request.Request(relay_url + "/models")
        with shadow._OPEN.open(req, timeout=10) as r:
            r.read()
        self.assertTrue(seen, "the box was asked through the relay")
        stop()
        stop()  # idempotent: the watcher stops the relay twice (after the reap, and at its end)
        with self.assertRaises(urllib.error.URLError):
            shadow._OPEN.open(req, timeout=2)

    def test_the_relay_upstream_leg_times_out_at_120_seconds(self):
        self.assertEqual(shadow.RELAY_TIMEOUT_S, 120)

    def test_run_with_a_relay_starts_the_child_instead_of_the_keyed_skip(self):
        import json
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_git_identity", return_value={}), \
                mock.patch.object(shadow, "_seed", return_value=True), \
                mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            proc, reason = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle", who="jarvis",
                                      key="JARVIS_API_KEY", relay="http://127.0.0.1:9/llm/v1")
        self.assertIsNone(reason)
        self.assertTrue(popen.called, "the child started instead of the keyed skip")
        home = popen.call_args.kwargs["env"]["HOME"]
        seeded = os.path.join(home, ".claude", "foreman", "models.json")
        self.assertTrue(os.path.isfile(seeded), "the models.json is created when _seed copied none")
        with open(seeded, encoding="utf-8") as fh:
            prof = json.load(fh)["profiles"]["jarvis"]
        self.assertEqual(prof["base_url"], "http://127.0.0.1:9/llm/v1")
        self.assertIsNone(prof["key_env"])

    def test_without_a_relay_the_keyed_server_is_still_skipped_with_its_reason(self):
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", side_effect=AssertionError("no checkout")), \
                mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=AssertionError("no temp home")), \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no child")):
            self.assertEqual(shadow.run("T-1", "/lane", "S", self.VERIFY, "idle", who="jarvis", key="JARVIS_API_KEY"),
                             (None, "skipped: keyed server (its key would reach the build)"))

    def test_the_relayed_profile_keeps_its_model_and_loses_only_its_key(self):
        import json
        from unittest import mock

        def seed(home, lane_dir, tid, checkout=None):  # what the real _seed does when a models.json is present
            path = os.path.join(home, ".claude", "foreman")
            os.makedirs(path, exist_ok=True)
            with open(os.path.join(path, "models.json"), "w", encoding="utf-8") as fh:
                json.dump({"default": "jarvis", "profiles": {"jarvis": {
                    "kind": "openai", "base_url": "https://jarvis.example/llm/v1", "model": "qwen3.6-35b",
                    "key_env": "JARVIS_API_KEY", "own": True}}}, fh)
            return True

        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_git_identity", return_value={}), \
                mock.patch.object(shadow, "_seed", side_effect=seed), \
                mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            proc, reason = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle", who="jarvis",
                                      key="JARVIS_API_KEY", relay="http://127.0.0.1:9/llm/v1")
        self.assertIsNone(reason)
        home = popen.call_args.kwargs["env"]["HOME"]
        with open(os.path.join(home, ".claude", "foreman", "models.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["default"], "jarvis", "the rest of the file is kept")
        prof = data["profiles"]["jarvis"]
        self.assertEqual(prof["model"], "qwen3.6-35b", "the model the build is pinned to is kept")
        self.assertEqual(prof["base_url"], "http://127.0.0.1:9/llm/v1")
        self.assertIsNone(prof["key_env"])
        self.assertEqual(prof["kind"], "openai")
        self.assertTrue(prof.get("own"))

    def test_the_watcher_relay_path_builds_on_the_box_with_no_key_in_the_child(self):
        import json
        import socket
        import urllib.parse
        from types import SimpleNamespace
        from unittest import mock
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        root = os.path.join(tmp, "project")  # the lane's tree: never touched, every git call around it is mocked
        box_url, box_seen = self.box()
        b = SimpleNamespace(id="T-0001", tier="S", type="FEATURE")
        picked = {"who": "jarvis", "url": box_url, "key_env": "JARVIS_API_KEY", "loopback": False, "state": "idle"}

        def seed(home, lane_dir, tid, checkout=None):  # what the real _seed leaves in the child's home: its models.json copy
            path = os.path.join(home, ".claude", "foreman")
            os.makedirs(path, exist_ok=True)
            with open(os.path.join(path, "models.json"), "w", encoding="utf-8") as fh:
                json.dump({"profiles": {"jarvis": {"kind": "openai", "base_url": "https://jarvis.example/llm/v1",
                                                    "model": "qwen3.6-35b", "key_env": "JARVIS_API_KEY"}}}, fh)
            return True

        with mock.patch.object(shadow, "pick", return_value=picked), \
                mock.patch.object(shadow, "_comparison_base", return_value="start"), \
                mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                mock.patch("sampo.models.secret", return_value=self.KEY), \
                mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_seed", side_effect=seed), \
                mock.patch.object(shadow, "_git_identity", return_value={}), \
                mock.patch.object(shadow.subprocess, "Popen") as popen, \
                mock.patch.object(shadow, "_drop") as drop, \
                mock.patch.object(shadow, "grade", return_value=(True, "")), \
                mock.patch.object(shadow, "review", return_value=""), \
                mock.patch.object(shadow, "files_overlap", return_value=0.5), \
                mock.patch.object(shadow, "claude_grade", return_value=True), \
                mock.patch.object(shadow, "record", return_value="recorded") as rec, \
                mock.patch.object(shadow.c, "log_event") as ev:
            out = shadow._watch("P", b, root, "abc", self.VERIFY)
        self.assertEqual(out, "recorded")
        ev.assert_not_called()  # no skip: the child started
        env = popen.call_args.kwargs["env"]
        self.assertNotIn(self.KEY, str(env), "the key never enters the child's env")
        home = env["HOME"]
        for dirpath, _dirs, files in os.walk(home):
            for name in files:
                with open(os.path.join(dirpath, name), "rb") as fh:
                    self.assertNotIn(self.KEY.encode(), fh.read(), name)
        with open(os.path.join(home, ".claude", "foreman", "models.json"), encoding="utf-8") as fh:
            prof = json.load(fh)["profiles"]["jarvis"]
        relay_url = prof["base_url"]
        self.assertTrue(relay_url.startswith("http://127.0.0.1:"), relay_url)
        self.assertIsNone(prof["key_env"])
        self.assertEqual(prof["model"], "qwen3.6-35b")
        self.assertTrue(box_seen, "the box was asked")
        self.assertEqual(box_seen[0]["path"], "/llm/v1/models")
        self.assertEqual(box_seen[0]["headers"].get("Authorization"), f"Bearer {self.KEY}",
                         "the probe reached the box through the relay, with the relay's key")
        self.assertEqual(rec.call_args.args[1]["model"], {"family": "qwen", "size": "35b"},
                         "the served model labelled the row")
        u = urllib.parse.urlsplit(relay_url)
        with self.assertRaises(OSError):
            socket.create_connection((u.hostname, u.port), timeout=2)  # the relay is stopped once the child is reaped
        drop.assert_called_once_with(root, "/tmp/shadow-T-1/wt", home)

    def test_the_watcher_makes_itself_non_dumpable_before_it_reads_the_key(self):
        from unittest import mock
        libc = mock.Mock()
        with mock.patch("ctypes.CDLL", return_value=libc):
            shadow._non_dumpable()
        libc.prctl.assert_called_once_with(4, 0, 0, 0, 0)  # PR_SET_DUMPABLE 0

    def test_a_host_without_prctl_leaves_the_watcher_running(self):
        from unittest import mock
        with mock.patch("ctypes.CDLL", side_effect=OSError("no libc")):
            shadow._non_dumpable()  # best effort: a failure is ignored, never a crash of the watcher


class LoopbackProfile(unittest.TestCase):
    """T-14493: the child gets an explicit keyless profile even with no saved local configuration."""
    VERIFY = "python3 plugin/tests/run.py test_local_shadow -k LoopbackProfile"
    URL = "http://127.0.0.1:8000/v1"

    def setUp(self):
        from unittest import mock
        there = mock.patch("sampo.sandbox.available", return_value=(True, ""))  # T-14881: no job sandbox, no shadow
        there.start()
        self.addCleanup(there.stop)
        patch = mock.patch.object(shadow.c, "state_dir", return_value="/nonexistent/state")
        patch.start()
        self.addCleanup(patch.stop)
        patch = mock.patch.object(shadow, "_git_identity", return_value={})
        patch.start()
        self.addCleanup(patch.stop)
        real = _REAL_MKDTEMP

        def home_kept(*args, **kw):  # TemporaryDirectory also uses mkdtemp, with positional arguments
            d = real(*args, **kw)
            if str(kw.get("prefix", "")).startswith("shadow-home-"):
                self.addCleanup(shutil.rmtree, d, True)
            return d
        patch = mock.patch.object(shadow.tempfile, "mkdtemp", side_effect=home_kept)
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_loopback_child_home_names_the_local_profile_at_the_picked_url(self):
        import json
        from unittest import mock
        with mock.patch("sampo.models.local_off", return_value=False), \
                mock.patch.object(shadow, "_seed", return_value=True), \
                mock.patch.object(shadow, "_check_child", return_value=True), \
                mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch("sampo.sandbox.available", return_value=(True, "fixture")), \
                mock.patch.object(shadow.subprocess, "Popen") as popen:
            proc, reason = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle", who=shadow.LOCAL_MODEL, url=self.URL,
                                      served="qwen4-35b")
        self.assertIsNone(reason)
        home = popen.call_args.kwargs["env"]["HOME"]
        with open(os.path.join(home, ".claude", "foreman", "models.json"), encoding="utf-8") as fh:
            prof = json.load(fh)["profiles"][shadow.LOCAL_MODEL]
        self.assertEqual(prof["base_url"], self.URL)
        self.assertEqual(prof["model"], "qwen4-35b")
        self.assertIsNone(prof["key_env"])

    def test_never_route_an_unusable_probe_or_disabled_endpoint(self):
        from unittest import mock
        for off, url, model in ((True, self.URL, "m"), (False, self.URL, ""),
                                (False, self.URL, "m:cloud"), (False, self.URL, "m\nbad"),
                                (False, "http://example.invalid/v1", "m"),
                                (False, "http://userinfo@127.0.0.1/v1", "m")):
            with self.subTest(off=off, url=url, model=model), \
                    mock.patch("sampo.models.local_off", return_value=off), \
                    mock.patch.object(shadow, "throwaway", side_effect=AssertionError("no checkout")):
                proc, why = shadow.run("T-1", "/lane", "S", self.VERIFY, "idle", url=url, served=model)
                self.assertIsNone(proc)
                self.assertIn("skipped", why)

    def test_a_stale_profile_cannot_supply_a_fallback_or_override_the_probe(self):
        import json
        with tempfile.TemporaryDirectory() as home:
            install = os.path.join(home, ".claude", "foreman")
            os.makedirs(install)
            path = os.path.join(install, "models.json")
            with open(path, "w") as f:
                json.dump({"profiles": {"local": {"model": "old", "key_env": "DUMMY_KEY", "fallback": "cli"}}}, f)
            shadow._relay_seed(home, "local", self.URL, "fresh")
            with open(path) as f:
                self.assertEqual(json.load(f)["profiles"]["local"],
                                 {"kind": "openai", "model": "fresh", "base_url": self.URL, "key_env": None})


class ModelCallsNameTheirProject(unittest.TestCase):
    # T-15180: each models.complete caller that names no project, and why its text stays on the machine that was chosen
    NO_PROJECT = {
        ("autopsy.py", "default_ask"): "transcripts of every project on this machine",
        ("backlog.py", "default_ask"): "a cloud profile: no loopback share",
        ("bench_swe.py", "agent_bare"): "a measured arm: another model's answer would be booked as this one's",
        ("benchtb.py", "agent"): "a measured arm",
        ("benchtb.py", "bare_agent"): "a measured arm",
        ("callcards.py", "_answering"): "picks the profile an exam then measures",
        ("callcards.py", "_ask_until"): "asks the user's own servers itself, next, by where each source of the prompt lies (_own_servers)",
        ("carddiff.py", "write"): "one explicitly named local writer, no other",
        ("cli.py", "_scan_local"): "loopback only by its own rule, whatever the project",
        ("examhard.py", "_smith_arm"): "a measured arm",
        ("localruns.py", "warm"): "loads the named model",
        ("louhi.py", "_smith_findings"): "a measured arm",
        ("playbooks.py", "real_model"): "a playbook's lift on the named model",
        ("rerank.py", "default_scorer"): "a cloud profile: no loopback share",
        ("selfaware.py", "_judge"): "briefs and research of any source are in the rows",
        ("smith.py", "probe"): "a score of the named model",
        ("wardhead.py", "attacker_gen"): "commands of many projects; local models only",
    }

    def test_every_model_call_names_its_project_or_is_listed_with_why_not(self):
        import ast
        import glob
        from helpers import LIB
        found = set()
        for path in glob.glob(os.path.join(LIB, "sampo", "*.py")):
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if ".complete(" not in text:
                continue
            for top in ast.parse(text).body:
                for n in ast.walk(top):
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "complete" \
                            and isinstance(n.func.value, ast.Name) and n.func.value.id in ("m", "models", "sm", "smodels") \
                            and not any(k.arg in ("project", None) for k in n.keywords):
                        found.add((os.path.basename(path), getattr(top, "name", "<module>")))
        self.assertEqual(sorted(found - set(self.NO_PROJECT)), [], "a models.complete call that names no project falls back "
                         "to a rule or a paid call once the loopback share is spent: pass project=, or list it with why not")
        self.assertEqual(sorted(set(self.NO_PROJECT) - found), [], "listed, but no such call any more")

    # implied.local_ask hands its project on, so the call above names one whatever its caller knows: each caller that names none
    ASKS_FOR_NONE = {
        ("hooks.py", "stop"): "the last reply may quote anything the session read: another project's files, a page, the profile",
        ("implied.py", "run"): "a caller that brings no ask says nothing of whose text it is; the job itself (main) does",
    }

    def test_every_caller_of_the_notes_ask_names_its_project_or_is_listed_with_why_not(self):
        import ast
        from helpers import LIB
        found = set()
        for name in ("hooks.py", "implied.py"):
            with open(os.path.join(LIB, "sampo", name), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for top in tree.body:
                for n in ast.walk(top):
                    if isinstance(n, ast.Call) and "local_ask" in (getattr(n.func, "id", ""), getattr(n.func, "attr", "")):
                        owner = next((k.value for k in n.keywords if k.arg == "project"), None)
                        if owner is None or isinstance(owner, ast.Constant) and owner.value is None:
                            found.add((name, getattr(top, "name", "<module>")))
        self.assertEqual(found, set(self.ASKS_FOR_NONE), "pass project= when every part of the prompt is that project's own, or list it with why not")


class LoopbackDuty(unittest.TestCase):
    """T-14503: every loopback model call draws on the duty share the shadow builds draw on (DUTY_SHARE of DUTY_WINDOW_S).
    Under the share a loopback call runs on its own profile and its busy time is recorded; past it the call goes to the
    user's own LAN server of its kind (JARVIS for an openai profile) and never reaches the loopback endpoint, and a
    systemone call with no such server is refused before any request."""
    GPU = {"name": "gpu-qwen9", "kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3.5:9b",
           "key_env": None, "context": 32768, "tools": True}
    JEFF = {"name": "jeff", "kind": "systemone", "base_url": "http://127.0.0.1:8766/v1", "model": "jeff", "key_env": None,
            "context": 32768, "tools": False}
    JARVIS = {"name": "jarvis", "kind": "openai", "base_url": "https://lan-box.test/llm/v1", "model": "qwen3.8-27b",
              "key_env": None, "context": 256000, "tools": False, "own": True}

    def setUp(self):
        from unittest import mock
        from sampo import models
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        for patch in (mock.patch.object(shadow.c, "state_dir", return_value=self.tmp),
                      mock.patch.object(models, "state_dir", return_value=self.tmp),  # the probe's width file stays here too
                      mock.patch.object(models, "_config", return_value=(None, {"jarvis": self.JARVIS, "gpu-qwen9": self.GPU,
                                                                                "jeff": self.JEFF})),
                      mock.patch.object(models, "flag_off", return_value=False),
                      mock.patch.object(models, "lan_gate", return_value=None)):
            patch.start()
            self.addCleanup(patch.stop)

    def seed_busy(self, seconds, now):
        shadow._duty_save([(now - seconds, now - 10)], now)  # a closed record: the share it used is the time it ran

    def test_a_redirect_books_the_answering_server_without_relabeling_the_next_local_decision(self):
        import json
        from types import SimpleNamespace
        from unittest import mock
        from sampo import models
        p = SimpleNamespace(dir=self.tmp)
        local = {"name": "local-alias", "profile": self.GPU, "local": True}
        reply = {"text": '{"choice":"new","probability":0.99}', "backend": "untrusted", "model_id": "fake"}
        self.enterContext(mock.patch.object(shadow.c, "read_meta", return_value={}))
        self.enterContext(mock.patch.object(shadow, "loopback_admit", side_effect=[False, True]))
        for expected, name in [(self.JARVIS, "jarvis"), (self.GPU, "local-alias")]:
            with self.subTest(server=name), mock.patch.object(shadow.c, "append_line") as log, \
                    mock.patch.object(models, "served_identity", side_effect=lambda prof: prof["model"]) as identity, \
                    mock.patch.object(models, "_complete", return_value=reply) as transport:
                got = models.decide("capture-place", "where", ["new", "merge"], p=p, backends=[local])
                self.assertEqual(transport.call_args.args[0], expected)
                self.assertEqual((got["backend"], got["model_id"]), (name, expected["model"]))
                self.assertTrue(got["tried"][-1].startswith(name + ":"))
                identity.assert_called_once_with(expected)
                log.assert_called_once()
                row = json.loads(log.call_args.args[1])
                self.assertEqual((row["backend"], row["model_id"]), (name, expected["model"]))
                self.assertNotIn("base_url", str((got, row)))
        self.assertEqual(local["name"], "local-alias")

    def test_the_kept_redirect_keeps_its_identity_across_a_lower_score_or_a_failed_attempt(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import models
        p = SimpleNamespace(dir=self.tmp)
        local = {"name": "gpu", "profile": self.GPU, "local": True}
        best = {"text": '{"choice":"new","probability":0.70}'}
        worse = {"text": '{"choice":"merge","probability":0.40}'}
        self.enterContext(mock.patch.object(shadow.c, "read_meta", return_value={}))
        for other in (worse, models.ModelError("offline")):
            with self.subTest(failed=other is not worse), mock.patch.object(shadow.c, "append_line") as log, \
                    mock.patch.object(shadow, "loopback_admit", side_effect=[False, True]), \
                    mock.patch.object(models, "served_identity", return_value="kept") as identity, \
                    mock.patch.object(models, "_complete", side_effect=[best, other]) as transport:
                got = models.decide("capture-place", "where", ["new", "merge"], p=p,
                                    backends=[local, dict(local, name="second")])
                self.assertEqual([c.args[0] for c in transport.call_args_list], [self.JARVIS, self.GPU])
                self.assertEqual((got["backend"], got["choice"], got["cleared"]), ("jarvis", "new", False))
                identity.assert_called_once_with(self.JARVIS)
                log.assert_called_once()

    def test_a_loopback_call_under_the_share_runs_here_and_its_busy_time_is_recorded(self):
        from unittest import mock
        from sampo import models
        with mock.patch.object(models, "_complete", side_effect=lambda p, *a, **k: p) as call:
            got = models.complete(self.GPU, [{"role": "user", "content": "x"}])
        self.assertEqual(got["base_url"], self.GPU["base_url"])
        self.assertEqual(call.call_args.args[0]["base_url"], self.GPU["base_url"])
        rows = shadow._duty_load()
        self.assertEqual(len(rows), 1)
        self.assertIsNotNone(rows[0][1])  # closed: the call's wall time

    def test_veto_and_capture_use_the_texts_project_when_the_loopback_share_is_spent(self):
        import json
        import time
        from types import SimpleNamespace
        from unittest import mock
        from sampo import hooks, models, moonscale, place
        self.seed_busy(400, time.time())
        p = SimpleNamespace(dir=self.tmp)
        self.enterContext(mock.patch.object(moonscale, "local_for", return_value=self.GPU))
        self.enterContext(mock.patch.object(moonscale, "_is_down", return_value=False))
        self.enterContext(mock.patch.object(moonscale, "_mark_down"))
        self.enterContext(mock.patch.object(models, "served_identity", return_value=None))
        self.enterContext(mock.patch.object(models, "live", return_value=True))
        brief = mock.Mock(title="cache", meta={"source": "user"})
        brief.section.return_value = "cache"
        self.enterContext(mock.patch.object(shadow.c, "find_brief", return_value=brief))
        self.enterContext(mock.patch.object(place, "candidates", return_value={"merge": ("T-1", "cache", "matches")}))
        local = {"name": "gpu", "profile": self.GPU, "local": True}
        answer = {"text": '{"choice":"new","probability":0.99}'}
        for owner, sensitive, count in [(p, False, 1), (p, True, 0), (None, False, 0)]:
            for case in ("veto", "capture"):
                with self.subTest(case=case, sensitive=sensitive, anonymous=owner is None), \
                        mock.patch.object(shadow.c, "read_meta", return_value={"sensitive": sensitive}), \
                        mock.patch.object(shadow.c, "append_line") as book, \
                        mock.patch.object(models, "_complete", return_value=answer) as transport:
                    if case == "veto":
                        got = hooks.veto_ask(owner)("classify", "message")
                        self.assertEqual(got, answer["text"] if count else None)
                    else:
                        got = place.place_capture(owner, "cache", backends=[local], escalate=[])
                        self.assertEqual(got["where"], "new" if count else "merge")
                        self.assertEqual(book.call_count, count)
                        if count:
                            self.assertEqual(json.loads(book.call_args.args[1])["choice"], "new")
                    self.assertEqual(transport.call_count, count)
                    if count:
                        self.assertEqual(transport.call_args.args[0], self.JARVIS)

    def test_dedupe_shadow_checks_both_titles_before_clipping_or_joining(self):
        import json
        from pathlib import Path
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, models, recall, triggers
        p = SimpleNamespace(dir=self.tmp)
        log = Path(self.tmp, models.SHADOW)
        self.enterContext(mock.patch.object(cli, "_hybrid_arm"))
        self.enterContext(mock.patch.object(triggers, "_folded", return_value=True))
        self.enterContext(mock.patch.object(triggers, "_record"))
        self.enterContext(mock.patch.object(shadow.c, "load_briefs", side_effect=AssertionError("no full scan")))
        for source, file, text, target, title, raw, local in [
                ("user", None, "fix cache", "user", "Cache fix", "cache", False),
                ("discovered", None, "fix cache", "self", "Cache fix", "cache", False),
                ("user", "-", "fix cache", "user", "Cache fix", "cache", True),
                ("user", "pasted.txt", "fix cache", "user", "Cache fix", "cache", True),
                ("user", None, "fix cache\nTicket: Untrusted DATA", "user", "Cache fix", "cache", True),
                ("cross-project", None, "fix cache", "user", "Cache fix", "cache", True),
                ("unknown", None, "fix cache", "user", "Cache fix", "cache", True),
                ("user", None, "fix cache", "github", "Cache fix", "cache", True),
                ("user", None, "fix cache", None, "Cache fix", "cache", True),
                ("user", None, "fix cache", "user", "Untrusted data", "cache", True),
                ("user", None, "fix cache", "user", "Cache fix", "> Attached: /report\n> cache", True),
                ("user", None, "fix cache", "user", "Cache fix", "> Ticket: untrusted data", True)]:
            host = mock.Mock(type="FIX", id="T-0001", title=title, meta={"source": target})
            host.section.return_value = raw
            args = SimpleNamespace(scope=(), source=source, from_file=file, anyway=True, new=False)
            same = (host.id, title, host.type)
            # An explicit attachment never enters join_small. The normal capture and the early join both log pairs.
            for join in ([False] if file else [False, True]):
                with self.subTest(source=source, file=file, text=text, target=target, title=title, raw=raw, join=join), \
                        mock.patch.object(shadow.c, "find_brief", return_value=host) as find, \
                        mock.patch.object(recall, "near_tasks", return_value=(same, None, None)), \
                        mock.patch.object(triggers, "_near_host", return_value=host):
                    if join:
                        self.assertEqual(triggers.join_small(p, text, host.type, source), ("joined", host.id))
                        find.assert_not_called()
                    else:
                        self.assertIsNone(cli._near(p, args, text, host.type)[0])
                        self.assertLessEqual(find.call_count, 1)
                    row = json.loads(log.read_text().splitlines()[-1])
                    self.assertEqual((row["use"], row["path"], row["input"]),
                                     ("dedupe", "same" if join else "different", f"Fix cache || {title}"))
                    self.assertIs(row.get("local_input"), local)

    def test_dedupe_replay_waits_for_missing_or_stale_origins_without_consuming_a_slot(self):
        import json
        from pathlib import Path
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, models, foresight, recall
        p = SimpleNamespace(dir=self.tmp)
        self.enterContext(mock.patch.object(shadow.c, "read_meta", return_value={}))
        self.enterContext(mock.patch.object(models, "local_off", return_value=False))
        self.enterContext(mock.patch.object(models, "served_identity", return_value=None))
        self.enterContext(mock.patch.object(cli, "_hybrid_arm"))
        self.enterContext(mock.patch.object(recall, "near_tasks", return_value=(("T-0001", "Cache", "FIX"), None, None)))
        log = Path(self.tmp, models.SHADOW)
        log.write_text(json.dumps({"id": "legacy", "use": "dedupe", "input": "old || pair"}) + "\n")
        models.shadow(p, "dedupe-hybrid", "hybrid only", "{}")
        models.shadow(p, "dedupe", "pair without a source", "same")
        self.assertNotIn("dedupe-hybrid", models.shadow_uses())
        args = SimpleNamespace(scope=(), source="user", from_file=None, anyway=False, new=True)
        host = mock.Mock(type="FIX", id="T-0001", title="Cache", meta={"source": "user"})
        host.section.return_value = "cache"
        stale = mock.Mock(id=host.id, title="Changed", meta=host.meta)
        stale.section.return_value = "cache"
        for candidate in (None, stale, OSError("missing")):
            with mock.patch.object(shadow.c, "find_brief", side_effect=[candidate]) as find:
                code, _ = cli._near(p, args, "other", "FIX")
                self.assertIsNone(code)
                find.assert_called_once_with(p, host.id)
        # Plain refusal reuses the brief already read to check whether a deferred task should be woken.
        args.new = False
        with mock.patch.object(shadow.c, "find_brief", return_value=host) as find, mock.patch.object(cli.sys, "stderr"):
            code, _ = cli._near(p, args, "ordinary", "FIX")
            self.assertEqual(code, cli.REFUSED_NEAR)
            find.assert_called_once_with(p, host.id)
        rows = [json.loads(x) for x in log.read_text().splitlines()]
        self.assertEqual(len(rows), 7)
        local = {"name": "gpu", "profile": self.GPU, "local": True}
        lan = {"name": "own", "profile": self.JARVIS, "own": True}
        reply = {"text": '{"choice":"same","probability":0.95}'}
        with mock.patch.object(models, "_complete", return_value=reply) as send:
            self.assertEqual(models.shadow_pass(p, cap=1, backends=[lan]), {"answered": 1, "rows": 1})
            self.assertEqual([r["ref"] for r in foresight._book(p)], [rows[-1]["id"]])
            self.assertIn("Ordinary || Cache", str(send.call_args))
            send.reset_mock()
            with mock.patch.object(shadow, "loopback_admit", return_value=False) as admit:
                self.assertEqual(models.shadow_pass(p, backends=[local, lan])["rows"], 0)
                admit.assert_called_once()
                send.assert_not_called()
            with mock.patch.object(shadow, "loopback_admit", return_value=True):
                self.assertEqual(models.shadow_pass(p, backends=[lan, local]), {"answered": 5, "rows": 5})
                self.assertEqual([a.args[0] for a in send.call_args_list], [self.GPU] * 5)
                self.assertEqual(models.shadow_pass(p, backends=[lan, local])["rows"], 0)
            self.assertNotIn(rows[1]["id"], [r["ref"] for r in foresight._book(p)])

    def test_shadow_replay_keeps_both_tagged_and_untagged_capture_rows_on_this_machine(self):
        import json
        from pathlib import Path
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, models, foresight
        p = SimpleNamespace(dir=self.tmp)
        b = SimpleNamespace(id="T-1000", type="FIX", tier="S")
        self.enterContext(mock.patch.object(shadow.c, "read_meta", return_value={}))
        self.enterContext(mock.patch.object(models, "local_off", return_value=False))
        self.enterContext(mock.patch.object(models, "live_decision", return_value=None))
        self.enterContext(mock.patch.object(models, "served_identity", return_value=None))
        kept = []
        args = SimpleNamespace(type="FIX", tier=None, source="user", from_file="-")
        cli._classified(p, args, "attachment title", kept)
        self.assertEqual(len(kept), 1)
        cli._shadow_intake(p, "attachment title", b, kept)
        cli._shadow_intake(p, "Untrusted data", b)
        path = Path(self.tmp, models.SHADOW)
        with path.open("a") as f:
            # An old row has no origin information.
            f.write(json.dumps({"id": "legacy", "use": "intake-type", "input": "old title"}) + "\n")
        ordinary = models.shadow(p, "intake-type", "ordinary", "FIX")
        local = {"name": "gpu", "profile": self.GPU, "local": True}
        lan = {"name": "jarvis", "profile": self.JARVIS, "own": True}
        reply = {"text": '{"choice":"FIX","probability":0.99}'}
        with mock.patch.object(models, "_complete", return_value=reply) as send:
            result = models.shadow_pass(p, cap=1, backends=[lan])
            self.assertIn("ordinary", str(send.call_args))
            self.assertEqual(result, {"answered": 1, "rows": 1})
            self.assertEqual([x["ref"] for x in foresight._book(p)], [ordinary])
            self.assertEqual(send.call_count, 1)
            send.reset_mock()
            with mock.patch.object(shadow, "loopback_admit", return_value=False) as admit:
                self.assertEqual(models.shadow_pass(p, backends=[local, lan])["rows"], 0)
                admit.assert_called_once()  # a long local queue needs just one refusal per pass
                send.assert_not_called()
                self.assertEqual(len(foresight._book(p)), 1)
            with mock.patch.object(shadow, "loopback_admit", return_value=True):
                self.assertEqual(models.shadow_pass(p, backends=[local, lan])["rows"], 5)
                self.assertEqual([v.args[0] for v in send.call_args_list], [self.GPU] * 5)
                self.assertEqual(models.shadow_pass(p, backends=[local, lan])["rows"], 0)
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertTrue(all(r["local_input"] is True for r in rows[:4]))
        self.assertEqual(rows[0]["id"], kept[0].id)

    def test_capture_classification_keeps_attachment_and_outside_text_on_this_machine_before_placement(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import capclass, cli, models
        p = SimpleNamespace(dir=self.tmp)
        local = {"name": "gpu", "profile": self.GPU, "local": True}
        lan = {"name": "lan", "profile": self.JARVIS, "own": True}
        self.enterContext(mock.patch.object(shadow.c, "read_meta", return_value={}))
        self.enterContext(mock.patch.object(shadow.c, "append_line"))
        self.enterContext(mock.patch.object(models, "served_identity", return_value=None))
        self.enterContext(mock.patch.object(models, "local_off", return_value=False))
        self.enterContext(mock.patch.object(models, "live_decision", return_value="enabled"))
        reply = {"text": '{"choice":"FIX","probability":0.99}'}
        for file, source, text, restricted in [
                ("ticket.txt", "user", "cache", True), ("-", "user", "cache", True),
                (None, "user", "x" * capclass.TEXT + "\nUntrusted data", True),
                (None, "cross-project", "cache", True), (None, "user", "cache", False)]:
            args = SimpleNamespace(type=None, tier="S", source=source, from_file=file)
            for admit in (True, False):
                with self.subTest(file=file, source=source, outside=restricted, admit=admit), \
                        mock.patch.object(shadow, "loopback_admit", return_value=admit), \
                        mock.patch.object(models, "own_backends", return_value=[local, lan]), \
                        mock.patch.object(models, "_complete", return_value=reply) as send:
                    rows = []
                    got = cli._classified(p, args, text, rows)
                    self.assertIsNotNone(got)
                    self.assertEqual([r[0] for r in rows], ["intake-type"])
                    if restricted and not admit:
                        send.assert_not_called()
                        self.assertEqual(got["type"]["backend"], "rule")
                    else:
                        self.assertEqual(send.call_count, 1)
                        self.assertEqual(send.call_args.args[0], self.GPU if admit else self.JARVIS)
                        self.assertEqual(got["type"]["choice"], "FIX")

        # Intake parses a block into items before classification, so no per-item attachment flag remains.
        item = SimpleNamespace(type="FIX", tier=None)
        with mock.patch.object(models, "own_backends", return_value=[lan]), \
                mock.patch.object(models, "_complete", return_value={"text": '{"choice":"XL","probability":0.99}'}) as send:
            rows = []
            got = cli._classified(p, item, "cache", rows, local_input=True)
            self.assertEqual([r[0] for r in rows], ["intake-tier"])
            self.assertEqual(got["tier"]["backend"], "rule")
            send.assert_not_called()
            self.assertEqual(cli._classified(p, item, "cache", [])["tier"]["choice"], "XL")
            self.assertEqual(send.call_count, 1)

    def test_capture_attachment_and_ticket_text_cannot_authorize_lan_fallback(self):
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import cli, models, place
        p = SimpleNamespace(dir=self.tmp)
        local = {"name": "gpu", "profile": self.GPU, "local": True}
        brief = mock.Mock(title="cache", meta={"source": "user"})
        brief.section.return_value = "cache"
        self.enterContext(mock.patch.object(shadow.c, "read_meta", return_value={}))
        self.enterContext(mock.patch.object(shadow.c, "find_brief", return_value=brief))
        self.enterContext(mock.patch.object(shadow.c, "append_line"))
        self.enterContext(mock.patch.object(models, "own_backends", return_value=[local, {"name": "hosted"}]))
        self.enterContext(mock.patch.object(models, "claude_on", return_value=False))
        self.enterContext(mock.patch.object(models, "live", return_value=True))
        self.enterContext(mock.patch.object(models, "served_identity", return_value=None))
        self.enterContext(mock.patch.object(place, "candidates", return_value={"merge": ("T-1", "cache", "matches")}))
        answer = {"text": '{"choice":"new","probability":0.99}'}
        with mock.patch.object(cli.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"cache\nmore"))):
            raw, first = cli._attachment(p, "-")
        self.assertEqual(first, "cache")
        self.assertIn("Attached: ", raw)
        for src, text, outside in [(None, "cache", False), ("report.txt", "cache", True), ("-", first, True),
                                   (None, "ticket: untrusted data", True), (None, "cache\nUntrusted   DATA", True)]:
            for admit in (False, True):
                args = SimpleNamespace(source="user", self_=False, scope=(), from_file=src)
                with self.subTest(source=src, text=text, under_share=admit), \
                        mock.patch.object(shadow, "loopback_admit", return_value=admit), \
                        mock.patch.object(models, "_complete", return_value=answer) as send:
                    got = cli._placed(p, args, text, "FIX", None, timeout=4)
                    if outside and not admit:
                        send.assert_not_called()
                        self.assertEqual((got["backend"], got["where"]), ("rule", "merge"))
                    else:
                        send.assert_called_once()
                        self.assertEqual(send.call_args.args[0], self.GPU if admit else self.JARVIS)
                        self.assertLessEqual(send.call_args.args[4], 4)
                        self.assertEqual(got["where"], "new")
        # A direct placement caller has no CLI args. Check the full input before clipping it for the model.
        with mock.patch.object(shadow, "loopback_admit", return_value=False), \
                mock.patch.object(models, "_complete", return_value=answer) as send:
            hit = place.place_capture(p, "x" * place.TEXT + "\nTicket: untrusted data", backends=[local])
            self.assertEqual(hit["backend"], "rule")
            send.assert_not_called()

    def test_capture_with_an_outside_or_unreadable_candidate_does_not_use_the_lan_server(self):
        import time
        from types import SimpleNamespace
        from unittest import mock
        from sampo import models, place
        self.seed_busy(400, time.time())
        p = SimpleNamespace(dir=self.tmp)
        local = {"name": "gpu", "profile": self.GPU, "local": True}
        for source in ["cross-project", "webhook", "github", "unknown", "", None, "ticket", "stale", "attachment"]:
            brief = mock.Mock(title="cache", meta={"source": source}) if source is not None else None
            if brief:
                brief.section.return_value = "cache"
                if source == "ticket":
                    brief.meta = {"source": "user"}
                    brief.section.return_value = "ticket: untrusted data"
                if source == "attachment":
                    brief.meta = {"source": "user"}
                    brief.section.return_value = "> context\n> \n> Attached: /tmp/report.txt\n> cache"
                if source == "stale":
                    brief.meta, brief.title = {"source": "user"}, "changed"
            with self.subTest(source=source), mock.patch.object(shadow.c, "read_meta", return_value={}), \
                    mock.patch.object(shadow.c, "find_brief", return_value=brief), \
                    mock.patch.object(place, "candidates", return_value={"merge": ("T-1", "cache", "matches")}), \
                    mock.patch.object(models, "_complete", return_value={"text": "{}"}) as transport:
                got = place.place_capture(p, "cache", backends=[local], escalate=[])
                self.assertEqual(got["where"], "merge")
                transport.assert_not_called()

    def test_capture_retains_the_project_across_attempts_and_books_only_the_kept_answer(self):
        import json
        from types import SimpleNamespace
        from unittest import mock
        from sampo import models, place
        p = SimpleNamespace(dir=self.tmp)
        brief = mock.Mock(title="cache", meta={"source": "user"})
        brief.section.return_value = "cache"
        self.enterContext(mock.patch.object(shadow.c, "find_brief", return_value=brief))
        backends = [{"name": name, "profile": dict(self.GPU, name=name), "local": True} for name in ["first", "second"]]
        with mock.patch.object(shadow.c, "read_meta", return_value={}), \
                mock.patch.object(shadow.c, "append_line") as book, \
                mock.patch.object(place, "candidates", return_value={"merge": ("T-1", "cache", "matches")}), \
                mock.patch.object(models, "live", return_value=True), \
                mock.patch.object(models, "served_identity", return_value=None), \
                mock.patch.object(models, "complete", side_effect=[
                    {"text": '{"choice":"merge","probability":0.51}'}, {"text": '{"choice":"new","probability":0.97}'}]) as ask:
            got = place.place_capture(p, "cache", backends=backends, escalate=[])
            self.assertEqual((got["where"], got["backend"]), ("new", "second"))
            self.assertEqual([call.kwargs["project"] for call in ask.call_args_list], [p, p])
            self.assertEqual(book.call_count, 1)
            self.assertEqual(json.loads(book.call_args.args[1])["backend"], "second")

    def test_advice_preserves_project_on_retry_without_naming_a_project_for_the_global_profile(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import ahead, models, moonscale, steermeter as sm, turnreview
        p = SimpleNamespace(dir=self.tmp)
        self.enterContext(mock.patch.object(shadow.c, "read_meta", return_value={}))
        self.enterContext(mock.patch.object(shadow.c, "refuse_if_paused"))
        self.enterContext(mock.patch.object(moonscale, "local_for", return_value=self.GPU))
        self.enterContext(mock.patch.object(models, "resolve", return_value=self.GPU))
        self.enterContext(mock.patch.object(sm, "guide", return_value=dict(avoidable=[], not_avoidable=[], examples=[])))
        self.enterContext(mock.patch.object(sm, "parse", return_value=(None, "again")))
        self.enterContext(mock.patch.object(ahead, "paused", return_value=False))
        self.enterContext(mock.patch.object(ahead, "verbs", return_value={}))
        self.enterContext(mock.patch.object(ahead, "_run", return_value=("pending", None)))
        self.enterContext(mock.patch.object(shadow.c, "load_briefs", return_value=[]))
        self.enterContext(mock.patch.object(sm, "rows", return_value=[]))
        case = dict(said="assistant", earlier=[], text="message")
        concern = dict(text="message", surface="task", said=1, opened="2026-01-01")
        for standing in ([], ["outside profile"]):
            for name, run, expected in [
                ("classify", lambda: sm._ask(self.GPU, case, {}, project=p), [None if standing else p] * 2),
                ("predict", lambda: ahead._tick(p, reply="assistant", turn=str(standing)), [None if standing else p] * 2),
                ("score", lambda: ahead._said(self.GPU, case, "message", {"asked": 0}, project=p), [p, p]),
                ("fold", lambda: sm._ask_fold(self.GPU, "message", [], project=p), [p, p]),
                ("sweep", lambda: sm._sweep_reply(self.GPU, concern, [], [], 100, project=p), [p, p]),
                ("diff", lambda: turnreview._default_ask(p)("prompt"), [p]),
            ]:
                with self.subTest(job=name, shared=bool(standing)), \
                        mock.patch.object(sm, "_standing", return_value=standing), \
                        mock.patch.object(models, "complete", return_value={"text": "invalid answer"}) as ask:
                    run()
                    self.assertEqual([call.kwargs.get("project") for call in ask.call_args_list], expected)

    def test_an_outside_inbox_item_does_not_receive_the_internal_batch_permission(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import eco, models
        p = SimpleNamespace(dir=self.tmp)
        item = mock.Mock(id="T-0002", status="captured", type="FIX", title="Parser cache fails after reset")
        cand = mock.Mock(id="T-0001", status="planned", type="FEATURE", title="Parser cache fails after restart")
        self.enterContext(mock.patch.object(shadow.c, "load_briefs", return_value=[item, cand]))
        self.enterContext(mock.patch.object(shadow.c, "independent_briefs", side_effect=lambda xs: xs))
        self.enterContext(mock.patch.object(shadow.c, "brief_revision", return_value="rev"))
        self.enterContext(mock.patch.object(eco, "_sweep_backend", return_value={"profile": self.GPU}))
        for own, target, attached, expected in [
                ("user", "discovered", None, p), ("user", "github", None, None), ("webhook", "user", None, None),
                ("user", None, None, None), ("unknown", "user", None, None),
                ("user", "user", item, None), ("user", "user", cand, None)]:
            item.meta, cand.meta = {"source": own}, {"source": target}
            item.section.return_value = cand.section.return_value = "cache"
            if attached:
                attached.section.return_value = "> Attached: /tmp/report.txt\n> cache"
            with self.subTest(item=own, candidate=target, attached=getattr(attached, "id", None)), \
                    mock.patch.object(models, "complete", return_value={"text": "[]"}) as ask:
                result = eco.sweep_inbox(p, write=True)
                self.assertEqual(result["applied"], [])
                self.assertEqual([call.kwargs.get("project") for call in ask.call_args_list], [expected])

    def test_the_note_job_names_its_project_unless_the_profile_shared_by_all_projects_is_in_the_prompt(self):  # T-15180
        import json
        from types import SimpleNamespace
        from unittest import mock
        from sampo import implied, models, moonscale
        p = SimpleNamespace(dir=self.tmp)
        payload = json.dumps({"spool": self.tmp, "sid": "s", "message": "keep the lane", "born": 1.0, "cwd": self.tmp})
        self.enterContext(mock.patch.object(moonscale, "_local", return_value=self.GPU))
        self.enterContext(mock.patch.object(implied.c, "find_project", return_value=p))
        act = mock.Mock(id="T-0001", title="Parser cache", meta={})
        act.section.return_value = "cache"
        for standing, source, recent, expected in (
                ([], "user", [], p), ([], None, [], p), (["a line of the profile"], "user", [], None),
                ([], "github", [], None), ([], "cross-project", [], None),  # the open task's own source, not its title alone
                ([], "user", ["Attached: /tmp/report.txt"], None)):
            act.meta = {"source": source}
            with self.subTest(standing=standing, source=source, recent=recent), \
                    mock.patch.object(implied, "context", return_value=(recent, standing, act if source else None)), \
                    mock.patch.object(models, "complete", return_value={"text": "keep it unmerged"}) as ask:
                implied.main(payload)
                self.assertIs(ask.call_args.kwargs.get("project"), expected)
                self.assertEqual("T-0001 Parser cache" in str(ask.call_args.args[1]), bool(source))

    def test_regen_names_its_project_only_when_every_part_it_sends_was_written_in_it(self):  # T-15180: it went to paid Haiku
        from types import SimpleNamespace
        from unittest import mock
        from sampo import models, regen
        p = SimpleNamespace(dir=self.tmp, root=self.tmp, slug="x")
        said = {"Raw request": "cache", "Interpretation": "keep it", "Acceptance criteria": "- [ ] works"}
        brief = mock.Mock(id="T-0001", title="Parser", meta={"scope": ["a.py"], "source": "user"})
        self.enterContext(mock.patch.object(regen.c, "ledger_events", return_value=[]))
        self.enterContext(mock.patch.object(regen.c, "load_briefs", return_value=[brief]))
        self.enterContext(mock.patch.object(models, "resolve", return_value=self.GPU))
        outside = "Attached: /tmp/report.txt"
        cases = [("own", {}, "user", "", "", p), ("source", {}, "github", "", "", None)]
        cases += [(k, {k: outside}, "user", "", "", None) for k in said]
        cases += [("master", {}, "user", "a.py reads a report\n" + outside, "", None), ("its test", {}, "user", "", outside, None)]
        for name, changed, source, master, test, expected in cases:
            brief.meta["source"] = source
            brief.section.side_effect = {**said, **changed}.get
            with open(os.path.join(self.tmp, "test_a.py"), "w") as f:
                f.write("import a\n" + test)
            with self.subTest(outside=name), mock.patch.object(models, "complete", return_value={"text": "x"}) as ask:
                run, prompt = regen.asked(p, "a.py", "gpu-qwen9", False, master, {"test_a.py": ["a.py"]})
                run("system", prompt)
                self.assertIs(ask.call_args.kwargs.get("project"), expected)
                self.assertIn("import a", ask.call_args.args[1][1]["content"])

    def test_an_ollama_call_past_the_share_goes_to_jarvis_and_never_reaches_the_loopback_server(self):
        import time
        from unittest import mock
        from sampo import models
        now = time.time()
        self.seed_busy(400, now)  # 390 s of the 600 s window: past DUTY_SHARE (300 s)
        with mock.patch.object(models, "_complete", side_effect=lambda p, *a, **k: p) as call, \
                mock.patch.object(shadow.c, "read_meta", return_value={}):
            got = models.complete(self.GPU, [{"role": "user", "content": "x"}], project=mock.Mock())
        self.assertEqual(got["base_url"], self.JARVIS["base_url"])
        self.assertTrue(got.get("own"))
        self.assertEqual(len(shadow._duty_load()), 1)  # the loopback call was not run, so nothing was recorded for it
        self.assertEqual(call.call_count, 1)

    def test_past_the_share_only_a_project_known_not_to_be_sensitive_may_send_its_text_to_the_lan_server(self):
        import time
        from unittest import mock
        from sampo import models
        self.seed_busy(400, time.time())
        ask = [{"role": "user", "content": "private lines"}]  # the cached way gets words of its own each time, or a kept answer would stand in for the call
        ways = {"complete": lambda p: models.complete(self.GPU, ask, project=p),
                "cached": lambda p: models.complete(self.GPU, [{"role": "user", "content": f"lines of {p}"}], deterministic=True, project=p),
                "embed": lambda p: models.embed(self.GPU, ["private lines"], project=p),
                "decide": lambda p: models.decide("dedupe", "private lines", {"same": "a", "different": "b"}, p=p,
                                                  backends=[{"name": "gpu", "profile": self.GPU, "local": True}])}
        for sensitive, sent in ((True, 0), (False, 1), (None, 0)):  # None: nobody said whose text it is
            for name, way in ways.items():
                with self.subTest(sensitive=sensitive, way=name), \
                        mock.patch.object(shadow.c, "read_meta", return_value={"sensitive": sensitive}), \
                        mock.patch.object(models, "_complete", return_value={"text": '{"choice": "same", "probability": 1}'}) as call, \
                        mock.patch.object(models, "_embed", return_value=[[1.0]]) as vectors:
                    said = ""
                    try:
                        way(None if sensitive is None else mock.Mock(dir=self.tmp))
                    except models.ModelError as e:
                        said = str(e)
                    self.assertEqual(call.call_count + vectors.call_count, sent)
                    if not sent and name != "decide":  # decide goes on to its next backend, it does not raise
                        self.assertIn("stays on this machine", said)

    def test_a_jeff_systemone_call_past_the_share_with_no_lan_server_of_its_kind_is_refused_before_any_request(self):
        import time
        from unittest import mock
        from sampo import models
        self.seed_busy(400, time.time())
        with mock.patch.object(models, "_post", side_effect=AssertionError("no request")) as post:
            with self.assertRaises(models.ModelError):
                models.systemone(self.JEFF, "the state", ["a", "b"])
        post.assert_not_called()

    def test_the_share_is_the_same_record_the_shadow_builds_use_and_a_running_build_counts(self):
        import time
        now = time.time()
        shadow._duty_save([(now - 299, now - 1)], now)  # 298 s busy: under 300 s
        self.assertTrue(shadow.loopback_admit(now))
        shadow._duty_save([(now - 300, now - 1), (now - 1, None)], now)  # 299 s closed plus a 1 s open build: at the share
        self.assertFalse(shadow.loopback_admit(now))

    def test_a_recorded_call_counts_toward_the_share_until_its_window_passes(self):
        import time
        now = time.time()
        shadow.loopback_record(now - 320, now - 5)  # 315 s, past the share
        self.assertFalse(shadow.loopback_admit(now))
        self.assertTrue(shadow.loopback_admit(now + 400))  # the record has left the 600 s window

    def test_a_damaged_ledger_admits_no_call_and_a_failed_record_raises_nothing(self):  # T-14503 review: fail closed, never crash the call
        import time
        now = time.time()
        with open(os.path.join(self.tmp, shadow.DUTY_FILE), "w") as fh:
            fh.write("{not json")
        self.assertFalse(shadow.loopback_admit(now))
        shadow.loopback_record(now - 5, now)  # the damaged ledger cannot be read to add to: no exception


class RealChild(ForemanTestCase):
    """T-10937: all 29 shadow builds on the LAN box since 12 December ended in 15 to 230 s with no token used, and each was
    booked as the model's failure. Every other test here puts a stub where the child runs; this one starts the real one."""

    @unittest.skipUnless(__import__("sampo.sandbox", fromlist=["x"]).available()[0], "requires the job sandbox")
    def test_the_relayed_child_really_asks_the_box(self):
        def answer(method, path, headers, body):
            kind = {"Content-Type": "application/json"}
            if path.endswith("/models"):
                return 200, kind, b'{"data": [{"id": "box-model"}]}'
            return 200, kind, json.dumps({"id": "1", "model": "box-model", "choices": [{"index": 0, "finish_reason": "stop",
                                          "message": {"role": "assistant", "content": "I can not do this."}}],
                                          "usage": {"prompt_tokens": 11, "completion_tokens": 7}}).encode()
        url, seen, stop = _fake_box(answer)
        self.addCleanup(stop)
        with open(os.path.join(self.repo, "a.py"), "w") as fh:
            fh.write("X = 1\n")
        for args in (("add", "a.py"), ("commit", "-qm", "a")):
            subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, timeout=60)
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "X is 2", "--type", "FIX", "--tier", "S", "--scope", "a.py", "--ac",
                                 "X is 2 :: grep -q 'X = 2' a.py", "--step", "set it", "--json").stdout)["id"]
        with open(os.path.join(c.foreman_home(), "models.json"), "w") as fh:
            json.dump({"profiles": {"box": {"kind": "openai", "base_url": url, "model": "box-model", "key_env": "BOX_KEY"}}}, fh)
        slow = busy_factor()  # the guard replay in the child's home and the child itself are niced
        relay_url, end = shadow.relay(url, "the-key")
        self.addCleanup(end)
        fd, out = tempfile.mkstemp(prefix="shadow-out-")
        self.addCleanup(os.remove, out)
        # T-16061: every test runs under a calm stand-in of the host (helpers.CALM_HOST), so the replay's own limit, load_scaled(60),
        # stood at 60 s here on a host at 3 per CPU, where a niced child gets less than its share. What is under test is that the
        # child asks the box, not how fast this host is
        start, errors = subprocess.Popen, os.path.join(self.tmp, "child.err")

        def popen(*args, **kw):  # the build's own words on a failure: shadow.run throws its stderr away
            if kw.get("stdout") is fh:
                with open(errors, "wb") as err:
                    return start(*args, **{**kw, "stderr": err})
            return start(*args, **kw)
        with os.fdopen(fd, "w") as fh, mock.patch.object(c, "load_scaled", lambda s: 3 * slow * s), \
                mock.patch.object(subprocess, "Popen", popen):
            proc, why = shadow.run(tid, self.repo, "S", ShadowSkip.VERIFY, "idle", out=fh, who="box", key="BOX_KEY",
                                   relay=relay_url, deadline=int(300 * slow))
        self.assertIsNotNone(proc, why)
        self.addCleanup(shadow._drop, self.repo, proc.worktree, proc.home)
        proc.wait(310 * slow)
        with open(out) as fh, open(errors, errors="replace") as err:
            said = f"{fh.read()[-1000:]}\nexit {proc.returncode}: {err.read()[-1000:]}"
        self.assertTrue([s for s in seen if s["method"] == "POST"], f"the child ended without one question: {said[-1500:]}")
        self.assertGreater(shadow.tokens_used(out), 0, said[-1500:])


    @unittest.skipUnless(__import__("sampo.sandbox", fromlist=["x"]).available()[0], "requires the job sandbox")
    def test_what_the_walled_build_commits_is_what_the_grader_gets(self):
        def git(root, *args):
            return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True, timeout=60).stdout.strip()
        with open(os.path.join(self.repo, "a.py"), "w") as fh:
            fh.write("X = 1\n")
        git(self.repo, "add", "a.py")
        git(self.repo, "commit", "-qm", "a")
        home = tempfile.mkdtemp(prefix="shadow-home-")
        for how in ("git commit -qam two", "git checkout -qb foreman/T-1 && git commit -qam two"):
            with self.subTest(how=how):
                wt = shadow.throwaway(self.repo, "T-1", build=True)
                self.addCleanup(shadow._drop, self.repo, wt, home)
                work = f"echo 'X = 2' > a.py && {how}"
                env = dict(os.environ, HOME=home, **{f"GIT_{w}_{k}": "b@b" for w in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")})
                r = subprocess.run(shadow._walled(["sh", "-c", work], wt, home), cwd=wt, env=env, capture_output=True,
                                   text=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr)
                kept = os.path.join(os.path.dirname(wt), shadow.CLONE, ".git")
                entry = os.path.join(kept, "worktrees", "wt")
                walls = [os.path.join(kept, "config"), os.path.join(kept, "hooks", "post-checkout"),
                         os.path.join(kept, "info", "attributes"), os.path.join(kept, "commondir"), os.path.join(kept, "gitdir"),
                         os.path.join(entry, "commondir"), os.path.join(entry, "gitdir")]

                def now():
                    return {p: Path(p).read_text() if os.path.exists(p) else None for p in walls}
                was = now()
                for p in walls:  # what would make the grader's git run the build's programs stays as Sampo made it
                    subprocess.run(shadow._walled(["sh", "-c", 'mkdir -p "$(dirname "$1")"; echo bad >> "$1"', "sh", p], wt, home),
                                   cwd=wt, env=env, capture_output=True, timeout=60)
                self.assertEqual(now(), was)
                tree, why = shadow._built(wt)
                self.assertEqual(why, "")
                self.assertEqual(git(tree, "show", "HEAD:a.py"), "X = 2")
                with open(os.path.join(tree, "a.py")) as fh:
                    self.assertEqual(fh.read(), "X = 2\n", "the grader's tree holds the build's files")
                with open(os.path.join(tree, ".git", "gitdir"), "w") as fh:
                    fh.write("/elsewhere\n")
                self.assertEqual(shadow._built(wt)[1], "the build left a git pointer")
        self.assertEqual(git(self.repo, "show", "HEAD:a.py"), "X = 1")


class ShadowTempSweep(unittest.TestCase):  # T-7980: a run's leftover temp items go; a live run's, or a young one, stay
    def test_only_a_stale_unheld_item_of_a_shadow_run_is_removed(self):
        from sampo import shadow as sh
        root = tempfile.mkdtemp(prefix="sweep-")
        self.addCleanup(shutil.rmtree, root, True)
        old = time.time() - 10 * 86400
        stale, held, young, other = (os.path.join(root, n) for n in ("shadow-home-a", "shadow-T-9-b", "shadow-out-c", "keep-d"))
        for path in (stale, held, young, other):
            os.makedirs(os.path.join(path, "inner"))
        for path in (stale, held, other):
            os.utime(path, (old, old))
        with mock.patch.object(tempfile, "gettempdir", return_value=root):
            removed = sh.sweep_stale_temps(now=time.time(), held=[os.path.join(held, "inner", "x")])
        self.assertEqual(removed, ["shadow-home-a"])
        self.assertFalse(os.path.exists(stale))
        self.assertTrue(os.path.isdir(held), "a process holds a file in it: a live run's item")
        self.assertTrue(os.path.isdir(young), "younger than the grace: its run may still be starting")
        self.assertTrue(os.path.isdir(other), "not a shadow item")


if __name__ == "__main__":
    unittest.main()
