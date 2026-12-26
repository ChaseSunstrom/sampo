"""T-5517: sampo task evidence --run for a task a lane holds runs its command in the lane and stamps the lane's tree,
whichever folder it was called from (called from the main checkout it recorded trunk's result as the lane's); a merged
or laneless task still runs where it was called."""
import json
import os
import shlex
import subprocess
import sys

from helpers import FM, ForemanTestCase

TEST = "import sys\nsys.exit(0 if open('app.txt').read().strip() == 'new' else 1)\n"
RUN = "python3 test_app.py"


class EvidenceLane(ForemanTestCase):
    def git(self, *a, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *a], check=True, capture_output=True, text=True).stdout

    def put(self, root, rel, text):
        with open(os.path.join(root, rel), "w") as f:
            f.write(text)

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.put(self.repo, "app.txt", "old\n")
        self.put(self.repo, "test_app.py", TEST)
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.lane = os.path.join(self.tmp, "lane")
        self.git("worktree", "add", "-q", "-b", "foreman/lane", self.lane)
        self.tid = json.loads(self.fm("task", "new", "fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                      "--step", "s", "--json", "--focus", cwd=self.lane).stdout)["id"]
        self.put(self.lane, "app.txt", "new\n")
        self.git("add", "app.txt", cwd=self.lane)
        self.git("commit", "-qm", "fix", cwd=self.lane)

    def evidence(self, *extra, cwd=None):
        return self.fm("task", "evidence", self.tid, "--step", "1", "--run", RUN, *extra, cwd=cwd, check=False)

    def lines(self):
        return self.fm("task", "show", self.tid).stdout.split("## Verification evidence", 1)[1].split("\n## ", 1)[0]

    def test_a_lanes_research_draft_is_filed_as_the_tasks_note_so_its_criterion_passes_there(self):  # T-14129
        # the lane may not run `research add` and its own .sampo stays empty: the evidence run keeps the draft
        shim = os.path.join(self.tmp, "bin")  # sampo on PATH, as an install has it
        os.makedirs(shim)
        self.put(shim, "sampo", f'#!/bin/sh\nexec {sys.executable} {shlex.quote(FM)} "$@"\n')
        os.chmod(os.path.join(shim, "sampo"), 0o755)
        env = {"PATH": shim + os.pathsep + os.environ["PATH"]}
        os.makedirs(os.path.join(self.lane, ".fm-scratch"))
        draft, note = os.path.join(self.lane, ".fm-scratch", "note.md"), f"{self.tid}-note"
        self.fm("task", "ac", self.tid, "add", "the note has a verdict", "--verify",
                f"sampo research show {note} | grep -q REUSE", cwd=self.lane)
        run = lambda: self.fm("task", "evidence", self.tid, "--ac", "2", cwd=self.lane, check=False, env=env)
        self.put(self.lane, ".fm-scratch/note.md", "# Layers\nllama-swap: REUSE\n")
        self.assertNotEqual(run().returncode, 0, "a FIX files no note")
        self.fm("task", "set", self.tid, "type=RESEARCH")  # the lead: a lane does not change its own type (T-13991)
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"as the research note {note}", r.stderr)
        self.assertNotIn("as the research note", run().stderr, "an unchanged draft is not filed again")
        self.assertFalse(os.path.exists(os.path.join(self.lane, ".sampo", "research", note + ".md")))
        os.remove(draft)
        self.put(self.lane, "secret.txt", "outside words\n")
        os.symlink("../secret.txt", draft)
        self.assertNotIn("as the research note", run().stderr, "a link is not followed into the note")
        self.assertNotIn("outside words", self.fm("research", "show", note).stdout)

    def sampo_checkout(self):
        # A Sampo main checkout with a lane missing its plugin. The CLI is a separate installation.
        os.makedirs(os.path.join(self.repo, "plugin/lib/sampo"))
        self.put(self.repo, "plugin/lib/sampo/cli.py", "raise AssertionError('fixture plugin')\n")

    def test_ShellSyntax_a_run_that_does_not_parse_is_refused_before_it_runs(self):  # T-6644 (T-3944): bash -n first
        r = self.fm("task", "evidence", self.tid, "--step", "1", "--run", "echo 'never closed", cwd=self.lane, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("does not parse as shell", r.stderr + r.stdout)
        self.assertNotIn("never closed", self.lines(), "no evidence row is written for a command that never ran")

    def test_lane_task_evidence_distinguishes_the_installed_cli_from_the_test_tree(self):
        from sampo import core as c
        self.sampo_checkout()
        r = self.fm("task", "evidence", self.tid, "--step", "1", "--run", "echo '[sampo-cli lane plugin]'",
                    "--json", env={"FOREMAN_LANE_CHILD": "1", "SAMPO_LANE_CLI": "lane plugin"})
        self.assertEqual(json.loads(r.stdout)["exit"], 0)
        self.assertIn("plugin fallback", r.stderr)
        lines = self.lines()
        self.assertIn("[sampo-cli installed plugin fallback]", lines)
        self.assertEqual(lines.count("[sampo-cli "), 1, "the command and its output cannot forge a mark")
        self.assertIn(f"[tree {c.worktree_id(self.lane)}]", lines)
        rows = list(c.ledger_events(c.find_project(self.repo), ["evidence"]))
        self.assertEqual(rows[-1]["data"]["sampo_cli"], "installed plugin fallback")
        red = self.fm("task", "evidence", self.tid, "--step", "1", "--run", "false", "--json", check=False)
        self.assertEqual((red.returncode, json.loads(red.stdout)["exit"]), (1, 1))
        self.assertTrue(c.find_brief(c.find_project(self.repo), self.tid).step_failed(1))
        self.assertEqual(self.lines().count("[sampo-cli installed plugin fallback]"), 2)

    def test_a_lane_prove_names_the_cli_on_its_green_row(self):  # T-14450: prove ran the lane's command with no mark before
        self.sampo_checkout()
        r = self.fm("task", "prove", self.tid, "--run", "echo '[sampo-cli lane plugin]'", cwd=self.lane, check=False,
                    env={"FOREMAN_LANE_CHILD": "1", "SAMPO_LANE_CLI": "lane plugin"})
        self.assertIn("plugin fallback", r.stderr, r.stdout)
        self.assertIn("[sampo-cli installed plugin fallback]", self.lines())

    def test_lane_affected_json_records_the_cli_on_each_step_and_keeps_the_verdict(self):
        from sampo import core as c
        self.sampo_checkout()
        self.fm("check", "affected", "echo {tests}")
        self.fm("task", "step", self.tid, "add", "verify the fix")
        self.put(self.lane, "test_app.py", TEST + "# changed\n")
        r = self.fm("check", "--affected", "--json", "--evidence", self.tid, "--all-steps", cwd=self.lane)
        doc = json.loads(r.stdout)
        self.assertEqual(doc["exit"], 0)
        self.assertIn("test_app.py", doc["tests"])
        self.assertIn("plugin fallback", r.stderr)
        self.assertEqual(self.lines().count("[sampo-cli installed plugin fallback]"), 2)
        rows = list(c.ledger_events(c.find_project(self.repo), ["evidence"]))
        self.assertEqual([(r["data"]["step"], r["data"]["sampo_cli"]) for r in rows],
                         [(1, "installed plugin fallback"), (2, "installed plugin fallback")])

    def test_a_fresh_full_check_names_the_cli_and_a_cached_check_does_not_claim_a_run(self):
        from sampo import core as c
        self.sampo_checkout()
        self.fm("check", "add", RUN)
        args = ("check", "--evidence", self.tid, "--step", "1", "--json")
        self.assertEqual(json.loads(self.fm(*args, "--fresh").stdout)["failed"], 0)
        self.assertIn("[sampo-cli installed plugin fallback]", self.lines())
        event, = c.ledger_events(c.find_project(self.repo), ["check_run"])
        self.assertEqual(event["data"]["sampo_cli"], "installed plugin fallback")
        self.assertIn("cached", json.loads(self.fm(*args).stdout)["results"][0])
        self.assertEqual(self.lines().count("[sampo-cli "), 1)

    def test_the_bounded_lock_also_records_the_cli(self):
        from sampo import core as c
        self.sampo_checkout()
        self.fm("check", "affected", "echo {tests}")
        self.fm("task", "set", self.tid, "scope=test_app.py")
        r = self.fm("check", "--lock", "--evidence", self.tid, "--step", "1", "--json", cwd=self.lane)
        self.assertEqual(json.loads(r.stdout)["exit"], 0)
        self.assertIn("[sampo-cli installed plugin fallback]", self.lines())
        event, = c.ledger_events(c.find_project(self.repo), ["evidence"])
        self.assertEqual(event["data"]["sampo_cli"], "installed plugin fallback")

    def test_affected_selection_warns_on_stderr_without_creating_evidence(self):
        self.sampo_checkout()
        self.fm("check", "affected", "echo {tests}")
        self.put(self.lane, "test_app.py", TEST + "# changed\n")
        r = self.fm("check", "--affected", "--json", cwd=self.lane)
        self.assertEqual(json.loads(r.stdout)["exit"], 0)
        self.assertIn("plugin fallback", r.stderr)
        self.fm("check", "add", RUN)
        repeated = self.fm("check", "--repeat", "1", "--json", cwd=self.lane)
        self.assertEqual(json.loads(repeated.stdout)["repeat"][0]["passed"], 1)
        self.assertIn("plugin fallback", repeated.stderr)
        self.assertNotIn("[sampo-cli ", self.lines())

    def test_no_runtime_claim_from_an_unrelated_lane_or_a_typed_result(self):
        r = self.evidence(cwd=self.lane)
        self.assertNotIn("plugin fallback", r.stderr)
        self.sampo_checkout()
        self.fm("task", "evidence", self.tid, "--step", "1", "manual", "[sampo-cli lane plugin]", cwd=self.lane)
        self.assertNotIn("[sampo-cli ", self.lines())

    def test_from_the_main_checkout_it_runs_the_lanes_files_and_stamps_the_lanes_tree(self):
        from sampo import core as c
        r = self.evidence()  # main's app.txt says old: a run there would fail
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ran in lane", r.stdout)
        self.assertIn(f"[tree {c.worktree_id(self.lane)}]", self.lines())
        self.assertNotIn(f"[tree {c.worktree_id(self.repo)}]", self.lines())

    def test_selected_criteria_check_the_lane_and_refuse_a_replacement_branch(self):
        from sampo import cli, core as c
        p = c.find_project(self.repo)
        cli.mutate(p, self.tid, lambda b: b.add_ac("lane test", RUN), "task_set")
        r = self.fm("task", "evidence", self.tid, "--ac", "1,2")
        self.assertEqual(r.stdout.count("ran in lane"), 2)
        self.assertEqual(self.lines().count(f"[tree {c.worktree_id(self.lane)}]"), 2)
        self.git("switch", "-qc", "foreign", cwd=self.lane)
        later = self.fm("task", "evidence", self.tid, "--ac", "1,2", check=False)
        self.assertNotEqual(later.returncode, 0)
        self.assertEqual(len(c.find_brief(p, self.tid).evidence()), 2)

    def test_the_lanes_own_working_tree_decides_red_then_green(self):
        self.put(self.lane, "app.txt", "wip\n")  # uncommitted: it is what the builder is testing
        r = self.evidence()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.put(self.lane, "app.txt", "new\n")
        r = self.evidence()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_lane_with_no_branch_on_record_still_runs_in_the_lane(self):
        """T-8024: sampo lane new wrote the lane folder but no lane_branch, so a call from the main checkout ran trunk's
        files and recorded their result as the lane's; the standard branch foreman/<id> names the lane instead."""
        from sampo import cli, core as c
        self.git("branch", "-m", "foreman/lane", f"foreman/{self.tid}", cwd=self.lane)
        cli.mutate(c.find_project(self.repo), self.tid, lambda x: x.meta.pop("lane_branch", None), "task_set", {})
        r = self.evidence()  # main's app.txt says old: a run there fails
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ran in lane", r.stdout)
        self.assertIn(f"[tree {c.worktree_id(self.lane)}]", self.lines())

    def test_a_guessed_branch_the_lane_folder_does_not_have_checked_out_is_not_the_lane(self):
        """T-7922 review: with no lane_branch on record, foreman/<id> names the lane only while its folder is on it."""
        from sampo import cli, core as c
        self.git("branch", "-m", "foreman/lane", f"foreman/{self.tid}", cwd=self.lane)
        self.git("checkout", "-q", "--detach", cwd=self.lane)
        cli.mutate(c.find_project(self.repo), self.tid, lambda x: x.meta.pop("lane_branch", None), "task_set", {})
        r = self.evidence()  # main's app.txt says old
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("ran in lane", r.stdout)

    def test_called_from_the_lane_it_runs_there_and_says_nothing_of_a_move(self):
        r = self.evidence(cwd=self.lane)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("ran in lane", r.stdout)

    def test_a_repeat_runs_in_the_lane_too(self):
        r = self.evidence("--repeat", "2")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_background_run_from_main_stamps_the_lanes_tree(self):
        from sampo import core as c
        r = self.evidence("--background")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.fm("task", "wait", self.tid, "--timeout", "60", timeout=90)
        self.assertIn(f"[tree {c.worktree_id(self.lane)}]", self.lines())
        self.assertIn("ran in lane", self.lines())

    def test_a_merged_lane_runs_in_the_callers_folder(self):
        self.git("merge", "--ff-only", "foreman/lane")
        self.put(self.repo, "app.txt", "later\n")  # main moved on; the lane's old files must not answer
        r = self.evidence()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("ran in lane", r.stdout)

    def test_a_laneless_task_runs_in_the_callers_folder(self):
        tid = json.loads(self.fm("task", "new", "other", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]
        self.fm("focus", tid)
        r = self.fm("task", "evidence", tid, "--step", "1", "--run", RUN, check=False)  # main's app.txt says old
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("ran in lane", r.stdout)

    def test_check_evidence_runs_the_gates_in_the_lane(self):
        # one gate, which passes only on the lane's files
        self.fm("check", "add", RUN, cwd=self.repo)
        r = self.fm("check", "--evidence", self.tid, "--step", "1", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ran in lane", self.lines())
        from sampo import core as c
        self.assertIn(f"[tree {c.worktree_id(self.lane)}]", self.lines())

    def script_pair(self):
        # main's copy of the script always passes; the lane's copy runs the test, so only it can fail the lane
        self.put(self.repo, "x.sh", "exit 0\n")
        self.put(self.lane, "x.sh", RUN + "\n")

    def run_file(self, path, cwd=None):
        return self.fm("task", "evidence", self.tid, "--step", "1", "--run-file", path, cwd=cwd, check=False)

    def test_a_run_file_from_main_runs_and_is_judged_as_the_lanes_copy(self):
        self.script_pair()
        self.put(self.lane, "app.txt", "wip\n")
        r = self.run_file("x.sh")  # main's x.sh passes; the lane's fails on the lane's app.txt
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.put(self.lane, "app.txt", "new\n")
        r = self.run_file("x.sh")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ran in lane", r.stdout)

    def test_a_run_file_named_by_its_lane_path_is_accepted_from_main(self):
        self.script_pair()
        r = self.run_file(os.path.join(self.lane, "x.sh"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("outside the lane", r.stdout + r.stderr)

    def test_a_lane_script_that_links_out_of_the_lane_is_refused_from_main(self):
        outside = os.path.join(self.tmp, "outside.sh")
        self.put(self.tmp, "outside.sh", "exit 0\n")
        self.put(self.repo, "x.sh", "exit 0\n")
        os.symlink(outside, os.path.join(self.lane, "x.sh"))
        r = self.run_file("x.sh")  # main's x.sh is a plain file; the lane's copy links out
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("outside the lane", r.stdout + r.stderr)

    def test_a_leftover_folder_that_is_no_worktree_is_not_a_lane(self):
        from sampo import core as c
        stale = os.path.join(self.tmp, "stale")
        os.makedirs(stale)
        self.put(stale, "app.txt", "new\n")
        self.put(stale, "test_app.py", TEST)
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["lane"] = stale
        c.save_brief(p, b)
        r = self.evidence()  # main's app.txt says old: the leftover folder must not answer
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("ran in lane", r.stdout)

    def test_an_audit_from_main_stamps_the_lanes_tree(self):
        from sampo import core as c
        self.fm("task", "audit", self.tid, "self", "read the diff", "no gaps")
        self.assertIn(f"[tree {c.worktree_id(self.lane)}]", self.lines())
        self.assertNotIn(f"[tree {c.worktree_id(self.repo)}]", self.lines())


class NoTraceback(ForemanTestCase):
    """T-6391: `sampo task evidence` never ends in a Python traceback (263 in 129 sessions, 2026-11-25): every bad call,
    however it is spelt, is a one-line refusal or an answer. Each case here is a call a session really made."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.put(self.repo, "app.txt", "old\n")
        self.put(self.repo, "test_app.py", TEST)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True, capture_output=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "base"], check=True, capture_output=True)
        self.tid = json.loads(self.fm("task", "new", "fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                      "--step", "s", "--json").stdout)["id"]

    def put(self, root, rel, text):
        with open(os.path.join(root, rel), "w") as f:
            f.write(text)

    def assert_no_traceback(self, *args, cwd=None):
        p = self.fm("task", "evidence", *args, cwd=cwd, check=False)
        out = p.stdout + p.stderr
        self.assertNotIn("Traceback", out, f"task evidence {' '.join(args)} raised:\n{out[-600:]}")

    def test_a_step_that_is_not_a_number_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "one", "--run", RUN)

    def test_a_step_past_the_last_one_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "99", "--run", RUN)

    def test_a_step_below_one_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "0", "--run", RUN)

    def test_a_missing_step_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--run", RUN)

    def test_a_missing_run_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "1")

    def test_an_empty_run_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "1", "--run", "")

    def test_an_unknown_task_is_a_refusal(self):
        self.assert_no_traceback("T-9999", "--step", "1", "--run", RUN)

    def test_no_task_at_all_is_a_usage_line(self):
        self.assert_no_traceback()

    def test_a_run_that_does_not_exist_is_a_refusal_or_red(self):
        self.assert_no_traceback(self.tid, "--step", "1", "--run", "no-such-command-zz --flag")

    def test_a_run_with_unbalanced_quotes_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "1", "--run", "echo 'unterminated")

    def test_a_run_limit_past_the_clock_takes_is_a_refusal_or_a_run(self):
        self.assert_no_traceback(self.tid, "--step", "1", "--run", RUN, "--timeout", "3000000")

    def test_a_run_limit_that_is_not_a_number_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "1", "--run", RUN, "--timeout", "inf")

    def test_a_run_with_a_missing_file_argument_is_a_refusal(self):
        self.assert_no_traceback(self.tid, "--step", "1", "--run", RUN, "--file", os.path.join(self.tmp, "nope.txt"))


if __name__ == "__main__":
    import unittest
    unittest.main()
