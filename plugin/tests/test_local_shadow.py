"""T-3117/T-4168: after a Claude lane returns for an S task, one shadow local build runs in a throwaway worktree (never
merged, niced, skipped with a logged reason when the local server is busy or absent or the verify selects no test class),
graded by the lane's named tests, and logged as one local_build_parity event with the model as family and size only."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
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
        self.assertEqual(argv[:5], ["timeout", "1800", "nice", "-n", "19"])
        self.assertEqual(argv[5:], ["/usr/bin/python3", "/plugin/bin/sampo", "code", "--task", "T-1", "--model", "local",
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
        tw.assert_called_once_with("/lane", "T-1", "HEAD")
        self.assertEqual(popen.call_args.kwargs["cwd"], "/tmp/shadow-T-1/wt")
        self.assertTrue(popen.call_args.kwargs["start_new_session"])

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
                             (None, "skipped: no throwaway worktree"))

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

    def test_a_drop_whose_git_remove_fails_still_removes_the_folder_and_the_home(self):  # T-7853: each removal runs
        import tempfile
        from unittest import mock
        folder = tempfile.mkdtemp(prefix="shadow-T-1-")
        home = tempfile.mkdtemp(prefix="shadow-home-")
        self.addCleanup(shutil.rmtree, folder, True)
        self.addCleanup(shutil.rmtree, home, True)
        with mock.patch("sampo.lanepilot._g", side_effect=RuntimeError("git")):
            with self.assertRaises(RuntimeError):
                shadow._drop("/lane", os.path.join(folder, "wt"), home)
        self.assertFalse(os.path.exists(folder), "the throwaway folder is removed even when git's remove fails")
        self.assertFalse(os.path.exists(home), "the temp home is removed even when git's remove fails")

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
        g.assert_called_once()
        self.assertFalse(os.path.exists(home), "the child's temp home is removed with the tree")
        self.assertFalse(os.path.exists(base), "the tree's folder is removed")


class ShadowGrade(unittest.TestCase):
    def test_the_named_tests_grade_the_tip(self):
        self.assertEqual(shadow.test_modules("python3 plugin/tests/run.py test_cost test_docs -k X"), ["test_cost", "test_docs"])
        self.assertEqual(shadow.test_modules("grep x"), [])


RAN = {"tokens": 4000, "model": {"family": "qwen", "size": "27b"}}  # a row that really ran (T-8197 Dud rule)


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
                mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=0)) as g:
            path = shadow.throwaway("/main", "../../etc/T-1", "abc")
        prefix = md.call_args.kwargs["prefix"]
        self.assertNotIn("/", prefix)
        self.assertNotIn("..", prefix)
        self.assertEqual(path, "/tmp/shadow-x/wt")
        self.assertEqual(g.call_args.args[:2], ("/main", "worktree"))  # through the pilot's hardened git runner

    def test_a_build_that_made_no_commit_fails_the_grade(self):
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="abc\n")) as g, \
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no test run")):
            self.assertEqual(shadow.grade("/wt", self.VERIFY, "abc"), (False, "no commit"))
        self.assertEqual(g.call_count, 1)

    def test_the_named_tests_run_in_the_shadow_tree_with_a_clean_environment(self):
        from unittest import mock
        proc = mock.Mock()
        proc.wait.return_value = 0
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(stdout="def\n", returncode=0)), \
                mock.patch.object(shadow.subprocess, "Popen", return_value=proc) as po:
            self.assertEqual(shadow.grade("/wt", self.VERIFY, "abc"), (True, ""))
        argv = po.call_args.args[0]
        self.assertEqual(argv[1:], ["plugin/tests/run.py", "test_local_shadow", "-k", "Record"])
        self.assertEqual(po.call_args.kwargs["cwd"], "/wt")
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
                mock.patch.object(shadow.subprocess, "Popen", side_effect=AssertionError("no test run")):
            self.assertEqual(shadow.grade("/wt", self.VERIFY, "abc"), (False, "tests not restored"))

    def test_an_unreadable_claude_tip_is_no_verdict_and_no_test_run(self):
        from unittest import mock
        with mock.patch("sampo.lanepilot._g", return_value=mock.Mock(returncode=1)), \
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

    def test_no_tokens_event_or_a_missing_file_counts_zero(self):
        self.assertEqual(shadow.tokens_used(self.write('{"event": "closed"}\n')), 0)
        self.assertEqual(shadow.tokens_used("/no/such/file"), 0)

    def test_a_bad_count_is_zero_not_a_crash(self):
        path = self.write('{"event": "tokens", "total_in": "many", "total_out": true}\n')
        self.assertEqual(shadow.tokens_used(path), 0)


class WatchProbe(unittest.TestCase):
    """The watcher probes the server again before its child starts: a server gone since launch is a skip, not a failure."""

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
                mock.patch.object(shadow, "grade", return_value=(True, "")), \
                mock.patch.object(shadow, "review", return_value=None), \
                mock.patch.object(shadow, "files_overlap", return_value=[]), \
                mock.patch.object(shadow, "claude_grade", return_value=None), \
                mock.patch.object(shadow, "record", return_value="recorded"), \
                mock.patch.object(shadow, "_drop") as drop:
            self.assertEqual(shadow._watch("P", b, "/main", "abc", "V"), "recorded")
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

    def test_no_project_seeds_nothing_and_makes_no_state(self):
        self.assertFalse(shadow._seed(self.home, os.path.join(self.tmp, "nowhere"), "T-0001"))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".claude")))

    def test_the_run_seeds_the_child_home_before_the_child_starts(self):
        from unittest import mock
        with mock.patch.object(shadow, "throwaway", return_value="/tmp/shadow-T-1/wt"), \
                mock.patch.object(shadow, "_git_identity", return_value={}), \
                mock.patch.object(shadow.subprocess, "Popen") as popen, \
                mock.patch.object(shadow.tempfile, "mkdtemp", return_value=self.home):
            proc, reason = shadow.run("T-0001", self.root, "S", "python3 plugin/tests/run.py test_local_shadow -k Seed", "idle")
        self.assertIsNone(reason)
        self.assertTrue(os.path.isfile(os.path.join(self.home, ".claude", "foreman", "state", "projects", self.slug,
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
                shadow.launch(None, b, "/main", "tip")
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
        self.assertEqual(shadow.rollup(rows)["S/FEATURE"]["n"], 1)
        self.assertEqual(shadow.not_run(rows), 1)

    def test_only_the_rows_that_ran_count_toward_the_rate(self):
        rows = [self.row(False, False) for _ in range(5)] + [self.row(True, True, tokens=4000)]
        cls = shadow.rollup(rows)["S/FEATURE"]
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
        self.assertEqual(argv[:3], ["timeout", "200", "nice"])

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
        self.assertEqual(taken, [fcntl.LOCK_EX, fcntl.LOCK_EX])  # one exclusive lock per read-modify-write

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
        self.assertEqual(taken, [fcntl.LOCK_EX])  # and the open record is written under that same lock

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
            self.assertEqual(shadow.launch("P", lane, "/main", "abc"), "skipped: duty cap")
        ev.assert_called_once_with("P", "local_build_skipped", task="T-1",
                                   data={"reason": "skipped: duty cap", "class": "S/FEATURE"})


if __name__ == "__main__":
    unittest.main()
