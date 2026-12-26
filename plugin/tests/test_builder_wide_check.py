"""T-4514: a builder agent never starts the wide check (sampo check --affected, the full sampo check): the main thread
runs the affected one at sampo lane accept, in a one-at-a-time queue, and a builder's copy doubled a 30 to 50 minute run
(three builders on 2026-11-12). The refusal is the PreToolUse hook's, keyed on the one thing only a builder's own Bash
call carries: an agent_id with the builder agent_type. The CLI refuses nothing by where it runs (a lane is also the
train's, the accept check's and the main thread's place, and every lane fixture in the tests). A second check of the
same kind on the same tree while one runs is refused with the first one's pid and log path (a flock beside the project's
state, never a process-list pattern)."""
# map-links: plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py
import io
import json
import os
import shlex
import subprocess
import sys
import time
import unittest

from test_lane_train import TrainCase

from helpers import FM
import fmguard
from sampo import core as c
from sampo import hooks
from sampo import train


class Calm(TrainCase):
    def setUp(self):
        # the accept check that runs these tests has SAMPO_CHECK_LOG set (test_run.HARNESS_ENV lets tests inherit it)
        # (core.mirror_env turned the SAMPO_ names into FOREMAN_ ones at import)
        for k in ("CHECK_LOG", "LANE_CHILD"):
            for pre in ("SAMPO_", "FOREMAN_"):
                if pre + k in os.environ:
                    self.addCleanup(os.environ.__setitem__, pre + k, os.environ.pop(pre + k))
        super().setUp()


WIDE = ("sampo check --affected", "sampo check", "fm check --fresh", "sampo check --affected --hold --evidence T-1",
        "python3 plugin/bin/sampo check --affected --json", "sampo quiet -- sampo check --affected",
        "FOREMAN_LOAD_GATE=0 sampo check run", "sampo check --since HEAD~1 --affected",
        # T-4785 review: a valued option before a setup verb's name made the hook read the name as the verb, not as
        # the option's value, and let the wide check through; one reading of the words (fmguard.check_args) now
        "sampo check --cell list --affected", "sampo check --python list --fresh", "sampo check --since add --hold",
        "sampo check --frobnicate list --affected")
# T-4546: what a builder hands to sampo task evidence --run / --bench (the same wrappers as a direct call)
EVIDENCE_INNER = ("sampo check --affected", "sampo check", "fm quiet -- sampo check --affected",
                  "FOREMAN_LOAD_GATE=0 sampo check --fresh", "python3 plugin/bin/sampo check --affected --json",
                  "python3 plugin/tests/run.py test_x && sampo check --affected",
                  "sampo task evidence T-1 --step 1 --run 'sampo check --affected'")
NARROW = ("python3 plugin/tests/run.py test_x -k name", "sampo check add 'true'", "sampo check list", "sampo check --help",
          "sampo check paths", "sampo task evidence T-1 --step 1 --run \"python3 plugin/tests/run.py test_x\"",
          "git status")


