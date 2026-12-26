"""T-0125: the self-improvement loop. fm friction digests Foreman's own friction since the last pass; fm next calls for a
pass every N closed tasks; a marked pass starts the next digest after it, which then reports what became of its items."""
import json
import os
import unittest

from helpers import ForemanTestCase

first = lambda text: json.JSONDecoder().raw_decode(text)[0]  # --focus prints its own lines after the JSON


class Friction(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def close_one(self, n):
        tid = first(self.fm("task", "new", f"tidy {n}", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true", "--step", "a", "--focus",
                                 "--json").stdout)["id"]
        self.fm("task", "finish", tid, "--run", "true", "--audit", "self check")
        return tid

    def test_the_digest_names_each_kind_of_friction_and_a_pass_starts_the_next_after_it(self):
        self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "npm publish"}})  # a guard block
        tid = first(self.fm("task", "new", "Fix", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "a", "--focus",
                                 "--json").stdout)["id"]
        self.fm("task", "log", tid, "steer: make it faster")
        self.fm("capture", "Gates by path", "--source", "self")
        out = self.fm("friction").stdout
        for needle in ("publish", "steer: make it faster", "Gates by path"):
            self.assertIn(needle, out)
        self.assertIn("e.g. `npm publish`", out)  # T-0172: the command itself, so a false block can be grounded
        path = self.fm("friction", "--brief").stdout.strip().split()[-1]
        with open(path, encoding="utf-8") as f:
            brief = f.read()
        self.assertIn("publish", brief)  # self-contained: the digest is in it
        self.assertIn("at most 5", brief)
        self.fm("friction", "--mark")
        out = self.fm("friction").stdout
        self.assertNotIn("steer: make it faster", out)  # the next pass starts after this one
        self.assertIn("Gates by path", out)  # and reports what became of the last pass's self items (open)

    def test_classes_group_todays_refusals_with_a_count_and_whether_they_repeated(self):  # T-2992
        from sampo import core as c
        p = c.find_project(self.repo)
        for _ in range(2):
            self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "npm publish"}})
        for _ in range(3):
            c.log_event(p, "self_change_refused", task="T-1", data={"sha": "a", "rows": []})
        c.log_event(p, "enforce", task="T-1", data={"kind": "merge_refused", "reason": "guard: git push"})
        c.log_event(p, "first_brief_close_failed", task="T-2", data={"cmd": "x", "tail": "y"})
        c.log_event(p, "task_done", task="T-3")  # not a refusal
        got = {r["class"]: r for r in first(self.fm("friction", "--classes", "--json").stdout)["classes"]}
        self.assertEqual(got["self-change hold"]["count"], 3)
        self.assertTrue(got["self-change hold"]["repeated"])
        self.assertEqual(got["merge refused: guard: git push"]["count"], 1)
        self.assertFalse(got["merge refused: guard: git push"]["repeated"])
        self.assertIn("close failed", got)
        self.assertEqual(sum(1 for k in got if k.startswith("guard block")), 1)
        self.assertEqual(next(v for k, v in got.items() if k.startswith("guard block"))["count"], 2)
        self.assertIn("×3 (repeated)", self.fm("friction", "--classes").stdout)

    def test_failed_calls_say_why_and_a_background_wait_isnt_a_stop(self):
        # T-0301: five failed Reads of different scratch files read as one cause, and a wait isn't friction
        for i in range(3):
            self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": f"/tmp/scratch{i}.md"},
                                             "error": "File does not exist."})
        self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "a", "--focus")
        self.hook("SubagentStart", {"agent_id": "a1", "agent_type": "sampo:reviewer", "session_id": "sess-1"})
        self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "Waiting for the audit.",
                           "session_id": "sess-1"})
        out = self.fm("friction").stdout
        self.assertIn("3× Read: File does not exist.", out)
        self.assertNotIn("wait on background work", out)

    def test_failed_bash_calls_split_by_program_and_a_grep_no_match_isnt_friction(self):  # T-2733
        for cmd in ("cd /x && fm tsk new a", "fm tsk new b", "python3 -c 'raise SystemExit(1)'", "grep -q foo bar.txt"):
            self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": cmd}, "error": "Exit code 1"})
        out = self.fm("friction").stdout
        self.assertIn("2× Bash fm: Exit code 1", out)
        self.assertIn("1× Bash python3: Exit code 1", out)
        self.assertNotIn("grep -q foo", out)  # exit 1 is grep's 'no match', not a failure

    def test_a_wait_still_running_or_a_red_evidence_run_is_an_answer_not_friction(self):
        """T-4999: `task wait` exits 124 (still running) or 1 (it ended unfinished) and `task evidence --run` passes on
        its command's exit (cargo's 101 is a red test): answers the caller asked for, 190 of a day's failed tool calls"""
        answers = [("sampo task wait T-1 --timeout 60", "Exit code 124"), ("cd /x && fm task wait T-2", "Exit code 1"),
                   ("sampo task evidence T-1 --step 1 --run 'cargo test'", "Exit code 101\n✗ exit 101 · cargo test"),
                   ("sampo task evidence T-1 --step 1 --run 'python3 plugin/tests/run.py x'",
                    "Exit code 1\n✗ exit 1 · python3 plugin/tests/run.py x"),
                   ("grep -q foo bar.txt", "Exit code 1"),
                   ("sampo wait abc123 --timeout 60", "Exit code 124")]  # T-5593: a one-call wait still running
        failures = [("sampo task wait T-1", "Exit code 2"), ("sampo task waits T-1", "Exit code 124"),
                    ("grep -q foo bar.txt", "Exit code 124"), ("fm task evidence T-1 --step 1 --typed done", "Exit code 101"),
                    ("sampo wait T-1 --timeout 60", "Exit code 2")]  # T-5593: a usage error is no answer
        for cmd, err in answers + failures:
            self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": cmd}, "error": err})
        out = self.fm("friction").stdout
        self.assertIn("2× Bash sampo: Exit code 2", out)  # T-5593: `sampo task wait` and `sampo wait`, both usage errors
        self.assertNotRegex(out, r"Bash sampo: Exit code 1\b")  # an evidence run's red exit 1 is an answer (T-4978)
        self.assertIn("1× Bash sampo: Exit code 124", out)  # `task waits` is no wait
        self.assertIn("1× Bash grep: Exit code 124", out)  # grep's 124 is no 'no match' (exit 1 is)
        self.assertIn("1× Bash fm: Exit code 101", out)  # 101 is an answer only from --run
        self.assertNotIn("Bash sampo: Exit code 101", out)
        self.assertNotIn("Bash fm: Exit code 1 ", out)

    def test_a_runners_exit_1_is_its_answer_with_a_traceback_too_and_its_exit_2_a_failure(self):  # T-4978 review
        """the request: a red run's exit 1 is the answer, whatever it printed (an import error in the code under test is
        red too); exit 2, the runner's own usage error or interrupt, stays a failure"""
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "python3 plugin/tests/run.py x"},
                                         "error": "Exit code 1\nTraceback (most recent call last):\n  File \"run.py\""})
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "pytest -q"},
                                         "error": "Exit code 2\nERROR: usage: pytest [options]"})
        out = self.fm("friction").stdout
        self.assertNotIn("Bash python3", out)
        self.assertIn("1× Bash pytest: Exit code 2", out)

    def test_only_the_command_whose_exit_is_the_calls_is_read_as_a_runner(self):  # T-4978 review
        """a word pytest in an argument, a runner before `&&` or `;`, or a runner only passed as a path is no red run;
        a runner after `&&`, under a wrapper, piped into a filter, by its path or after a comment line still is"""
        from sampo import friction
        not_runs = ["pip install pytest", "which pytest", "command -v pytest", "command -V pytest",
                    'git commit -m "add pytest fixes"',
                    "python3 plugin/tests/run.py x && git push origin main", "pytest -q; false",
                    "python3 tool.py plugin/tests/run.py x", "python3 -c 'import pytest' tests/run.py",
                    "sampo task prove T-1 --step 1 --run 'pytest'", "echo pytest | grep -q x",
                    "cat <<'EOF'\npytest\nEOF"]
        runs = [".venv/bin/pytest -q", "/usr/bin/python3 plugin/tests/run.py x", "cd /x && python3 plugin/tests/run.py x",
                "python3 plugin/tests/run.py x 2>&1 | tail -20", "env -u X FOO=1 nice -n 5 timeout -s KILL 60 pytest",
                "python3 -X dev -m unittest test_a", "pytest-3 tests  # red first", "true\n# then the run\npytest -x", "pytest -x\n# red first",
                "poetry run python -m pytest", "cd /tmp && python3 plugin/tests/run.py \"cut inside a quote"]
        for cmd in not_runs:
            self.assertEqual(friction._answer_of(friction._cmd(cmd)), "", cmd)
        for cmd in runs:
            self.assertEqual(friction._answer_of(friction._cmd(cmd)), "red_run", cmd)
        self.assertEqual(friction._answer_of("plugin/bin/sampo task evidence T-1 --step 1 --run='pytest' && echo ok"), "")
        self.assertEqual(friction._answer_of("true && fm task wait T-2"), "sampo_wait")

    def test_a_refused_evidence_run_is_a_failure_and_a_bare_red_one_an_answer(self):  # T-4978 review
        """`task evidence --run` on an unknown task exits 1 having run nothing: a failure. A red run's exit 1 is an
        answer, with its result line, with only the bare exit (no output), or with the lane's own-plugin notice"""
        from sampo import friction
        cmd = "sampo task evidence T-9 --step 1 --run 'python3 plugin/tests/run.py x'"

        def answer(err):
            return friction._a_no(dict(friction.error_facts(err, cmd), tool="Bash", error=err.split("\n")[0], target=cmd))
        self.assertFalse(answer("Exit code 1\nsampo: no task T-9 in foreman (here: active T-1)\n  e.g.: sampo task evidence T-1"))
        self.assertFalse(answer("Exit code 1\nsampo: running the lane's own plugin at /lane\nsampo: error: unknown T-9"))
        self.assertTrue(answer("Exit code 1"))
        self.assertTrue(answer("Exit code 1\nsampo: running the lane's own plugin at /lane\n"
                               "T-9: evidence recorded (✗ exit 1 · python3 plugin/tests/run.py x)."))
        self.assertTrue(answer("Exit code 1\nsampo: warning: the step's last run was red too\n✗ exit 1"))

    def test_a_run_by_path_is_an_answer_and_task_prove_or_direct_cargo_are_not(self):  # T-4978 review
        """a sampo verb invoked by its path (plugin/bin/sampo) and `task evidence --run` are red answers; `task prove --run`
        and a direct cargo test's 101 are failures, as before: only the evidence run is the answer the request names"""
        red = "Exit code 1\n✗ exit 1 · python3 plugin/tests/run.py x"
        answers = [("plugin/bin/sampo task evidence T-1 --step 1 --run 'python3 plugin/tests/run.py x'", red),
                   ("./bin/fm task evidence T-1 --step 1 --run 'python3 plugin/tests/run.py x'", red)]
        failures = [("sampo task prove T-1 --step 1 --run 'python3 plugin/tests/run.py x'", red),
                    ("cargo test -q", "Exit code 101"), ("cd /x && cargo nextest run", "Exit code 101")]
        for cmd, err in answers + failures:
            self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": cmd}, "error": err})
        out = self.fm("friction").stdout
        self.assertNotIn("Bash fm", out)
        self.assertIn("1× Bash sampo: Exit code 1", out)
        self.assertIn("2× Bash cargo: Exit code 101", out)

    def test_a_red_run_is_recognised_past_a_line_break_a_wrapper_or_a_subshell(self):  # T-4978 review
        """the continuation line, timeout / uv / a subshell in front of the runner are answers; a script that is only
        passed the runner's path is no runner, so its exit 1 is a failure"""
        from sampo import friction

        def event(cmd, err="Exit code 1"):
            return dict(friction.error_facts(err, cmd), tool="Bash", error=err, target=cmd[:120])
        answers = ["sampo task evidence T-1 --step 1 \\\n --run 'python3 plugin/tests/run.py x'",
                   "timeout 600 python3 plugin/tests/run.py x", "uv run pytest -q", "(cd plugin && python3 tests/run.py)"]
        for cmd in answers:
            self.assertTrue(friction._a_no(event(cmd)), cmd)
        self.assertFalse(friction._a_no(event("python3 tool.py plugin/tests/run.py x")))

    def test_a_failed_call_keeps_no_argument_of_its_command_past_the_cut(self):  # T-4978 review: a credential
        """the hook cut the target to 120 characters, but the event kept the command whole (up to 300): a credential in
        an argument past the cut reached events.jsonl in plain text"""
        from sampo import core as c
        cmd = "cd /" + "very/" * 30 + "repo && curl -u alice:s3cretpw https://example.test/"
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": cmd}, "error": "Exit code 22"})
        with open(os.path.join(c.state_dir(), "events.jsonl")) as f:
            text = f.read()
        self.assertNotIn("s3cretpw", text)
        self.assertIn("curl", text)  # the program still names the failed call

    def test_a_red_test_run_is_an_answer_not_a_failed_call(self):  # T-4978: 121 of them booked as lost retries
        from sampo import friction
        runs = ("python3 plugin/tests/run.py test_bus", "cd /x && python3 -m pytest -q tests", "pytest tests/test_a.py",
                "python3 -m unittest test_a")
        for cmd in runs:
            self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": cmd}, "error": "Exit code 1",
                                             "duration_ms": 5000})  # T-4978 review: an answer's run time costs nothing
        red_unittest = ("Exit code 1\n======================================================================\n"
                        "FAIL: test_x (test_a.T.test_x)\n----------------------------------------------------------------------\n"
                        "Traceback (most recent call last):\n  File \"test_a.py\", line 3, in test_x\nAssertionError: 1 != 2\n\n"
                        "FAILED (failures=1)")  # a red unittest run prints a traceback per FAIL block: still an answer
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "python3 -m unittest test_a"},
                                         "error": red_unittest, "duration_ms": 5000})
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "sampo task evidence T-1 --step 1 --run 'python3 plugin/tests/run.py x'"},
                                         "error": "Exit code 1\n✗ exit 1 · python3 plugin/tests/run.py x", "duration_ms": 5000})  # a red evidence run is an answer
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "python3 plugin/tests/run.py x"},
                                         "error": "Exit code 2", "duration_ms": 2000})  # a crash of the runner itself still counts
        out = self.fm("friction").stdout
        self.assertNotIn("Bash pytest", out)
        self.assertNotIn("Bash python3: Exit code 1", out)
        self.assertNotIn("Bash sampo", out)
        self.assertIn("1× Bash python3: Exit code 2", out)
        # only the crash costs: its retry and its 2 s run; the 5 s runs of the answers cost nothing
        self.assertEqual(friction.minutes()["failed tool calls"], round((2 + friction.RETRY_S) / 60, 1), "only the crash costs")

    def test_a_red_pytest_run_with_a_traceback_under_its_own_headers_is_an_answer(self):  # T-4978 review
        """pytest prints tracebacks under '_____ test_x _____' and 'Captured log call' headers, not FAIL:/ERROR: blocks; its
        summary line closes the red run, so the traceback is no crash"""
        red_pytest = ("Exit code 1\n_____________________ test_x _____________________\n"
                      "Captured log call ---------------------------\nTraceback (most recent call last):\n"
                      "  File \"test_a.py\", line 3, in test_x\nValueError: boom\n"
                      "=========================== short test summary info ===========================\n"
                      "FAILED test_a.py::test_x - ValueError: boom\n1 failed in 0.05s")
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "pytest -q test_a.py"},
                                         "error": red_pytest, "duration_ms": 5000})
        out = self.fm("friction").stdout
        self.assertNotIn("Bash pytest", out)

    def test_a_red_run_is_an_answer_past_a_long_cd_a_quoted_dir_or_an_env_prefix(self):  # T-4978 review
        """the hook keeps a failed call's command cut to 120 characters: a long cd prefix pushed the runner past the cut,
        so the command the run ran is kept whole; a quoted DIR with spaces and a VAR=value prefix are stripped too"""
        cmds = ["cd /" + "very/" * 30 + "repo && python3 plugin/tests/run.py x",
                'cd "/tmp/My Repo" && python3 plugin/tests/run.py x',
                "FM_X=1 sampo task evidence T-1 --step 1 --run 'python3 plugin/tests/run.py x'"]
        for cmd in cmds:
            self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": cmd},
                                             "error": "Exit code 1\n✗ exit 1 · python3 plugin/tests/run.py x"})
        out = self.fm("friction").stdout
        self.assertNotIn("Bash python3", out)
        self.assertNotIn("Bash sampo", out)
        self.assertNotIn("Bash cd", out)

    def test_an_event_from_before_the_facts_were_kept_is_read_from_its_target(self):  # T-4978 review
        from sampo import friction
        event = {"tool": "Bash", "target": "python3 plugin/tests/run.py x", "error": "Exit code 1"}
        self.assertTrue(friction._a_no(event), "no answer key: the target names the runner")
        self.assertFalse(friction._a_no(dict(event, target="pip install pytest")))

    def test_digest_labels_downstream_project_friction(self):
        # T-0435: _ledgers read every project's ledger but dropped which one a line came from: JARVIS's steers and
        # corrections reached Foreman's pass unlabelled, and how much friction each project had wasn't visible
        from helpers import git_repo
        other, quiet = git_repo(self.tmp, "jarvis"), git_repo(self.tmp, "private")
        for root in (other, quiet):
            self.fm("init", cwd=root)
            tid = first(self.fm("task", "new", "Work", "--type", "FIX", "--tier", "S", "--step", "a", "--json", cwd=root).stdout)["id"]
            self.fm("task", "log", tid, "steer: the panels must load before anything else", cwd=root)
        self.fm("sensitive", "on", cwd=quiet)
        out = self.fm("friction").stdout
        self.assertIn("[jarvis-", out)  # the steer, labelled with its project
        self.assertIn("the panels must load before anything else", out)
        self.assertIn("other projects", out)
        self.assertNotIn("private-", out, "a sensitive project's ledger stays out")

    def test_friction_hook_errors(self):
        # T-0437: hooks never fail a tool call; the errors they swallow went only to hooks.log, where a pass never looked
        import time
        from sampo import core as c
        log = os.path.join(c.state_dir(), "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(log, "w") as f:
            for event in ("PreToolUse", "PreToolUse", "Stop"):
                f.write(f"{now} {event} Traceback (most recent call last):\n  File \"/a/fmcore.py\", line 9, in x\n"
                        f"  File \"/a/plugin/lib/fmhooks.py\", line 1474, in run\nNameError: boom\n")
            f.write(f"{now} Stop paused for 10 min after 3 failures in a row\n")  # the breaker's note isn't an error
            # T-4932: the stage clock's timing lines are not errors: 604 a day were counted as swallowed tracebacks
            f.write(f"{now} PreToolUse slow hook (ms): start 10 imports 12 snapshot 1 note.cards 1400 after 9 total "
                    f"1432; load per cpu 0.9\n")
            f.write(f"{now} PreToolUse hook still running at 1000 ms, last mark snapshot (ms so far): start 10 "
                    f"imports 12; load per cpu 0.9; at re/_parser.py:_parse:600 < sampo/hooks.py:_card_note:3070\n")
            f.write(f"{now} Stop slow hook (ms): start 10 imports 12 gates 900 after 1 total 923; load per cpu 0.2\n")
            f.write(f"{now} PreToolUse slow hook (ms): start 10 imports 12 note.cards 2100 after 9 total 2131; "
                    f"load per cpu 1.1\n")
        out = self.fm("friction").stdout
        self.assertIn("3 in the last 24 h, most in PreToolUse (2)", out)
        self.assertIn("NameError: boom (fmhooks.py:1474, state/logs/hooks.log)", out)  # T-2107: the innermost frame
        self.assertIn("3 calls over 1000 ms in the last 24 h (PreToolUse 2, Stop 1); the stage most took longest in: "
                      "note.cards (2 of 3); where the watchdog found most: sampo/hooks.py:_card_note (1 of 1)", out)
        from sampo import doctor
        self.assertEqual(len(doctor.recent_hook_errors()), 3, "timing lines are not hook errors")
        self.assertEqual(len(doctor.recent_hook_timings()), 4)
        self.assertIn("3 slow calls and 1 watchdog note in the last 24 h", out)  # T-4978: counted on the latency line

    def test_slow_gate_ignores_reused_passes(self):
        # T-0424: a reused pass records 0.0 s; counting it dragged the median to 0 ("12s vs usual 0s")
        from sampo import core as c
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "ledger.jsonl"), "a") as f:
            for gate, times in (("fm replay", [10, 0.0, 0.0, 0.0, 11, 12]), ("pytest", [10, 0.0, 0.0, 0.0, 10, 30])):
                for s in times:
                    f.write(json.dumps({"ts": c.now(), "event": "check_run",
                                        "data": {"results": [{"cmd": gate, "exit": 0, "s": s}]}}) + "\n")
        out = self.fm("friction").stdout
        self.assertNotIn("fm replay", out)  # 12 s against its real runs' 11 s isn't slow
        self.assertIn("pytest: 30s vs usual 10s", out)

    def _runs(self, rows):
        from sampo import core as c
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "ledger.jsonl"), "a") as f:
            for results, load in rows:  # T-2763
                data = {"results": [{"cmd": g, "exit": 0, "s": s} for g, s in results], **({"load": load} if load is not None else {})}
                f.write(json.dumps({"ts": c.now(), "event": "check_run", "data": data}) + "\n")

    def test_gates_slow_together_or_under_load_are_one_machine_line(self):
        usual = [(("doctor", 10), ("roundtrip", 10), ("bench", 10), ("lone", 10))] * 3
        self._runs([(r, 0.2) for r in usual] + [((("doctor", 40), ("roundtrip", 50), ("bench", 60), ("lone", 10)), 2.5)])
        out = self.fm("friction").stdout
        self.assertNotIn("slow under load", out)  # T-4403: the machine's slowness is noise, counted in the left-out line
        self.assertIn("3 gates slowed by the machine", out)
        self.assertNotIn("doctor: 40s", out)

    def test_a_lone_slow_gate_on_a_quiet_machine_stays_a_slow_gate_line(self):
        usual = [(("doctor", 10), ("lone", 10))] * 3
        self._runs([(r, 0.2) for r in usual] + [((("doctor", 40), ("lone", 10)), 0.2)])
        out = self.fm("friction").stdout
        self.assertIn("doctor: 40s vs usual 10s", out)
        self.assertNotIn("slow together", out)

    def test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary(self):
        nxt = lambda: self.fm("next").stdout
        self.close_one(1)
        self.close_one(2)
        self.assertNotIn("self-improvement pass", nxt(), "off unless the project asks for it")
        self.fm("friction", "--every", "2")
        self.assertIn("self-improvement pass", nxt())
        first(self.fm("task", "new", "Busy", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "a", "--focus",
                           "--json").stdout)
        self.assertNotIn("self-improvement pass", nxt(), "never in the middle of a task")

    def test_a_pass_waits_two_hours_after_the_last_so_it_has_friction_to_read(self):
        # T-0154: pass 2 came due 13 minutes after pass 1 with one new friction line
        from sampo import core as c
        nxt = lambda: self.fm("next").stdout
        self.fm("friction", "--every", "1")
        self.fm("friction", "--mark")
        self.close_one(1)
        self.assertNotIn("self-improvement pass", nxt())
        p = c.find_project(self.repo)
        meta = c.read_meta(p)
        meta["rsi_at"] = c.iso(c.time.time() - 3 * 3600)
        c.write_meta(p, meta)
        self.assertIn("self-improvement pass", nxt())

    def test_a_pass_whose_brief_is_out_is_not_due_again(self):
        # T-0858: the Stop hook kept saying "pass due" while the pass's recon was running
        nxt = lambda: self.fm("next").stdout
        self.fm("friction", "--every", "1")
        self.close_one(1)
        self.assertIn("self-improvement pass", nxt())
        self.fm("friction", "--brief")
        self.assertNotIn("self-improvement pass", nxt(), "in progress: its brief was just written")
        self.fm("friction", "--mark")
        self.assertNotIn("self-improvement pass", nxt())

    def test_verb_typo_logs_only_the_nearest_command_without_voting_it_missing(self):
        from sampo import core as c
        cases = [("statepass42",), ("task", "evidense", "T-1"), ("statepass42", "--bogus"), ("bogus",)]
        for argv in cases:
            self.assertEqual(self.fm(*argv, check=False).returncode, 2)
        with open(os.path.join(self.home, "state", "events.jsonl"), encoding="utf-8") as f:
            events = [json.loads(line) for line in f]
        turns = c.ledger_events(c.find_project(self.repo), ("turn_waste",))
        for typo in ("statepass42", "evidense", "bogus"):
            with self.subTest(log="events", typo=typo):
                self.assertNotIn(typo, json.dumps(events))
            with self.subTest(log="ledger", typo=typo):
                self.assertNotIn(typo, json.dumps(turns))
        self.assertEqual([(e["cmd"], e["word"]) for e in events if e["kind"] == "verb_typo"],
                         [("", "state"), ("task", "evidence"), ("", "state"), ("", "bus")])
        self.assertEqual([r["data"]["what"] for r in turns if r["data"]["cause"] == "usage_error"],
                         ["state", "task", "state", "bus"])
        self.assertIn("evidence", turns[1]["data"]["gap"])
        self.assertFalse(any(e["kind"] == "unknown_word" for e in events))

    def test_unknown_fm_words_rank_by_the_sessions_that_reached_for_them(self):  # T-2382
        env = lambda s: {"CLAUDE_CODE_SESSION_ID": s}  # noqa: E731
        for s in ("s1", "s1", "s2"):
            self.assertEqual(self.fm("next", "--last", env=env(s), check=False).returncode, 2)
            self.assertEqual(self.fm("task", "evidense", "T-1", env=env(s), check=False).returncode, 2)
        self.fm("xyzzywxyz", env=env("s3"), check=False)  # no nearby verb ("bogus" now matches "bus")
        self.fm("T-0007", env=env("s3"), check=False)  # a task id typed as a verb: a typo, not a vote
        out = self.fm("friction").stdout
        self.assertIn("2 sessions: fm next --last", out)
        self.assertIn("2 sessions: fm task evidence (nearest command)", out)
        self.assertNotIn("evidense", out)
        self.assertIn("1 session: fm xyzzywxyz", out)
        self.assertNotIn("T-0007", out.split("unknown fm verbs")[1])
        self.assertLess(out.index("fm next --last"), out.index("fm xyzzywxyz"))

    def test_help_calls_rank_the_verbs_a_session_looked_up(self):  # T-4151: a usage example spares these calls
        env = lambda s: {"CLAUDE_CODE_SESSION_ID": s}  # noqa: E731
        for s in ("s1", "s1", "s2"):
            self.fm("task", "ac", "--help", env=env(s))
        self.fm("capture", "-h", env=env("s3"))
        out = self.fm("friction").stdout
        self.assertIn("--help calls", out)
        self.assertIn("3× sampo task ac", out)  # one line per call, whichever session made it
        self.assertIn("1× sampo capture", out)
        self.assertLess(out.index("3× sampo task ac"), out.index("1× sampo capture"))

    def test_a_bare_keep_going_prompt_is_a_stall(self):
        # T-0887: "continue" after Claude stopped says it stopped too early; what the Stop hook did just before says why
        from sampo import core as c
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            f.write(json.dumps({"ts": c.now(), "kind": "drive_drained", "session_id": "sess-1"}) + "\n")
        for prompt in ("continue", "Keep going!", "go on please", "continue the refactor but skip the tests"):
            self.hook("UserPromptSubmit", {"prompt": prompt})
        out = self.fm("friction").stdout
        self.assertIn("3 keep-going prompt(s)", out)
        self.assertIn("after drive_drained", out)

    def test_note_estimates_include_addons_and_fall_back_for_old_events(self):
        from sampo import core as c
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for extra in ({"tokens": 34, "addon": 20}, {}, {"tokens": "bad"}):
                f.write(json.dumps({"ts": c.now(), "kind": "inject", "event": "PreToolUse", "key": "note",
                                    "chars": 120, **extra}) + "\n")
        self.assertIn("note — 3×, 340 chars, ~94 input tokens including add-ons", self.fm("friction").stdout)

    def test_distinct_notes_of_one_kind_are_not_repeats(self):
        # T-0860: eight tripwire notes, each a different task's lesson on a different file, read as one note "8x"
        from sampo import core as c
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for i in range(8):
                f.write(json.dumps({"ts": c.now(), "kind": "inject", "event": "PreToolUse",
                                    "key": "done also changed this file", "h": f"h{i}", "chars": 120}) + "\n")
            for _ in range(3):
                f.write(json.dumps({"ts": c.now(), "kind": "inject", "event": "PreToolUse", "key": "same note",
                                    "h": "same", "chars": 80}) + "\n")
        out = self.fm("friction").stdout
        repeated = out.split("notes repeated 3+ times", 1)[1].split("\n\n", 1)[0]
        self.assertIn("same note", repeated)
        self.assertNotIn("done also changed this file", repeated)

    def test_a_note_averaging_over_1500_chars_is_named_even_every_turn(self):
        # T-2109: the repeat line skips SessionStart/UserPromptSubmit, so the biggest per-turn note was never flagged
        from sampo import core as c
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for key, chars in (("session map", 1900), ("prompt hint", 300)):
                for i in range(4):
                    f.write(json.dumps({"ts": c.now(), "kind": "inject", "event": "SessionStart", "key": key,
                                        "h": f"h{i}", "chars": chars}) + "\n")
        out = self.fm("friction").stdout
        big = out.split("notes averaging over 1,500 characters", 1)[1].split("\n\n", 1)[0]
        self.assertIn("SessionStart: session map — 1,900 chars avg × 4", big)
        self.assertNotIn("prompt hint", big)

    def test_a_deliberate_add_on_is_left_out_of_the_note_budget(self):  # T-2589: the compact recap, the repo note
        from sampo import core as c
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for i in range(3):
                f.write(json.dumps({"ts": c.now(), "kind": "inject", "event": "SessionStart", "key": "project state",
                                    "h": f"h{i}", "chars": 9000, "addon": 8000}) + "\n")
        out = self.fm("friction").stdout
        self.assertNotIn("project state — 9,000", out)
        self.assertNotIn("notes averaging over 1,500 characters per injection (trim them: T-2109)\n- SessionStart: project", out)

    def test_guard_example_drops_heredoc_bodies_and_adds_the_rules_hint(self):
        # T-2280: the first 160 chars cut a heredoc before the line the guard judged
        from sampo import core as c
        from sampo import hooks
        claude = os.path.join(self.tmp, "claude")
        os.makedirs(os.path.join(claude, "projects", "x"))
        body = "\n".join(f"print({i})  # padding padding padding" for i in range(12))
        cmd = f"cat > /tmp/t.py <<'EOF'\n{body}\nEOF\npython3 $D/run.py"
        with open(os.path.join(claude, "projects", "x", "s2.jsonl"), "w") as f:
            f.write(json.dumps({"type": "assistant", "cwd": self.repo, "sessionId": "s2", "message": {"content": [
                {"type": "tool_use", "name": "Bash", "input": {"command": cmd}}]}}) + "\n")
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            f.write(json.dumps({"ts": c.iso(c.time.time() - 60), "kind": "guard_block", "session_id": "s2",
                                "category": "state-direct", "tool": "Bash", "rule": "x",
                                "target": "$D/run.py (not known before it runs)",
                                "cmd": hooks._window(c.redact(cmd.replace("\n", " ")), "$D/run.py")}) + "\n")  # as the hook logs it
            edit = "fm edit <<'EOF'\nSENTINEL-BODY\nEOF"
            f.write(json.dumps({"ts": c.iso(c.time.time() - 30), "kind": "guard_block", "session_id": "s2",
                                "category": "core", "tool": "Bash", "target": "edit-target",
                                "cmd": edit.replace("\n", " ")}) + "\n")
        with open(os.path.join(claude, "projects", "x", "s2.jsonl"), "a") as f:
            f.write(json.dumps({"type": "assistant", "cwd": self.repo, "sessionId": "s2", "message": {"content": [
                {"type": "tool_use", "name": "Bash", "input": {"command": edit}}]}}) + "\n")
        out = self.fm("friction", env={"CLAUDE_CONFIG_DIR": claude}).stdout
        self.assertIn("python3 $D/run.py", out)  # T-2296 review: found though the target sits past char 160
        self.assertNotIn("print(3)", out)
        self.assertNotIn("name it literally", out)  # today's guard allows it: no hint for a block already fixed
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:  # no transcript: unrechecked, the hint stays
            f.write(json.dumps({"ts": c.iso(c.time.time() - 20), "kind": "guard_block", "session_id": "s3",
                                "category": "state-direct", "tool": "Bash", "target": "$Z/q (not known before it runs)",
                                "cmd": "python3 $Z/q"}) + "\n")
        out = self.fm("friction", env={"CLAUDE_CONFIG_DIR": claude}).stdout
        self.assertIn("name it literally", out)  # the rule's hint
        self.assertIn("SENTINEL-BODY", out)  # a fm edit body is the judged target: kept

    def test_give_up_lines_say_why_each_task_blocked(self):
        # T-2295: the line named task ids only
        from sampo import core as c
        p = c.find_project(self.repo)
        for tid, why in (("T-0006", "can't reproduce"), ("T-0007", "needs the prod key")):
            c.log_event(p, "focus", task=tid)
            c.log_event(p, "task_block", task=tid, data={"reason": why})
        out = self.fm("friction").stdout
        self.assertIn("T-0006 (can't reproduce)", out)
        self.assertIn("T-0007 (needs the prod key)", out)

    def test_the_digest_rechecks_guard_blocks_and_shows_the_trend(self):
        # T-0187: 'done since: T-0178' said nothing of whether the fix removed its friction. Each guard block is re-run
        # through today's guard (its full command from the session's transcript); a mark keeps the window's counts
        from sampo import core as c
        claude = os.path.join(self.tmp, "claude")
        os.makedirs(os.path.join(claude, "projects", "x"))
        cmds = {"ls -la\npwd": "state-direct", "npm publish": "publish"}  # a block a later fix cleared; a real one
        with open(os.path.join(claude, "projects", "x", "s1.jsonl"), "w") as f:
            for cmd in cmds:
                f.write(json.dumps({"type": "assistant", "cwd": self.repo, "sessionId": "s1", "message": {"content": [
                    {"type": "tool_use", "name": "Bash", "input": {"command": cmd}}]}}) + "\n")
        at = lambda s: c.iso(c.time.time() + s)
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for cmd, cat in cmds.items():
                f.write(json.dumps({"ts": at(-60), "kind": "guard_block", "session_id": "s1", "category": cat,
                                    "tool": "Bash", "target": cmd, "cmd": cmd.replace("\n", " ")}) + "\n")  # as logged
            for i in range(10):
                f.write(json.dumps({"ts": at(-60), "kind": "tool", "tool": "Bash", "target": "x"}) + "\n")
        env = {"CLAUDE_CONFIG_DIR": claude}
        out = self.fm("friction", env=env).stdout
        self.assertIn("e.g. `ls -la pwd` — today's guard allows it", out)
        self.assertRegex(out, r"publish: npm publish .*still blocks")
        self.fm("friction", "--mark", env=env)
        with open(os.path.join(c.state_dir(), "events.jsonl"), "a") as f:
            for i in range(10):
                f.write(json.dumps({"ts": at(5), "kind": "tool", "tool": "Bash", "target": "x"}) + "\n")
        out = self.fm("friction", env=env).stdout
        self.assertIn("guard blocks 20 → 0", out)  # per 100 tool calls, the last pass's window against this one

    def test_an_edit_body_stays_in_the_example_under_either_spelling(self):  # T-2845
        from sampo import friction
        for word in ("fm", "sampo"):
            shown = friction._example({"cmd": f"{word} edit f.py <<'EOF'\nkept body\nEOF"}, {})[0]
            self.assertIn("kept body", shown, word)
        self.assertNotIn("dropped body", friction._example({"cmd": "cat f <<'EOF'\ndropped body\nEOF"}, {})[0])

    def test_friction_digest_noise_leaves_out_retried_lane_scratch_and_load_lines_and_counts_them(self):  # T-4403
        # a mistyped Read that the next call fixed, a Grep on a scratchpad, a hook error from a lane worktree mid-edit,
        # and a gate slow under load: none is the pass's friction; the digest says how many were left out
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": "/x/mispelt.md"},
                                         "session_id": "s1", "error": "File does not exist."})
        self.hook("PostToolUse", {"tool_name": "Read", "tool_input": {"file_path": "/x/misspelt.md"}, "session_id": "s1"})
        self.hook("PostToolUseFailure", {"tool_name": "Grep", "tool_input": {"pattern": "needle",
                                         "path": "/tmp/claude-1000/-x/s9/scratchpad"}, "session_id": "s2",
                                         "error": "No such file or directory"})
        import time
        from sampo import core as c
        log = os.path.join(c.state_dir(), "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(log, "w") as f:
            f.write(f"{now} PreToolUse Traceback (most recent call last):\n"
                    f"  File \"/home/alice/.claude/foreman.lanes/T-9/plugin/lib/fmhooks.py\", line 9, in run\n"
                    f"SyntaxError: '(' was never closed\n")
        self._runs([((("doctor", 10), ("lone", 10)), 0.2)] * 3 + [((("doctor", 40), ("lone", 10)), 2.5)])
        out = self.fm("friction").stdout
        self.assertNotIn("1× Read:", out)  # one retry fixed it
        self.assertNotIn("1× Grep:", out)  # a scratchpad is not the pass's friction
        self.assertNotIn("swallowed", out)  # a lane worktree mid-edit
        self.assertNotIn("under load", out)  # the machine, not the code
        self.assertNotIn("doctor: 40s", out)  # ...which is no slow-gate line either
        self.assertIn("left out as noise (not counted above):", out)
        self.assertIn("1 a retry fixed it · 1 a scratchpad path · 1 a lane worktree mid-edit · "
                      "1 gates slowed by the machine", out)


class FrictionRetryRule(ForemanTestCase):  # T-4403: a retry fixes only a failed call of the same tool and program
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_failed_command_followed_by_a_different_passing_command_is_still_friction(self):
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "npm test"},
                                         "session_id": "s3", "error": "Exit code 1"})
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "git status"}, "session_id": "s3"})
        out = self.fm("friction").stdout
        self.assertIn("Bash npm", out, "git status passing is no retry of npm test")  # T-4978: a red pytest run is an answer
        self.assertNotIn("a retry fixed it", out)

    def test_a_subagents_passing_read_does_not_hide_the_main_threads_failed_read(self):  # T-4403: pairing is per agent
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": "/x/main-missing.md"},
                                         "session_id": "s6", "error": "File does not exist."})
        self.hook("PostToolUse", {"tool_name": "Read", "tool_input": {"file_path": "/x/sub-ok.md"},
                                  "session_id": "s6", "agent_type": "sampo:scout"})
        out = self.fm("friction").stdout
        self.assertIn("1× Read:", out, "a subagent's pass is no retry of the main thread's failed read")

    def test_a_failed_call_under_another_projects_lane_is_left_out_as_mid_edit(self):  # T-4403: any repo's lanes
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": "/home/u/myapp.lanes/T-9/src/app.py"},
                                         "session_id": "s7", "error": "File does not exist."})
        out = self.fm("friction").stdout
        self.assertNotIn("1× Read:", out, "a lane's own worktree mid-edit is the lane's to fix")
        self.assertIn("1 a lane worktree mid-edit", out)

    def test_a_failed_read_followed_by_a_passing_grep_is_still_friction(self):  # T-4403: same tool, or no retry
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": "/x/gone.md"},
                                         "session_id": "s10", "error": "File does not exist."})
        self.hook("PostToolUse", {"tool_name": "Grep", "tool_input": {"pattern": "needle"}, "session_id": "s10"})
        out = self.fm("friction").stdout
        self.assertIn("1× Read:", out, "a grep passing is no retry of a read")

    def test_a_refused_sampo_retry_is_no_pass_and_the_failure_stays_friction(self):  # T-4403: a refusal exits 0 but is no fix
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "sampo task evidence T-1 --run x"},
                                         "session_id": "s19", "error": "exit status 1"})
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "sampo task evidence T-1 --run x"},
                                  "session_id": "s19", "tool_response": {"stdout": "fm: refused: T-1 has no evidence\n"}})
        out = self.fm("friction").stdout
        self.assertIn("1× Bash", out, "a refused retry is no pass: the first failure is still friction")

    def test_parallel_subagents_of_one_type_do_not_fix_each_other(self):  # T-4403: agent_id tells them apart
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": "/x/one-missing.md"},
                                         "session_id": "s11", "agent_type": "sampo:scout", "agent_id": "a1",
                                         "error": "File does not exist."})
        self.hook("PostToolUse", {"tool_name": "Read", "tool_input": {"file_path": "/x/two-ok.md"},
                                  "session_id": "s11", "agent_type": "sampo:scout", "agent_id": "a2"})
        out = self.fm("friction").stdout
        self.assertIn("1× Read:", out, "the other subagent's read is no retry of this one's failed read")

    def test_a_claude_code_worktree_lane_is_left_out_as_mid_edit(self):  # T-4403: both lane homes core.py names
        self.hook("PostToolUseFailure", {"tool_name": "Edit", "tool_input": {"file_path": "/home/u/app/.claude/worktrees/T-9/a.py"},
                                         "session_id": "s12", "error": "File does not exist."})
        out = self.fm("friction").stdout
        self.assertNotIn("1× Edit:", out)
        self.assertIn("1 a lane worktree mid-edit", out)

    def test_a_failed_search_whose_pattern_names_a_lane_is_still_friction(self):  # T-4403: a pattern is no path
        self.hook("PostToolUseFailure", {"tool_name": "Grep", "tool_input": {"pattern": "foreman.lanes/T-9", "path": "/x"},
                                         "session_id": "s13", "error": "No such file or directory"})
        out = self.fm("friction").stdout
        self.assertIn("1× Grep:", out, "a search for the text of a lane path is no lane's mid-edit")

    def test_the_callers_own_scratchpad_failure_is_friction_another_sessions_is_noise(self):  # T-4403
        path = "/tmp/claude-1000/-x/s14/scratchpad"
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": path + "/a.md"},
                                         "session_id": "s14", "error": "File does not exist."})
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": path + "/b.md"},
                                         "session_id": "s15", "error": "File does not exist."})
        out = self.fm("friction").stdout
        self.assertIn("1× Read:", out, "the session's own scratchpad is still friction")
        self.assertIn("1 a scratchpad path", out, "another session's scratchpad is left out")

    def test_a_failed_search_of_the_callers_own_scratchpad_is_friction_its_pattern_hides_no_path(self):  # T-4403
        path = "/tmp/claude-1000/-x/s16/scratchpad"  # the search's target is its pattern: the hook reads the path itself
        self.hook("PostToolUseFailure", {"tool_name": "Grep", "tool_input": {"pattern": "needle", "path": path},
                                         "session_id": "s16", "error": "No such file or directory"})
        out = self.fm("friction").stdout
        self.assertIn("1× Grep:", out, "a search of the session's own scratchpad is still friction")
        self.assertNotIn("a scratchpad path", out)

    def test_a_failed_bash_command_naming_a_lane_path_is_still_friction(self):  # T-4403: mid-edit is a file call
        self.hook("PostToolUseFailure", {"tool_name": "Bash", "tool_input": {"command": "git -C /home/u/app.lanes/T-9 merge main"},
                                         "session_id": "s17", "error": "exit status 1"})
        out = self.fm("friction").stdout
        self.assertIn("Bash git", out, "a land's git command failing in a lane is no lane's mid-edit")
        self.assertNotIn("a lane worktree mid-edit", out)

    def test_a_projects_own_scratchpad_folder_is_friction_not_a_scratchpad_path(self):  # T-4403: the Claude Code shape only
        self.hook("PostToolUseFailure", {"tool_name": "Read", "tool_input": {"file_path": "/home/u/app/scratchpad/config.md"},
                                         "session_id": "s18", "error": "File does not exist."})
        out = self.fm("friction").stdout
        self.assertIn("1× Read:", out, "a project's own folder named scratchpad is no session's scratch")
        self.assertNotIn("a scratchpad path", out)


