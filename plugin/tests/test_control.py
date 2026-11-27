"""T-7045: the pipeline verbs (lane, run, ship, serve, train, pilot, verify) run the code of a promoted
last-known-good commit (the control pin), not the live checkout's HEAD, so a bad merge to trunk cannot break the
machine that would land its fix. Editing verbs (task new, capture, ...) keep running HEAD. No pin = HEAD as before.
`sampo control promote SHA` and `sampo control rollback` move the pin atomically and record each move in the ledger."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(PLUGIN, "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from sampo import py  # noqa: E402

SHA_A = "a" * 40
SHA_B = "b" * 40


def write(path, text, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(path, mode)
    return path


def git(cwd, *args):
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=True).stdout.strip()


class ControlReexec(unittest.TestCase):
    """A real run of bin/sampo: with a pin, pipeline verbs hand over to the pinned tree's bin; editing verbs and a
    missing pin run the main checkout's HEAD code."""
    MARK = 'import sys\nprint("PINNED", sys.argv[0].rsplit("/", 3)[-3], sys.argv[1:])\n'
    STUB = 'import sys\ndef main():\n    print("MAIN", sys.argv[1:])\n    return 0\n'

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sampo-control-reexec-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.state = os.path.join(self.tmp, "state")
        self.main = os.path.join(self.tmp, "main")
        bin_src = os.path.join(PLUGIN, "bin", "sampo")
        write(os.path.join(self.main, "plugin", "bin", "sampo"), open(bin_src, encoding="utf-8").read(), 0o755)
        write(os.path.join(self.main, "plugin", "lib", "sampo", "py.py"),
              open(os.path.join(LIB, "sampo", "py.py"), encoding="utf-8").read())
        write(os.path.join(self.main, "plugin", "lib", "sampo", "__init__.py"), "")
        write(os.path.join(self.main, "plugin", "lib", "sampo", "cli.py"), self.STUB)
        self.pinned = os.path.join(self.state, "control", SHA_A)
        write(os.path.join(self.pinned, "plugin", "bin", "sampo"), self.MARK, 0o755)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("SAMPO_", "FOREMAN_"))}
        self.env.update(FOREMAN_STATE=self.state, FOREMAN_NO_LOCAL_MODELS="1")

    def run_sampo(self, *argv):
        bin_path = os.path.join(self.main, "plugin", "bin", "sampo")
        return subprocess.run([sys.executable, bin_path, *argv], capture_output=True, text=True, env=self.env,
                              cwd=self.main, timeout=60)

    def pin(self, sha=SHA_A):
        write(os.path.join(self.state, "control", "pin"), json.dumps({"sha": sha, "previous": None}) + "\n")

    def test_pipeline_verb_runs_pinned_code(self):
        self.pin()
        r = self.run_sampo("run", "-p", "foreman")
        self.assertIn("PINNED", r.stdout, r.stderr)
        self.assertNotIn("MAIN", r.stdout)

    def test_editing_verb_still_runs_head(self):
        self.pin()
        r = self.run_sampo("task", "new", "x")
        self.assertIn("MAIN", r.stdout, r.stderr)
        self.assertNotIn("PINNED", r.stdout)

    def test_no_pin_runs_head_for_pipeline_verbs(self):
        r = self.run_sampo("run", "-p", "foreman")
        self.assertIn("MAIN", r.stdout, r.stderr)
        self.assertNotIn("PINNED", r.stdout)

    def test_the_pinned_bin_runs_itself_without_a_second_hand_over(self):
        self.pin()
        pinned_bin = os.path.join(self.state, "control", SHA_A, "plugin", "bin", "sampo")
        r = subprocess.run([sys.executable, pinned_bin, "run"], capture_output=True, text=True, env=self.env,
                           cwd=self.main, timeout=60)
        self.assertIn("PINNED", r.stdout, r.stderr)

    def test_an_inherited_lane_variable_does_not_stop_a_hand_over(self):  # T-7045 review: children inherit it
        self.pin()
        self.env["SAMPO_LANE_CHILD"] = "1"
        r = self.run_sampo("run")
        self.assertIn("PINNED", r.stdout, r.stderr)

    def test_global_project_flag_before_the_verb_still_runs_pinned_code(self):  # T-7045 review: sampo -p SLUG run
        self.pin()
        for argv in (("-p", "foreman", "run"), ("--project", "foreman", "run"), ("--project=foreman", "run")):
            with self.subTest(argv=argv):
                r = self.run_sampo(*argv)
                self.assertIn("PINNED", r.stdout, r.stderr)

    def test_global_project_flag_before_an_editing_verb_still_runs_head(self):
        self.pin()
        r = self.run_sampo("-p", "foreman", "task", "new", "x")
        self.assertIn("MAIN", r.stdout, r.stderr)

    def test_missing_pinned_tree_runs_head_and_says_so(self):
        self.pin(SHA_B)  # pinned to a tree that was never promoted here
        r = self.run_sampo("run")
        self.assertIn("MAIN", r.stdout, r.stderr)
        self.assertIn(SHA_B, r.stderr)

    def test_fm_alias_keeps_its_name_in_the_pinned_tree(self):
        self.pin()
        write(os.path.join(self.pinned, "plugin", "bin", "fm"), self.MARK, 0o755)
        self.env["FOREMAN_HOME"] = self.tmp  # unused by the re-exec; keeps the run off the real home
        bin_fm = os.path.join(self.main, "plugin", "bin", "fm")
        shutil.copy(os.path.join(self.main, "plugin", "bin", "sampo"), bin_fm)
        r = subprocess.run([sys.executable, bin_fm, "run"], capture_output=True, text=True, env=self.env,
                           cwd=self.main, timeout=60)
        self.assertIn("PINNED", r.stdout, r.stderr)


