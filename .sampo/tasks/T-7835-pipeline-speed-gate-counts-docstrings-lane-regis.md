---
id: T-7835
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T02:52:34Z
updated: 2026-11-29T12:13:11Z
asked: derived
builder_model: haiku
base: ae624bfa1d0538bbf1ceefab322705165fa7c46e
base_tree: e00370383665a451c85f79942ab5e28bb6dc6b04
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T03:09:42Z
plan0_scope: []
builder_returned: 2026-11-29T03:25:45Z
returned_tip: 77548a2adb959044e26932d7a8e5237a0ec336c9
pilot_for: 2026-11-29T03:25:45Z
review_tree: fdb0e82e5133
pilot_outcome: accepted
pilot_reason: 
pilot_exc_tip: 77548a2adb959044e26932d7a8e5237a0ec336c9
pilot_exc_tries: 1
pilot_exc_code: 4daa2c3614ed
pilot_exc_at: 2026-11-29T03:36:52Z
deferred_to: T-7849
deferred_tree: fdb0e82e5133
reviewed_tip: c3258fa538230c95599be656edc55099b8bed854
ptier: normal
ptier_why: claimed M; 6 files; 216 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py
accepted_tip: c3258fa538230c95599be656edc55099b8bed854
accepted_at: 1795923617.8
pilot_done_for: 2026-11-29T03:25:45Z
pilot_done_tip: 77548a2adb959044e26932d7a8e5237a0ec336c9
pilot_done_at: 2026-11-29T03:40:18Z
lane_stop: merged 2026-11-29T04:18:06Z
verified: strong
---
# Pipeline: speed gate counts docstrings, lane registry keeps missing worktrees, audit prep diffs merged lanes against a stale base
## Raw request
> Pipeline: speed gate counts docstrings, lane registry keeps missing worktrees, audit prep diffs merged lanes against a stale base
## Interpretation
Reading 1 (chosen): four pipeline defects that each cost a lane a refusal or a wasted builder run: a docstring trips the speed gate, a [missing] worktree blocks lane start, audit prep of a merged lane diffs against a stale base, and the queue runner resumes a guard-refused lane that only a person's grant can move. Reading 2 (ruled out): loosen each check (skip the speed gate for docstrings by a text heuristic, auto lane rm on any start refusal); ruled out because a text heuristic misses multi-line strings and a blanket rm can delete a live lane.
## Assumptions (confidence)
## Acceptance criteria
- [x] the three pipeline cases have tests and pass — verify with `python3 plugin/tests/run.py test_lanes test_audit`
## Non-goals
## Approach (options → choice → why)
1. use what exists: speed_blocks asks ast for the Call nodes' line ranges in parseable .py files and keeps the line rule otherwise; lane start reuses git worktree prune for a [missing] entry; audit prep reads the merge commit from the lane's meta (or git log --merges) and diffs merge^1..merge; resume_cause returns '' for kind 'guard'. likely outcome: four small changes, one test each. 2. do less: fix only the speed gate (it blocks T-7801 now). fails if: the other three keep costing hand fixes on every land. 3. rewrite the speed gate as a full AST pass over every hook. fails if: non-Python hooks and unparsable mid-edit files lose their check. Choice 1 (75%): each fix is local and uses the existing helper.
## Risks and rollback
## Execution prompt
## Steps
1. [x] speed_blocks (lanes.py ~4220-4330): in a .py hook file a spawn-regex hit counts only on lines inside an ast.Call node's line range; a docstring or comment naming subprocess.run never blocks (T-7801 false positive); non-Python or unparsable files keep the line rule
2. [x] lane start over a registered lane whose worktree is gone ([missing]) prunes the stale registration and starts, instead of refusing until lane rm
3. [x] audit prep for a lane already merged diffs its merge commit against the merge's first parent, not the stale base to trunk (T-5879, T-6966 saw unrelated trunk deletions)
4. [x] resume_cause (lanes.py:1886) never resumes a guard_refused park (_stop kind 'guard'): the grant is the user's and a rebuild meets the same refusal, as recovery's grants list already says (lanes.py:2227); test: a parked guard_refused lane gives '' (T-7110 intent audit)
5. [x] lane brief (lanes.py ~7128-7160) checks the cheap plan gaps (c.plan_gaps + _door_gaps, after _autofill) BEFORE verify_at_head runs the criteria on HEAD: an unplanned task is refused in seconds, not after a minutes-long verify (2026-11-28: three briefs each ran ~5 min, then refused on the plan); test: a brief with a plan gap refuses without calling verify_at_head
## Resume here
<!-- auto -->
- 2026-11-29T03:21:19Z step 1/5: speed_blocks (lanes.py ~4220-4330): in a .py hook file a spawn-regex hit counts only on lines inside an ast.Call node's line range; a docstring or comment naming subprocess.run never blocks (T-7801 false positive); non-Python or unparsable files keep the line rule
- git: worktree-agent-ad61c6fb09b35777f; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_audit.py, plugin/lib/sampo/cli.py, plugin/tests/test_serve.py, plugin/tests/test_lane_brief.py, plugin/lib/sampo/lanes.py
## Docs impact
none: the changes are in the pipeline's internals (speed gate, lane registry, audit prep, lane brief) and no docs page lists those steps
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes test_audit` → ✗ exit 1 · not run class: test_lanes.LaneRecovery.test_a_stopped_builder_whose_fresh_commit_left_the_tree_clean_ended_without_a_report / not run class: test_lanes.LaneStart.test_the_builder_contract_names_lane_start [ran] [world c30dcdb9a4] (2026-11-29T02:55:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes test_audit` → ✗ exit 1 · not run class: test_lanes.SelfChangeGate.test_gitattributes_cant_hide_a_file_from_the_footprint / not run class: test_lanes.LaneStart.test_the_builder_contract_names_lane_start [ran] [world c30dcdb9a4] (2026-11-29T02:59:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes test_audit` → ✗ exit 1 · not run (deadline): 1 / not run class: test_lanes.Lanes [ran] [world c30dcdb9a4] (2026-11-29T03:09:02Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedStandingAccept` → exit 0 · Ran 31 tests in 24.1s (31 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_a_getattr_or_posix_spawn_on_a_hook_path_blocks_accept 1s; cpu 30.6 s; waited 17 s of 24 s wall for a slot (71%), 156 s summed over jobs) / OK [ran] [tree 53a70128035b] [world c30dcdb9a4] (2026-11-29T03:11:07Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k a_spawn_named_in_a_docstring` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: SpeedStandingAccept 1s; cpu 2.0 s) / FAILED (1 classes: test_lanes.SpeedStandingAccept) [ran] [tree e55b9a5e8233] [world c30dcdb9a4] (2026-11-29T03:11:16Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedStandingAccept` → exit 0 · Ran 31 tests in 4.9s (31 jobs, 16 at a time; slowest: SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s, SpeedStandingAccept.test_a_getattr_or_posix_spawn_on_a_hook_path_blocks_accept 1s; cpu 26.0 s) / OK [ran] [tree 44760a96b448] [world c30dcdb9a4] (2026-11-29T03:11:41Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k a_new_lane_over_a_hand_deleted` → ✗ exit 1 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.7 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree e9013a6cb1e0] [world c30dcdb9a4] (2026-11-29T03:12:38Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k a_new_lane_over_a_hand_deleted -k test_rm_keeps_ignored -k test_a_task_whose_lane_folder` → exit 0 · Ran 3 tests in 4.1s (3 jobs, 16 at a time; slowest: Lanes.test_a_task_whose_lane_folder_is_gone_is_named_not_no_active_task 1s, Lanes.test_rm_keeps_ignored_files_and_frees_a_hand_deleted_lane 1s, Lanes.test_a_new_lane_over_a_hand_deleted_lane_prunes_the_stale_registration_and_starts 1s; cpu 3.3 s) / OK [ran] [tree 50ebd8320b65] [world c30dcdb9a4] (2026-11-29T03:12:48Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k test_a_landed_lanes_prep_diffs_its_merge` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.9 s) / OK [ran] [tree 160130290898] [world c30dcdb9a4] (2026-11-29T03:14:48Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k test_a_landed_lanes_prep_diffs_its_merge` → ✗ exit 1 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.9 s) / FAILED (1 classes: test_audit.DesignLens) [ran] [tree dd027ec08013] [world c30dcdb9a4] (2026-11-29T03:15:04Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k test_a_landed_lanes_prep_diffs_its_merge -k test_a_merged_lanes_prep_diffs -k test_a_prep_inside_its_own_lane` → exit 0 · Ran 3 tests in 3.4s (3 jobs, 16 at a time; slowest: DesignLens.test_a_prep_inside_its_own_lane_diffs_the_committed_work_not_an_empty_one 1s, DesignLens.test_a_merged_lanes_prep_diffs_its_own_merge_not_an_empty_one 1s, DesignLens.test_a_landed_lanes_prep_diffs_its_merge_once_the_lane_branch_is_gone 1s; cpu 3.4 s) / OK [ran] [tree 9ba0160425f2] [world c30dcdb9a4] (2026-11-29T03:15:17Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k test_ParkedResume_a_guard_refused` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: ParkedResume 0s; cpu 1.4 s) / FAILED (1 classes: test_serve.ParkedResume) [ran] [tree da2095e30404] [world c30dcdb9a4] (2026-11-29T03:15:48Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k test_ParkedResume -k test_ResumeCauseChanges` → exit 0 · Ran 11 tests in 2.7s (3 jobs, 16 at a time; slowest: ResumeCauseChanges 1s, ParkedResume 1s, ParkedResumeCap 0s; cpu 3.3 s) / OK [ran] [tree 1e67c28c7605] [world c30dcdb9a4] (2026-11-29T03:15:55Z)
- (step 5) `python3 plugin/tests/run.py test_lane_brief -k test_a_plan_gap_refuses -k test_every_criterion_green -k test_a_mixed_list` → exit 0 · Ran 3 tests in 2.9s (3 jobs, 16 at a time; slowest: AlreadyTrue.test_every_criterion_green_closes_the_task_with_the_runs_as_evidence_and_no_builder 1s, AlreadyTrue.test_a_mixed_list_briefs_only_the_red_criteria 1s, AlreadyTrue.test_a_plan_gap_refuses_the_brief_before_the_criteria_run_on_head 0s; cpu 3.0 s) / OK [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:16:45Z)
- (step 5) `python3 plugin/tests/run.py test_lane_brief -k test_a_plan_gap_refuses` → ✗ exit 1 · Ran 1 tests in 11.5s (1 jobs, 16 at a time; slowest: AlreadyTrue 1s; cpu 2.1 s; waited 9 s of 11 s wall for a slot (78%), 9 s summed over jobs) / FAILED (1 classes: test_lane_brief.AlreadyTrue) [ran] [tree b5247578a4d1] [world c30dcdb9a4] (2026-11-29T03:17:11Z)
- (step 5) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue` → exit 0 · Ran 24 tests in 16.6s (24 jobs, 16 at a time; slowest: AlreadyTrue.test_the_ready_sweep_stops_checking_when_its_total_is_spent_and_says_which_tasks_were_not_checked 2s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 2s, AlreadyTrue.test_a_timeout_is_red 1s; cpu 16.5 s; waited 15 s of 17 s wall for a slot (88%), 153 s summed over jobs) / OK [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:17:40Z)
- (step 3) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 262 tests in 70.4s (189 jobs, 16 at a time; slowest: BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 15s, BriefSizeReal.test_a_long_history_is_capped_by_size_and_every_brief_stays_under_8000 9s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 9s; cpu 231.7 s; waited 40 s of 70 s wall for a slot (57%), 378 s summed over jobs); 49 more green in the cache / OK [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:18:54Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 882 tests in 142.5s (619 jobs, 16 at a time; slowest: LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 61s, Land 12s, LaneR … r_called_stalled 9s; cpu 493.5 s; waited 110 s of 142 s wall for a slot (77%), 1034 s summed over jobs); 23 more green in the cache; flaky 1 (red before on these inputs, green now) / FAILED (4 classes: test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.BuilderChores.test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read) [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:21:19Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read` → ✗ exit 1 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.3 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:21:58Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop` → ✗ exit 1 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: RecoverAfterStop 1s; cpu 1.6 s) / FAILED (1 classes: test_lanes.RecoverAfterStop) [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:22:37Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DerivedChangelog` → ✗ exit 1 · Ran 26 tests in 8.7s (5 jobs, 16 at a time; slowest: DerivedChangelogLand.test_derived_changelog_fills_the_line_a_brief_with_close_fields_lacks 4s, DerivedChangelogLand.test_derived_changelog_closes_a_subject_only_lane_in_the_land 3s, DerivedChangelogLand.test_derived_changelog_refuses_a_subject_with_a_link_in_the_land 2s; cpu 7.5 s) / FAILED (1 classes: test_lanes.DerivedChangelog) [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:22:54Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict` → ✗ exit 1 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: BuilderChores 1s; cpu 1.6 s) / FAILED (1 classes: test_lanes.BuilderChores) [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:22:59Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 96 tests in 48.7s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, DocsImpactResolve 3s; cpu 41.8 s; waited 27 s of 49 s wall for a slot (56%), 196 s summed over jobs; left free slots to others: a priority run 5 s of 49 s wall); 76 more green in the cache / OK [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:23:54Z)
- (step 5) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:23:57Z)
- (step 5) `python3 plugin/tests/run.py test_lane_brief` → exit 0 · Ran 71 tests in 40.7s (45 jobs, 16 at a time; slowest: WorkingSet 2s, NoReportFile 2s, DependencyMerged 2s; cpu 50.7 s; waited 19 s of 41 s wall for a slot (47%), 206 s summed over jobs) / OK [ran] [tree 7831d557bb2c] [world c30dcdb9a4] (2026-11-29T03:25:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7831d557bb2c] (2026-11-29T03:35:35Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7831d557bb2c] (2026-11-29T03:36:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7831d557bb2c] (2026-11-29T03:36:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fdb0e82e5133] (2026-11-29T03:40:13Z)
- (audit intent) `fm audit run (findings deferred to T-7849)` → ok [tree fdb0e82e5133] (2026-11-29T03:40:13Z)
- (audit adversary) `fm audit run (findings deferred to T-7849)` → ok [tree fdb0e82e5133] (2026-11-29T03:40:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes test_audit` → exit 0 · Ran 1152 tests in 172.7s (714 jobs, 16 at a time; slowest: LaneRecovery 41s, AuditRun 37s, DesignLens 26s; cpu 697.6 s; waited 130 s of 173 s wall for a slot (75%), 1136 s summed over jobs; left free slots to others: fair share 14 s of 173 s wall) / OK [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:51:58Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: BuilderChores 1s; cpu 1.5 s) / OK [ran] [tree d68129508671] [world c30dcdb9a4] (2026-11-29T07:51:58Z)
- (audit intent) `Read the merged commit 77548a2adb in full: the speed gate's in_call filter (cli/lanes), the stale lane registration prune in lanes, the landed-merge diff in cmd_audit, and the plan gap refusal moved before the criteria run in builder_brief. Checked the new test additions in test_audit, test_lane_brief, test_lanes and test_serve.` → the speed gate ignores spawns only in docstrings or comments, prunes missing lane worktrees, diffs a landed lane's merge in audit prep, and refuses a plan gap before the criteria run; the diff does those four things [tree d68129508671] (2026-11-29T07:51:58Z)
- (audit adversary) `Read the merged commit 77548a2adb in full: the speed gate's in_call filter (cli/lanes), the stale lane registration prune in lanes, the landed-merge diff in cmd_audit, and the plan gap refusal moved before the criteria run in builder_brief. Checked the new test additions in test_audit, test_lane_brief, test_lanes and test_serve.` → in_call fails open (an unparsed hook file keeps counting spawns, so no spawn is hidden); the landed-merge branch runs only when the lane branch is gone and a landing exists; the prune only touches registrations whose worktree is missing; residual: a plan gap now refuses before the criteria run, so a criteria-only check no longer runs for a task with a gap [tree d68129508671] (2026-11-29T07:51:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3258fa538)` → as recorded before the merge, after lane tip c3258fa538 [tree c7e278fcd0b8] (2026-11-29T11:56:55Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3258fa538)` → as recorded before the merge, after lane tip c3258fa538 [tree c7e278fcd0b8] (2026-11-29T11:56:55Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3258fa538)` → as recorded before the merge, after lane tip c3258fa538 [tree c7e278fcd0b8] (2026-11-29T11:56:55Z)
## Log
- 2026-11-29T02:52:34Z created
- 2026-11-29T02:52:48Z criterion 1 verify: `python3 plugin/tests/run.py test_lanes test_audit_prep` → `python3 plugin/tests/run.py test_lanes test_audit`
- 2026-11-29T03:09:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7835.builder.md
- 2026-11-29T03:09:42Z focused
- 2026-11-29T03:09:42Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T04:18:06Z merged worktree-agent-ad61c6fb09b35777f in merge train
- 2026-11-29T04:55:36Z land: close refused: T-7835 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 5d3e6471594d c3258fa538 b5917b68dbe8
- 2026-11-29T05:56:07Z land: close refused: T-7835 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 5d3e6471594d c3258fa538 f792ccb0068f
- 2026-11-29T06:39:25Z land: close refused: T-7835 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 5d3e6471594d c3258fa538 c1a435d2b696
- 2026-11-29T07:39:07Z land: close refused: T-7835 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 5d3e6471594d c3258fa538 1489c312520f
- 2026-11-29T08:12:32Z land: close refused: T-7835 not finished, nothing ran: 1 thing missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ 5baa5bdea921 c3258fa538 1c980878cec9
- 2026-11-29T08:57:19Z land: close refused: T-7835 not finished, nothing ran: 1 thing missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); its lane is kept @ 5baa5bdea921 c3258fa538 38dc6a09e8cb
- 2026-11-29T11:57:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T11:57:15Z done
- 2026-11-29T11:57:15Z land: close commit pending
- 2026-11-29T12:13:10Z committed 67789cd738 (1 file)
- 2026-11-29T12:13:11Z land: close committed
- 2026-11-29T12:13:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad61c6fb09b35777f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-5731 [FEATURE M, blocked, 3 steps] Turn-cost ledger: count each refused Sampo command, guard refusal, hook timeout and…
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- the similar finished task took 3 steps
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the new tests in test_audit, test_lane_brief, test_lanes and test_serve, added with this fix, cover the docstring spawn, the landed-merge audit diff, the stale registration and the plan gap refusal
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Plan gaps
- failed first: step 2 lane start over a registered lane whose worktree is gone ([missing]) prunes the stale registration …
- failed first: step 4 resume_cause (lanes.py:1886) never resumes a guard_refused park (_stop kind 'guard'): the grant is …
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_audit.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_serve.py
- plugin/tests/test_lane_brief.py
- .fm-scratch/notes.txt
- .fm-scratch/base/README.txt
