"""T-4206: in a guided run (a small or own-endpoint model) a step can no longer be spent looking. A `run` that changed no
file and ran no test counts as a look, judged by its effect; the budget keeps running after an edit as a progress
budget (the forced turn is 'run the test', then 'edit the source'); and when the turns run out with edits in the tree
the run carries on once by itself. T-4151 is the shape: two test edits, then thirteen runs that were greps and ls."""
import json
import os

from test_code import CodeCase, call, plan

SMALL_ASK = "do fix add"  # opens with a verb, not a question word: no read-only look before the plan
TEST_EDIT = call("edit", file="test_calc.py", old="print('ok')", new="assert calc.add(0, 0) == 0\nprint('ok')")
SRC_EDIT = call("edit", file="calc.py", old="a - b", new="a + b")
VERIFY = call("run", cmd="python3 test_calc.py")  # the plan's verify command: red until calc.py is fixed
LOOKS = ("ls", "cat calc.py", "grep -n add calc.py", "pwd", "ls -a", "head -3 calc.py", "grep -c def calc.py",
         "python3 -c \"print(1)\"", "echo a", "echo b", "echo c", "echo d", "echo e", "echo f", "echo g", "echo h")


def looks(n, start=0):
    return [call("run", cmd=LOOKS[(start + i) % len(LOOKS)] + ("" if start + i < len(LOOKS) else f" #{start + i}"))
            for i in range(n)]


def names(body):
    return {t["name"] for t in body.get("tools") or []}


def events(r):
    return [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]


def said(f, i):
    return json.dumps(f.seen[i]["messages"][-1])