class BuilderHook(Calm):
    def setUp(self):
        super().setUp()
        self.tid = self.lane(1, "a.txt")
        self.path = os.path.join(self.tmp, "lane1")

    def pre(self, cmd, **ids):
        return self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": self.path,
                                        "session_id": "sess-b", **ids})

    def builder(self, cmd):
        # T-14279: a builder's writes are its own lane's, and its transcript's first row says which lane it was started in
        aid, log = "a42cb51b932d1111a", os.path.join(self.tmp, "sess-b.jsonl")
        own = os.path.join(self.tmp, "sess-b", "subagents", f"agent-{aid}.jsonl")
        os.makedirs(os.path.dirname(own), exist_ok=True)
        with open(own, "w") as f:
            f.write(json.dumps({"cwd": self.path}) + "\n")
        return self.pre(cmd, agent_id=aid, agent_type="sampo:builder", transcript_path=log)

    def with_runner(self):  # T-6432: the refusal names plugin/tests/run.py only in a repo that has it
        os.makedirs(os.path.join(self.path, "plugin", "tests"), exist_ok=True)
        open(os.path.join(self.path, "plugin", "tests", "run.py"), "w").close()

    def test_a_refusal_in_a_repo_without_the_runner_names_no_runner_it_lacks(self):  # T-6432: kith sessions' 'No such file'
        self.assertFalse(os.path.exists(os.path.join(self.path, "plugin", "tests", "run.py")))
        r = self.builder("sampo check --affected")
        why = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
        self.assertNotIn("plugin/tests/run.py", why)
        self.assertIn("your repo's own test command", why)

    def test_a_headless_runner_workers_wide_check_in_a_lane_is_refused(self):
        self.with_runner()
        # T-6441: sampo run's claude -p workers carry no agent_id, only FOREMAN_DRIVE_TASK; each ran the whole suite in
        # its lane while the run's merge (serve._integrate) runs the gates again on the rebased lane
        for cmd in ("sampo check --affected", "sampo check"):
            r = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": self.path, "session_id": "sess-b"}, env={"FOREMAN_DRIVE_TASK": self.tid})
            self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))
            why = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
            self.assertEqual(len(why.splitlines()), 1, why)
            for need in ("sampo run", "plugin/tests/run.py", "-k"):
                self.assertIn(need, why, cmd)

    def test_worker_is_never_sent_back_to_a_runner_that_ward_blocks(self):
        # T-14317. An old lane can still have a runner that looks like a state writer.
        self.with_runner()
        runner = os.path.join(self.path, "plugin", "tests", "run.py")
        with open(runner, "w") as f:
            f.write("STATE = '.sampo/'\nprint(STATE)\n")
        env = {"FOREMAN_DRIVE_TASK": self.tid}

        def refusal(cmd):
            pl = {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": self.path, "session_id": "sess-b"}
            r = self.hook("PreToolUse", pl, env=env)
            self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))
            return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]

        narrow = "python3 plugin/tests/run.py test_steward_stall"
        self.assertIn("state-direct", refusal(narrow))
        why = refusal("sampo check --affected")
        self.assertNotIn("python3 plugin/tests/run.py", why)
        self.assertNotIn("task finish", why)
        self.assertIn("state-direct", why)
        self.assertIn("lead", why)

        # A copied runner still needs the environment check. It sets TMPDIR and belongs to another repository.
        with open(os.path.join(os.path.dirname(__file__), "run.py"), "rb") as src, open(runner, "wb") as dst:
            dst.write(src.read())
        self.assertIn("TMPDIR", refusal(narrow))
        self.assertIn("state environment", refusal("sampo check --affected"))

        # Repeat with the guard installed in this fixture's main checkout and run.py in a worktree the repository keeps
        # (T-7527: a worktree anywhere else, as this fixture's lane1 beside the checkout, is no trusted runner).
        from unittest import mock
        kept = os.path.join(self.repo + ".lanes", "lane2")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "--detach", kept], check=True)
        os.makedirs(os.path.join(kept, "plugin", "tests"))
        with open(runner, "rb") as src, open(os.path.join(kept, "plugin", "tests", "run.py"), "wb") as dst:
            dst.write(src.read())
        for folder in (self.repo, kept):
            lib = os.path.join(folder, "plugin", "lib")
            os.makedirs(lib, exist_ok=True)
            open(os.path.join(lib, "fmguard.py"), "w").close()
        pl = {"tool_name": "Bash", "tool_input": {"command": narrow}, "cwd": kept, "session_id": "sess-b"}
        main = os.path.join(self.repo, "plugin", "lib", "fmguard.py")
        with mock.patch.object(fmguard, "__file__", main), mock.patch.dict(os.environ, env):
            wide = dict(pl, tool_input={"command": "sampo check --affected"})
            self.assertIn("python3 plugin/tests/run.py", hooks._builder_check_deny(wide, fmguard)[1])
            self.assertIsNone(hooks._guard_decision(pl, fmguard)[4])
            self.assertIsNone(hooks._state_env_ask(pl, fmguard))
            self.assertIsNone(hooks._builder_check_deny(pl, fmguard))

    def test_the_worker_refusal_reads_the_drive_env_and_the_lane(self):
        pl = {"tool_name": "Bash", "tool_input": {"command": "sampo check --affected"}, "cwd": self.path}
        old = os.environ.pop("FOREMAN_DRIVE_TASK", None)
        self.addCleanup(lambda: os.environ.__setitem__("FOREMAN_DRIVE_TASK", old) if old else os.environ.pop("FOREMAN_DRIVE_TASK", None))
        self.assertIsNone(hooks._builder_check_deny(pl, fmguard))
        os.environ["FOREMAN_DRIVE_TASK"] = self.tid
        self.assertEqual(c.lane_top(self.path), os.path.realpath(self.path))
        self.assertEqual(hooks._builder_check_deny(pl, fmguard)[0], "deny")
        self.assertIsNone(hooks._builder_check_deny(dict(pl, cwd=self.repo), fmguard))

    def test_a_headless_worker_outside_a_lane_or_a_plain_session_may_run_the_wide_check(self):
        # the one-at-a-time sampo run works in the main checkout: there its own check is the gate
        main = self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "sampo check --affected"},
                                        "cwd": self.repo, "session_id": "sess-b"}, env={"FOREMAN_DRIVE_TASK": self.tid})
        self.assertNotIn("sampo run", main.stdout + main.stderr)
        plain = self.pre("sampo check --affected")
        self.assertNotIn("sampo run", plain.stdout + plain.stderr)

    def test_a_fixers_own_wide_check_is_refused_too(self):  # T-5681 review: the editing set, not builder alone
        for cmd in ("sampo check --affected", "sampo check"):
            r = self.pre(cmd, agent_id="a42cb51b932d1111a", agent_type="sampo:fixer")
            self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))

    def test_a_builders_own_wide_check_is_refused_with_one_line_naming_the_targeted_form(self):
        self.with_runner()
        for cmd in WIDE:
            r = self.builder(cmd)
            self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))
            why = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
            self.assertEqual(len(why.splitlines()), 1, why)
            if "--frobnicate" in cmd:  # T-5681: the guard's builder confine reads an option it doesn't know as a gate change
                self.assertIn("blocked confine", why, cmd)  # first (a brief-less builder is confined too now), so
                continue  # the wide-check wording is not reached for it
            for need in ("main thread", "sampo lane accept", "plugin/tests/run.py", "-k"):
                self.assertIn(need, why, cmd)

    def test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call(self):
        self.with_runner()
        # T-4546: --run and --bench hand a command to bash; the hook read only the outer one
        for inner in EVIDENCE_INNER:
            for cmd in (f"sampo task evidence T-1 --step 1 --run {shlex.quote(inner)}",
                        f"fm task evidence T-1 --ac 1 --run={shlex.quote(inner)}",
                        f"sampo task evidence T-1 --bench {shlex.quote(inner)} --repeat 3",
                        f"sampo -p x task evidence T-1 --step 2 --timeout 60 --run {shlex.quote(inner)}",
                        f"FOREMAN_X=1 sampo quiet -- sampo task evidence T-1 --step 1 --run {shlex.quote(inner)}",
                        f"cd lane && sampo task evidence T-1 --step 1 --run {shlex.quote(inner)}"):
                r = self.builder(cmd)
                self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))
                why = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
                self.assertEqual(len(why.splitlines()), 1, why)
                if " -p x " in cmd:  # T-14279: a builder's write that names a project is refused before its command is read
                    self.assertIn("names a project", why, cmd)
                    continue
                for need in ("main thread", "sampo lane accept", "plugin/tests/run.py", "-k"):
                    self.assertIn(need, why, cmd)

    def script(self, name, text):
        path = os.path.join(self.path, ".fm-scratch", name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        return ".fm-scratch/" + name

    def test_a_wide_check_in_a_run_file_script_is_refused_like_a_typed_run(self):
        wide = self.script("wide.sh", "set -e\npython3 plugin/tests/run.py test_x\nsampo check --affected\n")
        for cmd in (f"sampo task evidence T-1 --step 1 --run-file {wide}",
                    f"sampo task evidence T-1 --step 1 --run-file={wide}",
                    f"sampo quiet -- sampo task evidence T-1 --step 1 --run-file {wide}"):
            r = self.builder(cmd)
            self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))
            why = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
            self.assertIn("sampo lane accept", why, cmd)

    def test_an_affected_free_run_file_script_is_not_refused_to_a_builder(self):
        ok = self.script("ok.sh", "python3 plugin/tests/run.py test_x -k y\nsampo check list\n")
        r = self.builder(f"sampo task evidence T-1 --step 1 --run-file {ok}")
        self.assertNotIn("sampo lane accept", r.stdout + r.stderr)

    def test_an_unreadable_or_variable_run_file_path_is_refused_with_its_reason(self):
        big = self.script("big.sh", "#" * (hooks.RUN_FILE_READ_MAX + 10))
        for path, reason in ((".fm-scratch/none.sh", "no file"), ("$HOME/s.sh", "variable or a glob"),
                             (".fm-scratch/*.sh", "variable or a glob"), (big, "too big")):
            for cmd in (f"sampo task evidence T-1 --step 1 --run-file {path}",
                        f"sampo task evidence T-1 --step 1 --run-file '{path}'"):
                r = self.builder(cmd)
                self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))
        why = []
        self.assertTrue(hooks._runs_wide_check("sampo task evidence T-1 --run-file nope.sh", fmguard, cwd=self.path, why=why))
        self.assertIn("no file", " ".join(why))
        fifo = os.path.join(self.path, ".fm-scratch", "pipe")
        os.mkfifo(fifo)  # its open() would block the hook until a writer came: read as not a regular file, at once
        why = []
        self.assertTrue(hooks._runs_wide_check("sampo task evidence T-1 --run-file .fm-scratch/pipe", fmguard,
                                               cwd=self.path, why=why))
        self.assertIn("not a regular file", " ".join(why))

    def test_the_hook_and_the_guard_read_the_same_tilde_folders(self):  # T-14277: hooks keeps its own copy of the pattern
        with open(hooks.__file__, encoding="utf-8") as f:
            self.assertIn(f're.match(r"{fmguard.TILDE_DIRS}", path)', f.read())

    def test_task_auto_runs_its_run_string_under_the_same_wide_check_rule(self):  # T-7934: auto is evidence's routine
        self.assertTrue(hooks._runs_wide_check('sampo task auto T-1 --step 1 --run "sampo check --affected"', fmguard))
        self.assertFalse(hooks._runs_wide_check('sampo task auto T-1 --step 1 --run "python3 -m unittest x"', fmguard))

    def test_the_task_parsers_own_project_flag_does_not_hide_the_wide_check(self):  # T-7934 review (adversary)
        self.assertTrue(hooks._runs_wide_check('sampo task -p SLUG auto T-1 --step 1 --run "sampo check --affected"',
                                               fmguard))
        self.assertTrue(hooks._runs_wide_check('sampo task --project SLUG evidence T-1 --run "sampo check --affected"',
                                               fmguard))
        self.assertFalse(hooks._runs_wide_check('sampo task -p SLUG auto T-1 --step 1 --run "python3 -m unittest x"',
                                                fmguard))

    def test_every_spelling_of_the_task_parsers_leading_options_still_reads_the_verb(self):  # T-7934 round 2 (adversary)
        for prefix in ("--json", "-pSLUG", "--project=SLUG", "-p A -p B", "--json -p SLUG", "--"):
            for verb in ("evidence", "auto"):
                cmd = f'sampo task {prefix} {verb} T-1 --step 1 --run "sampo check --affected"'
                self.assertTrue(hooks._runs_wide_check(cmd, fmguard), cmd)

    def test_task_prove_runs_its_run_and_same_strings_under_the_wide_check_rule(self):  # T-7934 round 2 (adversary)
        self.assertTrue(hooks._runs_wide_check('sampo task prove T-1 --run "sampo check --affected"', fmguard))
        self.assertTrue(hooks._runs_wide_check('sampo task prove T-1 --same "sampo check --affected"', fmguard))
        self.assertFalse(hooks._runs_wide_check('sampo task prove T-1 --run "python3 -m unittest x"', fmguard))

    def test_a_run_file_script_is_not_refused_to_the_main_thread(self):
        wide = self.script("wide2.sh", "sampo check --affected\n")
        r = self.pre(f"sampo task evidence T-1 --step 1 --run-file {wide}")
        self.assertNotIn("sampo lane accept", r.stdout + r.stderr)

    def test_the_wide_check_in_an_evidence_run_is_not_refused_to_the_main_thread_or_a_reviewer(self):
        cmd = f"sampo task evidence T-1 --step 1 --run {shlex.quote(EVIDENCE_INNER[0])}"
        for ids in ({}, {"agent_id": "a42cb51b932d2222a", "agent_type": "sampo:reviewer"}):
            r = self.pre(cmd, **ids)
            self.assertNotIn("sampo lane accept", r.stdout + r.stderr, ids)

    def test_an_evidence_run_of_tests_or_a_recorded_text_is_not_refused_to_a_builder(self):
        for cmd in ("sampo task evidence T-1 --step 1 --run 'python3 plugin/tests/run.py test_accept_check -k check'",
                    "sampo task evidence T-1 --step 1 --run 'sampo check list'",
                    "sampo task evidence T-1 --step 1 --run 'sampo check add true'",
                    "sampo task evidence T-1 --step 1 --run 'sampo check --evidence T-1 --step 1 --lock'",
                    "sampo task evidence T-1 --step 1 --run 'echo sampo check --affected'",
                    "sampo task evidence T-1 'sampo check --affected' 'recorded, never run'",
                    "sampo task evidence T-1 --step 1 --timeout 60 --run 'python3 plugin/tests/run.py test_x'"):
            r = self.builder(cmd)
            self.assertNotIn("sampo lane accept", r.stdout + r.stderr, cmd)

    def test_evidence_nested_deeper_than_the_bound_is_refused_whole_not_read_forever(self):
        # nothing honest nests it: past hooks.EVIDENCE_NEST_MAX the call is refused, by this rule or the guard's own depth limit
        for levels, refused in ((2, False), (hooks.EVIDENCE_NEST_MAX + 2, True)):
            inner = "python3 plugin/tests/run.py test_x"
            for _ in range(levels):
                inner = f"sampo task evidence T-1 --step 1 --run {shlex.quote(inner)}"
            r = self.builder(inner)
            self.assertEqual(r.returncode == 2, refused, (levels, r.stdout, r.stderr))
        self.assertTrue(hooks._runs_wide_check(inner, fmguard))  # this rule's own refusal, whatever the guard says first

    def test_the_same_calls_from_the_main_thread_a_reviewer_or_a_headless_run_are_not_refused(self):
        for cmd in WIDE:
            for ids in ({}, {"agent_id": "a42cb51b932d2222a", "agent_type": "sampo:reviewer"},
                        {"agent_type": "sampo:builder"}):  # a builder type without an agent_id is no subagent's call
                r = self.pre(cmd, **ids)
                self.assertNotIn("sampo lane accept", r.stdout + r.stderr, (cmd, ids))

    def test_a_builders_own_test_runs_and_the_check_setup_verbs_are_not_refused(self):
        for cmd in NARROW:
            r = self.builder(cmd)
            self.assertNotIn("sampo lane accept", r.stdout + r.stderr, cmd)

    def test_a_check_run_in_a_lane_by_the_cli_is_never_refused(self):
        # the train, the accept check, the main thread and every lane fixture run it here: no agent_id, no refusal
        r = self.fm("check", "--affected", cwd=self.path, check=False)
        self.assertNotEqual(r.returncode, 2, r.stderr)
        self.assertNotIn("main thread", r.stderr)
        self.assertEqual(self.fm("check", cwd=self.path, check=False).returncode, 0)
        self.assertEqual(self.gate_runs(), 1)

    def test_the_accept_checks_run_carries_its_stdout_log(self):
        seen = {}

        class P:  # a Popen that records the environment it was started with
            pid, returncode = 1, 0

            def __init__(self, argv, **kw):
                seen.update(kw["env"])
                self.stdout = io.StringIO("")  # T-4851: _run_check reads the pipe itself, line by line

            def wait(self, timeout=None):
                return 0
        from unittest import mock
        with mock.patch.object(train.subprocess, "Popen", P), mock.patch.object(c, "stdout_log", return_value="/x/accept.log"):
            train._run_check(["true"], self.path)
        self.assertEqual(seen.get("SAMPO_LANE_CHILD"), "1")
        self.assertEqual(seen.get("SAMPO_CHECK_LOG"), "/x/accept.log")


