---
id: T-4285
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T14:16:15Z
updated: 2026-11-11T16:40:10Z
builder_model: haiku
base: 74a9293b7b8993b308c37bac77821d54cf832b96
base_tree: 3812f58a48b4fd1e1bfe015ece0a3188f9a4bc92
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T14:16:50Z
plan0_scope: []
builder_returned: 2026-11-11T14:29:37Z
lane_stop: merged 2026-11-11T16:38:42Z
verified: strong
unproven: [meaning]
lane_verified: 494c253285d6e004dddc3ad1e29a6d0eaa19e059
---
# FIX: sampo check's gate loop overwrites its own environment: cli.py:5521 sets env =…
## Raw request
> FIX: sampo check's gate loop overwrites its own environment: cli.py:5521 sets env = _skip_env(skip) (FOREMAN_SKIP_TESTS: other open tasks' red-first tests left out), and line 5574 inside the loop does env = failure_class(output) if code else None. From the second gate on the skip list is gone (the gates say 'left out' and then run those tests), and after a gate fails with an environment failure the next gate gets a string as its environment and sampo check crashes (str has no .get). Gates run in failure-odds order, so the test suite is usually not first. Noticed by T-4268's builder.
## Interpretation
Reading 1 (taken): the loop's note variable shadows the gates' environment; give the failure note its own name so every gate gets the skip environment, and prove both effects with tests (a second gate still sees FOREMAN_SKIP_TESTS; a gate after an environment failure runs instead of crashing).
Reading 2 (ruled out): recompute _skip_env(skip) per gate; it hides the shadowing instead of removing it and costs a dict copy per gate.
## Assumptions (confidence)
## Acceptance criteria
- [x] with two gates configured and another open task's red-first test left out, the second gate's environment still carries FOREMAN_SKIP_TESTS; after a first gate fails with an environment failure the second gate runs and sampo check ends without a traceback — verify with `python3 plugin/tests/run.py test_check_paths -k gate_env`
## Non-goals
## Approach (options → choice → why)
1) Rename the loop's failure-class variable (env → env_note) in cli.py's full check loop; fails if: another use of env after the loop expects the note (grep first).
2) Recompute the environment per gate; fails if: the shadowing stays and the next reader repeats it.
3) use what exists: _skip_env, failure_class, test_check_paths.py's FOREMAN_SKIP_TESTS tests (two gates configured with sampo check set or the project's gates) as the model for the new tests; likely outcome: 1.
Choice: 1 (95%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_check_paths.py (names contain gate_env): second gate sees the skip list; a gate after an environment failure runs
2. [x] rename the note variable in the full check loop; grep for other shadowing of env in cli.py's check functions
## Resume here
## Docs impact
none: no behaviour the docs describe changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_check_paths -k gate_env 2>&1 | tail -40` → ✗ exit 1 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 3.4 s) / FAILED (1 classes: test_check_paths.CheckSkip) [ran] [tree 453051450ea0] [world c30dcdb9a4] (2026-11-11T14:17:34Z)
- (step 1) `python3 plugin/tests/run.py test_check_paths -k gate_env` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CheckSkip 1s; cpu 1.3 s) / FAILED (1 classes: test_check_paths.CheckSkip) [ran] [tree 453051450ea0] [world c30dcdb9a4] (2026-11-11T14:17:38Z)
- (step 2) `python3 plugin/tests/run.py test_check_paths -k gate_env` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: CheckSkip 2s; cpu 1.6 s) / OK [ran] [tree 7df687cf2601] [world c30dcdb9a4] (2026-11-11T14:19:54Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_mint test_misses_why test_mission test_models test_models_systemone test_moonshot test_never_ran test_nice_runs test_night test_not_verified test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_budget test_smith_cards test_smith_early_done test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_workflows.CiWorkflows / run.py: stopped at its deadline [ran] [tree 7df687cf2601] [world c30dcdb9a4] (2026-11-11T14:46:02Z)
- (ac 1) `python3 plugin/tests/run.py test_check_paths -k gate_env` → exit 0 · Ran 2 tests in 1.7s (2 jobs, 16 at a time; slowest: CheckSkip.test_gate_env_a_second_gate_still_sees_the_skip_list 1s, CheckSkip.test_gate_env_a_gate_after_an_environment_failure_still_runs 0s; cpu 1. [ran] [tree 7df687cf2601] [world c30dcdb9a4] (2026-11-11T14:46:04Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_mint test_misses_why test_mission test_models test_models_systemone test_moonshot test_never_ran test_nice_runs test_night test_not_verified test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_budget test_smith_cards test_smith_early_done test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [33.92s] [ran] [tree 7df687cf2601] [world c30dcdb9a4] (2026-11-11T15:04:21Z)
- (audit self) `read the three-line diff in cli.py's gate loop (the failure note now lands in env_note, the gates' environment stays env) and both new CheckSkip tests, each red on the start tree and green after; affected check green on 268 test modules at the lane tip` → no finding: the rename touches no other reader of env in _cmd_check, and the second gate now sees the skip list and runs after an environment failure [tree 7df687cf2601] (2026-11-11T15:05:23Z)
- (ac 1) `python3 plugin/tests/run.py test_check_paths -k gate_env` → exit 0 · Ran 2 tests in 1.6s (2 jobs, 16 at a time; slowest: CheckSkip.test_gate_env_a_second_gate_still_sees_the_skip_list 1s, CheckSkip.test_gate_env_a_gate_after_an_environment_failure_still_runs 0s; cpu 1. [ran] [tree f0ca5f2b1d78] [world c30dcdb9a4] (2026-11-11T16:38:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 377457f2c)` → as recorded before the merge, after lane tip 377457f2c [tree f0ca5f2b1d78] (2026-11-11T16:38:49Z)
## Log
- 2026-11-11T14:16:15Z created
- 2026-11-11T14:16:32Z planned: it has criteria and steps
- 2026-11-11T14:16:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4285.builder.md
- 2026-11-11T14:16:50Z focused
- 2026-11-11T14:16:50Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T16:38:42Z merged worktree-agent-aa7e62ce506816d5a in merge train
- 2026-11-11T16:38:58Z done
- 2026-11-11T16:39:03Z committed ad7316499 (1 file)
- 2026-11-11T16:39:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa7e62ce506816d5a
- 2026-11-11T16:40:10Z verified: the full suite is green on 455db70c2, which contains 494c25328
## Follow-ups captured
## Why not caught
The skip-list tests configure one gate, so no test ever ran a second gate; the environment-failure note was added to the loop later under a name the loop already used, and a one-gate test can't see a variable reused for the next pass.
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4137 [FIX S, active, 3 steps] FIX: CI flake: test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench…
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: sampo check's gate loop keeps the gates' environment: every gate after the first still leaves out other tasks' red-first tests, and a gate after an environment failure runs instead of crashing (T-4285)
TITLE: sampo check: the gate loop's failure note no longer overwrites the gates' environment (T-4285)
LESSON: A loop variable reused for a second meaning breaks the next pass, not the current one: a test with one pass can never see it, so loops over gates are tested with two.
NUMBERS: none: a correctness fix; two tests added, both red before it ('str' object has no attribute 'get' at core.py:1283; the second gate ran without the skip list)
DOCS: none: no behaviour the docs describe changed
## Measurements
none: a correctness fix; two tests added, both red before it ('str' object has no attribute 'get' at core.py:1283; the second gate ran without the skip list)
## Lessons
- A loop variable reused for a second meaning breaks the next pass, not the current one: a test with one pass can never see it, so loops over gates are tested with two.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_check_paths.py (names contain gate_env): second gate sees the skip l…
## Files touched
- plugin/tests/test_check_paths.py
- plugin/lib/sampo/cli.py
