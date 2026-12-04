---
id: T-4132
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-10T17:15:14Z
updated: 2026-11-11T08:56:35Z
base: 5ec7adb4b046d628e7d6498356c95f4d37c2b307
base_tree: 594d1ad84089ff6777cdd803901f1d27ff41c720
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T05:22:37Z
plan0_scope: []
lane_stop: merged 2026-11-11T07:07:37Z
lane_verified: 01506bdbafd35be544a8e211c9f2d302c9f3c609
verified: strong
---
# FIX: a bare `sampo pause` (no on/off) pauses every project: run as a status check on the…
## Raw request
> FIX: a bare `sampo pause` (no on/off) pauses every project: run as a status check on the JARVIS box 2026-11-10, it stopped that session mid-queue until lifted; with no argument it should print the pause state and change nothing
## Interpretation
Reading 1 (taken): `sampo pause` with no argument prints the pause state (this project, every project, since when, by whom) and changes nothing; pausing needs `sampo pause on` (this project) or `--now`/`--all` as today. Reading 2 (ruled out): keep bare pause pausing and add `pause status`: the bare form was typed as a status check and stopped another session mid-queue (2026-11-10), and a destructive default is the defect.
A complete version has: bare form reports and exits 0; `on`/`off`/`--now` unchanged; the rules file and command docs that say 'stop everything now → sampo pause --now' still hold; anything that called bare `sampo pause` to pause (hooks, skills, docs, tests) is moved to `pause on`; --json for the report.
## Assumptions (confidence)
## Acceptance criteria
- [x] a bare sampo pause reports and changes nothing — verify with `python3 plugin/tests/run.py test_panic -k bare`
- [x] pause suites stay green — verify with `python3 plugin/tests/run.py test_paused`
## Non-goals
## Approach (options → choice → why)
1) Bare = report; fails if: a script relied on bare pause to pause, so grep the plugin, docs and skills and move them.
2) Keep pausing but ask for confirmation; fails if: nothing can answer a prompt in a headless run.
3) use what exists: the paused-state reader behind sampo status / test_paused; likely outcome: the report reuses it.
4) do less: only a warning line when bare; fails if: the session is still stopped.
Choice: 1 with 3 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: bare pause changes no state and prints it
2. [x] implement; move callers and docs to `pause on`
3. [x] test_paused green
## Resume here
## Docs impact
none: the verb's help line carries it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_paused -k bare` → ✗ exit 1 · run.py: no test matches test_paused with -k bare [ran] [tree d737165db7d1] [world c30dcdb9a4] (2026-11-11T05:22:43Z)
- (ac 2) `python3 plugin/tests/run.py test_paused` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 3 more green in the cache / OK [ran] [tree d737165db7d1] [world c30dcdb9a4] (2026-11-11T05:22:45Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_tbench test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_compact test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 216 tests across 9 files. [40.47s] [ran] [tree 6746b17947d4] [world c30dcdb9a4] (2026-11-11T06:14:58Z)
- (audit intent) `the request: a bare pause must only report` → bare prints state and changes nothing (test_bare_pause_only_reports); pause on pauses; --now alone still pauses hard as the rules' 'stop everything now' line says [tree 6746b17947d4] (2026-11-11T06:15:08Z)
- (audit edge) `who relied on the bare verb` → five tests and one stubbed session moved to pause on; live.py already passes on/off; no doc or skill names the bare verb to pause [tree 6746b17947d4] (2026-11-11T06:15:08Z)
- (audit adversary) `could the change let an agent lift or dodge a pause` → pause off path and its guard refusal untouched (test still asserts deny); bare reads only [tree 6746b17947d4] (2026-11-11T06:15:08Z)
- `python3 plugin/tests/run.py test_panic -k bare` → ✗ exit 1 · Ran 1 tests in 67.6s (1 jobs, 16 at a time; slowest: Panic 0s; cpu 3.5 s) / FAILED (1 classes: test_panic.Panic) (start tree + this task's tests) [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:29:50Z)
- `python3 plugin/tests/run.py test_panic -k bare` → exit 0 · Ran 1 tests in 12.8s (1 jobs, 16 at a time; slowest: Panic 0s; cpu 0.7 s) / OK [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:29:50Z)
- (ac 1) `python3 plugin/tests/run.py test_panic -k bare` → exit 0 · reused: the same command passed on this tree and world at 2026-11-11T07:29:50Z [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:30:38Z)
- (ac 2) `python3 plugin/tests/run.py test_paused` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.6 s); 7 more green in the cache / OK [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:30:38Z)
- (step 1) `python3 plugin/tests/run.py test_panic test_hooks` → exit 0 · Ran 188 tests in 36.4s (150 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 4s, NoTaskGateQueue 4s, SessionStart.test_budget_holds_with_large_queue 4s; cpu 87 [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:30:38Z)
- (step 2) `python3 plugin/tests/run.py test_panic test_hooks` → exit 0 · Ran 188 tests in 36.4s (150 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 4s, NoTaskGateQueue 4s, SessionStart.test_budget_holds_with_large_queue 4s; cpu 87 [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:30:38Z)
- (step 3) `python3 plugin/tests/run.py test_panic test_hooks` → exit 0 · Ran 188 tests in 36.4s (150 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 4s, NoTaskGateQueue 4s, SessionStart.test_budget_holds_with_large_queue 4s; cpu 87 [ran] [tree dab0948b9f2c] [world c30dcdb9a4] (2026-11-11T07:30:38Z)
- (audit adversary) `read the merged diff; a bare pause now only reports; proved red on the start tree, green now; landed in the train's gate run` → pause off by an agent stays refused; nothing in the change lifts or dodges a pause [tree dab0948b9f2c] (2026-11-11T07:30:38Z)
- (audit self) `read the merged diff; a bare pause now only reports; proved red on the start tree, green now; landed in the train's gate run` → no findings [tree dab0948b9f2c] (2026-11-11T07:30:38Z)
## Log
- 2026-11-10T17:15:14Z created
- 2026-11-11T05:02:57Z planned: it has criteria and steps
- 2026-11-11T05:22:27Z lane: ~/.claude/foreman.lanes/T-4132 on foreman/T-4132
- 2026-11-11T05:22:37Z focused
- 2026-11-11T05:22:37Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T05:57:01Z criterion 1 verify: `python3 plugin/tests/run.py test_paused -k bare` → `python3 plugin/tests/run.py test_panic -k bare`
- 2026-11-11T07:07:37Z merged foreman/T-4132 in merge train
- 2026-11-11T07:10:18Z verified: the full suite is green on 987465c5a, which contains 01506bdba
- 2026-11-11T07:11:50Z land: close refused: T-4132 not finished, nothing ran:; no red→green proof: sampo task prove T-4132 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4132 --run "<test cmd>", both times), or say why there is none (sampo task set T-4132 --section "Regression test" --text "none: <why>"); its lane is kept @ 01786ef40f0e 56b1c6d1f 18965a01a01f
- 2026-11-11T07:30:48Z done
- 2026-11-11T08:56:35Z lane removed: ~/.claude/foreman.lanes/T-4132
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4016 [FIX S, done, 1 steps] GitLab box disk: the JARVIS project's package registry holds about 24 GB and grows 1-2… — lesson: a CI artefact store needs a retention rul…
- T-4154 [FIX M, planned, 9 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- decision 2026-10-23: [reverses: Pause the feature backlog] Reverse the backlog pause: keep working the feature inbox in the main thread (no subagents), pausing only near…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: A bare sampo pause only reports whether Sampo is paused; sampo pause on pauses every project, and sampo pause --now still stops everything (T-4132).
TITLE: A bare sampo pause only reports (T-4132)
LESSON: A verb typed to look at a state must never change it: the argument that changes state has no default.
NUMBERS: none: behaviour fix
DOCS: none: the verb's help line carries it
WHY-NOT-CAUGHT: every pause test called the bare verb to pause, so the default was the tested path; no test asked what a reader of the state would type.
## Measurements
none: behaviour fix
## Lessons
- A verb typed to look at a state must never change it: the argument that changes state has no default.
## Files touched
- plugin/tests/test_hooks.py
- plugin/tests/test_panic.py
