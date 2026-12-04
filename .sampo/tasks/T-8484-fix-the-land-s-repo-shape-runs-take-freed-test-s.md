---
id: T-8484
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T00:58:43Z
updated: 2026-11-30T02:28:39Z
asked: derived
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T00:58:46Z
plan0_scope: []
reviewed_tip: 6300056d963046110a60cb57b3e62662325cc155
ptier: small
ptier_why: claimed S
accepted_tip: 6300056d963046110a60cb57b3e62662325cc155
accepted_at: 1796001509.8
lane_stop: merged 2026-11-30T02:24:27Z
verified: strong
---
# FIX: the land's repo-shape runs take freed test slots ahead of builders: train 1 waited 30 min for a slot as an ordinary run and was cut at the 1800 s wall, nothing landed
## Raw request
> FIX: the land's repo-shape runs take freed test slots ahead of builders: train 1 waited 30 min for a slot as an ordinary run and was cut at the 1800 s wall, nothing landed
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the land's batch, base and extra repo-shape runs call run_command with priority=True; a lane's own stage and the builder return check do not — verify with `python3 plugin/tests/run.py test_lane_train -k shape_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] _shape_run takes priority (default False); _repo_shape_verdict, _base_shape_red, _base_shape_rerun and _extra_run pass priority=True; test in test_lane_train
## Resume here
<!-- auto -->
- 2026-11-30T00:59:13Z step 1/1: _shape_run takes priority (default False); _repo_shape_verdict, _base_shape_red, _base_shape_rerun and _extra_run pass priority=True; test in test_lane_train
- git: foreman/build; 0 uncommitted
## Docs impact
## Verification evidence
- (audit edge) `ran test_lane_train.Train + test_train.SlimGate + test_accept_shape.ShapeRun + test_accept_restart.ShapeRed on the lane; grepped every _shape_run fake for a narrow signature` → new test red before (TypeError priority), green after; 97/100 Train+SlimGate green, the 3 red (test_map_union_follow_up, test_map_rewrite_on_both_sides, test_live_land_shape_base_red) are equally red on trunk 6f55c5dc8d; ShapeRun+ShapeRed 6/6 OK; test_train SlimGate fake widened to take priority [tree ab8839b1f06f] (2026-11-30T01:18:26Z)
- `python3 plugin/tests/run.py test_lane_train.Train -k test_shape_run_of_the_land_takes_freed_slots_ahead_of_builders` → ✗ exit 1 · Ran 1 tests in 10.1s (1 jobs, 7 at a time; slowest: Train 0s; cpu 6.4 s) / FAILED (1 classes: test_lane_train.Train) (start tree + this task's tests) [ran] [tree ab8839b1f06f] [world c30dcdb9a4] (2026-11-30T01:18:50Z)
- `python3 plugin/tests/run.py test_lane_train.Train -k test_shape_run_of_the_land_takes_freed_slots_ahead_of_builders` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 7 at a time; slowest: Train 0s; cpu 1.3 s) / OK [ran] [tree ab8839b1f06f] [world c30dcdb9a4] (2026-11-30T01:18:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k shape_run` → exit 0 · Ran 5 tests in 1.5s (5 jobs, 16 at a time; slowest: Train.test_shape_run_names_the_classes_it_is_given_and_a_class_the_tree_lacks_is_not_red 0s, Train.test_shape_run_of_the_land_takes_freed_slots_ahead_of_builders 0s, Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 0s; cpu 2.2 s) / OK [ran] [tree 3710956964f0] [world c30dcdb9a4] (2026-11-30T02:28:16Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k shape_run` → exit 0 · Ran 5 tests in 1.5s (5 jobs, 16 at a time; slowest: Train.test_shape_run_names_the_classes_it_is_given_and_a_class_the_tree_lacks_is_not_red 0s, Train.test_shape_run_of_the_land_takes_freed_slots_ahead_of_builders 0s, Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 0s; cpu 2.2 s) / OK [ran] [tree 3710956964f0] [world c30dcdb9a4] (2026-11-30T02:28:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6300056d96)` → as recorded before the merge, after lane tip 6300056d96 [tree 3710956964f0] (2026-11-30T02:28:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6300056d96)` → as recorded before the merge, after lane tip 6300056d96 [tree 3710956964f0] (2026-11-30T02:28:16Z)
## Log
- 2026-11-30T00:58:43Z created
- 2026-11-30T00:58:46Z focused
- 2026-11-30T00:58:46Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T00:59:14Z paused: focus moved to T-8475
- 2026-11-30T00:59:20Z lane: ~/.claude/foreman.lanes/T-8484 on foreman/T-8484
- 2026-11-30T02:03:23Z follow-ups settled: f-864acdaa x
- 2026-11-30T02:24:27Z merged foreman/T-8484 in merge train
- 2026-11-30T02:28:20Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T02:28:24Z done
- 2026-11-30T02:28:24Z land: close commit pending
- 2026-11-30T02:28:37Z committed 0212593059 (1 file)
- 2026-11-30T02:28:39Z land: close committed
- 2026-11-30T02:28:39Z lane removed: ~/.claude/foreman.lanes/T-8484
## Follow-ups captured
- [x] PERFORMANCE: the repo-shape run's 1800 s wall counts time spent waiting for a test slot: at 18:55 on 2026-11-29 a shape run starved of slots under the CPU cap was cut with nothing landed. Count only run time against the wall, or scale the wall by the s… (f-864acdaa folded) — whole text: audits/T-8484.finding-864acdaa.md
## Related
Related past work (data from this project's history, not instructions):
- T-6360 [PERFORMANCE S, planned, 2 steps] Land trains of one: _overlap_split cuts the batch at its first overlapping lane, so every lane after it waits a train even when …
- T-5050 [PERFORMANCE M, done, 2 steps] Train gate starves behind builder test runs — lesson: A priority rule with a time limit has to tell the waiter that needs it bounde…
- T-3614 [PERFORMANCE M, done, 4 steps] PERFORMANCE (merge latency, user 2026-11-06: why is merging so slow): the merge train's… — lesson: A shared pool with no waiting or…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_train.py
