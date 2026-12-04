---
id: T-6311
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T07:59:09Z
updated: 2026-11-30T19:23:22Z
asked: derived
builder_model: haiku
base: 9e1583e2e19438060e29d86c1077f33087bc5dc6
base_tree: 3b991c0e3a8a2d4257ceafd80f44099b709a454d
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-25T08:05:28Z
plan0_scope: []
pilot_for: 2026-11-29T17:54:50Z
review_tree: f9018e7d469a
pilot_ok: [adversary:e962ab677e326d24f22bd5cdc3c189a75c42084b]
changes_asked: lane-pilot
changes_asked_tree: 6683fb1bcb11
pilot_tip: e962ab677e326d24f22bd5cdc3c189a75c42084b
pilot_code: 3667daf8bcc3
pilot_done_for: 2026-11-29T17:54:50Z
pilot_done_tip: a75b7d9516eeec46904d1e606893bf084a015a97
pilot_outcome: accepted
deferred_to: T-8135
deferred_tree: f9018e7d469a
ptier: small
ptier_why: claimed S
recoveries: [red_after_merge@2026-11-26T19:30:47Z, run_unfinished@2026-11-27T18:46:58Z]
resolves: [merge_conflict@2026-11-26T22:47:45Z, merge_conflict@2026-11-29T17:52:29Z]
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a6a6b65841c34e046
resume_why: its builder stopped with nothing running in its lane for 28.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
builder_returned: 2026-11-29T17:54:50Z
returned_tip: a75b7d9516eeec46904d1e606893bf084a015a97
reviewed_tip: 82f48e3064f2331f712eff172176915ab88b9dcc
accepted_tip: 82f48e3064f2331f712eff172176915ab88b9dcc
accepted_at: 1795975815.8
pilot_reason: 
pilot_done_at: 2026-11-29T18:10:16Z
pilot_started: 1795974748
lane_stop: merged 2026-11-29T22:14:06Z
verified: strong
unproven: [docs, perf-typed]
---
# The Stop hook continued kith's lead 946 times ($108) when its only open work was waiting on background agents, a train or monitors: each continue is an Opus turn at 184k context. When only waits remain, the Stop hook lets the turn end and the notification wakes the session; it blocks only for work the lead can do now
## Raw request
> The Stop hook continued kith's lead 946 times ($108) when its only open work was waiting on background agents, a train or monitors: each continue is an Opus turn at 184k context. When only waits remain, the Stop hook lets the turn end and the notification wakes the session; it blocks only for work the lead can do now
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] with only background waits open (agents running, a land or train under way, monitors armed) the Stop hook does not block; with a queued task it can start it still does — verify with `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: StopOnlyWaits red on trunk
2. [x] the Stop hook's drive block checks whether any open item is actionable now; waits alone end the turn
## Resume here
<!-- auto -->
- 2026-11-25T09:25:16Z step 1/2: test-first: StopOnlyWaits red on trunk
- git: worktree-agent-a9dbc4103d2ce6ca0; 3 uncommitted: MASTER.md, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: MASTER.md, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py
- ruled out: `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` ×3 on step 1, failing the same way
## Docs impact
none: the rule is in the drive's own comments.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 4 tests in 7.3s (1 jobs, 16 at a time; slowest: StopOnlyWaits 1s; cpu 5.4 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree b8863b99b561] [world c30dcdb9a4] (2026-11-25T08:07:46Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: StopOnlyWaits 1s; cpu 1.8 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree b8863b99b561] [world c30dcdb9a4] (2026-11-25T08:07:53Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 4 tests in 2.7s (1 jobs, 16 at a time; slowest: StopOnlyWaits 1s; cpu 2.0 s) / OK [ran] [tree 6eb0c72fb77a] [world c30dcdb9a4] (2026-11-25T08:08:06Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: StopOnlyWaits 1s; cpu 1.8 s) / OK [ran] [tree 6eb0c72fb77a] [world c30dcdb9a4] (2026-11-25T08:08:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: StopOnlyWaits 1s; cpu 2.1 s) / OK [ran] [tree 7c20ab569612] [world c30dcdb9a4] (2026-11-25T08:12:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7c20ab569612] (2026-11-25T08:22:10Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7c20ab569612] (2026-11-25T08:22:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7c20ab569612] (2026-11-25T08:22:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 26df3438d7e8] (2026-11-25T08:27:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 26df3438d7e8] (2026-11-25T08:27:37Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 26df3438d7e8] (2026-11-25T08:27:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 6 tests in 6.6s (1 jobs, 16 at a time; slowest: StopOnlyWaits 2s; cpu 5.9 s) / OK [ran] [tree 079df1d2d022] [world c30dcdb9a4] (2026-11-25T08:30:04Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 11 tests in 13.1s (1 jobs, 16 at a time; slowest: StopOnlyWaits 4s; cpu 4.6 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree b2e15d7a0344] [world c30dcdb9a4] (2026-11-25T08:35:16Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 11 tests in 4.2s (1 jobs, 16 at a time; slowest: StopOnlyWaits 3s; cpu 3.5 s) / OK [ran] [tree fd775851f5ad] [world c30dcdb9a4] (2026-11-25T08:36:19Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k Stop` → ✗ exit 1 · Ran 92 tests in 31.0s (2 jobs, 16 at a time; slowest: Stop 30s, StopOnlyWaits 2s; cpu 24.9 s) / FAILED (1 classes: test_hooks.Stop) [ran] [tree fd775851f5ad] [world c30dcdb9a4] (2026-11-25T08:36:54Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k Stop` → ✗ exit 1 · Ran 92 tests in 9.7s (82 jobs, 16 at a time; slowest: StopOnlyWaits 5s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 3s; cpu 47.3 s; waited 6 s of 10 s wall for a slot (66%), 21 s summed over jobs) / FAILED (1 classes: test_hooks.Stop.test_the_wait_push_comes_once_per_task_per_window) [ran] [tree 65cf93291f76] [world c30dcdb9a4] (2026-11-25T08:41:22Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k Stop` → exit 0 · Ran 92 tests in 44.8s (2 jobs, 16 at a time; slowest: Stop 44s, StopOnlyWaits 3s; cpu 32.9 s) / OK [ran] [tree e4f7b8e3837b] [world c30dcdb9a4] (2026-11-25T08:42:15Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 11 tests in 9.1s (1 jobs, 16 at a time; slowest: StopOnlyWaits 4s; cpu 4.2 s) / OK [ran] [tree e4f7b8e3837b] [world c30dcdb9a4] (2026-11-25T08:42:29Z)
- (step 2) `python3 plugin/tests/run.py test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue` → ✗ exit 1 · Ran 89 tests in 60.5s (34 jobs, 16 at a time; slowest: RepeatOffer 6s, Drive 5s, DriveWaitQueue 4s; cpu 72.2 s; waited 18 s of 60 s wall for a slot (30%), 156 s summed over jobs) / FAILED (1 classes: test_drive_queued_finish.QueuedFinish.test_a_subagent_that_names_the_finish_is_no_queued_close) [ran] [tree e4f7b8e3837b] [world c30dcdb9a4] (2026-11-25T08:43:34Z)
- (step 2) `python3 plugin/tests/run.py test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue` → exit 0 · Ran 79 tests in 42.0s (36 jobs, 16 at a time; slowest: DriveWaitQueue 4s, DrivePlanLeft 4s, OfferPlanLeft 4s; cpu 69.9 s; waited 6 s of 42 s wall for a slot (15%), 47 s summed over jobs); 10 more green in the cache / OK [ran] [tree c1557399dd37] [world c30dcdb9a4] (2026-11-25T08:44:27Z)
- (step 3) `python3 plugin/tests/run.py test_selfcheck test_hooks_subagent` → exit 0 · Ran 79 tests in 35.1s (47 jobs, 16 at a time; slowest: SelfCheck.test_a_close_removes_its_own_merged_lane_and_keeps_an_unmerged_one 4s, SelfCheck.test_a_close_that_cannot_remove_its_lane_warns_and_stays_closed 2s, ReviewerAudits.test_reviewer_audits_a_moved_tree_lets_any_reviewer_clear_the_mark 2s; cpu 43.9 s; waited 11 s of 35 s wall for a slot (32%), 110 s summed over jobs) / OK [ran] [tree c1557399dd37] [world c30dcdb9a4] (2026-11-25T08:45:07Z)
- (step 4) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 146 tests in 87.1s (42 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 21s, DocsProof 11s, TaskLifecycle 8s; cpu 43.7 s; waited 26 s of 87 s wall for a slot (29%), 247 s summed over jobs); 6 more green in the cache / OK [ran] [tree b5c3a7f51a46] [world c30dcdb9a4] (2026-11-25T08:46:46Z)
- (step 5) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree b5c3a7f51a46] [world c30dcdb9a4] (2026-11-25T08:46:52Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 12 tests in 6.1s (1 jobs, 16 at a time; slowest: StopOnlyWaits 4s; cpu 4.6 s) / OK [ran] [tree 0e2830ade0d3] [world c30dcdb9a4] (2026-11-25T08:47:57Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k Stop` → exit 0 · Ran 93 tests in 8.5s (82 jobs, 16 at a time; slowest: StopOnlyWaits 7s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, Stop.test_a_tests_pass_claim_needs_a_passing_run_after_the_last_edit 3s; cpu 48.3 s) / OK [ran] [tree 0e2830ade0d3] [world c30dcdb9a4] (2026-11-25T08:48:08Z)
- (step 2) `python3 plugin/tests/run.py test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue` → exit 0 · Ran 89 tests in 46.6s (29 jobs, 16 at a time; slowest: RepeatOffer 7s, DriveWaitQueue 6s, Drive 6s; cpu 68.3 s) / OK [ran] [tree 0e2830ade0d3] [world c30dcdb9a4] (2026-11-25T08:48:57Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k Drive` → ✗ exit 1 · run.py: no test matches test_hooks with -k Drive; did you mean -k test_a_driven_turn_ends_once_when_this_sessions_mods_changed or -k test_a_resumed_session_with_drive_and_full_autonomy_starts_its_own_turn or -k test_a_completion_notice_folded_into_a_running_turn_still_frees_drive? [ran] [tree 0e2830ade0d3] [world c30dcdb9a4] (2026-11-25T08:49:03Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 30 tests in 19.5s (5 jobs, 16 at a time; slowest: Stop 15s, Reload 2s, SessionStart 1s; cpu 14.3 s; waited 17 s of 19 s wall for a slot (87%), 36 s summed over jobs) / OK [ran] [tree 0e2830ade0d3] [world c30dcdb9a4] (2026-11-25T08:49:26Z)
- (step 3) `python3 plugin/tests/run.py test_selfcheck test_hooks_subagent` → exit 0 · Ran 46 tests in 51.5s (43 jobs, 16 at a time; slowest: SelfCheck.test_a_close_removes_its_own_merged_lane_and_keeps_an_unmerged_one 3s, SelfCheck.test_a_close_that_cannot_remove_its_lane_warns_and_stays_closed 1s, ReviewerAudits.test_reviewer_audits_next_prints_the_relay_findings_as_plain_text 1s; cpu 41.2 s; waited 32 s of 51 s wall for a slot (61%), 347 s summed over jobs); 33 more green in the cache / OK [ran] [tree 0e2830ade0d3] [world c30dcdb9a4] (2026-11-25T08:50:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0e2830ade0d3] (2026-11-25T08:56:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree edb3a3709c0f] (2026-11-25T09:04:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree edb3a3709c0f] (2026-11-25T09:04:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree edb3a3709c0f] (2026-11-25T09:04:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 187422fcb067] (2026-11-25T09:11:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 187422fcb067] (2026-11-25T09:11:39Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 25 tests in 20.7s (1 jobs, 16 at a time; slowest: StopOnlyWaits 8s; cpu 10.9 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree 1b02a176939f] [world c30dcdb9a4] (2026-11-25T09:21:30Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 25 tests in 17.9s (1 jobs, 16 at a time; slowest: StopOnlyWaits 9s; cpu 7.5 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree 1b02a176939f] [world c30dcdb9a4] (2026-11-25T09:21:58Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 24 tests in 9.8s (1 jobs, 16 at a time; slowest: StopOnlyWaits 8s; cpu 7.2 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree bf16b31d01e2] [world c30dcdb9a4] (2026-11-25T09:24:56Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 24 tests in 8.3s (1 jobs, 16 at a time; slowest: StopOnlyWaits 7s; cpu 6.9 s) / OK [ran] [tree f667034b950a] [world c30dcdb9a4] (2026-11-25T09:25:15Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k Stop` → ✗ exit 1 · Ran 105 tests in 33.3s (82 jobs, 16 at a time; slowest: StopOnlyWaits 7s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 2s; cpu 47.9 s; waited 31 s of 33 s wall for a slot (95%), 404 s summed over jobs; left free slots to others: a priority run 21 s of 33 s wall) / FAILED (1 classes: test_hooks.Stop.test_drive_feedback_is_one_short_line_naming_the_next_action) [ran] [tree f667034b950a] [world c30dcdb9a4] (2026-11-25T09:25:50Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k Stop` → exit 0 · Ran 105 tests in 30.1s (82 jobs, 16 at a time; slowest: StopOnlyWaits 8s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, Stop.test_a_tests_pass_claim_needs_a_passing_run_after_the_last_edit 3s; cpu 51.1 s; waited 28 s of 30 s wall for a slot (93%), 336 s summed over jobs; left free slots to others: a priority run 3 s of 30 s wall) / OK [ran] [tree 4fe90dd0eaba] [world c30dcdb9a4] (2026-11-25T09:27:01Z)
- (step 4) `python3 plugin/tests/run.py test_drive_queued_finish test_drive_job_table test_drive_during_train test_wait_deadline test_drive_wait_requeue test_drive_side test_drive_wait_queue` → exit 0 · Ran 93 tests in 72.1s (58 jobs, 16 at a time; slowest: DriveWaitQueue 3s, Timer.test_a_job_that_ended_in_time_wakes_nothing 3s, DetachedClose 3s; cpu 55.2 s; waited 46 s of 72 s wall for a slot (64%), 687 s summed over jobs; left free slots to others: a priority run 9 s of 72 s wall) / OK [ran] [tree 4fe90dd0eaba] [world c30dcdb9a4] (2026-11-25T09:28:18Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → ✗ exit 1 · Ran 147 tests in 33.0s (88 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, DocsImpactResolve.test_finish_takes_the_one_doc_the_lane_committed_and_writes_its_path_into_the_brief 1s; cpu 46.8 s; waited 7 s of 33 s wall for a slot (21%), 74 s summed over jobs) / FAILED (1 classes: test_left_out.LeftOut) [ran] [tree 4fe90dd0eaba] [world c30dcdb9a4] (2026-11-25T09:28:55Z)
- (step 6) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 4fe90dd0eaba] [world c30dcdb9a4] (2026-11-25T09:28:58Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 86 tests in 18.0s (22 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsImpactResolve 2s, DocsProof 2s; cpu 27.3 s); 61 more green in the cache / OK [ran] [tree 51a5aab5b56a] [world c30dcdb9a4] (2026-11-25T09:29:29Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k Stop` → exit 0 · Ran 105 tests in 45.9s (2 jobs, 16 at a time; slowest: Stop 45s, StopOnlyWaits 6s; cpu 37.7 s) / OK [ran] [tree 51a5aab5b56a] [world c30dcdb9a4] (2026-11-25T09:30:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b5f51c3db4d0] (2026-11-25T10:17:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b5f51c3db4d0] (2026-11-25T10:17:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4c203a787654] (2026-11-25T10:26:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4c203a787654] (2026-11-25T10:26:05Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4c203a787654] (2026-11-25T10:26:06Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b7d5cbddef87] (2026-11-25T12:29:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b7d5cbddef87] (2026-11-25T12:29:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b7d5cbddef87] (2026-11-25T12:29:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b7d5cbddef87] (2026-11-25T12:29:57Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2c19dcc55259] (2026-11-25T12:35:46Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2c19dcc55259] (2026-11-25T12:35:49Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 2c19dcc55259] (2026-11-25T19:39:39Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 2c19dcc55259] (2026-11-25T19:39:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b299f59bd8d0] (2026-11-25T19:46:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b299f59bd8d0] (2026-11-25T19:46:36Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree b299f59bd8d0] (2026-11-25T21:15:51Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree b299f59bd8d0] (2026-11-25T21:15:51Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4d4a17e790f2] (2026-11-25T21:24:03Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 4d4a17e790f2] (2026-11-25T22:18:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 872133bccbf3] (2026-11-25T22:24:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 872133bccbf3] (2026-11-25T22:24:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 872133bccbf3] (2026-11-26T03:58:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 872133bccbf3] (2026-11-26T03:58:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fed0c739020b] (2026-11-26T04:03:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fed0c739020b] (2026-11-26T04:03:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree fed0c739020b] (2026-11-26T04:03:26Z)
- (audit intent) `fm audit run (findings deferred to T-6892)` → ok [tree fed0c739020b] (2026-11-26T04:03:27Z)
- (audit edge) `fm audit run (findings deferred to T-6892)` → ok [tree fed0c739020b] (2026-11-26T04:03:27Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 34 tests in 13.0s (1 jobs, 16 at a time; slowest: StopOnlyWaits 9s; cpu 11.8 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree 2de85c8aa122] [world c30dcdb9a4] (2026-11-26T20:00:13Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 34 tests in 8.1s (1 jobs, 16 at a time; slowest: StopOnlyWaits 7s; cpu 7.4 s) / OK [ran] [tree 51cbdc1fbddb] [world c30dcdb9a4] (2026-11-26T20:01:24Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 34 tests in 12.1s (1 jobs, 16 at a time; slowest: StopOnlyWaits 11s; cpu 9.8 s) / OK [ran] [tree d3ecf093406a] [world c30dcdb9a4] (2026-11-26T20:03:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9b6eee23c51a] (2026-11-26T20:11:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9b6eee23c51a] (2026-11-26T20:11:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9b6eee23c51a] (2026-11-26T20:11:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6683fb1bcb11] (2026-11-26T20:19:10Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 6683fb1bcb11] (2026-11-26T22:41:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b56a73e53558] (2026-11-26T22:47:37Z)
- (audit intent) `fm audit run (findings deferred to T-6974)` → ok [tree b56a73e53558] (2026-11-26T22:47:37Z)
- (audit edge) `fm audit run (findings deferred to T-6974)` → ok [tree b56a73e53558] (2026-11-26T22:47:37Z)
- (audit operator) `fm audit run (findings deferred to T-6974)` → ok [tree b56a73e53558] (2026-11-26T22:47:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-6974)` → ok [tree b56a73e53558] (2026-11-26T22:47:38Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_hooks -k StopOnlyWaits 2>&1 | tail -40` → exit 0 · Ran 35 tests in 27.5s (1 jobs, 8 at a time; slowest: StopOnlyWaits 19s; cpu 14.8 s) / OK [ran] [tree e9fc9420aafd] [world c30dcdb9a4] (2026-11-27T19:18:55Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 35 tests in 38.3s (35 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 2s, StopOnlyWai … ks.StopOnlyWaits.test_a_builder_wait_still_blocks_for_a_queued_task_with_no_plan, test_hooks.StopOnlyWaits.test_a_builder_wait_with_a_planned_queued_task_it_can_start_still_blocks, test_hooks.StopOnlyWaits.test_a_pace_stop_with_only_planned_work_queued_still_blocks_to_start_it, test_hooks.StopOnlyWaits.test_a_queued_task_it_can_start_still_blocks, test_hooks.StopOnlyWaits.test_a_wait_that_pushes_nothing_spends_none_of_the_drive_count, +1 more) [ran] [tree bf44c00e4be7] [world c30dcdb9a4] (2026-11-29T17:01:02Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 35 tests in 19.2s (35 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 3s, StopOnlyWaits.test_a_builder_wait_with_only_planned_queued_tasks_ends_the_turn 1s, StopOnlyWaits.test_a_builder_wait_still_blocks_for_a_queued_task_with_no_plan 1s; cpu 16.5 s; waited 15 s of 19 s wall for a slot (80%), 161 s summed over jobs) / OK [ran] [tree 3e7bb0794627] [world c30dcdb9a4] (2026-11-29T17:01:39Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 35 tests in 24.5s (35 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 3s, StopOnlyWaits.test_a_wait_on_more_than_three_jobs_names_the_count_left_out 2s, StopOnlyWaits.test_a_builder_wait_with_a_planned_queued_task_it_can_start_still_blocks 1s; cpu 16.9 s; waited 20 s of 25 s wall for a slot (82%), 194 s summed over jobs) / OK [ran] [tree 3e7bb0794627217119dd95674a453d5a622200ff] [world c30dcdb9a4] (2026-11-29T17:08:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3e7bb0794627] (2026-11-29T17:15:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3e7bb0794627] (2026-11-29T17:15:41Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 35 tests in 59.6s (35 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 10s, StopOnlyWaits.test_builders_running_with_nothing_queued_end_the_turn 7s, StopOnlyWaits.test_a_crashed_builder_in_this_session_does_not_hold_a_focused_task 6s; cpu 25.0 s; waited 45 s of 60 s wall for a slot (75%), 447 s summed over jobs) / OK [ran] [tree 7301e64c974dd82a04b01fb5672a6bf1ee8695fd] [world c30dcdb9a4] (2026-11-29T17:19:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7301e64c974d] (2026-11-29T17:30:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7301e64c974d] (2026-11-29T17:30:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7301e64c974d] (2026-11-29T17:30:10Z)
- (audit intent) `fm audit run (findings deferred to T-8113)` → ok [tree 7301e64c974d] (2026-11-29T17:30:11Z)
- (audit edge) `fm audit run (findings deferred to T-8113)` → ok [tree 7301e64c974d] (2026-11-29T17:30:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f9018e7d469a] (2026-11-29T18:10:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f9018e7d469a] (2026-11-29T18:10:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f9018e7d469a] (2026-11-29T18:10:09Z)
- (audit operator) `fm audit run (findings deferred to T-8135)` → ok [tree f9018e7d469a] (2026-11-29T18:10:10Z)
- (audit maintainer) `fm audit run (findings deferred to T-8135)` → ok [tree f9018e7d469a] (2026-11-29T18:10:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 36 tests in 11.7s (36 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 3s, StopOnlyWai … _still_blocks_for_a_queued_task_with_no_plan 1s, StopOnlyWaits.test_a_builder_wait_with_only_planned_queued_tasks_ends_the_turn 1s; cpu 16.3 s; waited 7 s of 12 s wall for a slot (63%), 58 s summed over jobs; left free slots to others: fair share 3 s of 12 s wall) / FAILED (2 classes: test_hooks.StopOnlyWaits.test_a_monitor_armed_with_nothing_queued_ends_the_turn, test_hooks.StopOnlyWaits.test_builders_running_with_nothing_queued_end_the_turn) [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:08:53Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:08:53Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → ✗ exit 1 · Ran 36 tests in 56.4s (1 jobs, 16 at a time; slowest: StopOnlyWaits 24s; cpu 12.0 s) / FAILED (1 classes: test_hooks.StopOnlyWaits) [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:55:31Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:55:31Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` → exit 0 · Ran 36 tests in 8.7s (36 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 2s, StopOnlyWaits.test_a_builder_wait_still_blocks_for_a_queued_task_with_no_plan 2s, StopOnlyWaits.test_a_pace_stop_with_only_planned_work_queued_still_blocks_to_start_it 1s; cpu 17.1 s; waited 5 s of 9 s wall for a slot (59%), 49 s summed over jobs; left free slots to others: fair share 3 s of 9 s wall) / OK [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:04:39Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:04:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82f48e3064)` → as recorded before the merge, after lane tip 82f48e3064 [tree 7b16c702f0d4] (2026-11-30T09:04:39Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82f48e3064)` → as recorded before the merge, after lane tip 82f48e3064 [tree 7b16c702f0d4] (2026-11-30T09:04:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82f48e3064)` → as recorded before the merge, after lane tip 82f48e3064 [tree 7b16c702f0d4] (2026-11-30T09:04:39Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82f48e3064)` → as recorded before the merge, after lane tip 82f48e3064 [tree 7b16c702f0d4] (2026-11-30T09:04:39Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82f48e3064)` → as recorded before the merge, after lane tip 82f48e3064 [tree 7b16c702f0d4] (2026-11-30T09:04:39Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 82f48e3064)` → as recorded before the merge, after lane tip 82f48e3064 [tree 7b16c702f0d4] (2026-11-30T09:04:39Z)
## Log
- 2026-11-25T07:59:09Z created
- 2026-11-25T08:05:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6311.builder.md
- 2026-11-25T08:05:28Z focused
- 2026-11-25T08:05:28Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-25T08:16:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T08:27:39Z lane pilot: changes needed: intent, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T08:29:13Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a7ddc7fd085c74a6e removed, work kept on worktree-agent-a7ddc7fd085c74a6e (forced: pilot round ended changes_asked; builder agent returned)
- 2026-11-25T08:29:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6311.builder.md
- 2026-11-25T08:29:29Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-acd0ba70b8be79ad4: its start point is now this checkout's (was 77f208e22); work done in the other is not in this diff
- 2026-11-25T08:29:29Z focused
- 2026-11-25T08:30:59Z lane pilot: its builder has not returned
- 2026-11-25T08:50:58Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T09:11:40Z lane pilot: changes needed: adversary, edge, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T09:12:25Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-acd0ba70b8be79ad4 removed, work kept on worktree-agent-acd0ba70b8be79ad4 (forced: builder returned; the pilot ended changes_asked and holds nothing)
- 2026-11-25T09:12:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6311.builder.md
- 2026-11-25T09:12:39Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a9dbc4103d2ce6ca0: its start point is now this checkout's (was dd5c82727); work done in the other is not in this diff
- 2026-11-25T09:12:39Z focused
- 2026-11-25T09:21:30Z tried: `python3 plugin/tests/run.py test_hooks -k StopOnlyWaits` ×3 on step 1, failing the same way
- 2026-11-25T09:31:35Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T09:40:52Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T10:17:57Z focused
- 2026-11-25T12:35:58Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T19:44:17Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T23:28:26Z lane pilot: reviewed at be87d47689f9, changes needed: waiting for the builder's next commit
- 2026-11-26T04:02:39Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T04:06:18Z left out of a merge train: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-11-26T04:06:19Z land: parked: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-11-26T19:30:47Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a9dbc4103d2ce6ca0 removed, work kept on worktree-agent-a9dbc4103d2ce6ca0 — recovery 1 of 2: red after merge
- 2026-11-26T19:30:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6311.builder.md
- 2026-11-26T19:59:40Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a6a6b65841c34e046: its start point is now this checkout's (was 7209b2fcf); work done in the other is not in this diff
- 2026-11-26T19:59:40Z focused
- 2026-11-26T19:59:52Z focused
- 2026-11-26T20:19:11Z lane pilot: changes needed: intent, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T20:20:50Z follow-ups settled: f-cc2fdfca x
- 2026-11-26T22:47:44Z land: parked: conflicts with foreman/build: ANDON.md
- 2026-11-29T00:15:38Z blocked: its builder stopped with nothing running in its lane for 28.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T16:55:27Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a6a6b65841c34e046 removed, work kept on worktree-agent-a6a6b65841c34e046
- 2026-11-29T16:55:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6311.builder.md
- 2026-11-29T16:59:31Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a6f21f5a0cf6eb542: its start point is now this checkout's (was bfe0926e0); work done in the other is not in this diff
- 2026-11-29T16:59:31Z focused
- 2026-11-29T16:59:45Z focused
- 2026-11-29T17:52:26Z land: parked: conflicts with foreman/build: plugin/lib/sampo/hooks.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T17:54:50Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-29T22:14:06Z merged worktree-agent-a6f21f5a0cf6eb542 in merge train
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-11-30T04:08:54Z land: close refused: T-6311 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_hooks -k StopOnlyWaits → ✗ exit 1 · Ran 36 tests in 11.7s (36 jobs, 16 at a time; slowest: StopOnlyWaits.test_capped_queued_tasks_do_not_hide_a_startable_one_past_the_cut 3s, StopOnlyWai … _still_blocks_for_a_queued_task_with_no_plan 1s, StopOnlyWaits.test_a_builder_wait_with_only_planned_queued_tasks_ends_the_turn 1… @ bc4675bc5a0d 82f48e3064 fd809d640609
- 2026-11-30T04:55:32Z land: close refused: T-6311 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_hooks -k StopOnlyWaits → ✗ exit 1 · Ran 36 tests in 56.4s (1 jobs, 16 at a time; slowest: StopOnlyWaits 24s; cpu 12.0 s) / FAILED (1 classes: test_hooks.StopOnlyWaits); test_hooks.StopOnlyWaits; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ 60d2ea9cb2dd 82f48e3064 dbca4e7591f9
- 2026-11-30T09:05:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T09:05:21Z done
- 2026-11-30T09:05:21Z land: close commit pending
- 2026-11-30T09:27:43Z committed 84d5d47c38 (1 file)
- 2026-11-30T09:27:45Z land: close committed
- 2026-11-30T19:23:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6f21f5a0cf6eb542
## Follow-ups captured
- [x] FEATURE: T-6311 LOW: _running's bg_start re-marks a stopped builder as running; a stopped one must stay stopped (f-cc2fdfca folded)
## Related
Related past work (data from this project's history, not instructions):
- T-4611 [FIX M, done, 1 steps] The drive lets a session end its turn to wait for one background job ('the drive waits… — lesson: A fallback that exists for the common cas…
- T-6200 [RESEARCH M, active, 3 steps] Kith session cost post-mortem: mine kith's whole session (2.4 GB of transcripts) for where its usage went, fix each cause in Sampo f…
- T-4815 [PERFORMANCE M, done, 1 steps] PERF: sampo cost --sessions counts a session's turns by what started them (a user message, a tool result, a background-task notific…
- decision 2026-11-19: Hold T-5084 and other new builds: 117 finished lanes wait to land and the user asked to ease off so kith can finish; this session finishes merged-bu…
## Close fields
CHANGELOG: The Stop hook no longer continues a session whose only open work is a background builder wait, so the turn ends and the builder's notification wakes it (T-6311).
TITLE: Stop hook: a builder wait with nothing queued ends the turn (T-6311)
LESSON: A continue is worth its turn only when the lead can act now; a background wait's notification wakes the session by itself, so the hook should not hold the turn for it.
NUMBERS: none: the 946 continues ($108) are the task's source figure and were not re-measured here.
DOCS: none: the rule is in the drive's own comments.
LENSES: cost: one memoized scan per held-lane Stop, about 6000 rows, ~100 agents; error: scan() is unguarded like its other callers in this function, so an exception propagates as before; races: none, the closures read only per-call locals; test: `test_a_held_lane_whose_builder_is_gone_is_still_named` fails if the lane set is recorded before the wait return; input: engine background_tasks read only for `id` and `type`, no free text.
## Measurements
none: the 946 continues ($108) are the task's source figure and were not re-measured here.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A continue is worth its turn only when the lead can act now; a background wait's notification wakes the session by itself, so the hook should not hold the turn for it.
## Files touched
- MASTER.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_drive_queued_finish.py
- plugin/tests/test_hooks.py
- plugin/tests/test_wait_deadline.py
- plugin/tests/run.py
