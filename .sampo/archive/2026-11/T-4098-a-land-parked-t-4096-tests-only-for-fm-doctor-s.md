---
id: T-4098
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/tests/test_doctor.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T19:03:24Z
updated: 2026-11-09T22:29:03Z
base: 67bde794d3c1beb8a5b9821492395e8a72026427
base_tree: 09b6b1a2befc732001d3f90bb1693bb6f5f61b0f
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-09T21:37:58Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/lib/sampo/lanes.py, plugin/tests/test_doctor.py, CHANGELOG.md]
lane_stop: merged 2026-11-09T22:23:33Z
verified: strong
lane_verified: 17324bf5725c04b18edf6f0c0e30a6311e79913a
---
# A land parked T-4096 (tests only) for fm doctor's 'hook latency SessionStart p95 178ms >…
## Raw request
> a land parked T-4096 (tests only) for fm doctor's 'hook latency SessionStart p95 178ms > 150ms' at load 30: a timing gate under load blamed a lane whose diff can't touch hooks; retry a latency-only red once at lower load, or exempt lanes whose files no hook imports, before parking
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] fm doctor measures an over-budget hook bench again with twice the runs and fails only if it is still over, so a burst beside a merge train's suite no longer parks a lane — verify with `python3 plugin/tests/run.py test_doctor -k measured_again`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: an over-budget bench that is fine on the second measure passes; one still over fails
2. [x] doctor: re-bench on an over-budget p95; stop_mark's docstring says what clears a park
## Resume here
## Docs impact
none: doctor's own row
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_doctor -k measured_again` → red as expected (exit 1) · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Timing 0s; cpu 0.5 s) / FAILED (1 classes: test_doctor.Timing) [ran] [tree 185fdeaef306] [world 3c28630d6b] (2026-11-09T21:38:11Z)
- (step 2) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 24 tests in 6.9s (16 jobs, 16 at a time; slowest: LockProbe 3s, Timing 2s, NoClaude 1s; cpu 11.8 s); 154 more green in the cache / OK [ran] [tree 31e2802402f7] [world 3c28630d6b] (2026-11-09T21:39:04Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor -k measured_again` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Timing 0s; cpu 0.5 s) / OK [ran] [tree 31e2802402f7] [world 3c28630d6b] (2026-11-09T21:39:05Z)
- `python3 plugin/tests/run.py test_doctor -k measured_again` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Timing 0s; cpu 2.1 s) / FAILED (1 classes: test_doctor.Timing) (start tree + this task's tests) [ran] [tree 31e2802402f7] [world 3c28630d6b] (2026-11-09T21:39:09Z)
- `python3 plugin/tests/run.py test_doctor -k measured_again` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Timing 0s; cpu 0.5 s) / OK [ran] [tree 31e2802402f7] [world 3c28630d6b] (2026-11-09T21:39:09Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor -k measured_again` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T21:39:09Z [ran] [tree 31e2802402f7] [world 3c28630d6b] (2026-11-09T21:39:12Z)
- (audit intent) `self: read the diff: run_all benches as before; when unloaded and any fixture is over budget it benches again with bench_runs * 2 (10) and judges that bench and its injection sizes; load is still re-read after, so a burst during either keeps the WARN path; stop_mark's docstring now says task unblock clears a park only on a blocked task and a new lane commit lifts one on a done lane (T-3994); test_doctor green` → the false park is fixed at its cause (one noisy bench decided a merge); the brief's second part, no verb lifting a park on a done lane, is answered by documenting the T-3994 path (a new lane commit) rather than a new verb, since a park on a done lane should need a changed lane or a passing re-run [tree 31e2802402f7] (2026-11-09T21:39:12Z)
- (audit edge) `self: read the diff: run_all benches as before; when unloaded and any fixture is over budget it benches again with bench_runs * 2 (10) and judges that bench and its injection sizes; load is still re-read after, so a burst during either keeps the WARN path; stop_mark's docstring now says task unblock clears a park only on a blocked task and a new lane commit lifts one on a done lane (T-3994); test_doctor green` → a real regression is over on both benches and still fails; a loaded machine skips the re-bench (WARN as before); the re-bench costs one more bench only when a fixture is over; the ratchet reads the second bench [tree 31e2802402f7] (2026-11-09T21:39:12Z)
- (audit operator) `self: read the diff: run_all benches as before; when unloaded and any fixture is over budget it benches again with bench_runs * 2 (10) and judges that bench and its injection sizes; load is still re-read after, so a burst during either keeps the WARN path; stop_mark's docstring now says task unblock clears a park only on a blocked task and a new lane commit lifts one on a done lane (T-3994); test_doctor green` → fm doctor's line is unchanged; only a pass that the first bench would have failed takes about 2x longer [tree 31e2802402f7] (2026-11-09T21:39:12Z)
- (audit self) `self: read the diff: run_all benches as before; when unloaded and any fixture is over budget it benches again with bench_runs * 2 (10) and judges that bench and its injection sizes; load is still re-read after, so a burst during either keeps the WARN path; stop_mark's docstring now says task unblock clears a park only on a blocked task and a new lane commit lifts one on a done lane (T-3994); test_doctor green` → no findings [tree 31e2802402f7] (2026-11-09T21:39:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 92f402397)` → as recorded before the merge, after lane tip 92f402397 [tree 31e2802402f7] (2026-11-09T22:23:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 92f402397)` → as recorded before the merge, after lane tip 92f402397 [tree 31e2802402f7] (2026-11-09T22:23:35Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 92f402397)` → as recorded before the merge, after lane tip 92f402397 [tree 31e2802402f7] (2026-11-09T22:23:35Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 92f402397)` → as recorded before the merge, after lane tip 92f402397 [tree 31e2802402f7] (2026-11-09T22:23:35Z)
## Log
- 2026-11-09T19:03:24Z created
- 2026-11-09T21:23:21Z also: no verb clears a park on a done lane (task unblock refuses a done task, though stop_mark's docstring says it clears it); an empty lane commit was the only way to retry T-4096
- 2026-11-09T21:37:48Z set scope=['plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_doctor.py', 'CHANGELOG.md']
- 2026-11-09T21:37:54Z planned: it has criteria and steps
- 2026-11-09T21:37:55Z lane: ~/.claude/foreman.lanes/T-4098 on foreman/T-4098
- 2026-11-09T21:37:58Z focused
- 2026-11-09T21:37:58Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-09T22:23:33Z merged foreman/T-4098 in merge train
- 2026-11-09T22:23:43Z done
- 2026-11-09T22:23:47Z committed ddbc1ddec (1 file)
- 2026-11-09T22:23:49Z lane removed: ~/.claude/foreman.lanes/T-4098
- 2026-11-09T22:29:03Z verified: the full suite is green on 17324bf57
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3814 [FIX S, done, 1 steps] fm doctor times hooks only on a calm machine (load under 0.5 per CPU, the SLO row's bar), so a merge train's doctor gate stops failing on S…
- T-4031 [FIX S, dropped, 2 steps] FIX: test_fast_equiv.Reads.test_read_cases fails under parallel load and passes alone:…
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
- similar finished tasks took 1–2 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_doctor.py, plugin/tests/test_lane_overlap.py, plugin/tests/test_lane_twins.py, plugin/tests/test_lanes.py, plugin/tests/test_macros.py, pl…
## Close fields
CHANGELOG: fm doctor measures an over-budget hook bench again with twice the runs and fails only if it is still over, so a burst beside a merge train's own suite no longer parks a lane that never touched a hook (T-4098)
TITLE: a hook-latency fail is measured twice before it parks a lane (T-4098)
LESSON: a p95 of five runs is close to their max: one burst decides it; a perf gate that blocks merges must confirm a fail before it blames, and a ponytail ceiling ('more runs if the band trips') is the fix to reach for
NUMBERS: SessionStart p95 190 ms in the train vs 70 ms benched in the lane and on main; 75 merges held from main
DOCS: none: doctor's own row
## Measurements
SessionStart p95 190 ms in the train vs 70 ms benched in the lane and on main; 75 merges held from main
## Why not caught
the bench's tests stubbed timings as all-ok or all-over; none had a first over and a second fine bench, and the ponytail ceiling on 5 runs had nothing measuring it
## Lessons
- a p95 of five runs is close to their max: one burst decides it; a perf gate that blocks merges must confirm a fail before it blames, and a ponytail ceiling ('more runs if the band trips') is the fix to reach for
## Files touched
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_doctor.py
