---
id: T-5850
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-22T13:22:36Z
updated: 2026-11-22T20:30:48Z
asked: derived
builder_model: sonnet
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T13:23:05Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
pilot_for: 2026-11-22T13:28:17Z
builder_returned: 2026-11-22T13:28:17Z
reviewed_tip: 7d8dedf5e5bd335465f53ba4cce44156a529c842
accepted_at: 1795354111.5
lane_stop: merged 2026-11-22T14:22:32Z
ptier: small
ptier_why: claimed S
verified: strong
---
# sampo lane recover takes an accepted lane the land parked at once, not after 15 quiet minutes
## Raw request
> sampo lane recover takes an accepted lane the land parked at once, not after 15 quiet minutes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] stop_causes (lanes.py) gives merge_conflict or red_after_merge at once for a lane whose builder reported (lanes._reported: builder_returned, accepted_at or reviewed_tip) and whose last merge ended in a conflict or red, while the session process that ran the builder is alive; a lane with none of those marks keeps the 15-minute quiet rule — verify with `python3 plugin/tests/run.py test_lanes -k stop_cause`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first in plugin/tests/test_lanes.py beside the existing stop_causes tests: an accepted lane (accepted_at set) parked by a conflict 1 minute ago with builder_proc alive is a merge_conflict stop cause; the same lane without accepted_at/builder_returned/reviewed_tip is not
2. [x] In stop_causes, add _reported(b) beside state == 'stopped' in the _STOP_KINDS branch; docstring names this task and why (the night of 2026-11-22: 14 accepted lanes parked at 07:20 were refused by recover for 15 minutes because builder_proc is the main session, alive)
## Resume here
## Docs impact
none: the stop_causes docstring carries the rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k stop_cause` → exit 0 · Ran 4 tests in 3.5s (4 jobs, 16 at a time; slowest: LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 3s, LaneRecovery.test_stop_cause_is_at_once_for_a_reported_lane_the_land_parked_on_a_live_process 1s, LaneRecovery.test_a_merged_lane_and_a_lane_with_no_process_record_have_no_stop_cause 0s; cpu 2.5 s) / OK [ran] [tree 9e90422ab6b7] [world c30dcdb9a4] (2026-11-22T13:23:47Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LaneRecovery` → exit 0 · Ran 26 tests in 30.1s (26 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 3s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 14.1 s; waited 20 s of 30 s wall for a slot (67%), 233 s summed over jobs) / OK [ran] [tree 9e90422ab6b7] [world c30dcdb9a4] (2026-11-22T13:24:18Z)
- `python3 plugin/tests/run.py test_lanes -k stop_cause_is_at_once` → ✗ exit 1 · Ran 1 tests in 8.0s (1 jobs, 16 at a time; slowest: LaneRecovery 0s; cpu 5.3 s) / FAILED (1 classes: test_lanes.LaneRecovery) (start tree + this task's tests) [ran] [tree 9e90422ab6b7] [world c30dcdb9a4] (2026-11-22T13:24:32Z)
- `python3 plugin/tests/run.py test_lanes -k stop_cause_is_at_once` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 2.0 s) / OK [ran] [tree 9e90422ab6b7] [world c30dcdb9a4] (2026-11-22T13:24:32Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k a_recovered_lane_carries` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: LaneRecovery 1s; cpu 1.6 s) / OK [ran] [tree 1517fdf146e5] [world c30dcdb9a4] (2026-11-22T13:26:34Z)
- (audit intent) `read stop_causes and resume's reset; test_lanes -k stop_cause 4 OK (red first via task prove), -k LaneRecovery 27 OK, -k resume 16 OK` → pass: an accepted, returned or reviewed lane the land parked is a recover cause at once; an unmarked lane keeps the 15-minute quiet rule [tree 1517fdf146e5] (2026-11-22T13:28:28Z)
- (audit adversary) `review round 1 found a recovered lane kept its old report marks, so a working new builder's lane could be taken back at once; fixed by popping accepted_at, builder_returned, reviewed_tip in reset (test red first)` → pass: a recovered lane falls back under the quiet rule until its new builder reports [tree 1517fdf146e5] (2026-11-22T13:28:29Z)
- (audit edge) `checked the readers of the three marks across a recovery (train accept epoch, core finished test, orphan rule, selfcheck, board/watch/live/pilotsig/hooks)` → pass: each wants them absent while a new builder works; a re-accept stamps a fresh accepted_at [tree 1517fdf146e5] (2026-11-22T13:28:29Z)
- (audit operator) `checked cost` → pass: a dict lookup per candidate lane [tree 1517fdf146e5] (2026-11-22T13:28:30Z)
- (audit maintainer) `read both commits` → pass: one condition plus three popped keys, docstrings name T-5850; lane rm's take_back reset left alone (it removes the lane) [tree 1517fdf146e5] (2026-11-22T13:28:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k stop_cause` → exit 0 · Ran 5 tests in 8.7s (5 jobs, 16 at a time; slowest: LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_stop_cause_is_at_once_for_a_reported_lane_the_land_parked_on_a_live_process 2s, LaneRecovery.test_a_lane_resolved_in_place_after_its_park_is_no_stop_cause_and_awaits_its_merge 1s; cpu 4.6 s) / OK [ran] [tree 41d53b355d33] [world c30dcdb9a4] (2026-11-22T19:51:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d8dedf5e)` → as recorded before the merge, after lane tip 7d8dedf5e [tree 41d53b355d33] (2026-11-22T19:51:26Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d8dedf5e)` → as recorded before the merge, after lane tip 7d8dedf5e [tree 41d53b355d33] (2026-11-22T19:51:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d8dedf5e)` → as recorded before the merge, after lane tip 7d8dedf5e [tree 41d53b355d33] (2026-11-22T19:51:26Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d8dedf5e)` → as recorded before the merge, after lane tip 7d8dedf5e [tree 41d53b355d33] (2026-11-22T19:51:26Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d8dedf5e)` → as recorded before the merge, after lane tip 7d8dedf5e [tree 41d53b355d33] (2026-11-22T19:51:26Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d8dedf5e)` → as recorded before the merge, after lane tip 7d8dedf5e [tree 41d53b355d33] (2026-11-22T19:51:26Z)
## Log
- 2026-11-22T13:22:36Z created
- 2026-11-22T13:22:43Z set priority=urgent, scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-22T13:22:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5850.builder.md
- 2026-11-22T13:23:05Z focused
- 2026-11-22T13:23:05Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T13:25:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T13:28:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T14:22:32Z merged worktree-agent-a19b28f2584746d98 in merge train
- 2026-11-22T19:51:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:51:44Z done
- 2026-11-22T19:51:44Z land: close commit pending
- 2026-11-22T20:30:47Z committed 983d43b88 (1 file)
- 2026-11-22T20:30:48Z land: close committed
- 2026-11-22T20:30:48Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a19b28f2584746d98
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5765 [FIX M, active, 2 steps] `sampo lane recover ID` refuses a lane the land parked for a merge conflict whose…
- T-5735 [PERFORMANCE M, active, 4 steps] Pipeline fixes go into use within an hour. A lane whose diff touches the pipeline itself…
- T-5766 [FEATURE M, active, 3 steps] The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a…
- decision 2026-11-06: [outward] T-2879 (the user's plugin rename ask, tier L, built in its lane): approve the plan and land it after one full review, accepting that typed…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_overlap.py, pl…
## Close fields
CHANGELOG: sampo lane recover takes an accepted, returned or reviewed lane the land parked for a conflict or red at once, not after 15 quiet minutes (T-5850).
TITLE: lane recover takes a reported parked lane at once (T-5850)
LESSON: A liveness check on a shared session process proves nothing; gate on the report marks the builder or main thread left, not on the process.
NUMBERS: none: a gate change, no metric
DOCS: none: the stop_causes docstring carries the rule
WHY-NOT-CAUGHT: none: the 15-minute quiet rule was written for lanes with no report mark and no test covered a reported lane parked on a live main session
## Measurements
none: a gate change, no metric
## Why not caught
none: the 15-minute quiet rule was written for lanes with no report mark and no test covered a reported lane parked on a live main session
## Lessons
- A liveness check on a shared session process proves nothing; gate on the report marks the builder or main thread left, not on the process.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
