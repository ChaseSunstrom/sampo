---
id: T-4458
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T09:10:47Z
updated: 2026-11-12T16:54:32Z
base: 132d868443976defd89a1fb6ed11db91e4235d75
base_tree: 19d3ff50d6e178beb041337437006d394b2702a8
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-12T09:10:57Z
plan0_scope: []
accepted_at: 1794499289.6
lane_stop: merged 2026-11-12T16:33:45Z
verified: strong
lane_verified: d57cfc9f81699231806202e3a3b3c887ac69bb59
---
# FIX: sampo code's read of a path that does not exist answers 'is not a regular file', as for a device: on sec-team-files (pilot1d) the model misspelt cabinet/api_shares.py by one letter, took the answer for an unreadable file and planned around never reading it. A missing path says so and names the nearest files
## Raw request
> FIX: sampo code's read of a path that does not exist answers 'is not a regular file', as for a device: on sec-team-files (pilot1d) the model misspelt cabinet/api_shares.py by one letter, took the answer for an unreadable file and planned around never reading it. A missing path says so and names the nearest files
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] read of a missing path answers 'no such file', names the closest existing paths (same folder first), and never the not-a-regular-file text — verify with `python3 plugin/tests/run.py test_smith_survey -k missing_path`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_code
2. [x] the read's answer for a missing path
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_survey -k missing_path` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: MissingPath 0s; cpu 0.8 s) / OK [ran] [tree 1986faf68161] [world c30dcdb9a4] (2026-11-12T09:12:05Z)
- (step 2) `python3 plugin/tests/run.py test_smith_survey -k missing_path` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: MissingPath 0s; cpu 0.8 s) / OK [ran] [tree 1986faf68161] [world c30dcdb9a4] (2026-11-12T09:12:07Z)
- (audit edge) `read the three answers of read for a path: missing (near names or none), a real pipe, a folder` → missing says so and offers only close names; a pipe keeps its text; folders unchanged [tree 1986faf68161] (2026-11-12T09:12:08Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_profile test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_f test_round_i test_run test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_settings_power test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_lib test_smith_parse test_smith_record test_smith_small test_smith_survey test_smith_think test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 124 · not run class: test_round_f.RoundF / run.py: stopped at its deadline [ran] [tree 1986faf68161] [world c30dcdb9a4] (2026-11-12T11:55:49Z)
- (audit intent) `read Run.near and the read action's missing-path text; reran test_left_out and test_smith_survey in the lane after the fix (green)` → a read of a missing path says no such file and names up to four near files; nothing else changed [tree b9b0a058fef3] (2026-11-12T14:58:09Z)
- (audit edge) `read the hint's bounds` → no near name gives no guess; the hint is cut at four and marked as a guess, not a list; a fifo is named as not a regular file [tree b9b0a058fef3] (2026-11-12T14:58:09Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_bench_hooks test_board_verbs test_breaker test_cli test_contract test_core test_diff_gates test_doctor test_ecosystem test_exam test_foresight test_headroom test_hooks test_lanes test_left_out test_models test_perf_bench test_prove test_redefinitions test_rename_aliases test_rename_scan test_robustness test_round_f test_run test_sandbox test_scout test_smith_survey test_suite_hygiene test_sync test_unattended && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 10 tests in 12.3s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 8.7 s); 14 more green in the cache / OK [ran] [tree b9b0a058fef3] [world c30dcdb9a4] (2026-11-12T16:01:29Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_survey -k missing_path` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: MissingPath 0s; cpu 0.9 s) / OK [ran] [tree f3f67312e634] [world c30dcdb9a4] (2026-11-12T16:34:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip be8155c91)` → as recorded before the merge, after lane tip be8155c91 [tree f3f67312e634] (2026-11-12T16:34:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip be8155c91)` → as recorded before the merge, after lane tip be8155c91 [tree f3f67312e634] (2026-11-12T16:34:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip be8155c91)` → as recorded before the merge, after lane tip be8155c91 [tree f3f67312e634] (2026-11-12T16:34:00Z)
## Log
- 2026-11-12T09:10:47Z created
- 2026-11-12T09:10:54Z lane: ~/.claude/foreman.lanes/T-4458 on foreman/T-4458
- 2026-11-12T09:10:57Z focused
- 2026-11-12T09:10:57Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-12T09:12:09Z check started on 3cf8f2926 (pid 3743650, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4458.log)
- 2026-11-12T09:12:09Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T11:55:50Z check started on 3cf8f2926 (pid 256998, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4458.log)
- 2026-11-12T11:55:50Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T14:58:09Z check started on be8155c91 (pid 4137029, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4458.log)
- 2026-11-12T14:58:10Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T15:05:28Z check on 3cf8f2926 discarded: the lane tip moved; sampo lane accept T-4458 checks the new one
- 2026-11-12T16:01:29Z check green on be8155c91
- 2026-11-12T16:33:45Z merged foreman/T-4458 in merge train
- 2026-11-12T16:34:12Z done
- 2026-11-12T16:34:22Z committed fc998c129 (1 file)
- 2026-11-12T16:34:26Z lane removed: ~/.claude/foreman.lanes/T-4458
- 2026-11-12T16:54:32Z verified: the full suite is green on df79399fb, which contains d57cfc9f8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4426 [FIX M, done, 3 steps] FIX: sampo code leaves a project worse than it found it: an edit that makes a file… — lesson: A run's own edits can break the project silen…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4425 [FEATURE M, done, 3 steps] FEATURE: sampo code grounds before it plans and keeps the project's own tests green: on… — lesson: A new model call placed before an ol…
- decision 2026-11-05: [check: python3 plugin/tests/run.py test_exam] A run whose answers all carry a setup error (a missing key, an unreachable model) is reported as not …
## Regression test
plugin/tests/test_smith_survey.py MissingPath; written before the change but first run after it (the old answer is the literal text its first test refuses)
## Close fields
CHANGELOG: sampo code's read of a path that does not exist now answers 'no such file' and names the nearest existing files; it used to answer as for a pipe or device, which a model took for a file it could not read.
TITLE: sampo code's read names a missing path as missing
LESSON: An error text written for one cause and returned for another teaches the reader the wrong fact; a model acts on the words. Each refusal's condition should be the one its text names.
## Lessons
- An error text written for one cause and returned for another teaches the reader the wrong fact; a model acts on the words. Each refusal's condition should be the one its text names.
