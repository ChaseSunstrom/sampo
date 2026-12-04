---
id: T-3821
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T03:59:57Z
updated: 2026-11-08T08:13:44Z
base: 1c74379ca66e8f0ce23ec99efc855d26cbffbf6a
base_tree: 51740874556099898cd8f6a1d774fd753acc9cba
lane_stop: merged 2026-11-08T05:25:55Z
lane_verified: 830a37b6e61e625f2d2bce59a94ae80eb42b23a8
verified: ok
unproven: [perf-typed]
---
# PERFORMANCE: the merge train's hook bench gate (bench_hooks.py --runs 20) is load-flaky:…
## Raw request
> PERFORMANCE: the merge train's hook bench gate (bench_hooks.py --runs 20) is load-flaky: T-0805 judges CPU p95 under load as if load doesn't inflate it, but A/B runs on the same commit at load 2.2-2.4 per core gave SessionStart CPU p95 404 then 106 ms (budget 150), and it left T-3746 out by a bisection of noise (2026-11-08 21:5x). Judge a busy machine by CPU p50 over more runs, or a ratio against the base commit run back to back, or leave timing to calm runs (as T-3814 did for fm doctor)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a busy machine's bench verdict is the hook's CPU median: a p95 spike alone passes, a slower median fails, a quiet machine still judges wall p95 — verify with `nice -n 10 python3 plugin/tests/run.py test_bench_hooks -k cpu_median`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] within() takes cpu_p50 and judges it when busy; bench_hooks and speed_promises pass it; test both ways
## Resume here
## Docs impact
none: the bench's verdict rule lives in bench_hooks.py's docstring
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_bench_hooks -k cpu_median` → exit 0 · Ran 1 tests in 27.6s (1 jobs, 16 at a time; slowest: Verdict 0s) / OK [ran] [tree 602a33ed16e5] [world 3c28630d6b] (2026-11-08T04:28:48Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_bench_hooks.Verdict test_speed_promises` → exit 0 · Ran 2 tests in 40.2s (1 jobs, 16 at a time; slowest: Verdict 0s); 18 more green in the cache / OK [ran] [tree 602a33ed16e5] [world 3c28630d6b] (2026-11-08T04:29:29Z)
- (audit self) `diff read whole: the median only replaces p95 when load per core is above 1, so a calm machine keeps judging wall p95 (tested); a regression that adds imports or work raises every run, so it moves the median (tested at 180 vs 150); callers that pass no median keep the p95 basis; selfgate's base-vs-branch comparison already uses cpu_p50 (T-3131) and doctor times only calm machines (T-3814), so neither changes` → no issues [tree 602a33ed16e5] (2026-11-08T04:29:38Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_bench_hooks -k cpu_median` → exit 0 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: Verdict 0s) / OK [ran] [tree a4026f6cc656] [world 3c28630d6b] (2026-11-08T08:07:33Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 59a9f7097)` → as recorded before the merge, after lane tip 59a9f7097 [tree a4026f6cc656] (2026-11-08T08:07:33Z)
## Log
- 2026-11-08T03:59:57Z created
- 2026-11-08T04:24:10Z lane: ~/.claude/foreman.lanes/T-3821 on foreman/T-3821
- 2026-11-08T04:28:20Z planned: it has criteria and steps
- 2026-11-08T04:28:48Z start point recorded late (no focus had kept one): its diff starts at 59a9f70
- 2026-11-08T05:25:55Z merged foreman/T-3821 in merge train
- 2026-11-08T05:27:28Z verified: the full suite is green on e40817720, which contains 830a37b6e
- 2026-11-08T08:13:17Z done
- 2026-11-08T08:13:21Z committed b7f759724 (1 file)
- 2026-11-08T08:13:44Z lane removed: ~/.claude/foreman.lanes/T-3821
## Follow-ups captured
## Close fields
CHANGELOG: The merge train's hook bench judges a busy machine by each hook's CPU median instead of its p95, which load inflates (one commit measured 404 then 106 ms), so a load spike no longer leaves a good lane out while a slower hook still fails (T-3821)
TITLE: Hook bench judges a busy machine by the CPU median (T-3821)
LESSON: Under load, a tail percentile measures the machine; a median measures the code.
NUMBERS: none: not re-measured at a matching load; the brief's A/B of one commit at load 2.2-2.4 per core gave SessionStart CPU p95 404 then 106 ms (budget 150), the spread the median removes
DOCS: none: the bench's verdict rule lives in bench_hooks.py's docstring
## Measurements
none: not re-measured at a matching load; the brief's A/B of one commit at load 2.2-2.4 per core gave SessionStart CPU p95 404 then 106 ms (budget 150), the spread the median removes
## Lessons
- Under load, a tail percentile measures the machine; a median measures the code.
## Files touched
- CHANGELOG.md
- plugin/tests/bench_hooks.py
- plugin/tests/speed_promises.py
- plugin/tests/test_bench_hooks.py
