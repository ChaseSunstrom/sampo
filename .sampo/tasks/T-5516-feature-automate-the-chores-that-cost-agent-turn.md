---
id: T-5516
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:51:27Z
updated: 2026-12-03T19:39:22Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-22T02:22:41Z
plan0_scope: []
builder_returned: 2026-11-22T03:18:49Z
reviewed_tip: 2f5208cc4fcd31acc0618ae6ff667fee1b6e2e04
accepted_at: 1795322931.2
lane_stop: merged 2026-11-22T08:00:12Z
lane_stop_tip: 64fea00d8dc53f97a20e0a16f194294b7cd23287
changes_asked: aef394365790178ab
changes_asked_at: 2026-11-22T04:41:45Z
changes_asked_tree: 5ee354c8ea7e
verified: strong
unproven: [docs, meaning, ui-unshot]
---
# FEATURE: automate the chores that cost agent turns, measured from one session's turns…
## Raw request
> FEATURE: automate the chores that cost agent turns, measured from one session's turns (2026-11-21): (1) a reviewer's report records its own lens audits (verdict + how + result) instead of the lead typing sampo task audit per lens; (2) a reviewer's 'changes needed' is relayed to the same builder automatically (the lead only reads the summary); (3) a builder that ended with work uncommitted is recovered by the tick, not on the lead's next turn; (4) a builder report's CHANGELOG/TITLE/LESSON/DOCS lines are applied at land, so no hand close for a missing CHANGELOG line; (5) sampo task plan --file PLANS.json writes Interpretation/Approach/criteria/steps for many tasks in one call (today an ops script); (6) the land's hand-close leftovers are grouped by reason with the one command that clears each group. Done when a measured lane needs at most 3 lead turns from brief to landed (today ~8). User 2026-11-21: 'more stuff should be automated to help with cost and speed, so agents don't need to do things, as much as possible, and prevent turns'
## Interpretation
1. The user wants agents to spend fewer turns on chores code can do. Measured in this session: after a reviewer returns, the lead types an audit per lens (4-5 calls), sampo lane accept then refuses audits recorded by sampo task audit and wants them again on its own command; a choice under 80% needs a rival read whose 7-8 lines the lead resolves one call each; plans for many tasks go through an ops script because no verb takes a plan file. Done when a reviewer's approve records its own lens audits, accept honours audits already recorded at the lane tip, dissent lines resolve in one call, and sampo task plan --file writes many plans.
2. A wider reading that also relaunches stopped builders headless: kept as its own follow-up (it needs claude -p builders and a session check).
## Assumptions (confidence)
## Acceptance criteria
- [x] a reviewer's approve report records one audit per lens heading for the task it names; changes needed records none and marks the lane — verify with `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits`
- [x] lane accept counts audits recorded after the lane tip's commit, from sampo task audit too — verify with `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded`
- [x] dissent resolves several lines in one call — verify with `python3 plugin/tests/run.py test_dissent -k several`
- [x] sampo task plan --file writes each task's plan from a JSON list — verify with `python3 plugin/tests/run.py test_task_plan`
- [x] the land's summary groups the hand-close leftovers by reason, each group with the one command that clears it — verify with `python3 plugin/tests/run.py test_lane_land -k hand_close_groups`
## Non-goals
- (3) a builder that ended with work uncommitted is recovered by the tick: its own follow-up (needs claude -p builders and a lead-session check); held by the discovered allowance today, filed when there is room.
- User 2026-11-21: 'more stuff should be automated to help with cost and speed': the four criteria and the hand-close grouping are this task's share; the lead-calls-per-lane measure is read from the ledger after landing, not gated here.
## Approach (options → choice → why)
1) Four chores into code: hooks.subagent_stop for a reviewer whose verdict is approve or approve with nits records an audit per '## lens:' heading for the task it names (how: the reviewer and its agent id; result: the verdict and finding count), and 'changes needed' marks the lane so sampo next names the relay with the findings inline; lane accept counts audits recorded after the lane tip's commit time, whoever recorded them; sampo task dissent ID resolve takes several numbers per reason ('1,2,4' 'adopted: …'); sampo task plan --file PLANS.json applies Interpretation, Approach, criteria and steps for a list of tasks. Fails if a reviewer's report has no lens headings (then nothing is recorded and the lead does it as today).
2) use what exists: the hook already parses reviewer findings (slanes.reviewer_findings) and close fields (T-3500); extend only those two. Fails: accept's double entry and the dissent ritual stay.
3) do less: only the reviewer auto-audit. Fails: it saves 4 calls of the ~12 a lane costs the lead.
Choice 1 (80%): each is local to one function with a test, and together they cut a lane's lead calls from about 12 to about 4.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests for the four criteria; see them fail
2. [x] reviewer auto-audit in subagent_stop; accept counts recorded audits
3. [x] dissent several-per-call; task plan --file
4. [x] run the criteria narrowly
## Resume here
<!-- auto -->
- 2026-11-22T03:04:08Z step 4/4: run the criteria narrowly
- git: worktree-agent-abc5831476557ed1c; 7 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_hooks_subagent.py, plugin/tests/test_lanes.py, plugin/tests/test_task_plan.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_hooks_subagent.py, plugin/tests/test_task_plan.py, plugin/lib/sampo/cli.py
## Docs impact
none: the usage text lives in cli.py and the test docs are unchanged.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits` → ✗ exit 1 · Ran 5 tests in 7.6s (1 jobs, 16 at a time; slowest: ReviewerAudits 3s; cpu 2.2 s) / FAILED (1 classes: test_hooks_subagent.ReviewerAudits) [ran] [tree 06e4df059902] [world c30dcdb9a4] (2026-11-22T02:28:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded` → ✗ exit 1 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: RecordedAuditsCount 1s; cpu 1.4 s) / FAILED (1 classes: test_lanes.RecordedAuditsCount) [ran] [tree 06e4df059902] [world c30dcdb9a4] (2026-11-22T02:28:53Z)
- (step 1) `python3 plugin/tests/run.py test_dissent -k several` → ✗ exit 1 · Ran 2 tests in 8.5s (1 jobs, 16 at a time; slowest: DissentSeveral 2s; cpu 1.5 s) / FAILED (1 classes: test_dissent.DissentSeveral) [ran] [tree 06e4df059902] [world c30dcdb9a4] (2026-11-22T02:29:07Z)
- (step 1) `python3 plugin/tests/run.py test_task_plan` → ✗ exit 1 · Ran 5 tests in 12.3s (1 jobs, 16 at a time; slowest: TaskPlanFile 2s; cpu 4.1 s) / FAILED (1 classes: test_task_plan.TaskPlanFile) [ran] [tree 06e4df059902] [world c30dcdb9a4] (2026-11-22T02:29:23Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k hand_close_groups` → ✗ exit 1 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: HandCloseGroups 1s; cpu 2.2 s) / FAILED (1 classes: test_lane_land.HandCloseGroups) [ran] [tree 06e4df059902] [world c30dcdb9a4] (2026-11-22T02:29:28Z)
- (step 2) `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits` → ✗ exit 1 · Ran 5 tests in 2.7s (1 jobs, 16 at a time; slowest: ReviewerAudits 1s; cpu 1.5 s) / FAILED (1 classes: test_hooks_subagent.ReviewerAudits) [ran] [tree 42ce3768b5ad] [world c30dcdb9a4] (2026-11-22T02:31:00Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded` → ✗ exit 1 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: RecordedAuditsCount 0s; cpu 0.9 s) / FAILED (1 classes: test_lanes.RecordedAuditsCount) [ran] [tree 42ce3768b5ad] [world c30dcdb9a4] (2026-11-22T02:31:03Z)
- (step 2) `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits` → exit 0 · Ran 5 tests in 4.2s (1 jobs, 16 at a time; slowest: ReviewerAudits 3s; cpu 2.2 s) / OK [ran] [tree bf033386a2f0] [world c30dcdb9a4] (2026-11-22T02:32:51Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: RecordedAuditsCount 1s; cpu 1.3 s) / OK [ran] [tree bf033386a2f0] [world c30dcdb9a4] (2026-11-22T02:32:55Z)
- (step 2) `python3 plugin/tests/run.py test_accept_check test_lane_accept_audit` → exit 0 · Ran 14 tests in 9.7s (4 jobs, 16 at a time; slowest: SizedDeadline 3s, RepoShape 2s, MergeTip 1s; cpu 11.6 s); 76 more green in the cache / OK [ran] [tree 9065a07a00fe] [world c30dcdb9a4] (2026-11-22T02:33:53Z)
- (step 3) `python3 plugin/tests/run.py test_dissent` → ✗ exit 1 · Ran 4 tests in 4.1s (1 jobs, 16 at a time; slowest: DissentSeveral 1s; cpu 2.9 s) / FAILED (1 classes: test_dissent.DissentSeveral) [ran] [tree 47348531c683] [world c30dcdb9a4] (2026-11-22T02:35:36Z)
- (step 3) `python3 plugin/tests/run.py test_task_plan` → ✗ exit 1 · Ran 5 tests in 3.2s (1 jobs, 16 at a time; slowest: TaskPlanFile 1s; cpu 2.7 s) / FAILED (1 classes: test_task_plan.TaskPlanFile) [ran] [tree 47348531c683] [world c30dcdb9a4] (2026-11-22T02:35:40Z)
- (step 3) `python3 plugin/tests/run.py test_dissent` → exit 0 · Ran 4 tests in 7.6s (1 jobs, 16 at a time; slowest: DissentSeveral 1s; cpu 6.3 s) / OK [ran] [tree 42533852361f] [world c30dcdb9a4] (2026-11-22T02:35:59Z)
- (step 3) `python3 plugin/tests/run.py test_task_plan` → exit 0 · Ran 5 tests in 9.6s (1 jobs, 16 at a time; slowest: TaskPlanFile 1s; cpu 7.0 s) / OK [ran] [tree 42533852361f] [world c30dcdb9a4] (2026-11-22T02:36:10Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k hand_close_groups` → ✗ exit 1 · Ran 1 tests in 5.5s (1 jobs, 16 at a time; slowest: HandCloseGroups 2s; cpu 2.7 s) / FAILED (1 classes: test_lane_land.HandCloseGroups) [ran] [tree b96257a27b82] [world c30dcdb9a4] (2026-11-22T02:38:16Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k hand_close_groups` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: HandCloseGroups 2s; cpu 2.6 s) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:38:29Z)
- (step 4) `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits` → exit 0 · Ran 5 tests in 3.7s (1 jobs, 16 at a time; slowest: ReviewerAudits 2s; cpu 2.1 s) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:38:37Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: RecordedAuditsCount 1s; cpu 1.3 s) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:38:41Z)
- (step 4) `python3 plugin/tests/run.py test_dissent -k several` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: DissentSeveral 1s; cpu 1.4 s) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:38:44Z)
- (step 4) `python3 plugin/tests/run.py test_task_plan` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 5 more green in the cache / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:38:50Z)
- (step 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_task_plan` → exit 0 · Ran 5 tests in 2.4s (1 jobs, 16 at a time; slowest: TaskPlanFile 1s; cpu 1.6 s) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:38:56Z)
- (step 4) `python3 plugin/tests/run.py test_lane_land -k hand_close_groups` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: HandCloseGroups 2s; cpu 2.6 s) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:39:01Z)
- (step 4) `python3 plugin/tests/run.py test_accept_check test_lane_accept_audit` → exit 0 · Ran 90 tests in 25.3s (26 jobs, 16 at a time; slowest: Review 7s, SizedDeadline 4s, Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 3s; cpu 36.1 s; waited 11 s of 25 s wall for a slot (42%), 116 s summed over jobs) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:39:31Z)
- (step 4) `python3 plugin/tests/run.py test_lane_land --deadline 540` → exit 0 · Ran 62 tests in 97.4s (60 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 16s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 12s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 11s; cpu 125.6 s; waited 73 s of 97 s wall for a slot (75%), 714 s summed over jobs) / OK [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:41:11Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → ✗ exit 1 · Ran 182 tests in 64.9s (86 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 32s, Looking 12s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 11s; cpu 283.2 s; waited 41 s of 65 s wall for a slot (63%), 418 s summed over jobs); 533 more green in the cache / FAILED (3 classes: test_run.EnvClassified, test_docs.PluginFiles, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one) [ran] [tree 1a775609025f] [world c30dcdb9a4] (2026-11-22T02:45:15Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits` → ✗ exit 1 · Ran 9 tests in 8.9s (1 jobs, 16 at a time; slowest: ReviewerAudits 4s; cpu 2.9 s) / FAILED (1 classes: test_hooks_subagent.ReviewerAudits) [ran] [tree 9f5c1b07c6d6] [world c30dcdb9a4] (2026-11-22T02:54:36Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits` → exit 0 · Ran 9 tests in 6.7s (1 jobs, 16 at a time; slowest: ReviewerAudits 5s; cpu 3.0 s) / OK [ran] [tree 4daed641f45a] [world c30dcdb9a4] (2026-11-22T02:54:58Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k ReviewerVerdictAndLenses` → ✗ exit 1 · Ran 7 tests in 1.5s (1 jobs, 16 at a time; slowest: ReviewerVerdictAndLenses 0s; cpu 1.0 s) / FAILED (1 classes: test_hooks_subagent.ReviewerVerdictAndLenses) [ran] [tree b3bcbea3e9d4] [world c30dcdb9a4] (2026-11-22T02:55:37Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k ReviewerVerdictAndLenses` → exit 0 · Ran 7 tests in 1.5s (1 jobs, 16 at a time; slowest: ReviewerVerdictAndLenses 0s; cpu 1.1 s) / OK [ran] [tree 2c24d59764ab] [world c30dcdb9a4] (2026-11-22T02:55:49Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k ReviewerAudits` → ✗ exit 1 · Ran 14 tests in 25.3s (1 jobs, 16 at a time; slowest: ReviewerAudits 12s; cpu 7.2 s) / FAILED (1 classes: test_hooks_subagent.ReviewerAudits) [ran] [tree 2ca144c86686] [world c30dcdb9a4] (2026-11-22T02:56:57Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k ReviewerAudits` → exit 0 · Ran 14 tests in 40.2s (1 jobs, 16 at a time; slowest: ReviewerAudits 21s; cpu 7.6 s; waited 16 s of 40 s wall for a slot (39%), 16 s summed over jobs) / OK [ran] [tree db03b3867c3a] [world c30dcdb9a4] (2026-11-22T02:58:11Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_lanes -k RecordedAuditsCount` → ✗ exit 1 · Ran 4 tests in 5.5s (1 jobs, 16 at a time; slowest: RecordedAuditsCount 2s; cpu 1.9 s) / FAILED (1 classes: test_lanes.RecordedAuditsCount) [ran] [tree c2aa485af760] [world c30dcdb9a4] (2026-11-22T03:00:00Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_lanes -k RecordedAuditsCount` → exit 0 · Ran 4 tests in 4.7s (1 jobs, 16 at a time; slowest: RecordedAuditsCount 3s; cpu 2.0 s) / OK [ran] [tree 89d581781aaf] [world c30dcdb9a4] (2026-11-22T03:00:24Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_accept_check test_lane_accept_audit` → exit 0 · Ran 6 tests in 11.9s (2 jobs, 16 at a time; slowest: QueuedFlag 3s, Fresh 2s; cpu 9.0 s); 84 more green in the cache / OK [ran] [tree 89d581781aaf] [world c30dcdb9a4] (2026-11-22T03:01:09Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k next_names` → ✗ exit 1 · Ran 2 tests in 3.0s (1 jobs, 16 at a time; slowest: ReviewerAudits 1s; cpu 1.6 s) / FAILED (1 classes: test_hooks_subagent.ReviewerAudits) [ran] [tree 7c7d90929595] [world c30dcdb9a4] (2026-11-22T03:01:45Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k next_names` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: ReviewerAudits 1s; cpu 1.5 s) / OK [ran] [tree de8905320433] [world c30dcdb9a4] (2026-11-22T03:02:01Z)
- (ac 4) `nice -n 10 python3 plugin/tests/run.py test_task_plan` → ✗ exit 1 · Ran 10 tests in 4.4s (1 jobs, 16 at a time; slowest: TaskPlanFile 2s; cpu 3.7 s) / FAILED (1 classes: test_task_plan.TaskPlanFile) [ran] [tree 145974838a66] [world c30dcdb9a4] (2026-11-22T03:03:35Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_task_plan` → ✗ exit 1 · Ran 10 tests in 4.8s (1 jobs, 16 at a time; slowest: TaskPlanFile 1s; cpu 3.9 s) / FAILED (1 classes: test_task_plan.TaskPlanFile) [ran] [tree b74e3a77e325] [world c30dcdb9a4] (2026-11-22T03:03:45Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_task_plan` → ✗ exit 1 · Ran 10 tests in 16.8s (1 jobs, 16 at a time; slowest: TaskPlanFile 5s; cpu 4.8 s) / FAILED (1 classes: test_task_plan.TaskPlanFile) [ran] [tree ee2412a2ea05] [world c30dcdb9a4] (2026-11-22T03:05:34Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_task_plan` → exit 0 · Ran 10 tests in 19.7s (10 jobs, 16 at a time; slowest: TaskPlanFile.test_a_missing_file_or_a_non_list_is_refused 1s, TaskPlanFile.test_a_task_with_criteria_needs_replan 1s, TaskPlanFile.test_plan_file_accepts_an_object_with_a_plans_key 1s; cpu 9.7 s) / OK [ran] [tree 623dacc42c5c] [world c30dcdb9a4] (2026-11-22T03:06:01Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_dissent -k answered` → ✗ exit 1 · Ran 2 tests in 5.0s (1 jobs, 16 at a time; slowest: DissentSeveral 1s; cpu 1.5 s) / FAILED (1 classes: test_dissent.DissentSeveral) [ran] [tree 981a42ef1f75] [world c30dcdb9a4] (2026-11-22T03:06:28Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_dissent` → exit 0 · Ran 6 tests in 11.8s (1 jobs, 16 at a time; slowest: DissentSeveral 3s; cpu 8.1 s) / OK [ran] [tree e1f5fb7a8347] [world c30dcdb9a4] (2026-11-22T03:06:46Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent -k ReviewerVerdictAndLenses` → ✗ exit 1 · Ran 9 tests in 2.4s (1 jobs, 16 at a time; slowest: ReviewerVerdictAndLenses 0s; cpu 1.1 s) / FAILED (1 classes: test_hooks_subagent.ReviewerVerdictAndLenses) [ran] [tree b15fc42512a0] [world c30dcdb9a4] (2026-11-22T03:07:13Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_hooks_subagent` → exit 0 · Ran 25 tests in 37.7s (2 jobs, 16 at a time; slowest: ReviewerAudits 23s, ReviewerVerdictAndLenses 0s; cpu 17.8 s) / OK [ran] [tree b880f2c9fdb2] [world c30dcdb9a4] (2026-11-22T03:08:08Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_reviewer_findings test_audit` → ✗ exit 1 · Ran 52 tests in 44.9s (43 jobs, 16 at a time; slowest: AuditSurvives 4s, ReviewerFindings 3s, AuditRun.test_one_verdict_per_lens_and_the_findings 3s; cpu 39.0 s; waited 23 s of 45 s wall for a slot (50%), 253 s summed over jobs); 22 more green in the cache / FAILED (1 classes: test_reviewer_findings.ReviewerFindings) [ran] [tree b880f2c9fdb2] [world c30dcdb9a4] (2026-11-22T03:08:59Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_reviewer_findings test_audit` → exit 0 · Ran 30 tests in 42.9s (23 jobs, 16 at a time; slowest: ImportCards 3s, ReviewerFindings 2s, AuditRun.test_one_verdict_per_lens_and_the_findings 2s; cpu 27.6 s; waited 20 s of 43 s wall for a slot (46%), 164 s summed over jobs); 44 more green in the cache / OK [ran] [tree a3934cc7f517] [world c30dcdb9a4] (2026-11-22T03:10:04Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → ✗ exit 1 · Ran 468 tests in 174.6s (242 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 49s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 36s, Outward.test_schedulers_and_guarded_tools_defer 24s; cpu 586.2 s; waited 154 s of 175 s wall for a slot (88%), 1742 s summed over jobs); 252 more green in the cache / FAILED (3 classes: test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one, test_run.EnvClassified, test_docs.PluginFiles) [ran] [tree a3934cc7f517] [world c30dcdb9a4] (2026-11-22T03:13:10Z)
- `nice -n 10 python3 plugin/tests/run.py test_task_plan test_dissent test_reviewer_findings` → ✗ exit 1 · Ran 20 tests in 22.3s (12 jobs, 16 at a time; slowest: DissentSeveral 2s, ReviewerFindings 2s, TaskPlanFile.test_plan_file_accepts_an_object_with_a_plans_key 1s; cpu 17.0 s) / FAILED (10 classes: test_dissent.DissentSeveral, test_task_plan.TaskPlanFile.test_a_task_with_criteria_needs_replan, test_task_plan.TaskPlanFile.test_plan_file_accepts_an_object_with_a_plans_key, test_task_plan.TaskPlanFile.test_a_field_cannot_write_a_section_or_an_audit, test_task_plan.TaskPlanFile.test_a_secret_in_a_field_is_redacted, +5 more) (start tree + this task's tests) [ran] [tree a3934cc7f517] [world c30dcdb9a4] (2026-11-22T03:14:17Z)
- `nice -n 10 python3 plugin/tests/run.py test_task_plan test_dissent test_reviewer_findings` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 20 more green in the cache / OK [ran] [tree a3934cc7f517] [world c30dcdb9a4] (2026-11-22T03:14:17Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_drive_plan_left` → exit 0 · Ran 9 tests in 15.3s (2 jobs, 16 at a time; slowest: DrivePlanLeft 4s, OfferPlanLeft 4s; cpu 13.5 s) / OK [ran] [tree a3934cc7f517] [world c30dcdb9a4] (2026-11-22T03:15:11Z)
- (audit intent) `fm-reviewer (Sonnet) five-lens review of the T-5516 diff, then a builder fix round on 64fea00d8 with a test per item, merged with trunk at 4cdc7bcb1` → approve after fix round: all 9 review and security items fixed and tested; trunk merge keeps both test classes, RecordedAuditsCount and LaneStart green [tree e75a2b90f67f] (2026-11-22T03:19:30Z)
- (audit adversary) `fm-reviewer (Sonnet) five-lens review of the T-5516 diff, then a builder fix round on 64fea00d8 with a test per item, merged with trunk at 4cdc7bcb1` → approve after fix round: all 9 review and security items fixed and tested; trunk merge keeps both test classes, RecordedAuditsCount and LaneStart green [tree e75a2b90f67f] (2026-11-22T03:19:30Z)
- (audit edge) `fm-reviewer (Sonnet) five-lens review of the T-5516 diff, then a builder fix round on 64fea00d8 with a test per item, merged with trunk at 4cdc7bcb1` → approve after fix round: all 9 review and security items fixed and tested; trunk merge keeps both test classes, RecordedAuditsCount and LaneStart green [tree e75a2b90f67f] (2026-11-22T03:19:30Z)
- (audit operator) `fm-reviewer (Sonnet) five-lens review of the T-5516 diff, then a builder fix round on 64fea00d8 with a test per item, merged with trunk at 4cdc7bcb1` → approve after fix round: all 9 review and security items fixed and tested; trunk merge keeps both test classes, RecordedAuditsCount and LaneStart green [tree e75a2b90f67f] (2026-11-22T03:19:31Z)
- (audit maintainer) `fm-reviewer (Sonnet) five-lens review of the T-5516 diff, then a builder fix round on 64fea00d8 with a test per item, merged with trunk at 4cdc7bcb1` → approve after fix round: all 9 review and security items fixed and tested; trunk merge keeps both test classes, RecordedAuditsCount and LaneStart green [tree e75a2b90f67f] (2026-11-22T03:19:31Z)
- (audit intent) `fm-reviewer (Sonnet) verified round 1 (7923ad4e2) on 2026-11-22; the main thread read round 2 (2f5208cc4: _LENS_HEAD separator shape, the _clean_suffix allowlist, _report_lines fences) against that review` → approve: non-lens headings no longer record audits; the same-second race and relay fixes verified [tree 75dd086a9fb8] (2026-11-22T04:48:49Z)
- (audit adversary) `fm-reviewer (Sonnet) verified round 1 (7923ad4e2) on 2026-11-22; the main thread read round 2 (2f5208cc4: _LENS_HEAD separator shape, the _clean_suffix allowlist, _report_lines fences) against that review` → approve: the lens suffix is an allowlist after NFKC and whitespace collapse; fenced and indented headings are quoted text; an unknown suffix fails safe [tree 75dd086a9fb8] (2026-11-22T04:48:50Z)
- (audit edge) `fm-reviewer (Sonnet) verified round 1 (7923ad4e2) on 2026-11-22; the main thread read round 2 (2f5208cc4: _LENS_HEAD separator shape, the _clean_suffix allowlist, _report_lines fences) against that review` → approve with nits: LOW 'approve with nits: <clause>' reads unclean and is left for the lead (fail-safe) [tree 75dd086a9fb8] (2026-11-22T04:48:50Z)
- (audit operator) `fm-reviewer (Sonnet) verified round 1 (7923ad4e2) on 2026-11-22; the main thread read round 2 (2f5208cc4: _LENS_HEAD separator shape, the _clean_suffix allowlist, _report_lines fences) against that review` → approve [tree 75dd086a9fb8] (2026-11-22T04:48:50Z)
- (audit maintainer) `fm-reviewer (Sonnet) verified round 1 (7923ad4e2) on 2026-11-22; the main thread read round 2 (2f5208cc4: _LENS_HEAD separator shape, the _clean_suffix allowlist, _report_lines fences) against that review` → approve with nits: LOW _FINDING =re.compile spacing [tree 75dd086a9fb8] (2026-11-22T04:48:50Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits` → exit 0 · Ran 20 tests in 2.2s (20 jobs, 16 at a time; slowest: ReviewerAudits.test_reviewer_audits_a_moved_tree_lets_any_reviewer_clear_the_mark 1s, ReviewerAudits.test_reviewer_audits_next_names_no_relay_once_cleared 1s, ReviewerAudits.test_reviewer_audits_next_prints_the_relay_findings_as_plain_text 1s; cpu 10.9 s) / OK [ran] [tree eff8aa05ea2d] [world c30dcdb9a4] (2026-11-22T11:42:59Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: RecordedAuditsCount 0s; cpu 0.9 s) / OK [ran] [tree eff8aa05ea2d] [world c30dcdb9a4] (2026-11-22T11:42:59Z)
- (ac 3) `python3 plugin/tests/run.py test_dissent -k several` → exit 0 · Ran 2 tests in 1.1s (1 jobs, 16 at a time; slowest: DissentSeveral 0s; cpu 0.9 s) / OK [ran] [tree eff8aa05ea2d] [world c30dcdb9a4] (2026-11-22T11:42:59Z)
- (ac 4) `python3 plugin/tests/run.py test_task_plan` → exit 0 · Ran 11 tests in 5.7s (1 jobs, 16 at a time; slowest: TaskPlanFile 1s; cpu 5.4 s) / OK [ran] [tree eff8aa05ea2d] [world c30dcdb9a4] (2026-11-22T11:42:59Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_land -k hand_close_groups` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: HandCloseGroups 1s; cpu 1.7 s) / OK [ran] [tree eff8aa05ea2d] [world c30dcdb9a4] (2026-11-22T11:42:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2f5208cc4)` → as recorded before the merge, after lane tip 2f5208cc4 [tree eff8aa05ea2d] (2026-11-22T11:42:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2f5208cc4)` → as recorded before the merge, after lane tip 2f5208cc4 [tree eff8aa05ea2d] (2026-11-22T11:42:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2f5208cc4)` → as recorded before the merge, after lane tip 2f5208cc4 [tree eff8aa05ea2d] (2026-11-22T11:42:59Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2f5208cc4)` → as recorded before the merge, after lane tip 2f5208cc4 [tree eff8aa05ea2d] (2026-11-22T11:42:59Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2f5208cc4)` → as recorded before the merge, after lane tip 2f5208cc4 [tree eff8aa05ea2d] (2026-11-22T11:42:59Z)
## Log
- 2026-11-22T01:51:27Z created
- 2026-11-22T02:20:39Z set tier=M
- 2026-11-22T02:20:44Z planned: it has criteria and steps
- 2026-11-22T02:20:45Z plan: files it changes: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_hooks_subagent.py, plugin/tests/test_lanes.py, plugin/tests/test_dissent.py, plugin/tests/test_task_plan.py
- 2026-11-22T02:20:52Z set priority=urgent
- 2026-11-22T02:22:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5516.builder.md
- 2026-11-22T02:22:41Z focused
- 2026-11-22T02:22:41Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-22T02:45:35Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T03:15:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:18:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T03:21:42Z land: parked: conflicts with foreman/build: plugin/tests/test_lanes.py
- 2026-11-22T03:26:22Z merged worktree-agent-abc5831476557ed1c in merge train
- 2026-11-22T03:26:32Z land: close refused: T-5516 not finished, nothing ran: 1 thing missing; T-5516 touches what the user looks at (plugin/web/live/index.html) and has only `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits`, `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded`, `python3 plugin/tests/run.py test_dissent -k several`, 2 left out: not a surface run; unit tests alone cannot close it: look at th… @ 0fc389570e9a 4cdc7bcb1 d8c805e8eafd
- 2026-11-22T06:05:29Z land: close refused: T-5516 not finished, nothing ran: 1 thing missing; T-5516 touches what the user looks at (plugin/web/live/index.html) and has only `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits`, `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded`, `python3 plugin/tests/run.py test_dissent -k several`, 2 left out: not a surface run; unit tests alone cannot close it: look at th… @ 2bfd5e837658 2f5208cc4 21a0d53dc266
- 2026-11-22T08:00:12Z merged worktree-agent-abc5831476557ed1c in merge train
- 2026-11-22T08:03:17Z land: close refused: T-5516 not finished, nothing ran: 2 things missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; T-5516 touches what the user looks at (plugin/web/live/index.html) and has only `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits`, `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded`, `python3 plugin/tests/run.py test_dissent -k severa… @ 2bfd5e837658 2f5208cc4 eb8fbd5683e8
- 2026-11-22T09:26:14Z land: close refused: T-5516 not finished, nothing ran: 1 thing missing; T-5516 touches what the user looks at (plugin/web/live/index.html) and has only `python3 plugin/tests/run.py test_hooks_subagent -k reviewer_audits`, `python3 plugin/tests/run.py test_lanes -k accept_counts_recorded`, `python3 plugin/tests/run.py test_dissent -k several`, 2 left out: not a surface run; unit tests alone cannot close it: look at th… @ 2bfd5e837658 2f5208cc4 014323e4a23e
- 2026-11-22T09:48:59Z surface waived: the lane's own merge (29502c265: cli.py, hooks.py, lanes.py, two test files) changes no user-visible file; plugin/web/live/index.html was attributed from the foreman/build merge inside the lane (T-3130's sparkline change, already on trunk), so there is no surface of this task to look at
- 2026-11-22T11:43:10Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:43:13Z done
- 2026-11-22T11:43:13Z land: close commit pending
- 2026-11-22T11:43:20Z committed b0adc1bb9 (1 file)
- 2026-11-22T11:43:21Z land: close committed
- 2026-11-22T11:43:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abc5831476557ed1c
- 2026-12-03T19:39:22Z not reverted: test_docs.PluginFiles, test_kalevala_landed.Landed, test_release.PushHold already fail on cc9ad4c37's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4767-review: Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run. [stale: docs/map/files-lib-4.md, plu…
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and [stale: plugin/…
- T-5495 [FEATURE L, planned, 4 steps] An event-driven lane: a builder's return starts its review at once, a clean review lands…
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
## Close fields
CHANGELOG: Reviewer reports record their audits (bound to the task their prompt names and the tree they were briefed on), accept counts recorded audits, dissent resolves several objections in one call and refuses answered lines, task plan takes a file as one locked batch, and the land summary groups hand closes by reason (T-5516).
TITLE: Automate the chores that cost agent turns; reviewer audits bind the prompt's task and tree (T-5516)
LESSON: A chore that repeats per item should be one command over the list, with the list validated before anything is written; an automatic record must bind to what was actually reviewed, not to whatever is focused.
NUMBERS: none: the feature adds commands and grouping but has no measured baseline.
DOCS: none: the usage text lives in cli.py and the test docs are unchanged.
## Measurements
none: the feature adds commands and grouping but has no measured baseline.
## Lessons
- A chore that repeats per item should be one command over the list, with the list validated before anything is written; an automatic record must bind to what was actually reviewed, not to whatever is focused.
## Plan gaps
- failed first: step 1 tests for the four criteria; see them fail
- failed first: step 2 reviewer auto-audit in subagent_stop; accept counts recorded audits
- failed first: step 3 dissent several-per-call; task plan --file
## Files touched
- plugin/tests/test_hooks_subagent.py
- plugin/tests/test_dissent.py
- plugin/tests/test_task_plan.py
- plugin/tests/test_lanes.py
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/train.py
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/second.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_reviewer_findings.py
- ANDON.md
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-6.md
- docs/map/ops-1.md
- plugin/agents/fm-builder.md
- plugin/data/steer-mechanisms.json
- plugin/lib/fmexamgrade.py
- plugin/lib/fmfoldcheck.py
- plugin/lib/fmguard.py
- plugin/lib/fmlocalruns.py
- plugin/lib/fmlouhi_scratch.py
- plugin/lib/fmmapmerge.py
- plugin/lib/fmseams.py
- plugin/lib/fmsteerrecur.py
