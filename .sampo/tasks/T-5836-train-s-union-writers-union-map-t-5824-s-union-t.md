---
id: T-5836
type: SECURITY
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T11:54:34Z
updated: 2026-11-22T13:20:56Z
asked: derived
builder_model: sonnet
base: 763373c9f54561e8674001fc9ec30fa9d1bc6578
base_tree: b59f4ab324c7c2bf916f5c6a1e78a7a1ddb174fd
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-22T12:20:57Z
plan0_scope: []
pilot_for: 2026-11-22T12:29:46Z
review_tree: 6931755c6ec4
builder_returned: 2026-11-22T12:29:46Z
reviewed_tip: 9d7e25f20fcf3ffcc677797f683e57a47f43f2c2
accepted_at: 1795350609.6
lane_stop: merged 2026-11-22T13:20:26Z
verified: strong
---
# Train's union writers (_union_map, T-5824's _union_tests) refuse a symlinked or non-regular target, like T-5381's map move
## Raw request
> Train's union writers (_union_map, T-5824's _union_tests) refuse a symlinked or non-regular target, like T-5381's map move
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose conflicted map or test file is a symlink outside the scratch tree parks and the target is unchanged — verify with `python3 plugin/tests/run.py test_lane_train -k union_symlink`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] one helper (lstat regular file, realpath under wt, O_NOFOLLOW write) used by every train write site; after T-5824 and T-5381 land
## Resume here
## Docs impact
none: internal helper in train.py, no new module or behaviour users read
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k union_symlink` → exit 0 · Ran 5 tests in 7.8s (5 jobs, 16 at a time; slowest: Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 2s, Train.test_union_symlink_non_regular_target_is_refused 0s, Train.test_union_symlink_leaf_is_refused_and_the_target_unchanged 0s; cpu 6.4 s) / OK [ran] [tree 6931755c6ec4] [world c30dcdb9a4] (2026-11-22T12:22:55Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k union_symlink` → exit 0 · Ran 5 tests in 7.8s (5 jobs, 16 at a time; slowest: Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 2s, Train.test_union_symlink_non_regular_target_is_refused 0s, Train.test_union_symlink_leaf_is_refused_and_the_target_unchanged 0s; cpu 6.4 s) / OK [ran] [tree 6931755c6ec4] [world c30dcdb9a4] (2026-11-22T12:22:55Z)
- `python3 plugin/tests/run.py test_lane_train -k union_symlink` → ✗ exit 1 · Ran 5 tests in 9.4s (5 jobs, 16 at a time; slowest: Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 2s, Train.test_union_symlink_non_regular_target_is_refused 0s, Train.test_union_symlink_parent_folder_is_refused_and_the_target_unchanged 0s; cpu 7.2 s) / FAILED (3 classes: test_lane_train.Train.test_union_symlink_non_regular_target_is_refused, test_lane_train.Train.test_union_symlink_write_helper_never_follows_a_link_swapped_in_after_the_check, test_lane_train.Train.test_union_symlink_parent_folder_is_refused_and_the_target_unchanged) (start tree + this task's tests) [ran] [tree 6931755c6ec4] [world c30dcdb9a4] (2026-11-22T12:23:12Z)
- `python3 plugin/tests/run.py test_lane_train -k union_symlink` → exit 0 · Ran 5 tests in 4.0s (5 jobs, 16 at a time; slowest: Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 1s, Train.test_union_symlink_non_regular_target_is_refused 0s, Train.test_union_symlink_write_helper_never_follows_a_link_swapped_in_after_the_check 0s; cpu 3.0 s) / OK [ran] [tree 6931755c6ec4] [world c30dcdb9a4] (2026-11-22T12:23:12Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k map` → exit 0 · Ran 11 tests in 7.7s (11 jobs, 16 at a time; slowest: Train.test_map_union_follow_up 2s, Covered.test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one 2s, Covered.test_a_module_the_covering_lane_leaves_green_alone_keeps_the_map_blame 2s; cpu 15.1 s) / OK [ran] [tree 6931755c6ec4] [world c30dcdb9a4] (2026-11-22T12:23:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k union_symlink` → exit 0 · Ran 5 tests in 3.6s (5 jobs, 16 at a time; slowest: Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 2s, Train.test_union_symlink_leaf_is_refused_and_the_target_unchanged 0s, Train.test_union_symlink_parent_folder_is_refused_and_the_target_unchanged 0s; cpu 3.1 s) / OK [ran] [tree 6931755c6ec4] [world c30dcdb9a4] (2026-11-22T12:23:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k union_symlink` → exit 0 · Ran 9 tests in 7.9s (9 jobs, 16 at a time; slowest: Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 3s, Train.test_union_symlink_write_helper_never_follows_a_link_swapped_in_after_the_check 1s, Train.test_union_symlink_a_hard_link_made_after_the_check_is_refused_at_the_write 0s; cpu 4.1 s; waited 6 s of 8 s wall for a slot (71%), 19 s summed over jobs) / OK [ran] [tree 4363453841eb] [world c30dcdb9a4] (2026-11-22T12:27:58Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k union or map` → exit 0 · Ran 12 tests in 8.8s (12 jobs, 16 at a time; slowest: Train.test_map_union_follow_up 4s, Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 2s, Train.test_union_symlink_non_regular_target_is_refused 0s; cpu 6.6 s; waited 6 s of 9 s wall for a slot (63%), 30 s summed over jobs) / OK [ran] [tree 4363453841eb] [world c30dcdb9a4] (2026-11-22T12:28:11Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k union -k map` → exit 0 · Ran 19 tests in 15.8s (19 jobs, 16 at a time; slowest: Train.test_map_union_follow_up 6s, Covered.test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one 5s, Covered.test_a_module_the_covering_lane_leaves_green_alone_keeps_the_map_blame 5s; cpu 18.1 s; waited 9 s of 16 s wall for a slot (58%), 61 s summed over jobs) / OK [ran] [tree 4363453841eb] [world c30dcdb9a4] (2026-11-22T12:29:38Z)
- (audit intent) `test_lane_train -k union_symlink 9 OK; prove: 3 of 5 red on the start tree` → pass: a conflicted map file that is a symlink, hard link, folder or sits behind a symlinked folder parks the lane and the target is unchanged [tree 4363453841eb] (2026-11-22T12:30:06Z)
- (audit adversary) `reviewer traced leaf swap, parent swap, hard link added after the check, fifo, stage modes; fix round adds the nlink recheck at write time` → pass: O_NOFOLLOW plus device/inode/nlink compare on the opened file; every resolved-file write in the scratch tree goes through _write_plain [tree 4363453841eb] (2026-11-22T12:30:06Z)
- (audit edge) `checked a write failure and a partial refusal` → pass: OSError on truncate or write returns False, _merge_in aborts the merge, no half-written file or unmerged index (tested) [tree 4363453841eb] (2026-11-22T12:30:06Z)
- (audit operator) `checked cost per merge` → pass: one lstat, realpath and fstat per resolved map file; only on map-conflict merges [tree 4363453841eb] (2026-11-22T12:30:07Z)
- (audit maintainer) `read _plain_file, _write_plain and the tests` → pass: one helper; T-5847 switches T-5824's _union_tests and T-5381's map move to it after they land [tree 4363453841eb] (2026-11-22T12:30:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k union_symlink` → exit 0 · Ran 9 tests in 3.4s (9 jobs, 16 at a time; slowest: Train.test_union_symlink_a_lane_whose_map_file_is_a_link_parks_and_the_target_is_unchanged 1s, Train.test_union_symlink_parent_folder_is_refused_and_the_target_unchanged 0s, Train.test_union_symlink_a_hard_link_made_after_the_check_is_refused_at_the_write 0s; cpu 4.3 s) / OK [ran] [tree 3e5fd0ef99eb] [world c30dcdb9a4] (2026-11-22T13:20:40Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d7e25f20)` → as recorded before the merge, after lane tip 9d7e25f20 [tree 3e5fd0ef99eb] (2026-11-22T13:20:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d7e25f20)` → as recorded before the merge, after lane tip 9d7e25f20 [tree 3e5fd0ef99eb] (2026-11-22T13:20:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d7e25f20)` → as recorded before the merge, after lane tip 9d7e25f20 [tree 3e5fd0ef99eb] (2026-11-22T13:20:40Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d7e25f20)` → as recorded before the merge, after lane tip 9d7e25f20 [tree 3e5fd0ef99eb] (2026-11-22T13:20:40Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d7e25f20)` → as recorded before the merge, after lane tip 9d7e25f20 [tree 3e5fd0ef99eb] (2026-11-22T13:20:40Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9d7e25f20)` → as recorded before the merge, after lane tip 9d7e25f20 [tree 3e5fd0ef99eb] (2026-11-22T13:20:40Z)
## Log
- 2026-11-22T11:54:34Z created
- 2026-11-22T12:20:32Z set priority=urgent
- 2026-11-22T12:20:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5836.builder.md
- 2026-11-22T12:20:57Z focused
- 2026-11-22T12:20:57Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-22T12:24:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T12:28:01Z scope: plugin/lib/sampo/train.py (_write_plain: nlink at write, OSError parks) and plugin/tests/test_lane_train.py (hard-link, swapped-folder, write-failure tests), fix round 1
- 2026-11-22T13:20:26Z merged worktree-agent-a75b6927b87c55d0a in merge train
- 2026-11-22T13:20:46Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T13:20:49Z done
- 2026-11-22T13:20:49Z land: close commit pending
- 2026-11-22T13:20:55Z committed 6cf53e3bf (1 file)
- 2026-11-22T13:20:56Z land: close committed
- 2026-11-22T13:20:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a75b6927b87c55d0a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- T-5339 [FIX S, done, 2 steps] MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom red …
- T-5445 [FIX S, done, 1 steps] MASTER.md merges as a union like CHANGELOG and the docs map: 16 of 31 parked lanes conflicted only on adjacent MASTER.md lines — lesson: Wh…
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
## Close fields
CHANGELOG: The train's map union refuses a symlinked, hard-linked or non-regular target, or one behind a symlinked folder, and parks the lane instead of writing through it (T-5836).
TITLE: Train union writes refuse symlinked and non-regular targets (T-5836)
LESSON: A write into a tree a lane authored goes through one helper that checks lstat, real path and opens with O_NOFOLLOW; checking the leaf's islink alone misses a link in a parent folder.
NUMBERS: none: a safety refusal, no metric
DOCS: none: internal helper in train.py, no new module or behaviour users read
WHY-NOT-CAUGHT: none: the union writer's islink check covered only the leaf and no test made a folder on the path a link
## Measurements
none: a safety refusal, no metric
## Why not caught
none: the union writer's islink check covered only the leaf and no test made a folder on the path a link
## Lessons
- A write into a tree a lane authored goes through one helper that checks lstat, real path and opens with O_NOFOLLOW; checking the leaf's islink alone misses a link in a parent folder.
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
