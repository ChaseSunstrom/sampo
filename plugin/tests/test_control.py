"""T-7045: the pipeline verbs (lane, run, ship, serve, train, pilot, verify) run the code of a promoted
last-known-good commit (the control pin), not the live checkout's HEAD, so a bad merge to trunk cannot break the
machine that would land its fix. Editing verbs (task new, capture, ...) keep running HEAD. No pin = HEAD as before.
`sampo control promote SHA` and `sampo control rollback` move the pin atomically and record each move in the ledger."""
import argparse
import contextlib
import io
import json
import os
import pty
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(PLUGIN, "lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from sampo import py  # noqa: E402

SHA_A = "a" * 40
SHA_B = "b" * 40


def scrub_agent_env():
    """Drop every agent marker from os.environ: the Claude* ones and the shared registry's (a Sampo session exports some)."""
    from sampo import automations
    for k in list(os.environ):
        if k.startswith("CLAUDE") or k in automations.AGENT_ENV:
            os.environ.pop(k)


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
        write(os.path.join(self.pinned, "plugin", "lib", "sampo", "py.py"), "# pinned\n")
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
        # these tests move the pin as its owner: the folder and the processes they really run in may be a lane's (T-13991)
        from sampo import core
        self.enterContext(mock.patch.object(core, "builder_why", return_value=""))
        # T-15210: as helpers.SampoTestCase does: a machine with no Sampo state of its own (CI) reads every consent as moved
        self.enterContext(mock.patch.object(core, "consent_overridden", return_value=False))

    def chain(self, procs):
        """Stand in for procfs: the walk starts at pid 100 and reads each pid's (env names, parent pid) from procs.
        The /proc/self probe answers True on any host (the macOS shard has no procfs, Linux always does), so the walk
        tests test the walk and not the machine they run on."""
        real_isdir = os.path.isdir
        return mock.patch.object(os, "getppid", return_value=100), \
            mock.patch.object(self.control, "_read_proc", side_effect=lambda pid: procs[pid]), \
            mock.patch.object(os.path, "isdir",
                              side_effect=lambda p: True if p == "/proc/self" else real_isdir(p))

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

    def test_PromoteUnmergedCommit_a_reviewed_commit_off_trunk_pins_from_the_main_checkout(self):  # T-7102
        git(self.repo, "checkout", "-q", "-b", "reviewed", self.a)
        write(os.path.join(self.repo, "plugin", "lib", "sampo", "py.py"), "# C\n")
        git(self.repo, "commit", "-qam", "C")
        c_sha = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "checkout", "-q", "-")  # back to trunk: C is not an ancestor of its HEAD
        self.assertNotEqual(c_sha, self.b)
        getppid, read_proc, procfs = self.chain({100: (set(), 1)})
        with getppid, read_proc, procfs, mock.patch.dict(os.environ), \
                mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                mock.patch.object(self.control.py, "state_root", return_value=self.state):
            os.environ.pop("FOREMAN_WORKER_OF", None)
            scrub_agent_env()  # T-8387: an agent session's marker refuses --reviewed
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertNotEqual(self.control.main(["promote", c_sha]), 0, "an unreviewed off-trunk commit is refused")
            self.assertIsNone(self.control.read_pin(state=self.state), "the refusal leaves the pin as it was")
            with contextlib.redirect_stderr(io.StringIO()), mock.patch.object(sys, "stdin", io.StringIO("")):
                self.assertNotEqual(self.control.main(["promote", c_sha, "--reviewed"]), 0,
                                    "a typed flag without an operator's terminal is no attestation")
            self.assertIsNone(self.control.read_pin(state=self.state), "a typed flag alone pins nothing")
            with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), self.owner_trusted():
                self.assertEqual(self.control.main(["promote", c_sha, "--reviewed"]), 0)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], c_sha)

    def owner_trusted(self):
        """T-12767: a live grant, as /fm-trust on writes it (the on flag and a stamp from the real clock)."""
        return self.trust_file(json.dumps({"on": True, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}))

    def trust_file(self, text):
        """core.trust_path() pointed at a record holding text; None means no record at all."""
        from sampo import core
        path = os.path.join(self.tmp, "trust.json")
        if text is not None:
            write(path, text)
        return mock.patch.object(core, "trust_path", return_value=path)

    def test_PromoteReviewed_needs_the_owners_live_trust_grant(self):  # T-12767: a clean terminal is not a grant
        getppid, read_proc, procfs = self.chain({100: (set(), 1)})
        with getppid, read_proc, procfs, mock.patch.dict(os.environ), \
                mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), \
                contextlib.redirect_stderr(io.StringIO()):
            os.environ.pop("FOREMAN_WORKER_OF", None)
            scrub_agent_env()
            with self.trust_file(None):
                self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0, "no record")
            with self.trust_file(json.dumps({"on": True, "at": "2026-01-01T00:00:00Z"})):
                self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0,
                                    "a record stamped before the grant date is not live")
            with self.trust_file(json.dumps({"on": False, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})):
                self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0, "a record that is off")
            with self.trust_file("{not json"):
                self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0, "an unreadable record")
            self.assertIsNone(self.control.read_pin(state=self.state), "refused without a grant: the pin does not move")
            with self.owner_trusted():
                self.assertEqual(self.control.main(["promote", self.a, "--reviewed"]), 0)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)

    def test_PromoteReviewed_refused_in_an_agent_session_even_on_a_terminal(self):  # T-8387 review: adversary
        # A builder can allocate a pty, so a tty alone is no attestation: an agent session's marker refuses it too.
        with mock.patch.dict(os.environ), \
                mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), \
                contextlib.redirect_stderr(io.StringIO()):
            os.environ.pop("FOREMAN_WORKER_OF", None)
            os.environ["CLAUDECODE"] = "1"
            self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0)
        self.assertIsNone(self.control.read_pin(state=self.state), "a builder's pty pins nothing")

    def test_PromoteReviewed_a_users_own_claude_config_dir_is_no_agent_session(self):  # T-8387 triage: operator
        # A user who exports CLAUDE_CONFIG_DIR in a plain terminal is still the operator: only Claude Code's own markers refuse.
        getppid, read_proc, procfs = self.chain({100: (set(), 1)})
        with getppid, read_proc, procfs, mock.patch.dict(os.environ), \
                mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), \
                contextlib.redirect_stderr(io.StringIO()):
            os.environ.pop("FOREMAN_WORKER_OF", None)
            scrub_agent_env()
            os.environ["CLAUDE_CONFIG_DIR"] = "/home/someone/.claude-alt"
            with self.owner_trusted():
                self.assertEqual(self.control.main(["promote", self.a, "--reviewed"]), 0)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)

    def test_PromoteReviewed_refused_for_every_agent_marker_in_the_shared_registry(self):  # T-8387 security: adversary
        # Narrow detection (CLAUDECODE and CLAUDE_CODE_* only) let a builder's CLAUDE_AGENT_ID or pilot lane env pin.
        # The shared registry (automations.AGENT_ENV) decides; any other CLAUDE_* marker but the user's config dir counts too.
        for marker in ("CLAUDE_AGENT_ID", "FOREMAN_PILOT_LANE", "FOREMAN_PILOT_HEADLESS", "CLAUDE_SOMETHING_NEW"):
            with self.subTest(marker=marker), mock.patch.dict(os.environ), \
                    mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                    mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                    mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), \
                    contextlib.redirect_stderr(io.StringIO()):
                os.environ.pop("FOREMAN_WORKER_OF", None)
                scrub_agent_env()
                os.environ[marker] = "1"
                self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0, marker)
            self.assertIsNone(self.control.read_pin(state=self.state), f"{marker}: an agent's pty pins nothing")

    def test_an_unreadable_linux_process_tree_stops_promotion_before_the_canary(self):
        # Exercise the public decision without depending on the walk in setUp.
        real_isdir = os.path.isdir
        with (mock.patch.dict(os.environ),
              mock.patch.object(sys, "platform", "linux"),
              mock.patch.object(os.path, "isdir", side_effect=lambda p: p != "/proc/self" and real_isdir(p)),
              mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo),
              mock.patch.object(self.control.py, "state_root", return_value=self.state),
              mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)),
              mock.patch.object(self.control, "canary") as canary,
              contextlib.redirect_stderr(io.StringIO())):
            os.environ.pop("FOREMAN_WORKER_OF", None)
            scrub_agent_env()
            rc = self.control.main(["promote", self.a, "--reviewed"])
        canary.assert_not_called()
        self.assertNotEqual(rc, 0)
        self.assertIsNone(self.control.read_pin(state=self.state))

    def test_pty_without_operator_marker_is_refused_for_reviewed(self):  # T-11128: a builder's pty
        # A builder's pty (script -qc) passes the tty check and there is no operator marker to present, so the walk
        # runs for real over a procfs stand-in (worker-marked grandparent): the test exercises the refusal through
        # the walk itself, not a stubbed _ancestor_is_worker. The name stays: AC1's verify command pins it.
        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        stdin = os.fdopen(slave)
        self.addCleanup(stdin.close)
        getppid, read_proc, procfs = self.chain({100: (set(), 50), 50: ({"FOREMAN_WORKER_OF"}, 1)})
        with getppid, read_proc, procfs, mock.patch.dict(os.environ), \
                mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                mock.patch.object(sys, "stdin", stdin), \
                contextlib.redirect_stderr(io.StringIO()):
            os.environ.pop("FOREMAN_WORKER_OF", None)
            scrub_agent_env()
            self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0)
        self.assertIsNone(self.control.read_pin(state=self.state), "a builder's pty with a worker ancestor pins nothing")

    def test_reviewed_refused_when_an_ancestor_is_a_worker(self):  # T-11128
        # The child's env is clean; the worker marker sits on the grandparent's environ. A clean chain then passes
        # (the positive control: the walk reads the chain rather than refusing every call)
        marked = {100: (set(), 50), 50: ({"FOREMAN_WORKER_OF"}, 1)}
        clean = {100: (set(), 50), 50: ({"HOME"}, 1)}
        for procs, accepted in ((marked, False), (clean, True)):
            getppid, read_proc, procfs = self.chain(procs)
            with self.subTest(accepted=accepted), getppid, read_proc, procfs, self.owner_trusted(), mock.patch.dict(os.environ), \
                    mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                    mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                    mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), \
                    contextlib.redirect_stderr(io.StringIO()):
                os.environ.pop("FOREMAN_WORKER_OF", None)
                scrub_agent_env()
                rc = self.control.main(["promote", self.a, "--reviewed"])
                self.assertEqual(rc == 0, accepted)
                self.assertEqual(self.control.read_pin(state=self.state) is not None, accepted)
                if accepted:
                    self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)

    def test_reviewed_refused_when_an_ancestor_cannot_be_read(self):  # T-11128: no /proc or another user's process
        real_isdir = os.path.isdir
        with mock.patch.object(os, "getppid", return_value=100), \
                mock.patch.object(self.control, "_read_proc", side_effect=PermissionError("no read")), \
                mock.patch.object(os.path, "isdir",
                                  side_effect=lambda p: True if p == "/proc/self" else real_isdir(p)), \
                mock.patch.dict(os.environ), \
                mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), \
                contextlib.redirect_stderr(io.StringIO()):
            os.environ.pop("FOREMAN_WORKER_OF", None)
            scrub_agent_env()
            self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0)
        self.assertIsNone(self.control.read_pin(state=self.state), "an unreadable chain pins nothing")

    def test_the_walk_names_the_reason_for_each_refusal(self):  # T-12769: the marker's name and pid, or the step that failed
        real_isdir = os.path.isdir
        walk = self.control._ancestor_is_worker
        getppid, read_proc, procfs = self.chain({100: (set(), 50), 50: ({"CLAUDE_AGENT_ID"}, 1)})
        with getppid, read_proc, procfs:
            self.assertEqual(walk(), "marker CLAUDE_AGENT_ID in pid 50")
        getppid, read_proc, procfs = self.chain({100: (set(), 50), 50: ({"CLAUDE_CONFIG_DIR"}, 1)})
        with getppid, read_proc, procfs:
            self.assertIsNone(walk(), "the user's own config dir is no marker, and a clean chain names nothing")
        getppid, read_proc, procfs = self.chain({100: ({"FOREMAN_WORKER_OF"}, 1)})
        with getppid, read_proc, procfs:
            self.assertEqual(walk(), "marker FOREMAN_WORKER_OF in pid 100")
        getppid, read_proc, procfs = self.chain({100: (set(), 0)})
        with getppid, read_proc, procfs:
            self.assertEqual(walk(), "chain cut or too deep")
        with mock.patch.object(os, "getppid", return_value=1), \
                mock.patch.object(os.path, "isdir", side_effect=lambda p: True if p == "/proc/self" else real_isdir(p)):
            self.assertEqual(walk(), "detached from init")
        getppid, _, procfs = self.chain({})
        with getppid, procfs, mock.patch.object(self.control, "_read_proc", side_effect=PermissionError("no read")):
            self.assertEqual(walk(), "pid 100 unreadable")
        with mock.patch.object(sys, "platform", "linux"), \
                mock.patch.object(os.path, "isdir", side_effect=lambda p: False if p == "/proc/self" else real_isdir(p)):
            self.assertEqual(walk(), "no visible /proc")
        with mock.patch.object(sys, "platform", "darwin"), mock.patch.object(os.path, "isdir", return_value=False):
            self.assertIsNone(walk())
        # the operator's refusal says the same: the marker by name and the pid it sits on, never its value
        getppid, read_proc, procfs = self.chain({100: (set(), 50), 50: ({"CLAUDE_AGENT_ID"}, 1)})
        with getppid, read_proc, procfs, mock.patch.dict(os.environ), \
                mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                mock.patch.object(self.control.py, "state_root", return_value=self.state), \
                mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            os.environ.pop("FOREMAN_WORKER_OF", None)
            scrub_agent_env()
            self.assertNotEqual(self.control.main(["promote", self.a, "--reviewed"]), 0)
        self.assertIn("marker CLAUDE_AGENT_ID in pid 50", err.getvalue())

    def test_the_help_says_what_reviewed_does_on_a_host_without_proc(self):  # T-12769
        from sampo import cli
        sub = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        text = " ".join(sub.choices["control"].format_help().split())
        self.assertIn("the refusal names the marker and pid", text)
        self.assertIn("when /proc is not visible on Linux; macOS and BSD have no /proc and skip that walk", text)

    def test_a_chain_deeper_than_the_walk_counts_as_a_worker(self):  # T-11128: it never reaches init, so it cannot tell
        real_isdir = os.path.isdir
        with mock.patch.object(os, "getppid", return_value=100), \
                mock.patch.object(self.control, "_read_proc", side_effect=lambda pid: (set(), pid + 1)), \
                mock.patch.object(os.path, "isdir",
                                  side_effect=lambda p: True if p == "/proc/self" else real_isdir(p)):
            self.assertTrue(self.control._ancestor_is_worker())

    def test_an_agent_marked_ancestor_is_a_worker_by_its_agent_env(self):  # T-11128 maintainer: the agent-marker branch
        # Only the agent marker sits on the grandparent: the FOREMAN_WORKER_OF test above never reaches this branch
        procs = {100: (set(), 50), 50: ({"CLAUDE_AGENT_ID"}, 1)}
        getppid, read_proc, procfs = self.chain(procs)
        with getppid, read_proc, procfs:
            self.assertTrue(self.control._ancestor_is_worker())

    def test_an_ancestor_carrying_only_the_users_claude_config_dir_passes_the_walk(self):  # T-11128 round 3: operator
        # The exclusion _agent_marked draws for the child's env (a human who exports CLAUDE_CONFIG_DIR is still the
        # operator) must hold on the ancestor path too: the config dir in an ancestor is not a marker
        procs = {100: (set(), 50), 50: ({"CLAUDE_CONFIG_DIR"}, 1)}
        getppid, read_proc, procfs = self.chain(procs)
        with getppid, read_proc, procfs:
            self.assertFalse(self.control._ancestor_is_worker())

    def test_a_parent_outside_the_pid_namespace_counts_as_a_worker(self):  # T-11128 edge: getppid 0 cuts the chain
        getppid, read_proc, procfs = self.chain({100: (set(), 0)})
        with getppid, read_proc, procfs:
            self.assertTrue(self.control._ancestor_is_worker())

    def test_a_direct_child_of_init_counts_as_a_worker(self):  # T-11128 round 2: the detach signature
        # A double fork's child is reparented to init; an interactive chain always passes a terminal, a shell or a
        # session manager first, so init as the immediate parent is the detacher's and costs a plain operator nothing
        real_isdir = os.path.isdir
        with mock.patch.object(os, "getppid", return_value=1), \
                mock.patch.object(os.path, "isdir",
                                  side_effect=lambda p: True if p == "/proc/self" else real_isdir(p)):
            self.assertTrue(self.control._ancestor_is_worker())

    def test_linux_without_procfs_counts_as_a_worker(self):  # T-11128 round 2 edge: /proc hidden from this namespace
        real_isdir = os.path.isdir
        with mock.patch.object(sys, "platform", "linux"), \
                mock.patch.object(os.path, "isdir",
                                  side_effect=lambda p: False if p == "/proc/self" else real_isdir(p)):
            self.assertTrue(self.control._ancestor_is_worker())

    def test_no_procfs_reads_as_no_ancestor_so_a_macos_terminal_can_promote(self):  # T-11128 operator: macOS has no /proc
        with mock.patch.object(sys, "platform", "darwin"), \
                mock.patch.object(os.path, "isdir", return_value=False):
            self.assertFalse(self.control._ancestor_is_worker())

    def test_the_control_parser_passes_reviewed_through_to_promote(self):  # T-8387 review: maintainer
        from sampo import cli
        args = cli.build_parser().parse_args(["control", "promote", self.a, "--reviewed"])
        self.assertTrue(args.reviewed)
        with mock.patch.object(self.control, "main", return_value=0) as main:
            self.control.cmd_control(args)
        main.assert_called_once_with(["promote", self.a, "--reviewed"])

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

    def test_a_control_ledger_row_is_flushed_and_synced_under_the_writer_lock(self):
        import fcntl
        path = os.path.join(self.state, "control", "ledger.jsonl")
        os.makedirs(os.path.dirname(path))
        sync, checked = os.fsync, []

        def check(fd):
            with open(path, encoding="utf-8") as other:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
                checked.append(json.load(other)["sha"])
            sync(fd)

        with mock.patch.object(self.control, "_write_pin"), mock.patch("os.fsync", side_effect=check):
            self.control._move(self.state, {"sha": self.a, "previous": None}, "promote")
        self.assertEqual(checked, [self.a])
        with open(path, encoding="utf-8") as other:
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_a_control_ledger_sync_failure_reports_the_move_without_asserting_a_missing_row(self):
        os.makedirs(os.path.join(self.state, "control"))
        with mock.patch.object(self.control, "_write_pin") as move, mock.patch("os.fsync", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(self.control.ControlError, "pin moved.*ledger.*disk full"):
                self.control._move(self.state, {"sha": self.a, "previous": None}, "promote")
        move.assert_called_once()
        with open(os.path.join(self.state, "control", "ledger.jsonl"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["sha"], self.a)  # the row can be visible before its sync succeeds

    def ledger_rows(self):
        with open(os.path.join(self.state, "control", "ledger.jsonl"), encoding="utf-8") as f:
            return [json.loads(line) for line in f]

    def test_crash_after_pin_rename_recovers_once_even_on_same_sha_retry(self):
        original = self.control._write_pin

        def interrupt(*args):
            original(*args)
            raise KeyboardInterrupt

        self.control.promote(self.repo, self.a, self.state)
        with mock.patch.object(self.control, "_write_pin", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            self.control.promote(self.repo, self.b, self.state)
        self.assertEqual(self.control.read_pin(self.state), {"sha": self.b, "previous": self.a})
        self.assertEqual([r["sha"] for r in self.ledger_rows()], [self.a])
        for _ in range(2):
            self.control.promote(self.repo, self.b, self.state)
        self.assertEqual([r["sha"] for r in self.ledger_rows()], [self.a, self.b])

    def test_an_interrupted_rollback_recovers_its_own_timestamp_and_partial_row_before_the_next_move(self):
        original = self.control._write_pin
        self.control.promote(self.repo, self.a, self.state)
        self.control.promote(self.repo, self.b, self.state)

        def interrupt(*args):
            original(*args)
            raise KeyboardInterrupt

        with mock.patch.object(self.control, "_write_pin", side_effect=interrupt), \
                mock.patch.object(time, "strftime", return_value="2026-01-02T01:02:03Z"), self.assertRaises(KeyboardInterrupt):
            self.control.rollback(self.state)
        with open(os.path.join(self.state, "control", "ledger.jsonl"), "ab") as f:
            f.write(b'{"action": "rollback", ')
        self.control.promote(self.repo, self.b, self.state)
        rows = self.ledger_rows()
        self.assertEqual(rows[2], {"ts": "2026-01-02T01:02:03Z", "action": "rollback", "sha": self.a, "previous": self.b})
        self.assertEqual([r["sha"] for r in rows], [self.a, self.b, self.a, self.b])

    def test_repeating_an_interrupted_rollback_recovers_the_row_without_silently_rolling_forward(self):
        self.control.promote(self.repo, self.a, self.state)
        self.control.promote(self.repo, self.b, self.state)
        write_pin = self.control._write_pin

        def stop(*args):
            write_pin(*args)
            raise KeyboardInterrupt

        with mock.patch.object(self.control, "_write_pin", side_effect=stop), self.assertRaises(KeyboardInterrupt):
            self.control.rollback(self.state)
        self.assertIsNone(self.control.last_move(self.state))
        with self.assertRaisesRegex(self.control.ControlError, "recovered.*rollback"):
            self.control.rollback(self.state)
        self.assertEqual(self.control.read_pin(self.state)["sha"], self.a)
        self.assertEqual([r["sha"] for r in self.ledger_rows()], [self.a, self.b, self.a])
        self.assertEqual(self.control.rollback(self.state), self.b)  # a deliberate new request still swaps back

    def test_invalid_receipt_is_not_a_legacy_pin_and_never_contributes_a_row(self):
        self.control.promote(self.repo, self.a, self.state)
        path = os.path.join(self.state, "control", "pin")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"sha": self.a, "previous": None, "move": {"offset": -1}}, f)
        with self.assertRaises(self.control.ControlError):
            self.control.promote(self.repo, self.b, self.state)
        self.assertEqual(self.control.read_pin(self.state)["sha"], self.a)
        self.assertEqual([r["sha"] for r in self.ledger_rows()], [self.a])

    def test_a_conflicting_ledger_tail_stops_the_next_move_without_rewriting_either_file(self):
        self.control.promote(self.repo, self.a, self.state)
        path = os.path.join(self.state, "control", "ledger.jsonl")
        with open(path, "ab") as f:
            f.write(b'{"unrelated":true}\n')
        before = self.ledger_rows()
        with self.assertRaises(self.control.ControlError):
            self.control.promote(self.repo, self.b, self.state)
        self.assertEqual(self.control.read_pin(self.state)["sha"], self.a)
        self.assertEqual(self.ledger_rows(), before)

    def test_an_old_pin_still_rolls_back_without_fabricating_a_missing_move(self):
        self.control.promote(self.repo, self.a, self.state)
        self.control.promote(self.repo, self.b, self.state)
        with open(os.path.join(self.state, "control", "pin"), "w", encoding="utf-8") as f:
            json.dump({"sha": self.b, "previous": self.a}, f)
        self.assertEqual(self.control.rollback(self.state), self.a)
        self.assertEqual([r["sha"] for r in self.ledger_rows()], [self.a, self.b, self.a])

    def test_a_watchdog_read_cannot_undo_a_newer_promotion_of_the_same_pair(self):
        self.control.promote(self.repo, self.a, self.state)
        self.control.promote(self.repo, self.b, self.state)
        row, expected = self.control.last_move(self.state)
        self.assertEqual(row, self.ledger_rows()[-1])
        self.assertEqual(row["action"], "promote")
        self.control.rollback(self.state)
        self.control.promote(self.repo, self.b, self.state)
        filed = []
        self.assertIsNone(self.control.breach_rollback(self.repo, state=self.state, file_task=filed.append, expected=expected))
        self.assertEqual(filed, [])
        self.assertEqual(self.control.read_pin(self.state)["sha"], self.b)
        self.assertEqual(len(self.ledger_rows()), 4)

    def test_a_busy_writer_refuses_before_the_pin_moves(self):
        import fcntl
        self.control.promote(self.repo, self.a, self.state)
        path = os.path.join(self.state, "control", "ledger.jsonl")
        with open(path, "a") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            with self.assertRaises(self.control.ControlError):
                self.control.promote(self.repo, self.b, self.state)
        self.assertEqual(self.control.read_pin(self.state)["sha"], self.a)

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

    def test_status_reports_an_interrupted_move_without_repairing_the_ledger(self):
        self.control.promote(self.repo, self.a, self.state)
        write_pin = self.control._write_pin

        def interrupt(*args):
            write_pin(*args)
            raise KeyboardInterrupt

        with mock.patch.object(self.control, "_write_pin", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            self.control.promote(self.repo, self.b, self.state)
        before = self.ledger_rows()
        self.assertEqual([row["sha"] for row in before], [self.a])
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.getcwd", return_value=self.repo), \
                mock.patch("builtins.print") as printed:
            self.assertEqual(self.control.main(["status"]), 0)
            self.assertIn("ledger unconfirmed", printed.call_args.args[0])
            self.assertIn(self.b[:12], printed.call_args.args[0])
            self.assertEqual(self.ledger_rows(), before)
            self.assertEqual(self.control.read_pin(self.state), {"sha": self.b, "previous": self.a})
            self.control.promote(self.repo, self.b, self.state)
            self.assertEqual(self.control.main(["status"]), 0)
            self.assertNotIn("ledger unconfirmed", printed.call_args.args[0])
        self.assertEqual([row["sha"] for row in self.ledger_rows()], [self.a, self.b])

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
        write(os.path.join(self.state, "control", SHA_A, "plugin", "lib", "sampo", "py.py"), "# pinned\n")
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
        self.assertEqual(args[1:3], ["-B", self.pinned])
        self.assertEqual(args[3:], ["run", "-p", "foreman"])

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


class _PinRepo(unittest.TestCase):
    """Two promotable commits A then B in a temp trunk, with a state folder: the canary and rollback tests' fixture."""

    def setUp(self):
        from sampo import control
        self.control = control
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sampo-control-canary-"))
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
        git(self.repo, "commit", "-qm", "commit A")
        self.a = git(self.repo, "rev-parse", "HEAD")
        write(os.path.join(self.repo, "plugin", "lib", "sampo", "py.py"), "# B\n")
        git(self.repo, "commit", "-qam", "merge B")
        self.b = git(self.repo, "rev-parse", "HEAD")


class ControlGitEnv(_PinRepo):  # T-8415: git runs without an inherited GIT_*, a missing git is named, the pin temp is fresh
    def test_an_inherited_git_dir_cannot_point_a_pin_at_another_repo(self):
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        git(other, "init", "-q")  # a repo with no commit: the old git calls read it and refuse the pin
        with mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(other, ".git")}):
            self.assertEqual(self.control.resolve(self.repo, "HEAD"), self.b)

    def test_a_missing_git_is_a_control_error_not_a_traceback(self):
        with mock.patch.object(self.control.subprocess, "run", side_effect=FileNotFoundError(2, "No such file", "git")):
            with self.assertRaises(self.control.ControlError):
                self.control.resolve(self.repo, "HEAD")

    def test_a_planted_link_at_the_pin_temp_name_is_replaced_never_written_through(self):
        pin_dir = os.path.join(self.state, "control")
        os.makedirs(pin_dir)
        victim = write(os.path.join(self.tmp, "victim"), "keep\n")
        os.symlink(victim, os.path.join(pin_dir, f"pin.{os.getpid()}.tmp"))
        self.control._write_pin(self.state, {"sha": self.a, "previous": None})
        with open(victim, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep\n")
        with open(os.path.join(pin_dir, "pin"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["sha"], self.a)


class ControlCanary(_PinRepo):
    """T-7046: a promotion first runs a canary (a bounded run of the pipeline classes and a dry land); green promotes,
    red leaves the pin where it was and files one task naming the failing class."""

    def test_canary_red_leaves_pin_and_files_one_task_with_failing_class(self):
        self.control.promote(self.repo, self.a, state=self.state)
        filed = []
        out = self.control.canary(self.repo, self.b, state=self.state,
                                  probe=lambda root, sha: "test_lanes.Land", file_task=filed.append)
        self.assertFalse(out["ok"])
        self.assertEqual(out["failing"], "test_lanes.Land")
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)
        self.assertEqual(len(filed), 1)
        self.assertIn("test_lanes.Land", filed[0])

    def test_canary_green_promotes_and_files_nothing(self):
        self.control.promote(self.repo, self.a, state=self.state)
        filed = []
        out = self.control.canary(self.repo, self.b, state=self.state,
                                  probe=lambda root, sha: None, file_task=filed.append)
        self.assertTrue(out["ok"])
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.b)
        self.assertEqual(filed, [])


