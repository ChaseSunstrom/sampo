---
id: T-5381
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train_map_cap.py, plugin/tests/test_lane_train.py, docs/map/files-lib-6.md, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-19T17:26:15Z
updated: 2026-11-22T16:40:59Z
base_note: 
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-19T17:27:18Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_train_map_cap.py, plugin/tests/test_lane_train.py, docs/map/files-lib-6.md, CHANGELOG.md]
inferred_deps: [T-3137]
inferred_why: T-3137: named in its request
group: docs map shard caps
recoveries: [uncommitted@2026-11-21T21:35:33Z, uncommitted@2026-11-22T01:20:32Z]
pilot_for: 2026-11-22T11:58:14Z
builder_returned: 2026-11-22T11:58:14Z
reviewed_tip: ff4f73aedd13e70b7a25e0809f3d096e2773d68f
accepted_at: 1795356044.2
lane_stop: merged 2026-11-22T14:22:34Z
lane_stop_tip: aad156678947295bf3b2d418b009cbf7db97c997
ptier: normal
ptier_why: claimed M; 5 files; 675 changed lines; no linked test for plugin/lib/sampo/train.py
verified: strong
unproven: [docs, meaning, perf-typed]
---
# PERF: a train merge that takes a docs/map shard or MASTER.md over its cap moves the lane's new map entries to a shard with room instead of leaving the lane out (slice of T-3137)
## Raw request
> T-3137 (user): invent new tech so merges happen very quickly, still making sure everything works. Slice: 2026-11-19 the ~119 waiting lanes add net 42.7 KB to docs/map/files-lib-4.md (76.5 KB now, cap 90 KB), 21.5 KB to MASTER.md (74.9 KB) and 13.4 KB to files-lib-2.md (86.9 KB): train._over_cap (T-4980) would leave about 35 lanes out, each needing a hand move of its map line, a new check and another train. Each lane alone is under the cap; only the combination is over.
## Interpretation
Reading 1: the train itself makes room when the combination of lanes overflows a map file, by moving only what the lane added (chosen). Reading 2: rebalance the shards on trunk by hand before each train (ruled out: no block of files-lib-4 is free of the waiting lanes' edits that would make 42 KB of room, and it recurs every train).
## Assumptions (confidence)
## Acceptance criteria
- [x] a merge in a train that takes a docs/map shard over MAP_FILE_BYTES moves the whole entries the lane added to that file (new bullets with their continuation lines, never an edit of an existing one) to the shard with the most room, or a new shard with the same header shape when none has room, and repoints those entries' MASTER.md index links; the lane lands, the move is named in the train's report — verify with `python3 plugin/tests/run.py test_train_map_cap`
- [x] a merge that takes MASTER.md over its cap shortens the lane's added index lines to the short form (name… and link); still over after the move or the shortening, the lane is left out as before — verify with `python3 plugin/tests/run.py test_train_map_cap test_lane_train`
## Non-goals
T-3137 (user): invent new tech so merges happen very quickly, still making sure everything works — this slice covers only the map cap's leave-outs; the rest stays in T-3137 and its other slices (T-5380, T-5365, T-5083, T-5368). Each lane alone is under the cap; only the combination is over — nothing changes for a lane that fits.
## Approach (options → choice → why)
1) Use what exists: extend train._over_cap (T-4980), which already detects the overflow at the merge, to relocate the lane's new bullets (git diff before..HEAD of that file, whole added bullets only) to the shard with the most room or a new one, repoint MASTER.md links, and amend the merge; shortening MASTER.md index lines for the MASTER case — fails if: the moved text is not word for word, or an edited bullet is split from its original (only pure additions move; anything else is left out as today). 2) Do less: leave lanes out as today and move map lines by hand per lane — fails: about 35 lanes, each a new check and train. 3) Raise MAP_FILE_BYTES — fails: the cap is what one Read opens whole (T-2915). Choice 1 (85%): the merge already knows the overflow and the lane's diff; moving pure additions is mechanical and testable, and the existing leave-out stays the fallback.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_land.py, docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py; past FIXes T-2895, T-2911, T-2933, T-2944, T-2949.
## Execution prompt
## Steps
1. [x] Failing tests: shard overflow moves new bullets and repoints MASTER links; no shard with room makes a new one; an edited existing bullet is never moved (the lane is left out as before); MASTER.md overflow shortens the lane's own index lines; still over leaves it out
2. [x] _over_cap relocation in train.py (a pure function over the merged tree and the pre-merge tree, then an amend of the merge commit), the train report's line, map bullet and CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-22T11:50:46Z steps 2/2 done
- git: worktree-agent-a4d63ec66bfdbf05b; 3 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, plugin/tests/test_train_map_cap.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_train_map_cap.py, plugin/tests/test_lane_train.py
## Docs impact
docs/map/files-lib-6.md train entry
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → ✗ exit 1 · Ran 11 tests in 22.7s (8 jobs, 8 at a time; slowest: MapCap.test_master_still_over_after_shortening_leaves_the_lane_out 3s, MapCap.test_a_new_bullet_b … dited_existing_bullet_is_never_moved_and_the_lane_is_left_out 2s; cpu 14.7 s; waited 12 s of 23 s wall for a slot (52%), 54 s summed over jobs) / FAILED (3 classes: test_train_map_cap.MapCap.test_new_bullets_move_to_the_shard_with_most_room_and_their_index_link_follows, test_train_map_cap.MapCap.test_no_shard_with_room_makes_a_new_one_with_the_same_header_shape, test_train_map_cap.MapCap.test_only_a_shard_of_the_same_section_takes_the_entries) [ran] [tree 34bd397e2bed] [world c30dcdb9a4] (2026-11-19T17:35:40Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → ✗ exit 1 · Ran 7 tests in 19.9s (7 jobs, 8 at a time; slowest: MapCap.test_master_still_over_after_shortening_leaves_the_lane_out 2s, MapCap.test_master_over_its_cap_shortens_the_lanes_added_index_lines 2s, MapCap.test_no_shard_with_room_makes_a_new_one_with_the_same_header_shape 2s; cpu 14.2 s; waited 11 s of 20 s wall for a slot (55%), 42 s summed over jobs); 4 more green in the cache / FAILED (1 classes: test_train_map_cap.MapCap.test_new_bullets_move_to_the_shard_with_most_room_and_their_index_link_follows) [ran] [tree 4a6ab424df6f] [world c30dcdb9a4] (2026-11-19T17:36:39Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 7 tests in 20.6s (7 jobs, 8 at a time; slowest: MapCap.test_only_a_shard_of_the_same_section_takes_the_entries 2s, MapCap.test_master_still_over_after_shortening_leaves_the_lane_out 2s, MapCap.test_new_bullets_move_to_the_shard_with_most_room_and_their_index_link_follows 2s; cpu 18.1 s; waited 10 s of 21 s wall for a slot (47%), 33 s summed over jobs); 4 more green in the cache / OK [ran] [tree f3995ad5d349] [world c30dcdb9a4] (2026-11-19T17:37:05Z)
- (step 2) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 7 tests in 20.6s (7 jobs, 8 at a time; slowest: MapCap.test_only_a_shard_of_the_same_section_takes_the_entries 2s, MapCap.test_master_still_over_after_shortening_leaves_the_lane_out 2s, MapCap.test_new_bullets_move_to_the_shard_with_most_room_and_their_index_link_follows 2s; cpu 18.1 s; waited 10 s of 21 s wall for a slot (47%), 33 s summed over jobs); 4 more green in the cache / OK [ran] [tree f3995ad5d349] [world c30dcdb9a4] (2026-11-19T17:37:05Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 75 s [ran] [tree f3995ad5d349] [world c30dcdb9a4] (2026-11-19T17:40:08Z)
- (ac 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 75 s [ran] [tree f3995ad5d349] [world c30dcdb9a4] (2026-11-19T17:40:08Z)
- (step 1) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 75 s [ran] [tree f3995ad5d349] [world c30dcdb9a4] (2026-11-19T17:40:08Z)
- (step 1) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 8 at a time; slowest: ; cpu 2.8 s); 11 more green in the cache / OK [ran] [tree 79432db00a83] [world c30dcdb9a4] (2026-11-19T17:48:52Z)
- (step 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 8 tests in 17.1s (8 jobs, 8 at a time; slowest: MapCap.test_an_edited_existing_bullet_is_never_moved_and_the_lane_is_left_out 2s, MapCap.test_a_new_bullet_beside_an_edit_is_left_out_whole 1s, MapCap.test_only_a_shard_of_the_same_section_takes_the_entries 1s; cpu 15.6 s; waited 8 s of 17 s wall for a slot (44%), 30 s summed over jobs); 113 more green in the cache / OK [ran] [tree 79432db00a83] [world c30dcdb9a4] (2026-11-19T17:49:11Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 11 tests in 67.2s (8 jobs, 16 at a time; slowest: MapCap.test_new_bullets_move_to_the_shard_with_most_room_and_their_index_link_follows 4s, MapCap.test_only_a_shard_of_the_same_section_takes_the_entries 4s, MapCap.test_master_over_its_cap_shortens_the_lanes_added_index_lines 4s; cpu 24.6 s; waited 20 s of 67 s wall for a slot (30%), 124 s summed over jobs) / OK [ran] [tree 97068e48ef9f] [world c30dcdb9a4] (2026-11-21T21:39:46Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → ✗ exit 1 (never ran: the test module test_train_map_cap couldn't import) · Ran 3 tests in 3.8s (3 jobs, 16 at a time; slowest: ShardOverflow 0s, MasterOverflow 0s, Reported 0s; cpu 3.7 s) / FAILED (3 classes: test_train_map_cap.ShardOverflow, test_train_map_cap.MasterOverflow, test_train_map_cap.Reported) [ran] [tree b3b2832c05c9] [world c30dcdb9a4] (2026-11-22T11:48:30Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → ✗ exit 1 · Ran 13 tests in 10.0s (3 jobs, 16 at a time; slowest: ShardOverflow 1s, MasterOverflow 1s, Reported 0s; cpu 8.0 s) / FAILED (2 classes: test_train_map_cap.ShardOverflow, test_train_map_cap.MasterOverflow) [ran] [tree 6a9e9a2f71a2] [world c30dcdb9a4] (2026-11-22T11:49:23Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → ✗ exit 1 · Ran 12 tests in 9.2s (2 jobs, 16 at a time; slowest: ShardOverflow 1s, MasterOverflow 1s; cpu 8.0 s); 1 more green in the cache / FAILED (1 classes: test_train_map_cap.ShardOverflow) [ran] [tree da5d75c269dd] [world c30dcdb9a4] (2026-11-22T11:50:01Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 8 tests in 13.1s (1 jobs, 16 at a time; slowest: ShardOverflow 1s; cpu 7.7 s); 5 more green in the cache / OK [ran] [tree 99d3c2115f7a] [world c30dcdb9a4] (2026-11-22T11:50:18Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 132 tests in 24.2s (124 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 4s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 4s; cpu 140.8 s; waited 15 s of 24 s wall for a slot (60%), 48 s summed over jobs); 13 more green in the cache / OK [ran] [tree 14d84651862e] [world c30dcdb9a4] (2026-11-22T11:51:58Z)
- (ac 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 132 tests in 24.2s (124 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 4s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 4s; cpu 140.8 s; waited 15 s of 24 s wall for a slot (60%), 48 s summed over jobs); 13 more green in the cache / OK [ran] [tree 14d84651862e] [world c30dcdb9a4] (2026-11-22T11:51:58Z)
- (step 1) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 13 more green in the cache / OK [ran] [tree 51d7d5d9b4e8] [world c30dcdb9a4] (2026-11-22T11:52:29Z)
- (step 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 126 tests in 30.2s (122 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 12s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 6s, AffectedGate.test_a_gate_that_passed_before_the_red_one_reruns_in_the_confirm 5s; cpu 146.8 s; waited 20 s of 30 s wall for a slot (67%), 66 s summed over jobs; left free slots to others: fair share 1 s of 30 s wall); 19 more green in the cache / OK [ran] [tree 51d7d5d9b4e8] [world c30dcdb9a4] (2026-11-22T11:53:01Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 19 tests in 12.0s (4 jobs, 16 at a time; slowest: ShardOverflow 1s, Symlinks 1s, MasterOverflow 1s; cpu 8.7 s) / OK [ran] [tree ee205a870ef6] [world c30dcdb9a4] (2026-11-22T11:55:39Z)
- (step 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 126 tests in 108.7s (122 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 11s, AffectedGate.test_a_class_green_alone_bisects_with_the_whole_suite_gate 6s, AffectedGate.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 5s; cpu 151.9 s; waited 92 s of 109 s wall for a slot (85%), 1210 s summed over jobs; left free slots to others: a priority run 35 s of 109 s wall); 25 more green in the cache / OK [ran] [tree ee205a870ef6] [world c30dcdb9a4] (2026-11-22T11:57:31Z)
- (audit intent) `test_train_map_cap 19 and test_lane_train 126 green; ac 1-2 evidence recorded` → pass: an over-cap shard's new bullets move to a shard with room (or a new one) with MASTER.md links repointed; MASTER.md over cap gets the lane's index lines cut [tree ee205a870ef6] (2026-11-22T11:58:32Z)
- (audit adversary) `automated security review: symlink write-through` → pass: _map_path refuses links, non-regular files and paths leaving the tree; O_NOFOLLOW reads and writes; all targets checked before the first write; 6 Symlinks tests red then green [tree ee205a870ef6] (2026-11-22T11:58:32Z)
- (audit edge) `checked a non-addition and an unknown bullet shape` → pass: only pure additions move; any doubt falls back to the old leave-out; a failed move resets and removes an untracked new shard [tree ee205a870ef6] (2026-11-22T11:58:32Z)
- (audit operator) `checked timeouts and a second run` → pass: git show calls bounded at 60 s; a second run finds nothing over the cap [tree ee205a870ef6] (2026-11-22T11:58:32Z)
- (audit maintainer) `read _make_room, _relieve, _over_cap and the map line` → pass: files-lib-6 train entry names T-5381; divergence from trunk is left to the train's merge [tree ee205a870ef6] (2026-11-22T11:58:32Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 169 tests in 158.8s (146 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 6s, AffectedGate.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 5s; cpu 179.9 s; waited 136 s of 159 s wall for a slot (86%), 1788 s summed over jobs) / OK [ran] [tree bc15f0d90dbe] [world c30dcdb9a4] (2026-11-22T13:59:24Z)
- (ac 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 169 tests in 158.8s (146 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 6s, AffectedGate.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 5s; cpu 179.9 s; waited 136 s of 159 s wall for a slot (86%), 1788 s summed over jobs) / OK [ran] [tree bc15f0d90dbe] [world c30dcdb9a4] (2026-11-22T13:59:24Z)
- (step 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 1 tests in 10.7s (1 jobs, 16 at a time; slowest: LandNice 0s; cpu 7.9 s); 168 more green in the cache / OK [ran] [tree bc15f0d90dbe] [world c30dcdb9a4] (2026-11-22T14:00:20Z)
- (audit intent) `test_train_map_cap 19 and test_lane_train 126 green; ac 1-2 evidence recorded; recovery merge with T-5824 kept both sides in _merge_in and passes moved on the test-union path, 169 green, shape trio green` → pass: an over-cap shard's new bullets move to a shard with room (or a new one) with MASTER.md links repointed; MASTER.md over cap gets the lane's index lines cut [tree bc15f0d90dbe] (2026-11-22T14:00:41Z)
- (audit adversary) `automated security review: symlink write-through` → pass: _map_path refuses links, non-regular files and paths leaving the tree; O_NOFOLLOW reads and writes; all targets checked before the first write; 6 Symlinks tests red then green [tree bc15f0d90dbe] (2026-11-22T14:00:41Z)
- (audit edge) `checked a non-addition and an unknown bullet shape` → pass: only pure additions move; any doubt falls back to the old leave-out; a failed move resets and removes an untracked new shard [tree bc15f0d90dbe] (2026-11-22T14:00:42Z)
- (audit operator) `checked timeouts and a second run` → pass: git show calls bounded at 60 s; a second run finds nothing over the cap [tree bc15f0d90dbe] (2026-11-22T14:00:42Z)
- (audit maintainer) `read _make_room, _relieve, _over_cap and the map line` → pass: files-lib-6 train entry names T-5381; divergence from trunk is left to the train's merge [tree bc15f0d90dbe] (2026-11-22T14:00:42Z)
- (ac 1) `python3 plugin/tests/run.py test_train_map_cap` → exit 0 · Ran 19 tests in 27.5s (4 jobs, 16 at a time; slowest: ShardOverflow 1s, Symlinks 1s, MasterOverflow 0s; cpu 21.6 s) / OK [ran] [tree ba3dc8059e0b] [world c30dcdb9a4] (2026-11-22T16:34:45Z)
- (ac 2) `python3 plugin/tests/run.py test_train_map_cap test_lane_train` → exit 0 · Ran 165 tests in 46.7s (150 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 4s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 4s; cpu 172.2 s; waited 23 s of 47 s wall for a slot (48%), 157 s summed over jobs; left free slots to others: fair share 16 s of 47 s wall); 11 more green in the cache / OK [ran] [tree ba3dc8059e0b] [world c30dcdb9a4] (2026-11-22T16:34:45Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff4f73aed)` → as recorded before the merge, after lane tip ff4f73aed [tree ba3dc8059e0b] (2026-11-22T16:34:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff4f73aed)` → as recorded before the merge, after lane tip ff4f73aed [tree ba3dc8059e0b] (2026-11-22T16:34:45Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff4f73aed)` → as recorded before the merge, after lane tip ff4f73aed [tree ba3dc8059e0b] (2026-11-22T16:34:45Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff4f73aed)` → as recorded before the merge, after lane tip ff4f73aed [tree ba3dc8059e0b] (2026-11-22T16:34:45Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff4f73aed)` → as recorded before the merge, after lane tip ff4f73aed [tree ba3dc8059e0b] (2026-11-22T16:34:45Z)
## Log
- 2026-11-19T17:26:15Z created
- 2026-11-19T17:26:31Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_train_map_cap`
- 2026-11-19T17:26:31Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_train_map_cap test_lane_train`
- 2026-11-19T17:26:32Z set priority=urgent
- 2026-11-19T17:26:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5381.builder.md
- 2026-11-19T17:27:18Z focused
- 2026-11-19T17:27:18Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-21T21:35:33Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aa3c90529fc658e94 removed, work kept on worktree-agent-aa3c90529fc658e94 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-21T21:35:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5381.builder.md
- 2026-11-21T21:36:42Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aff80b53f31738c40: its start point is now this checkout's (was 861ca8e72); work done in the other is not in this diff
- 2026-11-21T21:36:42Z focused
- 2026-11-22T01:20:32Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aff80b53f31738c40 removed, work kept on worktree-agent-aff80b53f31738c40 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T11:44:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5381.builder.md
- 2026-11-22T11:44:19Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a4d63ec66bfdbf05b: its start point is now this checkout's (was 11a7f66f9); work done in the other is not in this diff
- 2026-11-22T11:44:19Z focused
- 2026-11-22T11:53:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:55:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a4d63ec66bfdbf05b removed, work kept on worktree-agent-a4d63ec66bfdbf05b (forced: accepted lane parked by the running land at 07:20 on a trunk conflict; its builder returned hours ago; recover cannot see the park until the land ends (T-5852))
- 2026-11-22T13:55:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5381.builder.md
- 2026-11-22T13:56:07Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a0225af1c43e32f8e: its start point is now this checkout's (was b0adc1bb9); work done in the other is not in this diff
- 2026-11-22T13:56:07Z focused
- 2026-11-22T14:00:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T14:05:42Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-22T14:22:34Z merged worktree-agent-a0225af1c43e32f8e in merge train
- 2026-11-22T16:33:15Z scope: widened by the lane diff reviewed and merged at tip ff4f73aed (land)
- 2026-11-22T16:34:51Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T16:34:59Z done
- 2026-11-22T16:34:59Z land: close commit pending
- 2026-11-22T16:40:57Z committed 6dcd92792 (1 file)
- 2026-11-22T16:40:59Z land: close committed
- 2026-11-22T16:40:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0225af1c43e32f8e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5380 [PERFORMANCE M, active, 2 steps] PERF: a lane check's repo-shape stage runs once for the lanes waiting on it, on one merged scratch tree (slice of T-3137)
- T-4562 [CLEAN S, done, 1 steps] CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an… — lesson: Move prose out of a capped index into a…
- T-3138 [PERFORMANCE L, blocked, 4 steps] Fast merges: seconds-to-minutes instead of an hour, still proven: a runtime map of what each hook loads, content-hashed test res…
- decision 2026-11-19: T-5381 (train relocates a lane's new map entries when the combination overflows a shard, slice of the user's T-3137) is briefed past the unmerged ca…
- the similar finished task took 1 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-19): CHANGELOG.md, docs/map/files-lib-6.md, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A train merge that takes a docs/map shard over its cap now moves the lane's new bullets to a shard with room (or a new one) and repoints their MASTER.md links, and one that takes MASTER.md over shortens the lane's index lines, instead of leaving the lane out (T-5381).
TITLE: Train moves a lane's map entries to a shard with room instead of leaving it out (T-5381)
LESSON: When a merge-time guard rejects a lane for a size cap, check whether the rejected part is a pure addition that can be relocated: fail closed on any doubt, but do not park work the tool could place itself.
NUMBERS: none: behavior change, no metric measured
DOCS: docs/map/files-lib-6.md train entry
## Measurements
none: behavior change, no metric measured
## Lessons
- When a merge-time guard rejects a lane for a size cap, check whether the rejected part is a pure addition that can be relocated: fail closed on any doubt, but do not park work the tool could place itself.
## Files touched
- plugin/tests/test_train_map_cap.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
- MASTER.md
- plugin/tests/test_lane_train.py