class SecondCheck(Calm):
    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)

    def test_a_second_check_of_the_same_kind_is_refused_with_the_first_ones_pid_and_log(self):
        log = os.path.join(self.tmp, "first.log")
        for kind, argv in (("full", ["check"]), ("affected", ["check", "--affected"])):
            with c.check_claim(self.p, kind, log=log):
                r = self.fm(*argv, check=False)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn(f"pid {os.getpid()}", r.stderr)
                self.assertIn(log, r.stderr)
                self.assertEqual(len([ln for ln in r.stderr.splitlines() if "refused" in ln]), 1, r.stderr)
        self.assertEqual(self.gate_runs(), 0, "the refused run started nothing")

    def test_a_second_check_of_another_kind_or_on_another_tree_is_not_refused(self):
        with c.check_claim(self.p, "full", log=None):
            r = self.fm("check", "--affected", check=False)  # (it may fail on its own: nothing linked to run)
            self.assertNotIn("already running", r.stderr)
            self.assertNotEqual(r.returncode, 2, r.stderr)
            other = c.Project(self.p.slug, os.path.join(self.tmp, "elsewhere"), self.p.dir)
            with c.check_claim(other, "full", log=None):  # a different tree: its own claim
                pass

    def test_a_second_check_runs_once_the_first_is_over_even_if_it_died_without_cleaning_up(self):
        with c.check_claim(self.p, "full", log=None):
            pass
        self.assertEqual(self.fm("check", "--fresh").returncode, 0)
        self.assertEqual(self.gate_runs(), 1)
        # a claim file left by a process that is gone holds nothing: the flock died with it
        folder = os.path.join(self.p.dir, "check-claims")
        for name in os.listdir(folder):
            with open(os.path.join(folder, name), "w") as f:
                json.dump({"pid": 2 ** 22 + 1, "log": "/gone.log"}, f)
        self.assertEqual(self.fm("check", "--fresh").returncode, 0)
        self.assertEqual(self.gate_runs(), 2)

    def test_a_second_real_check_started_while_the_first_one_runs_is_refused_with_its_pid(self):
        release = os.path.join(self.repo, "RELEASE")
        self.fm("check", "add", "while [ ! -e RELEASE ]; do sleep 0.1; done")
        log = os.path.join(self.tmp, "first.out")
        env = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1", FOREMAN_DOCTOR_BENCH="0")
        with open(log, "w") as out:
            first = subprocess.Popen([sys.executable, FM, "check"], cwd=self.repo, env=env, stdout=out, stderr=out,
                                     stdin=subprocess.DEVNULL, start_new_session=True)
        try:
            folder = os.path.join(self.p.dir, "check-claims")
            deadline = time.time() + 60
            while time.time() < deadline and not (os.path.isdir(folder) and os.listdir(folder)):
                time.sleep(0.1)
            time.sleep(0.5)
            r = self.fm("check", check=False)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(f"pid {first.pid}", r.stderr)
            self.assertIn(log, r.stderr, "the first run's stdout file is its log")
        finally:  # tearDown runs before cleanups and removes the repo: free the first run here
            open(release, "a").close()
            try:
                first.wait(60)
            except subprocess.TimeoutExpired:
                first.kill()
                first.wait()


