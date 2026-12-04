---
id: T-5706
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot.py, plugin/tests/test_audit_run.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/research.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/serve.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/tests/test_ideation.py, plugin/tests/test_research.py, plugin/tests/test_guard.py]
depends_on: []
source: self
created: 2026-11-22T06:25:27Z
updated: 2026-11-22T22:30:30Z
builder_model: sonnet
base: 3b6b9ce3e2c3c169644c26e0f2aede9c2c8fd5ac
base_tree: ba559f68459a74f15acde13c6ac65364f31f3105
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:35:55Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot.py, plugin/tests/test_audit_run.py]
review_tree: 1ec62052975f
lane_stop_tip: 6c97584cebd882066abef056f28dc4c3556cae41
pilot_for: 2026-11-22T21:33:03Z
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py
resolves: [merge_conflict@2026-11-22T16:17:02Z, merge_conflict@2026-11-22T20:14:07Z]
changes_asked: a5d2e6eb387b766fc
changes_asked_at: 2026-11-22T20:05:06Z
changes_asked_tree: b5b942932eff
reviewed_tip: 6ff42dbd143a8f09176bb8da6721868fa1a0d096
accepted_at: 1795383197.1
lane_stop: merged 2026-11-22T21:40:04Z
pilot_done_for: 2026-11-22T21:33:03Z
builder_returned: 2026-11-22T21:33:03Z
pilot_tip: 6ff42dbd143a8f09176bb8da6721868fa1a0d096
verified: strong
unproven: [docs, red]
---
# Lane pilot: headless review of a returned lane, record clean lenses, accept
## Raw request
> Lane pilot: headless review of a returned lane, record clean lenses, accept
## Interpretation
Reading 1 (chosen): a new orchestrator module lanepilot.py whose pilot(p, tid, main) turns one returned lane into either an accepted lane or one exception line: headless reviewers via the existing audit run, only clean lenses recorded against the lane's own tree, then the existing `sampo lane accept` subprocess. It also fixes the two real defects in auditrun that make a straight chain unsafe (audits stamped with the main tree, changes-needed recorded as an audit).
Reading 2 (ruled out): put the review inside `train.accept` so the lead's accept call reviews first. Ruled out because accept runs in the caller's process and a review takes minutes; the pilot has to be its own process, and accept's contract (record, count, queue; train.py:4349) should not grow a model call.
## Assumptions (confidence)
## Acceptance criteria
- [x] a returned lane gets one headless reviewer per lens (haiku for S, sonnet for M or a sensitive diff), only clean lenses are recorded against the LANE's tree, and a clean lane is accepted with no lead turn — verify with `python3 plugin/tests/run.py test_lanepilot`
- [x] audit run stamps lane tasks with the lane's tree id and records no audit for a lens that reported changes needed — verify with `python3 plugin/tests/run.py test_audit_run`
- [x] a lane land_holds refuses (protected core or guard files), a red check or a contract that is over is reported as one exception line and is never accepted — verify with `python3 plugin/tests/run.py test_lanepilot -k exception`
## Non-goals
## Approach (options → choice → why)
1) New lanepilot.py reusing auditrun and train.accept: one small module, the review and accept stay the existing verbs. fails if: auditrun keeps stamping the main tree (accept refuses) or parse reads a different finding form than the reviewer wrote. 2) use what exists: add a --review flag to train.accept that calls auditrun inline. fails if: accept is already 130 lines (train.py:4349-4420) and runs in the lead's process, so a 10 min review blocks it; the pilot must be its own detached process. 3) do less: fix only auditrun's tree id and chain 'audit run' + 'lane accept' by hand. fails if: a changes-needed lens is recorded as an audit (core.py:4824 ignores result text) and the lane is accepted over a HIGH finding. Choice 1 (82%): smallest change that removes the lead turns, the two real bugs are fixed where they live (auditrun) and the pilot is a thin orchestrator.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, docs/map/files-lib-4.md, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-3707, T-3994, T-3995, T-4007, T-4015.
## Execution prompt
## Steps
1. [x] Test first (test_lanepilot.py, a stub claude as in test_audit_run.py STUB): clean lane accepted; HIGH finding not recorded and not accepted; held lane reported; S picks haiku, M picks sonnet
2. [x] auditrun.py:84: stamp audits with lanes.review_tree(p, b) (lanes.py:2282), not c.worktree_id(p.root); record only lenses whose verdict is ok; keep 'changes needed' as finding events only
3. [x] auditrun.py:42 parse: also read severity (reuse lanes.reviewer_findings, lanes.py:2239, and cli._FINDING, cli.py:8336) so a result is {lens: ok|changes, findings: [(sev, file, text)]}; MEDIUM or worse = blocking
4. [x] New plugin/lib/sampo/lanepilot.py pilot(p, tid, main): gate (lane dir exists, lanes._builder_returned lanes.py:6171, tip != reviewed_tip, id in lanes.awaiting_merge lanes.py:1281, no land_holds lanes.py:3659); run auditrun for the lenses of the tier with the model by tier/sensitivity; on all-clean run 'sampo lane accept ID' as a subprocess (train.accept, train.py:4349, counts the audits from the brief); return a result dict {tid, outcome, lenses, findings, model, seconds}
5. [x] Wire the verb: 'pilot' in the lane parser choices (cli.py, next to accept) and the dispatch at lanes.py:873, with --dry (prints what it would do) and --all (every returned lane with no reviewed_tip, for the sweep-lanes macro)
## Resume here
<!-- auto -->
- 2026-11-22T21:32:24Z steps 5/5 done
- git: worktree-agent-aeaf6069778c5551c; 0 uncommitted
- touched since last checkpoint: plugin/tests/run.py
## Docs impact
MASTER.md, docs/map/files-lib-1.md, docs/map/ops-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 16.8s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 5.3 s; waited 9 s of 17 s wall for a slot (56%), 9 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 487d5d4b6734] [world c30dcdb9a4] (2026-11-22T06:43:19Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 9 tests in 35.8s (9 jobs, 16 at a time; slowest: AuditRun.test_a_ui_diff_adds_the_design_reviewer 2s, AuditRun.test_one_verdict_per_lens_and_the_findings 1s, AuditRun.test_a_lane_task_is_stamped_with_its_lanes_tree_not_the_main_checkouts 1s; cpu 16.9 s; waited 18 s of 36 s wall for a slot (52%), 80 s summed over jobs) / OK [ran] [tree b9e3360afd64] [world c30dcdb9a4] (2026-11-22T06:44:41Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 10 tests in 53.8s (6 jobs, 16 at a time; slowest: ExceptionLines 3s, DryAndAll 2s, SmallLane 1s; cpu 10.5 s; waited 35 s of 54 s wall for a slot (65%), 66 s summed over jobs) / FAILED (6 classes: test_lanepilot.ExceptionLines, test_lanepilot.DryAndAll, test_lanepilot.ChangesNeeded, test_lanepilot.MediumLane, test_lanepilot.SensitiveSmallLane, +1 more) [ran] [tree 200a880b5398] [world c30dcdb9a4] (2026-11-22T06:47:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 10 tests in 28.5s (6 jobs, 16 at a time; slowest: ExceptionLines 2s, DryAndAll 1s, ChangesNeeded 1s; cpu 14.1 s; waited 5 s of 29 s wall for a slot (19%), 17 s summed over jobs) / FAILED (5 classes: test_lanepilot.ExceptionLines, test_lanepilot.SmallLane, test_lanepilot.MediumLane, test_lanepilot.ChangesNeeded, test_lanepilot.SensitiveSmallLane) [ran] [tree db60b2875ba4] [world c30dcdb9a4] (2026-11-22T06:48:53Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 10 tests in 33.8s (6 jobs, 16 at a time; slowest: ExceptionLines 2s, DryAndAll 1s, MediumLane 1s; cpu 16.4 s; waited 18 s of 34 s wall for a slot (53%), 45 s summed over jobs) / FAILED (1 classes: test_lanepilot.ExceptionLines) [ran] [tree 2bd0efdea2c2] [world c30dcdb9a4] (2026-11-22T06:49:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 10 tests in 39.9s (6 jobs, 16 at a time; slowest: ExceptionLines 2s, MediumLane 2s, SensitiveSmallLane 2s; cpu 16.3 s; waited 20 s of 40 s wall for a slot (50%), 58 s summed over jobs) / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:50:38Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 9 tests in 32.6s (9 jobs, 16 at a time; slowest: AuditRun.test_a_ui_diff_adds_the_design_reviewer 1s, AuditRun.test_a_lane_task_is_stamped_with_its_lanes_tree_not_the_main_checkouts 1s, AuditRun.test_refuses_when_the_budget_is_spent 1s; cpu 16.9 s; waited 20 s of 33 s wall for a slot (62%), 120 s summed over jobs) / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:51:16Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 1 tests in 19.4s (1 jobs, 16 at a time; slowest: MediumLane 1s; cpu 11.1 s); 9 more green in the cache / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:51:38Z)
- (step 3) `python3 plugin/tests/run.py test_audit_run -k parse` → exit 0 · Ran 1 tests in 13.6s (1 jobs, 16 at a time; slowest: AuditRun 1s; cpu 1.4 s; waited 11 s of 14 s wall for a slot (81%), 11 s summed over jobs) / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:51:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 2 tests in 23.8s (1 jobs, 16 at a time; slowest: DryAndAll 2s; cpu 11.1 s); 8 more green in the cache / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:52:29Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 9 more green in the cache / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:52:37Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k exception` → exit 0 · Ran 4 tests in 3.3s (1 jobs, 16 at a time; slowest: ExceptionLines 2s; cpu 2.0 s) / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:52:43Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run -k lane` → exit 0 · Ran 3 tests in 23.0s (3 jobs, 16 at a time; slowest: AuditRun.test_prep_diff_of_a_lane_task_leaves_out_another_tasks_uncommitted_edits 1s, AuditRun.test_a_lane_task_is_stamped_with_its_lanes_tree_not_the_main_checkouts 1s, AuditRun.test_prep_diff_holds_uncommitted_edits_beside_a_lane_branch_commit 1s; cpu 3.2 s; waited 20 s of 23 s wall for a slot (88%), 44 s summed over jobs) / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:53:18Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot -k DryAndAll` → exit 0 · Ran 2 tests in 12.8s (1 jobs, 16 at a time; slowest: DryAndAll 3s; cpu 1.9 s; waited 7 s of 13 s wall for a slot (57%), 7 s summed over jobs) / OK [ran] [tree e0050768308f] [world c30dcdb9a4] (2026-11-22T06:53:34Z)
- (step 11) `python3 plugin/tests/run.py test_audit_run test_lanepilot` → ✗ exit 1 · Ran 27 tests in 74.3s (22 jobs, 16 at a time; slowest: MidReview 2s, ExceptionLines 2s, DryAndAll 2s; cpu 30.3 s; waited 46 s of 74 s wall for a slot (62%), 305 s summed over jobs) / FAILED (6 classes: test_lanepilot.MidReview, test_lanepilot.SelfLensFormat, test_audit_run.AuditRun.test_a_count_line_is_no_finding_and_the_header_is_read_through_markup, test_audit_run.AuditRun.test_an_edit_landing_mid_review_does_not_move_the_stamp, test_audit_run.AuditRun.test_exactly_one_verdict_header_per_lens, +1 more) [ran] [tree 63358d2c3220] [world c30dcdb9a4] (2026-11-22T07:13:09Z)
- (step 12) `python3 plugin/tests/run.py test_lanepilot -k SensitiveScan` → ✗ exit 1 · Ran 5 tests in 5.1s (1 jobs, 16 at a time; slowest: SensitiveScan 2s; cpu 2.0 s) / FAILED (1 classes: test_lanepilot.SensitiveScan) [ran] [tree d0959606eed2] [world c30dcdb9a4] (2026-11-22T07:17:36Z)
- (step 13) `python3 plugin/tests/run.py test_lanepilot -k SensitiveScan` → exit 0 · Ran 5 tests in 3.0s (1 jobs, 16 at a time; slowest: SensitiveScan 2s; cpu 2.1 s) / OK [ran] [tree 426ca3df3dc5] [world c30dcdb9a4] (2026-11-22T07:17:51Z)
- (step 14) `python3 plugin/tests/run.py test_lanepilot -k MidReview` → exit 0 · Ran 2 tests in 6.1s (1 jobs, 16 at a time; slowest: MidReview 3s; cpu 2.1 s) / OK [ran] [tree eb4287fe9971] [world c30dcdb9a4] (2026-11-22T07:18:17Z)
- (step 15) `python3 plugin/tests/run.py test_lanepilot -k MidReview` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: MidReview 2s; cpu 2.0 s) / OK [ran] [tree eb4287fe9971] [world c30dcdb9a4] (2026-11-22T07:18:39Z)
- (step 16) `python3 plugin/tests/run.py test_lanepilot -k CheckRunning -k DrySweep -k SharedSeverity` → ✗ exit 1 · Ran 8 tests in 12.3s (3 jobs, 16 at a time; slowest: DrySweep 2s, CheckRunning 2s, SharedSeverity 1s; cpu 3.7 s; waited 6 s of 12 s wall for a slot (45%), 14 s summed over jobs) / FAILED (3 classes: test_lanepilot.DrySweep, test_lanepilot.CheckRunning, test_lanepilot.SharedSeverity) [ran] [tree 1038428ecdc2] [world c30dcdb9a4] (2026-11-22T07:19:47Z)
- (step 17) `python3 plugin/tests/run.py test_lanepilot -k CheckRunning -k DrySweep -k SharedSeverity` → ✗ exit 1 · Ran 8 tests in 6.9s (3 jobs, 16 at a time; slowest: DrySweep 2s, CheckRunning 2s, SharedSeverity 1s; cpu 3.9 s) / FAILED (1 classes: test_lanepilot.DrySweep) [ran] [tree bf2a8d5a1769] [world c30dcdb9a4] (2026-11-22T07:20:31Z)
- (step 18) `python3 plugin/tests/run.py test_lanepilot -k CheckRunning -k DrySweep -k SharedSeverity` → exit 0 · Ran 8 tests in 7.0s (3 jobs, 16 at a time; slowest: DrySweep 3s, CheckRunning 2s, SharedSeverity 1s; cpu 3.9 s) / OK [ran] [tree 12da0a3a56a9] [world c30dcdb9a4] (2026-11-22T07:20:44Z)
- (step 19) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 14 tests in 23.8s (14 jobs, 16 at a time; slowest: AuditRun.test_a_ui_diff_adds_the_design_reviewer 1s, AuditRun.test_one_verdict_per_lens_and_the_findings 1s, AuditRun.test_a_lane_task_is_stamped_with_its_lanes_tree_not_the_main_checkouts 1s; cpu 19.8 s; waited 11 s of 24 s wall for a slot (45%), 83 s summed over jobs) / OK [ran] [tree bd2c91799aa6] [world c30dcdb9a4] (2026-11-22T07:21:13Z)
- (step 20) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 26 tests in 57.6s (12 jobs, 16 at a time; slowest: DrySweep 3s, ExceptionLines 2s, SensitiveScan 2s; cpu 23.5 s; waited 41 s of 58 s wall for a slot (72%), 145 s summed over jobs) / OK [ran] [tree bd2c91799aa6] [world c30dcdb9a4] (2026-11-22T07:22:14Z)
- (step 21) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 302 tests in 105.3s (262 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 8s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 5s; cpu 172.1 s; waited 77 s of 105 s wall for a slot (74%), 966 s summed over jobs) / OK [ran] [tree bd2c91799aa6] [world c30dcdb9a4] (2026-11-22T07:24:02Z)
- (step 22) `python3 plugin/tests/run.py test_audit test_hooks_subagent` → exit 0 · Ran 70 tests in 22.0s (54 jobs, 16 at a time; slowest: ImportCards 2s, AuditSurvives 1s, DesignLens.test_prep_touched_functions_carry_their_bodies_within_a_cap 1s; cpu 43.5 s; waited 7 s of 22 s wall for a slot (32%), 65 s summed over jobs); 14 more green in the cache / OK [ran] [tree bd2c91799aa6] [world c30dcdb9a4] (2026-11-22T07:24:27Z)
- (step 23) `python3 plugin/tests/run.py test_cli` → ✗ exit 1 · Ran 193 tests in 57.4s (109 jobs, 16 at a time; slowest: TaskLifecycle 18s, AuditPrep 6s, ForkServer 5s; cpu 88.7 s; waited 34 s of 57 s wall for a slot (60%), 271 s summed over jobs) / FAILED (1 classes: test_cli.AuditPrep) [ran] [tree bd2c91799aa6] [world c30dcdb9a4] (2026-11-22T07:25:28Z)
- (step 24) `python3 plugin/tests/run.py test_cli -k AuditPrep` → exit 0 · Ran 10 tests in 5.4s (10 jobs, 16 at a time; slowest: AuditPrep.test_prep_freezes_the_diff_and_prints_lens_briefs 1s, AuditPrep.test_split_writes_parallel_briefs_by_lens_group 1s, AuditPrep.test_long_compacted_diff_tells_the_reviewer_to_read_in_parts 1s; cpu 6.4 s) / OK [ran] [tree 6c15382aa08e] [world c30dcdb9a4] (2026-11-22T07:25:47Z)
- (step 25) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 193 tests in 50.8s (154 jobs, 16 at a time; slowest: StateViews 8s, CliPlanner.test_cli_planner_plans_read_only_and_the_model_does_the_steps 6s, ForkServer.test_fm_calls_match_and_cost_a_fraction 5s; cpu 96.9 s; waited 33 s of 51 s wall for a slot (64%), 324 s summed over jobs) / OK [ran] [tree 6c15382aa08e] [world c30dcdb9a4] (2026-11-22T07:26:43Z)
- (step 26) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 123 tests in 26.1s (36 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, Site 2s; cpu 33.3 s; waited 8 s of 26 s wall for a slot (31%), 72 s summed over jobs); 33 more green in the cache / OK [ran] [tree 6c15382aa08e] [world c30dcdb9a4] (2026-11-22T07:27:18Z)
- (audit intent) `re-read round-1 items vs c4d3778de` → the pilot stops when the tip moves during review; severity, sensitivity and sweep fail closed [tree 6c15382aa08e] (2026-11-22T07:28:57Z)
- (audit adversary) `a mid-review edit and a git error` → tip move detected by commit and content id; _sensitive fails closed on error or timeout [tree 6c15382aa08e] (2026-11-22T07:28:57Z)
- (audit edge) `table rows, case variants, '- HIGH: 0'` → parsed as blocking or not as intended; one BLOCKING_SEVERITIES set [tree 6c15382aa08e] (2026-11-22T07:28:57Z)
- (audit operator) `a check still running` → accepted, check running, exit 0; --max N bounds a sweep [tree 6c15382aa08e] (2026-11-22T07:28:57Z)
- (audit maintainer) `reviewed_tip stamp order` → kept before awaiting_merge so T-5359's returned() still reads it; pilot side compares tips; per-file git calls uncapped (residual) [tree 6c15382aa08e] (2026-11-22T07:28:58Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run` → ✗ exit 1 · Ran 16 tests in 6.6s (16 jobs, 16 at a time; slowest: AuditRun.test_a_lane_task_is_stamped_with_its_lanes_tree_not_the_main_checkouts 1s, AuditRun.test_a_ui_diff_adds_the_design_reviewer 1s, AuditRun.test_prep_diff_of_a_lane_task_leaves_out_another_tasks_uncommitted_edits 1s; cpu 14.4 s) / FAILED (1 classes: test_audit_run.AuditRun.test_a_real_finding_that_starts_with_no_or_none_still_blocks) [ran] [tree c5f7187db1dd] [world c30dcdb9a4] (2026-11-22T07:29:39Z)
- (step 27) `python3 plugin/tests/run.py test_audit_run` → ✗ exit 1 · Ran 16 tests in 5.9s (16 jobs, 16 at a time; slowest: AuditRun.test_a_lane_task_is_stamped_with_its_lanes_tree_not_the_main_checkouts 1s, AuditRun.test_a_ui_diff_adds_the_design_reviewer 1s, AuditRun.test_one_lens_only_and_a_failed_reviewer_records_nothing_for_it 1s; cpu 14.0 s) / FAILED (1 classes: test_audit_run.AuditRun.test_a_real_finding_that_starts_with_no_or_none_still_blocks) [ran] [tree c5f7187db1dd] [world c30dcdb9a4] (2026-11-22T07:29:48Z)
- (step 28) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 16 tests in 7.5s (16 jobs, 16 at a time; slowest: AuditRun.test_a_lane_task_is_stamped_with_its_lanes_tree_not_the_main_checkouts 1s, AuditRun.test_a_ui_diff_adds_the_design_reviewer 1s, AuditRun.test_an_edit_landing_mid_review_does_not_move_the_stamp 1s; cpu 15.2 s) / OK [ran] [tree 82b2f7bc71be] [world c30dcdb9a4] (2026-11-22T07:30:06Z)
- (step 29) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 26 tests in 8.8s (12 jobs, 16 at a time; slowest: DrySweep 2s, SensitiveScan 2s, ExceptionLines 2s; cpu 17.6 s) / OK [ran] [tree 82b2f7bc71be] [world c30dcdb9a4] (2026-11-22T07:30:21Z)
- (step 30) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 193 tests in 18.1s (157 jobs, 16 at a time; slowest: CliPlanner.test_cli_planner_plans_read_only_and_the_model_does_the_steps 3s, Checks.test_the_suite_gate_deadline_scales_with_load_and_a_timeout_names_both 3s, TaskLifecycle.test_next_agrees_with_the_done_gate_after_evidence_only_updates 3s; cpu 87.4 s; waited 9 s of 18 s wall for a slot (51%), 20 s summed over jobs) / OK [ran] [tree 82b2f7bc71be] [world c30dcdb9a4] (2026-11-22T07:30:42Z)
- (step 31) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 123 tests in 63.6s (37 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 15s, DocsProof 3s, Site 2s; cpu 36.2 s; waited 46 s of 64 s wall for a slot (73%), 518 s summed over jobs); 33 more green in the cache / OK [ran] [tree 82b2f7bc71be] [world c30dcdb9a4] (2026-11-22T07:31:49Z)
- (audit intent) `re-read items vs 9635b667b` → the pilot stops when the tip moves mid-review; severity, sensitivity and sweep fail closed [tree 82b2f7bc71be] (2026-11-22T07:32:16Z)
- (audit adversary) `'HIGH: no auth check' and '- High: none of the inputs are validated'` → block now; a count exemption needs the whole rest of the line to be the count (security review finding fixed red-first) [tree 82b2f7bc71be] (2026-11-22T07:32:17Z)
- (audit edge) `'HIGH: 0', 'High: none', 'HIGH: no findings', '- HIGH: 0 issues'` → read as zero counts, not blocking [tree 82b2f7bc71be] (2026-11-22T07:32:17Z)
- (audit operator) `a check still running` → accepted, check running, exit 0; --max N bounds a sweep [tree 82b2f7bc71be] (2026-11-22T07:32:17Z)
- (audit maintainer) `reviewed_tip order and _sensitive` → stamp kept for T-5359; per-file git calls uncapped and exception text unredacted (residuals) [tree 82b2f7bc71be] (2026-11-22T07:32:17Z)
- (audit intent) `recovery merged the accepted branch onto trunk's lens allowlist; test_lanepilot test_audit_run 63 OK; test_audit test_hooks_subagent test_agent_report_cap 107 OK; shape trio green` → pass: lane pilot reviews a returned lane headless and accepts it only when every lens is clean, one line otherwise [tree 86a8250c1e9d] (2026-11-22T14:13:48Z)
- (audit adversary) `checked the blocking set after the merge` → pass: MEDIUM and worse block an auto-accept (stricter than trunk's HIGH/CRITICAL: the safe direction for an unattended accept) [tree 86a8250c1e9d] (2026-11-22T14:13:48Z)
- (audit edge) `checked a hold, a red check and a spent contract` → pass: each reported, never accepted (tests) [tree 86a8250c1e9d] (2026-11-22T14:13:48Z)
- (audit operator) `checked hook consumers of reviewer_lenses` → pass: a MEDIUM lens is now not clean, so it waits for a hand audit rather than recording itself [tree 86a8250c1e9d] (2026-11-22T14:13:49Z)
- (audit maintainer) `read _LENS_HEAD, _FINDING, _severity, _BLOCKING` → pass: trunk's allowlist kept, the lane's older regexes dropped; _BLOCKING names the core constant [tree 86a8250c1e9d] (2026-11-22T14:13:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_audit_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 124 s [ran] [tree d9c8d5b1d7ad] [world c30dcdb9a4] (2026-11-22T14:34:01Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot test_audit_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 124 s [ran] [tree d9c8d5b1d7ad] [world c30dcdb9a4] (2026-11-22T14:34:01Z)
- (audit intent) `test_lanepilot test_audit_run 96 OK after merging onto trunk with T-5842/T-5841` → pass: the lane pilot reviews a returned lane headless, records only clean lenses against the lane's briefed tree and accepts it, on top of the depth-map audit run [tree d9c8d5b1d7ad] (2026-11-22T14:38:51Z)
- (audit adversary) `sonnet fm-reviewer compared trunk, the lane and the merged run()/_argv` → pass: approve; header lenses (head_lenses) and the tree (briefed) no longer collide; self only with the pilot flag; model args > depth map > sonnet [tree d9c8d5b1d7ad] (2026-11-22T14:38:51Z)
- (audit edge) `reviewer checked a lens failure, a no-lane task and an empty tree` → pass: ran/spent count every started lens; review_cost logged once; empty tree adds no mark [tree d9c8d5b1d7ad] (2026-11-22T14:38:52Z)
- (audit operator) `checked review cost bookkeeping kept` → pass: T-5842's ran/spent and review_cost unchanged [tree d9c8d5b1d7ad] (2026-11-22T14:38:52Z)
- (audit maintainer) `read the merged run()` → pass: the rename names each side's variable apart; LESSON recorded [tree d9c8d5b1d7ad] (2026-11-22T14:38:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_audit_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 21 s [ran] [tree 3796cc128beb] [world c30dcdb9a4] (2026-11-22T16:34:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot test_audit_run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 21 s [ran] [tree 3796cc128beb] [world c30dcdb9a4] (2026-11-22T16:34:14Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot test_audit_run test_lanepilot_trigger` → exit 0 · Ran 49 tests in 23.3s (35 jobs, 16 at a time; slowest: DrySweep 2s, SensitiveScan 2s, CheckRunning 2s; cpu 47.6 s); 53 more green in the cache / OK [ran] [tree 6eff96b434c9] [world c30dcdb9a4] (2026-11-22T16:38:02Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k exception` → exit 0 · Ran 8 tests in 3.6s (5 jobs, 16 at a time; slowest: ExceptionLines 1s, CheckRunning 1s, SensitiveScan 0s; cpu 3.6 s) / OK [ran] [tree 6eff96b434c9] [world c30dcdb9a4] (2026-11-22T16:38:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 79 more green in the cache / OK [ran] [tree 6eff96b434c9] [world c30dcdb9a4] (2026-11-22T16:38:22Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 23 more green in the cache / OK [ran] [tree 6eff96b434c9] [world c30dcdb9a4] (2026-11-22T16:38:29Z)
- (audit adversary) `fm-reviewer (sonnet) round 1 and round-2 delta, automated security review of 171ff8f8a, round 3 at 85c4bff17` → held after round 3: reviewers run in the trusted checkout with --add-dir lane (test proves a lane hook and CLAUDE.md never load); echoed or double-verdict headers are no verdict; any delimited MEDIUM+ token anywhere blocks ok; held lanes refused; tree stamp binds [tree e91ea12237d5] (2026-11-22T20:09:33Z)
- (audit intent) `fm-reviewer round 1 intent` → fixed: reviewers read the lane, a changes round stamps pilot_tip through the ledger, --dry runs no bench [tree e91ea12237d5] (2026-11-22T20:09:33Z)
- (audit edge) `fm-reviewer edge plus round-2 LOWs` → fixed: check_tip must match, pilot_tip skip, no repeat reviewer spend; 117 lane tests and 1254 shape+lanes tests green uncached [tree e91ea12237d5] (2026-11-22T20:09:33Z)
- (audit adversary) `reviews of rounds 1-3 plus two automated security reviews; round 4 at cad32a745` → held: reviewers start in a scratch cwd outside the repo, read the lane only via --add-dir, the brief is inlined, and CLAUDE_CODE_*ADDITIONAL_DIRECTORIES* vars are dropped for every run_child(ren); test plants a settings hook, root and nested CLAUDE.md under .claude/worktrees and proves none load. Pilot child cwd=lane captured as T-5970 [tree 09ce05e90c52] (2026-11-22T20:13:51Z)
- (audit intent) `rounds 1-4` → clean: headless review of a returned lane, clean lenses recorded at the lane tree, accept with no lead turn [tree 09ce05e90c52] (2026-11-22T20:13:52Z)
- (audit edge) `rounds 1-4 edge` → fixed: pilot_tip through the ledger, check_tip match, no bench under --dry; shape set and lane suites green uncached [tree 09ce05e90c52] (2026-11-22T20:13:52Z)
- (audit intent) `fm-reviewer final round (sonnet) + builder round 7 6c97584ce; merged foreman/build` → met: one launcher for every headless claude, LaunchSites test enumerates every launch (routed or allowlisted with reasons), uncached runs green across 11 modules [tree 8b31abbebaf1] (2026-11-22T21:16:47Z)
- (audit adversary) `fm-reviewer: unrouted launches (kalevala, session, draft), headless_lane steering to another project, reviewer reads outside the lane, Mock pids reaching killpg` → fixed: LaunchSites scan plus allowlist reasons, harden matches wrapped claude, FOREMAN_PILOT_MAIN pin checked against the lane's .git, reviewer runs dontAsk with credential Read denies (live behaviour unverified, documented), os.kill/killpg patched at every stub [tree 8b31abbebaf1] (2026-11-22T21:16:47Z)
- (audit edge) `fm-reviewer: hooks still using find_project(cwd), refusal messages, doctor` → fixed: _project_cwd at three more hooks sites, refusals name the path, sampo doctor child launch check [tree 8b31abbebaf1] (2026-11-22T21:16:47Z)
- (audit operator) `builder: doctor check and per-launch cost` → held: one mkdtemp, ancestor walk and rmtree per launch; doctor WARNs on an unsafe root [tree 8b31abbebaf1] (2026-11-22T21:16:48Z)
- (audit maintainer) `fm-reviewer: test strength` → held: the gate test's starred-flags blind spot found by the scan and fixed; PlantedConfig plus LaunchSites cover every launcher [tree 8b31abbebaf1] (2026-11-22T21:16:48Z)
- (audit intent) `lead read the delta since the 7th-round review (6c97584ce..6ff42dbd1): one OPERATOR_SWITCHES line plus a clean trunk merge; builder ran EnvClassified, left_out, docs, lanepilot, child_launch, audit_run after the final commit (284 OK, no cache)` → met: the parked repo-shape red is fixed; the lane's reviewed behaviour is unchanged [tree 1ec62052975f] (2026-11-22T21:33:16Z)
- (audit adversary) `lead read the delta: the switch is stripped from test envs, so no test inherits a real pin; the merge took trunk unchanged` → ok: no new input or launch surface since round 7's adversary review [tree 1ec62052975f] (2026-11-22T21:33:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 88 tests in 22.5s (68 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, ChangesNeeded 3s, DryAndAll 2s; cpu 39.7 s; waited 9 s of 22 s wall for a slot (41%), 116 s summed over jobs) / OK [ran] [tree d323fd74723b] [world c30dcdb9a4] (2026-11-22T21:41:23Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 32 tests in 13.5s (32 jobs, 16 at a time; slowest: AuditRun.test_depth_map_a_protected_path_runs_all_five_on_sonnet 1s, AuditRun.test_review_cost_one_event_per_run_sums_the_lens_reviewers 1s, AuditRun.test_depth_map_an_explicit_lens_or_model_wins 1s; cpu 31.6 s) / OK [ran] [tree d323fd74723b] [world c30dcdb9a4] (2026-11-22T21:41:23Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k exception` → exit 0 · Ran 8 tests in 3.4s (5 jobs, 16 at a time; slowest: ExceptionLines 1s, CheckRunning 1s, SensitiveScan 0s; cpu 3.4 s) / OK [ran] [tree d323fd74723b] [world c30dcdb9a4] (2026-11-22T21:41:23Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6ff42dbd1)` → as recorded before the merge, after lane tip 6ff42dbd1 [tree d323fd74723b] (2026-11-22T21:41:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6ff42dbd1)` → as recorded before the merge, after lane tip 6ff42dbd1 [tree d323fd74723b] (2026-11-22T21:41:23Z)
## Log
- 2026-11-22T06:25:27Z created
- 2026-11-22T06:26:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5706.builder.md
- 2026-11-22T06:35:55Z focused
- 2026-11-22T06:35:55Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:59:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:28:25Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T07:32:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T08:22:23Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/lanes.py
- 2026-11-22T08:49:38Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ab2b4c22bc7f4b5f3 removed, work kept on worktree-agent-ab2b4c22bc7f4b5f3 — recovery 1 of 2: merge conflict
- 2026-11-22T14:04:39Z set priority=urgent
- 2026-11-22T14:04:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5706.builder.md
- 2026-11-22T14:06:15Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aab58f4205fdc7557: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T14:06:15Z focused
- 2026-11-22T14:12:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T14:28:49Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aab58f4205fdc7557 removed, work kept on worktree-agent-aab58f4205fdc7557 (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5706.builder.md
- 2026-11-22T14:30:12Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a213842fc32b5157d: its start point is now this checkout's (was d507161d1); work done in the other is not in this diff
- 2026-11-22T14:30:12Z focused
- 2026-11-22T14:36:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:12:11Z land: parked: conflicts with foreman/build: plugin/lib/sampo/auditrun.py
- 2026-11-22T16:14:55Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-22T16:19:47Z set priority=urgent
- 2026-11-22T16:29:25Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a213842fc32b5157d removed, work kept on worktree-agent-a213842fc32b5157d — recovery 2 of 2: merge conflict
- 2026-11-22T16:29:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5706.builder.md
- 2026-11-22T16:30:53Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a0947bdcf2f8eafca: its start point is now this checkout's (was 5d98f2aaf); work done in the other is not in this diff
- 2026-11-22T16:30:53Z focused
- 2026-11-22T16:38:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T17:52:05Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-22T17:54:39Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-22T18:58:07Z blocked: T-5706 stopped a third time (red after merge) after 2 recoveries: attempt 1 at 2026-11-22T08:49:38Z (merge conflict); attempt 2 at 2026-11-22T16:29:25Z (merge conflict)
- 2026-11-22T19:50:00Z unblocked
- 2026-11-22T19:50:28Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0947bdcf2f8eafca (branch worktree-agent-a0947bdcf2f8eafca kept: not merged); dropped: re-brief on a fresh lane: the old lane ended with a commit and no report after 3 red-after-merge stops; its work is kept on branch t5706-keep
- 2026-11-22T19:50:29Z steer: re-briefed 2026-11-22 13:52; first merge branch t5706-keep (the earlier lane's work, tip 07b701f73), then foreman/build; it parked at 11:54 on test_rename_aliases.RenameAliases (a new sampo module needs its plugin/lib/fm*.py shim with the exact 'Old import path, kept for two releases (T-2742)' docstring); run the full repo-shape set uncached before returning
- 2026-11-22T19:50:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5706.builder.md
- 2026-11-22T19:50:41Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aeaf6069778c5551c: its start point is now this checkout's (was c364c771f); work done in the other is not in this diff
- 2026-11-22T19:50:41Z focused
- 2026-11-22T19:50:52Z set priority=urgent
- 2026-11-22T19:56:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:04:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:09:17Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:13:45Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:14:06Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py
- 2026-11-22T20:18:22Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:34:14Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_audit_run.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/research.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_ideation.py', 'plugin/tests/test_research.py', 'plugin/tests/test_guard.py']
- 2026-11-22T20:34:14Z steer: scope widened for round 6's whole-class sweep (one hardened launcher for every headless claude child, the guard's project from headless_lane)
- 2026-11-22T20:50:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T20:55:29Z merged worktree-agent-aeaf6069778c5551c in merge train
- 2026-11-22T21:16:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T21:16:34Z lane pilot: pilot could not run: exit 1: sampo: T-5706: exception: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-22T21:28:30Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-22T21:30:06Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-22T21:33:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T21:34:50Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:40:04Z merged worktree-agent-aeaf6069778c5551c in merge train
- 2026-11-22T21:40:22Z scope: widened by the lane diff reviewed and merged at tip 6ff42dbd1 (land)
- 2026-11-22T21:41:41Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:42:02Z done
- 2026-11-22T21:42:02Z land: close commit pending
- 2026-11-22T22:30:27Z committed fd567d372 (1 file)
- 2026-11-22T22:30:29Z land: close committed
- 2026-11-22T22:30:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aeaf6069778c5551c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5569 [FEATURE L, planned, 1 steps] Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely…
- T-5707 [FEATURE M, planned, 4 steps] Lane pilot: headless fix round in the lane, at most 2
- T-5708 [FEATURE S, planned, 4 steps] Lane pilot: spawn on builder return, one report line per lane, metrics
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Close fields
CHANGELOG: `fm lane pilot` reviews a returned lane headless and accepts it when every lens is clean, printing one line otherwise (T-5706).
TITLE: fm lane pilot: headless review of a returned lane, clean lenses recorded, accepted (T-5706)
LESSON: a reviewer's verdict gates the accept only when its severity is read, not just its ok line: a MEDIUM finding blocks a clean-looking lens.
NUMBERS: none: a new verb, no metric moves
DOCS: MASTER.md, docs/map/files-lib-1.md, docs/map/ops-1.md
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_audit_run.py; re-ground the plan against them before editing
## Measurements
none: a new verb, no metric moves
## Lessons
- a reviewer's verdict gates the accept only when its severity is read, not just its ok line: a MEDIUM finding blocks a clean-looking lens.
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/tests/test_audit_run.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/lib/fmlanepilot.py
- docs/map/files-lib-1.md
- MASTER.md
- docs/map/ops-1.md
- plugin/lib/sampo/core.py
- ANDON.md
- plugin/lib/sampo/ideas.py
- .fm-scratch/probe/plug/.claude-plugin/plugin.json
- .fm-scratch/probe/plug/agents/probeagent.md
- .fm-scratch/probe/lane/.claude/skills/zzprobe-skill/SKILL.md
- plugin/lib/sampo/research.py
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_reaper.py
- plugin/tests/test_pilotsig.py
- plugin/tests/test_ideation.py
- .fm-scratch/new_round5.txt
- plugin/tests/test_child_launch.py
- plugin/tests/test_lanepilot_trigger.py
- .fm-scratch/dbg2.py
- plugin/native/crates/sampo-fast/src/main.rs
- .fm-scratch/enum.py