class ControlPin(unittest.TestCase):
    """The pin file and the promote/rollback verbs: an atomic move, a ledger row per move, and a git repo to promote from."""

    def setUp(self):
        from sampo import control
        self.control = control
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sampo-control-pin-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.state = os.path.join(self.tmp, "state")
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.email", "t@example.invalid")
        git(self.repo, "config", "user.name", "t")
        write(os.path.join(self.repo, "plugin", "bin", "sampo"), "print('A')\n", 0o755)
        write(os.path.join(self.repo, "plugin", "lib", "sampo", "py.py"), "# A\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "A")
        self.a = git(self.repo, "rev-parse", "HEAD")
        write(os.path.join(self.repo, "plugin", "lib", "sampo", "py.py"), "# B\n")
        git(self.repo, "commit", "-qam", "B")
        self.b = git(self.repo, "rev-parse", "HEAD")

    def test_promote_then_promote_moves_pin_and_keeps_previous(self):
        self.control.promote(self.repo, self.a, state=self.state)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)
        self.assertIsNone(self.control.read_pin(state=self.state)["previous"])
        self.control.promote(self.repo, self.b, state=self.state)
        pin = self.control.read_pin(state=self.state)
        self.assertEqual((pin["sha"], pin["previous"]), (self.b, self.a))

    def test_promoted_tree_is_exported_with_its_plugin(self):
        self.control.promote(self.repo, self.a, state=self.state)
        exported = os.path.join(self.state, "control", self.a, "plugin", "lib", "sampo", "py.py")
        with open(exported, encoding="utf-8") as f:
            self.assertEqual(f.read(), "# A\n")  # A's content, though HEAD is B

    def test_rollback_swaps_back_to_previous(self):
        self.control.promote(self.repo, self.a, state=self.state)
        self.control.promote(self.repo, self.b, state=self.state)
        self.control.rollback(state=self.state)
        pin = self.control.read_pin(state=self.state)
        self.assertEqual((pin["sha"], pin["previous"]), (self.a, self.b))

    def test_rollback_without_previous_refuses_and_leaves_pin(self):
        self.control.promote(self.repo, self.a, state=self.state)
        with self.assertRaises(Exception):
            self.control.rollback(state=self.state)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)

    def test_each_move_is_one_ledger_row(self):
        self.control.promote(self.repo, self.a, state=self.state)
        self.control.promote(self.repo, self.b, state=self.state)
        self.control.rollback(state=self.state)
        with open(os.path.join(self.state, "control", "ledger.jsonl"), encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
        self.assertEqual([r["action"] for r in rows], ["promote", "promote", "rollback"])
        self.assertEqual([r["sha"] for r in rows], [self.a, self.b, self.a])

    def test_failed_replace_leaves_the_old_pin_and_no_temp_file(self):
        self.control.promote(self.repo, self.a, state=self.state)
        with mock.patch("sampo.control.os.replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.control.promote(self.repo, self.b, state=self.state)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)
        leftovers = [n for n in os.listdir(os.path.join(self.state, "control")) if n.startswith("pin.")]
        self.assertEqual(leftovers, [])

    def test_a_partial_export_from_a_crash_is_replaced_by_the_next_promote(self):
        write(os.path.join(self.state, "control", self.a, "plugin", "lib", "half.py"), "# partial\n")
        self.control.promote(self.repo, self.a, state=self.state)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)
        self.assertFalse(os.path.exists(os.path.join(self.state, "control", self.a, "plugin", "lib", "half.py")))

    def test_promoting_the_pinned_commit_again_repairs_a_lost_export_without_a_row(self):
        self.control.promote(self.repo, self.a, state=self.state)
        shutil.rmtree(os.path.join(self.state, "control", self.a))
        self.assertEqual(self.control.promote(self.repo, self.a, state=self.state), self.a)
        self.assertTrue(os.path.exists(os.path.join(self.state, "control", self.a, "plugin", "bin", "sampo")))
        with open(os.path.join(self.state, "control", "ledger.jsonl"), encoding="utf-8") as f:
            self.assertEqual(len(f.readlines()), 1)

    def test_a_commit_without_plugin_bin_sampo_is_refused_and_leaves_no_export(self):
        git(self.repo, "rm", "-q", "-r", "plugin/bin")
        git(self.repo, "commit", "-qm", "no bin")
        bare = git(self.repo, "rev-parse", "HEAD")
        with self.assertRaises(self.control.ControlError):
            self.control.promote(self.repo, bare, state=self.state)
        self.assertIsNone(self.control.read_pin(state=self.state))
        self.assertFalse(os.path.exists(os.path.join(self.state, "control", bare)))

    def test_a_lane_worktree_cannot_move_the_pin(self):  # T-7045 review: a lane's builder could pin its own code
        lane = os.path.join(self.tmp, "lane")
        git(self.repo, "worktree", "add", "-q", "--detach", lane, self.b)
        self.control.promote(self.repo, self.b, state=self.state)
        self.control.promote(self.repo, self.a, state=self.state)  # pinned A, previous B: a rollback would have a target
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.getcwd", return_value=lane), \
                mock.patch("builtins.print") as pr:
            self.assertEqual(self.control.main(["promote", self.b]), 1)
            self.assertIn("lane", pr.call_args[0][0])
            self.assertEqual(self.control.main(["rollback"]), 1)
            self.assertIn("lane", pr.call_args[0][0])
        self.assertEqual(self.control.read_pin(self.state)["sha"], self.a)
        self.assertEqual(self.control.read_pin(self.state)["previous"], self.b)

    def test_a_lane_commit_cannot_be_pinned_by_cd_ing_into_the_main_checkout(self):  # T-7045 review: adversary
        git(self.repo, "checkout", "-q", "-b", "lane", self.a)
        write(os.path.join(self.repo, "plugin", "lib", "sampo", "py.py"), "# L\n")
        git(self.repo, "commit", "-qam", "lane work")
        lane_sha = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "checkout", "-q", "--detach", self.b)  # the trunk checkout's HEAD does not reach lane_sha
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.getcwd", return_value=self.repo), \
                mock.patch.object(self.control, "_install_root", return_value=self.repo), mock.patch("builtins.print") as pr:
            self.assertEqual(self.control.main(["promote", lane_sha]), 1)
            self.assertIn("trunk", pr.call_args[0][0])
        self.assertIsNone(self.control.read_pin(self.state))

    def test_a_commit_of_another_repo_cannot_be_pinned_from_there(self):  # T-7045 review: adversary, any git repo
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        git(other, "init", "-q")
        git(other, "config", "user.email", "t@example.invalid")
        git(other, "config", "user.name", "t")
        write(os.path.join(other, "x.txt"), "x\n")
        git(other, "add", "-A")
        git(other, "commit", "-qm", "foreign")
        foreign_sha = git(other, "rev-parse", "HEAD")  # other's HEAD reaches it: the trunk check must still refuse
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.getcwd", return_value=other), \
                mock.patch.object(self.control, "_install_root", return_value=self.repo), mock.patch("builtins.print") as pr:
            self.assertEqual(self.control.main(["promote", foreign_sha]), 1)
            self.assertIn("trunk", pr.call_args[0][0])
            self.assertEqual(self.control.main(["rollback"]), 1)
        self.assertIsNone(self.control.read_pin(self.state))

    def test_ref_name_is_resolved_to_a_full_sha(self):
        git(self.repo, "tag", "good", self.a)
        self.control.promote(self.repo, "good", state=self.state)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)

    def test_bogus_rev_refuses(self):
        with self.assertRaises(Exception):
            self.control.promote(self.repo, "no-such-ref", state=self.state)
        self.assertIsNone(self.control.read_pin(state=self.state))

    def test_status_says_pinned_or_no_pin_with_head(self):
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.getcwd", return_value=self.repo), \
                mock.patch("builtins.print") as pr:
            self.assertEqual(self.control.main(["status"]), 0)
            self.assertIn("no pin", pr.call_args[0][0])
            self.control.promote(self.repo, self.a, state=self.state)
            pr.reset_mock()
            self.assertEqual(self.control.main(["status"]), 0)
        said = pr.call_args[0][0]
        self.assertIn(self.a[:12], said)
        self.assertIn("exported", said)
        self.assertIn(self.b[:12], said)  # HEAD

    def test_py_reads_the_same_pin_the_control_module_writes(self):
        self.control.promote(self.repo, self.a, state=self.state)
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}):
            self.assertEqual(py.control_pin_sha(), self.a)