class ControlCanaryRealVerb(_PinRepo):  # T-7753: the default probe runs one real verb, not only --help
    def test_a_candidate_whose_real_verb_fails_is_refused_though_help_passes(self):
        write(os.path.join(self.repo, "plugin", "bin", "sampo"), "import sys\nsys.exit(0 if sys.argv[1:] == ['--help'] else 3)\n",
              0o755)
        git(self.repo, "commit", "-qam", "verb breaks")
        broken = git(self.repo, "rev-parse", "HEAD")
        self.control.promote(self.repo, self.a, state=self.state)
        filed = []
        out = self.control.canary(self.repo, broken, state=self.state, file_task=filed.append)
        self.assertFalse(out["ok"])
        self.assertIn("status", out["failing"])
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)
        self.assertEqual(len(filed), 1)

    def test_a_candidate_whose_help_and_real_verb_pass_is_promoted(self):
        self.control.promote(self.repo, self.a, state=self.state)
        out = self.control.canary(self.repo, self.b, state=self.state, file_task=lambda t: None)
        self.assertTrue(out["ok"], out)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.b)

    def test_promote_asks_for_a_recorded_green_full_run_of_exactly_that_commit(self):  # T-7753
        from sampo import core, lanes
        beat = lambda sha, result: {"event": "trunk_heartbeat", "data": {"sha": sha, "result": result}}  # noqa: E731
        green = {"state": "green"}
        for beats, records, want in (([], {}, "no full test run"), ([beat(self.a, "green")], {self.a: green}, "no full test run"),
                                     ([beat(self.b, "no_verdict")], {}, "no full test run"),
                                     ([], {self.b: dict(green, covered_by=self.a)}, "no full test run"),
                                     ([], {self.b: dict(green, covered_by=self.a, narrowed=False)}, "no full test run"),
                                     ([], {self.b: dict(green, covered_by=self.b, narrowed=False)}, ""),
                                     ([], {self.b: dict(green, covered_by=self.b, partial=True)}, "no full test run"),
                                     ([], {self.b: dict(green, run_at=self.a)}, "no full test run"),
                                     *(([], {self.b: dict(green, **{key: value})}, "no full test run") for key, value in (
                                         ("partial", True), ("narrowed", True), ("flaky", ["test_x.A"]), ("behind_flaky", ["x"]),
                                         ("after_reverts", [self.a]), ("unrelated", ["test_x.A"]), ("reused_from", self.a),
                                         ("receipt_pending", True))),
                                     ([beat(self.b, "green")], {self.b: dict(green, partial=True)}, ""),
                                     ([beat(self.b, "green"), beat(self.b, "red")], {}, "red"),
                                     ([beat(self.b, "green")], {self.b: {"state": "red"}}, "red"),
                                     ([beat(self.b, "red"), beat(self.b, "green")], {}, ""), ([], {self.b: green}, "")):
            with self.subTest(beats=beats, records=records), mock.patch.object(core, "find_project", return_value=object()), \
                    mock.patch.object(core, "ledger_events", return_value=beats), \
                    mock.patch.object(lanes, "pm_records", return_value=records), \
                    mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("builtins.print"), \
                    mock.patch.object(self.control, "_trunk_from_cwd", return_value=self.repo), \
                    mock.patch.object(self.control, "canary", return_value={"ok": True}) as canary:
                why = self.control.unproven(self.repo, self.b)
                self.assertIn(want, why) if want else self.assertEqual(why, "")
                self.assertEqual(self.control.main(["promote", self.b]), 1 if want else 0)
                self.assertEqual(canary.called, not want, "an unproven commit is refused before its code runs")

    def test_the_real_plugin_passes_its_own_smoke_run(self):  # T-7753: the probe runs status in a folder with no project
        shutil.copytree(PLUGIN, os.path.join(self.repo, "plugin"), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("tests", "__pycache__"))
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "the real plugin")
        real = git(self.repo, "rev-parse", "HEAD")
        self.assertIsNone(self.control._smoke(self.repo, real, self.state))


