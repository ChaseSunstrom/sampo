---
id: T-4511
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-12T18:31:37Z
updated: 2026-11-14T08:38:44Z
builder_model: haiku
base: 00da74bc4f87b704ed210b70957808e9a3cef5f7
base_tree: 2cdfc6ae9a34f7a53515b615aadfbc11a60f64b3
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-12T22:19:45Z
plan0_scope: []
builder_returned: 2026-11-13T03:43:57Z
lane_stop: refused 2026-11-13T07:52:57Z
postmerge_red: test_code.Review, test_drive_plan_left.DrivePlanLeft, test_sampo_spelling.Spelling
postmerge_sha: b58282bb51851d1f3f790514270a27c2f99c0551
---
# FIX: 20 of the 23 'piped gate' refusals on the JARVIS box in 38 hours were builders…
## Raw request
> FIX: 20 of the 23 'piped gate' refusals on the JARVIS box in 38 hours were builders piping sampo check --evidence through tail: the builder's brief and agent text do not show the command without the pipe, so each builder learns it by a refusal. Put the unpiped form in what sampo lane brief prints, and have the refusal's own text carry the exact command to run. CONTEXT: ~/.cache/claude-ops/steer-analysis/r2/blocks.jsonl
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] what sampo lane brief prints shows the gate command unpiped with the reason in one line, and the piped-gate refusal's text gives the exact command to run instead (the same command with the pipe removed) — verify with `python3 plugin/tests/run.py test_piped_gate_hint`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_piped_gate_hint.py: the builder brief text holds the unpiped form; the refusal for 'sampo check --evidence T-1 --step 1 2>&1 | tail -8' names 'sampo check --evidence T-1 --step 1' as the command to run; then the two text changes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_piped_gate_hint` → ✗ exit 1 · Ran 2 tests in 5.6s (2 jobs, 8 at a time; slowest: BriefShowsTheUnpipedGate 1s, RefusalNamesTheCommand 0s; cpu 3.3 s) / FAILED (2 classes: test_piped_gate_hint.BriefShowsTheUnpipedGate, test_piped_gat [ran] [tree 2bdb7ba1bd1c] [world c30dcdb9a4] (2026-11-12T22:21:18Z)
- (ac 1) `python3 plugin/tests/run.py test_piped_gate_hint` → exit 0 · Ran 2 tests in 7.7s (2 jobs, 8 at a time; slowest: BriefShowsTheUnpipedGate 0s, RefusalNamesTheCommand 0s; cpu 3.8 s) / OK [ran] [tree c6343d223593] [world c30dcdb9a4] (2026-11-12T22:21:44Z)
- (step 1) `python3 plugin/tests/run.py test_piped_gate_hint` → exit 0 · Ran 2 tests in 7.7s (2 jobs, 8 at a time; slowest: BriefShowsTheUnpipedGate 0s, RefusalNamesTheCommand 0s; cpu 3.8 s) / OK [ran] [tree c6343d223593] [world c30dcdb9a4] (2026-11-12T22:21:44Z)
- (step 1) `python3 plugin/tests/run.py test_piped_gate_hint` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 2 more green in the cache / OK [ran] [tree c6343d223593] [world c30dcdb9a4] (2026-11-12T22:21:51Z)
- (audit intent) `read the diff against the 23 piped-gate refusals on the box` → the refusal now ends with the same command with the pipe and its 2>&1 removed; the builder contract carries the unpiped form with its reason [tree c6343d223593] (2026-11-12T22:44:36Z)
- (audit edge) `read the span arithmetic for quoted pipes, leading separators and multi-line commands` → quotes are masked at their own length so the span indexes the raw command; a quoted | stays; only the first piped gate of a chain is named [tree c6343d223593] (2026-11-12T22:44:36Z)
- (audit adversary) `asked whether the echoed command can carry anything new` → it echoes the agent's own command text back to the same agent; nothing is run from it [tree c6343d223593] (2026-11-12T22:44:36Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_fast_equiv test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_lib_hostile test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_piped_gate_hint test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_quiet test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_site_sections test_skillroute test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_lib test_smith_look test_smith_parse test_smith_small test_smith_survey test_smith_unproven test_smith_verify test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 124 · not run class: test_round_f.RoundF / run.py: stopped at its deadline [ran] [tree c6343d223593] [world c30dcdb9a4] (2026-11-13T00:26:32Z)
- (audit intent) `read the merge of trunk at tip 32a017acb and the builder contract text` → both the unpiped-gate line and trunk's WHY-NOT-CAUGHT line are present; the task's own change is unchanged at 25b19a6fd [tree df84b596fe99] (2026-11-13T03:53:43Z)
- (audit edge) `read the refusal text for a chain of gates and quoted pipes` → quoted pipes are masked; only the first gate of a chain is named (noted by the builder) [tree df84b596fe99] (2026-11-13T03:53:44Z)
- (audit adversary) `asked whether the hint can suggest a command that does something else` → it is the same command with the pipe tail removed, never run by the hook [tree df84b596fe99] (2026-11-13T03:53:45Z)
- (audit intent) `read the merge of trunk at tip 32a017acb and the builder contract text` → both the unpiped-gate line and trunk's WHY-NOT-CAUGHT line are present; the task's own change is unchanged at 25b19a6fd [tree efd8c2798f89] (2026-11-13T04:54:07Z)
- (audit edge) `read the refusal text for a chain of gates and quoted pipes` → quoted pipes are masked; only the first gate of a chain is named (noted by the builder) [tree efd8c2798f89] (2026-11-13T04:54:08Z)
- (audit adversary) `asked whether the hint can suggest a command that does something else` → it is the same command with the pipe tail removed, never run by the hook [tree efd8c2798f89] (2026-11-13T04:54:08Z)
## Log
- 2026-11-12T18:31:37Z created
- 2026-11-12T22:17:51Z planned: it has criteria and steps
- 2026-11-12T22:17:51Z set status=planned
- 2026-11-12T22:17:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4511.builder.md
- 2026-11-12T22:19:45Z focused
- 2026-11-12T22:19:45Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-12T22:35:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-12T22:44:37Z check started on 25b19a6fd (pid 2512842, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4511.log)
- 2026-11-12T22:44:37Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T00:26:33Z check started on 25b19a6fd (pid 163484, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4511.log)
- 2026-11-13T00:26:33Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T03:43:58Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-13T07:00:44Z merged worktree-agent-a41334bb9681e9044 in merge train
- 2026-11-13T07:52:57Z red after merge: test_code.Review, test_drive_plan_left.DrivePlanLeft, test_sampo_spelling.Spelling; b58282bb5 reverted (reached by: plugin/agents/fm-builder.md, plugin/lib/sampo/hooks.py, plugin/tests/test_piped_gate_hint.py)
- 2026-11-13T16:55:22Z dropped: replaced by T-4553, which landed in 2e1ade8da on 2026-11-13 after the verify reverted this one
- 2026-11-14T08:38:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a41334bb9681e9044
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4154 [FIX M, planned, 9 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable…
- T-3776 [FIX M, done, 1 steps] The piped-gate refusal treats 'sampo check add ... | tail -1' as a gate run: registering… — lesson: A refusal keyed on a command word must …
- decision 2026-10-31: [cites: user steer 2026-10-31: run the remaining independent missions in parallel lanes] Parallel Missions 5-8 (user steer 2026-10-31): fm lane refu…
- similar past tasks were M: consider --tier M
- the similar finished task took 1 steps
## Close fields
CHANGELOG: Piped sampo check refusals name the same command unpiped, and builder briefs give the reason for the no-pipe rule in one line (T-4511)
TITLE: Piped-gate refusal names the unpiped command (T-4511)
LESSON: A refusal or brief that forbids a form must also show the allowed form, with its reason, where the builder reads it.
NUMBERS: JARVIS box, 38 h to 2026-11-12: 23 of 146 refusals were a piped gate.
DOCS: none: the change is in the builder contract text and the refusal message only