class ControlNoGit(unittest.TestCase):
    """The pin re-exec on the hook path reads the pin file and execs: no git process, the same budget as lane_reexec."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sampo-control-nogit-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.state = os.path.join(self.tmp, "state")
        me = write(os.path.join(self.tmp, "main", "plugin", "bin", "sampo"), "#\n", 0o755)
        self.me = me
        self.pinned = write(os.path.join(self.state, "control", SHA_A, "plugin", "bin", "sampo"), "#\n", 0o755)
        write(os.path.join(self.state, "control", "pin"), json.dumps({"sha": SHA_A, "previous": None}) + "\n")

    def test_pipeline_verb_execs_pinned_bin_without_any_git_call(self):
        def boom(*a, **kw):
            raise AssertionError("a git or subprocess call on the pin re-exec path")
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}, clear=False), \
                mock.patch.object(py, "_git", side_effect=boom), \
                mock.patch("subprocess.run", side_effect=boom), mock.patch("subprocess.Popen", side_effect=boom), \
                mock.patch("subprocess.check_output", side_effect=boom), \
                mock.patch("os.execv") as execv:
            py.control_reexec(self.me, ["sampo", "run", "-p", "foreman"])
        execv.assert_called_once()
        args = execv.call_args[0][1]
        self.assertEqual(args[1], self.pinned)
        self.assertEqual(args[2:], ["run", "-p", "foreman"])

    def test_editing_verb_never_execs(self):
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.execv") as execv:
            py.control_reexec(self.me, ["sampo", "task", "new", "x"])
        execv.assert_not_called()

    def test_a_failed_hand_over_says_why_and_runs_head(self):
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), \
                mock.patch("os.execv", side_effect=OSError("exec refused")), mock.patch("sys.stderr", err):
            py.control_reexec(self.me, ["sampo", "run"])
        self.assertIn("exec refused", err.getvalue())
        self.assertIn("HEAD", err.getvalue())

    def test_a_lane_worktree_bin_never_takes_the_pin(self):  # its repo's .git is a file: lane_reexec's code runs
        lane_bin = write(os.path.join(self.tmp, "lane", "plugin", "bin", "sampo"), "#\n", 0o755)
        write(os.path.join(self.tmp, "lane", ".git"), "gitdir: /elsewhere/.git/worktrees/x\n")
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.execv") as execv:
            py.control_reexec(lane_bin, ["sampo", "run"])
        execv.assert_not_called()

    def test_a_lane_variable_in_the_environment_still_takes_the_pin(self):
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state, "SAMPO_LANE_CHILD": "1"}), \
                mock.patch("os.execv") as execv:
            py.control_reexec(self.me, ["sampo", "run"])
        execv.assert_called_once()

    def test_no_pin_file_no_exec_and_no_read_beyond_it(self):
        os.remove(os.path.join(self.state, "control", "pin"))
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.execv") as execv:
            py.control_reexec(self.me, ["sampo", "run"])
        execv.assert_not_called()


if __name__ == "__main__":
    unittest.main()