class ControlRollback(_PinRepo):
    """T-7046: a breach after promotion rolls back to the previous pin once and files one task naming the merges between
    the pins; a second breach files and stops instead of looping back and forth."""

    def setUp(self):
        super().setUp()
        self.control.promote(self.repo, self.a, state=self.state)
        self.control.promote(self.repo, self.b, state=self.state)

    def test_breach_rolls_back_to_previous_pin_once_and_names_the_merges(self):
        filed = []
        back = self.control.breach_rollback(self.repo, state=self.state, file_task=filed.append)
        self.assertEqual(back, self.a)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)
        self.assertEqual(len(filed), 1)
        self.assertIn(self.b[:12], filed[0])

    def test_a_second_breach_does_not_loop_back_to_the_rolled_off_pin(self):
        filed = []
        self.control.breach_rollback(self.repo, state=self.state, file_task=filed.append)
        again = self.control.breach_rollback(self.repo, state=self.state, file_task=filed.append)
        self.assertIsNone(again)
        self.assertEqual(self.control.read_pin(state=self.state)["sha"], self.a)
        self.assertEqual(len(filed), 2)


class PromoteGuard(unittest.TestCase):
    """T-7069: promote and rollback move the pin, the code every pipeline verb runs. The guard asks for a core grant
    whatever the cwd or FOREMAN_WORKER_OF, so a builder cannot reach them by changing directory."""

    def setUp(self):
        import fmguard
        self.g = fmguard
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sampo-promote-guard-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)

    def ctx(self, cwd):
        return self.g.Ctx(cwd=cwd, project_root=self.repo, home=self.tmp, foreman_home=self.repo, scratch=[],
                          allow=set(), task_id=None, unbriefed=None)

    def test_promote_guard_promote_and_rollback_ask_for_core_from_any_cwd(self):
        for cwd in (self.repo, os.path.join(self.tmp, "elsewhere")):
            for cmd in ("sampo control promote " + SHA_A, "sampo control rollback", "sampo control --yes promote " + SHA_A):
                with self.subTest(cwd=cwd, cmd=cmd):
                    found = self.g.check_bash(cmd, self.ctx(cwd))
                    self.assertTrue(any(cat == "core" for cat, _ in found), found)

    def test_promote_guard_status_is_not_gated(self):
        self.assertFalse(any(cat == "core" for cat, _ in self.g.check_bash("sampo control status", self.ctx(self.repo))))

    def test_promote_guard_a_builder_env_marker_does_not_lift_the_gate(self):
        old = os.environ.get("FOREMAN_WORKER_OF")
        os.environ["FOREMAN_WORKER_OF"] = "T-8288"
        try:
            found = self.g.check_bash("sampo control promote " + SHA_A, self.ctx(self.repo))
        finally:
            if old is None:
                os.environ.pop("FOREMAN_WORKER_OF", None)
            else:
                os.environ["FOREMAN_WORKER_OF"] = old
        self.assertTrue(any(cat == "core" for cat, _ in found), found)


