---
id: T-4661
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-14T16:13:53Z
updated: 2026-11-15T00:07:00Z
builder_model: haiku
base: 1dff8583dce24ca5b1f97e12ebfe110ce2c2dd48
base_tree: 08d91c93fffdfac14b8f5225564fe8696ef6f257
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-14T20:26:07Z
plan0_scope: []
builder_returned: 2026-11-14T20:31:02Z
lane_stop: merged 2026-11-14T23:33:30Z
verified: strong
unproven: [docs, meaning, perf-typed]
lane_verified: f2b4aef03213e3e414c49882a72729acc922c995
---
# T-4655 follow-up: sampo tidy clears bytecode only in lanes no brief names; the lanes of…
## Raw request
> T-4655 follow-up: sampo tidy clears bytecode only in lanes no brief names; the lanes of open tasks waiting for a merge (most of the 949 MB measured on 2026-11-14) keep theirs. A finished lane with no process in it loses nothing but a cache: list those too (their idle test: no process, no live lock, not mid-operation), and count what tidy cannot free (other projects' build output) apart from what it can in doctor's 'Sampo could free' line
## Interpretation
Reading 1 (chosen): T-4655 (landed today; read lanes.lane_bytecode and tidy's finder for it) clears *.pyc only in lanes no brief names. Measured 2026-11-14: most of 949 MB of bytecode sat in the lanes of open tasks waiting for a merge. A finished lane with no process in it loses only a cache: list those too, with the same idle test (no process in it, no live lock, not mid-operation) plus: its task's builder has returned (the brief's builder_returned field or the lane's state says finished). And doctor's 'Sampo could free' line counts what tidy can free apart from what it cannot (other projects' build output is named separately, never summed into Sampo's figure). Reading 2 (ruled out): stop lanes writing bytecode; T-4655 measured cold 4.3 s, warm 1.5 s, no-write 6.2 s for one module, so writing stays.
## Assumptions (confidence)
## Acceptance criteria
- [x] tidy lists and clears the bytecode of a finished, idle task lane, leaves a lane whose builder is out, and doctor names what Sampo can free apart from what it cannot — verify with `python3 plugin/tests/run.py test_lane_bytecode test_disk_pressure`
## Non-goals
No lane is removed; nothing outside __pycache__ folders is deleted; the main checkout's bytecode is untouched; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: lanes.lane_bytecode and its tests (test_lane_bytecode), the lane state readers that say a builder returned, doctor's reclaim line. Measure: failing tests first: a finished task lane with no process is listed and cleared, a lane whose builder is still out is not; doctor's line shows two figures. Likely outcome: about 30 lines; fails if: 'builder returned' is not readable from the lane (then use: no process and no file changed in the last 30 minutes, and say so). 2) clear every idle lane regardless of its task. Likely outcome: simplest; fails if: a builder between tool calls loses its warm cache (only a cache: acceptable, but slower runs). 3) do less: only the doctor line. fails if: the space stays taken. Choice 1 (85%).
## Risks and rollback
Risk: a returned builder resumed later starts cold once. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests; the wider finder; doctor's two figures; test_tidy green; map note updated
## Resume here
<!-- auto -->
- 2026-11-14T20:28:55Z steps 1/1 done
- git: worktree-agent-adcbb070f9bfaf093; 5 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/tests/test_disk_pressure.py, plugin/tests/test_lane_bytecode.py
- touched since last checkpoint: plugin/tests/test_disk_pressure.py, plugin/lib/sampo/doctor.py, docs/map/files-lib-4.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_bytecode.py
## Docs impact
docs/map/files-lib-4.md (T-4655 bytecode line).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_bytecode test_disk_pressure -k DoctorSplits -k builder_returned` → ✗ exit 1 · Ran 3 tests in 3.1s (2 jobs, 8 at a time; slowest: FinderLists 0s, DoctorSplitsWhatTidyCannotFree 0s; cpu 3.0 s) / FAILED (2 classes: test_lane_bytecode.FinderLists, test_disk_pressure.DoctorSplitsWhatTidyCannotFree) [ran] [tree 48055735e1ea] [world c30dcdb9a4] (2026-11-14T20:27:27Z)
- (step 1) `python3 plugin/tests/run.py test_lane_bytecode test_disk_pressure test_lane_cargo_target` → exit 0 · Ran 73 tests in 8.4s (15 jobs, 8 at a time; slowest: FinderLists 2s, FinishedLanes 2s, ApplySafety 2s; cpu 13.4 s) / OK [ran] [tree f33784651ea0] [world c30dcdb9a4] (2026-11-14T20:28:22Z)
- (step 1) `python3 plugin/tests/run.py test_lane_bytecode test_disk_pressure -k DoctorSplits -k builder_returned` → exit 0 · Ran 3 tests in 1.3s (2 jobs, 8 at a time; slowest: FinderLists 1s, DoctorSplitsWhatTidyCannotFree 0s; cpu 1.3 s) / OK [ran] [tree 7acfd83d6ddf] [world c30dcdb9a4] (2026-11-14T20:29:22Z)
- (step 1) `python3 plugin/tests/run.py test_lane_bytecode test_disk_pressure` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 8 at a time; slowest: ; cpu 2.6 s); 53 more green in the cache / OK [ran] [tree 7acfd83d6ddf] [world c30dcdb9a4] (2026-11-14T20:29:47Z)
- (audit self) `builder's report read against the brief; lanes._builder_returned and the doctor split named; tests for a returned builder, a relaunched one and the two doctor figures` → pass: test_lane_bytecode, test_disk_pressure, test_lane_cargo_target, test_tidy 115 tests green in the lane, two red first [tree 5854ad850707] (2026-11-14T20:35:04Z)
- (audit intent) `asked: finished idle task lanes are listed and cleared, a lane whose builder is out is left, doctor separates what tidy cannot free` → pass [tree 5854ad850707] (2026-11-14T20:35:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_bytecode test_disk_pressure` → exit 0 · Ran 6 tests in 7.8s (1 jobs, 8 at a time; slowest: ApplySafety 2s; cpu 4.5 s); 47 more green in the cache / OK [ran] [tree 6642411fe559] [world c30dcdb9a4] (2026-11-14T23:41:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5ec97a347)` → as recorded before the merge, after lane tip 5ec97a347 [tree 6642411fe559] (2026-11-14T23:41:27Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5ec97a347)` → as recorded before the merge, after lane tip 5ec97a347 [tree 6642411fe559] (2026-11-14T23:41:27Z)
## Log
- 2026-11-14T16:13:53Z created
- 2026-11-14T20:25:45Z planned: it has criteria and steps
- 2026-11-14T20:25:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4661.builder.md
- 2026-11-14T20:26:07Z focused
- 2026-11-14T20:26:07Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-14T20:31:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T23:33:30Z merged worktree-agent-adcbb070f9bfaf093 in merge train
- 2026-11-14T23:54:39Z done
- 2026-11-14T23:54:47Z committed d6b251ac8 (1 file)
- 2026-11-14T23:54:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adcbb070f9bfaf093
- 2026-11-15T00:07:00Z verified: the full suite is green on f2b4aef03, which contains f2b4aef03
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4655 [PERFORMANCE S, done, 1 steps] Lanes each keep their own Python bytecode: 949 MB of *.pyc across the worktrees in… — lesson: A cache removed by a sweep must be li…
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- T-4616 [FIX S, done, 1 steps] A stale git index.lock in a lane's git dir (no git process alive, older than a minute)… — lesson: A cleanup that deletes on age alone is un…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
## Close fields
CHANGELOG: Idle lanes of open tasks whose builder returned are tidied, and doctor names what tidy cannot free apart from its disk line (T-4661).
TITLE: tidy clears the bytecode of a task's lane whose builder returned; doctor names what tidy cannot free apart (T-4661)
LESSON: A disk line must name only what the cleaning command actually frees; anything it leaves gets its own line.
NUMBERS: none: the tests assert which files are removed, not how many bytes; no before/after size was measured.
DOCS: docs/map/files-lib-4.md (T-4655 bytecode line).
## Measurements
none: the tests assert which files are removed, not how many bytes; no before/after size was measured.
## Lessons
- A disk line must name only what the cleaning command actually frees; anything it leaves gets its own line.
## Plan gaps
- failed first: step 1 failing tests; the wider finder; doctor's two figures; test_tidy green; map note updated
## Files touched
- plugin/tests/test_lane_bytecode.py
- plugin/tests/test_disk_pressure.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/doctor.py
- docs/map/files-lib-4.md
