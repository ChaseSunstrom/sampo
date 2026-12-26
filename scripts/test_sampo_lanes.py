import json
import pathlib
import subprocess
import tempfile
import unittest

from sampo_lanes import census


class LaneReview(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = pathlib.Path(work.name)
        self.git("init", "-q", "--initial-branch=foreman/build")
        self.commit("code", "start")
        self.base = self.git("rev-parse", "HEAD")
        self.git("switch", "-qc", "generated-123")
        self.commit("code", "lane")
        self.tip = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "foreman/build")
        self.task = dict(id="T-42", lane="/absent/checkout", lane_branch="generated-123", base=self.base,
                         status="active", worker_proc="private")
        self.commit("other", "trunk")

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=fixture", "-c", "user.email=f@localhost",
                                        "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", *args],
                                       cwd=self.root, text=True).strip()

    def commit(self, name, value):
        (self.root / name).write_text(value)
        self.git("add", name)
        self.git("commit", "-qm", value)

    def review(self, **kw):
        result = census(self.root, [self.task], **kw)
        self.assertNotIn("private", json.dumps(result))
        self.assertNotIn("/absent/", json.dumps(result))
        return result["tasks"]["T-42"]

    def test_replay_scan_requires_the_whole_series_and_keeps_unmerged_work_visible(self):
        from sampo_lanes import replay_census
        self.git("cherry-pick", self.tip)
        equivalent = self.git("rev-parse", "HEAD")
        self.git("branch", "alias", self.tip)
        self.git("switch", "-qc", "partial", self.tip)
        self.commit("extra", "private")
        self.git("switch", "-q", "foreman/build")
        self.commit("code", "start")
        before = self.git("count-objects", "-v")
        report = replay_census(self.root)
        self.assertEqual(report["unmerged"], 3)
        self.assertEqual(report["exact_refs"], 2)
        self.assertEqual(report["series"], [dict(tip=self.tip, aliases=2, checked_out=False,
                                                pairs=[[self.tip, equivalent]])])
        self.assertNotIn("private", json.dumps(report))
        self.assertTrue(report["history_only"])
        self.assertEqual(self.git("count-objects", "-v"), before)
        self.assertEqual(self.review(days=0)["verdict"], "MODERNIZE")

    def test_replay_scan_orders_multiple_changes_and_flags_a_checkout(self):
        from sampo_lanes import replay_census
        self.git("switch", "-q", "generated-123")
        self.commit("file with spaces\nand a newline ", "change")
        child = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "foreman/build")
        self.git("cherry-pick", self.tip, child)
        self.git("switch", "-q", "generated-123")
        series = replay_census(self.root)["series"]
        self.assertEqual(len(series), 1)
        self.assertTrue(series[0]["checked_out"])
        self.assertEqual([a for a, b in series[0]["pairs"]], [self.tip, child])
        with self.assertRaises(ValueError):
            replay_census(self.root, build="--all")

    def test_replay_scan_rejects_empty_or_ambiguous_history(self):
        from sampo_lanes import replay_census
        self.git("cherry-pick", self.tip)
        self.commit("code", "start")
        self.git("cherry-pick", self.tip)
        self.assertFalse(replay_census(self.root)["series"])
        self.git("switch", "-q", "generated-123")
        self.git("commit", "--allow-empty", "-qm", "empty")
        self.assertFalse(replay_census(self.root)["series"])

    def test_replay_scan_rejects_same_text_different_path_and_reverse_order(self):
        from sampo_lanes import replay_census
        self.commit("different", "lane")
        self.assertFalse(replay_census(self.root)["series"])
        self.git("switch", "-q", "generated-123")
        self.commit("extra", "second")
        self.git("switch", "-q", "foreman/build")
        self.commit("extra", "second")
        self.git("cherry-pick", self.tip)
        self.assertFalse(replay_census(self.root)["series"])

    def test_contract_scan_names_only_reachable_task_refs_and_suppresses_subjects(self):
        from sampo_flow import merged_task_refs
        self.git("branch", "foreman/T-1", self.tip)
        self.commit("extra", "T-2: private")
        tip = self.git("rev-parse", "HEAD")
        self.git("branch", "foreman/T-2")
        self.git("branch", "fix/T-3")
        self.commit("extra", "Revert subject (T-4)")
        self.git("branch", "foreman/T-4")
        old = self.git("count-objects", "-v")
        self.assertEqual(merged_task_refs(self.root),
                         {"foreman/T-2": (tip, True), "fix/T-3": (tip, False),
                          "foreman/T-4": (self.git("rev-parse", "HEAD"), False)})
        self.assertEqual(self.git("count-objects", "-v"), old)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_uses_recorded_branch_and_observes_drift_without_writing_objects(self):
        old = self.git("count-objects", "-v")
        self.assertEqual(self.review()["verdict"], "FRESH")
        row = self.review(behind=1)
        self.assertEqual((row["verdict"], row["behind"], row["net"]), ("MODERNIZE", 1, 1))
        self.assertTrue(row["worker_recorded"])
        self.assertEqual(self.git("count-objects", "-v"), old)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("rev-parse", "generated-123"), self.tip)

    def test_conflict_and_already_applied_patch(self):
        self.commit("code", "clash")
        self.assertEqual(self.review(days=0)["verdict"], "REWORK")
        self.commit("code", "lane")
        self.assertEqual(self.review(days=0)["verdict"], "CLOSE")

    def snapshot(self, tid="T-42"):
        self.git("switch", "-q", "--detach", self.tip)
        self.commit("unsaved", "Sampo snapshot before: restart: " + tid)
        snap = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/foreman/snapshots/" + snap[:10], snap)
        self.git("switch", "-q", "foreman/build")
        return snap

    def test_a_merged_tip_does_not_hide_the_snapshot_of_uncommitted_work(self):
        snap = self.snapshot()
        self.git("merge", "--no-ff", "-qm", "merged only the test", "generated-123")
        before = self.git("count-objects", "-v")
        item = self.review(days=0)
        self.assertEqual(item["verdict"], "REVIEW")
        self.assertEqual(item["saved"], [{"commit": snap, "paths": 1, "different": 1}])
        self.assertNotIn("unsaved", json.dumps(item))
        self.assertEqual(self.git("count-objects", "-v"), before)
        self.commit("unsaved", "Sampo snapshot before: restart: T-42")
        self.assertEqual(self.review(days=0)["verdict"], "CLOSE")

    def test_a_snapshot_for_another_task_or_tip_does_not_attach(self):
        self.snapshot("T-123")
        self.git("merge", "--no-ff", "-qm", "merged", "generated-123")
        self.assertEqual(self.review(days=0)["verdict"], "CLOSE")
        self.snapshot()
        self.git("branch", "-f", "generated-123", "HEAD")
        self.assertNotIn("saved", self.review(days=0))

    def test_clean_trial_touching_a_sealed_fixture_is_review_only(self):
        for name in ("guard_cases.jsonl", "guard_allow.jsonl"):
            self.git("switch", "-q", "generated-123")
            path = "plugin/tests/fixtures/" + name
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            self.commit(path, "guard")
            self.git("switch", "-q", "foreman/build")
            item = self.review(days=0)
            self.assertEqual((item["merge"], item["verdict"]), ("clean", "REVIEW"))
            self.assertEqual(item["review_flags"], ["sealed_fixture"])
            self.assertEqual(self.reconciled()["review_flags"], item["review_flags"])

    def test_a_reverted_trunk_sync_followed_by_a_clean_edit_requires_review(self):
        self.git("switch", "-q", "generated-123")
        self.git("merge", "--no-ff", "-qm", "private sync", "foreman/build")
        self.git("revert", "-m", "1", "--no-edit", "HEAD")
        self.commit("next", "more")
        self.git("switch", "-q", "foreman/build")
        before = self.git("count-objects", "-v")
        item = self.review(days=0)
        self.assertEqual((item["merge"], item["verdict"]), ("clean", "REVIEW"))
        self.assertEqual(item["review_flags"], ["revert_message"])
        self.assertEqual(self.reconciled()["review_flags"], item["review_flags"])
        self.assertEqual(self.git("count-objects", "-v"), before)

    def test_trunk_revert_and_fixture_outside_the_net_change_do_not_hold_a_clean_edit(self):
        self.git("switch", "-q", "generated-123")
        path = "plugin/tests/fixtures/guard_cases.jsonl"
        (self.root / path).parent.mkdir(parents=True)
        self.commit(path, "guard")
        self.git("switch", "-q", "foreman/build")
        self.git("revert", "--no-edit", "HEAD")
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        self.commit(path, "guard")
        item = self.review(days=0)
        self.assertEqual(item["verdict"], "MODERNIZE")
        self.assertFalse(item.get("review_flags"))

    def review_returns(self, *tasks):
        from sampo_lanes import returned_review
        index = self.root / ".git" / "open.json"
        index.write_text(json.dumps({"e": {str(i): [0, 0, 0, t] for i, t in enumerate(tasks)}}))
        report = returned_review(self.root, index)
        self.assertNotIn("private", json.dumps(report))
        self.assertNotIn("/absent/", json.dumps(report))
        return report

    def test_targeted_returns_keep_a_missing_checkout_and_skip_unrelated_lanes(self):
        from unittest import mock
        import sampo_lanes
        tasks = []
        for i in range(1, 8):
            branch = f"foreman/T-{i}"
            self.git("branch", branch, self.tip)
            tasks.append(dict(self.task, id=f"T-{i}", lane_branch=branch, returned_tip=self.tip))
        tasks[1].pop("lane")
        tasks[2]["returned_tip"] = self.base
        tasks[3]["accepted_tip"] = self.tip
        tasks[4]["changes_asked"] = "private"
        tasks[5]["lane_branch"] = "different"
        with mock.patch.object(sampo_lanes, "census", wraps=census) as trial:
            report = self.review_returns(*tasks, tasks[6])
        self.assertEqual(set(report["tasks"]), {"T-1", "T-2"})
        self.assertEqual(report["return_markers"], {"T-2": ["no_checkout_record"]})
        self.assertEqual(report["tasks"]["T-2"]["reason"], "no recorded checkout")
        self.assertEqual(report["tasks"]["T-2"]["verdict"], "REVIEW")
        self.assertEqual(trial.call_count, 1)
        self.assertTrue(trial.call_args.kwargs["bound_only"])
        self.assertEqual([r["id"] for r in trial.call_args.args[1]], ["T-1"])
        self.assertTrue(report["recommendations_only"])

    def test_exact_worker_branch_returns_join_the_same_review_without_leaking_names(self):
        good = dict(self.task, returned_tip=self.tip, builder_returned=True)
        report = self.review_returns(good)
        self.assertEqual(set(report["tasks"]), {"T-42"})
        self.assertEqual(report["tasks"]["T-42"]["tip"], self.tip)
        self.assertEqual(report["unmerged"], 0, "the traditional foreman/T-* count stays separate")
        self.assertEqual(report["bound_unmerged"], {"returned": 1})
        self.assertTrue(report["recommendations_only"])
        self.assertNotIn(self.task["lane_branch"], json.dumps(report))
        for fields in (dict(returned_tip=self.base), dict(changes_asked="revise"), dict(accepted_tip=self.tip),
                       dict(lane_branch="unrelated"), dict(builder_returned=False)):
            with self.subTest(fields=fields):
                self.assertFalse(self.review_returns(dict(good, **fields))["tasks"])
        self.assertFalse(self.review_returns(good, dict(good, id="T-43"))["tasks"])

    def test_one_task_cannot_claim_another_tasks_named_branch(self):
        for family in ("foreman", "fix"):
            branch = family + "/T-44"
            self.git("branch", branch, self.tip)
            owner = dict(self.task, returned_tip=self.tip, lane_branch=branch, builder_returned=True)
            for extra in ({}, {"accepted_tip": self.tip}):
                with self.subTest(family=family, fields=list(extra)):
                    report = self.review_returns(dict(owner, **extra))
                    self.assertFalse(report["tasks"])
                    self.assertEqual(report["bound_unmerged"], {"mismatched_owner": 1})

    def test_multiple_claims_on_a_conventional_branch_prevent_a_return_trial(self):
        branch = "foreman/T-42"
        self.git("branch", branch, self.tip)
        good = dict(self.task, returned_tip=self.tip, lane_branch=branch, builder_returned=True)
        report = self.review_returns(good, dict(good, id="T-44"))
        self.assertFalse(report["tasks"])
        self.assertEqual(report["bound_unmerged"], {"ambiguous": 1})

    def test_return_review_discards_results_if_a_tip_or_the_index_moves(self):
        from unittest import mock
        branch = "foreman/T-42"
        self.git("branch", branch, self.tip)
        task = dict(self.task, lane_branch=branch, returned_tip=self.tip)

        def moved(*a, **kw):
            trial = census(*a, **kw)
            if move_tip:
                self.git("branch", "-f", branch, "HEAD")
            else:
                (self.root / ".git" / "open.json").write_text("{}")
            return trial

        for move_tip in (False, True):
            with mock.patch("sampo_lanes.census", side_effect=moved):
                report = self.review_returns(task)
            self.assertTrue(report["changed"])
            self.assertNotIn("tasks", report)

    def test_returned_conflicts_group_shared_files_once_without_disclosing_paths(self):
        self.git("switch", "-qc", "foreman/T-1", self.base)
        self.commit("private file", "first")
        self.git("switch", "-qc", "foreman/T-2", self.base)
        self.commit("private file", "second")
        self.git("switch", "-qc", "foreman/T-3", self.base)
        self.commit("private file two", "third")
        self.git("switch", "-q", "foreman/build")
        self.commit("private file", "trunk one")
        self.commit("private file two", "trunk two")
        tasks = [dict(self.task, id=f"T-{i}", lane_branch=f"foreman/T-{i}",
                      returned_tip=self.git("rev-parse", f"foreman/T-{i}")) for i in range(1, 4)]
        report = self.review_returns(*tasks)
        plan = report["conflict_review"]
        self.assertEqual((plan["occurrences"], plan["distinct_paths"]), (3, 2))
        self.assertEqual(plan["shared"], [{"tasks": ["T-1", "T-2"], "paths": 1}])
        self.assertEqual(plan["rounds"], [["T-1", "T-3"], ["T-2"]])
        self.assertEqual(plan, self.review_returns(*reversed(tasks))["conflict_review"])
        self.assertEqual(report["verdicts"], {"REWORK": 3})

    def test_reverted_merge_is_not_a_close(self):
        self.git("merge", "--no-ff", "-qm", "merged", "generated-123")
        self.assertEqual(self.review(days=0)["verdict"], "CLOSE")
        self.git("revert", "--no-edit", "-m", "1", "HEAD")
        self.assertEqual(self.review(days=0)["verdict"], "REWORK")

    def test_followup_edit_to_merged_path_is_not_a_revert(self):
        self.git("merge", "--no-ff", "-qm", "merged", "generated-123")
        self.commit("code", "lane plus follow-up")
        self.assertEqual(self.review(days=0)["verdict"], "REVIEW")

    def test_a_task_based_at_its_tip_exposes_the_longer_first_parent_range(self):
        self.git("switch", "-q", "generated-123")
        self.commit("more", "private detail")
        last = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "foreman/build")
        self.commit("code", "clash")
        self.task["base"] = last
        result = self.review(days=0)
        self.assertEqual(result["verdict"], "REWORK")
        self.assertEqual(result["earlier_work"],
                         dict(first_parent_base=self.base, commits=2, through_checkpoint=2))
        self.task["base"] = self.tip
        resumed = self.review(days=0)
        self.assertEqual(resumed["earlier_work"],
                         dict(first_parent_base=self.base, commits=2, through_checkpoint=1))
        self.assertEqual(resumed["verdict"], result["verdict"])
        self.task["base"] = self.base
        self.assertNotIn("earlier_work", self.review(days=0))

    def test_empty_recorded_range_never_creates_a_close_or_overwrites_the_recorded_base(self):
        self.commit("code", "lane")
        self.task["base"] = self.tip
        result = self.review(days=0)
        self.assertEqual((result["verdict"], result["reason"]), ("REVIEW", "no committed lane change"))
        self.assertEqual(result["earlier_work"]["first_parent_base"], self.base)
        self.assertEqual(self.task["base"], self.tip)
        self.git("merge", "--no-ff", "-qm", "merged", "generated-123")
        self.assertNotIn("earlier_work", self.review(days=0))

    def test_earlier_work_is_bounded_cached_and_silent_when_history_is_inconclusive(self):
        from unittest.mock import Mock
        from sampo_lanes import _earlier_work
        git = Mock(return_value=(0, (self.tip + "\n" + self.base + "\n").encode()))
        cache = {}
        for _ in range(2):
            self.assertIsNone(_earlier_work(git, set(), self.tip, self.tip, cache))
        git.assert_called_once_with("rev-list", "--first-parent", "--max-count=257", self.tip, "--")
        git.side_effect = ValueError("missing object")
        self.assertIsNone(_earlier_work(git, {self.base}, self.tip, self.tip, {}))
        self.assertIsNone(_earlier_work(git, {self.base}, self.tip, [], {}))
        self.assertEqual(git.call_count, 2)

    def test_missing_refs_and_unrelated_bases_never_count_as_equivalent(self):
        self.task["base"] = self.git("rev-parse", "HEAD")
        self.assertEqual(self.review(days=0)["verdict"], "REVIEW")
        self.task["lane_branch"] = "absent"
        self.assertEqual(self.review(days=0)["verdict"], "REVIEW")
        self.assertEqual(census(self.root, [], days=0)["unmerged"]["count"], 1)

    def test_duplicate_names_count_as_refs_but_share_one_equivalence_result(self):
        self.git("branch", "second-alias", self.tip)
        self.commit("code", "lane")
        result = census(self.root, [])
        self.assertEqual(result["unmerged"]["equivalent"], 2)
        self.assertEqual(result["equivalent_tips"], [self.tip])

    def test_distinct_names_for_one_task_commit_do_not_warrant_two_closures(self):
        self.git("branch", "alternate", self.tip)
        self.commit("code", "lane")
        tasks = [self.task, dict(self.task, id="T-43", lane_branch="alternate")]
        result = census(self.root, tasks, days=0)
        self.assertEqual([r["verdict"] for r in result["tasks"].values()], ["REVIEW", "REVIEW"])
        self.assertEqual(result["pending_tips"][self.tip]["tasks"], ["T-42", "T-43"])

    def test_pending_tip_aggregates_occupied_aliases_without_exposing_private_paths(self):
        self.git("branch", "private-alias", self.tip)
        self.git("worktree", "add", "-q", "private-dir", "private-alias")
        report = census(self.root, [self.task])
        self.assertEqual(list(report["pending_tips"]), [self.tip])
        row = report["pending_tips"][self.tip]
        self.assertEqual((row["merge"], row["refs"], row["occupied"], row["tasks"]), ("clean", 2, 1, ["T-42"]))
        self.assertNotIn("private", json.dumps(report))
        self.assertNotIn(str(self.root), json.dumps(report))

    def test_a_shared_branch_does_not_give_multiple_tasks_closure(self):
        tasks = [self.task, dict(self.task, id="T-43")]
        results = census(self.root, tasks, days=0)
        self.assertEqual(results["unmerged"]["count"], 1)
        self.assertEqual([r["verdict"] for r in results["tasks"].values()], ["REVIEW", "REVIEW"])

    def test_runner_review_uses_only_registered_task_commits_and_never_executes_them(self):
        from sampo_lanes import runner_census
        import shutil
        lanes = self.root.with_name(self.root.name + ".lanes")
        lanes.mkdir()
        self.addCleanup(shutil.rmtree, lanes)

        def lane(task):
            self.git("worktree", "add", "--detach", "-q", str(lanes / task), "HEAD")

        lane("T-1")  # missing runner
        rel = "plugin/tests/run.py"
        (self.root / rel).parent.mkdir(parents=True)
        self.commit(rel, "STATE = '.sampo/'\nprint(STATE)\nraise RuntimeError('private')\n")
        lane("T-2")
        lane("T-3")
        lane("ignore")
        (lanes / "T-2" / rel).write_text("local edit")
        self.commit(rel, "if name.startswith('.sampo/'): pass\n")
        lane("T-4")
        (self.root / rel).unlink()
        (self.root / rel).symlink_to("elsewhere")
        self.git("add", rel)
        self.git("commit", "-qm", "linked runner")
        lane("T-5")
        from unittest import mock
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as run:
            report = runner_census(self.root)
        # One metadata batch even for repeated commits and missing or linked runners.
        self.assertEqual(sum(any("--batch-check" in a for a in call.args[0]) for call in run.call_args_list), 1)
        self.assertEqual(run.call_count, 3 + report["distinct_scans"])
        self.assertEqual(report["registered"], 5)
        self.assertEqual(report["distinct_scans"], 2)
        self.assertEqual(report["review"], ["T-2", "T-3"])
        self.assertEqual(report["unknown"], ["T-1", "T-5"])
        self.assertNotIn("private", json.dumps(report))
        self.assertEqual((lanes / "T-2" / rel).read_text(), "local edit")

    def reconciled(self, *, update=None, cache=None):
        from sampo_reconcile import reconcile
        report = reconcile(self.root, [{**self.task, **(update or {})}], cache or {})
        self.assertTrue(report["history_is_not_completion"])
        self.assertNotIn("private", json.dumps(report))
        self.assertNotIn("/absent/checkout", json.dumps(report))
        return report["tasks"]["T-42"]

    def test_reconciliation_distinguishes_an_ancestor_from_its_later_revert(self):
        self.git("merge", "--no-ff", "-qm", "T-42", self.tip)
        self.assertEqual(self.reconciled()["category"], "ancestor")
        self.git("revert", "--no-edit", self.tip)
        row = self.reconciled()
        self.assertEqual(row["category"], "ancestor_revert_recorded")
        self.assertIn(self.tip, row["reverts"])

    def test_reconciliation_requires_current_path_bytes_and_keeps_index_and_objects_intact(self):
        self.git("cherry-pick", self.tip)
        target = self.git("rev-parse", "HEAD")
        (self.root / "code").write_text("an unrelated local change")
        before = self.git("count-objects", "-v"), (self.root / ".git/index").read_bytes()
        row = self.reconciled()
        self.assertEqual(row["category"], "paths_present")
        self.assertFalse(row["ancestor"])
        self.assertEqual(row["same_subject"], [target])
        self.assertEqual((self.git("count-objects", "-v"), (self.root / ".git/index").read_bytes()), before)
        self.assertEqual((self.root / "code").read_text(), "an unrelated local change")
        self.git("restore", "code")
        self.git("revert", "--no-edit", target)
        self.assertEqual(self.reconciled()["reverted_target"], target)

    def test_reconciliation_reports_equal_trees_and_requires_modes_and_deletions(self):
        self.git("switch", "-q", "generated-123")
        self.git("rm", "-q", "code")
        self.commit("two\nwords ", "text")
        self.git("switch", "-q", "foreman/build")
        self.git("rm", "-q", "code", "other")
        self.commit("two\nwords ", "text")
        self.assertEqual(self.reconciled()["category"], "equal_tree")
        self.git("update-index", "--chmod=+x", "two\nwords ")
        self.git("commit", "-qm", "mode only")
        row = self.reconciled()
        self.assertEqual(row["category"], "partial")
        self.assertEqual(row["examples"], {"matched": ["code"], "different": ["two\nwords "]})

    def test_reconciliation_keeps_the_full_fork_when_the_recorded_base_is_a_lane_commit(self):
        self.git("switch", "-q", "generated-123")
        self.commit("additional", "extra")
        self.git("switch", "-q", "foreman/build")
        self.commit("additional", "extra")
        row = self.reconciled(update={"base": self.tip})
        self.assertEqual(row["category"], "partial")
        self.assertEqual(row["paths"], 2)
        self.assertEqual(row["examples"]["at_start"], ["code"])

    def test_reconciliation_does_not_count_incoming_build_edits_as_lane_work(self):
        self.git("switch", "-q", "generated-123")
        self.git("merge", "--no-ff", "-qm", "sync", "foreman/build")
        self.git("switch", "-q", "foreman/build")
        row = self.reconciled()
        self.assertEqual(row["category"], "at_start")
        self.assertEqual(row["paths"], 1)

    def test_reconciliation_rejects_name_only_matches_and_stale_clean_cache(self):
        self.commit("elsewhere", "lane")
        self.commit("code", "T-420: unrelated")
        self.assertFalse(self.reconciled()["same_id"])
        self.commit("other", "T-42: mention only")
        row = self.reconciled(cache={"key": [self.base], "lanes": {"T-42": {"clean": True, "sha": self.tip}}})
        self.assertTrue(row["same_subject"])
        self.assertTrue(row["same_id"])
        self.assertEqual(row["category"], "history_only")
        self.assertIsNone(row["cached_clean"])

    def test_reconciliation_fails_closed_on_a_wrong_start_shared_tip_or_snapshot(self):
        from sampo_reconcile import reconcile
        self.assertEqual(self.reconciled(update={"base": "--all"})["category"], "ambiguous")
        self.assertEqual(self.reconciled(update={"lane_branch": "missing"})["category"], "ambiguous")
        report = reconcile(self.root, [self.task, dict(self.task, id="T-43")], {})
        self.assertEqual(report["categories"], {"ambiguous": 2})
        self.git("cherry-pick", self.tip)
        self.git("switch", "-q", "--detach", self.tip)
        self.commit("saved", "Sampo snapshot before: restart: T-42")
        self.git("update-ref", "refs/foreman/snapshots/42", "HEAD")
        self.git("switch", "-q", "foreman/build")
        self.assertEqual(self.reconciled()["category"], "ambiguous")

    def test_reconciliation_requires_a_reverted_candidate_to_have_carried_the_lane_bytes(self):
        self.commit("elsewhere", "lane")
        self.git("revert", "--no-edit", "HEAD")
        row = self.reconciled()
        self.assertTrue(row["reverts"])
        self.assertEqual(row["category"], "at_start")
        self.git("rm", "-q", "code")
        self.git("commit", "-qm", "remove file")
        # A title match cannot turn the missing file into evidence of a replay.
        self.assertEqual(self.reconciled()["examples"]["missing"], ["code"])

    def test_reconciliation_identifies_an_absent_file_even_when_the_branch_is_cached_clean(self):
        self.git("rm", "-q", "code")
        self.git("commit", "-qm", "removed")
        head = self.git("rev-parse", "HEAD")
        row = self.reconciled(cache={"key": [head], "lanes": {"T-42": {"sha": self.tip, "clean": True}}})
        self.assertIs(row["cached_clean"], True)
        self.assertEqual(row["category"], "missing")
        self.assertEqual(row["merge"], "conflict")
        self.assertEqual(row["counts"]["missing"], 1)

    def test_reconciliation_distinguishes_poll_refreshes_from_changed_queue_evidence(self):
        from sampo_reconcile import _bindings
        def snapshot(stamp=1, clean=True, task=None):
            return _bindings([task or self.task],
                             {"lanes": {"T-42": {"sha": self.tip, "checked_at": stamp, "clean": clean}}})
        self.assertEqual(snapshot(), snapshot(stamp=2))
        self.assertNotEqual(snapshot(), snapshot(clean=False))
        self.assertNotEqual(snapshot(), snapshot(task=dict(self.task, lane_branch="elsewhere")))

    def _park(self, tid="T-42", status="planned", branch="generated-123", *, attach=True, extra=""):
        project = self.root / "state/projects/foreman-4a056f"
        tasks = project / "tasks"
        tasks.mkdir(parents=True, exist_ok=True)
        checkout = self.root / "worktrees" / tid
        if attach:
            self.git("worktree", "add", "-q", str(checkout), branch)
        path = tasks / (tid + "-private.md")
        lane = f"lane: {checkout}\n" if attach else ""
        path.write_text(f"---\nid: {tid}\nstatus: {status}\n{lane}lane_branch: {branch}\nbase: {self.base}\n"
                        f"{extra}---\n# secret task\n## Acceptance criteria\n- [ ] private acceptance\n"
                        "## Verification evidence\n## Log\n- 2026-01-01T00:00:00Z prior work\n")
        return path, checkout

    def fresh_builder(self, tid="T-42"):
        branch = "foreman/" + tid
        self.git("branch", branch)
        self.base = self.git("rev-parse", "HEAD")
        tree = self.git("rev-parse", "HEAD^{tree}")
        path, lane = self._park(tid, status="active", branch=branch, extra=f"scope: [code]\nbase_tree: {tree}\n")
        path.write_text(path.read_text().replace("## Acceptance", "## Interpretation\nFix the parser.\n## Acceptance")
                        .replace("private acceptance", "reject a bad record — verify with `python3 -m unittest test_record`"))
        return path, lane

    def test_builder_preflight_checks_live_binding_and_does_not_execute_the_contract(self):
        from sampo_lanes import check_builders
        path, lane = self.fresh_builder()
        original = path.read_text()
        def check():
            return check_builders(self.root, [["T-42", "code"]])
        result = check()
        self.assertEqual(result["base"], self.base)
        self.assertEqual(result["tasks"], {"T-42": 1})
        self.assertEqual(path.read_text(), original)
        self.assertNotIn("private", json.dumps(result))
        for old, new in [("active", "captured"), ("active", "planned"), ("active", "verifying"),
                         ("Fix the parser.", ""), ("verify with", "check with"), ("[code]", "[different]"),
                         ("python3 -m unittest test_record", "true"),
                         ("scope:", "depends_on: [T-88]\nscope:"), ("base_tree:", "wrong_tree:")]:
            path.write_text(original.replace(old, new))
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                check()
        path.write_text(original)
        (lane / "uncommitted").touch()
        with self.assertRaises(ValueError):
            check()
        (lane / "uncommitted").unlink()
        self.commit("other", "new trunk")
        with self.assertRaises(ValueError):
            check()

    def test_builder_preflight_holds_unbound_duplicate_or_competing_work(self):
        from sampo_lanes import check_builders
        first = ["T-42", "code"]
        self.fresh_builder()
        for tasks in ([first, first], [["T-99", "code"]], [["T-42", "../code"]], [["T-42"]]):
            with self.subTest(tasks=tasks), self.assertRaises(ValueError):
                check_builders(self.root, tasks)
        path, _ = self.fresh_builder("T-43")
        with self.assertRaises(ValueError):
            check_builders(self.root, [first, ["T-43", "code"]])
        path.write_text(path.read_text().replace("[code]", "[other]"))
        self.assertEqual(len(check_builders(self.root, [first, ["T-43", "other"]])["tasks"]), 2)
        path.write_text(path.read_text().replace("foreman/T-43", "foreman/T-42"))
        with self.assertRaises(ValueError):
            check_builders(self.root, [first])

    def test_stale_reviews_parked_branches_by_age_or_drift_without_an_index(self):
        from sampo_lanes import stale_review
        path, _ = self._park()
        stamp = int(self.git("log", "-1", "--format=%ct", self.tip))
        before = path.read_bytes()
        self.assertFalse(stale_review(self.root, now=stamp + 172799)["tasks"])
        by_age = stale_review(self.root, now=stamp + 172800)
        row = by_age["tasks"]["T-42"]
        self.assertEqual((row["triggers"], row["status"], row["verdict"]), (["age"], "planned", "MODERNIZE"))
        self.assertEqual(row["holds"], [])
        by_drift = stale_review(self.root, now=stamp, behind=1)
        self.assertEqual(by_drift["tasks"]["T-42"]["triggers"], ["behind"])
        self.assertNotIn("private", json.dumps(by_drift))
        self.assertEqual(path.read_bytes(), before)
        self.commit("code", "new trunk")
        self.assertEqual(stale_review(self.root, days=0)["verdicts"], {"REWORK": 1})
        self.commit("code", "lane")
        self.assertEqual(stale_review(self.root, days=0)["verdicts"], {"CLOSE": 1})

    def test_stale_keeps_shared_tips_and_missing_checkout_blocked_on_focused_review(self):
        from sampo_lanes import stale_review
        self._park(status="blocked")
        self.git("branch", "alias", self.tip)
        self._park("T-44", branch="alias", attach=False)
        self._park("T-45", branch="unavailable", attach=False)
        self._park("T-46", status="done", branch="alias", attach=False)
        report = stale_review(self.root, days=0)
        self.assertEqual(report["bindings"], 3)
        self.assertEqual(report["unresolved"], {"T-45": "missing branch"})
        self.assertEqual(report["verdicts"], {"REWORK": 2})
        self.assertEqual((report["held"], report["recordable"]), (2, {}))
        self.assertIn("shared", report["tasks"]["T-42"]["reason"])
        self.assertIn("branch without a recorded checkout", report["tasks"]["T-44"]["holds"])
        one = stale_review(self.root, days=0, only="T-42")
        self.assertEqual(one["tasks"], {"T-42": report["tasks"]["T-42"]})
        self.assertTrue(one["tasks"]["T-42"]["holds"])

    def test_two_tasks_naming_the_same_folder_hold_even_distinct_branches(self):
        from sampo_lanes import stale_review
        _, checkout = self._park()
        self.git("branch", "different", self.base)
        self._park("T-43", branch="different", attach=False, extra=f"lane: {checkout}\n")
        row = stale_review(self.root, days=0, only="T-42")["tasks"]["T-42"]
        self.assertIn("more than one task names this checkout", row["holds"])

    def test_stale_includes_saved_work_and_worker_holds_without_exposing_them(self):
        from sampo_lanes import stale_review
        self.snapshot()
        self.git("merge", "--no-ff", "-qm", "landed", "generated-123")
        self._park(extra="builder_proc: sensitive\n")
        row = stale_review(self.root, days=0)["tasks"]["T-42"]
        self.assertEqual(row["verdict"], "REWORK")
        self.assertIn("saved restart work differs or is unreadable", row["holds"])
        self.assertIn("worker or lead ownership recorded", row["holds"])
        self.assertNotIn("sensitive", json.dumps(row))

    def test_recording_each_verdict_keeps_the_original_linked_checkout_dirty_index_and_gates(self):
        from sampo_lanes import _core, record_stale, stale_review
        path, checkout = self._park()
        dirty = checkout / "code"
        dirty.write_bytes(b"staged work\n")
        self.git("-C", str(checkout), "add", "code")
        dirty.write_bytes(b"unstaged change\n")
        user_file = checkout / "notes"
        user_file.write_bytes(b"another user's data\n")
        index = pathlib.Path(self.git("-C", str(checkout), "rev-parse", "--absolute-git-dir")) / "index"

        def ownership():
            return (self.git("worktree", "list", "--porcelain"), self.git("show-ref"), index.read_bytes(),
                    dirty.read_bytes(), user_file.read_bytes(), (checkout / ".git").read_bytes())

        for verdict, trunk in (("MODERNIZE", ""), ("REWORK", "clash"), ("CLOSE", "lane")):
            with self.subTest(verdict=verdict):
                if trunk:
                    self.commit("code", trunk)
                expected = ownership()
                before = _core().Brief.parse(path.read_text())
                report = stale_review(self.root, days=0)
                self.assertEqual((report["held"], report["recordable"]), (0, {verdict: 1}))
                row = report["tasks"]["T-42"]
                result = record_stale(self.root, "T-42", row["record_key"], days=0)
                self.assertEqual(result["recorded"], verdict)
                self.assertTrue(result["recommendations_only"])
                self.assertEqual(ownership(), expected)
                after = _core().Brief.parse(path.read_text())
                self.assertIn("stale lane advice " + verdict, after.section("Log"))
                self.assertIn(row["reason"], after.section("Log"))
                self.assertEqual(after.meta["lane"], str(checkout))
                self.assertEqual(after.meta["lane_branch"], "generated-123")
                after.set_section("Log", before.section("Log"))
                self.assertEqual(after.render(), before.render())
                current = path.read_bytes()
                again = stale_review(self.root, days=0)["tasks"]["T-42"]
                self.assertTrue(again["recorded"])
                self.assertNotIn("record_key", again)
                with self.assertRaises(ValueError):
                    record_stale(self.root, "T-42", row["record_key"], days=0)
                self.assertEqual(path.read_bytes(), current)

    def test_record_rechecks_exact_thresholds_binding_content_and_worker_ownership(self):
        from sampo_lanes import record_stale, stale_review
        path, checkout = self._park()
        key = stale_review(self.root, days=0)["tasks"]["T-42"]["record_key"]
        with self.assertRaises(ValueError):
            record_stale(self.root, "T-42", key, days=0, behind=0)
        text = path.read_text()
        for updated in (text.replace("prior work", "newer work"), text.replace("planned", "done"),
                        text.replace("base:", "worker_proc: active\nbase:"), text.replace(str(checkout), "/moved")):
            path.write_text(updated)
            with self.assertRaises(ValueError):
                record_stale(self.root, "T-42", key, days=0)
            self.assertEqual(path.read_text(), updated)
        path.write_text(text)
        self.git("worktree", "lock", str(checkout))
        with self.assertRaises(ValueError):
            record_stale(self.root, "T-42", key, days=0)
        self.assertEqual(path.read_text(), text)

    def test_record_refuses_a_newer_build_or_tip_even_with_the_same_recommendation(self):
        from sampo_lanes import record_stale, stale_review
        path, checkout = self._park()
        original = path.read_bytes()
        key = stale_review(self.root, days=0)["tasks"]["T-42"]["record_key"]
        self.commit("fresh", "new change")
        with self.assertRaises(ValueError):
            record_stale(self.root, "T-42", key, days=0)
        key = stale_review(self.root, days=0)["tasks"]["T-42"]["record_key"]
        self.git("-C", str(checkout), "commit", "--allow-empty", "-qm", "new builder return")
        with self.assertRaises(ValueError):
            record_stale(self.root, "T-42", key, days=0)
        self.assertEqual(path.read_bytes(), original)

    def test_record_revalidates_git_and_task_bytes_under_both_locks(self):
        from unittest.mock import patch
        import sampo_lanes as lanes
        path, _ = self._park()
        before = path.read_bytes()
        row = lanes.stale_review(self.root, days=0)["tasks"]["T-42"]
        generation = lanes._git_generation(self.root)
        def changed(root):
            if lanes._core().lock_held(str(path.parent / ".log.lock")):
                return b"moved"
            return generation

        with patch.object(lanes, "_git_generation", changed), self.assertRaises(ValueError):
            lanes.record_stale(self.root, "T-42", row["record_key"], days=0)
        self.assertEqual(path.read_bytes(), before)
        with lanes._core().lock_hold(str(path.parent / ".log.lock")), self.assertRaises(ValueError):
            lanes.record_stale(self.root, "T-42", row["record_key"], days=0)
        self.assertEqual(path.read_bytes(), before)

    def test_unsafe_task_file_never_writes_and_an_unrecognized_key_is_not_an_action(self):
        from sampo_lanes import record_stale, stale_review
        path, _ = self._park()
        row = stale_review(self.root, days=0)["tasks"]["T-42"]
        original = path.read_bytes()
        with self.assertRaises(ValueError):
            record_stale(self.root, "T-42", "CLOSE", days=0)
        target = self.root / "original"
        path.rename(target)
        path.symlink_to(target)
        with self.assertRaises(ValueError):
            record_stale(self.root, "T-42", row["record_key"], days=0)
        self.assertEqual(target.read_bytes(), original)

    def test_moving_build_suppresses_keys_and_hardlinked_lock_cannot_truncate_user_data(self):
        import os
        from unittest.mock import patch
        import sampo_lanes as lanes
        path, _ = self._park()
        with patch.object(lanes, "_git_generation", side_effect=[b"first", b"changed"]):
            snapshot = lanes.stale_review(self.root, days=0)
        self.assertTrue(snapshot["changed_during_scan"])
        self.assertNotIn("record_key", snapshot["tasks"]["T-42"])
        key = lanes.stale_review(self.root, days=0)["tasks"]["T-42"]["record_key"]
        target = self.root / "personal"
        target.write_text("must survive")
        os.link(target, path.parent.parent / ".lock")
        with self.assertRaises(ValueError):
            lanes.record_stale(self.root, "T-42", key, days=0)
        self.assertEqual(target.read_text(), "must survive")
