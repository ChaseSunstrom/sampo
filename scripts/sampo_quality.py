"""Offline Sampo repair cases. Only run reviewed Sampo code. No inference or live queue access."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]


class Case(NamedTuple):
    revision: str
    request: str
    intended: str
    adjacent: str


CASES = {
    "citations": Case("fa648b6331005e853abcb4d060f551f5bc3b1b61",
        "A review citing two source locations loses its explanation and fix. Preserve both and existing citations.",
        "test_reviewer_findings.FindingCorpus.test_review_with_a_second_location_keeps_issue_and_fix_separate",
        "test_reviewer_findings.FindingCorpus.test_each_broken_shape_parses_to_its_whole_body"),
    "routing": Case("7f2d401be5934dc69f1e25b9290820a306915c8c",
        "Apply the existing repeated-review escalation policy to automatic headless builds. Preserve manual choices.",
        "test_serve.RunRoute.test_headless_builder_obeys_review_escalation_and_keeps_overrides",
        "test_serve.RunRoute.test_models_still_wins_and_prints_no_route"),
    "batch": Case("e1f79fa97ed4c1405ac36535e2a4c4da3f478acd",
        "A passing check unrelated to another member can close a batch. Require proof for each member in strict mode.",
        "test_scheduler_flow.DeliveryProof.test_batch_needs_a_check_for_each_member",
        "test_scheduler_flow.SchedulerFlow.test_strict_proof"),
    "board": Case("6aa54684f31d5dcb0090bea3f00f846785978e03",
        "Verification of a backlog rebuilds the same board for every revision. Publish once, retaining each proof.",
        "test_pm_reopen.PmReopen.test_cover_publishes_once_but_preserves_each_proof",
        "test_pm_reopen.PmReopen.test_cover_waits_when_revert_history_is_unreadable"),
    "ownership": Case("e1858b222a8585003fcd92f0836830a092d882e8",
        "A passing probe overwrites a newer verification decision made during the run. Preserve the newer decision.",
        "test_postmerge.PmShipCovers.test_probe_does_not_reopen_a_result_written_while_the_suite_ran",
        "test_postmerge.PmShipCovers.test_ship_covers_a_partial_run_covers_nothing"),
    "planning": Case("409df8f033e98f5b1d2660e6addf0536891358c8",
        "A late planning reply assigns files to a rewritten request. Discard stale scopes without overwriting new ones.",
        "test_serve.PlanScope.test_old_scope_reply_cannot_fill_a_rewritten_contract",
        "test_serve.PlanScope.test_PlanScopeRefusesOverwrite_a_scope_written_after_the_read_is_kept_and_no_gap_is_named"),
    "memory": Case("74f079cd730db52115c93583b258bae190184cb4",
        "Keep the failure count and severity for the current review across unrelated traffic and ledger rotation.",
        "test_serve.RunRoute.test_review_escalation_survives_busy_ledger_rotation_and_restart",
        "test_serve.RunRoute.test_critical_structured_finding_escalates_without_a_prefix_in_the_text"),
    "cost": Case("6beb809b0a715adf60624c723425323e03c02ecd",
        "Per-task costs include unrelated projects with the same task number. Keep project accounting separate.",
        "test_cost.ChildUsageByTask.test_task_cost_does_not_borrow_the_same_task_number_in_another_project",
        "test_cost.ChildUsageByTask.test_sums_per_role_and_says_unpriced_for_a_null_usd"),
    "deadline": Case("4307096cf7de41900ab2672e8b79fb81f0b525f9",
        "A deadline left some jobs unstarted. Retrying one named failure turned the entire merge green. Keep unfinished work pending.",
        "test_postmerge.PmIncomplete.test_a_green_retry_of_one_red_never_proves_the_unstarted_jobs_at_head",
        "test_postmerge.PmShapeFirst.test_shape_first_a_shape_class_red_only_inside_the_full_run_is_flaky_and_the_full_suite_still_runs"),
    "delivery": Case("de1a42a361cf1101248a1821300671a093a46941",
        "A deferred close emits delivery credit for work still awaiting landing. Keep the lane safe and report its actual state.",
        "test_lanes.DoneUnlanded.test_a_deferred_finish_cannot_publish_a_delivery_before_landing",
        "test_lanes.DoneUnlanded.test_a_close_after_committing_on_another_branch_then_detaching_is_landable_not_done"),
    "proof": Case("a704caa69604b09b0e110e9f979a8a3736924184",
        "A passing criterion conceals a promised regression test that would have passed before the fix. Enforce strict proof per criterion.",
        "test_proof_red_on_unfixed.Run.test_strict_close_blocks_a_weak_proof_even_beside_a_passing_criterion",
        "test_proof_red_on_unfixed.Run.test_strict_close_accepts_a_check_that_reproduces_the_bug_then_passes"),
    "tail": Case("74c55923cc474fc715b1c6e5639140ba2c2487de",
        "The verifier excuses a persistent failure when a long rerun loses its traceback but retains the job summary. Judge both sources.",
        "test_lanes.PmJudgeTimeout.test_a_failure_retained_only_in_the_footer_is_neither_flaky_nor_lost_on_the_parent",
        "test_lanes.PmJudgeTimeout.test_pm_judge_timeout_in_the_alone_rerun_is_no_verdict_and_no_parent_run"),
    "exception": Case("a3dc365b88e9ea383a85c99c50155e75650f8a4c",
        "After a flaky rerun, retain the original test name and exception from the matching run without executing another test.",
        "test_pm_first_failure.FirstFailure.test_flaky",
        "test_postmerge.PmShapeFirst.test_shape_first_a_shape_pass_that_times_out_does_not_stand_for_a_red"),
    "receipt": Case("56e1db65965b515a69f7a21d4f531190e85189c4",
        "Strict release accepts a green merge even when the available full run was for a different environment. Require matching proof.",
        "test_full_pass_shared.FullPassShared.test_strict_release_and_close_agree_on_the_evidence",
        "test_full_pass_shared.FullPassShared.test_one_ship_receipt_also_covers_the_merge_and_later_release"),
    "strict_landing": Case("5fd83235e2c8f46b7c6ab13dfe638c7e23b4ae26",
        "A strict landing loses its last pending verification after running an empty selection. Produce a whole pass before closing.",
        "test_pm_strict_batch.StrictBatch.test_single_merge_cannot_finish_on_empty_selection_when_close_needs_a_full_pass",
        "test_postmerge.PmShipCovers.test_ship_covers_a_partial_run_covers_nothing"),
    "overlap": Case("345c7fce2e86386f21cea9d87bec92c734898aba",
        "A release duplicates a live batch verification. Identify which tree is actually under test without changing queue ownership.",
        "test_full_pass_shared.FullPassShared.test_release_sees_the_tree_actually_under_test_during_a_batch",
        "test_full_pass_shared.FullPassShared.test_concurrent_claim_change_cannot_receive_verification_or_brief_credit"),
    "registration": Case("8dc93286dcd69d9aa81c2a48b34b2091df687146",
        "After a worker fails to register, the queue reports empty. Bound reattempts and keep the task visible without losing existing work.",
        "test_parallel.Parallel.test_failed_run_window_is_bounded_and_leaves_no_ownerless_lane",
        "test_parallel.Parallel.test_a_lane_start_that_stays_busy_is_held_this_run_never_blocked"),
    "launch": Case("96c649f175e3841c4e3169ea5352b6ce95325cbe",
        "The scheduler treats invalid worker arguments as a busy host. Escalate that setup error immediately and preserve transient retries.",
        "test_parallel.Parallel.test_invalid_session_arguments_are_not_retried_as_load",
        "test_parallel.Parallel.test_failed_run_window_is_bounded_and_leaves_no_ownerless_lane"),
    "handoff": Case("9f5fc3714a02c166d803566501304eba8e96a75d",
        "Parallel workers commit before closing. Their checked work never reaches review. Complete the handoff without delivering unlanded work.",
        "test_parallel.Parallel.test_parallel_commits_before_finish_reach_verified_delivery",
        "test_lanes.DoneUnlanded.test_a_deferred_finish_cannot_publish_a_delivery_before_landing"),
    "requirements": Case("a5d9fd935a7c507c2650de57cd1e5187ffb67f6c",
        "The automatic planner can replace an unchecked requirement with an easier one. Keep the requested behavior when filling gaps.",
        "test_serve.PlanHeads.test_a_model_cannot_replace_an_unchecked_requirement_with_an_easier_one",
        "test_serve.PlanHeads.test_new_plan_saves_identical_checks_once_and_keeps_distinct_commands"),
    "scope_retries": Case("ca64185c56dc0875ef64bb507775993cfde55045",
        "Scope timeouts keep buying more attempts after a restart. Bound failed calls across batch shapes without charging preflight.",
        "test_serve.PlanHeads.test_scope_timeouts_share_three_attempts_across_process_restarts_and_batch_shapes",
        "test_serve.PlanHeads.test_prelaunch_scope_errors_get_backoff_without_spending_a_task_attempt"),
    "runner": Case("6ff70212da10b5983ccffdd38529b238da707126",
        "A failing suite ran again when verification requested the first run's metadata. Keep evidence lookup for compatible runners.",
        "test_pm_first_failure.FirstFailure.test_legacy_runner_never_reexecutes_a_suite_to_read_missing_metadata",
        "test_pm_first_failure.FirstFailure.test_batch_reads_the_actual_id_before_the_rerun"),
    "rotation": Case("5ab5f2e9ba8c168bb3b119af17e09209073caf4e",
        "Library read and injection statistics vanish on busy days. Report the requested interval across archived and current events.",
        "test_library.LibStatsReads.test_lib_stats_honors_history_and_days_across_rotation_and_busy_tail",
        "test_library.LibStatsReads.test_a_lib_show_is_counted_by_stats_as_a_read_of_that_card"),
    "trial": Case("2ad697382b023682d37c2d230fe61f30703ee347",
        "A failed trial merge without a confirmed conflict silently skips verification. Stop on ambiguous failures and preserve checks on Git reads.",
        "test_lane_train.TrialMerge.test_a_failed_trial_without_proven_conflicts_cannot_skip_verification",
        "test_lane_train.TrialMerge.test_a_git_failure_reading_the_trial_refuses_instead_of_passing"),
}


def passed(result):
    return result == dict(ran=2, failed=[], errors=[], skipped=0, passed=["intended", "adjacent"])


def calibrated(before, after):
    return (before == dict(ran=2, failed=["intended"], errors=[], skipped=0, passed=["adjacent"])
            and passed(after))


def git(*args, stdout=subprocess.PIPE):
    return subprocess.run(["git", "--no-replace-objects", *args], cwd=ROOT, check=True, stdin=subprocess.DEVNULL,
                          stdout=stdout, timeout=60, env={k: v for k, v in os.environ.items()
                                                       if not k.startswith("GIT_")}).stdout


def extract(root, revision, folder):
    with tempfile.TemporaryFile() as stream:
        git("archive", "--format=tar", revision, "--", folder, stdout=stream)
        stream.seek(0)
        with tarfile.open(fileobj=stream) as tree:
            tree.extractall(root, filter="data")


# The expected failure must be an assertion in the intended case. A broken import or a skipped neighbor is invalid.
RUN = """
import json, sys, unittest
labels = dict(zip(sys.argv[1:], ("intended", "adjacent")))
result = dict(ran=0, skipped=0, passed=[], failed=[], errors=[])
for name, label in labels.items():
    r = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromName(name).run(r)
    result['ran'] += r.testsRun
    result['skipped'] += len(r.skipped)
    if r.errors or r.expectedFailures or r.unexpectedSuccesses or r.testsRun != 1:
        result['errors'].append(label)
    elif r.failures:
        result['failed'].append(label)
    elif not r.skipped:
        result['passed'].append(label)
