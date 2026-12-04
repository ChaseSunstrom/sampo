---
id: T-4029
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, CHANGELOG.md, plugin/tests/test_lane_land.py]
depends_on: []
source: discovered
created: 2026-11-09T04:33:33Z
updated: 2026-11-09T06:12:28Z
base: e379bcf45a428c97188e292e8ceefe8ebdf4660f
base_tree: b79d56766f8d06db4560889e3a8756a5e6134065
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-09T04:41:45Z
plan0_scope: [plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T06:04:18Z
lane_verified: 7c982c9a162caacb421a166375326ff5bba0a314
---
# FIX: the land stopped 6 times today on 'the base is red: bench_hooks.py --runs 20'…
## Raw request
> FIX: the land stopped 6 times today on 'the base is red: bench_hooks.py --runs 20' (land.log 1459, 1929, 2032, 2142, 2240, 2404), so train 2 (T-4026, T-4020, T-4021, T-4015, T-2969) never landed and a dozen hand closes wait on T-4026; the same bench passes at once by hand (exit 0 at load 2.2 a core). The bench judges wall time whenever the 1-minute load is at or under 1 a core, but that average lags: CPU pressure (/proc/pressure/cpu some avg10) read 51% at this moment. Judge by CPU time when the CPU pressure says tasks are waiting too, and keep the bench's OVER BUDGET rows in the stop reason so the next red base says which hook
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a fixture timed while the CPU pressure (PSI some avg10) is 10% or more is judged by its CPU median even when the 1-minute load is under 1 a core; a quiet machine (no pressure, low load) still judges wall p95; no pressure file reads as none — verify with `python3 plugin/tests/run.py test_bench_hooks`
- [x] a train stopped on a red base keeps the gate's tail lines (the bench's OVER BUDGET rows) in its stop reason, not only the first line — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: within() with pressure, cpu_pressure() from a cgroup file and the system file, the land's stop reason keeping its tail
2. [x] bench_hooks: cpu_pressure() (the cgroup's cpu.pressure, else /proc/pressure/cpu; max of both), passed to within(); train.land keeps the whole stop message
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_bench_hooks.Verdict test_lane_land.Land` → ✗ exit 1 · Ran 26 tests in 26.3s (2 jobs, 16 at a time; slowest: Land 23s, Verdict 0s; cpu 25.3 s) / FAILED (1 classes: test_bench_hooks.Verdict) (start tree + this task's tests) [ran] [tree b3a0ca07e60e] [world 3c28630d6b] (2026-11-09T04:48:21Z)
- `python3 plugin/tests/run.py test_bench_hooks.Verdict test_lane_land.Land` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.9 s); 26 more green in the cache / OK [ran] [tree b3a0ca07e60e] [world 3c28630d6b] (2026-11-09T04:48:21Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks.Verdict` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 4 more green in the cache / OK [ran] [tree b3a0ca07e60e] [world 3c28630d6b] (2026-11-09T04:48:27Z)
- (step 2) `python3 plugin/tests/run.py test_bench_hooks test_lane_land test_lane_train` → exit 0 · Ran 53 tests in 149.2s (7 jobs, 16 at a time; slowest: Train 28s, AffectedGate 21s, Modules 4s; cpu 42.1 s); 33 more green in the cache / OK [ran] [tree b3a0ca07e60e] [world 3c28630d6b] (2026-11-09T04:50:57Z)
- `python3 plugin/tests/run.py test_bench_hooks.Verdict test_lane_land.Land` → ✗ exit 1 · Ran 26 tests in 26.3s (2 jobs, 16 at a time; slowest: Land 24s, Verdict 0s; cpu 25.4 s) / FAILED (2 classes: test_lane_land.Land, test_bench_hooks.Verdict) (start tree + this task's tests) [ran] [tree 3ad9aeca5d55] [world 3c28630d6b] (2026-11-09T04:52:15Z)
- `python3 plugin/tests/run.py test_bench_hooks.Verdict test_lane_land.Land` → exit 0 · Ran 22 tests in 34.5s (1 jobs, 16 at a time; slowest: Land 32s; cpu 29.3 s); 4 more green in the cache / OK [ran] [tree 3ad9aeca5d55] [world 3c28630d6b] (2026-11-09T04:52:15Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 7 tests in 6.1s (2 jobs, 16 at a time; slowest: Modules 3s, Verdict 0s; cpu 5.8 s); 7 more green in the cache / OK [ran] [tree 3ad9aeca5d55] [world 3c28630d6b] (2026-11-09T04:52:44Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 6 tests in 6.2s (1 jobs, 16 at a time; slowest: CloseFields 3s; cpu 4.8 s); 23 more green in the cache / OK [ran] [tree 3ad9aeca5d55] [world 3c28630d6b] (2026-11-09T04:52:44Z)
- (audit edge) `self: read the diff (4 files, 75 lines): within() judges CPU time when the load is over 1 a core or CPU pressure is 10% or more, else wall p95 as before; cpu_pressure() reads PSI some avg10 from the machine and this process's cgroup and takes the higher, 0 where there is no PSI; the land keeps the whole PolicyError text in its stop` → no PSI file (macOS, old kernels) or a malformed one reads 0, so the bench judges exactly as before; a quiet machine (pressure 2%, load 0.3) still fails a wall-time regression; a CPU-time regression fails under any pressure [tree 3ad9aeca5d55] (2026-11-09T04:52:44Z)
- (audit adversary) `self: read the diff (4 files, 75 lines): within() judges CPU time when the load is over 1 a core or CPU pressure is 10% or more, else wall p95 as before; cpu_pressure() reads PSI some avg10 from the machine and this process's cgroup and takes the higher, 0 where there is no PSI; the land keeps the whole PolicyError text in its stop` → the pressure only chooses which clock judges, never the budget, so a slow hook can't pass by load alone: CPU time still has to fit the budget; the stop text is the train's own message (gate output lines it already printed), no new data leaves the machine [tree 3ad9aeca5d55] (2026-11-09T04:52:44Z)
- (audit self) `self: read the diff (4 files, 75 lines): within() judges CPU time when the load is over 1 a core or CPU pressure is 10% or more, else wall p95 as before; cpu_pressure() reads PSI some avg10 from the machine and this process's cgroup and takes the higher, 0 where there is no PSI; the land keeps the whole PolicyError text in its stop` → no findings [tree 3ad9aeca5d55] (2026-11-09T04:52:44Z)
- (audit edge) `self: read the diff (4 files, 75 lines): within() judges CPU time when the load is over 1 a core or CPU pressure is 10% or more, else wall p95 as before; cpu_pressure() reads PSI some avg10 from the machine and this process's cgroup and takes the higher, 0 where there is no PSI; the land keeps the whole PolicyError text in its stop` → no PSI file (macOS, old kernels) or a malformed one reads 0, so the bench judges exactly as before; a quiet machine (pressure 2%, load 0.3) still fails a wall-time regression; a CPU-time regression fails under any pressure [tree 3ad9aeca5d55] (2026-11-09T05:06:11Z)
- (audit adversary) `self: read the diff (4 files, 75 lines): within() judges CPU time when the load is over 1 a core or CPU pressure is 10% or more, else wall p95 as before; cpu_pressure() reads PSI some avg10 from the machine and this process's cgroup and takes the higher, 0 where there is no PSI; the land keeps the whole PolicyError text in its stop` → the pressure only chooses which clock judges, never the budget, so a slow hook can't pass by load alone: CPU time still has to fit the budget; the stop text is the train's own message (gate output lines it already printed), no new data leaves the machine [tree 3ad9aeca5d55] (2026-11-09T05:06:11Z)
- (audit self) `self: read the diff (4 files, 75 lines): within() judges CPU time when the load is over 1 a core or CPU pressure is 10% or more, else wall p95 as before; cpu_pressure() reads PSI some avg10 from the machine and this process's cgroup and takes the higher, 0 where there is no PSI; the land keeps the whole PolicyError text in its stop` → no findings [tree 3ad9aeca5d55] (2026-11-09T05:06:11Z)
## Log
- 2026-11-09T04:33:33Z created
- 2026-11-09T04:41:28Z lane: ~/.claude/foreman.lanes/T-4029 on foreman/T-4029
- 2026-11-09T04:41:37Z planned: it has criteria and steps
- 2026-11-09T04:41:37Z set scope=['plugin/tests/bench_hooks.py', 'plugin/tests/test_bench_hooks.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_train.py', 'CHANGELOG.md']
- 2026-11-09T04:41:45Z focused
- 2026-11-09T04:41:45Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-09T04:47:53Z set scope=['plugin/tests/bench_hooks.py', 'plugin/tests/test_bench_hooks.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_train.py', 'CHANGELOG.md', 'plugin/tests/test_lane_land.py']
- 2026-11-09T04:47:53Z criterion 2 verify: `python3 plugin/tests/run.py test_lane_train` → `python3 plugin/tests/run.py test_lane_land`
- 2026-11-09T05:06:12Z affected tests waived: the one red linked test, test_fast_equiv.Reads, fails only under the close's parallel load: it reran green alone in this lane (3 tests, OK), it is a Read-hook equivalence case this diff doesn't touch 
- 2026-11-09T05:06:15Z done
- 2026-11-09T05:06:18Z committed df6fbf5fa (5 files)
- 2026-11-09T06:04:18Z merged foreman/T-4029 in merge train
- 2026-11-09T06:04:21Z lane removed: ~/.claude/foreman.lanes/T-4029
- 2026-11-09T06:12:28Z verified: the full suite is green on 43adbd095, which contains 7c982c9a1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4018 [FIX S, done, 1 steps] FIX!: the land's base check fails the hook bench under this session's 4-core CPU cap: bench_hooks judges wall time by machine load per core…
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- T-3629 [FIX M, done, 2 steps] Timing tests go red under load and cost merge trains their lanes:… — lesson: A planted slowdown for a ratio rule has to scale with what it …
- decision 2026-11-08: [outward] Accepted the supply chain delta that made the base red (land stopped 07:52 UTC): sampo@sampo and sampo-ui@sampo are this repo's own plugin…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/tests/test_macros.py
## Close fields
CHANGELOG: The merge train no longer stops on a hook-speed check that only looks red: the hook bench now also counts the machine as busy when CPU pressure (the share of time tasks wait for a CPU) is 10% or more, since the 1-minute load average lags behind it, and a train stopped on a red base now shows the red check's own lines, such as the bench's OVER BUDGET rows (T-4029).
## Why not caught
T-0805 and T-4018 tuned the load signal; nothing measured how far the load average lags the contention it stands for, and the stop line dropped the bench's rows, so each red base looked unexplained
## Lessons
- a 1-minute load average lags contention in both directions; a judgement that picks wall or CPU time by it also needs a fast signal (PSI avg10)
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/bench_hooks.py
- plugin/tests/test_bench_hooks.py
- plugin/tests/test_lane_land.py
