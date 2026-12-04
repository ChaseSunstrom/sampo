---
id: T-4980
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, CHANGELOG.md, docs/map]
depends_on: []
source: discovered
created: 2026-11-18T10:17:36Z
updated: 2026-11-19T16:29:22Z
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
lane_stop: merged 2026-11-19T12:23:31Z
verified: strong
unproven: [meaning]
lane_verified: a8647af1938d2be42452fd0384d32d5bc3cfa6d0
---
# Two merge trains on 2026-11-15 left a lane out because its one added line pushed…
## Raw request
> two merge trains on 2026-11-15 left a lane out because its one added line pushed docs/map/files-lib-4.md over its size cap once merged with another lane's line (T-4764 in 1115n, T-2564 in 1115o; about 40 train minutes each): the builder brief should name the map file that has room (or map lines go to a per-task fragment the land merges into the newest file), and the lane's own shape run should fail when the file is within one line of its cap
> (a follow-up captured on T-3347)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose merge takes MASTER.md or a docs/map file over MAP_FILE_BYTES, alone or with the lanes merged before it, is left out at its merge with the file and size named, before any gate run; the others land — verify with `python3 plugin/tests/run.py test_lane_train -k cap`
- [x] a map file the base already has over the cap blames no lane — verify with `python3 plugin/tests/run.py test_lane_train -k cap`
## Non-goals
## Approach (options → choice → why)
1) Check sizes at each merge in the train's scratch tree (chosen: os.path.getsize on the map files the merge changed, milliseconds; the lane is left out like a conflict, before the gate, so no 40-minute gate and bisection). 2) Per-task map fragments the land merges into the newest shard: removes the cap clash but changes how every lane writes the map, a larger change for later. 3) Fail the lane's own check within one line of the cap: catches a lane alone, never two lanes that only clash together, which is the 2026-11-15 case. selfcheck.map_room (T-4057, T-4411, T-4562) already names a shard near its cap and the room accepted lanes leave.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: two lanes that together take a map file over its cap; a base already over it
2. [x] train._merge_in: after a merge, size the map files it changed; over the cap and under it before: reset to before, leave the lane out
## Resume here
## Docs impact
docs/map/files-lib-6.md (train map union entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k cap` → ✗ exit 1 · Ran 2 tests in 3.2s (2 jobs, 8 at a time; slowest: Train.test_two_lanes_that_together_take_a_map_file_over_its_cap_leave_the_second_out_before_a_gate 1s, Train.test_a_map_file_the_base_has_over_its_cap_blames_no_lane_at_its_merge 1s; cpu 3.7 s) / FAILED (1 classes: test_lane_train.Train.test_two_lanes_that_together_take_a_map_file_over_its_cap_leave_the_second_out_before_a_gate) [ran] [tree 0ef67ba1cecd] [world c30dcdb9a4] (2026-11-18T10:35:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k cap` → exit 0 · Ran 2 tests in 1.2s (2 jobs, 8 at a time; slowest: Train.test_two_lanes_that_together_take_a_map_file_over_its_cap_leave_the_second_out_before_a_gate 1s, Train.test_a_map_file_the_base_has_over_its_cap_blames_no_lane_at_its_merge 0s; cpu 1.7 s) / OK [ran] [tree e2d655a4bc97] [world c30dcdb9a4] (2026-11-18T10:37:52Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k cap` → exit 0 · Ran 2 tests in 1.2s (2 jobs, 8 at a time; slowest: Train.test_two_lanes_that_together_take_a_map_file_over_its_cap_leave_the_second_out_before_a_gate 1s, Train.test_a_map_file_the_base_has_over_its_cap_blames_no_lane_at_its_merge 0s; cpu 1.7 s) / OK [ran] [tree e2d655a4bc97] [world c30dcdb9a4] (2026-11-18T10:37:54Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train test_lane_land test_land_merged test_train test_docs` → exit 0 · Ran 141 tests in 22.2s (67 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Land.test_ships_after_each_train 6s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 4s; cpu 84.5 s; waited 13 s of 22 s wall for a slot (59%), 13 s summed over jobs); 284 more green in the cache / OK [ran] [tree e2d655a4bc97] [world c30dcdb9a4] (2026-11-18T10:38:17Z)
- (audit self) `read _over_cap against both criteria and its three callers (build, the bisection's rebuilds, accept's batch check); ran 302 train and land tests` → met: only MASTER.md and docs/map/*.md the merge changed are sized (one stat and one cat-file each); a file over before the merge, or new and under, blames nothing; reset --hard to the pre-merge head leaves the scratch tree as a conflict's abort does; a batch check with the lane itself over cap falls back to checking each alone [tree e2d655a4bc97] (2026-11-18T10:38:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k cap` → exit 0 · Ran 2 tests in 5.2s (2 jobs, 8 at a time; slowest: Train.test_two_lanes_that_together_take_a_map_file_over_its_cap_leave_the_second_out_before_a_gate 2s, Train.test_a_map_file_the_base_has_over_its_cap_blames_no_lane_at_its_merge 1s; cpu 2.7 s) / OK [ran] [tree f5cc98c66a7d] [world c30dcdb9a4] (2026-11-19T14:03:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k cap` → exit 0 · Ran 2 tests in 5.2s (2 jobs, 8 at a time; slowest: Train.test_two_lanes_that_together_take_a_map_file_over_its_cap_leave_the_second_out_before_a_gate 2s, Train.test_a_map_file_the_base_has_over_its_cap_blames_no_lane_at_its_merge 1s; cpu 2.7 s) / OK [ran] [tree f5cc98c66a7d] [world c30dcdb9a4] (2026-11-19T14:03:58Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e201dc4b)` → as recorded before the merge, after lane tip 3e201dc4b [tree f5cc98c66a7d] (2026-11-19T14:03:58Z)
## Log
- 2026-11-18T10:17:36Z created
- 2026-11-18T10:35:34Z set tier=S, type=FIX, scope=['plugin/lib/sampo/train.py', 'plugin/tests/test_lane_train.py', 'CHANGELOG.md', 'docs/map']
- 2026-11-18T10:35:36Z planned: it has criteria and steps
- 2026-11-18T10:35:37Z lane: ~/.claude/foreman.lanes/T-4980 on foreman/T-4980
- 2026-11-18T10:35:52Z start point recorded late (no focus had kept one): its diff starts at 9a38853
- 2026-11-19T12:23:31Z merged foreman/T-4980 in merge train
- 2026-11-19T13:36:49Z follow-ups settled: f-4794202a captured T-5362
- 2026-11-19T14:04:23Z done
- 2026-11-19T14:04:33Z committed 557be3ab4 (1 file)
- 2026-11-19T14:04:49Z lane removed: ~/.claude/foreman.lanes/T-4980
- 2026-11-19T16:29:22Z verified: the full suite is green on 787233b4a, which contains a8647af19
## Follow-ups captured
- [captured T-5362] FIX: FIX: T-5359 review follow-ups: (1) core.py ~7551: a lane missing from git worktree list gets no sha, so reviewed_tip never counts for it; set f['sha'] from git -C path rev-parse HEAD there, with a test. (2) test_accept_check: add a refused… (f-4794202a followup) — whole text: audits/T-4980.finding-4794202a.md
## Close fields
CHANGELOG: A merge train leaves out a lane that takes MASTER.md or a docs/map file over its 90000-byte cap, alone or with the lanes merged before it, at that lane's merge with the file and size named, instead of finding it with a gate run and a bisection; a file the base already has over the cap blames no lane (T-4980).
TITLE: Train leaves out a map-cap breach at its merge (T-4980)
LESSON: A rule a gate enforces (a size cap) can often be checked at the step that breaks it, in milliseconds: move the check there and the gate never has to bisect for it.
NUMBERS: 2 trains on 2026-11-15 each spent about 40 minutes of gate and bisection on one such line; the check is one stat and one git cat-file per changed map file per merge
DOCS: docs/map/files-lib-6.md (train map union entry)
## Measurements
2 trains on 2026-11-15 each spent about 40 minutes of gate and bisection on one such line; the check is one stat and one git cat-file per changed map file per merge
## Lessons
- A rule a gate enforces (a size cap) can often be checked at the step that breaks it, in milliseconds: move the check there and the gate never has to bisect for it.
## Plan gaps
- failed first: step 1 red: two lanes that together take a map file over its cap; a base already over it
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
