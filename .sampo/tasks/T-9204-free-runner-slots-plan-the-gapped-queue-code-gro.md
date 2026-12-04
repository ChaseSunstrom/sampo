---
id: T-9204
type: FEATURE
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_run_slots.py, plugin/tests/test_run.py]
depends_on: []
source: discovered
created: 2026-12-01T03:21:21Z
updated: 2026-12-03T20:40:35Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_run_slots, python3 plugin/tests/run.py test_slots, python3 plugin/tests/run.py test_queue_preview]
builder_model: sonnet
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-01T18:08:51Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_run_slots.py]
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (969) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-12-03T07:54:37Z
review_tree: ad5ceb890ec7
changes_asked: a86ca05b42d9f07ed
changes_asked_tree: 2db0fc73905a
deferred_to: T-9637
deferred_tree: fd8dc10014d1
ptier: normal
ptier_why: claimed M; 248 changed lines
pilot_outcome: exception
pilot_reason: the self-change gate holds it: the self-change gate couldn't run (TimeoutExpired: Command '['git', '-C', '~/.claude/foreman', '-c', 'core.fsmonitor=false', '-c', 'core.hooksPath=/dev/null', 'cat-file', '--batch']' timed out after 1…)
pilot_done_for: 2026-12-03T07:54:37Z
pilot_done_tip: 08dbcaa7e709718c2e5b500ffd6838277580370c
pilot_done_at: 2026-12-03T08:25:10Z
run_kept: ~/.claude/foreman.lanes/T-9204
recoveries: [run_unfinished@2026-12-02T17:15:38Z, stalled@2026-12-03T04:43:47Z]
lane_branch: worktree-wf_6a811390-c96-37
builder_resumed: 2026-12-03T05:54:16Z
pilot_exc_tip: 08dbcaa7e709718c2e5b500ffd6838277580370c
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T08:25:10Z
builder_returned: 2026-12-03T07:54:37Z
returned_tip: 08dbcaa7e709718c2e5b500ffd6838277580370c
verify_gaps: []
builder: 2026-12-03T07:21:52Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_6a811390-c96-37
pilot_started: 1796284170
resolves: [uncommitted@2026-12-03T07:49:32Z, uncommitted@2026-12-03T07:51:54Z]
lane_started: 2026-12-03T07:50:09Z
lane_passed: {"tree": "ad5ceb890ec75aa3af4e801075142129c308afb2", "cmds": ["python3 plugin/tests/run.py test_serve -k plan_workers", "python3 plugin/tests/run.py test_serve -k plan_workers_parity", "python3 plugin/tests/run.py test_serve -k plan_workers_tally"]}
dead_ask_said: 08dbcaa7e709718c2e5b500ffd6838277580370c
reviewed_tip: 0e1fe76b7556054f60bea14698a5cdcc394514a9
accepted_tip: 0e1fe76b7556054f60bea14698a5cdcc394514a9
accepted_at: 1796330435.8
lane_stop: refused 2026-12-03T13:45:19Z
lane_stop_tip: 08dbcaa7e709718c2e5b500ffd6838277580370c
---
# Free runner slots plan the gapped queue: code-grounded planning workers fill plan gaps and scopes in idle slots
## Raw request
> Free runner slots plan the gapped queue: code-grounded planning workers fill plan gaps and scopes in idle slots
## Interpretation
Reading 1: the whole task, all three steps, so the three criteria pass once planning workers fill idle slots, the tally names them, and the parity path runs on any harness. Reading 2: only step 1, the red fixtures, with the worker and tally left for later tasks. Reading 1 holds: the criteria verify the full feature, and step 1 is the first actionable item within the same task, not a separate task.
## Assumptions (confidence)
## Acceptance criteria
- [ ] With slots free and no startable head, the runner spends up to the free slot count on planning workers, one task each in queue order (plan-gap and no-scope heads first, then captured tasks that hold queued tasks as deps): each a headless session with read-only tools that grounds the plan in code and writes it through sampo task plan --file and its scope through task set scope+=; a plan the gates still refuse escalates once to the next model; never a slot a startable task needs — verify with `python3 plugin/tests/run.py test_serve -k plan_workers`
- [ ] Planning workers count against the run's budget and slots, end with the run, and the idle tally names them (N slot(s) planning) beside the held reasons — verify with `python3 plugin/tests/run.py test_serve -k plan_workers_tally`
- [ ] The same planning worker runs under sampo code and headless runs on any harness (no Claude Code-only path) — verify with `python3 plugin/tests/run.py test_serve -k plan_workers_parity`
- [ ] merged with foreman/build, the runner's Run class stays green (the 13:23 train parked this lane on test_serve.Run red) — verify with `python3 plugin/tests/run.py test_serve -k Run`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse _fill_plans' plan_file writer and the lane worker's headless launcher in serve.py, adding a read-only tool profile and a single escalation to the next model on refusal. fails if: the lane launcher hard-codes Claude Code-only tools or session paths, so the parity criterion cannot pass without an adapter. 2. build a separate planning launcher in serve.py: likely outcome: it duplicates the lane launcher, drifts from it, and doubles the test surface. 3. do less: fill only plan-gap heads and skip no-scope heads and captured tasks that hold queued deps: likely outcome: the first criterion's queue-order clause fails, though the most common idle case is covered. 4. run planning as a detached background process outside the run's budget and slots: fails if: it breaks the criterion that planning workers count against the budget and end with the run. Choice 1 (75%): the brief names both pieces to reuse, and reuse is the only option that keeps the parity criterion true by construction. The main uncertainty is whether the lane launcher is harness-neutral; step 1 should confirm that by reading it. The criteria also use the test_serve runner, which is not among the repository's listed verify runners, so confirm it exists before relying on the gate.
## Risks and rollback
Risk: planning workers take slots or budget a startable task needs, or a bad plan from a weak model lets a wrong task start; guard: workers fill only slots left after startable heads, the plan still passes plan_gaps before any start, and they end with the run. Risk: two workers plan the same task; guard: one task per worker under the queue lock. Rollback: revert the merge commit; the run falls back to today's one-call planning pass.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Red first: fixtures for idle slots with gapped heads, the tally and the parity path
2. [x] Planning worker launch in serve.py's slot fill, reusing _fill_plans' plan_file writer and the lane worker's headless launcher; escalation after a refused plan
3. [x] Tally, budget and run-end; measure slots filled per hour before and after on the live run
## Resume here
<!-- auto -->
- 2026-12-01T20:50:14Z step 1/3: Red first: fixtures for idle slots with gapped heads, the tally and the parity path
- git: foreman/T-9204; 3 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_run_slots.py, plugin/tests/test_serve.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers [ran] [world c30dcdb9a4] (2026-12-01T17:37:54Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_tally [ran] [world c30dcdb9a4] (2026-12-01T17:37:54Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_parity [ran] [world c30dcdb9a4] (2026-12-01T17:37:54Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers [ran] [world c30dcdb9a4] (2026-12-01T18:05:24Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_tally [ran] [world c30dcdb9a4] (2026-12-01T18:05:24Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_parity [ran] [world c30dcdb9a4] (2026-12-01T18:05:24Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → ✗ exit 1 · Ran 8 tests in 12.9s (1 jobs, 14 at a time; slowest: PlanWorkers 2s; cpu 7.0 s) / FAILED (1 classes: test_serve.PlanWorkers) [ran] [tree e18614da85a2] [world c30dcdb9a4] (2026-12-01T18:14:54Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 8 tests in 13.5s (1 jobs, 14 at a time; slowest: PlanWorkers 12s; cpu 8.8 s) / OK [ran] [tree 68ca76ee8a68] [world c30dcdb9a4] (2026-12-01T18:20:45Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 8 tests in 13.5s (1 jobs, 14 at a time; slowest: PlanWorkers 12s; cpu 8.8 s) / OK [ran] [tree 68ca76ee8a68] [world c30dcdb9a4] [rewound] (2026-12-01T18:20:45Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 2 tests in 6.7s (1 jobs, 14 at a time; slowest: PlanWorkers 5s; cpu 3.6 s) / OK [ran] [tree 68ca76ee8a68] [world c30dcdb9a4] (2026-12-01T18:20:56Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 2 tests in 6.7s (1 jobs, 14 at a time; slowest: PlanWorkers 5s; cpu 3.6 s) / OK [ran] [tree 68ca76ee8a68] [world c30dcdb9a4] [rewound] (2026-12-01T18:20:56Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 14 at a time; slowest: PlanWorkers 2s; cpu 2.5 s) / OK [ran] [tree 68ca76ee8a68] [world c30dcdb9a4] (2026-12-01T18:21:02Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 14 at a time; slowest: PlanWorkers 2s; cpu 2.5 s) / OK [ran] [tree 68ca76ee8a68] [world c30dcdb9a4] [rewound] (2026-12-01T18:21:02Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 8 tests in 25.3s (8 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_never_take_the_slot_a_startable_task_needs 6s, PlanWorkers.test_plan_workers_tally_the_run_ends_after_its_planning_worker 3s, PlanWorkers.test_plan_workers_tally_names_the_slots_planning 3s; cpu 10.1 s; waited 20 s of 25 s wall for a slot (79%), 96 s summed over jobs) / OK [ran] [tree 5fe47df8b4c7] [world c30dcdb9a4] (2026-12-01T18:40:22Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 8 tests in 22.8s (8 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_never_take_the_slot_a_startable_task_needs 4s, PlanWorkers.test_plan_workers_tally_names_the_slots_planning 3s, PlanWorkers.test_plan_workers_tally_the_run_ends_after_its_planning_worker 3s; cpu 10.3 s; waited 19 s of 23 s wall for a slot (85%), 55 s summed over jobs) / OK [ran] [tree 5fe47df8b4c77d61340b980257d0bfaa3e879dbc] [world c30dcdb9a4] (2026-12-01T18:42:10Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 2 tests in 4.7s (2 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_tally_names_the_slots_planning 3s, PlanWorkers.test_plan_workers_tally_the_run_ends_after_its_planning_worker 2s; cpu 3.7 s) / OK [ran] [tree 5fe47df8b4c77d61340b980257d0bfaa3e879dbc] [world c30dcdb9a4] (2026-12-01T18:42:10Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → exit 0 · Ran 2 tests in 4.0s (2 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_parity_a_run_on_another_harness_plans_the_gap_too 2s, PlanWorkers.test_plan_workers_parity_the_worker_command_is_the_same_on_every_harness 0s; cpu 2.7 s) / OK [ran] [tree 5fe47df8b4c77d61340b980257d0bfaa3e879dbc] [world c30dcdb9a4] (2026-12-01T18:42:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5fe47df8b4c7] (2026-12-01T18:44:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fd8dc10014d1] (2026-12-01T18:47:01Z)
- (audit intent) `fm audit run (findings deferred to T-9637)` → ok [tree fd8dc10014d1] (2026-12-01T18:47:02Z)
- (audit edge) `fm audit run (findings deferred to T-9637)` → ok [tree fd8dc10014d1] (2026-12-01T18:47:03Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers [ran] [world c30dcdb9a4] (2026-12-01T19:32:58Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_tally [ran] [world c30dcdb9a4] (2026-12-01T19:32:58Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_parity [ran] [world c30dcdb9a4] (2026-12-01T19:32:58Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → ✗ exit 1 · Ran 5 tests in 6.7s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 1s, PlanWorkers.tes … _workers_take_the_free_slots_one_task_each_in_queue_order, test_serve.PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse, test_serve.PlanWorkers.test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons, test_serve.PlanWorkers.test_plan_workers_count_against_the_budget_and_are_not_started_past_it, test_serve.PlanWorkers.test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task) [ran] [tree 7e2b530fe799] [world c30dcdb9a4] (2026-12-01T20:19:03Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k plan_workers 2>&1 | tail -60` → ✗ exit 1 · Ran 5 tests in 37.8s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 6s, PlanWorkers.test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons 5s, PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse 5s; cpu 13.9 s; waited 15 s of 38 s wall for a slot (40%), 34 s summed over jobs) / FAILED (1 classes: test_serve.PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order) [ran] [tree 44c56c917a94] [world c30dcdb9a4] (2026-12-01T20:22:47Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 5 tests in 23.7s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 10s, PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse 7s, PlanWorkers.test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task 5s; cpu 13.8 s; waited 15 s of 24 s wall for a slot (64%), 35 s summed over jobs) / OK [ran] [tree d869156fb942] [world c30dcdb9a4] (2026-12-01T20:24:59Z)
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_serve -k Run 2>&1 | tail -4` → exit 0 · Ran 30 tests in 74.3s (30 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, Run.test_all_projects_works_each_projects_queue_in_turn 4s, Run.test_stall_usd_resets_on_each_close 4s; cpu 52.6 s; waited 71 s of 74 s wall for a slot (95%), 708 s summed over jobs; left free slots to others: a priority run 23 s of 74 s wall) / OK [ran] [tree f0da116c73d2] [world c30dcdb9a4] (2026-12-01T20:29:16Z)
- (step 3) `timeout 900 python3 plugin/tests/run.py test_serve -k Run 2>&1 | tail -4` → exit 0 · Ran 30 tests in 74.3s (30 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, Run.test_all_projects_works_each_projects_queue_in_turn 4s, Run.test_stall_usd_resets_on_each_close 4s; cpu 52.6 s; waited 71 s of 74 s wall for a slot (95%), 708 s summed over jobs; left free slots to others: a priority run 23 s of 74 s wall) / OK [ran] [tree f0da116c73d2] [world c30dcdb9a4] (2026-12-01T20:29:16Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 1 tests in 9.1s (1 jobs, 14 at a time; slowest: PlanWorkers 5s; cpu 3.3 s) / OK [ran] [tree f0da116c73d2] [world c30dcdb9a4] (2026-12-01T20:30:31Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 5 tests in 19.5s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 12s, PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse 6s, PlanWorkers.test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task 6s; cpu 14.8 s; waited 12 s of 19 s wall for a slot (62%), 30 s summed over jobs; left free slots to others: a priority run 1 s of 19 s wall) / OK [ran] [tree 2db0fc73905a] [world c30dcdb9a4] (2026-12-01T20:44:14Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 1 tests in 7.1s (1 jobs, 14 at a time; slowest: PlanWorkers 5s; cpu 3.5 s) / OK [ran] [tree 2db0fc73905a] [world c30dcdb9a4] (2026-12-01T20:44:22Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → ✗ exit 1 · Ran 5 tests in 32.9s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 11s, PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse 6s, PlanWorkers.test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task 6s; cpu 11.6 s; waited 20 s of 33 s wall for a slot (61%), 90 s summed over jobs) / FAILED (1 classes: test_serve.PlanWorkers.test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons) [ran] [tree a6b32504a446] [world c30dcdb9a4] (2026-12-02T01:15:39Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 5 tests in 23.2s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 10s, PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse 5s, PlanWorkers.test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons 5s; cpu 12.8 s; waited 16 s of 23 s wall for a slot (68%), 45 s summed over jobs) / OK [ran] [tree a6b32504a446] [world c30dcdb9a4] (2026-12-02T01:21:08Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 5 tests in 47.8s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 15s, PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse 9s, PlanWorkers.test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons 7s; cpu 18.4 s; waited 18 s of 48 s wall for a slot (38%), 48 s summed over jobs) / OK [ran] [tree 264055362489] [world c30dcdb9a4] (2026-12-03T04:52:50Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → exit 0 · Ran 1 tests in 12.3s (1 jobs, 14 at a time; slowest: PlanWorkers 8s; cpu 3.8 s) / OK [ran] [tree 264055362489] [world c30dcdb9a4] (2026-12-03T04:53:22Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 1 tests in 14.3s (1 jobs, 14 at a time; slowest: PlanWorkers 7s; cpu 3.6 s) / OK [ran] [tree 264055362489] [world c30dcdb9a4] (2026-12-03T04:53:49Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k Run` → exit 0 · Ran 29 tests in 113.0s (29 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 30s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 14s, Run.test_all_projects_works_each_projects_queue_in_turn 12s; cpu 57.8 s; waited 104 s of 113 s wall for a slot (92%), 820 s summed over jobs) / OK [ran] [tree 264055362489] [world c30dcdb9a4] (2026-12-03T04:55:57Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 5 tests in 72.2s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 29s, PlanWorkers.test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons 14s, PlanWorkers.test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task 14s; cpu 15.3 s; waited 20 s of 72 s wall for a slot (28%), 70 s summed over jobs; left free slots to others: a priority run 2 s of 72 s wall) / OK [ran] [tree 26405536248906ffc96f9ea18fe00bb5345195c7] [world c30dcdb9a4] (2026-12-03T05:13:33Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 1 tests in 14.9s (1 jobs, 14 at a time; slowest: PlanWorkers 8s; cpu 3.8 s) / OK [ran] [tree 26405536248906ffc96f9ea18fe00bb5345195c7] [world c30dcdb9a4] (2026-12-03T05:13:33Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → exit 0 · Ran 1 tests in 10.1s (1 jobs, 14 at a time; slowest: PlanWorkers 6s; cpu 3.6 s) / OK [ran] [tree 26405536248906ffc96f9ea18fe00bb5345195c7] [world c30dcdb9a4] (2026-12-03T05:13:33Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k Run` → exit 0 · Ran 29 tests in 344.3s (29 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 13s, PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 10s, Run.test_all_projects_works_each_projects_queue_in_turn 10s; cpu 65.9 s; waited 327 s of 344 s wall for a slot (95%), 2236 s summed over jobs; left free slots to others: a priority run 6 s of 344 s wall) / OK [ran] [tree 26405536248906ffc96f9ea18fe00bb5345195c7] [world c30dcdb9a4] (2026-12-03T05:13:33Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · Ran 5 tests in 50.6s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 25s, PlanWorkers.test_plan_workers_escalate_once_to_the_next_model_when_the_gates_refuse 13s, PlanWorkers.test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task 12s; cpu 15.0 s; waited 20 s of 51 s wall for a slot (40%), 101 s summed over jobs) / OK [ran] [tree 25eecc39ee4e] [world c30dcdb9a4] (2026-12-03T05:16:47Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 1 tests in 39.6s (1 jobs, 14 at a time; slowest: PlanWorkers 11s; cpu 3.8 s; waited 20 s of 40 s wall for a slot (51%), 20 s summed over jobs) / OK [ran] [tree 25eecc39ee4e] [world c30dcdb9a4] (2026-12-03T05:18:39Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → exit 0 · Ran 1 tests in 26.1s (1 jobs, 14 at a time; slowest: PlanWorkers 12s; cpu 3.8 s) / OK [ran] [tree 25eecc39ee4e] [world c30dcdb9a4] (2026-12-03T05:20:16Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k Run` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 85 s [ran] [tree 25eecc39ee4e] [world c30dcdb9a4] (2026-12-03T05:24:07Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → exit 0 · reused: passed on this lane tree before (25eecc39e) [ran] [tree 25eecc39ee4e8c7ae9eefb61a240e1aa628217ab] [world c30dcdb9a4] (2026-12-03T06:04:23Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → exit 0 · Ran 1 tests in 18.8s (1 jobs, 14 at a time; slowest: PlanWorkers 11s; cpu 3.8 s) / OK [ran] [tree 25eecc39ee4e8c7ae9eefb61a240e1aa628217ab] [world c30dcdb9a4] (2026-12-03T06:04:23Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → exit 0 · Ran 1 tests in 17.6s (1 jobs, 14 at a time; slowest: PlanWorkers 11s; cpu 3.7 s) / OK [ran] [tree 25eecc39ee4e8c7ae9eefb61a240e1aa628217ab] [world c30dcdb9a4] (2026-12-03T06:04:23Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k Run` → exit 0 · Ran 29 tests in 552.5s (29 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 27s, PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 20s, Run.test_all_projects_works_each_projects_queue_in_turn 13s; cpu 74.2 s; waited 540 s of 552 s wall for a slot (98%), 4908 s summed over jobs; left free slots to others: a priority run 4 s of 552 s wall) / OK [ran] [tree 25eecc39ee4e8c7ae9eefb61a240e1aa628217ab] [world c30dcdb9a4] (2026-12-03T06:04:23Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a32d8c98ccdfe80e3 && timeout 590 python3 plugin/tests/run.py test_serve -k plan_workers 2>&1 | tail -8` → exit 0 · Ran 5 tests in 37.6s (5 jobs, 14 at a time; slowest: PlanWorkers.test_plan_workers_take_the_free_slots_one_task_each_in_queue_order 18s, PlanWorkers.test_plan_workers_tally_names_the_slots_planning_beside_the_held_reasons 10s, PlanWorkers.test_plan_workers_parity_run_with_no_Claude_Code_environment_scopes_the_task 10s; cpu 13.4 s; waited 20 s of 38 s wall for a slot (54%), 61 s summed over jobs) / OK [ran] [tree 25eecc39ee4e] [world c30dcdb9a4] (2026-12-03T06:07:50Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k plan_workers` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers [ran] [world c30dcdb9a4] (2026-12-03T07:15:54Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k plan_workers_tally` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_tally [ran] [world c30dcdb9a4] (2026-12-03T07:15:54Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k plan_workers_parity` → ✗ exit 1 · run.py: no test matches test_serve with -k plan_workers_parity [ran] [world c30dcdb9a4] (2026-12-03T07:15:54Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k Run` → ✗ exit 124 · not run class: test_serve.Run.test_a_contract_that_is_over_stops_fm_run_starting_tasks / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T07:15:54Z)
- (ac 4) `cd ~/.claude/foreman/.claude/worktrees/wf_6a811390-c96-37 && python3 plugin/tests/run.py test_serve -k Run 2>&1 | tail -6` → exit 0 · Ran 29 tests in 136.7s (9 jobs, 16 at a time; slowest: Run 45s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 10s, BoardRun 5s; cpu 50.4 s; waited 132 s of 137 s wall for a slot (97%), 741 s summed over jobs; left free slots to others: a priority run 4 s of 137 s wall) / OK [ran] [tree ad5ceb890ec7] [world c30dcdb9a4] (2026-12-03T12:47:12Z)
- (audit intent) `builder self-review at tip 08dbcaa7e7; lead check: trunk already merged, criteria re-run in the lane` → plan_workers 5 OK, plan_workers_parity 1 OK, plan_workers_tally 1 OK, test_serve -k Run 29 OK; diff matches the task [tree ad5ceb890ec7] (2026-12-03T12:52:52Z)
- (audit adversary) `builder self-review at tip 08dbcaa7e7; lead check: trunk merged, criteria re-run in the lane` → read the worker launch in serve.py: tools Read,Grep,Glob,Write only (no Bash), Write limited to scratch, WebFetch/WebSearch/mcp/proc reads denied, dontAsk, cwd scratch with repo as add-dir; no guard code touched; no secfindings section [tree ad5ceb890ec7] (2026-12-03T12:52:53Z)
- (audit edge) `builder self-review at tip 08dbcaa7e7; lead check: trunk merged, criteria re-run in the lane` → worker stop bounded (PLAN_STOP_S), single model escalation, budget and slot counting covered by plan_workers tests; Run class 29 OK [tree ad5ceb890ec7] (2026-12-03T12:52:54Z)
- (ac 4) `cd ~/.claude/foreman/.claude/worktrees/wf_6a811390-c96-37 && nice -n 15 python3 plugin/tests/run.py test_serve -k Run 2>&1 | tail -6` → exit 0 · Ran 29 tests in 318.2s (9 jobs, 16 at a time; slowest: Run 33s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, BoardRun 6s; cpu 51.6 s; waited 316 s of 318 s wall for a slot (99%), 1404 s summed over jobs; left free slots to others: a priority run 1 s of 318 s wall) / OK [ran] [tree aba5979d28e1] [world c30dcdb9a4] (2026-12-03T20:19:40Z)
- (audit intent) `builder self-review at tip 08dbcaa7e7; lead check: trunk merged, criteria and repo-shape re-run in the lane at 0e1fe76b75` → plan_workers 5 OK, plan_workers_tally 1 OK, plan_workers_parity 1 OK, test_serve -k Run 29 OK; test_docs test_left_out test_fast_equiv 193 OK; diff matches the task [tree aba5979d28e1] (2026-12-03T20:40:25Z)
- (audit adversary) `builder self-review at tip 08dbcaa7e7; lead check: trunk merged, criteria and repo-shape re-run in the lane at 0e1fe76b75` → read the worker launch in serve.py: tools Read,Grep,Glob,Write only, Write limited to scratch, WebFetch/WebSearch/mcp/proc reads denied, dontAsk, repo only as add-dir; no guard code touched; no secfindings section for T-9204 [tree aba5979d28e1] (2026-12-03T20:40:26Z)
- (audit edge) `builder self-review at tip 08dbcaa7e7; lead check: trunk merged, criteria and repo-shape re-run in the lane at 0e1fe76b75` → stop bounded by PLAN_STOP_S, single model escalation, budget and slot counting covered by plan_workers tests; Run class 29 OK [tree aba5979d28e1] (2026-12-03T20:40:26Z)
## Log
- 2026-12-01T03:21:21Z created
- 2026-12-01T03:22:22Z planning pass: wrote interpretation, approach from one model call
- 2026-12-01T03:22:38Z planning pass: scope plugin/skills/playbooks/references/plan/planner.md, plugin/skills/playbooks/references/ground/code-explorer.md, plugin/skills/intake/references/planning.md, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py, plugin/tests/test_queue_preview.py
- 2026-12-01T03:23:16Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_run_slots.py'], priority=urgent
- 2026-12-01T17:38:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9204.builder.md
- 2026-12-01T18:05:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9204.builder.md
- 2026-12-01T18:08:51Z focused
- 2026-12-01T18:08:51Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-01T18:10:07Z focused
- 2026-12-01T18:48:56Z follow-ups settled: f-32c9bf78 dropped
- 2026-12-01T19:23:49Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.Run)
- 2026-12-01T19:23:49Z land: parked: its merge turns the repo-shape classes red (test_serve.Run)
- 2026-12-01T19:28:56Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8753ce198772276f removed, work kept on worktree-agent-a8753ce198772276f — recovery 1 of 2: red after merge
- 2026-12-01T19:29:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9204.builder.md
- 2026-12-01T19:30:32Z train 6 (13:23) parked this lane: its merge with foreman/build turns test_serve.Run red; merge foreman/build first, run test_serve -k Run, fix the red before anything else
- 2026-12-01T19:33:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9204.builder.md
- 2026-12-01T20:14:20Z lane: ~/.claude/foreman.lanes/T-9204 on foreman/T-9204
- 2026-12-01T20:14:21Z focused
- 2026-12-01T20:14:32Z rewind: the working files (tree b4658b41df5f) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-12-01T20:22:57Z hypothesis: the OSError from the synchronous planning group call (T-0001/T-0002 'planning pass failed (OSError)') is a test-env failure of the one-shot claude stub, not the new planner; planners then skip them for PLAN_RETRY. Rules out: planner code (T-0003 is planned by a worker).
- 2026-12-02T08:13:11Z blocked: T-9204 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-12-01T19:28:56Z (red after merge); attempt 2 at 2026-12-01T21:14:31Z (?); attempt 3 at 2026-12-02T00:31:00Z (?)
- 2026-12-02T08:13:39Z unblocked
- 2026-12-03T04:43:47Z builder stopped: lane ~/.claude/foreman.lanes/T-9204 removed, work kept on foreman/T-9204 — recovery 2 of 2: stalled 15+ min
- 2026-12-03T04:43:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9204.builder.md
- 2026-12-03T04:50:09Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a32d8c98ccdfe80e3: its start point is now this checkout's (was f7ed2c489); work done in the other is not in this diff
- 2026-12-03T04:50:09Z focused
- 2026-12-03T04:50:32Z focused
- 2026-12-03T05:08:46Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_run_slots.py', 'plugin/tests/test_run.py']
- 2026-12-03T05:08:47Z steer (lead, ANDON answer): scope widened to plugin/tests/test_run.py for the one-line HARNESS_ENV entry PLAN_TASK that EnvClassified needs
- 2026-12-03T05:13:43Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-03T05:41:44Z lane pilot: pilot could not run: exit 3: oad is sustained (93.3 over 5 minutes, 16 CPUs); going ahead, with a longer timeout sampo: lock busy: ~/.claude/foreman/state/projects/foreman-4a056f (last known holder: pid 876762, took it 1.8 s ago: hook Stop) (another sampo or hook is writing; retry) Next: s
- 2026-12-03T06:09:11Z lane pilot: the project lock stayed busy while the review was recorded (nothing re-run): rerun the pilot
- 2026-12-03T06:52:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a32d8c98ccdfe80e3 (branch foreman/T-9204, worktree-agent-a32d8c98ccdfe80e3 kept: not merged)
- 2026-12-03T07:21:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9204.builder.md
- 2026-12-03T07:24:27Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_6a811390-c96-37: its start point is now this checkout's (was 6cb83238f); work done in the other is not in this diff
- 2026-12-03T07:24:27Z focused
- 2026-12-03T07:49:35Z focused
- 2026-12-03T07:54:37Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-12-03T08:25:39Z lane pilot: the self-change gate holds it: the self-change gate couldn't run (TimeoutExpired: Command '['git', '-C', '~/.claude/foreman', '-c', 'core.fsmonitor=false', '-c', 'core.hooksPath=/dev/null', 'cat-file', '--batch']' timed out after 1…)
- 2026-12-03T12:52:45Z scope: ANDON.md is the lane's harness-written status file, not part of the diff; no change to it is committed
- 2026-12-03T12:52:55Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: _so, se = pr.communicate(prompt, timeout=PLAN_WORKER_S); plugin/lib/sampo/serve.py: pr.wait(timeout=PLAN_STOP_S) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T13:45:14Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.PlanGate, test_train.ExcuseSitesKnownRed)
- 2026-12-03T13:45:19Z land: parked: its merge turns the repo-shape classes red (test_serve.PlanGate, test_train.ExcuseSitesKnownRed)
- 2026-12-03T20:40:27Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: _so, se = pr.communicate(prompt, timeout=PLAN_WORKER_S); plugin/lib/sampo/serve.py: pr.wait(timeout=PLAN_STOP_S) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [dropped: filed as its own task T-9639: unrelated to T-9204's code] FIX: fm audit prep on a lane the lane pilot already reviewed and accepted (pilot_outcome accepted, accepted_tip = lane tip) still prints the one-reviewer brief, so a returning Agent builder gets a second, duplicate review (T-9204 on 2026-12-01:… (f-32c9bf78 folded) — whole text: audits/T-9204.finding-32c9bf78.md
## Related
Related past work (data from this project's history, not instructions):
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-7060 [FEATURE M, planned, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- decision 2026-10-30: [cites: user steer 2026-10-29: COVERAGE BY GRID, NOT BY LUCK] Genesis standing rule: coverage by grid — coverage.md (fm genesis put): rows = the 13 …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/serve.py, plugin/tests/test_run.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
