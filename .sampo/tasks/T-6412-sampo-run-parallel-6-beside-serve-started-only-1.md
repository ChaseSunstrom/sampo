---
id: T-6412
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, changelog.d/]
depends_on: []
source: discovered
created: 2026-11-25T14:25:29Z
updated: 2026-11-25T15:01:18Z
asked: derived
base: 5c50013040dfd8fdeaec7219ae5d076e1f9e837c
base_tree: e92166ea0f159e2909d9c8d4f74d4b78be42b34d
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-25T14:50:54Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, changelog.d]
review_tree: 3ba8e5ec2714
changes_asked: af48d9faecb3079a6
changes_asked_at: 2026-11-25T14:59:06Z
changes_asked_tree: 3ba8e5ec2714
ptier: small
ptier_why: M, 2 file(s), 37 changed lines, linked tests
verified: strong
unproven: [meaning]
---
# Sampo run --parallel 6 beside serve started only 1 lane (T-5501) while more S/M scoped…
## Raw request
> FIX: sampo run --parallel 6 beside serve started only 1 lane (T-5501) while more S/M scoped tasks were queued, and T-5501 ended uncommitted after 2 recoveries; find why the pool filled 1 of 6 and why the lane exits without a commit. Related T-6410, T-6409.
## Interpretation
Reading 1 (taken): the pool filled 1 of 6 because the lane it started, T-5501, scopes whole folders (plugin/lib/sampo, plugin/tests, plugin/skills, docs/map): its footprint overlaps every queued task's scope, so _batch passes every candidate over until it ends (measured 2026-11-25: 263 lane-eligible tasks queued, 1 lane running for 29 min).
Reading 2 (ruled out): the pool cap or host load kept the slots empty. The run log shows no "lanes at once" cap line and no load deferral, and _pool_cap is 6.
T-5501's repeated uncommitted exits are a separate cause; the runner already blocks a task after 2 recoveries, so it is out of scope here.
## Assumptions (confidence)
## Acceptance criteria
- [x] a task scoping a whole big folder no longer holds the rolling pool's other slots while narrow tasks wait — verify with `python3 plugin/tests/run.py test_parallel -k wide_scope`
## Non-goals
## Approach (options → choice → why)
1) Wide tasks last: in the rolling pool, a task whose scope names a big folder (more than WIDE_ENTRIES entries) starts only when no lane is running and nothing narrow fits; a wide task passed over never holds its place against narrow ones. Likely outcome: the pool fills with narrow tasks; wide ones run alone at a quiet moment.
2) use what exists: lane max / --parallel already cap width; nothing narrows a wide scope. fails if: a wide lane still blocks every slot, the cause stays.
3) do less: refuse to queue folder-wide scopes at planning. fails if: 26+ existing tasks keep their wide scopes and still block; planners need folder scopes for renames.
4) Hunk-level conflict prediction (git merge-tree on lane tips) instead of scope overlap. likely outcome: better packing, but a lane has no tip at start; a larger design (captured separately if needed).
Choice 1 (80%): smallest change at the cause, keeps the old one-task batch path untouched, and a wide task still runs.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, plugin/tests/test_lanes.py, plugin/lib/sampo/big.py, plugin/tests/test_lane_train.py.
## Execution prompt
## Steps
1. [x] WideScope test red, then _batch starts wide tasks last and alone
## Resume here
<!-- auto -->
- 2026-11-25T14:51:41Z step 1/1: WideScope test red, then _batch starts wide tasks last and alone
- git: foreman/build; 0 uncommitted
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_parallel -k wide_scope` → ✗ exit 1 · run.py: no test matches test_parallel with -k wide_scope (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 00a14cd8d17d] [world c30dcdb9a4] (2026-11-25T14:53:12Z)
- `python3 plugin/tests/run.py test_parallel -k wide_scope` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Parallel 0s; cpu 1.2 s) / FAILED (1 classes: test_parallel.Parallel) [ran] [tree 00a14cd8d17d] [world c30dcdb9a4] (2026-11-25T14:53:12Z)
- `python3 plugin/tests/run.py test_parallel -k wide_scope` → ✗ exit 1 · run.py: no test matches test_parallel with -k wide_scope (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 00a14cd8d17d] [world c30dcdb9a4] (2026-11-25T14:53:41Z)
- `python3 plugin/tests/run.py test_parallel -k wide_scope` → ✗ exit 1 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Parallel 0s; cpu 1.1 s) / FAILED (1 classes: test_parallel.Parallel) [ran] [tree 00a14cd8d17d] [world c30dcdb9a4] (2026-11-25T14:53:41Z)
- `python3 plugin/tests/run.py test_parallel -k wide_scope` → ✗ exit 1 · Ran 1 tests in 6.0s (1 jobs, 16 at a time; slowest: Parallel 0s; cpu 5.3 s) / FAILED (1 classes: test_parallel.Parallel) (start tree + this task's tests) [ran] [tree 3ba8e5ec2714] [world c30dcdb9a4] (2026-11-25T14:54:32Z)
- `python3 plugin/tests/run.py test_parallel -k wide_scope` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Parallel 1s; cpu 1.5 s) / OK [ran] [tree 3ba8e5ec2714] [world c30dcdb9a4] (2026-11-25T14:54:32Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_serve` → exit 0 · Ran 91 tests in 69.7s (64 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 15s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 9s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 9s; cpu 106.8 s; waited 44 s of 70 s wall for a slot (63%), 429 s summed over jobs) / OK [ran] [tree 3ba8e5ec2714] [world c30dcdb9a4] (2026-11-25T14:55:46Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k wide_scope` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Parallel 1s; cpu 1.4 s) / OK [ran] [tree 95d46a8933cf] [world c30dcdb9a4] (2026-11-25T14:59:29Z)
- (audit intent) `one fm-reviewer pass (intent, adversary)` → wide-last fix traced; starvation by a narrow stream captured T-6419; uncommitted-exit half folded into T-5501's follow-ups [tree 95d46a8933cf] (2026-11-25T14:59:29Z)
- (audit adversary) `one fm-reviewer pass (intent, adversary)` → no sink; NUL-byte scope ValueError now caught [tree 95d46a8933cf] (2026-11-25T14:59:29Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_serve` → exit 0 · Ran 74 tests in 75.1s (60 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 15s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 9s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 9s; cpu 105.6 s; waited 55 s of 75 s wall for a slot (74%), 512 s summed over jobs); 17 more green in the cache / OK [ran] [tree 95d46a8933cf] [world c30dcdb9a4] (2026-11-25T15:00:58Z)
- (audit intent) `one fm-reviewer pass (intent, adversary)` → wide-last fix traced; starvation by a narrow stream captured T-6419; uncommitted-exit half folded into T-5501's follow-ups [tree 95d46a8933cf] (2026-11-25T15:01:03Z)
- (audit adversary) `one fm-reviewer pass (intent, adversary)` → no sink; NUL-byte scope ValueError now caught [tree 95d46a8933cf] (2026-11-25T15:01:03Z)
## Log
- 2026-11-25T14:25:29Z created
- 2026-11-25T14:50:48Z planned: it has criteria and steps
- 2026-11-25T14:50:49Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'changelog.d']
- 2026-11-25T14:50:54Z focused
- 2026-11-25T14:50:54Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-25T14:52:50Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_parallel.py', 'changelog.d/']
- 2026-11-25T14:52:58Z criterion 1 verify: `python3 plugin/tests/run.py test_serve -k WideScope` → `python3 plugin/tests/run.py test_parallel -k wide_scope`
- 2026-11-25T15:01:07Z affected tests waived: the change is _batch's pick in serve.py only; its callers' modules test_parallel and test_serve ran green after the last edit; the next train's full gate covers the rest
- 2026-11-25T15:01:10Z done
- 2026-11-25T15:01:18Z committed cdcc089b6 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3294 [FEATURE M, done, 2 steps] Batch spawn, headless: sampo run --parallel N is a rolling pool up to lane max, not batches of 3 with fully disjoint scopes — lesson: A…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-5501 [CLEAN M, active, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- decision 2026-11-16: [costly] T-4789: kept 'reproduce first' over the rival read's divisor fixes: the one sample of the slot folder showed no waiters while the run idled…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Why not caught
no pool test had a folder-wide scope beside narrow ones; test_wide_scope_never_holds_the_pool now does
## Files touched
- plugin/tests/test_parallel.py
- plugin/lib/sampo/serve.py
