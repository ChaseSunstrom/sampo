---
id: T-5983
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:02:31Z
updated: 2026-11-22T21:11:12Z
asked: derived
builder_model: haiku
base: 14c1e1a75ebdaac454bf4d7a197fa292d6ed017f
base_tree: cd25e43483b88629d4e5263f67c2fd4bd4500167
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T21:02:48Z
plan0_scope: []
builder_returned: 2026-11-22T21:04:47Z
pilot_for: 2026-11-22T21:04:47Z
review_tree: ad84b0c27744
reviewed_tip: 47d42c96f63f563662b27aeefb0a657b9d92720f
ptier: trivial
ptier_why: docs only
accepted_at: 1795381544.4
pilot_done_for: 2026-11-22T21:04:47Z
lane_stop: merged 2026-11-22T21:08:01Z
verified: strong
unproven: [docs]
---
# Trunk red: test_map_room: MASTER.md index lines over 160 characters
## Raw request
> Trunk red: test_map_room: MASTER.md index lines over 160 characters
## Interpretation
After the 15:01 land, test_map_room.MapRoom.test_every_index_line_in_the_file_map_is_160_characters_or_fewer fails on trunk (run.py excuses it as known red, so trains don't stop on it, and T-5361's close refused). Reading 1 (chosen): shorten each MASTER.md index line over 160 characters, keeping its meaning and links. Reading 2: raise the limit; ruled out, the budget keeps the map cheap to read.
## Assumptions (confidence)
## Acceptance criteria
- [x] every MASTER.md index line is 160 characters or fewer and test_map_room passes — verify with `python3 plugin/tests/run.py test_map_room`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: rewrite the long lines tersely by hand. fails if: a lane in flight rewrites them again (the MASTER.md union merge keeps both). 2) Move detail to the linked doc. fails if: none; used where a line can't shrink. 3) Do less: none, trunk must be green. Choice 1 (95%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] shorten the long lines
## Resume here
## Docs impact
none: MASTER.md is the index itself; the shards already hold the dropped detail.
## Verification evidence
- `python3 plugin/tests/run.py test_map_room` → ✗ exit 1 · Ran 7 tests in 7.9s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 7.2 s) / FAILED (1 classes: test_map_room.MapRoom) (start tree + this task's tests) [ran] [tree ad84b0c27744] [world c30dcdb9a4] (2026-11-22T21:03:52Z)
- `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 7 tests in 5.3s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 4.8 s) / OK [ran] [tree ad84b0c27744] [world c30dcdb9a4] (2026-11-22T21:03:52Z)
- (step 1) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 7 more green in the cache / OK [ran] [tree ad84b0c27744] [world c30dcdb9a4] (2026-11-22T21:03:57Z)
- (audit intent) `read the 5-line MASTER.md diff` → clean: five index lines cut to 152-158 chars keeping name, task id and shard link; prove red→green [tree ad84b0c27744] (2026-11-22T21:05:13Z)
- (audit edge) `checked the dropped detail stays in the shards (files-lib-4.md:35, files-lib-8.md:39)` → held [tree ad84b0c27744] (2026-11-22T21:05:13Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree ad84b0c27744] (2026-11-22T21:05:42Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T21:03:57Z [ran] [tree ad84b0c27744] [world c30dcdb9a4] (2026-11-22T21:10:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 47d42c96f)` → as recorded before the merge, after lane tip 47d42c96f [tree ad84b0c27744] (2026-11-22T21:10:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 47d42c96f)` → as recorded before the merge, after lane tip 47d42c96f [tree ad84b0c27744] (2026-11-22T21:10:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 47d42c96f)` → as recorded before the merge, after lane tip 47d42c96f [tree ad84b0c27744] (2026-11-22T21:10:53Z)
## Log
- 2026-11-22T21:02:31Z created
- 2026-11-22T21:02:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5983.builder.md
- 2026-11-22T21:02:48Z focused
- 2026-11-22T21:02:48Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T21:04:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T21:05:44Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:08:01Z merged worktree-agent-a7410c674d7f57ddb in merge train
- 2026-11-22T21:10:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:11:00Z done
- 2026-11-22T21:11:00Z land: close commit pending
- 2026-11-22T21:11:10Z committed 0b6ece75e (1 file)
- 2026-11-22T21:11:11Z land: close committed
- 2026-11-22T21:11:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7410c674d7f57ddb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5339 [FIX S, done, 2 steps] MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom red …
- T-5346 [CLEAN S, done, 1 steps] CLEAN: docs/map/files-lib-2.md is at 86.4 KB of its 90 KB read limit; train 6b and 6c's… — lesson: Split a near-full map shard on the ent…
- T-5982 [FIX S, active, 1 steps] A lane's own criterion and new tests are never excused as known red at its train gate or close
- decision 2026-11-01: [revisited: optional work dropped] [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out …
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: MASTER.md's file-map index lines are back under 160 characters, so test_map_room is green on trunk again (T-5983).
TITLE: Shorten the five over-long MASTER.md index lines (T-5983)
LESSON: A file-map index line keeps its name, task id and shard link; the detail it drops lives in the shard, so the length test is a cut-to-first-words check.
NUMBERS: index lines over 160 characters in MASTER.md section 3: 5 -> 0 (awk length check over the section)
DOCS: none: MASTER.md is the index itself; the shards already hold the dropped detail.
LENSES: cost: one test module, about 5 s, one run per check; error: a failing length test stays red, fails closed; races: none, the test reads the file once; test: test_every_index_line_in_the_file_map_is_160_characters_or_fewer fails without the change (lines 117, 285, 286, 289, 325); input: MASTER.md text only, no paths or commands from it.
## Measurements
index lines over 160 characters in MASTER.md section 3: 5 -> 0 (awk length check over the section)
## Lessons
- A file-map index line keeps its name, task id and shard link; the detail it drops lives in the shard, so the length test is a cut-to-first-words check.
## Files touched
- MASTER.md
