---
id: T-3920
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-08T15:07:52Z
updated: 2026-11-08T20:50:37Z
builder_model: haiku
base: 8cd5af0a94651daef7f7637b85310fb352867f9c
base_tree: cb2ac1283a5c3f6e91c35b1b14b91224be0db6e2
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T15:08:05Z
plan0_scope: []
recoveries: [uncommitted@2026-11-08T15:27:45Z]
builder_returned: 2026-11-08T16:00:55Z
lane_stop: merged 2026-11-08T17:48:11Z
lane_verified: 2907be0561c7af331c67e2b50a1069138e6dc218
verified: strong
unproven: [tui-unshot]
---
# A builder's CHANGELOG/TITLE/DOCS/LESSON/NUMBERS lines never reach its brief's Close fields: fm-builder.md ends every report with a Noticed: line, and lanes.close_fields(tail=True) only reads the field block that ends the message, so the trailing Noticed line empties it (28 tasks filled by hand on 2026-11-08)
## Raw request
> A builder's CHANGELOG/TITLE/DOCS/LESSON/NUMBERS lines never reach its brief's Close fields: fm-builder.md ends every report with a Noticed: line, and lanes.close_fields(tail=True) only reads the field block that ends the message, so the trailing Noticed line empties it (28 tasks filled by hand on 2026-11-08)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a report whose close-field block is followed by a Noticed: line (one line, or Noticed: with bullet lines under it) yields its fields from close_fields(tail=True), while a field line quoted earlier in the report still doesn't — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_lane_land for close_fields(tail=True) on a report ending CHANGELOG..DOCS then Noticed:; skip the trailing Noticed block before the tail scan in lanes.close_fields
## Resume here
## Docs impact
none: the docstring of close_fields already states the tail rule and the new skip is commented inline
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 16.9s (1 jobs, 16 at a time; slowest: CloseFields 1s; cpu 2.8 s) / FAILED (1 classes: test_lane_land.CloseFields) [ran] [tree 76f641dfc6fc] [world 3c28630d6b] (2026-11-08T15:08:46Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed` → exit 0 · Ran 1 tests in 213.9s (1 jobs, 16 at a time; slowest: CloseFields 0s; cpu 0.9 s) / OK [ran] [tree 71f2bfca76a8] [world 3c28630d6b] (2026-11-08T15:14:31Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: CloseFields 0s; cpu 1.8 s) / OK [ran] [tree 71f2bfca76a8] [world 3c28630d6b] (2026-11-08T15:28:10Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: CloseFields 0s; cpu 0.5 s) / OK [ran] [tree 6c3e99e9e29b] [world 3c28630d6b] (2026-11-08T15:28:32Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed` → ✗ exit 1 · Ran 1 tests in 18.8s (1 jobs, 16 at a time; slowest: CloseFields 0s; cpu 0.8 s) / FAILED (1 classes: test_lane_land.CloseFields) [ran] [tree bbb5dcf929da] [world 3c28630d6b] (2026-11-08T15:36:45Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed  # red: skip disabled, FAILED` → exit 0 · Ran 1 tests in 19.3s (1 jobs, 16 at a time; slowest: CloseFields 0s; cpu 0.8 s) / OK [ran] [tree 71f2bfca76a8] [world 3c28630d6b] (2026-11-08T15:37:07Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · test_lanes.BuilderContractOneSource, test_readme_figures.Rendered, test_verification.Vacuous · FAILED (3 classes: test_lanes.BuilderContractOneSource, test_readme_figures.Rendered, test_verification.Vacuous) / run.py: stopped at its deadline [ran] [tree 71f2bfca76a8] [world 3c28630d6b] (2026-11-08T15:38:16Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · test_rename_scan.RenameScan.test_no_fm_only_command_regex, test_hunks.Ablate.test_deadline_reports_not_run, test_hooks.SessionStart.test_a_state_fallback_in_use_is_named, test_panic.Panic.test_pause_now_stops_what_runs_frees_leases_and_writes_a_record, test_hooks.Stop.test_a_paste_block_false_holds_and_variants, test_hooks.Stop.test_a_new_background_set_does_not_offer_the_same_side_task_again, test_lane_train.AffectedGate.test_a_class_green_alone_bisects_with_the_whole_suite_gate, test_lane_train.AffectedGate.test_a_red_base_is_reported_from_its_affected_classes_before_the_full_ga [ran] [tree 71f2bfca76a8] [world 3c28630d6b] (2026-11-08T15:55:09Z)
- (audit self) `read git diff 2907be056^1 2907be056 (lanes.py close_fields tail branch, _NOTICED/_BULLET regexes, test_close_fields_before_noticed...): trailing Noticed line plus bullets/blank lines is trimmed only when nothing else follows it; Noticed:none, bold **Noticed:** with bullets, and a quoted earlier close block still behave as the test pins` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:25Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_fields_before_noticed` → exit 0 · Ran 1 tests in 0.5s (1 jobs, 16 at a time; slowest: CloseFields 0s; cpu 0.4 s) / OK [ran] [tree e7b45374e863] [world 3c28630d6b] (2026-11-08T20:50:23Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 87eb53631)` → as recorded before the merge, after lane tip 87eb53631 [tree e7b45374e863] (2026-11-08T20:50:23Z)
## Log
- 2026-11-08T15:07:52Z created
- 2026-11-08T15:07:55Z set priority=urgent
- 2026-11-08T15:07:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3920.builder.md
- 2026-11-08T15:08:05Z focused
- 2026-11-08T15:08:05Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T15:27:45Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a7429302ed764d228 removed, work kept on worktree-agent-a7429302ed764d228 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-08T15:27:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3920.builder.md
- 2026-11-08T15:28:01Z focused
- 2026-11-08T16:00:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T17:48:11Z merged worktree-agent-abfa94d298934d815 in merge train
- 2026-11-08T17:54:24Z verified: the full suite is green on ba0d43dec, which contains 2907be056
- 2026-11-08T17:55:25Z close-prep: fresh self audit on current tree
- 2026-11-08T20:50:29Z done
- 2026-11-08T20:50:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abfa94d298934d815
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3500 [FEATURE M, done, 4 steps] Sampo lands its own lanes: the builder's return records the changelog line, lesson and numbers, and sampo lane land trains, closes, par…
- T-3001 [FIX S, done, 2 steps] A reply that hands the user a shell block with an irreversible step is held once unless it is a set -euo pipefail script with a check befor…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- decision 2026-11-02: Recommendation: Mission 7 builds four anticipation gaps where Foreman computes what the user will need but it never reaches them (the booked next-re…
## Close fields
CHANGELOG: Close fields are read from a builder's report even when a Noticed: line follows the close block (T-3920).
TITLE: Read a builder's close fields above a trailing Noticed line (T-3920)
LESSON: A parser that reads a report's tail must skip the trailing lines the report template adds, or the fields it meant to read come back empty.
NUMBERS: none: the change is a parser fix; the 28 hand-filled tasks are the only measure and were not re-counted
DOCS: none: the docstring of close_fields already states the tail rule and the new skip is commented inline
## Measurements
none: the change is a parser fix; the 28 hand-filled tasks are the only measure and were not re-counted
## Lessons
- A parser that reads a report's tail must skip the trailing lines the report template adds, or the fields it meant to read come back empty.
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/lanes.py
- ANDON.md
- plugin/hooks/statusline
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/budget.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_ambient.py
- plugin/tests/test_budget.py
- plugin/tests/test_diagnosis.py
- plugin/tests/test_docsdrift.py
- plugin/tests/test_exam.py
- plugin/tests/test_graph.py
- plugin/tests/test_incident.py
- plugin/tests/test_ledger_chain.py
- plugin/tests/test_mint.py
- plugin/tests/test_moons_scale.py
- plugin/tests/test_prove.py
- plugin/tests/test_reaper.py
- plugin/tests/test_showpieces.py
- plugin/tests/test_suite_hygiene.py
- plugin/tests/test_task_ergonomics.py
