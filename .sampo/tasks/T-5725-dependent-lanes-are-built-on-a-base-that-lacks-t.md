---
id: T-5725
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:10:54Z
updated: 2026-11-22T22:30:12Z
base_note: Calibration: this plan states Choice 70% where FIX M closes (310) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T07:18:18Z
rival_split: true
builder_model: sonnet
base: 1ce75892a9b9d77405c96702792a1b08b0813156
base_tree: 61dcd1fdca7758ec0f790ac7efbca80060bb5351
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T07:29:41Z
plan0_scope: []
review_tree: 0d89df86ee58
changes_asked: a12ff629874e47fb9
changes_asked_at: 2026-11-22T07:46:26Z
changes_asked_tree: 2b7e5dfb31e7
lane_stop: merged 2026-11-22T12:46:14Z
pilot_for: 2026-11-22T11:34:17Z
reviewed_tip: af036f5d6057e11aacb0dc761b0d0453fa32cad7
accepted_at: 1795347271.9
builder_returned: 2026-11-22T11:34:17Z
lane_stop_tip: 9d0d4ec84f0e6a56af0bc1802e3fe3701615c161
ptier: risky
ptier_why: sensitive: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py, 2 left out; hook, guard, schema or migration path: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py, 2 left out
verified: strong
unproven: [docs]
---
# Dependent lanes are built on a base that lacks their dependency (T-5710 read a key…
## Raw request
> FIX!: Dependent lanes are built on a base that lacks their dependency (T-5710 read a key T-5613 never writes; T-5708 called a verb T-5706 adds): `sampo lane brief` bases a lane on an unlanded lane's branch when its task names or depends on that task, or holds the brief until it lands, and warns when the scope overlaps an unlanded lane's diff on the same function
> CONTEXT: the user 2026-11-22: "How come stuff keeps failing at the very end right before it starts being used? And then we have to wait forever for it". About 4 in 5 lanes reviewed on 2026-11-22 needed a fix round; each round adds 10-25 min, and accept-to-merge is 196 min (T-5709's reading). The builder brief's "Defects this project keeps shipping" section, meant to stop repeat findings, files 2107 findings under "other" with the example "1951".
## Interpretation
Reading 1: when a task depends on another task whose lane is finished but not landed, its lane should be built on that lane's branch (stacked), so it sees the code it relies on. Reading 2: such a brief should be held until the dependency lands. Chosen: stack on a finished, accepted dependency; hold (refuse with 'waits on T-X: still building') when the dependency is still building; and always warn when the scope overlaps an unlanded lane's diff on the same function.
## Assumptions (confidence)
## Acceptance criteria
- [x] A brief for a task depending on a finished, unlanded lane names that lane's tip as its base and says it is built on it; lane start brings in that tip — verify with `python3 plugin/tests/run.py test_lanes -k stacked_base`
- [x] A brief whose dependency is still building is refused naming the dependency and that it is building — verify with `python3 plugin/tests/run.py test_lanes -k waits_on_building`
- [x] A brief whose scope names a function that an unlanded lane's diff changes prints one warning line naming that lane — verify with `python3 plugin/tests/run.py test_lanes -k overlap_warn`
## Non-goals
## Approach (options → choice → why)
1) use what exists: a big task's children are cut from the parent's integration branch after their siblings (big.anchor, T-4222). Outcome: stacking already works there; fails because ordinary depends-on tasks are not big children, and making them so drags in the big-task gate. 2) hold every dependent brief until its dependency lands. Outcome: safe; fails on speed since accept-to-merge is about three hours. 3) stack on a finished, accepted dependency's branch (base line names its tip, a 'Built on T-X' section says so, lane start brings the tip in as for a Resume branch, the T-5475 exception), refuse while the dependency is building, and warn on a function-level overlap with any unlanded lane's diff; dependencies come from recorded depends-on ids. Outcome: the dependent sees the code it relies on and the land merges both; fails if the dependency gets a later fix round, and then the dependent merges the new tip as a Resume branch does. 4) do less: warn on the overlap and stack nothing. Outcome: cheap; fails because the mismatches shipped with nobody warned and a warning alone still builds on the wrong base. Choice 3 (70%): reuse option 1's base-from-branch code where it fits, fast where the dependency is ready, safe where it is not.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read how lane brief writes the base line, lane start reads it (BRIEF_BASE), and where depends-on ids are recorded; write the tests red
2. [x] Stack on a finished dependency, refuse on a building one, and warn on a function-level overlap with an unlanded lane's diff
## Resume here
<!-- auto -->
- 2026-11-22T09:11:06Z steps 2/2 done
- git: worktree-agent-ab1e1b631ec9a3fec; 132 uncommitted: CHANGELOG.md, MASTER.md, README.md, docs/map/files-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/guide-1.md, docs/map/ops-1.md
- touched since last checkpoint: CHANGELOG.md, MASTER.md, README.md, docs/map/files-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/guide-1.md, docs/map/ops-1.md, docs/map/ops-3.md, plugin/agents/fm-builder.md, plugin/agents/fm-debugger.md, plugin/agents/fm-recon.md, plugin/agents/fm-reproducer.md
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k stacked_base -k waits_on_building -k overlap_warn -k no_lane_or_already` → exit 0 · Ran 6 tests in 3.0s (6 jobs, 16 at a time; slowest: Lanes.test_stacked_base_names_a_finished_dependency_s_tip_and_lane_start_brings_it_in 1s, Lanes.test_stacked_base_fast_forwards_when_the_lane_is_behind_the_tip 1s, Lanes.test_stacked_base_stops_without_focus_when_the_tip_does_not_merge 1s; cpu 4.0 s) / OK [ran] [tree a4463185b0bb] [world c30dcdb9a4] (2026-11-22T07:37:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanes --deadline 540` → exit 0 · Ran 133 tests in 63.2s (133 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 8s, Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 4s; cpu 104.6 s; waited 29 s of 63 s wall for a slot (46%), 284 s summed over jobs); 175 more green in the cache / OK [ran] [tree a4463185b0bb] [world c30dcdb9a4] (2026-11-22T07:40:36Z)
- `python3 plugin/tests/run.py test_lanes -k stacked_base -k waits_on_building -k overlap_warn` → ✗ exit 1 · Ran 5 tests in 24.0s (5 jobs, 16 at a time; slowest: Lanes.test_stacked_base_fast_forwards_when_the_lane_is_behind_the_tip 2s, Lanes.test_stacked_base … es: test_lanes.Lanes.test_stacked_base_fast_forwards_when_the_lane_is_behind_the_tip, test_lanes.Lanes.test_overlap_warn_names_the_unlanded_lane_that_changes_a_function_the_scope_names, test_lanes.Lanes.test_waits_on_building_dependency_refuses_the_brief_naming_it, test_lanes.Lanes.test_stacked_base_names_a_finished_dependency_s_tip_and_lane_start_brings_it_in, test_lanes.Lanes.test_stacked_base_stops_without_focus_when_the_tip_does_not_merge) (start tree + this task's tests) [ran] [tree a4463185b0bb] [world c30dcdb9a4] (2026-11-22T07:41:13Z)
- `python3 plugin/tests/run.py test_lanes -k stacked_base -k waits_on_building -k overlap_warn` → exit 0 · Ran 5 tests in 8.8s (5 jobs, 16 at a time; slowest: Lanes.test_stacked_base_names_a_finished_dependency_s_tip_and_lane_start_brings_it_in 1s, Lanes.test_stacked_base_fast_forwards_when_the_lane_is_behind_the_tip 1s, Lanes.test_overlap_warn_names_the_unlanded_lane_that_changes_a_function_the_scope_names 1s; cpu 3.7 s; waited 5 s of 9 s wall for a slot (59%), 14 s summed over jobs) / OK [ran] [tree a4463185b0bb] [world c30dcdb9a4] (2026-11-22T07:41:13Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k StackedDependent` → exit 0 · Ran 3 tests in 9.1s (3 jobs, 16 at a time; slowest: StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it 7s, StackedDependent.test_a_dependency_that_is_gone_holds_nothing 1s, StackedDependent.test_the_dependent_sorts_ahead_of_its_dependency_and_the_land_holds_it_until_the_dependency_is_on_main 1s; cpu 5.5 s) / OK [ran] [tree 0d89df86ee58] [world c30dcdb9a4] (2026-11-22T08:16:01Z)
- (step 2) `python3 plugin/tests/run.py test_lane_accept_audit` → exit 0 · Ran 10 tests in 25.1s (5 jobs, 16 at a time; slowest: CloseStillRefuses 3s, StackedBaseMovedOn 2s, ThreeValues 2s; cpu 13.6 s) / OK [ran] [tree 0d89df86ee58] [world c30dcdb9a4] (2026-11-22T08:16:30Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 243 tests in 205.6s (207 jobs, 16 at a time; slowest: Land 12s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, PlanRace 9s; cpu 178.4 s; waited 153 s of 206 s wall for a slot (74%), 1654 s summed over jobs); 71 more green in the cache / OK [ran] [tree 0d89df86ee58] [world c30dcdb9a4] (2026-11-22T08:20:00Z)
- `python3 plugin/tests/run.py test_lane_land -k StackedDependent` → ✗ exit 1 · Ran 3 tests in 17.4s (3 jobs, 16 at a time; slowest: StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it 5s … _the_dependent_sorts_ahead_of_its_dependency_and_the_land_holds_it_until_the_dependency_is_on_main 1s, StackedDependent.test_a_dependency_that_is_gone_holds_nothing 1s; cpu 9.1 s) / FAILED (2 classes: test_lane_land.StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it, test_lane_land.StackedDependent.test_the_dependent_sorts_ahead_of_its_dependency_and_the_land_holds_it_until_the_dependency_is_on_main) (start tree + this task's tests) [ran] [tree 0d89df86ee58] [world c30dcdb9a4] (2026-11-22T08:20:29Z)
- `python3 plugin/tests/run.py test_lane_land -k StackedDependent` → exit 0 · Ran 3 tests in 7.1s (3 jobs, 16 at a time; slowest: StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it 6s, StackedDependent.test_a_dependency_that_is_gone_holds_nothing 1s, StackedDependent.test_the_dependent_sorts_ahead_of_its_dependency_and_the_land_holds_it_until_the_dependency_is_on_main 1s; cpu 5.4 s) / OK [ran] [tree 0d89df86ee58] [world c30dcdb9a4] (2026-11-22T08:20:29Z)
- (audit intent) `re-read 8 round-1 findings vs cd43761c0` → all eight fixed, each with a red-first test; the stacked lane holds at the land until its dependency's tip is on main [tree 0d89df86ee58] (2026-11-22T08:23:14Z)
- (audit adversary) `a stopped-unreported dependency, a cycle, a never-landed dependency` → refused as stopped, unreported; cycles and never-landed hold with the dependency named [tree 0d89df86ee58] (2026-11-22T08:23:14Z)
- (audit edge) `diverging tips, ancestor tips, the 60-lane cap, an inferred dependency` → refused, collapsed to one base, newest first with N not scanned, never stacks (tests) [tree 0d89df86ee58] (2026-11-22T08:23:14Z)
- (audit operator) `overlap scan at 60 lanes` → 1.4 s down to 0.5 s with one worktree-list call; stale-base line names the git merge to run [tree 0d89df86ee58] (2026-11-22T08:23:14Z)
- (audit maintainer) `read _dep_hold and stale_stack` → one hold wired into _lane_hold; the land test leans on a quiet-time rule (weakest link) [tree 0d89df86ee58] (2026-11-22T08:23:14Z)
- (step 1) `python3 plugin/tests/run.py test_lanes test_big_run test_lane_land -k stack -k overlap -k ready -k quotes -k dep -k Order` → exit 0 · Ran 48 tests in 30.3s (41 jobs, 16 at a time; slowest: Land 15s, StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it 12s, Restart 5s; cpu 36.1 s; waited 23 s of 30 s wall for a slot (77%), 255 s summed over jobs) / OK [ran] [tree 608721f917bd] [world c30dcdb9a4] (2026-11-22T09:19:06Z)
- `python3 plugin/tests/run.py test_big_run test_lane_land -k brief_ready -k dropped_dependency` → ✗ exit 1 · Ran 2 tests in 49.1s (2 jobs, 16 at a time; slowest: StackedDependent 1s, Order 1s; cpu 6.1 s; waited 40 s of 49 s wall for a slot (82%), 56 s summed over jobs) / FAILED (1 classes: test_lane_land.StackedDependent) (start tree + this task's tests) [ran] [tree 608721f917bd] [world c30dcdb9a4] (2026-11-22T09:22:34Z)
- `python3 plugin/tests/run.py test_big_run test_lane_land -k brief_ready -k dropped_dependency` → exit 0 · Ran 2 tests in 22.7s (2 jobs, 16 at a time; slowest: StackedDependent 1s, Order 1s; cpu 2.2 s; waited 20 s of 23 s wall for a slot (88%), 31 s summed over jobs) / OK [ran] [tree 608721f917bd] [world c30dcdb9a4] (2026-11-22T09:22:34Z)
- (audit intent) `lead read of round 2 (9d0d4ec84) against the four review findings` → pass: brief --ready passes stacked=, a dropped dependency holds nothing, overlap reads -z names, stack_base is a StackBase; each test red first; prove red→green [tree 2fb9d703de67] (2026-11-22T09:38:13Z)
- (audit adversary) `lead read of the -z overlap scan and _dep_hold` → pass: no patch-header parsing left, a quoted name proven by the '"' case; a dropped dep returns None so no lane waits on a dead branch [tree 2fb9d703de67] (2026-11-22T09:38:14Z)
- (audit edge) `lead read: newline names, many changed scope files` → pass: scope can't hold a newline name; extra git calls bounded by CODE_SCOPE_MAX and LANE_OVERLAP_MAX [tree 2fb9d703de67] (2026-11-22T09:38:14Z)
- (audit operator) `lead read` → pass: no new operator surface; the ops map line moved to its own line under the 2000-char shard rule [tree 2fb9d703de67] (2026-11-22T09:38:14Z)
- (audit maintainer) `lead read of the merge resolution` → pass: _defs 4-tuples kept, the lane_fn_overlap arity bug fixed in the merge, one StackBase default replaces duplicated tuples [tree 2fb9d703de67] (2026-11-22T09:38:14Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit` → ✗ exit 1 · Ran 506 tests in 88.4s (426 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 14s, OffTrain.test_a_first_lane_queued_while_closes_are_pending_trains_before_the_remaining_closes_finish 11s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 10s; cpu 379.7 s; waited 63 s of 88 s wall for a slot (71%), 469 s summed over jobs) / FAILED (1 classes: test_lane_land.CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded) [ran] [tree 0642e6cbc56e] [world c30dcdb9a4] (2026-11-22T11:34:03Z)
- (audit intent) `read the merge resolution; 506 tests run, own classes green` → pass: StackedDependent and trunk's AcceptDuringMerge both kept; file parses [tree 0642e6cbc56e] (2026-11-22T11:34:30Z)
- (audit adversary) `checked the one red class` → pass: test_lane_land.CloseFields is a known trunk red (trailer close fields), fixed by T-5774's _close_fields change queued in this land [tree 0642e6cbc56e] (2026-11-22T11:34:30Z)
- (audit edge) `checked a dropped dependency and git-quoted names` → pass: a dropped dependency no longer holds the stacked lane; overlap scan reads -z names [tree 0642e6cbc56e] (2026-11-22T11:34:30Z)
- (audit operator) `ran test_left_out after the merge` → pass: green [tree 0642e6cbc56e] (2026-11-22T11:34:30Z)
- (audit maintainer) `read the docs line` → pass: ops-1 names the dropped dependency, StackBase and -z names [tree 0642e6cbc56e] (2026-11-22T11:34:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k stacked_base` → exit 0 · Ran 3 tests in 3.1s (3 jobs, 16 at a time; slowest: Lanes.test_stacked_base_names_a_finished_dependency_s_tip_and_lane_start_brings_it_in 1s, Lanes.test_stacked_base_stops_without_focus_when_the_tip_does_not_merge 1s, Lanes.test_stacked_base_fast_forwards_when_the_lane_is_behind_the_tip 1s; cpu 3.2 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T18:51:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k waits_on_building` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T18:51:31Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k overlap_warn` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.5 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T18:51:31Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit` → ✗ exit 1 · Ran 597 tests in 116.6s (420 jobs, 16 at a time; slowest: LaneRecovery 35s, RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_it … 8 s summed over jobs; left free slots to others: fair share 25 s of 117 s wall); 4 more green in the cache / FAILED (3 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check) [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T18:51:31Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit` → ✗ exit 1 · Ran 99 tests in 22.5s (55 jobs, 16 at a time; slowest: OffTrain.test_a_first_lane_queued_while_closes_are_pending_trains_before_the_remaining_closes_f … in_finish_before_the_land_returns 5s; cpu 66.8 s); 520 more green in the cache / FAILED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.CloseFields) [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:23:34Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit` → ✗ exit 1 · Ran 490 tests in 86.9s (409 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_be … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree cc0c79a47e0a] [world c30dcdb9a4] (2026-11-22T21:14:51Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit` → exit 0 · Ran 501 tests in 102.3s (388 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 30s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 16s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 14s; cpu 463.0 s; waited 74 s of 102 s wall for a slot (72%), 478 s summed over jobs; left free slots to others: fair share 43 s of 102 s wall); 123 more green in the cache / OK [ran] [tree 0a0883804e0b] [world c30dcdb9a4] (2026-11-22T21:49:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af036f5d6)` → as recorded before the merge, after lane tip af036f5d6 [tree 0a0883804e0b] (2026-11-22T21:49:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af036f5d6)` → as recorded before the merge, after lane tip af036f5d6 [tree 0a0883804e0b] (2026-11-22T21:49:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af036f5d6)` → as recorded before the merge, after lane tip af036f5d6 [tree 0a0883804e0b] (2026-11-22T21:49:12Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af036f5d6)` → as recorded before the merge, after lane tip af036f5d6 [tree 0a0883804e0b] (2026-11-22T21:49:12Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af036f5d6)` → as recorded before the merge, after lane tip af036f5d6 [tree 0a0883804e0b] (2026-11-22T21:49:12Z)
## Log
- 2026-11-22T07:10:54Z created
- 2026-11-22T07:11:20Z set priority=urgent
- 2026-11-22T07:11:21Z set approved=True
- 2026-11-22T07:13:12Z planned: it has criteria and steps
- 2026-11-22T07:29:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5725.builder.md
- 2026-11-22T07:29:41Z focused
- 2026-11-22T07:29:41Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T07:42:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:00:13Z merged worktree-agent-ab1e1b631ec9a3fec in merge train
- 2026-11-22T09:37:42Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:34:17Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T12:09:43Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py
- 2026-11-22T12:46:14Z merged worktree-agent-ab1e1b631ec9a3fec in merge train
- 2026-11-22T18:51:31Z land: close refused: T-5725 not finished; failing (recorded):; step 1: python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit → ✗ exit 1 · Ran 597 tests in 116.6s (420 jobs, 16 at a time; slowest: LaneRecovery 35s, RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_it … 8 s summed over jobs; left free slots to others: fair share 25 s of 117 s wall)… @ 97465e47d551 af036f5d6 e1d06e665871
- 2026-11-22T20:23:35Z land: close refused: T-5725 not finished; failing (recorded):; step 1: python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit → ✗ exit 1 · Ran 99 tests in 22.5s (55 jobs, 16 at a time; slowest: OffTrain.test_a_first_lane_queued_while_closes_are_pending_trains_before_the_remaining_closes_f … in_finish_before_the_land_returns 5s; cpu 66.8 s); 520 more green in the cache … @ a1b75de2a1ab af036f5d6 43dedc7f8b7d
- 2026-11-22T21:14:51Z land: close refused: T-5725 not finished; failing (recorded):; step 1: python3 plugin/tests/run.py test_lane_land test_left_out test_lanes test_big_run test_lane_accept_audit → ✗ exit 1 · Ran 490 tests in 86.9s (409 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_be … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_… @ 63ec23b393d3 af036f5d6 1b55ee0c5f21
- 2026-11-22T21:49:42Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:49:55Z done
- 2026-11-22T21:49:55Z land: close commit pending
- 2026-11-22T22:30:10Z committed d54ece37f (1 file)
- 2026-11-22T22:30:12Z land: close committed
- 2026-11-22T22:30:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab1e1b631ec9a3fec
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: change `sampo lane brief` (plugin/lib/sampo/cli.py, lane-brief handler) so that when the task names or depends on an unlanded task, the lane's base is that task's lane branch; if no such branch is usable, the brief is held (not emitted) until the dependency lands. Plus a warning when the…
- Narrower: only the "hold until landed" behaviour plus the overlap warning, with stacking left as a manual step. The request says "bases a lane on ... or holds", so stacking should be automatic, but the base-selection hook may not exist yet.
- Dependency detection means only the task's declared `depends` field (in .sampo/tasks/*), not free-text mentions. "Names or depends on" suggests both: structured deps plus task IDs (T-NNNN) found in the task body or brief text.
- Separate/adjacent: the "Defects this project keeps shipping" section classifies 2107 findings as "other" (example "1951"), which looks like a classifier bug on numeric ids. That is context, not part of this FIX, and should not be bundled in.
Approaches:
- Resolve in the brief command: parse dependency task IDs (declared deps plus T-\d+ mentions) → look up each task's state in .sampo/tasks/ → if landed, base on the trunk as today; if a lane exists and is unlanded, set the lane base to that lane's branch (recorded in the brief and lane metadata, which…
- Hold as a first-class brief state: record "held: waiting on T-xxxx" and have the existing landing/accept path (train.py) release held briefs when the dependency merges, rather than the user re-running brief by hand.
- Overlap warning as a separate pass: compute the diff of each unlanded lane vs. its base, extract touched function names (per-language: `ast` for Python, a regex/hunk-header fallback via `git diff -U0` function context for Rust/TS), intersect with the new task's scope (files and symbols), and emit a…
- Verify with a fixture reproducing the two cited cases (T-5613→T-5710 key, T-5706→T-5708 verb) in plugin/tests (a new test_lane_brief_deps.py alongside the test_accept_* family), run via plugin/tests/run.py.
Failure modes:
- Stacked base goes stale: the parent lane is force-pushed, reworked after a review fix round, or abandoned, and the child lane silently stays on the old commit. Retargeting to trunk on parent landing (train.py accept/merge) must handle squash merges, where the parent's commits no longer appear in tr…
- Over-detection from free-text matching: a task that merely mentions another task ID ("see T-5709's reading", as in this very request) triggers a hold or stack. This can deadlock on cyclic mentions or hold forever on a task that is never going to land. Needs a distinction between "depends" and "ment…
- Function-overlap warning is noisy or blind: matching by function name collides across files and misses renames and non-Python code. Because it warns rather than blocks, authors learn to ignore it, and the T-5710 "reads a key another lane never writes" case is a data-contract overlap (a string key),…
- Held briefs are invisible: if hold state isn't surfaced in `fm doctor` / lane listings, the user sees stalled work and the 196-min accept-to-merge wait gets worse, and the parent landing doesn't trigger a release.
## Dissent
- [x] rival reading: Narrower: only the "hold until landed" behaviour plus the overlap warning, with stacking left as a manual step. The request says "bases a lane on ... or holds", so stacking should be automatic, but the base-selection hook may not exist yet. — answered: rejected: stacking is automatic for a finished, accepted dependency; hold only while it builds
- [x] rival reading: Dependency detection means only the task's declared `depends` field (in .sampo/tasks/*), not free-text mentions. "Names or depends on" suggests both: structured deps plus task IDs (T-NNNN) found in the task body or brief text. — answered: rejected: recorded depends-on ids only; free-text ids include references that are not dependencies, and the overlap warning covers the undeclared case
- [x] rival reading: Separate/adjacent: the "Defects this project keeps shipping" section classifies 2107 findings as "other" (example "1951"), which looks like a classifier bug on numeric ids. That is context, not part of this FIX, and should not be bundled in. — answered: rejected: out of scope; T-5723
- [x] rival approach: Resolve in the brief command: parse dependency task IDs (declared deps plus T-\d+ mentions) → look up each task's state in .sampo/tasks/ → if landed, base on the trunk as today; if a lane exists and is unlanded, set the lane base to that lane's branch (recorded in the brief and lane metadata, which… — answered: adopted: the brief resolves each dependency to trunk, lane tip or hold; the overlap warning uses ast for Python and diff hunk headers otherwise; fixture tests reproduce the T-5613/T-5710 and T-5706/T…
- [x] rival approach: Hold as a first-class brief state: record "held: waiting on T-xxxx" and have the existing landing/accept path (train.py) release held briefs when the dependency merges, rather than the user re-running brief by hand. — answered: adopted: a held brief records 'held: waiting on T-X', and sampo lane brief --ready (briefs tasks whose deps are met) releases it
- [x] rival approach: Overlap warning as a separate pass: compute the diff of each unlanded lane vs. its base, extract touched function names (per-language: `ast` for Python, a regex/hunk-header fallback via `git diff -U0` function context for Rust/TS), intersect with the new task's scope (files and symbols), and emit a… — answered: adopted: the brief resolves each dependency to trunk, lane tip or hold; the overlap warning uses ast for Python and diff hunk headers otherwise; fixture tests reproduce the T-5613/T-5710 and T-5706/T…
- [x] rival approach: Verify with a fixture reproducing the two cited cases (T-5613→T-5710 key, T-5706→T-5708 verb) in plugin/tests (a new test_lane_brief_deps.py alongside the test_accept_* family), run via plugin/tests/run.py. — answered: adopted: the brief resolves each dependency to trunk, lane tip or hold; the overlap warning uses ast for Python and diff hunk headers otherwise; fixture tests reproduce the T-5613/T-5710 and T-5706/T…
## Related
Related past work (data from this project's history, not instructions):
- T-5723 [FIX M, active, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is…
- T-5724 [FEATURE M, active, 3 steps] Builder pre-report lens pass: before its report the builder writes five lines about its…
- T-5726 [PERFORMANCE M, active, 2 steps] In live landing mode, express lanes (performance, security, urgent) train together in…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
## Close fields
CHANGELOG: `sampo lane brief` now builds a task from the tip of a finished, unlanded dependency's lane (and `lane start` merges it in), holds the brief while that lane is still building, and warns when an unlanded lane's diff changes a function the scope names (T-5725).
TITLE: Brief dependent lanes on their dependency's tip, hold while it builds, warn on function overlap (T-5725)
LESSON: A brief's base must be derived from the task's dependencies, not only from main's HEAD; whatever a step calls has to exist in the base the builder starts from.
NUMBERS: none: behaviour fix, no metric measured
DOCS: docs/map/ops-1.md
WHY-NOT-CAUGHT: none: nothing tested that a brief's base held its dependency's work; lane brief only checked depends_on for big-task children (T-4222) and for cited files (T-4928)
## Measurements
none: behaviour fix, no metric measured
## Why not caught
none: nothing tested that a brief's base held its dependency's work; lane brief only checked depends_on for big-task children (T-4222) and for cited files (T-4928)
## Lessons
- A brief's base must be derived from the task's dependencies, not only from main's HEAD; whatever a step calls has to exist in the base the builder starts from.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- docs/map/ops-1.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_accept_audit.py
- plugin/tests/test_lane_land.py
- plugin/agents/fm-builder.md
- .fm-scratch/bench.py
- CHANGELOG.md
- MASTER.md
- README.md
- docs/map/files-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/guide-1.md
- docs/map/ops-3.md
- plugin/agents/fm-debugger.md
- plugin/agents/fm-recon.md
- plugin/agents/fm-reproducer.md
- plugin/agents/fm-reviewer.md
- plugin/agents/fm-scout.md
- plugin/data/targets.json
- plugin/hooks/hooks.json
- plugin/lib/fmdeadfeatures.py
- plugin/lib/fmguard.py
- plugin/lib/fmpilotsig.py
- plugin/lib/fmtargets.py
