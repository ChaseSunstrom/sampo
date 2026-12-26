"""T-5083: the behind gate runs every check the front skipped. A merge recorded with behind checks is verified by the
suite and then each behind check on its tree; a red behind check marks the merge red naming the check and it is
kept, with its fix filed; a green run writes a pm_full_pass row naming the suite and every behind check; a green HEAD covers pending
merges only when their behind checks ran green there too."""
# map-links: plugin/lib/sampo/lanes.py plugin/lib/sampo/train.py plugin/lib/sampo/big.py
import json
import os
import subprocess
import time
import unittest.mock

from helpers import ForemanTestCase, read_text

from sampo import core as c
from sampo import lanes as slanes

first = lambda text: json.JSONDecoder().raw_decode(text)[0]


class BehindChecks(ForemanTestCase):
    LINT = "if test -e p.txt; then echo 'error: lint is broken'; exit 1; fi"  # red from p on, printing a failure line
    SUITE_RED ="if ls bad*.txt >/dev/null 2>&1; then echo 'FAIL: test_x (test_mod.Cls.test_x)'; exit 1; fi"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.runs = os.path.join(self.tmp, "runs.txt")
        self.suite = f"echo suite >> {self.runs}; " + self.SUITE_RED
        os.environ["FM_POSTMERGE_CMD"] = self.suite
        self.addCleanup(os.environ.pop, "FM_POSTMERGE_CMD", None)
        self.tid = first(self.fm("task", "new", "Landed", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout.strip()

    def check(self, name, rule="true"):
        """A behind check that logs its name, then answers `rule` (a shell test run in the verify tree)."""
        return f"echo {name} >> {self.runs}; {rule}"

    def land(self, name, behind=None, bad=False, evil=False, files=None, **kw):
        """A --no-ff merge commit on main, recorded as pending the way merge() records it. `files` also writes these."""
        self.git("checkout", "-qb", f"b-{name}")
        fname = "bad.txt" if bad else "evil.txt" if evil else f"{name}.txt"
        with open(os.path.join(self.repo, fname), "w") as f:
            f.write(name)
        for k, v in (files or {}).items():
            with open(os.path.join(self.repo, k), "w") as f:
                f.write(v)
        self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", "-")
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {name}", f"b-{name}")
        sha = self.git("rev-parse", "HEAD")
        # Only the project's registered checks can be replayed by the background verifier.
        authorized = list(c.read_meta(self.p).get("checks") or [])
        authorized += [cmd for cmd in (behind or []) if isinstance(cmd, str) and cmd.strip()]
        c.update_meta(self.p, checks=list(dict.fromkeys(authorized)))
        with unittest.mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, self.tid, self.repo, behind=behind, **kw)
        return sha

    def rec(self, sha):
        return slanes.pm_records(self.p)[sha]

    def ran(self):
        return read_text(self.runs).split() if os.path.exists(self.runs) else []

    def test_reclaimed_merge_cannot_be_released_by_the_previous_attempt_in_the_same_process(self):
        sha = self.land("a")
        first = slanes._pm_claim(self.p, sha)
        self.assertTrue(slanes._pm_release(self.p, first))
        second = slanes._pm_claim(self.p, sha)
        self.assertIsNone(slanes._pm_release(self.p, first, tries=3))
        self.assertEqual(self.rec(sha), second)

    def test_ownership_is_checked_at_publication_and_retains_concurrent_metadata(self):
        sha = self.land("a")
        first = slanes._pm_claim(self.p, sha)
        self.assertTrue(slanes._pm_release(self.p, first))
        next_run = slanes._pm_claim(self.p, sha)
        slanes.pm_set(self.p, sha, note="additional context")
        for state in ("green", "red", "pending", "inherited", "timeout"):
            self.assertIsNone(slanes.pm_set(self.p, sha, claim=first, state=state))
        self.assertEqual(c.ledger_events(self.p, ["pm_done"]), [])
        self.assertEqual(slanes.pm_set(self.p, sha, claim=next_run, state="green")["note"], "additional context")

    def test_individual_verdict_cannot_finish_or_revert_a_reclaimed_merge(self):
        sha = self.land("a")
        replacement = []
        def supersede(*args):
            current = self.rec(sha)
            self.assertTrue(slanes._pm_release(self.p, current))
            replacement.append(slanes._pm_claim(self.p, sha))
            return (["test_mod.Cls"], ["test_mod.Cls"], [], [], [], ["a.txt"])
        with unittest.mock.patch.object(slanes, "_pm_first_run", return_value=(1, "failed")), \
                unittest.mock.patch.object(slanes, "_pm_judge", side_effect=supersede), \
                unittest.mock.patch.object(slanes, "_pm_revert") as revert:
            slanes.pm_verify(self.p, self.repo, sha)
        revert.assert_not_called()
        self.assertEqual(self.rec(sha), replacement[0])
        self.assertEqual(c.ledger_events(self.p, ["pm_done", "lane_verified"]), [])

    def test_added_check_during_verification_waits_for_a_fresh_attempt(self):
        sha = self.land("a")
        cmd = self.check("added")
        def add_gate(*args):
            slanes.pm_set(self.p, sha, behind=[cmd])
            return ([], [], [], [], [], ["a.txt"])
        with unittest.mock.patch.object(slanes, "_pm_judge", side_effect=add_gate):
            self.assertFalse(slanes.pm_verify(self.p, self.repo, sha))
        self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertEqual(self.rec(sha)["behind"], [cmd])
        self.assertEqual(c.ledger_events(self.p, ["pm_done", "lane_verified"]), [])

    def test_timed_out_behind_check_cannot_charge_another_attempt(self):
        cmd = self.check("slow")
        sha = self.land("a", behind=[cmd])
        replacement = []
        def supersede(*args):
            self.assertTrue(slanes._pm_release(self.p, self.rec(sha)))
            replacement.append(slanes._pm_claim(self.p, sha))
            return [], (cmd, 124, ""), [], []
        with unittest.mock.patch.object(slanes, "_pm_behind_settle", side_effect=supersede):
            slanes.pm_verify(self.p, self.repo, sha)
        self.assertEqual(self.rec(sha), replacement[0])
        self.assertEqual(c.ledger_events(self.p, ["postmerge_timeout"]), [])

    def test_pm_record_stores_the_behind_checks(self):
        a = self.land("a", behind=["one", "two", "one", "", 7])
        self.assertEqual(self.rec(a)["behind"], ["one", "two"], "text only, each once, in order")
        self.assertNotIn("reach", self.rec(a), "T-5083 stores no reach: nothing reads it here")
        b = self.land("b")
        self.assertNotIn("behind", self.rec(b), "a merge with no behind checks keeps the record it had")

    def test_the_suite_runs_then_each_behind_check_on_the_merge_tree(self):
        a = self.land("a", behind=[self.check("c1", "test -f a.txt"), self.check("c2", "test ! -e evil.txt")])
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["suite", "c1", "c2"], "the suite first, then each check in order")
        self.assertEqual(self.rec(a)["state"], "green")
        self.assertIn("2 behind checks passed", self.fm("task", "show", self.tid).stdout)

    def test_a_red_behind_check_marks_the_merge_red_naming_it_and_keeps_it(self):
        bad_check = self.check("c2", "if test -e evil.txt; then echo 'error: evil'; exit 1; fi")
        a = self.land("a", behind=[self.check("c1"), bad_check], evil=True)
        slanes.pm_run(self.p, self.repo)
        r = self.rec(a)
        self.assertEqual(r["state"], "kept")
        self.assertEqual(r["classes"], [slanes._pm_check_name(bad_check)], "the check is named, not a test class")
        self.assertEqual(r["behind_red"], bad_check)
        self.assertEqual(self.ran(), ["suite", "c1", "c2", "c2", "c2"], "red, red again, green on the parent")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "evil.txt")), "the merge stays on main")
        self.assertNotIn("Revert", self.git("log", "-1", "--format=%s"))
        self.assertIn("red after merge: check: ", self.fm("task", "show", self.tid).stdout)
        self.assertEqual(slanes.pm_full_passes(self.p), [], "a red run is no full pass")

    def test_a_check_after_a_red_one_does_not_run(self):
        a = self.land("a", behind=[self.check("c1", "if test -e a.txt; then echo 'error: a'; exit 1; fi"), self.check("c2")])
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["suite", "c1", "c1", "c1"])
        self.assertEqual(self.rec(a)["state"], "kept")

    def test_a_red_suite_runs_no_behind_check(self):
        a = self.land("a", behind=[self.check("c1")], bad=True)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(a)["state"], "kept")
        self.assertNotIn("c1", self.ran())

    def test_a_behind_check_that_times_out_proves_nothing(self):
        a = self.land("a", behind=[self.check("c1", "exit 124")])
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "pending", "no revert for a timeout: the next pass tries again")
        self.assertEqual(self.ran(), ["suite", "c1"], "a timeout is not retried, nor run on the parent")
        self.assertEqual(self.git("log", "-1", "--format=%H"), a)

    def test_a_green_uncached_run_writes_a_full_pass_naming_the_suite_and_every_behind_check(self):
        c1, c2 = self.check("c1"), self.check("c2")
        self.land("a", behind=[c1, c2])
        slanes.pm_run(self.p, self.repo)  # the first verify runs uncached
        rows = slanes.pm_full_passes(self.p)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["checks"], [self.suite, c1, c2])

    def test_a_full_pass_with_no_behind_check_names_the_suite_alone(self):
        self.land("a")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(slanes.pm_full_passes(self.p)[0]["checks"], [self.suite])

    def test_a_green_head_runs_the_behind_checks_of_every_pending_merge_once(self):
        c1, c2 = self.check("c1"), self.check("c2")
        a, b, n = self.land("a", behind=[c1]), self.land("b", behind=[c1, c2]), self.land("n")
        slanes.pm_run(self.p, self.repo)  # three pending: one run on HEAD settles them
        self.assertEqual(self.ran(), ["suite", "c1", "c2"], "one suite run, each distinct behind check once")
        self.assertEqual([self.rec(s)["state"] for s in (a, b, n)], ["green"] * 3)
        self.assertTrue(all(self.rec(s).get("covered_by") for s in (a, b, n)))
        self.assertEqual(slanes.pm_full_passes(self.p)[0]["checks"], [self.suite, c1, c2])

    def test_an_interrupted_head_cover_reuses_the_exact_suite_and_all_owed_checks(self):
        checks = [self.check("lint"), self.check("types")]
        a = self.land("a", behind=checks)
        head = self.land("b", behind=checks)
        with unittest.mock.patch.object(slanes, "_pm_cover", side_effect=OSError("interrupted")), self.assertRaises(OSError):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["suite", "lint", "types"])
        receipts = slanes.pm_full_passes(self.p)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["suite", "lint", "types"])
        self.assertEqual(slanes.pm_full_passes(self.p), receipts)
        self.assertEqual([self.rec(sha)["state"] for sha in (a, head)], ["green", "green"])

    def test_a_suite_only_proof_never_excuses_an_additional_check(self):
        lint = self.check("lint")
        self.land("a", behind=[lint])
        head = self.land("b")
        slanes.pm_full_pass(self.p, self.repo, head, self.suite)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["suite", "lint"])

    def test_the_same_tree_on_a_different_commit_is_not_proof_of_an_extra_check(self):
        lint = self.check("lint")
        self.land("a", behind=[lint])
        old = self.land("b")
        slanes.pm_full_pass(self.p, self.repo, old, self.suite, checks=[lint])
        self.git("commit", "--allow-empty", "-qm", "same files")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["suite", "lint"])

    def test_a_changed_or_rebuilt_check_set_requires_a_fresh_probe(self):
        lint, types = self.check("lint"), self.check("types")
        self.land("a", behind=[lint, types])
        head = self.land("b")
        slanes.pm_full_pass(self.p, self.repo, head, self.suite, checks=[lint])
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["suite", "lint", "types"])
        self.assertTrue(slanes._pm_green_at(self.p, self.repo, head, share=False, behind=[lint, types]))
        self.assertEqual(self.ran(), ["suite", "lint", "types"] * 2)

    def test_a_red_behind_check_at_head_is_found_merge_by_merge(self):
        bad_check = self.check("c1", "test ! -e evil.txt")
        a, x = self.land("a"), self.land("x", behind=[bad_check], evil=True)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(a)["state"], "green")
        self.assertEqual(self.rec(x)["state"], "kept")
        self.assertEqual(self.rec(x)["classes"], [slanes._pm_check_name(bad_check)])

    def test_a_red_behind_check_at_head_is_narrowed_by_the_check_alone_not_a_suite_per_merge(self):
        # the suite is green at HEAD: only x's check is red there. The check alone is bisected over the pending merges;
        # those before x have no other behind check, so the suite green at HEAD and the check green on them cover them
        bad_check = self.check("c1", "test ! -e evil.txt")
        a, b = self.land("a"), self.land("b")
        x = self.land("x", behind=[bad_check], evil=True)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual([self.rec(s)["state"] for s in (a, b)], ["green", "green"])
        self.assertTrue(all(self.rec(s).get("covered_by") for s in (a, b)), "covered by the narrowed HEAD run")
        self.assertEqual(self.rec(x)["state"], "kept")
        self.assertEqual(self.ran().count("suite"), 2, "HEAD's suite and x's own: not one per merge")

    def test_a_narrowed_check_cover_leaves_a_merge_with_another_behind_check_to_its_own_verify(self):
        bad_check, other = self.check("c1", "test ! -e evil.txt"), self.check("c2")
        a = self.land("a", behind=[bad_check, other])
        x = self.land("x", behind=[bad_check], evil=True)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(a)["state"], "green")
        self.assertFalse(self.rec(a).get("covered_by"), "c2 never ran at HEAD: a's own verify ran it")
        self.assertIn("c2", self.ran())
        self.assertEqual(self.rec(x)["state"], "kept")

    def test_a_flaky_green_head_does_not_cover_a_merge_with_behind_checks(self):
        # the suite is red at HEAD (x) but its red class is green alone: the run stands for the merges with no behind
        # check; the behind checks never ran at HEAD, so a (which has one) is verified on its own tree
        os.environ["FM_POSTMERGE_RERUN"] = "true"
        self.addCleanup(os.environ.pop, "FM_POSTMERGE_RERUN", None)
        z = self.land("z")
        a = self.land("a", behind=[self.check("c1")])
        x = self.land("x", bad=True)
        slanes.pm_run(self.p, self.repo)
        self.assertTrue(self.rec(z).get("covered_by"), "z has no behind check: the HEAD run covers it")
        self.assertEqual(self.rec(a)["state"], "green")
        self.assertFalse(self.rec(a).get("covered_by"), "a's check never ran at HEAD")
        self.assertIn("c1", self.ran())
        self.assertEqual(self.rec(x)["state"], "green")

    def test_a_behind_check_red_on_the_parent_too_is_inherited_not_the_merges(self):
        # one persistent red (a missing tool, the environment) must not revert every merge stacked on it
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        persistent = self.check("c1", self.LINT)
        a = self.land("a", behind=[persistent, self.check("c2")])
        slanes.pm_verify(self.p, self.repo, a)
        r = self.rec(a)
        self.assertEqual(r["state"], "inherited")
        self.assertEqual(r["classes"], [slanes._pm_check_name(persistent)])
        self.assertEqual(self.git("log", "-1", "--format=%H"), a, "nothing reverted")
        self.assertEqual(self.ran()[-4:], ["c1", "c1", "c1", "c2"], "on the tree, again, the parent, then the rest")
        self.assertIn("already fail", self.fm("task", "show", self.tid).stdout)
        self.assertEqual(len(slanes.pm_full_passes(self.p)), 1, "only the first merge's run: an inherited red is no pass")

    def test_an_inherited_behind_check_does_not_hide_a_later_red_one(self):
        # lint is red on trunk already; perf goes red with this merge: the merge is red for perf, not "inherited"
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        lint, perf = self.check("c1", self.LINT), self.check("c2", "if test -e a.txt; then echo 'error: perf'; exit 1; fi")
        a = self.land("a", behind=[lint, perf])
        slanes.pm_verify(self.p, self.repo, a)
        r = self.rec(a)
        self.assertEqual(r["state"], "kept")
        self.assertEqual(r["classes"], [slanes._pm_check_name(perf)])
        self.assertEqual(self.ran()[-6:], ["c1", "c1", "c1", "c2", "c2", "c2"], "lint's three runs, then perf's, on the merge")

    def test_a_check_red_on_the_parent_with_new_failures_on_the_merge_is_the_merges_red(self):
        # 10 errors before the merge, 11 after: the red is not only inherited
        errs = lambda n: "".join(f"error: e{i}\n" for i in range(n))
        self.land("p", files={"errors.txt": errs(10)})
        slanes.pm_run(self.p, self.repo)
        count = self.check("c1", "cat errors.txt; echo \"$(grep -c . errors.txt) errors\"; exit 1")
        a = self.land("a", behind=[count], files={"errors.txt": errs(11)})
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "kept")
        self.assertEqual(self.rec(a)["classes"], [slanes._pm_check_name(count)])

    def test_a_check_red_on_the_parent_with_the_same_failures_on_the_merge_is_inherited(self):
        errs = "".join(f"src/m.py:{i}: error: e{i}\n" for i in range(10))
        self.land("p", files={"errors.txt": errs})
        slanes.pm_run(self.p, self.repo)
        count = self.check("c1", "cat errors.txt; echo \"$(grep -c . errors.txt) errors\"; exit 1")
        a = self.land("a", behind=[count], files={"other.txt": "x"})
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "inherited")

    def test_a_different_parameterized_failure_is_not_inherited(self):
        self.land("p", files={"errors.txt": "FAILED t.py::test_parse[a:1]\n"})
        slanes.pm_run(self.p, self.repo)
        check = self.check("case", "cat errors.txt; exit 1")
        sha = self.land("a", behind=[check], files={"errors.txt": "FAILED t.py::test_parse[a:2]\n"})
        slanes.pm_verify(self.p, self.repo, sha)
        self.assertEqual(self.rec(sha)["state"], "kept")
        self.assertEqual(self.rec(sha)["behind_red"], check)
        self.assertEqual(self.git("show", "HEAD:errors.txt"), "FAILED t.py::test_parse[a:2]", "the merge stays on trunk")

    def test_case_parameters_are_distinct_from_positions_and_run_times(self):
        def failure(parameter, line=10, seconds=2):
            return slanes._pm_fail_lines(
                f"FAILED t.py::test_parse[{parameter}] src.py:{line}:7 in {seconds}s", "/scratch/wt")
        for first, second in (("a:1", "a:2"), ("1s", "2s"), ("1 passed", "2 passed"),
                              ("one  space", "one space"), ("[x]:8", "[x]:9")):
            with self.subTest(parameter=first):
                self.assertEqual(failure(first), failure(first, line=22, seconds=9))
                self.assertNotEqual(failure(first), failure(second))

    def test_the_same_failure_with_other_durations_is_still_inherited(self):
        # a summary line's timing moves between runs: it is no new failure
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        timed = self.check("c1", "if test -e p.txt; then echo 'FAIL: t'; echo \"1 failed, 120 passed in $(date +%N).5s\"; exit 1; fi")
        a = self.land("a", behind=[timed])
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "inherited")
        self.assertEqual(self.git("log", "-1", "--format=%H"), a, "nothing reverted")

    def slow_hook(self, *rows):
        """T-14702: a benchmark over its budget, as a check. Each row is (the file that must exist, the row to print);
        the first that holds is printed, and the check fails."""
        return self.check("c1", " ".join(f"if test -e {name}.txt; then echo '{row}  OVER BUDGET'; exit 1; fi;" for name, row in rows) + " true")

    def slow_merge(self, after, before="Stop   64.1   71.0   50  [0]"):
        """The state a merge ends in when its benchmark row reads `after` and its parent's reads `before`."""
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        a = self.land("a", behind=[self.slow_hook(("a", after), ("p", before))])
        slanes.pm_verify(self.p, self.repo, a)
        return self.rec(a)["state"]

    def test_a_benchmark_as_far_over_budget_on_the_parent_is_inherited(self):  # T-14702
        self.assertEqual(self.slow_merge("Stop   70.5   90.2   50  [0]"), "inherited")
        self.assertNotIn("Revert", self.git("log", "-1", "--format=%s"), "nothing reverted")

    def test_another_hook_over_budget_is_still_the_merges_red(self):  # T-14702
        self.assertEqual(self.slow_merge("PreToolUse:Bash   70.5   90.2   50  [0]"), "kept")

    def test_a_merge_that_makes_a_slow_hook_much_slower_is_not_inherited(self):  # T-14702
        self.assertEqual(self.slow_merge("Stop   128.0   140.2   50  [0]"), "kept")

    def test_a_merge_that_makes_a_slow_hooks_tail_much_slower_is_not_inherited(self):  # T-14702
        self.assertEqual(self.slow_merge("Stop   64.1   180.0   50  [0]"), "kept")

    def test_a_merge_that_makes_a_slow_hook_half_again_slower_is_not_inherited(self):  # T-14702
        self.assertEqual(self.slow_merge("Stop   95.0   98.0   50  [0]"), "kept")

    def test_a_repeated_hook_can_have_its_worst_tail_on_the_faster_median(self):
        before = "Stop  70.0  80.0  50  [0]  OVER BUDGET\nStop  64.1  71.0  50  [0]"
        after = before.replace("71.0", "180.0")
        self.assertEqual(self.slow_merge(after, before), "kept")

    def test_a_repeated_hooks_old_slow_tail_is_inherited_when_the_medians_change_order(self):
        before = "Stop  70.0  80.0  50  [0]  OVER BUDGET\nStop  64.1  180.0  50  [0]"
        after = before.replace("64.1", "71.0")
        self.assertEqual(self.slow_merge(after, before), "inherited")

    def near_budget(self, green_first):
        """The state a merge ends in when its parent's benchmark is green `green_first` times, then over budget too."""
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        row = "echo 'Stop   52.0   53.1   50  [0]  OVER BUDGET'; exit 1"
        seen = os.path.join(self.tmp, "parent-runs")
        a = self.land("a", behind=[self.check("c1", f"if test -e a.txt; then {row}; fi; echo x >> {seen}; "
                                              f"if test $(wc -l < {seen}) -gt {green_first}; then {row}; fi; true")])
        slanes.pm_verify(self.p, self.repo, a)
        return self.rec(a)["state"], len(read_text(seen).split())

    def test_a_benchmark_near_its_budget_is_run_twice_on_the_parent_as_on_the_merge(self):  # T-14702
        self.assertEqual(self.near_budget(1), ("inherited", 2))

    def test_a_benchmark_green_twice_on_the_parent_is_the_merges_red(self):  # T-14702
        self.assertEqual(self.near_budget(9), ("kept", 2))

    def test_a_slow_hook_that_now_fails_too_is_not_inherited(self):  # T-14702
        self.assertEqual(self.slow_merge("Stop   64.1   71.0   50  [0, 1]"), "kept")

    def test_a_merge_that_tightens_the_budget_is_not_inherited(self):  # T-14702
        self.assertEqual(self.slow_merge("Stop   64.1   71.0   40  [0]"), "kept")

    def test_a_kept_parent_verdict_still_tells_how_slow_the_parent_was(self):  # T-14702
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        bench = self.slow_hook(("b", "Stop   128.0   140.2   50  [0]"), ("p", "Stop   64.1   71.0   50  [0]"))
        known = {}
        a = self.land("a", behind=[bench])
        slanes.pm_verify(self.p, self.repo, a, verdicts=known)
        self.assertEqual(self.rec(a)["state"], "inherited")
        runs = self.ran().count("c1")
        b = self.land("b", behind=[bench])
        slanes.pm_verify(self.p, self.repo, b, verdicts=known)
        self.assertEqual(self.rec(b)["state"], "kept")
        self.assertEqual(self.ran().count("c1"), runs + 2, "the parent's kept verdict is used, not a third run")

    def test_an_over_budget_row_is_named_without_what_it_measured(self):  # T-14702
        table = "hook        p50 ms  p95 ms  budget  exit\nStop         {}   {}   50  [0]  OVER BUDGET\nStart   9.1   9.9   50  [0]\n"
        a = slanes._pm_fail_lines(table.format(133.9, 150.2), "/a/wt")
        self.assertEqual(a, ["Stop N N 50 [0] OVER BUDGET"])
        self.assertEqual(a, slanes._pm_fail_lines(table.format(98, 101.25), "/b/wt"))
        self.assertEqual(slanes._pm_over_times(table.format(133.9, 150.2)), {a[0]: (133.9, 150.2)})
        short = "PreToolUse:Bash  172.7  150  OVER BUDGET"
        self.assertEqual(slanes._pm_fail_lines(short, "/a/wt"), ["PreToolUse:Bash N 150 OVER BUDGET"])
        self.assertEqual(slanes._pm_over_times(short), {"PreToolUse:Bash N 150 OVER BUDGET": (172.7,)})

    def test_a_long_line_of_numbers_is_read_at_once(self):  # T-14702: the row's pattern took 19 s on this one
        at = time.perf_counter()
        self.assertEqual(slanes._pm_fail_lines("1 " * 50000, "/a/wt"), [])
        self.assertLess(time.perf_counter() - at, 4)

    def test_failure_lines_drop_colour_codes_and_timings(self):
        a = slanes._pm_fail_lines("\x1b[31mFAIL: x\x1b[0m\n1 failed, 3 passed in 1.5s\nok 120ms", "/a/wt")
        b = slanes._pm_fail_lines("FAIL: x\n1 failed, 3 passed in 22 seconds\nok 9ms", "/a/wt")
        self.assertEqual(a, b)
        self.assertEqual(len(a), 2)
        self.assertNotEqual(a, slanes._pm_fail_lines("FAIL: x\n2 failed, 3 passed in 1.5s", "/a/wt"), "counts still tell")

    SUMMARY = "if test -e p.txt; then echo 'error: lint'; echo \"{n} {word}, $(ls *.txt | wc -l) passed in 3s\"; exit 1; fi"

    def test_a_merge_that_only_adds_a_passing_test_to_an_inherited_red_is_not_reverted(self):
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        summary = self.check("c1", self.SUMMARY.format(n=1, word="failed"))
        a = self.land("a", behind=[summary])  # one more file, so one more "passed"
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "inherited")
        self.assertEqual(self.git("log", "-1", "--format=%H"), a, "nothing reverted")

    def test_a_changed_failed_count_on_an_inherited_red_is_still_the_merges_red(self):
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        summary = self.check("c1", self.SUMMARY.format(n="$(ls *.txt | wc -l)", word="failed"))  # fails as many as files
        a = self.land("a", behind=[summary])
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "kept")

    def test_failure_lines_drop_the_counts_of_what_did_not_fail(self):
        a = slanes._pm_fail_lines("1 failed, 120 passed, 2 skipped in 3s", "/a/wt")
        self.assertEqual(a, slanes._pm_fail_lines("1 failed, 121 passed, 1 skipped in 9s", "/a/wt"))
        self.assertNotEqual(a, slanes._pm_fail_lines("2 failed, 120 passed, 2 skipped in 3s", "/a/wt"))

    def test_more_failure_lines_than_the_cap_are_unknown_and_the_merges_red(self):
        many = "".join(f"error: e{i}\n" for i in range(2001))
        self.assertIsNone(slanes._pm_fail_lines(many, "/a/wt"), "capped: no compare")
        long_a, long_b = "error: " + "x" * 400 + "a\n", "error: " + "x" * 400 + "b\n"
        self.assertNotEqual(slanes._pm_fail_lines(long_a, "/a/wt"), slanes._pm_fail_lines(long_b, "/a/wt"),
                            "lines differing past 300 characters differ")

    def reset_fails(self, wanted):
        """A `_git` whose `reset --hard` to a revision `wanted` says fails."""
        real = slanes._git

        def fake(cwd, *args, **kw):
            if args[:2] == ("reset", "--hard") and wanted(args[-1]):
                return subprocess.CompletedProcess(args, 1, "", "no")
            return real(cwd, *args, **kw)
        return unittest.mock.patch.object(slanes, "_git", fake)

    def test_a_reset_to_the_parent_that_fails_leaves_the_merge_judged_again(self):
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        a = self.land("a", behind=[self.check("c1", self.LINT)])
        with self.reset_fails(lambda rev: rev.endswith("^1")):  # else the "parent" is the merge's own tree
            slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "pending")
        self.assertEqual(self.git("log", "-1", "--format=%H"), a, "nothing reverted, nothing excused")

    def test_a_reset_back_to_the_merge_that_fails_runs_no_later_check(self):
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        a = self.land("a", behind=[self.check("c1", self.LINT), self.check("c2")])
        with self.reset_fails(lambda rev: not rev.endswith("^1")):
            slanes.pm_verify(self.p, self.repo, a)
        self.assertNotIn("c2", self.ran(), "it would run on the parent's tree")
        self.assertEqual(self.rec(a)["state"], "pending")

    def test_a_parent_run_does_not_see_the_merges_untracked_leftovers(self):
        # the check is red on the merge through evil.txt, and it leaves junk.txt behind: without the clean, the parent
        # (evil.txt gone) still finds junk.txt, prints the same line, and the merge's red is read as trunk's
        bad_check = self.check("c1", "if test -e evil.txt || test -e junk.txt; then touch junk.txt; echo 'error: evil'; exit 1; fi")
        a = self.land("a", behind=[bad_check], evil=True)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(a)["state"], "kept", "the leftover is none of the parent's: the merge's own red")
        self.assertEqual(self.rec(a)["behind_red"], bad_check)

    def test_a_merge_with_an_inherited_suite_red_still_runs_its_behind_checks(self):
        os.environ["FM_POSTMERGE_RERUN"] = self.SUITE_RED
        self.addCleanup(os.environ.pop, "FM_POSTMERGE_RERUN", None)
        pm = self.land("p", bad=True)  # the suite is red from here on, on the merge's first parent too
        slanes.pm_set(self.p, pm, state="reverted")  # the merge that brought it; the oldest pending is a's
        a =self.land("a", behind=[self.check("c1", "if test -e a.txt; then echo 'error: a'; exit 1; fi")])
        slanes.pm_verify(self.p, self.repo, a)
        self.assertIn("c1", self.ran(), f"the front skipped it: the verify runs it {self.rec(a)}")
        self.assertEqual(self.rec(a)["state"], "kept", "red on the merge's own tree, whatever the suite's red")

    def test_a_red_check_that_prints_no_failure_line_is_the_merges_red_not_inherited(self):
        # nothing to compare: fail closed, so a new failure can't hide behind a silent standing red
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        silent = self.check("c1", "test ! -e p.txt")
        a = self.land("a", behind=[silent])
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "kept")
        self.assertEqual(self.rec(a)["classes"], [slanes._pm_check_name(silent)])

    def test_a_behind_check_that_times_out_on_the_parent_leaves_the_merge_pending(self):
        # the parent never answered: red on the merge (twice), 124 on the parent: nothing is reverted on that
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        a = self.land("a", behind=[self.check("c1", "if test -e a.txt; then echo 'error: a'; exit 1; fi; exit 124")])
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "pending")
        self.assertEqual(self.git("log", "-1", "--format=%H"), a, "no revert for a question the parent never answered")

    def test_a_standing_red_check_is_not_run_on_the_parent_again_for_each_stacked_merge(self):
        self.land("p")
        slanes.pm_run(self.p, self.repo)
        persistent = self.check("c1", self.LINT)
        shas =[self.land(n, behind=[persistent]) for n in "abc"]
        slanes.pm_run(self.p, self.repo)
        self.assertEqual([self.rec(s)["state"] for s in shas], ["inherited"] * 3)
        self.assertLess(self.ran().count("c1"), 12, "the parent's verdict is the previous merge's own, already known")

    def test_a_check_green_at_head_covers_a_merge_that_owes_only_it(self):
        c1, bad_check = self.check("c1"), self.check("c2", "test ! -e evil.txt")
        a = self.land("a", behind=[c1])
        x = self.land("x", behind=[bad_check], evil=True)
        slanes.pm_run(self.p, self.repo)
        self.assertTrue(self.rec(a).get("covered_by"), "c1 ran green at HEAD")
        self.assertEqual(self.ran().count("c1"), 1, "not again on a's own tree")
        self.assertEqual(self.rec(x)["state"], "kept")

    def test_a_behind_check_that_fails_once_and_passes_again_is_flaky_not_red(self):
        marker = os.path.join(self.tmp, "once")
        flaky = self.check("c1", f"test -e {marker} || {{ touch {marker}; exit 1; }}")
        c2 = self.check("c2")
        a = self.land("a", behind=[flaky, c2])
        slanes.pm_run(self.p, self.repo)
        r = self.rec(a)
        self.assertEqual(r["state"], "green")
        self.assertEqual(r["behind_flaky"], [flaky])
        self.assertEqual(self.ran(), ["suite", "c1", "c1", "c2"], "the retry in the same tree, then on with the rest")
        self.assertIn("flaky", self.fm("task", "show", self.tid).stdout)
        self.assertFalse(slanes.pm_full_passes(self.p), "an unstable check is no reusable release proof")

    def test_a_lost_tree_is_no_inherited_behind_check(self):
        # a run in a removed folder ends 127 every time: neither the retry nor the parent run may read it as a red
        a = self.land("a", behind=[self.check("c1")])
        with unittest.mock.patch.object(slanes, "_tree_lost", return_value=True):
            slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "pending", "nothing judged: the next pass runs it again")

    def test_the_recovery_words_name_the_check_not_the_suite(self):
        bad_check = self.check("c1", "test ! -e a.txt")
        sha = self.land("a", behind=[bad_check])
        slanes.pm_run(self.p, self.repo)
        with unittest.mock.patch("sampo.hitl.agent_session", return_value=""), \
                unittest.mock.patch.object(slanes.sys, "stdin", unittest.mock.Mock(isatty=lambda: True)):
            slanes.pm_revert_asked(self.p, self.repo, sha)  # a person took it back: its next round is told why
        text = slanes.recovery_after(self.p, c.find_brief(self.p, self.tid))
        self.assertIn("behind check", text)
        self.assertIn(slanes._pm_check_name(bad_check), text)
        self.assertNotIn("full suite went red", text)
        self.assertNotIn("fix the failing tests", text)

    def test_a_head_pass_narrowed_past_a_merge_does_not_cover_it_when_it_has_behind_checks(self):
        # the suite is red at HEAD (x): z and a precede it and the suite's red class is green on them, but the behind
        # checks never ran at HEAD, so a (which has one) is verified on its own tree; z (none) is covered
        os.environ["FM_POSTMERGE_RERUN"] = self.SUITE_RED
        self.addCleanup(os.environ.pop, "FM_POSTMERGE_RERUN", None)
        z = self.land("z")
        a = self.land("a", behind=[self.check("c1")])
        x, n = self.land("x", bad=True), self.land("n")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(z)["state"], "green")
        self.assertTrue(self.rec(z).get("covered_by"), "z has no behind check: the narrowed HEAD run covers it")
        self.assertEqual(self.rec(a)["state"], "green")
        self.assertFalse(self.rec(a).get("covered_by"), "a's behind check ran on a's own tree, not at HEAD")
        self.assertIn("c1", self.ran())
        self.assertEqual(self.rec(x)["state"], "kept")
        self.assertEqual(self.rec(n)["state"], "inherited", "x stays red on trunk below it")

    def changing_suite(self, at_head):
        # A live project without a native runner uses the current configured checks as its suite.
        os.environ.pop("FM_POSTMERGE_CMD", None)
        c.update_meta(self.p, train_mode="live", checks=["echo original"])
        sha = self.land("changed")
        calls = []

        def change(wt, cmd, *args, **kw):
            calls.append(cmd)
            c.update_meta(self.p, checks=["echo replacement"])
            return 0, "OK"

        with unittest.mock.patch.object(c, "run_command", side_effect=change):
            if at_head:
                result = slanes._pm_green_at(self.p, self.repo, sha, share=False)
            else:
                result = slanes.pm_verify(self.p, self.repo, sha)
        self.assertEqual(calls, ["( echo original )"])
        self.assertEqual(slanes.pm_full_passes(self.p), [], "the replacement command never ran")
        self.assertFalse(result)
        self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertFalse(c.ledger_events(self.p, ["lane_verified"]))

    def test_T_5083_merged_head_cannot_cover_a_suite_changed_while_running(self):
        self.changing_suite(at_head=True)

    def test_T_5083_individual_verify_cannot_cover_a_suite_changed_while_running(self):
        self.changing_suite(at_head=False)

    def test_T_5083_a_replaced_exact_override_still_owes_the_skipped_command(self):
        checks = self.joined()
        os.environ["FM_POSTMERGE_CMD"] = checks[0]
        sha = self.land("exact", behind=slanes.pm_owed(self.p, self.repo, checks))
        os.environ["FM_POSTMERGE_CMD"] = "echo replacement"
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertTrue(slanes.pm_verify(self.p, self.repo, sha))
        self.assertEqual([call.args[1] for call in run.call_args_list], ["echo replacement", *checks])
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["checks"], ["echo replacement", *checks])

    def test_T_5083_a_matching_override_pays_the_exact_check_only_once_at_head(self):
        checks = self.joined()
        os.environ["FM_POSTMERGE_CMD"] = checks[0]
        owed = slanes.pm_owed(self.p, self.repo, checks)
        a = self.land("one", behind=owed)
        b = self.land("two", behind=owed)
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(a)["behind"], checks)
        self.assertEqual([call.args[1] for call in run.call_args_list], checks)
        self.assertEqual([self.rec(s)["state"] for s in (a, b)], ["green", "green"])
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["checks"], checks)

    def test_T_5083_a_missing_suite_cannot_be_run_as_an_empty_success(self):
        sha = self.land("lost")
        os.environ.pop("FM_POSTMERGE_CMD", None)
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertFalse(slanes._pm_green_at(self.p, self.repo, sha, share=False))
            self.assertFalse(slanes.pm_verify(self.p, self.repo, sha))
        run.assert_not_called()
        self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertEqual(slanes.pm_full_passes(self.p), [])

    def test_T_5083_suite_change_during_an_extra_check_cannot_publish_head_coverage(self):
        cmd = "echo extra"
        sha = self.land("tail", behind=[cmd])
        proof, calls = {}, []

        def change(wt, command, *args, **kw):
            calls.append(command)
            if command == cmd:
                os.environ["FM_POSTMERGE_CMD"] = "echo replacement"
            return 0, "OK"

        with unittest.mock.patch.object(c, "run_command", side_effect=change):
            self.assertFalse(slanes._pm_green_at(self.p, self.repo, sha, share=False, behind=[cmd], checks_out=proof))
        self.assertEqual(calls, [self.suite, cmd])
        self.assertFalse(proof)
        self.assertEqual(slanes.pm_full_passes(self.p), [])

    def test_T_5083_a_stable_joined_suite_runs_once_and_receives_its_own_proof(self):
        os.environ.pop("FM_POSTMERGE_CMD", None)
        c.update_meta(self.p, train_mode="live", checks=["echo first", "echo second"])
        sha = self.land("stable")
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertTrue(slanes.pm_verify(self.p, self.repo, sha))
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[1], "( echo first ) && ( echo second )")
        self.assertEqual(self.rec(sha)["state"], "green")
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["checks"], [run.call_args.args[1], "echo first", "echo second"])

    def joined(self):
        os.environ.pop("FM_POSTMERGE_CMD", None)
        checks = ["echo front", "echo skipped"]
        c.update_meta(self.p, train_mode="live", checks=checks)
        return checks

    def override_join(self):
        checks = self.joined()
        os.environ["FM_POSTMERGE_CMD"] = slanes._pm_join(checks)
        sha = self.land("override", behind=slanes.pm_owed(self.p, self.repo, checks))
        return sha, checks

    def test_T_5083_a_replaced_join_override_still_owes_each_skipped_check(self):
        sha, checks = self.override_join()
        os.environ["FM_POSTMERGE_CMD"] = "echo replacement"
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertTrue(slanes.pm_verify(self.p, self.repo, sha))
        self.assertEqual([call.args[1] for call in run.call_args_list], ["echo replacement", *checks])
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["checks"], ["echo replacement", *checks])

    def test_T_5083_a_stable_join_override_pays_the_authorized_checks_once_at_head(self):
        sha, checks = self.override_join()
        second = self.land("second", behind=slanes.pm_owed(self.p, self.repo, checks))
        suite = os.environ["FM_POSTMERGE_CMD"]
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            slanes.pm_run(self.p, self.repo)
        self.assertEqual([call.args[1] for call in run.call_args_list], [suite])
        self.assertEqual([self.rec(s)["state"] for s in (sha, second)], ["green", "green"])
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["checks"], [suite, *checks])

    def test_T_5083_a_revoked_check_holds_even_a_matching_join_override(self):
        sha, checks = self.override_join()
        c.update_meta(self.p, checks=checks[:1])
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertFalse(slanes.pm_verify(self.p, self.repo, sha))
        run.assert_not_called()
        self.assertEqual(self.rec(sha)["state"], "unverified")
        self.assertEqual(self.rec(sha)["behind"], checks)
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_T_5083_live_join_retains_the_skipped_commands_when_configuration_changes(self):
        checks = self.joined()
        sha = self.land("old", behind=slanes.pm_owed(self.p, self.repo, checks))
        c.update_meta(self.p, checks=checks[:1])
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertFalse(slanes.pm_verify(self.p, self.repo, sha))
        run.assert_not_called()
        self.assertEqual(self.rec(sha)["state"], "unverified")
        self.assertEqual(self.rec(sha)["behind"], checks)
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_T_5083_a_joined_suite_alone_pays_for_a_skipped_subset_once(self):
        checks = self.joined()
        sha = self.land("one", behind=slanes.pm_owed(self.p, self.repo, checks[1:]))
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertTrue(slanes.pm_verify(self.p, self.repo, sha))
        suite = "( echo front ) && ( echo skipped )"
        self.assertEqual([call.args[1] for call in run.call_args_list], [suite])
        self.assertEqual(self.rec(sha)["state"], "green")
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["checks"], [suite, checks[1]])

    def test_T_5083_green_join_at_head_covers_the_recorded_debt_of_each_merge_once(self):
        checks = self.joined()
        a = self.land("one", behind=slanes.pm_owed(self.p, self.repo, checks))
        b = self.land("two", behind=checks[1:])  # earlier versions already recorded a skipped subset
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            slanes.pm_run(self.p, self.repo)
        suite = "( echo front ) && ( echo skipped )"
        self.assertEqual([call.args[1] for call in run.call_args_list], [suite])
        self.assertEqual([self.rec(s)["state"] for s in (a, b)], ["green", "green"])
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["checks"], [suite, *checks])

    def test_T_5083_a_revoked_join_member_prevents_head_coverage_and_reuse(self):
        checks = self.joined()
        a = self.land("one", behind=slanes.pm_owed(self.p, self.repo, checks))
        b = self.land("two", behind=checks[:1])
        c.update_meta(self.p, checks=checks[:1])
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            slanes.pm_run(self.p, self.repo)
        run.assert_not_called()
        self.assertEqual(self.rec(a)["state"], "unverified")
        self.assertEqual(self.rec(b)["state"], "pending")
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_T_5083_legacy_join_without_the_original_checks_cannot_get_suite_only_credit(self):
        self.joined()
        sha = self.land("legacy")
        old = self.rec(sha)
        old.pop("behind", None)
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), sha + ".json"), json.dumps(old))
        slanes._pm_cover(self.p, self.repo, [sha], sha)
        self.assertEqual(self.rec(sha), old)
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            slanes.pm_run(self.p, self.repo)
        run.assert_not_called()
        self.assertEqual(self.rec(sha)["state"], "unverified")

    def test_T_5083_coverage_cannot_sign_a_join_member_withdrawn_during_publication(self):
        checks = self.joined()
        sha = self.land("late", behind=checks[1:])
        before = self.rec(sha)
        c.update_meta(self.p, checks=checks[:1])
        slanes._pm_cover(self.p, self.repo, [sha], sha, ran=checks, snapshot={sha: before})
        self.assertEqual(self.rec(sha), before)
        self.assertFalse(c.ledger_events(self.p, ["lane_verified"]))

    def test_T_5083_an_unauthorized_join_member_stops_even_a_subset_before_dispatch(self):
        from sampo import cli
        checks = self.joined()
        sha = self.land("blocked", behind=checks[1:])

        def guard(p, b, cmd):
            if cmd == checks[0]:
                raise c.PolicyError("withdrawn")

        with unittest.mock.patch.object(cli, "guard_stored", side_effect=guard), \
                unittest.mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            self.assertFalse(slanes._pm_green_at(self.p, self.repo, sha, share=False, behind=checks[1:]))
            self.assertFalse(slanes.pm_verify(self.p, self.repo, sha))
        run.assert_not_called()
        self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_T_5083_a_join_does_not_replace_a_check_requiring_its_own_test_report(self):
        os.environ.pop("FM_POSTMERGE_CMD", None)
        cmd = "claude plugin test mods/demo"
        c.update_meta(self.p, train_mode="live", checks=["echo front", cmd])
        sha = self.land("plugin", behind=[cmd])
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "no report")) as run:
            self.assertFalse(slanes._pm_green_at(self.p, self.repo, sha, share=False, behind=[cmd]))
        self.assertEqual(run.call_args.args[1], cmd)
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_changed_config_blocks_execution_even_if_a_row_still_names_the_command(self):
        s = self.land("a", behind=[self.check("stale")])
        c.update_meta(self.p, checks=[])
        slanes.pm_run(self.p, self.repo)
        self.assertNotIn("stale", self.ran())
        self.assertEqual(self.rec(s)["state"], "unverified")

    def test_revoked_while_suite_runs_is_neither_run_nor_credited(self):
        cmd = self.check("revoked")
        head = self.land("a", behind=[cmd])
        calls = []
        def run(wt, command, *args, **kwargs):
            calls.append(command)
            c.update_meta(self.p, checks=[])
            return 0, "OK"
        with unittest.mock.patch.object(c, "run_command", side_effect=run):
            self.assertFalse(slanes._pm_green_at(self.p, self.repo, head, share=False, behind=[cmd]))
        self.assertEqual(calls, [self.suite])
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_revoked_during_the_last_check_cannot_be_credited_or_reverted(self):
        cmd = self.check("stale")
        head = self.land("a", behind=[cmd])
        for rc in (0, 1):
            c.update_meta(self.p, checks=[cmd])
            def run(wt, command, *args, **kwargs):
                if command == cmd:
                    c.update_meta(self.p, checks=[])
                    return rc, "error: this command was withdrawn"
                return 0, "OK"
            proof = {}
            with self.subTest(rc=rc), unittest.mock.patch.object(c, "run_command", side_effect=run):
                self.assertFalse(slanes._pm_green_at(self.p, self.repo, head, share=False, behind=[cmd], checks_out=proof))
                self.assertEqual(proof["failed"][:2], (cmd, 124))
                self.assertFalse(proof["passed"])
                self.assertFalse(slanes.pm_full_passes(self.p))

    def strict_sources(self):
        from pathlib import Path
        root = Path(self.repo)
        for marker in ("run.require-proof", "run.integration-branch"):
            (Path(self.p.dir) / marker).touch()
        lib = root / "plugin/lib/sampo"
        lib.mkdir(parents=True)
        (root / "plugin/hooks").mkdir()
        (root / "plugin/hooks/hook").touch()
        (lib / "lanes.py").write_text("raise AssertionError('build imported the source')\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "candidate sources")
        return lib

    def test_clean_diagnostics_rebuild_bytecode_from_each_candidate_without_imports(self):
        import importlib.util
        lib = self.strict_sources()
        # _live_smoke runs compileall under python -I, ignoring the runner's PYTHONPYCACHEPREFIX and optimization.
        name = os.path.basename(importlib.util.cache_from_source(str(lib / "lanes.py"), optimization=""))
        pyc = lib / "__pycache__" / name
        cmds = ["echo first", "echo second"]
        seen = []
        def run(wt, cmd, *args, **kwargs):
            self.assertEqual(wt, self.repo)
            self.assertTrue(pyc.is_file())
            self.assertEqual(pyc.read_bytes()[:4], importlib.util.MAGIC_NUMBER)
            seen.append(cmd)
            pyc.write_bytes(b"left by one check")
            return 0, "ok"
        c.update_meta(self.p, checks=cmds)
        with unittest.mock.patch.object(c, "run_command", side_effect=run):
            self.assertEqual(slanes._pm_behind_run(self.p, self.repo, cmds), (cmds, None))
        self.assertEqual(seen, cmds)

    def test_candidate_build_refreshes_stat_data_but_keeps_staged_reconstruction(self):
        lib = self.strict_sources()
        # A reconstructed tree can legitimately differ from HEAD.
        (lib / "extra.py").write_text("value = 1\n")
        self.git("add", "plugin")
        expected = slanes._git(self.repo, "write-tree").stdout
        with unittest.mock.patch.object(slanes, "_git", wraps=slanes._git) as git:
            self.assertEqual(slanes._pm_build_checks(self.p, self.repo), "")
        self.assertEqual(slanes._git(self.repo, "write-tree").stdout, expected)
        self.assertTrue(any(call.args[-2:] == ("update-index", "--refresh") for call in git.call_args_list))

    def test_a_write_during_the_syntax_build_blocks_the_check_and_preserves_the_edit(self):
        from sampo import train
        lib = self.strict_sources()
        cmd = "echo allowed"
        c.update_meta(self.p, checks=[cmd])
        def change(wt):
            (lib / "lanes.py").write_text("changed = True\n")
            return ""
        with unittest.mock.patch.object(train, "_live_smoke", side_effect=change), \
                unittest.mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            passed, failed = slanes._pm_behind_run(self.p, self.repo, [cmd])
            self.assertFalse(passed)
            self.assertIsNotNone(failed)
            self.assertEqual(failed[:2], (cmd, 124))
            run.assert_not_called()
        self.assertEqual((lib / "lanes.py").read_text(), "changed = True\n")

    def test_replacing_the_staged_tree_during_the_build_cannot_refresh_it_into_acceptance(self):
        from sampo import train
        lib = self.strict_sources()
        def replace(wt):
            (lib / "extra.py").write_text("changed = True\n")
            self.git("add", "plugin")
            return ""
        with unittest.mock.patch.object(train, "_live_smoke", side_effect=replace):
            self.assertIn("index changed", slanes._pm_build_checks(self.p, self.repo))

    def test_strict_build_needs_clean_inputs_and_still_authorized_checks(self):
        from sampo import train
        lib = self.strict_sources()
        cmd = "echo allowed"
        c.update_meta(self.p, checks=[cmd])
        with unittest.mock.patch.object(c, "run_command") as run:
            stray = lib / "extra.py"
            stray.touch()
            self.assertIn("unclean", slanes._pm_behind_run(self.p, self.repo, [cmd])[1][2])
            stray.unlink()
            def revoke(wt):
                c.update_meta(self.p, checks=[])
                return ""
            with unittest.mock.patch.object(train, "_live_smoke", side_effect=revoke):
                self.assertIn("withdrawn", slanes._pm_behind_run(self.p, self.repo, [cmd])[1][2])
            run.assert_not_called()

    def test_failed_or_unsafe_isolated_build_cannot_produce_a_verdict(self):
        lib = self.strict_sources()
        cmd = "echo never"
        c.update_meta(self.p, checks=[cmd])
        with unittest.mock.patch.object(c, "run_command", return_value=(0, "ok")) as run:
            (lib / "__pycache__").symlink_to(self.tmp)
            self.git("add", "-f", "plugin")
            self.assertEqual(slanes._pm_behind_run(self.p, self.repo, [cmd])[1][:2], (cmd, 124))
            (lib / "__pycache__").unlink()
            (lib / "broken.py").write_text("if :\n")
            self.git("add", "-A", "plugin")
            self.assertEqual(slanes._pm_behind_run(self.p, self.repo, [cmd])[1][:2], (cmd, 124))
            run.assert_not_called()

    def test_missing_diagnostic_inputs_hold_before_allocating_the_suite(self):
        from pathlib import Path
        import re
        from sampo import cost, replay
        profile = self.safe_config_dir()
        config = Path(profile)
        baseline = Path(self.tmp) / "guard-replay.json"
        head = self.git("rev-parse", "HEAD")
        patch = unittest.mock.patch
        with (patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": profile}),
              patch.object(slanes, "_pm_strict_landing", return_value=True),
              patch.object(slanes, "_pm_authorized", return_value=True),
              patch.object(c, "PLUGIN_ROOT", str(Path(self.repo) / "plugin")),
              patch.object(cost, "always_loaded_bars", return_value={"claude_md": 200, "memory_index": 200}),
              patch.object(replay, "_baseline_path", return_value=str(baseline)),
              patch.object(slanes, "verify_scratch", side_effect=AssertionError("the full probe was started")),
              patch.object(slanes, "pm_full_pass") as credit):
            def held(cmd, why):
                seen = {}
                self.assertFalse(slanes._pm_green_at(self.p, self.repo, head, behind=[cmd],
                                                     checks_out=seen, share=False))
                self.assertEqual(seen["passed"], [])
                self.assertEqual(seen["failed"][:2], (cmd, 124))
                self.assertIn(why, seen["failed"][2])
                self.assertNotIn(str(config), seen["failed"][2])
                credit.assert_not_called()
            held("fm doctor", "CLAUDE.md")
            (config / "CLAUDE.md").write_text("test policy")
            held("sampo doctor", "MEMORY.md")
            index = config / "projects" / re.sub("[^A-Za-z0-9]", "-", self.repo) / "memory" / "MEMORY.md"
            index.parent.mkdir(parents=True)
            index.write_text("test index")
            held("fm replay", "guard-replay.json")
            baseline.write_text(json.dumps({"at": "2026-10-09T16:02:40Z", "verdicts": {"old": "allow"}}))
            held("sampo replay", "session")
            (index.parent / "session.jsonl").write_text("{}\n")
            # Having files permits the probe. It supplies no credit in place of running the command.
            with self.assertRaisesRegex(AssertionError, "full probe"):
                slanes._pm_green_at(self.p, self.repo, head, behind=["fm doctor", "fm replay"], share=False)
            credit.assert_not_called()

    def test_sampo_diagnostics_must_use_the_candidate_and_return_complete_evidence(self):
        from pathlib import Path
        root = Path(self.repo)
        lib = root / "plugin/lib/sampo"
        lib.mkdir(parents=True)
        (lib / "lanes.py").touch()
        binary = root / "plugin/bin/fm"
        binary.parent.mkdir()
        binary.touch(mode=0o700)
        empty_override = unittest.mock.patch.dict(os.environ, {"FOREMAN_GUARD_CASES": "", "SAMPO_GUARD_CASES": ""})
        empty_override.start()
        self.addCleanup(empty_override.stop)
        c.update_meta(self.p, checks=["fm replay", "fm doctor"])
        replay = ("Guard replay: 2 real commands from the last 14 days of sessions (0.1 s) · baseline 2026-10-09T16:02:40Z\n"
                  "  0 newly blocked (likely false positives)\n"
                  "  0 newly allowed (possible bypasses)\n"
                  "  1 new to the corpus\n"
                  "  guard cases: 131 labelled, 0 drifted\n")
        doctor = "fm doctor: OK (84 pass, 17 warn, 0 fail)\n"
        for verb, out, ok in [
                ("doctor", doctor, True), ("doctor", "OK", False), ("doctor", doctor.replace("84", "0"), False),
                ("replay", replay, True), ("replay", replay.replace("1 new", "2 new"), False),
                ("replay", replay.replace("2 real", "0 real"), False),
                ("replay", replay.replace("2026-10-09T16:02:40Z", "none yet"), False),
                ("replay", replay.replace("0 drifted", "1 drifted"), False),
                ("replay", replay.replace("131 labelled", "0 labelled"), False)]:
            cmd = "fm " + verb
            with self.subTest(verb=verb, out=out), unittest.mock.patch.object(c, "run_command", return_value=(0, out)) as run:
                passed, failure = slanes._pm_behind_run(self.p, self.repo, [cmd])
                self.assertEqual(run.call_args.args[1], "./plugin/bin/" + cmd)
                self.assertEqual(passed, [cmd] if ok else [])
                self.assertEqual(failure and failure[:2], None if ok else (cmd, 124))

        with unittest.mock.patch.object(c, "run_command") as run:
            with unittest.mock.patch.dict(os.environ, {"FOREMAN_GUARD_CASES": "test.jsonl"}):
                self.assertEqual(slanes._pm_behind_run(self.p, self.repo, ["fm replay"])[1][1], 124)
            binary.unlink()
            self.assertEqual(slanes._pm_behind_run(self.p, self.repo, ["fm doctor"])[1][1], 124)
            run.assert_not_called()

    def test_suite_only_receipt_or_ship_cannot_clear_other_obligations(self):
        cmd = self.check("lint")
        s = self.land("a", behind=[cmd])
        slanes.pm_full_pass(self.p, self.repo, s, self.suite)
        slanes.pm_ship_settle(self.p, self.repo, s, 0, "")
        self.assertEqual(self.rec(s)["state"], "pending")
        slanes.pm_run(self.p, self.repo)
        self.assertIn("lint", self.ran())
        self.assertEqual(self.rec(s)["state"], "green")

    def test_a_successful_retry_cannot_leave_a_false_pass_for_the_next_check(self):
        marker = os.path.join(self.tmp, "once")
        first = self.check("writer", f"test -e {marker} || {{ touch {marker}; exit 1; }}; echo ok > fake.result")
        second = self.check("reader", "test ! -e a.txt || test -f fake.result")
        sha = self.land("a", behind=[first, second])
        slanes.pm_verify(self.p, self.repo, sha)
        self.assertEqual(self.rec(sha)["state"], "kept")
        self.assertEqual(self.rec(sha)["behind_red"], second)
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_a_successful_retry_cannot_make_a_good_sibling_look_flaky(self):
        marker = os.path.join(self.tmp, "once")
        first = self.check("writer", f"test -e {marker} || {{ touch {marker}; exit 1; }}; echo wrong > a.txt")
        second = self.check("reader", "test \"$(cat a.txt)\" = a")
        sha = self.land("a", behind=[first, second])
        slanes.pm_verify(self.p, self.repo, sha)
        self.assertEqual(self.rec(sha)["state"], "green")
        self.assertEqual(self.rec(sha)["behind_flaky"], [first])
        self.assertEqual(self.ran(), ["suite", "writer", "writer", "reader"])
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_failed_restore_after_a_retry_keeps_the_merge_pending(self):
        marker = os.path.join(self.tmp, "once")
        first = self.check("writer", f"test -e {marker} || {{ touch {marker}; exit 1; }}")
        sha = self.land("a", behind=[first, self.check("reader")])
        with self.reset_fails(lambda rev: self.ran().count("writer") == 2):
            slanes.pm_verify(self.p, self.repo, sha)
        self.assertNotIn("reader", self.ran())
        self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertEqual(self.git("rev-parse", "HEAD"), sha)
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_a_cached_parent_failure_still_requires_a_clean_tree_for_later_checks(self):
        parent = self.land("p")
        slanes.pm_run(self.p, self.repo)
        first = self.check("writer", "touch fake.result; echo 'error: inherited'; exit 1")
        second = self.check("reader", "test ! -e a.txt || test -f fake.result")
        sha = self.land("a", behind=[first, second])
        known = {(self.repo, first, parent): ["error: inherited"]}
        slanes.pm_verify(self.p, self.repo, sha, verdicts=known)
        self.assertEqual(self.rec(sha)["state"], "kept")
        self.assertEqual(self.rec(sha)["behind_red"], second)
        self.assertEqual(self.ran().count("writer"), 2, "a cached parent verdict does not rerun on the parent")

    def test_one_check_cannot_leave_a_false_pass_for_its_sibling(self):
        make = self.check("writer", "echo x > fake.result")
        other = self.check("reader", "test ! -e a.txt || test -f fake.result")
        a = self.land("a", behind=[make, other])
        slanes.pm_verify(self.p, self.repo, a)
        self.assertEqual(self.rec(a)["state"], "kept")
        self.assertFalse(slanes.pm_full_passes(self.p))

    def test_a_second_run_settles_nothing_twice(self):
        self.land("a", behind=[self.check("c1")])
        slanes.pm_run(self.p, self.repo)
        before = self.ran()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), before)

    def test_a_behind_check_probe_takes_the_capped_load_allowance(self):  # T-14980
        # at load 40 the probe's allowance was load_scaled alone (10 h); the reruns' cap (3x the base) bounds it too
        with unittest.mock.patch.object(c, "load_scaled", lambda t: t * 1000):
            self.assertEqual(slanes._pm_limit(3600), 3 * 3600)
            self.assertEqual(slanes._pm_limit(900), 3 * 900)