class Budget(CodeCase):
    def serve(self, kind, *script, tools=True, name="fake"):
        """T-7581: the fake reports the prompt it read, as a server that read all of it does (about a quarter of the request,
        never under what the guard counts as sent). A fixed 5 tokens read as a server that cut the prompt, so any look past
        the guard's floor failed the run instead of being counted."""
        f = super().serve(kind, *script, tools=tools, name=name)
        reply = f.reply

        def read_whole(step):
            if step and "in" not in step and f.seen:
                step = dict(step, **{"in": len(json.dumps(f.seen[-1])) // 4})
            return reply(step)

        f.reply = read_whole
        return f

    def cloud(self, name):
        """The fake's profile moved to a remote host name (T-5997: 0.0.0.0 is a loopback spelling since T-5884, so it is a
        local profile now). The name never resolves: the call goes through an HTTP proxy that is the fake itself."""
        path = os.path.join(self.home, "models.json")
        with open(path) as fh:
            conf = json.load(fh)
        port = conf["profiles"][name]["base_url"].rsplit(":", 1)[1].split("/")[0]
        conf["profiles"][name]["base_url"] = f"http://cloud.example.invalid:{port}/v1"
        with open(path, "w") as fh:
            json.dump(conf, fh)
        proxy = f"http://127.0.0.1:{port}"
        self.proxy_env = {"http_proxy": proxy, "HTTP_PROXY": proxy, "no_proxy": "", "NO_PROXY": ""}

    def env(self, extra=None):
        return super().env({**getattr(self, "proxy_env", {}), **(extra or {})})

    def go(self, *script, extra=(), name="small", cloud=False):
        f = self.serve("anthropic", plan(), *script, name=name)
        if cloud:
            self.cloud(name)
        r = self.code(SMALL_ASK, "--model", name, *(() if cloud else ("--small",)), "--json", *extra, check=False)
        return f, r

    def forced(self, r):
        return [e for e in events(r) if e["event"] == "forced"]

    def stats(self, r):
        got = [e for e in events(r) if e["event"] == "stats"]
        self.assertEqual(len(got), 1, r.stdout + r.stderr)
        return got[0]


class CriterionEvidence(Budget):
    def test_an_unrecorded_check_blocks_instead_of_sending_the_model_to_fix_it(self):
        from unittest import mock
        from sampo import smith
        owner = mock.Mock(tid="T-0001", redact=lambda text: text)
        owner.confine.return_value = ["fixture"]
        for result in [(4, "project lock failed"), (0, ""), (1, '{"id":"T-2","ac":1,"exit":1,"output":"red","result":"failed"}'),
                       (1, '{"id":"T-0001","ac":1,"exit":0,"output":"green","result":"ok"}')]:
            owner.fm.return_value = result
            with self.subTest(result=result), self.assertRaisesRegex(smith.Blocked, "evidence"):
                smith.Run._criterion_evidence(owner, 1, "python3 test_calc.py")

    def test_no_check_starts_when_the_requested_worker_scope_is_unavailable(self):
        from unittest import mock
        from sampo import cli, core, smith
        with mock.patch.object(smith, "worker_confinement", return_value=(None, "unavailable")), \
                mock.patch.object(core, "run_command") as command:
            with self.assertRaises(core.PolicyError):
                cli._repeat_runs(self.repo, "python3 test_calc.py", 1, 5, smith_check=True)
        command.assert_not_called()

    def test_only_the_criterion_receives_the_worker_scope_and_failure_is_not_retried_unscoped(self):
        from unittest import mock
        from sampo import cli, core, smith
        import subprocess
        reader, writer = os.pipe()
        self.addCleanup(os.close, reader)
        enter = mock.Mock()
        with mock.patch.object(smith, "worker_confinement", return_value=(["fixture"], "")), \
                mock.patch.object(smith, "_confining", return_value=(writer, enter)), \
                mock.patch.object(core.subprocess, "Popen", side_effect=subprocess.SubprocessError("fixture")) as start:
            with self.assertRaises(core.PolicyError):
                cli._repeat_runs(self.repo, "python3 test_calc.py", 1, 5, smith_check=True)
        start.assert_called_once()
        self.assertIs(start.call_args.kwargs["preexec_fn"], enter)
        self.assertEqual(start.call_args.kwargs["pass_fds"], (writer,))
        with self.assertRaises(OSError):
            os.fstat(writer)

    def test_extract_only_one_diagnostic_and_keep_short_or_unrecognized_output(self):
        from sampo.cli import _smith_failure
        tail = "status\n" * 19 + "FAILED (failures=2)"
        self.assertEqual(_smith_failure(tail + "\n", tail), tail)
        self.assertEqual(_smith_failure("other\n" + tail, tail), tail)
        for details in ("(fail) first\nExpected: 42\nReceived: 41", "E    assert 5 == 6",
                        'ERROR: test_db\nFile "db.py", line 3\nKeyError: key'):
            out = _smith_failure(details + "\nFAIL: second\nAssertionError: other\n" + tail, tail)
            self.assertIn(details, out)
            self.assertNotIn("second", out)
            self.assertNotIn("other", out)
            self.assertTrue(out.endswith("FAILED (failures=2)"))
        for details, source in (
                ("lib/parse.ts(49,7): error TS2322: expected string", "lib/parse.ts:49"),
                ("src/a.tsx:42:8 - error TS2554: wrong number of arguments", "src/a.tsx:42"),
                ("--- FAIL: TestSum (0.00s)\nsum_test.go:72: got 0, want 4", "sum_test.go:72"),
                ("error[E0308]: mismatched types\n--> src/math.rs:8:19", "src/math.rs:8"),
                ("src/math.cpp:22:4: error: expected expression", "src/math.cpp:22")):
            out = _smith_failure(details + "\nother.go:1: got 0, want 9\n" + tail, tail)
            self.assertIn(details, out)
            self.assertNotIn("other.go", out)
            self.assertIn("FAILED (failures=2)", out)
            self.assertTrue(out.endswith(f"First failure: {source}"))
        colored = "\x1b[31merror[E0308]\x1b[0m: mismatch\n --> a.rs:1:2\nerror: other\n --> b.rs:3:4\n"
        out = _smith_failure(colored + tail, tail)
        self.assertIn("error[E0308]: mismatch\n--> a.rs:1:2", out)
        self.assertNotIn("b.rs", out)
        self.assertLess(len(out), len(colored + tail))
        self.assertEqual(_smith_failure("src/ok.ts:7:4: info: compiled\n" + tail, tail), tail)

    def test_a_long_noisy_check_keeps_its_counterexample_above_the_footer(self):
        import subprocess
        from pathlib import Path
        path = Path(self.repo, "test_calc.py")
        path.write_text("import calc\n"
                        "answer = calc.add(2, 3)\n"
                        "if answer != 5:\n"
                        "    print('FAIL: test_sum (arithmetic.Add.test_sum)')\n"
                        "    print(f'AssertionError: regression 2 + 3 expected 5, got {answer}')\n"
                        "    print('unrelated progress line\\n' * 200)\n"
                        "    print('FAILED (failures=1)')\n"
                        "    raise SystemExit(1)\n"
                        "print('ok')\n")
        subprocess.run(["git", "-C", self.repo, "commit", "-qam", "exercise noisy fixture"], check=True)
        model, result = self.go(SRC_EDIT, VERIFY)
        checks = [event for event in events(result) if event["event"] == "verify"]
        self.assertEqual([(e["label"], e["exit"]) for e in checks], [("before", 1), ("verify", 0)])
        hint = checks[0]["output"]
        self.assertIn("arithmetic.Add.test_sum", hint)
        self.assertIn("regression 2 + 3 expected 5, got -1", hint)
        self.assertIn("FAILED (failures=1)", hint)
        self.assertLess(hint.count("unrelated progress line"), 5)
        self.assertIn("regression 2 + 3 expected 5, got -1", model.said(1))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_one_edit_records_the_real_red_and_green_without_a_repair_turn(self):
        _, result = self.go(SRC_EDIT, VERIFY)
        checks = [event for event in events(result) if event["event"] == "verify"]
        self.assertEqual([(e["label"], e["exit"]) for e in checks], [("before", 1), ("verify", 0)], checks)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(any(e["event"] == "fix" for e in events(result)))
        self.assertEqual(self.task()["status"], "done")
        with open(self.task()["path"], encoding="utf-8") as source:
            brief = source.read()
        for status in ("✗ exit 1", "exit 0"):
            self.assertIn("`python3 test_calc.py` → " + status, brief)


class Progress(Budget):
    NEEDS_BWRAP = True

    def test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source(self):
        # one test edit, eight runs that only look (the budget of an S plan), a forced turn, a red run, eight more
        # looks, a forced turn, the source edit, the verify that passes
        f, r = self.go(TEST_EDIT, *looks(8), VERIFY, *looks(8, 8), SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("run", names(f.seen[9]), "eight looks are within the budget")
        due = f.seen[10]  # plan, the test edit, eight looks, then the tenth request
        self.assertEqual(names(due), {"run"}, "after the edit the turn is the test run, nothing to look with")
        self.assertIn("python3 test_calc.py", said(f, 10), "the verify command to use is named")
        self.assertIn("is the test run", said(f, 10).lower())
        self.assertIn("run", names(f.seen[18]), "a test run is progress: the count starts again")
        src = f.seen[19]
        self.assertTrue({"edit", "write"} <= names(src))
        self.assertFalse(names(src) & {"read", "search", "run", "card"}, names(src))
        self.assertIn("edit of the source", said(f, 19).lower())
        self.assertIn("return a + b", self.calc())
        self.assertEqual(self.task()["status"], "done")
        got = [e["n"] for e in self.forced(r)]
        self.assertEqual(len(got), 2, "one forced turn each: run the test, edit the source")
        s = self.stats(r)
        self.assertEqual((s["forced_test"], s["forced_source"], s["forced_edit"], s["forced"]), (1, 1, 0, 2))

    def test_progress_a_failed_forced_turn_gives_half_the_budget_back_so_a_diagnosis_is_not_cut(self):
        # three forced turns that make no progress (they look again): half the budget is given back
        f, r = self.go(TEST_EDIT, *looks(8), *looks(3, 8), *looks(4, 11), SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.forced(r)), 3 + 1, "three forced turns, four looks of the half budget, a forced turn")
        self.assertEqual(names(f.seen[12]), {"run"}, "the third forced turn")
        self.assertIn("search", names(f.seen[13]), "the half budget is a real chance to look")
        self.assertEqual(names(f.seen[17]), {"run"}, "four looks spent it again")

    def test_progress_a_pre_edit_step_is_forced_to_edit_as_before(self):
        f, r = self.go(*looks(8), SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(f.seen), 1 + 8 + 2)
        self.assertTrue({"edit", "write"} <= names(f.seen[9]))
        self.assertFalse(names(f.seen[9]) & {"read", "search", "run"}, "no verify to run before an edit: the edit")
        self.assertEqual(self.stats(r)["forced_edit"], 1)


class Looking(Budget):
    def test_looking_runs_count_against_the_budget_before_any_edit(self):
        f, r = self.go(*looks(8), SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("run", names(f.seen[8]), "seven looks and the eighth: still within the budget")
        self.assertFalse(names(f.seen[9]) & {"read", "search", "run"}, "eight looking runs spent it")
        s = self.stats(r)
        self.assertEqual(s["look_runs"], 8)
        self.assertEqual(s["looks"], 8)

    def test_looking_a_run_that_changes_a_file_does_not_count(self):
        touches = [call("run", cmd=f"touch made{i}.txt") for i in range(12)]
        f, r = self.go(*touches, SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(all("run" in names(b) for b in f.seen[1:13]), "twelve runs that wrote a file: never forced")
        self.assertEqual(self.forced(r), [])
        self.assertEqual(self.stats(r)["look_runs"], 0)

    def test_looking_a_run_of_the_test_after_an_edit_resets_the_count(self):
        f, r = self.go(TEST_EDIT, *looks(7), VERIFY, *looks(7, 7), SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.forced(r), [], "seven looks, the test, seven looks: neither stretch reaches the budget")
        self.assertTrue(all("run" in names(b) for b in f.seen[1:17]))

    def test_looking_an_edit_that_applies_resets_the_count(self):
        f, r = self.go(*looks(7), TEST_EDIT, *looks(7, 7), SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.forced(r), [])

    def test_looking_the_same_test_run_again_with_nothing_edited_is_a_look(self):
        # a red run, then the same tests again and again: with no edit between them nothing was tested that was not
        again = [call("run", cmd="python3 test_calc.py" + tail) for tail in (" 2>&1", " 2>&1 | head -3", " -v", " -q",
                                                                            " -b", " -u", " -O", " -B")]
        f, r = self.go(TEST_EDIT, VERIFY, *again, SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.forced(r)), 1, "the first run was progress, the repeats were looks")
        self.assertEqual(self.stats(r)["look_runs"], 8)

    def test_looking_long_looks_grow_the_prompt_and_the_server_read_it_all_so_it_is_no_truncation(self):
        # T-7581: each look that prints a long output grows the prompt past the T-1404 floor; the server read the whole
        # of it, so the look is a look (a fixed 5 tokens read as a server that cut the prompt and failed the run)
        with open(os.path.join(self.repo, "big.txt"), "w") as fh:
            fh.write("x" * 1500 + "\n")
        bigs = [call("run", cmd="cat big.txt") for _ in range(8)]
        f, r = self.go(TEST_EDIT, *bigs, VERIFY, SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("truncated", r.stdout + r.stderr)
        self.assertIn("return a + b", self.calc())

    def test_ignored_action_prompts_do_not_buy_another_exploration_window(self):
        mix = [call("read", path="calc.py"), call("search", pattern="add")] * 6
        f, r = self.go(*mix, SRC_EDIT, VERIFY)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Replan the step", r.stdout + r.stderr)
        self.assertFalse(names(f.seen[9]) & {"read", "search", "run"})
        self.assertEqual([e["n"] for e in self.forced(r)], [5, 6, 7, 8])
        self.assertEqual(sum(e["event"] == "action" for e in events(r)), 9)
        self.assertEqual(events(r)[-1]["event"], "blocked")

    def test_looking_a_read_and_a_search_count_as_before(self):
        mix = [call("read", path="calc.py"), call("search", pattern="add")] * 4
        f, r = self.go(*mix, SRC_EDIT, VERIFY)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(names(f.seen[9]) & {"read", "search", "run"})


class Untouched(Budget):
    def test_untouched_a_cloud_run_explores_freely_after_an_edit(self):
        f, r = self.go(TEST_EDIT, *looks(14), SRC_EDIT, VERIFY, name="big", cloud=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.forced(r), [])
        self.assertTrue(all("run" in names(b) and "search" in names(b) for b in f.seen[1:17]))

    def test_untouched_a_plan_that_changes_nothing_is_not_forced(self):
        research = dict(type="RESEARCH", tier="S", title="Why add subtracts", criteria=[], steps=["find out"])
        f = self.serve("anthropic", plan(research), *looks(12), call("done", summary="a - b by mistake"), name="small")
        r = self.code(SMALL_ASK, "--model", "small", "--small", "--json", check=False)
        self.assertEqual(self.forced(r), [], r.stdout + r.stderr)


class Carry(Budget):
    def test_carry_turns_running_out_with_edits_in_the_tree_carries_on_once(self):
        # the plan is turn 1, the edit turn 2, and --max-steps 6 ends the step at turn 6 with the fix not yet checked
        f, r = self.go(SRC_EDIT, *looks(3), call("search", pattern="add"), call("read", path="calc.py"), VERIFY,
                       extra=("--max-steps", "6"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("carrying on", r.stdout + r.stderr)
        self.assertEqual(self.stats(r)["carried"], 1)
        self.assertEqual(self.task()["status"], "done")

    def test_carry_the_second_run_out_stops_as_before_and_says_what_is_left(self):
        f, r = self.go(SRC_EDIT, *looks(40), extra=("--max-steps", "6"))
        self.assertNotEqual(r.returncode, 0)
        out = r.stdout + r.stderr
        self.assertEqual(out.count("carrying on"), 1, "once, never twice")
        self.assertIn("used all", out)
        self.assertEqual(self.stats(r)["carried"], 1)
        self.assertIn("return a + b", self.calc(), "the edit stays in the tree for the resume")

    def test_carry_a_run_with_no_edit_stops_at_the_cap(self):
        f, r = self.go(*looks(8), extra=("--max-steps", "6"))
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("carrying on", r.stdout + r.stderr)
        self.assertEqual(self.stats(r)["carried"], 0)

    def test_carry_a_cloud_run_stops_at_the_cap_as_before(self):
        f, r = self.go(SRC_EDIT, *looks(10), name="big", cloud=True, extra=("--max-steps", "6"))
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("carrying on", r.stdout + r.stderr)
