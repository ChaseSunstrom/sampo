---
id: T-6441
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T16:14:32Z
updated: 2026-11-25T16:21:28Z
asked: derived
base: cdcc089b6bfbe1c8532cb8d4444e5b1ac3509349
base_tree: e835a3e9e4fd92ddb3a70a76b16b962169b9fa0d
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T16:14:34Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# A headless runner worker (FOREMAN_DRIVE_TASK) in a lane never runs the wide check: sampo run's merge already runs the gates
## Raw request
> A headless runner worker (FOREMAN_DRIVE_TASK) in a lane never runs the wide check: sampo run's merge already runs the gates
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the PreToolUse hook refuses sampo check / --affected from a FOREMAN_DRIVE_TASK worker in a lane, and still allows it in the main checkout and without the env — verify with `python3 plugin/tests/run.py test_builder_wide_check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first, then extend hooks._builder_check_deny
## Resume here
<!-- auto -->
- 2026-11-25T16:17:59Z step 1/1: test first, then extend hooks._builder_check_deny
- git: foreman/build; 2 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_builder_wide_check.py
- touched since last checkpoint: plugin/tests/test_builder_wide_check.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_builder_wide_check -k headless` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: BuilderHook 2s; cpu 6.7 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 1ea758df834c] [world c30dcdb9a4] (2026-11-25T16:15:01Z)
- (step 1) `python3 plugin/tests/run.py test_builder_wide_check -k headless` → ✗ exit 1 · Ran 3 tests in 6.4s (1 jobs, 16 at a time; slowest: BuilderHook 3s; cpu 3.2 s) / FAILED (1 classes: test_builder_wide_check.BuilderHook) [ran] [tree 1ea758df834c] [world c30dcdb9a4] (2026-11-25T16:15:01Z)
- `python3 plugin/tests/run.py test_builder_wide_check` → ✗ exit 1 · Ran 21 tests in 36.5s (18 jobs, 16 at a time; slowest: BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s, BuilderHook.test_the_same_calls_from_the_main_thread_a_reviewer_or_a_headless_run_are_not_refused 2s, SecondCheck 2s; cpu 38.8 s; waited 10 s of 37 s wall for a slot (28%), 90 s summed over jobs); 1 more green in the cache / FAILED (2 classes: test_builder_wide_check.BuilderHook.test_a_headless_runner_workers_wide_check_in_a_lane_is_refused, test_builder_wide_check.BuilderHook.test_the_worker_refusal_reads_the_drive_env_and_the_lane) (start tree + this task's tests) [ran] [tree b4716d55d501] [world c30dcdb9a4] (2026-11-25T16:20:32Z)
- `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · Ran 0 tests in 12.7s (0 jobs, 16 at a time; slowest: ; cpu 11.5 s); 22 more green in the cache / OK [ran] [tree b4716d55d501] [world c30dcdb9a4] (2026-11-25T16:20:32Z)
- (ac 1) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:20:32Z [ran] [tree b4716d55d501] [world c30dcdb9a4] (2026-11-25T16:20:50Z)
- (step 1) `python3 plugin/tests/run.py test_builder_wide_check -k headless` → exit 0 · Ran 3 tests in 3.5s (3 jobs, 16 at a time; slowest: BuilderHook.test_the_same_calls_from_the_main_thread_a_reviewer_or_a_headless_run_are_not_refused 2s, BuilderHook.test_a_headless_runner_workers_wide_check_in_a_lane_is_refused 1s, BuilderHook.test_a_headless_worker_outside_a_lane_or_a_plain_session_may_run_the_wide_check 1s; cpu 3.7 s) / OK [ran] [tree b4716d55d501] [world c30dcdb9a4] (2026-11-25T16:20:50Z)
- (audit edge) `self: in-process + subprocess hook tests; lane-only scope keeps main-checkout one-at-a-time runs gated by their own check` → cwd outside a lane or no drive env → allowed (tested) [tree b4716d55d501] (2026-11-25T16:20:50Z)
- (audit self) `self: in-process + subprocess hook tests; lane-only scope keeps main-checkout one-at-a-time runs gated by their own check` → no findings [tree b4716d55d501] (2026-11-25T16:20:50Z)
- (audit edge) `self: in-process + subprocess hook tests; lane-only scope keeps main-checkout one-at-a-time runs gated by their own check` → cwd outside a lane or no drive env → allowed (tested) [tree b4716d55d501] (2026-11-25T16:21:12Z)
- (audit self) `self: in-process + subprocess hook tests; lane-only scope keeps main-checkout one-at-a-time runs gated by their own check` → no findings [tree b4716d55d501] (2026-11-25T16:21:12Z)
## Log
- 2026-11-25T16:14:32Z created
- 2026-11-25T16:14:34Z focused
- 2026-11-25T16:14:34Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T16:21:18Z affected tests waived: new branch only fires with FOREMAN_DRIVE_TASK set and a lane cwd, which no test outside test_builder_wide_check sets; the next train's full gate covers the rest
- 2026-11-25T16:21:22Z done
- 2026-11-25T16:21:28Z committed a7556a15b (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-3177 [PERFORMANCE M, deferred, 3 steps] Test runs oversubscribe the machine: each run.py starts 16 workers regardless of load,…
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Files touched
- plugin/tests/test_builder_wide_check.py
- plugin/lib/sampo/hooks.py
