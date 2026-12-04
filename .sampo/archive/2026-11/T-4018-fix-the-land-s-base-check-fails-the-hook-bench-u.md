---
id: T-4018
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-09T00:24:39Z
updated: 2026-11-09T01:56:16Z
base: c713a5ae811ea8036328008d6b1b22473c7b0776
base_tree: 40287c47ece74faf066aa2fb48dc43bd7fd0b35b
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-09T00:24:41Z
plan0_scope: []
verified: strong
---
# FIX!: the land's base check fails the hook bench under this session's 4-core CPU cap: bench_hooks judges wall time by machine load per core (0.46 of 16), while the capped scope is throttled (wall p95 398 ms, CPU p95 101 ms), so every land stops on a red base
## Raw request
> FIX!: the land's base check fails the hook bench under this session's 4-core CPU cap: bench_hooks judges wall time by machine load per core (0.46 of 16), while the capped scope is throttled (wall p95 398 ms, CPU p95 101 ms), so every land stops on a red base
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a bench in a cgroup capped below the machine's cores counts load against the cap's cores, so throttled wall time is judged as CPU time — verify with `python3 plugin/tests/run.py test_bench_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then load_per_core divides by the cgroup's cpu.max cores (the tightest up the tree)
## Resume here
<!-- auto -->
- 2026-11-09T00:40:22Z steps 1/1 done
- git: foreman/build; 2 uncommitted: plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py
- touched since last checkpoint: plugin/tests/test_bench_hooks.py, plugin/tests/bench_hooks.py
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_bench_hooks.CappedScope` → ✗ exit 1 · Ran 1 tests in 73.6s (1 jobs, 4 at a time; slowest: CappedScope 0s; cpu 3.0 s) / FAILED (1 classes: test_bench_hooks.CappedScope) (start tree + this task's tests) [ran] [tree ad092afa768e] [world 3c28630d6b] (2026-11-09T00:28:54Z)
- `python3 plugin/tests/run.py test_bench_hooks.CappedScope` → exit 0 · Ran 1 tests in 102.8s (1 jobs, 4 at a time; slowest: CappedScope 0s; cpu 2.5 s) / OK [ran] [tree ad092afa768e] [world 3c28630d6b] (2026-11-09T00:28:54Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 11 tests in 337.9s (8 jobs, 4 at a time; slowest: HotPathImports 8s, Modules.test_the_hook_writes_only_under_the_temp_dir 8s, Modules.test_a_hook_run_records_the_plugin_files_its_process_imported [ran] [tree ad092afa768e] [world 3c28630d6b] (2026-11-09T00:35:32Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 11 tests in 337.9s (8 jobs, 4 at a time; slowest: HotPathImports 8s, Modules.test_the_hook_writes_only_under_the_temp_dir 8s, Modules.test_a_hook_run_records_the_plugin_files_its_process_imported [ran] [tree ad092afa768e] [world 3c28630d6b] (2026-11-09T00:35:32Z)
- (audit self) `ran the bench at the 4-core cap (0 of 16 over budget, from 5 before) and read load_per_core: cpu.max walked from the scope up to the root taking the tightest quota, 'max' and unreadable files keep every core, no cgroup file keeps the old machine-wide divisor; the bench still imports no tree code` → no findings [tree ad092afa768e] (2026-11-09T00:35:32Z)
- (audit edge) `self: ran the bench at the 4-core cap (0 of 16 hooks over budget, from 5 before); read load_per_core for an unreadable cgroup file, a max quota and a nested tighter quota` → no cgroup file keeps os.cpu_count as the divisor (tested); a quota of max keeps the cores; a zero period is caught [tree ad092afa768e] (2026-11-09T01:45:57Z)
- (audit self) `self: ran the bench at the 4-core cap (0 of 16 hooks over budget, from 5 before); read load_per_core for an unreadable cgroup file, a max quota and a nested tighter quota` → no findings [tree ad092afa768e] (2026-11-09T01:45:57Z)
- (audit edge) `self: ran the bench at the 4-core cap (0 of 16 hooks over budget, from 5 before); read load_per_core for an unreadable cgroup file, a max quota and a nested tighter quota` → no cgroup file keeps os.cpu_count as the divisor (tested); a quota of max keeps the cores; a zero period is caught [tree ad092afa768e] (2026-11-09T01:56:04Z)
- (audit self) `self: ran the bench at the 4-core cap (0 of 16 hooks over budget, from 5 before); read load_per_core for an unreadable cgroup file, a max quota and a nested tighter quota` → no findings [tree ad092afa768e] (2026-11-09T01:56:04Z)
## Log
- 2026-11-09T00:24:39Z created
- 2026-11-09T00:24:41Z focused
- 2026-11-09T00:24:41Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-09T01:56:10Z affected tests waived: bench_hooks.py is the test-side hook benchmark: its own 11 tests pass; the linked set is most of the suite through doctor's import and timed out at the 4-core cap; the next land's base gate runs the f
- 2026-11-09T01:56:12Z done
- 2026-11-09T01:56:16Z committed 095d62e26 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0805 [FIX S, done, 2 steps] The hook benchmark judges by CPU time when the machine is busy, so load alone never fails the gate — lesson: a latency gate on a shared mac…
- T-3814 [FIX S, done, 1 steps] fm doctor times hooks only on a calm machine (load under 0.5 per CPU, the SLO row's bar), so a merge train's doctor gate stops failing on S…
- T-3821 [PERFORMANCE S, done, 1 steps] PERFORMANCE: the merge train's hook bench gate (bench_hooks.py --runs 20) is load-flaky:… — lesson: Under load, a tail percentile m…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
## Close fields
CHANGELOG: the hook latency bench counts load against the cores the session's CPU cap leaves (cgroup cpu.max), so a capped session's throttled wall time no longer turns the land's base red (T-4018).
## Why not caught
the bench's T-0805 busy rule read machine load only; nothing ran it inside a CPU-capped scope until T-4011 capped this session
## Lessons
- a load-based gate must divide by the cores the process may use (cgroup cpu.max), not os.cpu_count: a capped scope is throttled at a machine load that looks idle
## Files touched
- plugin/tests/test_bench_hooks.py
- plugin/tests/bench_hooks.py
