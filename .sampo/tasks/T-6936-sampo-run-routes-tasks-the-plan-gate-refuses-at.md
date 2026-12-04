---
id: T-6936
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_plan_gate.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-26T18:09:57Z
updated: 2026-12-03T23:05:52Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_plan_gate.py, python3 -m pytest -q plugin/tests/test_lanepilot.py]
lane: ~/.claude/foreman.lanes/T-6936
lane_branch: foreman/T-6936
base: ef72848001e865a6c369b7c79c4e9645b69ae2bd
base_tree: 9c9d40b95df46181e8b1b0441d8fedc6d1b41b56
lane_born: 2026-12-02T22:43:20Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T22:43:23Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_plan_gate.py]
lane_started: 2026-12-02T22:43:36Z
builder_model: haiku
review_tree: 691449e6b1c9
changes_asked: ace2896de55fd51b2
changes_asked_at: 2026-12-03T00:08:56Z
changes_asked_tree: 59e779514e2a
recoveries: [run_unfinished@2026-12-02T23:43:42Z]
ptier: normal
ptier_why: claimed M; 133 changed lines; no linked test for plugin/lib/sampo/cli.py
verified: strong
reviewed_tip: 7bb399bc9dff7f23624c265c04637974dfed9320
accepted_tip: 7bb399bc9dff7f23624c265c04637974dfed9320
accepted_at: 1796339152.7
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-12-03T00:39:44Z
returned_tip: 7b04bfd7c3460ef03b9c24ef1ea7b0bfb27df8cd
lane_passed: {"tree": "691449e6b1c9e09854b00bdb3d3e23e7eae0ea19", "cmds": ["python3 plugin/tests/run.py test_serve -k PlanGate"]}
lane_stop: refused 2026-12-03T02:25:25Z
lane_stop_tip: 7b04bfd7c3460ef03b9c24ef1ea7b0bfb27df8cd
dead_ask_said: 7bb399bc9dff7f23624c265c04637974dfed9320
---
# sampo run routes tasks the plan gate refuses at focus: the headless worker exits 0 and the task is blocked 'no progress in its lane' (15 runs)
## Raw request
> sampo run routes tasks the plan gate refuses at focus: the headless worker exits 0 and the task is blocked 'no progress in its lane' (15 runs)
## Interpretation
Reading 1 (chosen): the runner picks an M brief whose plan gate has a gap the plan file holds (Approach or Interpretation missing), routes it to a focused worker, the lane start refuses it (start_refused), and the worker exits 0 with no lane progress, so the run blocks it as 'no progress in its lane' (serve.py ~2437) instead of the gate's own reason. The runner already has the fill that would close the gap (serve._fill_entry, _fill_plans, plan_heads at ~1509), but the pick path only reaches it for a head in status planned (_fill_entry returns None for any other status, serve.py ~1293), so a queued M head with the same gap is routed unfilled. Fix: the fill runs for the picked head before routing, and a head the fill still cannot plan is blocked with the gate's own reason, never the no-progress text. Reading 2: the runner keeps the block and only names the missing sections in its message; ruled out as the fix, because the brief's own requirement is that a runner pick reaches a focused worker, and the 15 runs show the block recurs without a plan.
## Assumptions (confidence)
## Acceptance criteria
- [x] a runner pick on an M brief with no Approach or Interpretation reaches a focused worker (the missing sections filled from the brief first), never a 'no progress in its lane' block — verify with `python3 plugin/tests/run.py test_serve -k PlanGate`
## Non-goals
## Approach (options → choice → why)
1) use what exists: serve._fill_plans / plan_heads already write a missing Approach or Interpretation from the brief with one model call, under the gate a lane start runs; the pick path calls it only for a planned head. Route the picked head through that same fill first, so its gate passes before the lane start. Fails if: the fill's entry gate (_fill_entry, status must be planned) also excludes the queued head, so the fill must accept a queued M head too, which changes what the fill may write. Likely outcome: the 15-run symptom stops for an M brief with a fillable gap. 2) do less: keep the gate and the routing unchanged, and change only the block message to name the refused gap. Fails if: the task still never reaches a worker, so the 15-run symptom persists under a clearer message. 3) plan-then-route: when the lane start refuses, call the planner on that one task and route again, instead of blocking it. Fails if: the planner's reply still leaves a gap the gate refuses, and the same block recurs with one more call per run. Choice 1 (80%): option 1, with the fill accepting a queued head whose only gaps are fillable ones (the same rule _fill_entry applies to planned heads). Rejected: options 2 and 3, because each leaves a head that never reaches a worker.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, CHANGELOG.md, plugin/lib/sampo/cli.py; past FIXes T-10000, T-5906, T-5907, T-6188, T-6239.
## Execution prompt
## Steps
1. [x] Red test first: test_serve PlanGate: a queued M brief with no Approach and no Interpretation is picked by the runner; assert the pick fills the gate before routing and no 'no progress in its lane' block is written; today the block is written
2. [x] In plugin/lib/sampo/serve.py, let _fill_entry accept a queued LANE_TIERS head whose only gaps are FILL_FIELDS (today it needs status planned), and call the fill for the picked head before its lane start in the pick path (~2555-2584)
3. [x] Keep the block for a head the fill refuses, but with the gate's own reason from _log_refusal (the start_refused text), never the no-progress text; green test_serve PlanGate
4. [x] Green test_serve and test_plan_gate, and the existing serve pool tests (test_serve -k Pool) to confirm the planned-head path is unchanged
## Resume here
<!-- auto -->
- 2026-12-03T00:08:01Z steps 4/4 done
- git: foreman/T-6936; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py
- failures met: command timed out after 0s
## Docs impact
none: no user doc describes the kept-lane plan gate; the changelog line records it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → ✗ exit 1 · run.py: no test matches test_serve with -k PlanGate [ran] [world c30dcdb9a4] (2026-11-26T19:30:54Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | tail -30` → exit 0 · Ran 6 tests in 35.4s (6 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 7s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 14.5 s; waited 10 s of 35 s wall for a slot (28%), 36 s summed over jobs) / OK [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:45:11Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | tail -30` → exit 0 · Ran 6 tests in 35.4s (6 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 7s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 14.5 s; waited 10 s of 35 s wall for a slot (28%), 36 s summed over jobs) / OK [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T22:45:11Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | tail -60` → ✗ exit 1 · Ran 7 tests in 14.0s (7 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 9.4 s; waited 9 s of 14 s wall for a slot (63%), 40 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_a_queued_M_head_with_no_approach_or_interpretation_is_filled_then_started_never_blocked_as_no_progress) [ran] [tree 0d9c4d45243f] [world c30dcdb9a4] (2026-12-02T22:46:03Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | grep -v "^run.py" | tail -40` → ✗ exit 1 · Ran 7 tests in 13.2s (7 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s, PlanGate.test_a_queued_M_head_with_no_approach_or_interpretation_is_filled_then_started_never_blocked_as_no_progress 2s; cpu 10.5 s; waited 8 s of 13 s wall for a slot (63%), 27 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_a_queued_M_head_with_no_approach_or_interpretation_is_filled_then_started_never_blocked_as_no_progress) [ran] [tree e1b5e490976f] [world c30dcdb9a4] (2026-12-02T22:46:24Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | grep -v "^run.py" | tail -30` → exit 0 · Ran 7 tests in 17.6s (7 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_queued_M_head_with_no_approach_or_interpretation_is_filled_then_started_never_blocked_as_no_progress 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s; cpu 11.2 s; waited 15 s of 18 s wall for a slot (84%), 66 s summed over jobs) / OK [ran] [tree db050be83cf9] [world c30dcdb9a4] (2026-12-02T22:48:06Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | grep -v "^run.py" | tail -30` → exit 0 · Ran 7 tests in 17.6s (7 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_queued_M_head_with_no_approach_or_interpretation_is_filled_then_started_never_blocked_as_no_progress 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s; cpu 11.2 s; waited 15 s of 18 s wall for a slot (84%), 66 s summed over jobs) / OK [ran] [tree db050be83cf9] [world c30dcdb9a4] (2026-12-02T22:48:06Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 8 tests in 6.5s (8 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s; cpu 11.4 s) / OK [ran] [tree ad431c548145] [world c30dcdb9a4] (2026-12-02T23:15:14Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 8 tests in 6.6s (8 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s; cpu 12.1 s) / OK [ran] [tree ad431c548145] [world c30dcdb9a4] (2026-12-02T23:15:26Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 8 tests in 5.6s (8 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s; cpu 11.5 s) / OK [ran] [tree ad431c548145] [world c30dcdb9a4] (2026-12-02T23:15:32Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_plan_gate.py` → exit 0 · ........................                                                 [100%] / 24 passed in 4.01s [ran] [tree ad431c548145] [world c30dcdb9a4] (2026-12-02T23:15:37Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 8 tests in 5.7s (8 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s; cpu 11.8 s) / OK [ran] [tree ad431c548145] [world c30dcdb9a4] (2026-12-02T23:15:51Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 9 tests in 17.7s (9 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 4s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 3s; cpu 14.2 s; waited 15 s of 18 s wall for a slot (86%), 69 s summed over jobs) / OK [ran] [tree 59e779514e2a] [world c30dcdb9a4] (2026-12-02T23:38:23Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 9 tests in 20.3s (9 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 4s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 3s; cpu 14.3 s; waited 18 s of 20 s wall for a slot (87%), 70 s summed over jobs) / OK [ran] [tree 59e779514e2a] [world c30dcdb9a4] (2026-12-02T23:38:45Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 9 tests in 26.0s (9 jobs, 14 at a time; slowest: PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 5s, PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 4s; cpu 15.0 s; waited 20 s of 26 s wall for a slot (78%), 144 s summed over jobs; left free slots to others: a priority run 2 s of 26 s wall) / OK [ran] [tree 59e779514e2a] [world c30dcdb9a4] (2026-12-02T23:39:12Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_plan_gate.py` → exit 0 · ........................                                                 [100%] / 24 passed in 5.93s [ran] [tree 59e779514e2a] [world c30dcdb9a4] (2026-12-02T23:39:20Z)
- `python3 plugin/tests/run.py test_serve -k PlanGate` → ✗ exit 1 · Ran 9 tests in 26.4s (9 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, Plan … t_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 5s; cpu 21.8 s; waited 12 s of 26 s wall for a slot (46%), 59 s summed over jobs) / FAILED (2 classes: test_serve.PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress, test_serve.PlanGate.test_a_kept_lane_of_a_focused_M_task_whose_plan_gap_the_planning_pass_cannot_write_is_blocked_by_the_gate) (start tree + this task's tests) [ran] [tree 59e779514e2a] [world c30dcdb9a4] (2026-12-03T00:05:59Z)
- `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 9 tests in 11.9s (9 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 4s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 4s; cpu 14.4 s; waited 6 s of 12 s wall for a slot (54%), 31 s summed over jobs) / OK [ran] [tree 59e779514e2a] [world c30dcdb9a4] (2026-12-03T00:05:59Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | grep -E "AssertionError|FAILED|^OK|Ran " | head -8` → ✗ exit 1 · Ran 10 tests in 27.2s (10 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 5s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 5s; cpu 15.6 s; waited 19 s of 27 s wall for a slot (69%), 68 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_a_kept_lane_whose_fill_fails_this_run_is_skipped_and_retried_never_blocked) [ran] [tree d347e93e40dc] [world c30dcdb9a4] (2026-12-03T00:09:59Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | grep -E "AssertionError|FAILED|^OK|Ran |failed class" | head -10` → ✗ exit 1 · Ran 10 tests in 27.6s (10 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 5s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s; cpu 13.7 s; waited 20 s of 28 s wall for a slot (73%), 144 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed) [ran] [tree 4d78788af76f] [world c30dcdb9a4] (2026-12-03T00:10:43Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | grep -E "AssertionError|FAILED|^OK|Ran |failed class" | head -10` → ✗ exit 1 · Ran 10 tests in 12.8s (10 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s; cpu 13.2 s; waited 9 s of 13 s wall for a slot (71%), 51 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed) [ran] [tree fd7056262250] [world c30dcdb9a4] (2026-12-03T00:11:03Z)
- `python3 plugin/tests/run.py test_serve -k PlanGate` → ✗ exit 1 · Ran 10 tests in 27.8s (10 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, Pl … h_no_approach_or_interpretation_is_filled_before_it_is_routed 5s; cpu 23.9 s) / FAILED (3 classes: test_serve.PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress, test_serve.PlanGate.test_a_kept_lane_of_a_focused_M_task_whose_plan_gap_the_planning_pass_cannot_write_is_blocked_by_the_gate, test_serve.PlanGate.test_a_kept_lane_whose_fill_fails_this_run_is_skipped_and_retried_never_blocked) (start tree + this task's tests) [ran] [tree f39fc80745d5] [world c30dcdb9a4] (2026-12-03T00:18:23Z)
- `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 10 tests in 14.0s (10 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 4s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 3s; cpu 14.8 s; waited 10 s of 14 s wall for a slot (68%), 46 s summed over jobs) / OK [ran] [tree f39fc80745d5] [world c30dcdb9a4] (2026-12-03T00:18:23Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T00:18:23Z [ran] [tree f39fc80745d5] [world c30dcdb9a4] (2026-12-03T00:18:40Z)
- (audit intent) `One sampo:fm-reviewer pass (intent, adversary, edge) on the pre-fix diff: 1 MEDIUM (a kept lane's transient fill failure blocked the task for good) fixed test-first (test_a_kept_lane_whose_fill_fails_this_run_is_skipped_and_retried_never_blocked: now skipped, retried next run, never blocked); LOW stale snapshot fixed (brief re-read in _resume_gap); edge comment in cli.py corrected. LOW AC1 test coverage gap not fixed: captured as a follow-up (T-8425). Pre-existing HeldStartWaits red on unmodified HEAD: captured (T-8421). Tests: PlanGate 10/10, test_plan_gate 24/24, test_lanepilot 320/320, test_serve 266 run with only HeldStartWaits red (pre-existing).` → a kept lane's gap is filled before its session; a gap a later fill can hold is skipped and retried, a focused or unfillable one is blocked with the gate's reason; reviewer's MEDIUM fixed test-first [tree f39fc80745d5] (2026-12-03T00:18:40Z)
- (audit adversary) `One sampo:fm-reviewer pass (intent, adversary, edge) on the pre-fix diff: 1 MEDIUM (a kept lane's transient fill failure blocked the task for good) fixed test-first (test_a_kept_lane_whose_fill_fails_this_run_is_skipped_and_retried_never_blocked: now skipped, retried next run, never blocked); LOW stale snapshot fixed (brief re-read in _resume_gap); edge comment in cli.py corrected. LOW AC1 test coverage gap not fixed: captured as a follow-up (T-8425). Pre-existing HeldStartWaits red on unmodified HEAD: captured (T-8421). Tests: PlanGate 10/10, test_plan_gate 24/24, test_lanepilot 320/320, test_serve 266 run with only HeldStartWaits red (pre-existing).` → no new destructive sink or shell path; the block reason goes to fm as an argv list (reviewer, pre-fix diff) [tree f39fc80745d5] (2026-12-03T00:18:40Z)
- (audit edge) `One sampo:fm-reviewer pass (intent, adversary, edge) on the pre-fix diff: 1 MEDIUM (a kept lane's transient fill failure blocked the task for good) fixed test-first (test_a_kept_lane_whose_fill_fails_this_run_is_skipped_and_retried_never_blocked: now skipped, retried next run, never blocked); LOW stale snapshot fixed (brief re-read in _resume_gap); edge comment in cli.py corrected. LOW AC1 test coverage gap not fixed: captured as a follow-up (T-8425). Pre-existing HeldStartWaits red on unmodified HEAD: captured (T-8421). Tests: PlanGate 10/10, test_plan_gate 24/24, test_lanepilot 320/320, test_serve 266 run with only HeldStartWaits red (pre-existing).` → _plan_into comment now states the difference from task new --from; the stale-snapshot path re-reads the brief [tree f39fc80745d5] (2026-12-03T00:18:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 691449e6b1c9] (2026-12-03T00:23:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 691449e6b1c9] (2026-12-03T00:23:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 691449e6b1c9] (2026-12-03T00:23:11Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 10 tests in 20.0s (10 jobs, 14 at a time; slowest: PlanGate.test_a_planned_M_head_with_no_approach_or_interpretation_is_filled_before_it_is_routed 4s, PlanGate.test_a_kept_lane_of_a_planned_M_task_with_a_plan_gap_is_filled_before_its_session_never_no_progress 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s; cpu 14.6 s; waited 16 s of 20 s wall for a slot (82%), 85 s summed over jobs) / OK [ran] [tree 691449e6b1c9e09854b00bdb3d3e23e7eae0ea19] [world c30dcdb9a4] (2026-12-03T00:40:06Z)
- (audit intent) `Builder self-review at tip 7bb399bc9d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_serve -k PlanGate: 10 tests OK; diff fills a kept lane's plan gap (_resume_gap) before its session and blocks with the gate's reason, never 'no progress in its lane'; matches the criterion [tree 4b17852165ca] (2026-12-03T23:05:43Z)
- (audit adversary) `Builder self-review at tip 7bb399bc9d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → Read serve.py/cli.py diff: no guard, secret, exec or consent code touched; block call uses fixed argv via _fm with the task id; _plan_into relaxation only for never-focused planned tasks; no secfindings section for T-6936 [tree 4b17852165ca] (2026-12-03T23:05:44Z)
- (audit edge) `Builder self-review at tip 7bb399bc9d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_docs test_left_out test_fast_equiv: 173 tests OK; edges read: stale snapshot re-found, non-planned status returns no gap, a fill that fails this run is skipped and retried, an active task is never held [tree 4b17852165ca] (2026-12-03T23:05:44Z)
## Log
- 2026-11-26T18:09:57Z created
- 2026-11-27T14:13:43Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:13:50Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_plan_gate.py
- 2026-12-02T22:43:20Z lane: ~/.claude/foreman.lanes/T-6936 on foreman/T-6936
- 2026-12-02T22:43:23Z focused
- 2026-12-02T22:43:23Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T22:43:48Z focused
- 2026-12-02T22:51:43Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_plan_gate.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-12-02T22:51:46Z scope widened to serve.py and test_serve.py: the kept-lane resume and the no-progress block are in serve.py (T-6936 review of the runner's pick and resume paths), and the red test is in test_serve.py's PlanGate
- 2026-12-02T22:52:54Z hypothesis: the kept-lane fill is called (fills==1) but its write is refused (fill entry gate or a write check), so the gap stays and the block names it; testing by reading the brief's planning log
- 2026-12-02T23:15:03Z step 1 red (HEAD serve.py): the kept-lane test: the resumed lane's session ran on a plan its focus refuses (planned, exit 2); the planned-M pick test passed already (the pool's plan_heads fills it before routing)
- 2026-12-02T23:15:04Z root cause: _kept_lanes resumes a planned task's kept lane through start(kept) with no plan gate, and a stamped lane_started skips the lane start, so the session's focus is the first gate and refuses; _plan_into refuses any plan write to a lane-bound brief (base), so the fill cannot settle it (fill refused: 'is planned, not captured or planned and never started')
- 2026-12-02T23:15:04Z fix: _resume_gap blocks such a resumed lane with the gate's reason before its session (no worker spent, no fill call); the stuck block names the gate's reason when one holds; deviation from step 2: _fill_entry unchanged, since a lane-bound brief can't take the fill
- 2026-12-02T23:19:29Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_plan_gate.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/cli.py']
- 2026-12-02T23:19:30Z scope: plugin/lib/sampo/cli.py: _plan_into's never-started guard read base as started, so a lane-bound brief never focused could take no fill (the reviewer's intent finding: the criterion asks for the missing sections filled before the pick); changed to core._started, the rule that already tells a stamped-but-never-focused lane from a started one
- 2026-12-02T23:20:16Z hypothesis: the unfocused kept lane's fill is still refused; candidates: _fill_entry's write re-check, the lane-bound _started result, or the criteria check. testing by printing the brief's planning log lines in the test
- 2026-12-02T23:37:59Z pre-existing (fails on HEAD too, checked by swapping HEAD's file in): test_serve.HeldStartWaits.test_a_fresh_start_waits_while_a_pilot_round_holds_its_lane_then_starts; test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process (ps parent is the fixture wrapper, not sampo.train)
- 2026-12-02T23:38:00Z wide run on the fix: test_serve test_parallel test_lane_land test_close_gates test_batch_edit test_plan_gate_reads test_ptier_plan_gate test_lanes: 1528 tests, 2 failures, both pre-existing (above)
- 2026-12-03T00:19:05Z done
- 2026-12-03T00:19:15Z committed 7b04bfd7c3 (4 files)
- 2026-12-03T00:39:44Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T01:29:56Z land: parked: its change lands in plugin/lib/sampo/serve.py::_run_pool (task T-10009 (session 7d3e7fe5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T02:25:22Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T02:25:25Z land: parked: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9177 [FIX M, planned, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hid…
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-9305 [FIX M, done, 5 steps] Runner planning pass rewrites the scope of a task whose plan already set one: T-9304 got… — lesson: A plan's scope is the task's only when …
- decision 2026-12-01: A free slot the synchronous planning pass cannot fill gets a headless planning worker per gapped head (haiku, one escalation to sonnet when the gate…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_plan_gate.py; re-ground the plan against them before editing
## Measurements
none: a gate check on a kept start, not a timed path
## Why not caught
the kept-lane PlanGate tests (test_serve, T-6936) catch it; the AC1 PlanGate test passes on the start tree, its gap is tracked in T-8425
## Lessons
- A resumed lane skips the lane start, so its focus gate runs at the pool, not at the planning pass: check every resume path for the gates its focus applies, and make a gate a transient model failure can trip skip-and-retry, never a permanent block
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/cli.py