class ContributorCheck(unittest.TestCase):
    def test_dev_uses_the_affected_gate_in_both_modes_and_through_wrappers(self):
        for cmd in ("sampo dev", "fm dev --once", "sampo -p app quiet --tail 2 -- sampo dev",
                    "sampo quiet -- 'sampo dev --once'", 'sampo task evidence T-1 --run "sampo dev --once"'):
            why = []
            self.assertTrue(hooks._runs_wide_check(cmd, fmguard, why=why), cmd)
            self.assertIn("sampo dev runs sampo check --affected", why[0])
        for cmd in ("sampo dev -h", "fm dev --help", "sampo quiet -- echo 'sampo dev'", "echo 'sampo dev --once'"):
            self.assertFalse(hooks._runs_wide_check(cmd, fmguard), cmd)

    def test_dev_is_for_the_lead_not_a_second_lane_check(self):
        from unittest import mock
        pl = {"tool_name": "Bash", "tool_input": {"command": "sampo dev --once"}}
        with mock.patch.dict(os.environ, {"FOREMAN_DRIVE_TASK": ""}):
            self.assertIsNone(hooks._builder_check_deny(pl, fmguard))
            builder = dict(pl, agent_id="builder", agent_type="sampo:builder")
            decision = hooks._builder_check_deny(builder, fmguard)
            self.assertIsNotNone(decision)
            action, note = decision
            self.assertEqual(action, "deny")
            self.assertIn("sampo lane accept", note)
        with mock.patch.dict(os.environ, {"FOREMAN_DRIVE_TASK": "T-1"}), mock.patch.object(c, "lane_top", return_value="lane"):
            self.assertEqual(hooks._builder_check_deny(pl, fmguard)[0], "deny")


