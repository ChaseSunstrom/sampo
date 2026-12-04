---
id: T-3814
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T03:37:33Z
updated: 2026-11-08T04:45:18Z
base: 6d6084fffef12015fde69607cdced54cdfe414dc
base_tree: 281b9f00f686f147f55b9b5686c3a7921a29d74c
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T03:39:55Z
plan0_scope: []
lane_stop: merged 2026-11-08T04:44:06Z
verified: strong
lane_verified: 14c03a0493782a19f3e859a77248fe4b2cf7ddd9
---
# fm doctor times hooks only on a calm machine (load under 0.5 per CPU, the SLO row's bar), so a merge train's doctor gate stops failing on SessionStart p95 155-189 ms at load 0.5-1.5
## Raw request
> fm doctor times hooks only on a calm machine (load under 0.5 per CPU, the SLO row's bar), so a merge train's doctor gate stops failing on SessionStart p95 155-189 ms at load 0.5-1.5
## Interpretation
Reading 1 (taken): the doctor's hook bench counts the machine as busy only past 1.0 load per CPU, but the SLO row's own data (T-2933) shows p95 174-269 ms at 0.5-1.5 against 103-121 under 0.5; in the 21:18 and 21:34 trains the doctor gate failed on SessionStart p95 189 and 156 ms (budget 150) and left T-3757 and T-3803 out though neither touches a hook. busy() uses SLO_LOAD. Reading 2 (ruled out): raise the budget: it would also hide a real slowdown measured on a calm machine.
## Assumptions (confidence)
## Acceptance criteria
- [x] busy() names a load over half the cores, so check_hook_latency is a WARN there; at load under 0.5 per CPU it still judges — verify with `nice -n 10 python3 plugin/tests/run.py test_doctor -k busy`
## Non-goals
- Hook budgets themselves.
## Approach (options → choice → why)
1) busy() names a load over SLO_LOAD x cores (0.5 per CPU). Likely outcome: under that load the latency row is a WARN 'not measured', and trains stop leaving lanes out on it. Fails if: the machine is never calm (then the row never judges; the SLO row and fm ship's idle runs still do). 2) Use what exists: rerun the doctor gate once on red: still red at sustained load. 3) Do less: drop the doctor from the train's gates: loses its other checks.

Choice 1 (85%): one threshold, already measured, already the SLO row's.
## Risks and rollback
## Execution prompt
## Steps
1. [x] busy() at SLO_LOAD per CPU; test
## Resume here
## Docs impact
none: doctor internals
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_doctor -k busy` → ✗ exit 1 · Ran 5 tests in 9.1s (3 jobs, 16 at a time; slowest: HookErrors 0s, Checks 0s, PermissionMode 0s) / FAILED (2 classes: test_doctor.Checks, test_doctor.PermissionMode) [ran] [tree 60321589a3bd] [world 3c28630d6b] (2026-11-08T03:40:08Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 134 tests in 14.4s (43 jobs, 16 at a time; slowest: ViewsRepair 8s, LockProbe 5s, Command 4s); 32 more green in the cache / OK [ran] [tree 72240b7ffb1e] [world 3c28630d6b] (2026-11-08T03:41:47Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_doctor -k busy` → exit 0 · Ran 3 tests in 0.8s (2 jobs, 16 at a time; slowest: HookErrors 0s, Checks 0s) / OK [ran] [tree 72240b7ffb1e] [world 3c28630d6b] (2026-11-08T03:42:02Z)
- `python3 plugin/tests/run.py test_doctor -k cpu_pressure` → ✗ exit 1 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: Checks 0s) / FAILED (1 classes: test_doctor.Checks) (start tree + this task's tests) [ran] [tree 72240b7ffb1e] [world 3c28630d6b] (2026-11-08T03:42:06Z)
- `python3 plugin/tests/run.py test_doctor -k cpu_pressure` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Checks 0s) / OK [ran] [tree 72240b7ffb1e] [world 3c28630d6b] (2026-11-08T03:42:06Z)
- (audit self) `read the diff: busy() at SLO_LOAD x cores; _TmpDir holds Checks' setUp/tearDown/write; PermissionMode builds on it; test_doctor green (134 tests, 36 fewer)` → no issues [tree 72240b7ffb1e] (2026-11-08T03:42:19Z)
- (audit edge) `under 0.5 per CPU the latency row still judges (test at load 7 of 16); PSI pressure still counts first; the bench runs once when busy, as before` → no issues [tree 72240b7ffb1e] (2026-11-08T03:42:20Z)
- (audit intent) `the doctor gate's load flake that left T-3757 and T-3803 out is gone; real slowdowns are judged on a calm machine` → no issues [tree 72240b7ffb1e] (2026-11-08T03:42:20Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_doctor -k busy` → exit 0 · Ran 3 tests in 0.6s (2 jobs, 16 at a time; slowest: HookErrors 0s, Checks 0s) / OK [ran] [tree 8dc96fc28729] [world 3c28630d6b] (2026-11-08T04:44:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53558dd21)` → as recorded before the merge, after lane tip 53558dd21 [tree 8dc96fc28729] (2026-11-08T04:44:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53558dd21)` → as recorded before the merge, after lane tip 53558dd21 [tree 8dc96fc28729] (2026-11-08T04:44:11Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53558dd21)` → as recorded before the merge, after lane tip 53558dd21 [tree 8dc96fc28729] (2026-11-08T04:44:11Z)
## Log
- 2026-11-08T03:37:33Z created
- 2026-11-08T03:39:49Z lane: ~/.claude/foreman.lanes/T-3814 on foreman/T-3814
- 2026-11-08T03:39:55Z focused
- 2026-11-08T03:39:55Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T04:44:06Z merged foreman/T-3814 in merge train
- 2026-11-08T04:44:15Z done
- 2026-11-08T04:44:18Z committed 2eb2ba52f (1 file)
- 2026-11-08T04:44:20Z lane removed: ~/.claude/foreman.lanes/T-3814
- 2026-11-08T04:45:18Z verified: the full suite is green on dc198871b, which contains 14c03a049
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2933 [FIX S, done, 2 steps] fm doctor's hook SLO judges PreToolUse runs taken under 0.5 load per CPU, where the hooks' own speed shows, not runs up to 1.5 that measure…
- T-2798 [FIX M, done, 2 steps] fm doctor's hook SLO judges only PreToolUse runs taken at normal host load: each hook_ms event records load per CPU, and runs above LOAD_BA…
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: fm doctor times hooks only on a calm machine (under 0.5 load per CPU, the SLO row's own bar), so a merge train's doctor gate no longer fails on hook p95 timings a loaded machine inflates (it left two good lanes out on 2026-11-08); and test_doctor stops running Checks' 36 tests a second time under PermissionMode (T-3814)
TITLE: fm doctor judges hook latency only on a calm machine (T-3814)
LESSON: A timing check inside a merge gate must use the same calm-machine bar as the measurements it was tuned on, or load flips it red on lanes that never touched what it times.
NUMBERS: test_doctor: 36 fewer test runs per run (PermissionMode no longer reruns Checks); doctor gate: hook latency judged only under load 8 on 16 CPUs
DOCS: none: doctor internals
## Measurements
test_doctor: 36 fewer test runs per run (PermissionMode no longer reruns Checks); doctor gate: hook latency judged only under load 8 on 16 CPUs
## Lessons
- A timing check inside a merge gate must use the same calm-machine bar as the measurements it was tuned on, or load flips it red on lanes that never touched what it times.
## Plan gaps
- failed first: step 1 busy() at SLO_LOAD per CPU; test