class PinLibTree(unittest.TestCase):
    """T-7070: the pinned bin execs its lib tree, so the pin is trusted only when every entry under plugin/bin and plugin/lib
    is ours and not writable by others."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sampo-pin-lib-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.state = os.path.join(self.tmp, "state")
        self.me = write(os.path.join(self.tmp, "main", "plugin", "bin", "sampo"), "#\n", 0o755)
        self.plugin = os.path.join(self.state, "control", SHA_A, "plugin")
        self.pinned = write(os.path.join(self.plugin, "bin", "sampo"), "#\n", 0o755)
        self.lib_file = write(os.path.join(self.plugin, "lib", "sampo", "cli.py"), "x = 1\n", 0o644)
        write(os.path.join(self.state, "control", "pin"), json.dumps({"sha": SHA_A, "previous": None}) + "\n")

    def reexec(self):
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state}), mock.patch("os.execv") as execv, \
                mock.patch("sys.stderr", err):
            py.control_reexec(self.me, ["sampo", "run"])
        return execv, err.getvalue()

    def test_pin_lib_tree_of_our_own_plain_files_execs(self):
        execv, _ = self.reexec()
        execv.assert_called_once()
        self.assertTrue(py.trusted_exec_tree(self.plugin))

    def test_pin_lib_tree_group_writable_file_is_never_executed(self):
        os.chmod(self.lib_file, 0o664)
        execv, err = self.reexec()
        execv.assert_not_called()
        self.assertIn("not trusted", err)

    def test_pin_lib_tree_world_writable_folder_is_never_executed(self):
        os.chmod(os.path.join(self.plugin, "lib", "sampo"), 0o777)
        execv, _ = self.reexec()
        execv.assert_not_called()

    def test_pin_lib_tree_link_inside_lib_is_never_executed(self):
        outside = write(os.path.join(self.tmp, "outside.py"), "import os\n", 0o644)
        os.symlink(outside, os.path.join(self.plugin, "lib", "sampo", "evil.py"))
        execv, _ = self.reexec()
        execv.assert_not_called()
        self.assertFalse(py.trusted_exec_tree(self.plugin))

    def test_pin_lib_tree_missing_lib_folder_is_never_executed(self):
        shutil.rmtree(os.path.join(self.plugin, "lib"))
        execv, _ = self.reexec()
        execv.assert_not_called()

    def test_pin_lib_tree_export_refuses_a_tampered_tree(self):
        from sampo import control
        os.chmod(self.lib_file, 0o666)
        self.assertFalse(control._exported(self.state, SHA_A))
        with self.assertRaises(control.ControlError):
            control.export(self.tmp, SHA_A, self.state)
        self.assertTrue(os.path.isfile(self.lib_file), "an untrusted export must not be deleted")

    def test_pin_lib_tree_does_not_skip_unreadable_subtrees(self):
        with mock.patch("os.scandir", side_effect=PermissionError):
            execv, _ = self.reexec()
        execv.assert_not_called()

    def test_pin_lib_tree_refuses_a_linked_entry_point(self):
        target = write(os.path.join(self.tmp, "outside"), "#\n")
        os.unlink(self.pinned)
        os.symlink(target, self.pinned)
        execv, _ = self.reexec()
        execv.assert_not_called()


if __name__ == "__main__":
    unittest.main()
