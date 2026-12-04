---
id: T-4582
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T18:50:35Z
updated: 2026-11-14T04:44:21Z
group: test slot waits and deadlines
builder_model: haiku
base: 8b2baad0752ce84cce92dc432dc2ca5da1acd883
base_tree: d8da91d85ab7cecb69c748d7e30bac3ab8ecec2d
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-14T02:15:11Z
plan0_scope: []
builder_returned: 2026-11-14T02:38:35Z
lane_stop: merged 2026-11-14T03:29:40Z
verified: strong
unproven: [docs]
lane_verified: 3081d3516d82b9d66e54dd1267f9d384382fd55d
---
# FIX: the test runner's summary prints the slot wait summed over its worker threads as…
## Raw request
> FIX: the test runner's summary prints the slot wait summed over its worker threads as 'waited N s for a slot' with no wall figure, which read as hours and misled three diagnoses on 2026-11-13: print the wall-clock wait (and the share of the run) first
## Interpretation
Reading 1 (chosen): plugin/tests/run.py ends with 'Ran N tests in S s (J jobs, 8 at a time; ...; waited W s for a slot)'. W is the wait summed over worker threads, so a run of 866 s prints 'waited 4382 s', which reads as hours of waiting; three diagnoses on 2026-11-13 were misled and builders keep reporting it as wall time. Wanted: the summary states the wall-clock time the run spent with at least one job waiting for a CPU slot and its share of the run first ('waited 310 s of 866 s wall for a slot (36%)'), and the summed figure, if kept, is named as summed over jobs. Reading 2 (ruled out): drop the wait figure; it is the only sign of slot starvation. Reading 3 (ruled out): rename only; the wall figure is what a reader needs.
## Assumptions (confidence)
## Acceptance criteria
- [x] the runner's summary prints the wall-clock time spent waiting for a slot and its share of the run before any figure summed over jobs, and the summed figure is labelled as summed — verify with `python3 plugin/tests/run.py test_run_wait_wall`
## Non-goals
No change to how slots are granted; no new dependency.
## Approach (options → choice → why)
1) use what exists: run.py's slot accounting and its summary line; record wait intervals (start, end) per job and print the length of their union as the wall wait, with its share, before the summed figure labelled 'summed over jobs'. Measure: a test with a fake clock or two jobs that wait on one slot at the same time: summed 2x, wall 1x. Likely outcome: readers and builders quote the wall figure; fails if: other code parses the old text (grep the repo for 'for a slot' first and keep those readers working). 2) print only the longest single wait. Likely outcome: simple; fails if: many short waits hide. 3) do less: relabel. Likely outcome: honest but still no wall figure. Choice 1 (80%).
## Risks and rollback
Risk: a parser of the old line breaks; found by grep and by its tests. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] grep readers of the summary line; failing tests in plugin/tests/test_run_wait_wall.py; the union of wait intervals in run.py; readers kept working
## Resume here
## Docs impact
docs/map/ops-1.md (the run-record line now names waited_wall_s and the new summary wording)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_wait_wall` → ✗ exit 1 · Ran 8 tests in 8.3s (1 jobs, 8 at a time; slowest: WaitWall 1s; cpu 3.6 s) / FAILED (1 classes: test_run_wait_wall.WaitWall) [ran] [tree 2c15df0255f6] [world c30dcdb9a4] (2026-11-14T02:16:02Z)
- (ac 1) `python3 plugin/tests/run.py test_run_wait_wall` → exit 0 · Ran 8 tests in 8.7s (1 jobs, 8 at a time; slowest: WaitWall 1s; cpu 3.9 s) / OK [ran] [tree 21e3482036e5] [world c30dcdb9a4] (2026-11-14T02:16:35Z)
- (step 1) `python3 plugin/tests/run.py test_run_wait_wall` → exit 0 · Ran 8 tests in 8.7s (1 jobs, 8 at a time; slowest: WaitWall 1s; cpu 3.9 s) / OK [ran] [tree 21e3482036e5] [world c30dcdb9a4] (2026-11-14T02:16:35Z)
- (step 1) `python3 plugin/tests/run.py test_run_wait_wall` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 8 more green in the cache / OK [ran] [tree 21e3482036e5] [world c30dcdb9a4] (2026-11-14T02:16:41Z)
- `python3 plugin/tests/run.py test_run_wait_wall` → ✗ exit 1 · Ran 8 tests in 4.3s (1 jobs, 8 at a time; slowest: WaitWall 0s; cpu 3.6 s) / FAILED (1 classes: test_run_wait_wall.WaitWall) (start tree + this task's tests) [ran] [tree 4797ff7d407b] [world c30dcdb9a4] (2026-11-14T03:01:00Z)
- `python3 plugin/tests/run.py test_run_wait_wall` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 8 more green in the cache / OK [ran] [tree 4797ff7d407b] [world c30dcdb9a4] (2026-11-14T03:01:00Z)
- (audit intent) `read the builder's report; the final run's own summary line shows the new form (1273 s of 1296 s wall, 9349 s summed)` → pass: wall wait and share first, the sum labelled [tree d8da91d85ab7] (2026-11-14T03:01:12Z)
- (audit edge) `walked: overlapping waits, zero wall, under 5 s, share over 100% from clock skew, readers of the old text` → pass: union counted once, silent under 5 s, capped at 100%, the two reading tests updated [tree d8da91d85ab7] (2026-11-14T03:01:12Z)
- (audit adversary) `merged the trunk; test_run_wait_wall test_slots test_slot_priority` → pass: OK [tree d8da91d85ab7] (2026-11-14T03:01:12Z)
- (ac 1) `python3 plugin/tests/run.py test_run_wait_wall` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 8 more green in the cache / OK [ran] [tree 9413be2a84b8] [world c30dcdb9a4] (2026-11-14T03:31:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc83b7c9a)` → as recorded before the merge, after lane tip dc83b7c9a [tree 9413be2a84b8] (2026-11-14T03:31:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc83b7c9a)` → as recorded before the merge, after lane tip dc83b7c9a [tree 9413be2a84b8] (2026-11-14T03:31:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc83b7c9a)` → as recorded before the merge, after lane tip dc83b7c9a [tree 9413be2a84b8] (2026-11-14T03:31:03Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc83b7c9a)` → as recorded before the merge, after lane tip dc83b7c9a [tree 9413be2a84b8] (2026-11-14T03:31:03Z)
## Log
- 2026-11-13T18:50:35Z created
- 2026-11-14T02:14:37Z planned: it has criteria and steps
- 2026-11-14T02:14:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4582.builder.md
- 2026-11-14T02:15:11Z focused
- 2026-11-14T02:15:11Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-14T02:38:35Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T03:29:40Z merged worktree-agent-a0dcc503270dd8435 in merge train
- 2026-11-14T03:31:23Z done
- 2026-11-14T03:31:29Z committed c65a7255d (1 file)
- 2026-11-14T03:31:32Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0dcc503270dd8435
- 2026-11-14T04:44:21Z verified: the full suite is green on 3081d3516, which contains 3081d3516
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4588 [PERFORMANCE M, active, 2 steps] PERF: a Smith run spent 54 of its 90 minutes planning (cascade12l…
- T-3243 [FIX M, done, 2 steps] Builder lanes starved for hours: the lane gate (1-min load over 1.5 per CPU) stayed shut… — lesson: a gate on shared load must reserve a mi…
- T-4536 [PERFORMANCE M, done, 1 steps] PERF: python3 plugin/tests/run.py waits for a shared CPU slot even for one small module:… — lesson: A bounded helper that falls bac…
- decision 2026-11-02: [costly] Genesis build stage: a deferred Mission task is carried, named, not a blocker
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: The test runner's summary now leads with the wall-clock time a run spent waiting for a CPU slot and its share of the run ("waited 310 s of 866 s wall for a slot (36%)"), labels the thread-summed figure "summed over jobs", and records `waited_wall_s` in the run record (T-4582)
TITLE: run.py summary prints the wall-clock slot wait first, the sum labelled (T-4582)
LESSON: A figure summed over worker threads must never be printed as a bare duration; print the wall-clock union first and name the sum, or readers will take it for elapsed time.
NUMBERS: slot wait shown in the summary: "waited 9349 s for a slot" (a sum, in a 1296 s run) → "waited 1273 s of 1296 s wall for a slot (98%), 9349 s summed over jobs" (the final run's own summary line)
DOCS: docs/map/ops-1.md (the run-record line now names waited_wall_s and the new summary wording)
WHY-NOT-CAUGHT: none: the summed figure was added with no test that a reader could take it for wall time; only a test asserting the wall figure's presence would have caught it, and the wall figure did not exist
## Measurements
slot wait shown in the summary: "waited 9349 s for a slot" (a sum, in a 1296 s run) → "waited 1273 s of 1296 s wall for a slot (98%), 9349 s summed over jobs" (the final run's own summary line)
## Why not caught
none: the summed figure was added with no test that a reader could take it for wall time; only a test asserting the wall figure's presence would have caught it, and the wall figure did not exist
## Lessons
- A figure summed over worker threads must never be printed as a bare duration; print the wall-clock union first and name the sum, or readers will take it for elapsed time.
## Files touched
- plugin/tests/test_run_wait_wall.py
- plugin/tests/run.py
- plugin/tests/test_slots.py
- plugin/tests/test_slot_priority.py
- docs/map/ops-1.md
