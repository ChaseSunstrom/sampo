---
id: T-4655
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T15:14:42Z
updated: 2026-11-14T19:43:04Z
builder_model: haiku
base: cf3688b60525bb00c4bed6f73ed894a3bdeaab18
base_tree: 1b85d8da7087d08b6ee23c1ca47361cc115fcc06
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-14T15:59:21Z
plan0_scope: []
builder_returned: 2026-11-14T16:12:43Z
lane_stop: merged 2026-11-14T19:37:38Z
lane_verified: 647f5b3c05decc741031796e6fc2d2ac5281c98b
verified: strong
unproven: [docs, meaning, perf-typed]
---
# Lanes each keep their own Python bytecode: 949 MB of *.pyc across the worktrees in…
## Raw request
> Lanes each keep their own Python bytecode: 949 MB of *.pyc across the worktrees in .claude/worktrees and as much again in ~/.claude/foreman.lanes on 2026-11-14, on a disk at 100%. Lanes (builders, trains, sampo lane new) should not write a copy per worktree: one shared cache prefix outside the lanes (PYTHONPYCACHEPREFIX) or none, and sampo tidy should count and clear the caches of idle lanes; measure the import-time cost before choosing
## Interpretation
Reading 1 (chosen): every lane worktree of a Python project grows its own __pycache__ folders as tests and hooks run in it. Measured 2026-11-14 on this project: 949 MB of *.pyc in the 41 lanes under .claude/worktrees and 984 MB (compressed archive size) in the lanes under the sibling lanes folder, on a disk that was at 100% and refused a merge train. Wanted: (a) sampo tidy and the doctor's disk line count the bytecode of lanes as something Sampo could free, and sampo tidy --apply removes the *.pyc files of lanes no process is working in (a lane with a live builder or a running test is left); (b) the test runner and builders stop writing a copy per lane where that costs nothing measurable: measured first (one module's cold and warm run time with and without bytecode writing in a lane), and only if the warm-run cost is small is a lane's test run started with a shared cache prefix outside the lanes (PYTHONPYCACHEPREFIX under Sampo's cache dir, keyed by the lane path so trees never read each other's bytecode) or with no bytecode at all. Reading 2 (ruled out): PYTHONDONTWRITEBYTECODE everywhere; the main checkout's hooks start hundreds of times an hour and need the cache. Reading 3 (ruled out): delete caches at every lane merge; the lanes that pile up are the ones that never merge.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo tidy lists the bytecode of idle lanes with its size and --apply removes only *.pyc files in their __pycache__ folders (a busy lane, a tracked .pyc and other files stay), the doctor's reclaim text names it, and the report holds the cold/warm timing that decides whether lanes write bytecode at all — verify with `python3 plugin/tests/run.py test_lane_bytecode`
## Non-goals
The main checkout's bytecode is untouched; no change to what tests run; no lane is removed; nothing outside __pycache__ folders is deleted.
## Approach (options → choice → why)
1) use what exists: tidy.py's finder list (stale_lane, exam_work, work_snapshots show the pattern: a finder returning rows with an APPLY action), lanes.py's reclaim sizing that doctor's disk line prints (near lanes.py line 3859), the live-lane check tidy and sampo lane rm already use, plugin/tests/run.py's environment for the jobs it starts, and the existing PYTHONDONTWRITEBYTECODE uses (lanes.py line 1431 and others) as the convention. Measure: tests in plugin/tests/test_lane_bytecode.py: a fixture project with two lanes holding *.pyc files: tidy lists the idle lane's bytecode with its size and --apply removes only *.pyc files inside __pycache__ folders of the idle lane (a tracked .pyc, a file of another name and the busy lane's cache stay); doctor's reclaim text names it; and the timing of one real module cold/warm with and without bytecode, in the report, deciding part (b) (if part (b) is not clearly free, leave it out and say so with the numbers). Likely outcome: tidy frees about 1 GB per 40 lanes; fails if: the live-lane check misses a running test and a cache is removed under it (harmless: Python rewrites it). 2) a shared pycache prefix for every lane at lane creation. Likely outcome: no growth at all; fails if: tools started outside Sampo's environment ignore it, and stale entries pile up in the shared place. 3) do less: only count it in doctor's line. Likely outcome: visible; fails if: nobody removes it. Choice 1 (80%).
## Risks and rollback
Risk: removing a cache a running process is reading; Python falls back to source. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_lane_bytecode.py; the tidy finder and its apply; the reclaim line; the timing; test_tidy and test_disk_pressure green; map note in the map file that describes tidy.py
## Resume here
<!-- auto -->
- 2026-11-14T16:02:08Z step 1/1: failing tests in plugin/tests/test_lane_bytecode.py; the tidy finder and its apply; the reclaim line; the timing; test_tidy and test_disk_pressure green; map note in the map file that describes tidy.py
- git: worktree-agent-ae1dc7c8a2e455ec6; 1 uncommitted: plugin/tests/test_lane_bytecode.py
- touched since last checkpoint: plugin/tests/test_lane_bytecode.py
## Docs impact
docs/map/files-lib-4.md (lane bytecode bullet under the T-4543 tidy entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_bytecode` → ✗ exit 1 · Ran 10 tests in 65.2s (3 jobs, 8 at a time; slowest: FinderLists 1s, Safety 1s, DoctorNamesIt 0s; cpu 2.6 s; waited 59 s of 65 s wall for a slot (91%), 66 s summed over jobs) / FAILED (3 classes: test_lane_bytecode.FinderLists, test_lane_bytecode.Safety, test_lane_bytecode.DoctorNamesIt) [ran] [tree 1a43e73891df] [world c30dcdb9a4] (2026-11-14T16:07:32Z)
- (step 1) `python3 plugin/tests/run.py test_lane_bytecode` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 10 more green in the cache / OK [ran] [tree 5c08d6089f9a] [world c30dcdb9a4] (2026-11-14T16:09:11Z)
- (step 1) `python3 plugin/tests/run.py test_tidy test_disk_pressure test_docs` → exit 0 · Ran 113 tests in 33.7s (38 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 28s, StalePlans.test_an_untracked_scope_file_newer_than_the_plan_flags_a_replan_until_a_log_line_says_it_was_reread 8s, DeferredTriage.test_edge_cases 5s; cpu 52.8 s); 90 more green in the cache / OK [ran] [tree 809b61d4cfad] [world c30dcdb9a4] (2026-11-14T16:11:17Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 123 tests in 15.3s (66 jobs, 8 at a time; slowest: Looking 7s, Ship 5s, State 4s; cpu 39.4 s); 407 more green in the cache / OK [ran] [tree 809b61d4cfad] [world c30dcdb9a4] (2026-11-14T16:12:19Z)
- (audit self) `lane diff read from the main checkout: lanes.lane_bytecode lists the *.pyc regular files directly inside __pycache__ folders of idle lanes (no process in it, no live lock, not mid-operation, no brief naming it), never following links, never the main checkout, tracked .pyc kept; tidy applies by removing exactly the listed files after rechecking busy and tracked; doctor's reclaim text names the size` → pass: proved red to green (test_lane_bytecode 10 OK; 3 classes red on the start tree) [tree 6e84c416fbd3] (2026-11-14T16:13:52Z)
- (audit intent) `asked: tidy counts and clears idle lanes' bytecode, doctor names it, and a measured decision on whether lanes write bytecode at all (cold 4.3 s, warm 1.5 s, no-write 6.2 s for one module: writing stays)` → pass with one limit: a lane any brief names is never listed, so the lanes of open tasks (most of the 949 MB measured) keep theirs; captured as a follow-up [tree 6e84c416fbd3] (2026-11-14T16:13:52Z)
- (audit edge) `one deadline bounds the scan and a partly walked lane is dropped; a lock taken between scan and apply costs only cache files; symlinks are neither followed nor removed; a removal that fails is not reported` → pass with the last point recorded [tree 6e84c416fbd3] (2026-11-14T16:13:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_bytecode` → exit 0 · Ran 1 tests in 8.2s (1 jobs, 8 at a time; slowest: DoctorNamesIt 0s; cpu 4.6 s); 9 more green in the cache / OK [ran] [tree 4e65a2b2561e] [world c30dcdb9a4] (2026-11-14T19:42:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4ee080d09)` → as recorded before the merge, after lane tip 4ee080d09 [tree 4e65a2b2561e] (2026-11-14T19:42:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4ee080d09)` → as recorded before the merge, after lane tip 4ee080d09 [tree 4e65a2b2561e] (2026-11-14T19:42:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4ee080d09)` → as recorded before the merge, after lane tip 4ee080d09 [tree 4e65a2b2561e] (2026-11-14T19:42:43Z)
## Log
- 2026-11-14T15:14:42Z created
- 2026-11-14T15:58:58Z planned: it has criteria and steps
- 2026-11-14T15:59:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4655.builder.md
- 2026-11-14T15:59:21Z focused
- 2026-11-14T15:59:21Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-14T16:12:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T19:37:38Z merged worktree-agent-ae1dc7c8a2e455ec6 in merge train
- 2026-11-14T19:42:43Z verified: the full suite is green on bae39d072, which contains 647f5b3c0
- 2026-11-14T19:42:57Z done
- 2026-11-14T19:43:01Z committed ed39e52a8 (1 file)
- 2026-11-14T19:43:04Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae1dc7c8a2e455ec6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4543 [FEATURE M, active, 2 steps] FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Idle lanes' bytecode is listed and removed by `sampo tidy --apply`, and doctor's disk line names it (T-4655).
TITLE: Idle lanes' bytecode is listed and removed by tidy, named by doctor (T-4655)
LESSON: A cache removed by a sweep must be listed by an idle test that is re-checked at apply, and removes only the files it listed.
NUMBERS: none: fixture-only; the 949 MB on the real lanes was not re-measured here. Timing for the decision: test module cold 4.3 s, warm 1.5 s, no-write 6.2 s (one sample each).
DOCS: docs/map/files-lib-4.md (lane bytecode bullet under the T-4543 tidy entry)
## Measurements
none: fixture-only; the 949 MB on the real lanes was not re-measured here. Timing for the decision: test module cold 4.3 s, warm 1.5 s, no-write 6.2 s (one sample each).
## Lessons
- A cache removed by a sweep must be listed by an idle test that is re-checked at apply, and removes only the files it listed.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_lane_bytecode.py; the tidy finder and its apply; the reclaim lin…
## Files touched
- plugin/tests/test_lane_bytecode.py
- .fm-scratch/README.txt
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/doctor.py
- docs/map/files-lib-4.md