class ContractText(unittest.TestCase):
    def test_the_builder_contract_says_own_modules_only_and_leaves_the_accept_check_to_the_main_thread(self):
        from sampo import lanes as slanes
        agent = os.path.join(os.path.dirname(__file__), "..", "agents", "builder.md")
        with open(agent, encoding="utf-8") as f:
            text = f.read()
        for t in (text, slanes.contract("T-9", "abc", "/m")):
            self.assertIn("Never run `sampo check --affected` or the full `sampo check`", t)
            self.assertIn("sampo lane accept", t)
            self.assertIn("-k", t)
            self.assertNotIn("Run it after your last commit", t)
            self.assertNotIn("add `--hold`", t)


class BuilderPipedCheck(BuilderHook):  # T-10420: the builder rule is said before the pipe rule
    locals().update({n: None for n in dir(BuilderHook) if n.startswith("test_")})  # they run in BuilderHook, not again here

    def test_a_builders_piped_wide_check_is_told_the_builder_rule_first(self):
        self.with_runner()
        r = self.builder("sampo check --affected | tail -5")
        self.assertEqual(r.returncode, 2, (r.stdout, r.stderr))
        why = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
        self.assertIn("main thread", why, "the builder's wide-check rule")
        self.assertNotIn("drop the pipe", why)


if __name__ == "__main__":
    unittest.main()
