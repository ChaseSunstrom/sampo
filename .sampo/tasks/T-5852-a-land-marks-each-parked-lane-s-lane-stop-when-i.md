---
id: T-5852
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py]
depends_on: []
source: user
created: 2026-11-22T13:54:55Z
updated: 2026-11-22T22:31:16Z
asked: derived
builder_model: haiku
base: 66ec37838a5e53f1e01ecef7140cf6d570317061
base_tree: 60bddebcedd3d821ee64ffead931f43203697a09
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T13:55:18Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py]
pilot_for: 2026-11-22T14:32:17Z
review_tree: d6547c5daa30
lane_stop_tip: 3e753d88cfee6886f63ca0ec1e1b80aa9580b3ba
builder_returned: 2026-11-22T14:32:17Z
reviewed_tip: 394507849e869645f8d16b12fdd2245379049053
ptier: small
ptier_why: claimed S
accepted_at: 1795357973.8
lane_stop: merged 2026-11-22T15:22:40Z
verified: strong
---
# A land marks each parked lane's lane_stop when it parks it, not at the land's end, so recover and the lane pilot see the park at once
## Raw request
> A land marks each parked lane's lane_stop when it parks it, not at the land's end, so recover and the lane pilot see the park at once
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] train._land_trains writes lanes.stop_mark (via _park_kind) for a parked lane at the moment it is parked (note_park), so lanes.stop_causes sees a conflict/refused cause while the land is still running; the end-of-land loop no longer double-logs a lane already marked at the same tip — verify with `python3 plugin/tests/run.py test_lane_land -k park_marks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first in plugin/tests/test_lane_land.py: a land that parks a lane on a precheck conflict and then keeps running a train has the lane's lane_stop set (kind conflict) before the land returns; the end-of-land pass does not add a second park log line for it
2. [x] In train.py, move the stop_mark call into note_park (or call it beside it) for every parked pair; keep the end loop only for pairs not yet marked; docstring names this task (2026-11-22: four lanes parked at 07:20 by a continuous land had no lane_stop at 07:54, so lane recover refused them as builder may be working)
## Resume here
## Docs impact
none: an internal land step
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_land -k park_marks` → ✗ exit 1 · Ran 2 tests in 19.2s (1 jobs, 16 at a time; slowest: ParkMarks 7s; cpu 8.3 s) / FAILED (1 classes: test_lane_land.ParkMarks) [ran] [tree 3d8a7dd76889] [world c30dcdb9a4] (2026-11-22T13:56:28Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k park_marks` → exit 0 · Ran 2 tests in 8.9s (1 jobs, 16 at a time; slowest: ParkMarks 7s; cpu 5.2 s) / OK [ran] [tree d6547c5daa30] [world c30dcdb9a4] (2026-11-22T13:56:54Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land --deadline 550` → ✗ exit 1 · Ran 84 tests in 149.7s (75 jobs, 16 at a time; slowest: Land.test_each_train_s_lanes_close_before_the_next_train_and_earlier_merges_first 17s, Land.test_ships_after_each_train 17s, Land.test_lanes_go_through_in_batches 15s; cpu 193.3 s; waited 122 s of 150 s wall for a slot (81%), 1491 s summed over jobs) / FAILED (1 classes: test_lane_land.CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded) [ran] [tree d6547c5daa30] [world c30dcdb9a4] (2026-11-22T13:59:29Z)
- `python3 plugin/tests/run.py test_lane_land -k park_marks` → ✗ exit 1 · Ran 2 tests in 14.6s (2 jobs, 16 at a time; slowest: ParkMarks.test_park_marks_a_lane_a_train_left_out_once_too 4s, ParkMarks.test_park_marks_the_lane_stop_before_the_next_train_and_logs_once 3s; cpu 9.7 s) / FAILED (1 classes: test_lane_land.ParkMarks.test_park_marks_the_lane_stop_before_the_next_train_and_logs_once) (start tree + this task's tests) [ran] [tree d6547c5daa30] [world c30dcdb9a4] (2026-11-22T14:00:47Z)
- `python3 plugin/tests/run.py test_lane_land -k park_marks` → exit 0 · Ran 2 tests in 5.6s (2 jobs, 16 at a time; slowest: ParkMarks.test_park_marks_the_lane_stop_before_the_next_train_and_logs_once 4s, ParkMarks.test_park_marks_a_lane_a_train_left_out_once_too 4s; cpu 5.7 s) / OK [ran] [tree d6547c5daa30] [world c30dcdb9a4] (2026-11-22T14:00:47Z)
- (audit intent) `test_lane_land -k park_marks 2 OK; task prove red on the start tree, green now` → pass: a parked lane's lane_stop is written when the land parks it, before the next train, and its Log line appears once [tree d6547c5daa30] (2026-11-22T14:02:46Z)
- (audit adversary) `fm-reviewer traced re-judged --first lanes, merged lanes and stale marks against lanes.parked's tip compare` → pass: an early mark carries its tip, so a moved lane is never hidden from awaiting_merge [tree d6547c5daa30] (2026-11-22T14:02:46Z)
- (audit edge) `checked a failed early mark and the end pass` → pass: a failed mark is said on stderr and retried at the end; same reason at the same tip is written once [tree d6547c5daa30] (2026-11-22T14:02:46Z)
- (audit operator) `checked writes per park` → pass: one brief write per park as before, only earlier; recover sees parks mid-land [tree d6547c5daa30] (2026-11-22T14:02:46Z)
- (audit maintainer) `read mark_park, note_park and the end loop` → pass: one helper used by both paths; review LOW: the left-out test guards the dedupe only (noted) [tree d6547c5daa30] (2026-11-22T14:02:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k park_marks` → exit 0 · Ran 2 tests in 30.2s (2 jobs, 16 at a time; slowest: ParkMarks.test_park_marks_the_lane_stop_before_the_next_train_and_logs_once 4s, ParkMarks.test_park_marks_a_lane_a_train_left_out_once_too 4s; cpu 8.9 s; waited 20 s of 30 s wall for a slot (67%), 20 s summed over jobs) / OK [ran] [tree d3ee6f303f3a] [world c30dcdb9a4] (2026-11-22T14:31:14Z)
- (audit intent) `test_lane_land -k park_marks 2 OK, -k Park 7 OK after merging foreman/build (T-5766 pilot call kept after mark_park); task prove red on the start tree, green earlier` → pass: a parked lane's lane_stop is written when the land parks it, before the next train, and its Log line appears once [tree d3ee6f303f3a] (2026-11-22T14:32:51Z)
- (audit adversary) `fm-reviewer traced re-judged --first lanes, merged lanes and stale marks against lanes.parked's tip compare` → pass: an early mark carries its tip, so a moved lane is never hidden from awaiting_merge [tree d3ee6f303f3a] (2026-11-22T14:32:52Z)
- (audit edge) `checked a failed early mark and the end pass` → pass: a failed mark is said on stderr and retried at the end; same reason at the same tip is written once [tree d3ee6f303f3a] (2026-11-22T14:32:52Z)
- (audit operator) `checked writes per park` → pass: one brief write per park as before, only earlier; recover sees parks mid-land [tree d3ee6f303f3a] (2026-11-22T14:32:52Z)
- (audit maintainer) `read mark_park, note_park and the end loop` → pass: one helper used by both paths; review LOW: the left-out test guards the dedupe only (noted) [tree d3ee6f303f3a] (2026-11-22T14:32:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k park_marks` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 16 at a time; slowest: ParkMarks.test_park_marks_a_lane_a_train_left_out_once_too 2s, ParkMarks.test_park_marks_the_lane_stop_before_the_next_train_and_logs_once 2s; cpu 4.2 s) / OK [ran] [tree 7f89d805590e] [world c30dcdb9a4] (2026-11-22T15:23:33Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land --deadline 550` → ✗ exit 1 · Ran 107 tests in 35.3s (97 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 11s, OffTrain.test_a_first_lane_queued_while_closes_are_pendi … kground_skips_the_exec 10s; cpu 195.4 s; waited 17 s of 35 s wall for a slot (49%), 40 s summed over jobs) / FAILED (3 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree 7f89d805590e] [world c30dcdb9a4] (2026-11-22T15:23:33Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land --deadline 550` → ✗ exit 1 · Ran 119 tests in 73.2s (110 jobs, 16 at a time; slowest: SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_i … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree 41d53b355d33] [world c30dcdb9a4] (2026-11-22T19:53:21Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land --deadline 550` → ✗ exit 1 · Ran 27 tests in 11.7s (25 jobs, 16 at a time; slowest: StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:27:56Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land --deadline 550` → ✗ exit 1 · Ran 26 tests in 11.5s (24 jobs, 16 at a time; slowest: ShipAndFirst 4s, ParkMarks.test_park_marks_a_lane_a_train_left_out_once_too 2s, StaleCheckStart … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits) [ran] [tree cc0c79a47e0a] [world c30dcdb9a4] (2026-11-22T21:19:35Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land --deadline 550` → exit 0 · Ran 8 tests in 33.5s (6 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 14s, Restart.test_changed_modules_with_lanes_still_ready_restart_the_land_and_exec_a_fresh_one 4s, ShipDirectCommits 3s; cpu 28.4 s); 111 more green in the cache / OK [ran] [tree 0018d016ea45] [world c30dcdb9a4] (2026-11-22T22:04:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 394507849)` → as recorded before the merge, after lane tip 394507849 [tree 0018d016ea45] (2026-11-22T22:04:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 394507849)` → as recorded before the merge, after lane tip 394507849 [tree 0018d016ea45] (2026-11-22T22:04:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 394507849)` → as recorded before the merge, after lane tip 394507849 [tree 0018d016ea45] (2026-11-22T22:04:36Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 394507849)` → as recorded before the merge, after lane tip 394507849 [tree 0018d016ea45] (2026-11-22T22:04:36Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 394507849)` → as recorded before the merge, after lane tip 394507849 [tree 0018d016ea45] (2026-11-22T22:04:36Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 394507849)` → as recorded before the merge, after lane tip 394507849 [tree 0018d016ea45] (2026-11-22T22:04:36Z)
## Log
- 2026-11-22T13:54:55Z created
- 2026-11-22T13:55:00Z set priority=urgent, scope=['plugin/lib/sampo/train.py', 'plugin/tests/test_lane_land.py']
- 2026-11-22T13:55:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5852.builder.md
- 2026-11-22T13:55:18Z focused
- 2026-11-22T13:55:18Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T14:01:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T14:24:12Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/train.py
- 2026-11-22T14:28:16Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a6e7db80cf707b636 removed, work kept on worktree-agent-a6e7db80cf707b636 (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5852.builder.md
- 2026-11-22T14:30:10Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ab441f1fb1813855f: its start point is now this checkout's (was 6cf53e3bf); work done in the other is not in this diff
- 2026-11-22T14:30:10Z focused
- 2026-11-22T14:32:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T15:22:40Z merged worktree-agent-ab441f1fb1813855f in merge train
- 2026-11-22T15:23:33Z land: close refused: T-5852 not finished; failing (recorded):; step 2: python3 plugin/tests/run.py test_lane_land --deadline 550 → ✗ exit 1 · Ran 107 tests in 35.3s (97 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 11s, OffTrain.test_a_first_lane_queued_while_closes_are_pendi … kground_skips_the_exec 10s; cpu 195.4 s; waited 17 s of 35 s wall for a slot (49%), 40 s summed over jobs) / FAILED (3 classe… @ c0b44417ff81 394507849 eef4beb9f849
- 2026-11-22T19:53:22Z land: close refused: T-5852 not finished; failing (recorded):; step 2: python3 plugin/tests/run.py test_lane_land --deadline 550 → ✗ exit 1 · Ran 119 tests in 73.2s (110 jobs, 16 at a time; slowest: SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_i … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, te… @ 04ba0611b71e 394507849 5215d38a4919
- 2026-11-22T20:27:57Z land: close refused: T-5852 not finished; failing (recorded):; step 2: python3 plugin/tests/run.py test_lane_land --deadline 550 → ✗ exit 1 · Ran 27 tests in 11.7s (25 jobs, 16 at a time; slowest: StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits… @ cea8469cdbf0 394507849 43dedc7f8b7d
- 2026-11-22T21:19:36Z land: close refused: T-5852 not finished; failing (recorded):; step 2: python3 plugin/tests/run.py test_lane_land --deadline 550 → ✗ exit 1 · Ran 26 tests in 11.5s (24 jobs, 16 at a time; slowest: ShipAndFirst 4s, ParkMarks.test_park_marks_a_lane_a_train_left_out_once_too 2s, StaleCheckStart … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the… @ 94d4159e86b0 394507849 1b55ee0c5f21
- 2026-11-22T22:04:48Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:04:58Z done
- 2026-11-22T22:04:58Z land: close commit pending
- 2026-11-22T22:31:13Z committed 698be5b41 (1 file)
- 2026-11-22T22:31:15Z land: close committed
- 2026-11-22T22:31:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab441f1fb1813855f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5840 [FEATURE M, planned, 3 steps] Live-mode lane flow: a clean builder return reviews, accepts, lands and closes with no lead turn; findings stop it (part 2 of T-5495)
- T-5850 [FIX S, active, 2 steps] sampo lane recover takes an accepted lane the land parked at once, not after 15 quiet minutes
- T-5735 [PERFORMANCE M, active, 4 steps] Pipeline fixes go into use within an hour. A lane whose diff touches the pipeline itself…
- decision 2026-11-22: Brief urgent tasks with T-5774's lane code while trunk's sampo lane brief crashes on _defs
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: A land writes a parked lane's lane_stop and Log line the moment it parks it, so lane recover and the lane pilot see the park while the land still runs (T-5852).
TITLE: A land marks a lane's lane_stop when it parks it (T-5852)
LESSON: a state other tools read must be written when it changes, not in the end-of-run summary pass.
NUMBERS: none: no metric moves
DOCS: none: an internal land step
WHY-NOT-CAUGHT: none: no test ran a land that parks a lane and asserts its lane_stop before the next train; ParkMarks does now
LENSES: cost: one brief write per parked lane x once per park x ~100 agents (the end pass did the same write); error: a failed mark prints a line and the land goes on, the end pass retries it; races: a lane re-parked at a moved tip is marked again, an old mark names the old tip so lanes.parked ignores it; test: test_lane_land.ParkMarks.test_park_marks_the_lane_stop_before_the_next_train_and_logs_once; input: the park reason is a gate's output, cut by c.fit and stripped by c.plain before it is printed
## Measurements
none: no metric moves
## Why not caught
none: no test ran a land that parks a lane and asserts its lane_stop before the next train; ParkMarks does now
## Lessons
- a state other tools read must be written when it changes, not in the end-of-run summary pass.
## Plan gaps
- failed first: step 1 Red first in plugin/tests/test_lane_land.py: a land that parks a lane on a precheck conflict and th…
- failed first: step 2 In train.py, move the stop_mark call into note_park (or call it beside it) for every parked pair; k…
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/train.py
