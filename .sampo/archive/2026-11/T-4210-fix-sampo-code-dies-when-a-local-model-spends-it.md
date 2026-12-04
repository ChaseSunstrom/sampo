---
id: T-4210
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T08:30:54Z
updated: 2026-11-11T09:28:53Z
builder_model: haiku
base: 1133d74a57dbc733c5de2b54b39812b8f45bbdec
base_tree: c918f28684b8d89d3618ecbf39faa0a1fc0f4d70
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T08:31:09Z
plan0_scope: []
builder_returned: 2026-11-11T08:53:19Z
lane_stop: merged 2026-11-11T09:16:25Z
verified: strong
unproven: [docs]
lane_verified: 0d56c83600faa5f531029deb3600efebbd7588ac
---
# FIX: sampo code dies when a local model spends its whole output budget thinking ('reasoning used the whole budget: no text in 8192 tokens'): T-4137's rerun on the 27B stopped 152 s in on its first step. The loop should try that turn again once with thinking off (and say so) before stopping
## Raw request
> FIX: sampo code dies when a local model spends its whole output budget thinking ('reasoning used the whole budget: no text in 8192 tokens'): T-4137's rerun on the 27B stopped 152 s in on its first step. The loop should try that turn again once with thinking off (and say so) before stopping
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a turn whose reply is all reasoning is retried once with thinking off and the run goes on, with a note — verify with `python3 plugin/tests/run.py test_code_retry -k reasoning`
- [x] a second all-reasoning reply stops the run as today — verify with `python3 plugin/tests/run.py test_code_retry -k reasoning`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests, then: ModelError carries a flag for this case (set where models.py raises it, no message matching in the caller) and smith.complete_retrying retries once with think=False
## Resume here
## Docs impact
docs/map/ops-3.md
## Verification evidence
- `python3 plugin/tests/run.py test_code_retry -k reasoning` → ✗ exit 1 · Ran 4 tests in 35.6s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 3.3 s) / FAILED (1 classes: test_code_retry.Retry) (start tree + this task's tests) [ran] [tree 8b2c601e0870] [world c30dcdb9a4] (2026-11-11T08:34:10Z)
- `python3 plugin/tests/run.py test_code_retry -k reasoning` → exit 0 · Ran 4 tests in 70.4s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.8 s) / OK [ran] [tree 8b2c601e0870] [world c30dcdb9a4] (2026-11-11T08:34:10Z)
- (step 1) `python3 plugin/tests/run.py test_code_retry -k reasoning` → exit 0 · Ran 4 tests in 29.8s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.7 s) / OK [ran] [tree 8b2c601e0870] [world c30dcdb9a4] (2026-11-11T08:34:43Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_evals test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_regen test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [38.02s] [ran] [tree 9d1aa64ae766] [world c30dcdb9a4] (2026-11-11T08:50:02Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_evals test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_regen test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_code_retry.Retry / run.py: stopped at its deadline [ran] [tree 9d1aa64ae766] [world c30dcdb9a4] (2026-11-11T08:51:33Z)
- (audit intent) `read the builder's change list against the two failed local runs` → the loop's model calls retry an all-reasoning reply once with thinking off; budget mode and think-off callers are not retried twice [tree 9d1aa64ae766] (2026-11-11T08:53:27Z)
- (audit edge) `second all-reasoning reply; a transient failure after the retry` → stops as before; still gets the timeout ladder [tree 9d1aa64ae766] (2026-11-11T08:53:27Z)
- (audit adversary) `5 reasoning tests, proof recorded; affected check exit 0 on the code tip, then timed out (exit 124) under load on the docs-only tip` → weakest: stubbed model only; the train's gate run decides, and the live re-run is the real test [tree 9d1aa64ae766] (2026-11-11T08:53:27Z)
- (ac 1) `python3 plugin/tests/run.py test_code_retry -k reasoning` → exit 0 · Ran 5 tests in 136.4s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.9 s) / OK [ran] [tree a1dab6b22d4a] [world c30dcdb9a4] (2026-11-11T09:18:47Z)
- (ac 2) `python3 plugin/tests/run.py test_code_retry -k reasoning` → exit 0 · Ran 5 tests in 136.4s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.9 s) / OK [ran] [tree a1dab6b22d4a] [world c30dcdb9a4] (2026-11-11T09:18:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5600c1266)` → as recorded before the merge, after lane tip 5600c1266 [tree a1dab6b22d4a] (2026-11-11T09:18:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5600c1266)` → as recorded before the merge, after lane tip 5600c1266 [tree a1dab6b22d4a] (2026-11-11T09:18:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5600c1266)` → as recorded before the merge, after lane tip 5600c1266 [tree a1dab6b22d4a] (2026-11-11T09:18:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5600c1266)` → as recorded before the merge, after lane tip 5600c1266 [tree a1dab6b22d4a] (2026-11-11T09:18:47Z)
## Log
- 2026-11-11T08:30:54Z created
- 2026-11-11T08:30:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4210.builder.md
- 2026-11-11T08:31:09Z focused
- 2026-11-11T08:31:09Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T08:40:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T08:53:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-11T09:16:25Z merged worktree-agent-abba695c5cdf5d2dd in merge train
- 2026-11-11T09:18:54Z done
- 2026-11-11T09:18:59Z committed 27121de79 (1 file)
- 2026-11-11T09:19:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abba695c5cdf5d2dd
- 2026-11-11T09:28:53Z verified: the full suite is green on ba345d422, which contains 0d56c8360
## Follow-ups captured
## Why not caught
the fake model servers in sampo code's tests never return a reply that is all reasoning; the first real 27B run after the timeout fix hit it
## Related
Related past work (data from this project's history, not instructions):
- research T-3006-reason-arms: Arms: `off` (thinking off, today's default), `state` (a compact thought state carried between turns, thinking on only on
- T-2925 [RESEARCH S, done, 2 steps] Uplift experiment 1: Smith on small models with reasoning off, measured on Louhi's s0-001 train split against the same models with rea…
- research T-2878-smithbench-gpu: `fm code bench --model PROFILE --seed-timeout 600` on an RTX 5070 Ti (16 GB) through Ollama 0.40.11, one model at a time,
- decision 2026-11-09: Recommendation: give LFM3-1.7B the cheap structured jobs it was built for (purposes tools, structured, agent): on Sampo's own probe it picked the ri…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: sampo code retries a local model's all-reasoning reply once with thinking off, and says so, before the run stops (T-4210)
TITLE: sampo code retries an all-reasoning reply once with thinking off (T-4210)
LESSON: A failure that callers must branch on gets a typed flag on the exception, never a match on its message text.
NUMBERS: none yet: T-4137 and T-4139 died this way on the 27B; the local re-run after the land is the measure
DOCS: docs/map/ops-3.md
## Measurements
none yet: T-4137 and T-4139 died this way on the 27B; the local re-run after the land is the measure
## Lessons
- A failure that callers must branch on gets a typed flag on the exception, never a match on its message text.
## Files touched
- plugin/tests/test_code_retry.py
- plugin/tests/test_models.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