class HookSyntaxHealed(ForemanTestCase):  # T-4260: a swallowed SyntaxError says whether its file healed since
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_a_swallowed_syntax_error_names_its_file_and_the_digest_says_whether_it_healed(self):
        import time
        from sampo import core as c
        good, bad = os.path.join(self.tmp, "fmgood.py"), os.path.join(self.tmp, "fmbad.py")
        gone = os.path.join(self.tmp, "fmgone.py")
        with open(good, "w", encoding="utf-8") as f:
            f.write("x = 1\n")
        with open(bad, "w", encoding="utf-8") as f:
            f.write("def broken(:\n")
        log = os.path.join(c.state_dir(), "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(log, "w", encoding="utf-8") as f:
            for path, line in ((good, 1), (bad, 1), (gone, 1), (good, 3)):  # good twice: one line per file
                f.write(f"{now} PreToolUse Traceback (most recent call last):\n  File \"{path}\", line {line}\n"
                        f"SyntaxError: invalid syntax\n")
        out = self.fm("friction").stdout
        self.assertEqual(out.count("syntax errors re-checked: fmgood.py"), 1, "one verdict per file, not per line")
        self.assertIn("syntax errors re-checked: fmgood.py:3 healed", out)
        self.assertIn("syntax errors re-checked: fmbad.py:1 still broken", out)
        self.assertIn("syntax errors re-checked: fmgone.py:1 file gone", out)


class FrictionReviewFixes(ForemanTestCase):  # T-7010: review findings on T-6716's syntax recheck and repeat notes
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        self.p = c.find_project(self.repo)

    def _hooks_log(self, lines):
        import time
        from sampo import core as c
        log = os.path.join(c.state_dir(), "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(log, "w", encoding="utf-8") as f:
            for text in lines:
                f.write(f"{now} PreToolUse {text}\n")

    def _swallowed_import(self, path):  # the hook's own line for a library that failed to import (hook: log_error)
        try:
            compile("def broken(:\n", path, "exec")
        except SyntaxError as e:
            exc = e
        return (f"the working copy of Sampo's library failed to import ({exc!r}); using the committed library "
                "(fix plugin/lib)")

    def test_a_swallowed_syntax_error_logged_only_as_a_repr_still_gets_its_recheck_line(self):  # finding 1
        bad = os.path.join(self.tmp, "fmrepr.py")
        with open(bad, "w", encoding="utf-8") as f:
            f.write("def broken(:\n")
        self._hooks_log([self._swallowed_import(bad)])
        out = self.fm("friction").stdout
        self.assertIn("syntax errors re-checked: fmrepr.py:1 still broken", out)

    def test_a_repr_of_a_path_with_an_apostrophe_still_names_the_file(self):  # finding 1 review: repr uses "…" there
        bad = os.path.join(self.tmp, "fm'apos.py")
        with open(bad, "w", encoding="utf-8") as f:
            f.write("def broken(:\n")
        self._hooks_log([self._swallowed_import(bad)])
        out = self.fm("friction").stdout
        self.assertIn("syntax errors re-checked: fm'apos.py:1 still broken", out)

    def test_repr_path_escapes_are_decoded_before_the_file_is_checked(self):
        from sampo import friction
        name = """fm'quoted"file.py"""
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write("x = 1\n")
        self.assertEqual(friction._syntax_rechecks([[self._swallowed_import(path)]]),
                         [f"syntax errors re-checked: {name}:1 healed"])

    def test_repr_uses_the_location_tuple_even_when_the_message_contains_a_tuple(self):
        from sampo import friction
        err = SyntaxError("found ('other.py', 99, 1)", (os.path.join(self.tmp, "real.py"), 5, 1, "?"))
        self.assertEqual(friction._syntax_rechecks([[repr(err)]]),
                         ["syntax errors re-checked: real.py:5 file gone"])

    def test_a_repr_only_syntax_error_whose_file_is_gone_says_so(self):  # finding 1, the failure case
        gone = os.path.join(self.tmp, "fmreprgone.py")
        self._hooks_log([self._swallowed_import(gone)])
        out = self.fm("friction").stdout
        self.assertIn("syntax errors re-checked: fmreprgone.py:1 file gone", out)

    def test_a_repr_without_a_syntax_error_names_no_file(self):  # finding 1, a non-syntax exception is no recheck
        self._hooks_log(["the working copy of Sampo's library failed to import (ImportError('nope', name='sampo.x'))"])
        out = self.fm("friction").stdout
        self.assertNotIn("syntax errors re-checked", out)

    def test_when_hooks_will_not_import_only_the_repeat_diagnosis_is_omitted(self):  # finding 2
        import sys
        from unittest import mock
        import sampo as pkg
        from sampo import core as c
        from sampo import friction
        import time
        events = os.path.join(c.state_dir(), "events.jsonl")
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(events, "w", encoding="utf-8") as f:
            for ev in ("SessionStart", "UserPromptSubmit", "PreToolUse"):
                for _ in range(3):  # the same note three times: a repeat
                    f.write(json.dumps({"ts": now, "kind": "inject", "event": ev, "key": "ctx", "h": "same",
                                        "chars": 100}) + "\n")
        self._hooks_log(["slow hook (ms): imports 900 total 900"])
        saved = pkg.__dict__.pop("hooks", None)  # `from sampo import hooks` reads the package attribute first
        try:
            with mock.patch.dict(sys.modules, {"sampo.hooks": None}):  # the import now fails
                out = friction.digest(self.p)
        finally:
            if saved is not None:
                pkg.hooks = saved
        sections = out["sections"]
        budget = next(v for k, v in sections.items() if k.startswith("injected notes"))
        self.assertEqual(len(budget), 3, "each event still counts towards the context budget")
        self.assertIn("1 slow call", sections["hook latency"][0])
        self.assertFalse(any(k.startswith("notes repeated 3+ times") for k in sections))
        restored = friction.digest(self.p)["sections"]
        repeated = next(v for k, v in restored.items() if k.startswith("notes repeated 3+ times"))
        self.assertEqual(repeated, ["ctx (3× from PreToolUse)"])

    def test_a_latin1_source_with_a_coding_cookie_that_loads_is_healed_not_still_broken(self):  # finding 3
        path = os.path.join(self.tmp, "fmlatin.py")
        with open(path, "wb") as f:
            f.write("# -*- coding: latin-1 -*-\nx = 'caf\xe9'\n".encode("latin-1"))
        self._hooks_log([self._swallowed_import(path)])
        out = self.fm("friction").stdout
        self.assertIn("syntax errors re-checked: fmlatin.py:1 healed", out)
        self.assertNotIn("still broken", out)

    def test_a_utf8_source_with_a_bom_that_loads_is_healed_not_still_broken(self):  # finding 3
        path = os.path.join(self.tmp, "fmbom.py")
        with open(path, "wb") as f:
            f.write(b"\xef\xbb\xbfx = 1\n")
        self._hooks_log([self._swallowed_import(path)])
        out = self.fm("friction").stdout
        self.assertIn("syntax errors re-checked: fmbom.py:1 healed", out)

    def test_a_latin1_byte_with_no_coding_cookie_is_still_broken(self):  # finding 3, the failure case
        path = os.path.join(self.tmp, "fmnocookie.py")
        with open(path, "wb") as f:
            f.write("x = 'caf\xe9'\n".encode("latin-1"))  # Python reads this as UTF-8: it does not load
        self._hooks_log([self._swallowed_import(path)])
        out = self.fm("friction").stdout
        self.assertIn("syntax errors re-checked: fmnocookie.py:1 still broken", out)


class ByDesignRepeatDeclared(ForemanTestCase):  # T-4261: the hook event declares a repeat by design, friction reads it
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_five_subagent_notes_declared_by_design_are_not_listed_and_five_pretooluse_repeats_still_are(self):
        from sampo import hooks
        note = "Sampo profile: the user wants short answers and real data."
        pl = {"session_id": "sess-1"}
        for _ in range(5):
            hooks._log_inject("SubagentStartContext", note, pl)
            hooks._log_inject("PreToolUse", note, pl)
        out = self.fm("friction").stdout
        self.assertIn("from PreToolUse)", out, "five repeats no event declares by design are still listed")
        self.assertNotIn("from SubagentStartContext", out, "SubagentStartContext declares its repeat by design")
        self.assertIn("SubagentStartContext: ", out, "its notes are still counted in the budget")


class LockHold(ForemanTestCase):  # T-9569: a scan or a pass holds the project lock for its save only, never for a load or the digest
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        self.p = c.find_project(self.repo)

    def log(self, *lines):  # a stub land log: the land appends a line, the way it does in the state folder
        with open(os.path.join(self.p.dir, "land.log"), "a", encoding="utf-8") as f:
            f.write("".join(line + "\n" for line in lines))

    def spy(self, owner, name, seen):  # records whether this thread holds the project lock when the call starts
        import threading
        from unittest import mock
        from sampo import core as c
        real = getattr(owner, name)

        def call(*a, **kw):
            seen.append((name, (threading.get_ident(), os.path.realpath(self.p.dir)) in c._TAKEN))
            return real(*a, **kw)
        return mock.patch.object(owner, name, side_effect=call)

    def test_a_scan_that_joins_an_open_class_reads_its_briefs_outside_the_project_lock(self):
        from unittest import mock
        from sampo import core as c, friction
        with mock.patch.object(friction, "_local_label", return_value=None):
            self.log("10:00:01 refused: parked: conflicts with lanes.py (T-5707)")
            friction.scan(self.p)
            self.log("11:00:02 refused: parked: conflicts with lanepilot.py (T-6061)")
            friction.scan(self.p)  # files the open class task: its capture takes the lock the way it always did
            self.log("12:00:03 refused: parked by an earlier land (T-6090)")
            seen = []
            with self.spy(c, "load_briefs", seen):
                out = friction.scan(self.p)
        self.assertEqual(out["joined"], 1, "the third instance joins the open task")
        self.assertIn("load_briefs", [name for name, _ in seen])
        self.assertEqual([name for name, held in seen if held], [], "no brief is loaded while the project lock is held")

    def test_a_pass_mark_computes_its_digest_outside_the_project_lock(self):
        from sampo import friction
        seen = []
        with self.spy(friction, "digest", seen):
            friction._mark(self.p)
        self.assertEqual(seen, [("digest", False)], "the digest is computed before the lock is taken for the meta write")

    def test_an_older_pass_mark_does_not_overwrite_a_newer_one(self):  # T-9569 review: a slow pass must not rewind the mark
        from sampo import core as c
        from sampo import friction
        meta = c.read_meta(self.p)
        meta["rsi_at"], meta["rsi_counts"] = "2099-01-01T00:00:00Z", {"x": 1}
        c.write_meta(self.p, meta)
        friction._mark(self.p)
        got = c.read_meta(self.p)
        self.assertEqual(got["rsi_at"], "2099-01-01T00:00:00Z", "a newer pass's mark stays")
        self.assertEqual(got["rsi_counts"], {"x": 1})


    def test_many_classes_and_logs_share_one_read_for_matching_existing_owners(self):
        from sampo import core as c, friction
        from unittest import mock
        seen = []
        self.log("refused: parked", "refused: failed")
        with open(os.path.join(self.p.dir, "ship.log"), "w") as f:
            f.write("refused: third\n")
        with self.spy(c, "load_briefs", seen), mock.patch.object(friction, "_row", side_effect=["one", "two", "three"]):
            self.assertEqual(friction.scan(self.p)["lines"], 3)
        self.assertEqual(seen, [("load_briefs", False)])


class FailureClasses(ForemanTestCase):  # T-6109: the land, ship and local logs' failure lines, filed as classes headless
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import core as c
        self.p = c.find_project(self.repo)

    def log(self, name, *lines):  # a stub log: the land or ship appends a line, the way it does in the state folder
        with open(os.path.join(self.p.dir, name), "a", encoding="utf-8") as f:
            f.write("".join(line + "\n" for line in lines))

    def open_classes(self):
        from sampo import core as c
        return [b for b in c.load_briefs(self.p) if b.meta.get("source") == "self" and b.status not in c.CLOSED
                and b.title.startswith("Repeated failure:")]

    def body(self, b):
        with open(b.path, encoding="utf-8") as f:
            return f.read()

    def test_two_land_logs_with_the_same_parked_class_file_one_task_and_a_third_instance_appends(self):
        from unittest import mock
        from sampo import friction
        with mock.patch.object(friction, "_local_label", return_value=None) as label:
            self.log("land.log", "10:00:01 refused: parked: conflicts with lanes.py (T-5707)")
            friction.scan(self.p)
            self.assertEqual(self.open_classes(), [], "one instance is not a class yet")
            self.log("land.log", "11:00:02 refused: parked: conflicts with lanepilot.py (T-6061)")
            friction.scan(self.p)
            tasks = self.open_classes()
            self.assertEqual(len(tasks), 1, "a class seen twice files one task")
            self.assertIn("parked", tasks[0].title)
            text = self.body(tasks[0])
            self.assertIn("T-5707", text)  # both instances, named in the task
            self.assertIn("T-6061", text)
            self.log("land.log", "12:00:03 refused: parked by an earlier land (T-6090)")
            friction.scan(self.p)
            tasks = self.open_classes()
            self.assertEqual([b.id for b in tasks], [tasks[0].id], "a third instance joins the open task")
            self.assertEqual(len(tasks), 1)
            self.assertIn("T-6090", self.body(tasks[0]))
            label.assert_not_called()  # every line matched a row: the local model is never asked

    def test_valid_object_sync_lines_are_one_class_filed_at_the_second_instance(self):
        from unittest import mock
        from sampo import friction
        self.assertIsNone(friction._row("input validation failed: not a valid object for JSON"))
        self.assertEqual(friction._row("sync: not a valid object refs/heads/main"), "sync object missing")
        first = "10:00:00 fatal: Not a valid object name abcdef01"
        second = "10:01:00 sync failed: fatal: not a valid object name abcdef02"
        with mock.patch.object(friction, "_local_label", return_value=None) as label:
            self.log("land.log", first)
            self.assertEqual(friction.scan(self.p)["lines"], 1)
            self.assertEqual(self.open_classes(), [])
            self.log("land.log", second)
            self.assertEqual(friction.scan(self.p)["filed"], 1)
            task, = self.open_classes()
            self.assertEqual(task.meta["failure_class"], "sync object missing")
            self.assertIn("abcdef01", self.body(task))
            self.assertIn("abcdef02", self.body(task))
            self.assertEqual(friction.scan(self.p)["lines"], 0)
            label.assert_not_called()

    def test_a_line_that_matches_no_class_files_nothing_while_the_local_model_is_down(self):
        from unittest import mock
        from sampo import friction
        with mock.patch.object(friction, "_local_label", side_effect=ValueError("no local model is configured here")):
            for _ in range(2):
                self.log("land.log", "09:00:00 error: frobnicator exploded in step 4")
            friction.scan(self.p)
        self.assertEqual(self.open_classes(), [])

    def test_a_home_path_in_an_instance_is_redacted_in_the_task_body(self):
        from unittest import mock
        from sampo import friction
        with mock.patch.object(friction, "_local_label", return_value=None):
            self.log("land.log", "08:00:00 refused: parked: conflicts with /home/exampleuser/work/lanes.py (T-5707)",
                     "08:05:00 refused: parked: conflicts with /home/exampleuser/work/lanepilot.py (T-6061)")
            friction.scan(self.p)
        tasks = self.open_classes()
        self.assertEqual(len(tasks), 1)
        text = self.body(tasks[0])
        self.assertNotIn("exampleuser", text)
        self.assertNotIn("/home/", text)
        self.assertIn("lanes.py", text)  # the file name stays: only the home folder is redacted

    def test_the_nightly_run_files_the_classes_and_the_due_pass_clears(self):
        from sampo import friction
        self.fm("friction", "--every", "1")
        tid = first(self.fm("task", "new", "tidy", "--type", "CLEAN", "--tier", "S", "--ac", "ok :: true", "--step", "a",
                            "--focus", "--json").stdout)["id"]
        self.fm("task", "finish", tid, "--run", "true", "--audit", "self check")
        self.assertTrue(friction.due(self.p), "one closed task is due for a pass of one")
        self.log("land.log", "07:00:01 refused: parked: conflicts with lanes.py (T-5707)",
                 "07:30:01 refused: parked: conflicts with lanepilot.py (T-6061)")
        said = self.fm("friction", "--failures").stdout  # the nightly job's verb: the classes are filed, and the pass is recorded
        self.assertRegex(said.splitlines()[-1], r"^did: [1-9]\d* failures filed or joined$", "the night dates its last result by it")
        self.assertEqual(len(self.open_classes()), 1)
        self.assertFalse(friction.due(self.p), "the headless pass clears the due line")

    def test_the_land_end_starts_a_detached_scan_and_never_waits_on_it(self):
        import time
        from unittest import mock
        from sampo import train
        import threading
        child = mock.MagicMock(pid=424242)  # a stub child: its pid is never signalled
        waiters = []

        def slow_wait(*a, **k):  # a slow scan, if the land waited on it
            waiters.append(threading.current_thread())
            time.sleep(5)
        child.wait.side_effect = slow_wait
        with mock.patch.dict(os.environ), mock.patch.object(train.subprocess, "Popen", return_value=child) as popen:
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            t0 = time.monotonic()
            train._scan_failures(self.p)
            elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 2.5, "the land returns without waiting for the scan")
        # T-8705: core.reap_later waits on it from a daemon thread so no defunct child is left; never the land's thread
        self.assertNotIn(threading.current_thread(), waiters)
        self.assertTrue(all(t.daemon for t in waiters), waiters)
        child.communicate.assert_not_called()
        self.assertTrue(popen.call_args.kwargs["start_new_session"])
        self.assertIn("--failures", popen.call_args.args[0])

    def test_a_land_that_refuses_still_starts_the_scan(self):
        from unittest import mock
        from sampo import core as c, train
        with mock.patch.object(train, "_land_checked", side_effect=c.PolicyError("paused")), \
                mock.patch.object(train, "_scan_failures") as scan:
            with self.assertRaises(c.PolicyError):
                train.land(self.p, "main")
        scan.assert_called_once()

    def test_a_slow_model_call_is_cut_at_the_budget(self):
        import time
        from unittest import mock
        from sampo import friction, models
        seen = []

        def stalls(prof, messages, timeout=None, **kw):  # a server that honours its timeout: it stalls until then
            seen.append(timeout)
            time.sleep(timeout)
            raise models.ModelError("stalled")

        local = [{"local": True, "profile": {"name": "stub", "kind": "openai"}}]
        with mock.patch.object(models, "registry", return_value=local), \
                mock.patch.object(models, "for_purpose", side_effect=lambda profs, purpose: profs), \
                mock.patch.object(models, "complete", side_effect=stalls):
            t0 = time.monotonic()
            with self.assertRaises(ValueError):
                friction._local_label("frobnicator exploded", 2)
            elapsed = time.monotonic() - t0
        self.assertEqual(len(seen), 1)
        self.assertLessEqual(seen[0], 2, "the call's timeout is the budget left, not the server's 120 s cap")
        self.assertLess(elapsed, 4)

    def test_ship_log_refusal_and_timeout_lines_name_their_classes(self):
        from sampo import friction
        self.assertEqual(friction._row("00:14:16 refused: testing 3 commits on origin main, a snapshot of the head"),
                         "ship testing refused")
        self.assertEqual(friction._row("00:15:57 subprocess.TimeoutExpired: Command timed out after 67.0 seconds"),
                         "ship timed out")
        self.assertEqual(friction._row("09:00:00 refused: parked: conflicts with lanes.py (T-5707)"), "parked")



class FrictionT13951(ForemanTestCase):  # T-13951: git answers, FIFO verdicts, a lane path past the cut, a repeat diagnosis line
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_git_exit_1_from_diff_quiet_merge_base_and_check_ignore_is_an_answer(self):
        from sampo import friction
        fail = lambda cmd, code="Exit code 1": {"tool": "Bash", "target": cmd, "error": code}  # noqa: E731
        for cmd in ("git diff --quiet HEAD", "git -C /x merge-base --is-ancestor a b", "git check-ignore -q build/x"):
            self.assertTrue(friction._a_no(fail(cmd)), cmd)
        self.assertFalse(friction._a_no(fail("git status")), "git status exit 1 is still a failure")
        for cmd in ("git cat-file -e HEAD:gone.py", "git rev-parse --verify -q refs/heads/gone", "git show-ref --quiet gone",
                    "git ls-files --error-unmatch gone.py"):  # T-3724
            self.assertTrue(friction._a_no(fail(cmd)), cmd)
        self.assertFalse(friction._a_no(fail("git rev-parse HEAD")))
        lines = "git fetch -q\nfor-each x\ngit -C lane merge-base --is-ancestor a b"  # the last command's exit is the call's
        facts = friction.error_facts("Exit code 1", lines)
        self.assertTrue(friction._a_no(dict(fail(lines), **facts)), facts)
        red = "git merge-base --is-ancestor a b\nmake"
        self.assertFalse(friction._a_no(dict(fail("make"), **friction.error_facts("Exit code 1", "make"))))
        self.assertEqual(friction.error_facts("Exit code 1", red)["answer"], "", "make's exit is no answer")
        self.assertFalse(friction._a_no(fail("git diff --quiet", "Exit code 128")), "128 is a git error, not a no")

    def test_a_fifo_is_not_a_regular_file_and_a_missing_file_is_gone(self):
        import time
        from sampo import core as c
        fifo, gone = os.path.join(self.tmp, "fmfifo.py"), os.path.join(self.tmp, "fmgone2.py")
        os.mkfifo(fifo)  # the read would block: the verdict must not open it
        log = os.path.join(c.state_dir(), "logs", "hooks.log")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(log, "w", encoding="utf-8") as f:
            for path in (fifo, gone):
                f.write(f"{now} PreToolUse Traceback (most recent call last):\n  File \"{path}\", line 1\n"
                        "SyntaxError: invalid syntax\n")
        out = self.fm("friction").stdout
        self.assertIn("syntax errors re-checked: fmfifo.py:1 not a regular file", out)
        self.assertIn("syntax errors re-checked: fmgone2.py:1 file gone", out)

    def test_a_row_with_no_session_or_an_odd_one_is_kept_and_never_crashes(self):  # T-13558
        from sampo import friction
        self.assertTrue(friction._other_scratch({"scratch": "s1", "session_id": "s2"}))
        self.assertFalse(friction._other_scratch({"scratch": "s1", "session_id": "s1"}))
        self.assertFalse(friction._other_scratch({"scratch": "s1"}), "no session: nobody says it was another's")
        rows = [{"kind": "tool_fail", "tool": "Read", "session_id": ["x"], "agent_type": {}, "error": "e"},
                {"kind": "tool", "tool": "Read", "session_id": ["x"], "agent_type": {}}]
        self.assertEqual(friction._fixed_by_retry(rows), {0})

    def test_a_lane_path_past_the_120_character_cut_is_mid_edit(self):
        deep = "/home/u/" + "projects-with-long-names/" * 5 + "myapp.lanes/T-9/src/app.py"
        self.assertGreater(len(deep), 120)
        self.hook("PostToolUseFailure", {"tool_name": "Edit", "tool_input": {"file_path": deep},
                                         "session_id": "s21", "error": "File does not exist."})
        out = self.fm("friction").stdout
        self.assertNotIn("1× Edit:", out, "the lane is marked from the full path, which the 120-character cut loses")
        self.assertIn("1 a lane worktree mid-edit", out)

    def test_when_hooks_will_not_import_the_repeat_diagnosis_says_why_in_one_line(self):
        import sys
        from unittest import mock
        import sampo as pkg
        from sampo import core as c
        from sampo import friction
        p = c.find_project(self.repo)
        saved = pkg.__dict__.pop("hooks", None)  # `from sampo import hooks` reads the package attribute first
        try:
            with mock.patch.dict(sys.modules, {"sampo.hooks": None}):
                sections = friction.digest(p)["sections"]
        finally:
            if saved is not None:
                pkg.hooks = saved
        self.assertEqual(len(sections["repeat diagnosis omitted"]), 1)
        self.assertRegex(sections["repeat diagnosis omitted"][0], r"^ModuleNotFoundError: import of sampo\.hooks halted")


class LsNoSuchIsAnAnswer(unittest.TestCase):  # T-7929, T-8591: ls exits 2 for a missing path (the answer); 2 for a denied one is not
    def test_ls_exit_2_is_an_answer_only_when_the_path_is_missing(self):
        from sampo import friction
        ev = {"tool": "Bash", "program": "ls", "error": "Exit code 2\nls: cannot access 'x': No such file or directory"}
        self.assertTrue(friction._a_no(dict(ev, no_such=True)))
        self.assertFalse(friction._a_no(ev), "a 2 without the missing-path mark is a failure (permission denied too)")
        self.assertFalse(friction._a_no(dict(ev, error="Exit code 1", no_such=True)), "only ls's 2 is its no")

    def test_the_missing_path_is_read_from_the_disk_not_the_message(self):  # any locale: the lstat decides
        import tempfile
        from sampo import hooks
        with tempfile.TemporaryDirectory() as root:
            open(os.path.join(root, "here.txt"), "w").close()

            def mark(cmd):
                return hooks._ls_path_missing({"tool_name": "Bash", "cwd": root, "tool_input": {"command": cmd}})
            self.assertTrue(mark("ls gone.txt"))
            for cmd in ("ls ~nosuchuser9/x", "ls ~+/here.txt"):  # T-12275: the shell's own homes are not on this path
                self.assertFalse(mark(cmd), cmd)
            self.assertFalse(mark("ls here.txt"))
            self.assertTrue(mark("ls -l gone.txt"), "an option is skipped, the path after it is judged")
            self.assertFalse(mark("ls here.txt; ls gone.txt"), "only the first simple command is read")


if __name__ == "__main__":
    unittest.main()
