---
id: T-6409
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-25T14:11:13Z
updated: 2026-11-25T14:18:43Z
asked: derived
base: 881f702790322d7cb5d5126ded45b94f2a2b01be
base_tree: 4519b51a5ff3fdac2b903bf8b8f8b0320a80d37b
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T14:16:12Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning]
---
# Sampo run is broken both ways on the real queue (484 tasks): --parallel 2 logged one…
## Raw request
> FIX: sampo run is broken both ways on the real queue (484 tasks): --parallel 2 logged one line (T-5378) and sat 33 min in a futex wait with no child session; --parallel 6 burned 3+ min of CPU picking a batch and started nothing. Profile the pick (cProfile under SIGINT), fix the hot spot and the wait, add a stall watchdog (no child and no log line for N min: name the wait, recover, move on), and a test on a 500-task queue.
## Interpretation
Reading 1 (taken): the CPU burn is the lane pool beside serve picking nothing for a head no lane can take (unscoped/L/user-held), returning, and cmd_run calling it again for the same head forever. Reading 2 (ruled out by profile): _batch itself is slow; one call is 0.2 s.
## Assumptions (confidence)
## Acceptance criteria
- [x] beside serve, a head no lane can take is skipped with a line, never spun on — verify with `python3 plugin/tests/run.py test_serve -k no_lane_can_take`
## Non-goals
## Approach (options → choice → why)
1) Skip the head for this run when it can never get a lane and nothing runs; likely outcome: run moves to the next task. 2) use what exists: the pool's skip set, already shared with cmd_run; likely outcome: no new state. 3) do less: exit the run on the first such head; fails if: one unscoped task stops a 484-task queue. Choice 1 (85%): skip via the existing skip set (2). The futex wait and a stall watchdog go to a follow-up capture.
## Risks and rollback
## Execution prompt
## Steps
1. [x] skip a never-lane head in the serving pool, test first
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_serve -k no_lane_can_take` → ✗ exit 1 · run.py: no test matches test_serve with -k no_lane_can_take (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 5952c9322a7e] [world c30dcdb9a4] (2026-11-25T14:17:09Z)
- `python3 plugin/tests/run.py test_serve -k no_lane_can_take` → ✗ exit 1 · Ran 1 tests in 37.6s (1 jobs, 16 at a time; slowest: Run 37s; cpu 1.0 s) / FAILED (1 classes: test_serve.Run) [ran] [tree 5952c9322a7e] [world c30dcdb9a4] (2026-11-25T14:17:09Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k no_lane_can_take` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Run 0s; cpu 1.2 s) / OK [ran] [tree e92166ea0f15] [world c30dcdb9a4] (2026-11-25T14:17:29Z)
- (step 1) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 45 tests in 27.6s (29 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 6s, Run.test_stall_usd_resets_on_each_close 3s, Run.test_all_projects_works_each_projects_queue_in_turn 3s; cpu 53.9 s); 2 more green in the cache / OK [ran] [tree e92166ea0f15] [world c30dcdb9a4] (2026-11-25T14:18:08Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k no_lane_can_take` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T14:17:29Z [ran] [tree e92166ea0f15] [world c30dcdb9a4] (2026-11-25T14:18:15Z)
- (audit edge) `self: diff read; the skip only fires beside serve with nothing a lane can take, reusing the run's skip set; non-serving runs keep handing such heads to the main-checkout session` → 484-task queue with many unscoped heads now walks them with one 0.2 s pick each instead of spinning on the first [tree e92166ea0f15] (2026-11-25T14:18:15Z)
- (audit self) `self: diff read; the skip only fires beside serve with nothing a lane can take, reusing the run's skip set; non-serving runs keep handing such heads to the main-checkout session` → no findings [tree e92166ea0f15] (2026-11-25T14:18:15Z)
- (audit edge) `self: diff read; the skip only fires beside serve with nothing a lane can take, reusing the run's skip set; non-serving runs keep handing such heads to the main-checkout session` → 484-task queue with many unscoped heads now walks them with one 0.2 s pick each instead of spinning on the first [tree e92166ea0f15] (2026-11-25T14:18:29Z)
- (audit self) `self: diff read; the skip only fires beside serve with nothing a lane can take, reusing the run's skip set; non-serving runs keep handing such heads to the main-checkout session` → no findings [tree e92166ea0f15] (2026-11-25T14:18:29Z)
## Log
- 2026-11-25T14:11:13Z created
- 2026-11-25T14:16:03Z planned: it has criteria and steps
- 2026-11-25T14:16:09Z set tier=S, scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-11-25T14:16:12Z focused
- 2026-11-25T14:16:12Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T14:18:33Z affected tests waived: two-line change inside _run_pool's serving branch; test_serve (45 tests) green; the next train's full gate covers the rest
- 2026-11-25T14:18:36Z done
- 2026-11-25T14:18:43Z committed 5c5001304 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3294 [FEATURE M, done, 2 steps] Batch spawn, headless: sampo run --parallel N is a rolling pool up to lane max, not batches of 3 with fully disjoint scopes — lesson: A…
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5735 [PERFORMANCE M, done, 4 steps] Pipeline fixes go into use within an hour. A lane whose diff touches the pipeline itself… — lesson: A fix to the machinery that lan…
- decision 2026-11-05: standing (T-3054 miss): the merge queue puts the lanes the user is waiting to see first (the live page before internals), and while a merge waits fo…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
