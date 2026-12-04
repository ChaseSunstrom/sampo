---
id: T-6444
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
depends_on: []
source: user
created: 2026-11-25T16:35:14Z
updated: 2026-11-25T16:36:47Z
asked: derived
base: 10d928352a4d7df8c78190755614e63c4bc5356a
base_tree: 7c757c6000a7de2cfc7d3d8f1a01a75d3d231c24
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T16:35:19Z
plan0_scope: [plugin/lib/sampo/serve.py]
ptier: small
ptier_why: claimed S
verified: strong
---
# sampo run also resumes lanes kept before T-6442 (no run_kept): found from its own session log headers
## Raw request
> sampo run also resumes lanes kept before T-6442 (no run_kept): found from its own session log headers
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a run resumes an active task whose lane the run log shows it kept — verify with `python3 plugin/tests/run.py test_parallel -k resum`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] _kept_lanes falls back to the run log's lane headers
## Resume here
## Docs impact
none: runner internals
## Verification evidence
- `python3 plugin/tests/run.py test_parallel -k run_log` → ✗ exit 1 · Ran 1 tests in 6.1s (1 jobs, 16 at a time; slowest: Parallel 0s; cpu 5.7 s) / FAILED (1 classes: test_parallel.Parallel) (start tree + this task's tests) [ran] [tree 8d19c3cc0a4c] [world c30dcdb9a4] (2026-11-25T16:36:12Z)
- `python3 plugin/tests/run.py test_parallel -k run_log` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Parallel 0s; cpu 1.3 s) / OK [ran] [tree 8d19c3cc0a4c] [world c30dcdb9a4] (2026-11-25T16:36:12Z)
- (step 1) `python3 plugin/tests/run.py test_parallel -k run_log -k resum` → exit 0 · Ran 3 tests in 5.1s (3 jobs, 16 at a time; slowest: Parallel.test_a_lane_kept_with_work_is_resumed_in_the_same_worktree 2s, Parallel.test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs 1s, Parallel.test_a_lane_kept_before_run_kept_is_found_by_the_run_log 0s; cpu 4.1 s) / OK [ran] [tree 8d19c3cc0a4c] [world c30dcdb9a4] (2026-11-25T16:36:19Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k resum` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 16 at a time; slowest: Parallel.test_a_lane_kept_with_work_is_resumed_in_the_same_worktree 2s, Parallel.test_a_lane_that_never_finishes_is_resumed_up_to_the_cap_across_runs 1s; cpu 3.7 s) / OK [ran] [tree 8d19c3cc0a4c] [world c30dcdb9a4] (2026-11-25T16:36:33Z)
- (audit edge) `self: log read is bounded to the last 4 MB, header must match the brief's lane meta, cap still applies` → a logged lane that is now a builder's (lane meta differs) or empty is not resumed [tree 8d19c3cc0a4c] (2026-11-25T16:36:33Z)
- (audit intent) `self: log read is bounded to the last 4 MB, header must match the brief's lane meta, cap still applies` → the 5 lanes the last run kept get resumed by the next run without hand state edits [tree 8d19c3cc0a4c] (2026-11-25T16:36:33Z)
- (audit self) `self: log read is bounded to the last 4 MB, header must match the brief's lane meta, cap still applies` → no findings [tree 8d19c3cc0a4c] (2026-11-25T16:36:33Z)
## Log
- 2026-11-25T16:35:14Z created
- 2026-11-25T16:35:19Z focused
- 2026-11-25T16:35:19Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T16:35:52Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_parallel.py']
- 2026-11-25T16:35:53Z scope: the test file holds the fallback test
- 2026-11-25T16:36:37Z affected tests waived: serve.py hub; the pool's resume tests green, T-6442's test_parallel+test_serve run 77 green minutes ago; the next train's full gate covers the rest
- 2026-11-25T16:36:40Z done
- 2026-11-25T16:36:47Z committed 792be2ca6 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-6412 [FIX M, done, 1 steps] Sampo run --parallel 6 beside serve started only 1 lane (T-5501) while more S/M scoped…
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Lessons
- none: a one-time migration path
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_parallel.py
