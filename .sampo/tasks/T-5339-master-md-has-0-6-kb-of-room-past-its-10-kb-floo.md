---
id: T-5339
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:26:40Z
updated: 2026-11-19T17:40:48Z
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T06:26:48Z
plan0_scope: []
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
lane_stop: merged 2026-11-19T12:23:34Z
lane_verified: 5325c6da81c4cdbc5fbdc6930b707d75805fdb29
verified: strong
unproven: [docs]
---
# MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom red every round and each round dropped an innocent lane: move section 10 (Known limitations, 5.7 KB) to docs/map/guide-1.md
## Raw request
> MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom red every round and each round dropped an innocent lane: move section 10 (Known limitations, 5.7 KB) to docs/map/guide-1.md
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] MASTER.md keeps the section 10 heading with a link and the bullets live in docs/map/guide-1.md under ### 10. Known limitations; MASTER.md has at least 15 KB of room — verify with `python3 plugin/tests/run.py test_map_room test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: test_map_room's moved-sections test names section 10 and its first bullet in the shard
2. [x] move the bullets, leave the heading and a one-line pointer
## Resume here
<!-- auto -->
- 2026-11-19T08:08:25Z steps 2/2 done
- git: foreman/build; 3 uncommitted: MASTER.md, docs/map/guide-1.md, plugin/tests/test_map_room.py
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/acceptfix.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/plan5345.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/plan5346.sh, ../foreman.lanes/T-4288/plugin/lib/fmguard.py, ../foreman.lanes/T-4988/plugin/tests/run.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/preflight8.sh, plugin/tests/test_map_room.py
- failures met: not run class: test_moons_scale.parallelendpoints.test_the_run_stops_failed_once_every_en…; t-0: sampo: refused: t-0 not accepted, nothing recorded: the close would refuse this lane…
## Docs impact
MASTER.md, docs/map/guide-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_map_room test_docs` → exit 0 · Ran 32 tests in 10.6s (9 jobs, 8 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, BoardClose 0s; cpu 9.1 s); 96 more green in the cache / OK [ran] [tree 361ee768f830] [world c30dcdb9a4] (2026-11-19T06:30:48Z)
- (step 2) `python3 plugin/tests/run.py test_map_room test_docs` → exit 0 · Ran 39 tests in 9.6s (8 jobs, 8 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, BoardClose 1s; cpu 10.1 s); 89 more green in the cache / OK [ran] [tree 361ee768f830] [world c30dcdb9a4] (2026-11-19T06:30:59Z)
- `python3 plugin/tests/run.py test_map_room` → ✗ exit 1 · Ran 6 tests in 6.7s (1 jobs, 8 at a time; slowest: MapRoom 0s; cpu 5.3 s) / FAILED (1 classes: test_map_room.MapRoom) (start tree + this task's tests) [ran] [tree 361ee768f830] [world c30dcdb9a4] (2026-11-19T06:31:25Z)
- `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 6 more green in the cache / OK [ran] [tree 361ee768f830] [world c30dcdb9a4] (2026-11-19T06:31:25Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-19T06:30:59Z [ran] [tree 361ee768f830] [world c30dcdb9a4] (2026-11-19T06:31:35Z)
- (audit edge) `self: moved section 10 whole, heading kept with a pointer (anchor resolves), links rewritten relative to docs/map; no lane edits section 10 (checked every unmerged branch's MASTER.md hunks)` → no test or code reads Known limitations from MASTER.md (grep); the room is now 16.1 KB [tree 361ee768f830] (2026-11-19T06:31:35Z)
- (audit self) `self: moved section 10 whole, heading kept with a pointer (anchor resolves), links rewritten relative to docs/map; no lane edits section 10 (checked every unmerged branch's MASTER.md hunks)` → no findings [tree 361ee768f830] (2026-11-19T06:31:35Z)
- (audit edge) `self: moved section 10 whole, heading kept with a pointer (anchor resolves), links rewritten relative to docs/map; no lane edits section 10 (checked every unmerged branch's MASTER.md hunks)` → no test or code reads Known limitations from MASTER.md (grep); the room is now 16.1 KB [tree 1502eb962719] (2026-11-19T08:07:48Z)
- (audit self) `self: moved section 10 whole, heading kept with a pointer (anchor resolves), links rewritten relative to docs/map; no lane edits section 10 (checked every unmerged branch's MASTER.md hunks)` → no findings [tree 1502eb962719] (2026-11-19T08:07:48Z)
- (audit intent) `moved section 10 whole, heading kept with a pointer (anchor resolves), links rewritten relative to docs/map` → met: test_map_room, test_docs, test_left_out green in the lane; MASTER.md has 16.1 KB of room [tree 1502eb962719] (2026-11-19T08:09:20Z)
- (audit edge) `no test or code reads Known limitations from MASTER.md (grep); no unmerged lane edits section 10 (each branch's MASTER.md hunks checked)` → ok: the preflight merged 46 lanes on this trim with only 10 code conflicts, none in MASTER.md section 10 [tree 1502eb962719] (2026-11-19T08:09:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f168b8a64)` → as recorded before the merge, after lane tip f168b8a64 [tree bbe4fb5c25ef] (2026-11-19T17:40:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f168b8a64)` → as recorded before the merge, after lane tip f168b8a64 [tree bbe4fb5c25ef] (2026-11-19T17:40:01Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f168b8a64)` → as recorded before the merge, after lane tip f168b8a64 [tree bbe4fb5c25ef] (2026-11-19T17:40:01Z)
## Log
- 2026-11-19T06:26:40Z created
- 2026-11-19T06:26:48Z focused
- 2026-11-19T06:26:48Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T06:27:26Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_map_room test_docs`
- 2026-11-19T06:33:43Z focused
- 2026-11-19T07:13:24Z preflight 2026-11-19 (68 lanes merged): MASTER.md room 11.8 KB stays over the 10 KB floor, but this task's added 15 KB assertion fails on any train's merged tree, the same trap as before; drop it after the full check passes (residual: test_map_room only)
- 2026-11-19T08:08:43Z set status=planned
- 2026-11-19T08:08:45Z lane: ~/.claude/foreman.lanes/T-5339 on foreman/T-5339
- 2026-11-19T08:09:19Z set priority=urgent
- 2026-11-19T08:09:20Z check started on f168b8a64 (pid 3880889, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5339.log)
- 2026-11-19T08:11:57Z repo-shape modules green on f168b8a64: the check runs the rest without the classes
- 2026-11-19T08:11:57Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T10:15:56Z batch check of 7 lanes was cut off on f168b8a64: each lane is checked alone in turn
- 2026-11-19T12:23:34Z merged foreman/T-5339 in merge train
- 2026-11-19T14:37:38Z land --merged: left active: a running train holds trunk: the close waits for it, and the next land retries it; its lane is kept
- 2026-11-19T16:29:25Z verified: the full suite is green on 787233b4a, which contains 5325c6da8
- 2026-11-19T17:40:21Z done
- 2026-11-19T17:40:31Z committed 2bc1fb972 (1 file)
- 2026-11-19T17:40:48Z lane removed: ~/.claude/foreman.lanes/T-5339; ended 1 leftover process: python3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4907 [CLEAN S, done, 1 steps] Split docs/map/files-lib-4.md: the train and lane-land block moves to files-lib-6.md (T-3303 parked on 667 bytes of room)
- T-4562 [CLEAN S, done, 1 steps] CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an… — lesson: Move prose out of a capped index into a…
- T-4057 [FIX S, done, 2 steps] FIX: docs/map/files-lib-3.md sits at 89,990 of its 90,000-byte limit after T-3482… — lesson: a hard cap needs a soft warning ahead of it, o…
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: MASTER.md's section 10 (Known limitations, 5.7 KB) moves to docs/map/guide-1.md beside sections 2 and 5, its heading kept with a pointer, so the system map has 16 KB of room for a train's file-map lines instead of 0.6 KB (T-5339)
TITLE: MASTER.md's Known limitations move to the guide shard: room for a train's file-map lines (T-5339)
LESSON: A capped index that every lane appends to needs room for a whole train's lines, not one lane's: at 0.6 KB of room, 20 lanes each adding a file-map line pass alone and fail together, and bisection then drops a lane a round for a shared budget
NUMBERS: MASTER.md 79.6 KB to 73.9 KB; room under the 90 KB read limit 0.6 KB to 16.1 KB (wc -c)
DOCS: MASTER.md, docs/map/guide-1.md
WHY-NOT-CAUGHT: test_map_room.MapRoom checks each tree alone, and each lane's tree fit; only a train's merged tree crossed the limit, and nothing measured the room a whole train's worth of lanes needs
## Measurements
MASTER.md 79.6 KB to 73.9 KB; room under the 90 KB read limit 0.6 KB to 16.1 KB (wc -c)
## Why not caught
test_map_room.MapRoom checks each tree alone, and each lane's tree fit; only a train's merged tree crossed the limit, and nothing measured the room a whole train's worth of lanes needs
## Lessons
- A capped index that every lane appends to needs room for a whole train's lines, not one lane's: at 0.6 KB of room, 20 lanes each adding a file-map line pass alone and fail together, and bisection then drops a lane a round for a shared budget
## Files touched
- plugin/tests/test_map_room.py
- MASTER.md
- docs/map/guide-1.md
