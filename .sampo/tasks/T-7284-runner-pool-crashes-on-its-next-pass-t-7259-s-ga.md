---
id: T-7284
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T10:05:46Z
updated: 2026-11-27T10:08:25Z
asked: derived
base: 109c7febbafdfeed63ee32bc36f7b2fb3f2451e1
base_tree: 8f054e29415af90fb31e402994d8caf9f92d3e89
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T10:05:50Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# Runner pool crashes on its next pass: T-7259's gapped bool overwrites T-7148's gapped dict in _run_pool
## Raw request
> Runner pool crashes on its next pass: T-7259's gapped bool overwrites T-7148's gapped dict in _run_pool
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_serve PlanGate, RefusedStartBlocks and PlanHeadsRun pass (they fail with AttributeError: 'bool' object has no attribute 'items') — verify with `python3 plugin/tests/run.py test_serve -k PlanGate -k RefusedStartBlocks -k PlanHeadsRun`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] rename the T-7053/T-7259 bool in _run_pool to lane_gap so gapped stays the T-7148 dict
## Resume here
## Docs impact
none: internal rename
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanGate -k RefusedStartBlocks -k PlanHeadsRun` → exit 0 · Ran 9 tests in 18.7s (9 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s; cpu 20.6 s; waited 14 s of 19 s wall for a slot (74%), 63 s summed over jobs) / OK [ran] [tree 9cb2ee1959a2] [world c30dcdb9a4] (2026-11-27T10:06:51Z)
- `python3 plugin/tests/run.py test_serve -k PlanGate -k PlanHeadsRun` → ✗ exit 1 · Ran 6 tests in 17.2s (6 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, PlanHe … _the_lane_start_takes 3s; cpu 15.3 s) / FAILED (4 classes: test_serve.PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads, test_serve.PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run, test_serve.PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends, test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) (start tree + this task's tests) [ran] [tree 9cb2ee1959a2] [world c30dcdb9a4] (2026-11-27T10:07:24Z)
- `python3 plugin/tests/run.py test_serve -k PlanGate -k PlanHeadsRun` → exit 0 · Ran 6 tests in 8.3s (6 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s; cpu 13.7 s) / OK [ran] [tree 9cb2ee1959a2] [world c30dcdb9a4] (2026-11-27T10:07:24Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate -k RefusedStartBlocks -k PlanHeadsRun` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T10:06:51Z [ran] [tree 9cb2ee1959a2] [world c30dcdb9a4] (2026-11-27T10:07:46Z)
- (audit edge) `self: read _run_pool end to end; gapped is the T-7148 dict at every other use (setdefault, pop, membership, _replan_due); only the T-7053/T-7259 bool reused the name, now lane_gap; no other function's local named gapped is touched (cmd_run's own bool at 1991 is a separate scope)` → a head with a plan gap beside serve off now hits setdefault on the dict, not on a bool (PlanGate covers it) [tree 9cb2ee1959a2] (2026-11-27T10:07:46Z)
- (audit self) `self: read _run_pool end to end; gapped is the T-7148 dict at every other use (setdefault, pop, membership, _replan_due); only the T-7053/T-7259 bool reused the name, now lane_gap; no other function's local named gapped is touched (cmd_run's own bool at 1991 is a separate scope)` → no findings [tree 9cb2ee1959a2] (2026-11-27T10:07:46Z)
- (audit edge) `self: read _run_pool end to end; gapped is the T-7148 dict at every other use (setdefault, pop, membership, _replan_due); only the T-7053/T-7259 bool reused the name, now lane_gap; cmd_run's own bool at 1991 is a separate scope` → a head with a plan gap beside serve off now hits setdefault on the dict, not on a bool (PlanGate covers it) [tree 9cb2ee1959a2] (2026-11-27T10:08:05Z)
- (audit self) `self: read _run_pool end to end; gapped is the T-7148 dict at every other use (setdefault, pop, membership, _replan_due); only the T-7053/T-7259 bool reused the name, now lane_gap; cmd_run's own bool at 1991 is a separate scope` → no findings [tree 9cb2ee1959a2] (2026-11-27T10:08:05Z)
## Log
- 2026-11-27T10:05:46Z created
- 2026-11-27T10:05:50Z focused
- 2026-11-27T10:05:50Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T10:08:10Z affected tests waived: a two-line local rename inside _run_pool; test_serve (its only caller's tests, all 55 classes) ran green in the T-7188 lane with the same change, and the live runner crashes on its next pass without i
- 2026-11-27T10:08:14Z done
- 2026-11-27T10:08:25Z committed db29d0bb2 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4285 [FIX S, done, 2 steps] FIX: sampo check's gate loop overwrites its own environment: cli.py:5521 sets env =… — lesson: A loop variable reused for a second meaning …
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- decision 2026-11-27: A gapped head is skipped in _run_pool when no serve is running, so cmd_run cannot re-pick it forever
- T-6551 [FEATURE M, done, 2 steps] The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~2…
- similar finished tasks took 1–2 steps
## Why not caught
56bab48f6 went onto trunk after T-7148's merge without test_serve run on the combined tree; PlanGate and PlanHeadsRun catch it in 20 s
## Lessons
- two lanes green alone can share a local name in one long loop: a merge that touches the same function needs that function's tests run on the merged tree
## Files touched
- plugin/lib/sampo/serve.py
