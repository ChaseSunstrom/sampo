---
id: T-4427
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T01:21:04Z
updated: 2026-11-12T11:13:24Z
base: 9d8d072cb99ecb04d30a4fce2a6226f81f1c8ca4
base_tree: 53da0c8ba9514bbfc286793c8fd1d18fcd38f4e6
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-12T07:38:33Z
plan0_scope: []
accepted_at: 1794476827.0
lane_stop: merged 2026-11-12T10:04:15Z
verified: strong
unproven: [meaning]
lane_verified: 674880ae090725205eb419636ceb7d2633d7cc72
---
# FIX: sampo code's end-of-run findings call gets no text from the local profile on every…
## Raw request
> FIX: sampo code's end-of-run findings call gets no text from the local profile on every run (hard exam pilot1, 3 of 3: 'no findings: reasoning used the whole budget: no text in 1024 tokens'): the call leaves thinking on with a 1,024-token cap while the run itself has reasoning off; the findings a run reports about its own trouble are lost each time
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the findings call sends thinking off (think=False), so a reasoning-default profile answers within its 1,024 tokens — verify with `python3 plugin/tests/run.py test_exam_smith_findings -k thinking_off`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then think=False in louhi._smith_findings
## Resume here
## Docs impact
none (the call's own comment)
## Verification evidence
- (audit edge) `read the one call: think=False reaches models.complete, which sends it off for OpenAI-shaped profiles and ignores it for others; a model error still leaves the findings empty` → held: 15 findings tests green, the new one red before the change [tree 2b571b35c29d] (2026-11-12T07:39:23Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_core test_doctor test_exam test_exam_smith_findings test_exam_taxonomy test_left_out test_louhi_models test_mint test_models test_redefinitions test_rename_aliases test_rename_scan test_selfgate test_smith_cards test_suite_hygiene test_verifier && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_smith_cards.Harness.test_a_method_is_fixed_by_its_dotted_name_not_a_same_named_module_function · Ran 776 tests in 161.0s (311 jobs, 16 at a time; slowest: KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 95s, LeanKindGateGuardAllow 42s, LeanKindGateRules 40s; [ran] [tree 2b571b35c29d] [world c30dcdb9a4] (2026-11-12T08:08:38Z)
- (audit maintainer) `main reverted T-4388's merge, which this lane was built on: T-4388's restored tip (the revert reverted, its one red test fixed) is merged in, so the lane is main plus T-4388 plus its own work; T-4388 lands first` → held: the lane's own modules were green before this merge; the check on the new tip decides [tree 70007b7ff6f9] (2026-11-12T08:22:48Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_bench_family test_bench_hooks test_board_export test_bookkeeping test_budget test_bus test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_concerns test_concerns_order test_core test_design_sprint test_docs test_doctor test_doctor_fix test_edit_cards test_exam test_exam_smith_findings test_exam_taxonomy test_find test_funcreview test_genesis test_goal test_hooks test_judgment test_knowledge test_land_ship test_lane_accept_audit test_lane_land test_lane_train test_lanes test_learning2 test_left_out test_long test_loop test_louhi_models test_macros test_map test_mcp test_mint test_models test_moonshot test_parallel test_proof test_prove test_prove_lane test_prove_steer test_racemetrics test_readme test_recall test_redefinitions test_rename_aliases test_rename_scan test_resilience test_run test_runtime test_selfcheck test_selfgate test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_smith_cards test_smith_commit_scope test_smith_parse test_smith_small test_smith_survey test_snapshots test_split test_splits test_steer test_steering test_steermeter test_suite_hygiene test_ui_signals test_verifier test_verify_unittest_form test_verifying && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_cli_speed.ForkServer, test_hooks.NoTaskGateKinds · Ran 2811 tests in 253.3s (1750 jobs, 16 at a time; slowest: Rendered 86s, ExamGen.test_exists_parts_and_trigger_scenarios_render_check_and_grade 33s, LeanKindGateHookDelay 30s; cpu 2290.2 s; waited 83 [ran] [tree 70007b7ff6f9] [world c30dcdb9a4] (2026-11-12T08:49:54Z)
- (audit edge) `re-read after merging the trunk's fix for the check's environment (T-4455): the lane's own diff is unchanged; its two red classes were reproduced as that environment fault, green by hand in this lane` → no change to the lane's work; the earlier review stands [tree c3bf3350e737] (2026-11-12T08:56:16Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_smith_findings test_exam_taxonomy test_execution test_find test_finish_proved test_finish_reuse test_finished_lanes_batch test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_mint test_misses_why test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_parse test_smith_small test_smith_survey test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_traces test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 10.8s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 24 more green in the cache / OK [ran] [tree c3bf3350e737] [world c30dcdb9a4] (2026-11-12T09:47:06Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_smith_findings -k thinking_off` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: SmithFindings 0s; cpu 0.7 s) / OK [ran] [tree 524fcb7b8fff] [world c30dcdb9a4] (2026-11-12T10:04:51Z)
- (step 1) `python3 plugin/tests/run.py test_exam_smith_findings -k thinking_off` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: SmithFindings 0s; cpu 0.7 s) / OK [ran] [tree 524fcb7b8fff] [world c30dcdb9a4] (2026-11-12T10:04:51Z)
- (audit edge) `read the merged diff: one keyword on the findings call and its test; the measured cause (thinking spent the 1024-token cap, empty text) is on the task's log` → a profile without thinking takes think=False as a no-op; a cloud profile is unchanged: held [tree 524fcb7b8fff] (2026-11-12T10:04:51Z)
- (audit self) `read the merged diff: one keyword on the findings call and its test; the measured cause (thinking spent the 1024-token cap, empty text) is on the task's log` → no findings [tree 524fcb7b8fff] (2026-11-12T10:04:51Z)
## Log
- 2026-11-12T01:21:04Z created
- 2026-11-12T07:38:15Z lane: ~/.claude/foreman.lanes/T-4427 on foreman/T-4427
- 2026-11-12T07:38:28Z planned: it has criteria and steps
- 2026-11-12T07:38:33Z focused
- 2026-11-12T07:38:33Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-12T07:39:24Z check started on 9934de3d2 (pid 2099614, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4427.log)
- 2026-11-12T07:39:24Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T08:08:38Z its lane's check is red: test_smith_cards.Harness (tip 9934de3d2; no retry until the tip moves)
- 2026-11-12T08:22:50Z check started on 5cf5d642b (pid 2367781, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4427.log)
- 2026-11-12T08:22:50Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T08:49:54Z its lane's check is red: test_cli_speed.ForkServer test_hooks.NoTaskGateKinds (tip 5cf5d642b; no retry until the tip moves)
- 2026-11-12T08:56:17Z check started on 7780fbf57 (pid 1910274, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4427.log)
- 2026-11-12T08:56:17Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T09:47:06Z check green on 7780fbf57
- 2026-11-12T10:04:15Z merged foreman/T-4427 in merge train
- 2026-11-12T10:04:23Z land: close refused: T-4427 not finished, nothing ran:; no red→green proof: sampo task prove T-4427 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4427 --run "<test cmd>", both times), or say why there is none (sampo task set T-4427 --section "Regression test" --text "none: <why>"); its lane is kept @ 4f0839437cd0 7780fbf57 39040fb34273
- 2026-11-12T10:04:42Z lane removed: ~/.claude/foreman.lanes/T-4427
- 2026-11-12T10:04:42Z focused
- 2026-11-12T10:05:05Z done
- 2026-11-12T11:13:24Z verified: the full suite is green on 674880ae0
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4297 [FEATURE M, done, 4 steps] FEATURE: sampo code's default thinking arm for a local profile is off, after T-4290 and… — lesson: A kept decision needs its evidence's…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: the exam's end-of-run findings call is sent with thinking off, so a reasoning-default local profile answers instead of spending its 1,024 tokens thinking (T-4427)
TITLE: the exam's findings call is sent with thinking off
LESSON: A side call added beside a run inherits none of the run's settings: a model call outside the loop names its own thinking mode.
NUMBERS: hard exam: findings empty in every local run before (pilot1 3 of 3, pilot1c 6 of 6)
DOCS: none (the call's own comment)
## Regression test
plugin/tests/test_exam_smith_findings.py test_the_call_is_sent_with_thinking_off: red before the change (the call carried no think=False), green after; seen both ways in the lane
## Measurements
hard exam: findings empty in every local run before (pilot1 3 of 3, pilot1c 6 of 6)
## Lessons
- A side call added beside a run inherits none of the run's settings: a model call outside the loop names its own thinking mode.
## Files touched
- plugin/lib/sampo/louhi.py
- plugin/tests/test_exam_smith_findings.py
