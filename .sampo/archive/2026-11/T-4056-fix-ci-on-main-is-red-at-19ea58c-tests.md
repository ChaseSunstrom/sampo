---
id: T-4056
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/tests/speed_promises.py, plugin/tests/test_speed_promises.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T09:05:10Z
updated: 2026-11-11T08:56:33Z
trigger: ci-red
trigger_key: 09aeed4b8bce88fb
base: 0f04b1f08f08b84db80c8033a7f6477051c46811
verified: strong
---
# FIX: CI on main is red at 19ea58c (tests)
## Raw request
> FIX: CI on main is red at 19ea58c (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/19ea58cdd7c990717f759a785bb83c7cbf057e44
> CI-red: 19ea58cdd7c990717f759a785bb83c7cbf057e44
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_speed_promises' live hook rows are judged as bench_hooks.run_bench judges them: under CPU pressure (PSI 10%+) by the hook's CPU median, so a contended runner's wall time no longer fails main's CI — verify with `python3 plugin/tests/run.py test_speed_promises test_bench_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: a hook row under CPU pressure with wall p95 over budget and CPU under it passes
2. [x] fix: speed_promises.hook_check passes run_bench's pressure to bench_hooks.within
## Resume here
## Docs impact
none: test code only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_speed_promises.Table test_speed_promises.Check test_speed_promises.Settle test_bench_hooks.Verdict` → exit 0 · Ran 5 tests in 56.5s (1 jobs, 16 at a time; slowest: Table 0s; cpu 3.3 s); 14 more green in the cache / OK [ran] [tree 5bd83f312d0c] [world 3c28630d6b] (2026-11-09T09:51:38Z)
- (step 2) `python3 plugin/tests/run.py test_speed_promises.Table test_speed_promises.Check test_speed_promises.Settle test_bench_hooks.Verdict` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 19 more green in the cache / OK [ran] [tree 5bd83f312d0c] [world 3c28630d6b] (2026-11-09T09:51:41Z)
- (ac 1) `python3 plugin/tests/run.py test_speed_promises.Table test_speed_promises.Check test_speed_promises.Settle test_bench_hooks.Verdict` → exit 0 · Ran 4 tests in 15.1s (1 jobs, 16 at a time; slowest: Settle 0s; cpu 3.2 s); 15 more green in the cache / OK [ran] [tree 5bd83f312d0c] [world 3c28630d6b] (2026-11-09T09:51:57Z)
- `python3 plugin/tests/run.py test_speed_promises.Table` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 5 more green in the cache / OK (start tree + this task's tests) [ran] [tree 5bd83f312d0c] [world 3c28630d6b] (2026-11-09T09:52:23Z)
- `python3 plugin/tests/run.py test_speed_promises.Table` → exit 0 · Ran 5 tests in 20.5s (1 jobs, 16 at a time; slowest: Table 0s; cpu 3.0 s) / OK [ran] [tree 5bd83f312d0c] [world 3c28630d6b] (2026-11-09T09:52:23Z)
- `python3 plugin/tests/run.py test_speed_promises.Table` → ✗ exit 1 · Ran 5 tests in 2.5s (1 jobs, 16 at a time; slowest: Table 0s; cpu 1.3 s) / FAILED (1 classes: test_speed_promises.Table) [ran] [tree 50c7800a088d] [world 3c28630d6b] (2026-11-09T09:54:57Z)
- `python3 plugin/tests/run.py test_speed_promises.Table` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 5 more green in the cache / OK [ran] [tree 5bd83f312d0c] [world 3c28630d6b] (2026-11-09T09:55:00Z)
- (ac 1) `python3 plugin/tests/run.py test_speed_promises test_bench_hooks` → exit 0 · Ran 18 tests in 18.6s (9 jobs, 16 at a time; slowest: Live 10s, Modules 4s, HotPathImports 3s; cpu 22.3 s); 15 more green in the cache / OK [ran] [tree 5bd83f312d0c] [world 3c28630d6b] (2026-11-09T09:55:37Z)
- (audit intent) `self: read the diff: speed_promises.hook_check rebuilds each hook row's ok from bench_hooks.within and now passes the pressure run_bench measured beside the load and CPU median, so the row and the bench agree; read the two red runs (42582791216, 42588120193): only the ubuntu 3.14 shard's Live hook budget failed, the failed-jobs rerun of the second passed, and the macOS failures are the experimental jobs' older ones (T-4058)` → main's CI no longer goes red on a contended runner's wall time for the Stop hook, while a real regression (CPU median over budget) still fails, as the new test checks both ways [tree 5bd83f312d0c] (2026-11-09T09:55:37Z)
- (audit edge) `self: read the diff: speed_promises.hook_check rebuilds each hook row's ok from bench_hooks.within and now passes the pressure run_bench measured beside the load and CPU median, so the row and the bench agree; read the two red runs (42582791216, 42588120193): only the ubuntu 3.14 shard's Live hook budget failed, the failed-jobs rerun of the second passed, and the macOS failures are the experimental jobs' older ones (T-4058)` → a run_bench row without pressure (an older caller or a mock) reads 0.0, the quiet-machine rule as before; a quiet runner (pressure under 10, load under 1) is still judged by wall p95 [tree 5bd83f312d0c] (2026-11-09T09:55:37Z)
## Log
- 2026-11-09T09:05:10Z created
- 2026-11-09T09:45:49Z planned: it has criteria and steps
- 2026-11-09T09:45:50Z set status=planned, scope=['plugin/tests/speed_promises.py', 'plugin/tests/test_speed_promises.py', 'CHANGELOG.md']
- 2026-11-09T09:45:50Z diagnosis: main's red at 19ea58c and b407a0ef1 was the ubuntu 3.14 job's test_speed_promises.Live (hook default p95 182 and 173 ms over 150); a rerun of the failed jobs passed; locally the Stop hook's CPU p95 is 92-111 ms at both f3428d8 (green) and 19ea58c (red), no regression; hook_check recomputes ok without the CPU pressure run_bench reads (T-4029). The macOS failures are experimental and older (T-4058)
- 2026-11-09T09:46:54Z lane: ~/.claude/foreman.lanes/T-4056 on foreman/T-4056
- 2026-11-09T09:51:38Z start point recorded late (no focus had kept one): its diff starts at 0f04b1f
- 2026-11-09T09:55:45Z done
- 2026-11-09T09:55:51Z committed 8b329833b (1 file)
- 2026-11-11T08:56:33Z lane removed: ~/.claude/foreman.lanes/T-4056
## Follow-ups captured
## Close fields
CHANGELOG: the live hook-budget test judges each hook as the hook bench does: on a runner where tasks wait for a CPU (pressure 10%+), by the hook's CPU time, so a contended CI runner's wall time no longer turns main red (T-4056)
TITLE: the hook promise reads the CPU pressure its bench measured (T-4056)
LESSON: a verdict recomputed in two places drifts; the second copy missed the input the first one gained
NUMBERS: main's CI red twice (19ea58c, b407a0ef1: hook default p95 182 and 173 ms over 150); the rerun passed; the Stop hook's CPU p95 here was 92-111 ms on both the green and the red commit
DOCS: none: test code only
## Measurements
main's CI red twice (19ea58c, b407a0ef1: hook default p95 182 and 173 ms over 150); the rerun passed; the Stop hook's CPU p95 here was 92-111 ms on both the green and the red commit
## Why not caught
test_speed_promises fed hook_check run_bench rows with no pressure field, so the input it dropped never showed; the new Table test feeds one
## Lessons
- a verdict recomputed in two places drifts; the second copy missed the input the first one gained