print('SAMPO_RESULT=' + json.dumps(result))
"""


def measure(case, revision):
    with tempfile.TemporaryDirectory(prefix="sampo-quality-") as work:
        root = Path(work)
        extract(root, case.revision + "^", "plugin")
        if revision:
            # A model supplies implementation code only. Always restore the independent reference tests.
            shutil.rmtree(root / "plugin/lib")
            extract(root, revision, "plugin/lib")
        for name in (case.intended, case.adjacent):
            path = "plugin/tests/" + name.split(".", 1)[0] + ".py"
            (root / path).write_bytes(git("show", case.revision + ":" + path))
        runtime = root / "runtime"
        runtime.mkdir(mode=0o700)
        env = dict(HOME=work, PATH=os.defpath, LANG="C.UTF-8", TMPDIR=str(runtime), XDG_RUNTIME_DIR=str(runtime),
                   PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=os.pathsep.join(str(root / "plugin" / d)
                                                                        for d in ("lib", "tests")),
                   SAMPO_SLOTS="1", FOREMAN_NO_BACKGROUND="1", GIT_CONFIG_NOSYSTEM="1")
        proc = subprocess.run([sys.executable, "-B", "-c", RUN, case.intended, case.adjacent], cwd=root,
                              env=env, capture_output=True, timeout=90, stdin=subprocess.DEVNULL, check=True)
        lines = [line for line in proc.stdout.splitlines() if line.startswith(b"SAMPO_RESULT=")]
        if len(lines) != 1:
            raise ValueError("missing or duplicate test report")
        return json.loads(lines[0].split(b"=", 1)[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--prepare", type=Path, help="Export a pre-repair plugin and request to a new folder")
    modes.add_argument("--candidate", help="Score plugin/lib from a trusted local Sampo commit, full hash only")
    args = parser.parse_args()
    if (args.prepare or args.candidate) and not args.case:
        parser.error("select a single case")
    if args.candidate and not re.fullmatch("[0-9a-f]{40}", args.candidate):
        parser.error("expected a full Git commit ID")
    if args.prepare:
        case = CASES[args.case]
        args.prepare.mkdir(mode=0o700)
        extract(args.prepare, case.revision + "^", "plugin")
        (args.prepare / "REQUEST.md").write_text(case.request + "\n")
        return 0
    good = True
    for name in ([args.case] if args.case else CASES):
        case = CASES[name]
        try:
            if args.candidate:
                result = measure(case, args.candidate)
                record = dict(case=name, candidate=result, passed=passed(result))
            else:
                before, fixed = measure(case, None), measure(case, case.revision)
                record = dict(case=name, before=before, fixed=fixed, passed=calibrated(before, fixed))
        except (OSError, subprocess.SubprocessError, ValueError, tarfile.TarError) as exc:
            record = dict(case=name, error=type(exc).__name__, passed=False)
        print(json.dumps(record), flush=True)
        good = good and record["passed"]
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
