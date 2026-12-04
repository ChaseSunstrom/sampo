---
id: T-9437
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T12:55:56Z
updated: 2026-12-01T14:06:44Z
asked: derived
base: e3ceefca3feacc32b55d175f94178512080bccb4
base_tree: 8b32f444761e63010b1d718fadac479204c7cf44
reviewed_tip: 9b76bdb355c6cd463e4fb1e08b4704d79c6694f4
ptier: small
ptier_why: claimed S
accepted_tip: 9b76bdb355c6cd463e4fb1e08b4704d79c6694f4
accepted_at: 1796129981.4
lane_stop: merged 2026-12-01T14:03:59Z
verified: strong
---
# Land stops when a train's whole batch is refused in a subset build: a lease taken mid-land (T-9140 on T-9431's _land_trains at 06:33, T-8341 on T-6823's map at 04:12) made shape() return cut and the land raised 'nothing landed and no lane parked'; such lanes are left out like the T-8258 subset case
## Raw request
> Land stops when a train's whole batch is refused in a subset build: a lease taken mid-land (T-9140 on T-9431's _land_trains at 06:33, T-8341 on T-6823's map at 04:12) made shape() return cut and the land raised 'nothing landed and no lane parked'; such lanes are left out like the T-8258 subset case
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a one-lane train whose lane a builder leases after the first build leaves that lane out and the land goes on — verify with `python3 plugin/tests/run.py test_lane_train -k leased_after_the_first_build`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test: one-lane train, lease written by the first shape run, red; fix shape() to judge a whole-pool refusal as the base tree (green); final build names the lane
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_lane_train -k leased_after_the_first_build` → ✗ exit 1 · Ran 1 tests in 12.6s (1 jobs, 14 at a time; slowest: Train 2s; cpu 7.6 s) / FAILED (1 classes: test_lane_train.Train) (start tree + this task's tests) [ran] [tree 3ce6aad32b26] [world c30dcdb9a4] (2026-12-01T12:58:57Z)
- `python3 plugin/tests/run.py test_lane_train -k leased_after_the_first_build` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 14 at a time; slowest: Train 1s; cpu 2.2 s) / OK · ran in lane ../foreman.lanes/T-9437 [ran] [tree 3ce6aad32b26] [world c30dcdb9a4] (2026-12-01T12:58:57Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k leased -k live_shape -k shape_cull` → exit 0 · Ran 21 tests in 27.4s (21 jobs, 14 at a time; slowest: Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 9s, Train.test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third 7s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 5s; cpu 27.8 s; waited 20 s of 27 s wall for a slot (73%), 190 s summed over jobs; left free slots to others: a priority run 11 s of 27 s wall) / OK · ran in lane ../foreman.lanes/T-9437 [ran] [tree 3ce6aad32b26] [world c30dcdb9a4] (2026-12-01T12:59:34Z)
- (audit intent) `read the diff against the 06:33 and 04:12 stop lines: shape() no longer cuts a whole pool that merged nothing; the kept build names each refused lane and _none's left makes the land park it and go on (train.py 5904-5910)` → matches: the one-lane lease case now ends 'nothing landed: T-N: … leases', which note_park handles [tree 3ce6aad32b26] (2026-12-01T12:59:37Z)
- (audit edge) `a whole pool refused by a real conflict (not a lease): the kept build refuses it too and names it, so it waits like the lease case; a pool where only some lanes merged is unchanged (T-8258 tests, 21 shape tests green)` → no new stop path; the cut verdict stays for a red build (base_judged, rnd 2) [tree 3ce6aad32b26] (2026-12-01T12:59:38Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k leased_after_the_first_build` → exit 0 · Ran 1 tests in 4.6s (1 jobs, 14 at a time; slowest: Train 2s; cpu 2.3 s) / OK [ran] [tree 2dc7dc1188d7] [world c30dcdb9a4] (2026-12-01T14:04:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9b76bdb355)` → as recorded before the merge, after lane tip 9b76bdb355 [tree 2dc7dc1188d7] (2026-12-01T14:04:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9b76bdb355)` → as recorded before the merge, after lane tip 9b76bdb355 [tree 2dc7dc1188d7] (2026-12-01T14:04:50Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9b76bdb355)` → as recorded before the merge, after lane tip 9b76bdb355 [tree 2dc7dc1188d7] (2026-12-01T14:04:50Z)
## Log
- 2026-12-01T12:55:56Z created
- 2026-12-01T12:56:02Z set priority=urgent
- 2026-12-01T12:56:05Z lane: ~/.claude/foreman.lanes/T-9437 on foreman/T-9437
- 2026-12-01T14:03:59Z merged foreman/T-9437 in merge train
- 2026-12-01T14:05:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T14:05:13Z done
- 2026-12-01T14:05:13Z land: close commit pending
- 2026-12-01T14:06:41Z committed 8c3513d199 (1 file)
- 2026-12-01T14:06:43Z land: close committed
- 2026-12-01T14:06:44Z lane removed: ~/.claude/foreman.lanes/T-9437
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
