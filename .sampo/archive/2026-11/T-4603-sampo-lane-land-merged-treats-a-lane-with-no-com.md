---
id: T-4603
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T03:26:57Z
updated: 2026-11-14T06:27:38Z
builder_model: haiku
base: 402005ce194368678ebc7a1c0f2d49d5cf6aa52f
base_tree: 6ea1350f59cb3fac8a1fe91c0df3e3a859d36071
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-14T04:11:30Z
plan0_scope: []
builder_returned: 2026-11-14T04:19:23Z
lane_stop: merged 2026-11-14T06:23:13Z
verified: strong
unproven: [docs]
lane_verified: 0ccab6699e7a11eaecce8b0f774c33bceca686c2
---
# Sampo lane land --merged treats a lane with no commit of its own (tip is an ancestor of…
## Raw request
> FIX: sampo lane land --merged treats a lane with no commit of its own (tip is an ancestor of the trunk because nothing was built) as landed work and reports 'no close fields on its brief (its builder's report had no CHANGELOG line)' (2026-11-13: T-4139, T-4147, T-4152, lanes made 2026-11-10/11 and never built); it should say the lane is empty and the task unbuilt, and offer to drop the lane and return the task to the queue
## Interpretation
Reading 1 (chosen): sampo lane land --merged (train.land_merged, _merged_lanes) counts a lane as landed when its tip is an ancestor of the trunk. A lane in which nothing was ever built (no commit of its own; its tip is an old trunk commit) passes that test, so the sweep reports 'no close fields on its brief (its builder's report had no CHANGELOG line)' for a task that was never built (2026-11-13: T-4139, T-4147, T-4152). Wanted: the sweep tells an empty lane from landed work (no commit on the lane's branch that is not from the trunk's own first-parent history, and no merge commit of that task on the trunk), says 'T-X: its lane is empty, the task was never built', leaves the task open and queued, and with --drop-empty removes the empty lane (clean worktrees only). Reading 2 (ruled out): close such tasks; nothing was built. Reading 3 (ruled out): message only; the empty lanes keep counting against the lane backlog.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane land --merged names a never-built lane as empty and leaves its task open, still handles a landed lane as before, and --drop-empty removes only clean empty lanes — verify with `python3 plugin/tests/run.py test_land_empty_lane`
## Non-goals
No task closed without landed work; no dirty lane removed; nothing done without the flag beyond the message.
## Approach (options → choice → why)
1) use what exists: train._merged_lanes, land_merged, lanes' own remove verb and its dirty-worktree refusal; decide 'empty' from git (the trunk holds a 'Merge T-X' commit or a commit whose subject names T-X: landed; else empty). Measure: fixture with one landed lane and one never-built lane: before both 'no close fields', after one closed or left for fields and one named empty. Likely outcome: the three real lanes are named and can be dropped; fails if: a task landed under another id's merge (then the lane's own non-trunk commits decide; test that shape). 2) decide by the task's status only. Likely outcome: simple; fails if: status is active for both. 3) do less: message only. Likely outcome: the misreport ends; fails if: empty lanes keep counting against the lane backlog. Choice 1 (85%).
## Risks and rollback
Risk: a landed lane read as empty and dropped; --drop-empty refuses when any commit reachable from the lane is not on the trunk, and the task stays open either way. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read train._merged_lanes and land_merged and the lane remove verb; failing tests in plugin/tests/test_land_empty_lane.py; the empty-lane rule and message; --drop-empty; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/files-lib-4.md (empty-lane rule, --drop-empty), the `sampo lane --help` text in cli.py
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_empty_lane` → ✗ exit 1 · Ran 9 tests in 13.0s (1 jobs, 8 at a time; slowest: EmptyLane 7s; cpu 7.0 s) / FAILED (1 classes: test_land_empty_lane.EmptyLane) [ran] [tree f0ff3a2e5f15] [world c30dcdb9a4] (2026-11-14T04:13:05Z)
- (ac 1) `python3 plugin/tests/run.py test_land_empty_lane` → exit 0 · Ran 9 tests in 14.3s (9 jobs, 8 at a time; slowest: EmptyLane.test_drop_empty_removes_a_clean_empty_lane_and_returns_its_task_to_the_queue 3s, EmptyLane.test_a_never_built_lane_is_named_empty_and_its_task_stays_open_beside_a_landed_lane 3s, EmptyLane.test_a_lane_landed_under_another_tasks_merge_is_not_empty_and_never_dropped 1s; cpu 10.1 s) / OK [ran] [tree 630c9e5f2d92] [world c30dcdb9a4] (2026-11-14T04:14:01Z)
- (step 1) `python3 plugin/tests/run.py test_land_empty_lane` → exit 0 · Ran 9 tests in 14.3s (9 jobs, 8 at a time; slowest: EmptyLane.test_drop_empty_removes_a_clean_empty_lane_and_returns_its_task_to_the_queue 3s, EmptyLane.test_a_never_built_lane_is_named_empty_and_its_task_stays_open_beside_a_landed_lane 3s, EmptyLane.test_a_lane_landed_under_another_tasks_merge_is_not_empty_and_never_dropped 1s; cpu 10.1 s) / OK [ran] [tree 630c9e5f2d92] [world c30dcdb9a4] (2026-11-14T04:14:01Z)
- (step 1) `python3 plugin/tests/run.py test_land_empty_lane` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 8 at a time; slowest: ; cpu 2.6 s); 9 more green in the cache / OK [ran] [tree c721311db9d4] [world c30dcdb9a4] (2026-11-14T04:14:14Z)
- `python3 plugin/tests/run.py test_land_empty_lane` → ✗ exit 1 · Ran 9 tests in 26.0s (9 jobs, 8 at a time; slowest: EmptyLane.test_a_never_built_lane_is_named_empty_and_its_task_stays_open_beside_a_landed_lane 3s, … sk_to_the_queue, test_land_empty_lane.EmptyLane.test_a_never_built_lane_is_named_empty_and_its_task_stays_open_beside_a_landed_lane, test_land_empty_lane.EmptyLane.test_a_lane_fast_forwarded_in_is_landed_not_empty_by_its_commit_naming_the_task, test_land_empty_lane.EmptyLane.test_a_lane_landed_under_another_tasks_merge_is_not_empty_and_never_dropped, test_land_empty_lane.EmptyLane.test_the_sweep_reads_json_and_the_flag_is_in_the_help, +4 more) (start tree + this task's tests) [ran] [tree c721311db9d4] [world c30dcdb9a4] (2026-11-14T04:20:00Z)
- `python3 plugin/tests/run.py test_land_empty_lane` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 8 at a time; slowest: ; cpu 2.7 s); 9 more green in the cache / OK [ran] [tree c721311db9d4] [world c30dcdb9a4] (2026-11-14T04:20:00Z)
- (audit intent) `review of the lane's rule, tests and report (empty = tip on the trunk's first-parent line and no trunk commit names the task; --drop-empty via lanes.remove, clean lanes only, task back to planned; fixtures: landed, never built, landed under another id, fast-forwarded, dirty, longer id, second run)` → held: 9 tests green, red first; a fast-forwarded lane with unnamed subjects reads as empty but loses no work [tree c4b3b89e37a6] (2026-11-14T04:20:43Z)
- (audit edge) `review of the lane's rule, tests and report (empty = tip on the trunk's first-parent line and no trunk commit names the task; --drop-empty via lanes.remove, clean lanes only, task back to planned; fixtures: landed, never built, landed under another id, fast-forwarded, dirty, longer id, second run)` → held: 9 tests green, red first; a fast-forwarded lane with unnamed subjects reads as empty but loses no work [tree c4b3b89e37a6] (2026-11-14T04:20:44Z)
- (audit adversary) `review of the lane's rule, tests and report (empty = tip on the trunk's first-parent line and no trunk commit names the task; --drop-empty via lanes.remove, clean lanes only, task back to planned; fixtures: landed, never built, landed under another id, fast-forwarded, dirty, longer id, second run)` → held: 9 tests green, red first; a fast-forwarded lane with unnamed subjects reads as empty but loses no work [tree c4b3b89e37a6] (2026-11-14T04:20:44Z)
- (ac 1) `python3 plugin/tests/run.py test_land_empty_lane` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 8 at a time; slowest: ; cpu 2.9 s); 9 more green in the cache / OK [ran] [tree 27b07437d7d7] [world c30dcdb9a4] (2026-11-14T06:24:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c80fe81b3)` → as recorded before the merge, after lane tip c80fe81b3 [tree 27b07437d7d7] (2026-11-14T06:24:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c80fe81b3)` → as recorded before the merge, after lane tip c80fe81b3 [tree 27b07437d7d7] (2026-11-14T06:24:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c80fe81b3)` → as recorded before the merge, after lane tip c80fe81b3 [tree 27b07437d7d7] (2026-11-14T06:24:18Z)
## Log
- 2026-11-14T03:26:57Z created
- 2026-11-14T03:38:40Z planned: it has criteria and steps
- 2026-11-14T04:11:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4603.builder.md
- 2026-11-14T04:11:30Z focused
- 2026-11-14T04:11:30Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-14T04:19:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T06:23:13Z merged worktree-agent-a45760824a53fe343 in merge train
- 2026-11-14T06:24:50Z done
- 2026-11-14T06:25:00Z committed 85d8dbf12 (1 file)
- 2026-11-14T06:25:04Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a45760824a53fe343
- 2026-11-14T06:27:38Z verified: the full suite is green on 0ccab6699, which contains 0ccab6699
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- research T-4222-review: Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection pa…
- T-4599 [FIX M, done, 1 steps] FIX: a builder started with the Agent tool by hand leaves no Close fields on its brief:… — lesson: A parser that accepts only the exact sha…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
## Close fields
CHANGELOG: sampo lane land --merged names a lane in which nothing was built as empty (its task never built, left open) instead of reporting missing close fields, and --drop-empty removes the clean empty lanes and returns their tasks to the queue (T-4603)
TITLE: lane land --merged names a never-built lane empty; --drop-empty removes the clean ones (T-4603)
LESSON: A test that asks only whether a commit is an ancestor of the trunk cannot tell landed work from nothing built; it also needs to ask whether the commit sits on the trunk's own first-parent line or a side line.
NUMBERS: none: a behaviour fix with no metric; the three real lanes (T-4139, T-4147, T-4152) are now named empty and droppable
DOCS: docs/map/files-lib-4.md (empty-lane rule, --drop-empty), the `sampo lane --help` text in cli.py
WHY-NOT-CAUGHT: T-4596's tests built only landed lanes (each with its own commit), so no fixture held a lane with nothing built, and an ancestor test accepts both.
## Measurements
none: a behaviour fix with no metric; the three real lanes (T-4139, T-4147, T-4152) are now named empty and droppable
## Why not caught
T-4596's tests built only landed lanes (each with its own commit), so no fixture held a lane with nothing built, and an ancestor test accepts both.
## Lessons
- A test that asks only whether a commit is an ancestor of the trunk cannot tell landed work from nothing built; it also needs to ask whether the commit sits on the trunk's own first-parent line or a side line.
## Files touched
- plugin/tests/test_land_empty_lane.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
