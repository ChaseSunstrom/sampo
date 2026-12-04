---
id: T-4466
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T11:47:38Z
updated: 2026-11-14T00:58:52Z
base: 206ad1e2084848d7b8198349f35053b918a63215
base_tree: f28830e7992f5eec7774e6a83dec47ce0cab0481
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-12T13:06:19Z
plan0_scope: []
lane_stop: conflict 2026-11-12T16:36:39Z
lane_stop_tip: a3cd6db2637462d2e6ee1cb5cea43dfe73f1fe29
accepted_at: 1794504838.0
verified: strong
unproven: [meaning]
---
# FIX: sampo code --planner (cascade) dies before step 1 when the task gate asks for a…
## Raw request
> FIX: sampo code --planner (cascade) dies before step 1 when the task gate asks for a cold rival read: 'fm focus refused the plan: T-0002 isn't planned enough to start: missing a cold rival read (a one-way step (untracked data, T-2342); sampo second rival T-0002)'. Seen cascade1 symptom-invoice-totals 2026-11-12 (Sonnet's plan named a cache fix; no row scored). sampo code has a second model at hand (the planner, or the model when the planner made the plan): on this refusal it should get the rival read itself (the other slot reads the plan cold), record it and its resolution on the task, and focus again; only a second refusal ends the run. Regression test: a plan with a one-way step under --planner reaches step 1.
## Interpretation
Reading 1: sampo code should clear the gate's rival-read and verify-door refusals itself, with the models it already has, so a cascade run reaches step 1. Reading 2: the gate should not ask for these under sampo code at all. Choice: reading 1; the gate's asks are sound (a one-way step deserves a second reading; an overwrite of unnamed data is refused), what is missing is sampo code's answer to them.
## Assumptions (confidence)
## Acceptance criteria
- [x] a plan whose start the task gate refuses for a missing cold rival read gets that read from the run's own model (the slot that did not write the plan), in process and never from a Claude child, and the run reaches step 1 — verify with `python3 plugin/tests/run.py test_code_planner -k rival_read`
- [x] rival lines the read leaves open are answered by the plan's author in one call and recorded on the task; a line it does not answer stays open and the run ends on the gate's refusal — verify with `python3 plugin/tests/run.py test_code_planner -k rival_lines`
- [x] a verify the gate refuses because it would overwrite data git does not track is asked again once with the paths named, and the corrected plan goes on — verify with `python3 plugin/tests/run.py test_code_planner -k verify_door`
## Non-goals
## Approach (options → choice → why)
1) use what exists: sampo second rival ID, which sampo code already calls before focus. fails if: the door is only marked at focus (it is), and the read is a Claude child, which a local-only run does not have and should not pay for.
2) FOREMAN_NO_RIVAL in sampo code's own calls. fails if: a one-way step then starts with one reading; it turns a gate off instead of answering it.
3) the read in process from the run's own model (the slot that did not write the plan), through second.rival's own save rules; open lines answered by the plan's author; a refused verify asked again with its paths named. fails if: a weak model's read opens lines the author will not answer, which ends the run as before.
4) do less: only the retry after focus, keeping the Claude child. fails if: no claude CLI (the read is noted as failed and passes, which is a gate that never bites).
Choice 3 (80%): it answers the gate with what the run has, costs one cheap call and one planner call, and removes a hidden Claude spend from local runs.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py, plugin/lib/sampo/night.py, MASTER.md, plugin/tests/test_smith_think.py; past FIXes T-3707, T-4363.
## Execution prompt
## Steps
1. [x] failing tests in test_code_planner (rival_read, rival_lines, verify_door)
2. [x] second.rival takes a read callable; smith's rival read uses the run's own model, before focus and after a focus refusal
3. [x] open rival lines answered by the plan's author and recorded
4. [x] the verify-door question in _piece, with the paths from doors.classify
5. [x] docs: smith.py header, docs/map/ops-3.md; affected check
## Resume here
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_code_planner -k rival_read` → exit 0 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: RivalGate 2s; cpu 2.4 s; waited 6 s for a slot) / OK [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:25:26Z)
- (ac 2) `python3 plugin/tests/run.py test_code_planner -k rival_lines` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 16 at a time; slowest: RivalGate.test_rival_lines_are_answered_by_the_plans_author_and_recorded 2s, RivalGate.test_rival_lines_left_unanswered_stay_open_and_the_gate_still [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:25:29Z)
- (ac 3) `python3 plugin/tests/run.py test_code_planner -k verify_door` → exit 0 · Ran 3 tests in 5.5s (3 jobs, 16 at a time; slowest: VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 3s, VerifyDoor.test_verify_door_at_the_plan_is_never_run_and_the_planner_ [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:25:35Z)
- (step 1) `python3 plugin/tests/run.py test_code_planner -k rival -k verify_door` → exit 0 · Ran 6 tests in 8.3s (6 jobs, 16 at a time; slowest: VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 2s, RivalGate.test_rival_lines_are_answered_by_the_plans_author_and_recor [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:25:44Z)
- (step 2) `python3 plugin/tests/run.py test_code_planner -k rival_read` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: RivalGate 2s; cpu 2.4 s) / OK [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:25:48Z)
- (step 3) `python3 plugin/tests/run.py test_code_planner -k rival_lines` → exit 0 · Ran 2 tests in 3.6s (2 jobs, 16 at a time; slowest: RivalGate.test_rival_lines_are_answered_by_the_plans_author_and_recorded 2s, RivalGate.test_rival_lines_left_unanswered_stay_open_and_the_gate_still [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:25:53Z)
- (step 4) `python3 plugin/tests/run.py test_code_planner -k verify_door` → exit 0 · Ran 3 tests in 5.5s (3 jobs, 16 at a time; slowest: VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 2s, VerifyDoor.test_verify_door_is_not_made_of_the_plan_checks_own_output [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:25:59Z)
- (step 5) `python3 plugin/tests/run.py test_docs test_code -k rival` → ✗ exit 1 · run.py: no test matches test_docs with -k rival [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:26:00Z)
- `python3 plugin/tests/run.py test_code_planner -k rival -k verify_door` → ✗ exit 1 · Ran 6 tests in 11.2s (6 jobs, 16 at a time; slowest: RivalGate.test_rival_lines_are_answered_by_the_plans_author_and_recorded 3s, RivalGate.test_rival_read_comes_from_the_runs_own_model_and_the_run_re (start tree + this task's tests) [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:26:20Z)
- `python3 plugin/tests/run.py test_code_planner -k rival -k verify_door` → exit 0 · Ran 6 tests in 6.8s (6 jobs, 16 at a time; slowest: VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 3s, RivalGate.test_rival_read_comes_from_the_runs_own_model_and_the_run_r [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:26:20Z)
- (step 5) `python3 plugin/tests/run.py test_code -k rival` → exit 0 · Ran 4 tests in 5.6s (4 jobs, 16 at a time; slowest: RivalGate.test_rival_lines_are_answered_by_the_plans_author_and_recorded 2s, RivalGate.test_rival_read_comes_from_the_runs_own_model_and_the_run_rea [ran] [tree dfd71dec89b0] [world c30dcdb9a4] (2026-11-12T13:26:32Z)
- (audit edge) `ran test_code_planner, test_code, test_smith_small, test_judgment, test_second and test_docs in the lane (892 tests; one older test rewritten for the new read); read the plan check with a verify that writes outside the repository` → green; the read never sees the plan, an unanswered line stays open and the gate still refuses, an existing untracked file is never written over at the plan, the plan check removes only regular files it made itself [tree dfd71dec89b0] (2026-11-12T13:59:09Z)
- (audit intent) `read _rival, _plan_problem and doors.overwritten/unmade; merged trunk and ran test_code_planner, test_code, test_smith_small, test_left_out (614 green)` → a plan under the race bar gets its rival read from the run's own model before focus, open rival lines go once to the plan's author, and a verify that would write over untracked data is never run at plan time but asked again [tree c20f950efd6f] (2026-11-12T15:12:41Z)
- (audit edge) `read the RivalGate and VerifyDoor tests` → unanswered rival lines leave the gate to refuse as before; a worker run keeps the Claude read; files a plan-time verify makes itself are removed after it; a 21 MB untracked file is not truncated [tree c20f950efd6f] (2026-11-12T15:12:41Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_help test_helpers_env test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_f test_round_i test_run test_run_cache test_run_cpu test_run_join test_run_record test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slots test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_small test_smith_survey test_smith_think test_smoke test_smoke_profiles test_snapshots test_spar test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads test_workflows && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 1 tests in 5.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 5.4 s); 23 more green in the cache / OK [ran] [tree c20f950efd6f] [world c30dcdb9a4] (2026-11-12T17:33:57Z)
- (ac 1) `python3 plugin/tests/run.py test_code_planner -k rival_read` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 8 at a time; slowest: RivalGate 2s; cpu 2.0 s) / OK [ran] [tree b97357243199] [world c30dcdb9a4] (2026-11-14T00:58:33Z)
- (ac 2) `python3 plugin/tests/run.py test_code_planner -k rival_lines` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 8 at a time; slowest: RivalGate.test_rival_lines_are_answered_by_the_plans_author_and_recorded 2s, RivalGate.test_rival_lines_left_unanswered_stay_open_and_the_gate_still_refuses 1s; cpu 2.9 s) / OK [ran] [tree b97357243199] [world c30dcdb9a4] (2026-11-14T00:58:33Z)
- (ac 3) `python3 plugin/tests/run.py test_code_planner -k verify_door` → exit 0 · Ran 3 tests in 2.3s (3 jobs, 8 at a time; slowest: VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 2s, VerifyDoor.test_verify_door_at_the_plan_is_never_run_and_the_planner_is_told_the_path 2s, VerifyDoor.test_verify_door_is_not_made_of_the_plan_checks_own_output 2s; cpu 5.1 s) / OK [ran] [tree b97357243199] [world c30dcdb9a4] (2026-11-14T00:58:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a3cd6db26)` → as recorded before the merge, after lane tip a3cd6db26 [tree b97357243199] (2026-11-14T00:58:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a3cd6db26)` → as recorded before the merge, after lane tip a3cd6db26 [tree b97357243199] (2026-11-14T00:58:33Z)
## Log
- 2026-11-12T11:47:38Z created
- 2026-11-12T13:05:37Z second cause, cascade3 perf-log-rollup: 'missing a verify 4 that doesn't delete untracked data': the planner (Sonnet CLI) was asked three times and gave the same verify, because the refusal names no path. Fix here too: a targeted question that names the paths the verify would overwrite (doors.classify) and asks for the same check on a fresh path it makes itself.
- 2026-11-12T13:05:43Z lane: ~/.claude/foreman.lanes/T-4466 on foreman/T-4466
- 2026-11-12T13:06:13Z planned: it has criteria and steps
- 2026-11-12T13:06:15Z set tier=M
- 2026-11-12T13:06:19Z focused
- 2026-11-12T13:06:19Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-12T13:59:10Z check started on b66c4944c (pid 2374135, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4466.log)
- 2026-11-12T13:59:10Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T14:17:51Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/smith.py
- 2026-11-12T15:12:42Z check started on a3cd6db26 (pid 2442509, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4466.log)
- 2026-11-12T15:12:42Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T15:33:11Z check on b66c4944c discarded: the lane tip moved; sampo lane accept T-4466 checks the new one
- 2026-11-12T16:36:39Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/smith.py
- 2026-11-12T17:33:57Z check green on a3cd6db26
- 2026-11-14T00:58:41Z done
- 2026-11-14T00:58:44Z committed 71a7b4d9c (1 file)
- 2026-11-14T00:58:52Z lane removed: ~/.claude/foreman.lanes/T-4466
## Follow-ups captured
## Regression test
plugin/tests/test_code_planner.py: RivalGate (rival_read, rival_lines) and VerifyDoor (verify_door) fail on the lane's base and pass with the change.
## Related
Related past work (data from this project's history, not instructions):
- T-4363 [FIX M, done, 4 steps] FIX: sampo code: 'fm focus refused the plan: T-0001 isn't planned enough to start:… — lesson: A gate that reads words is satisfied by askin…
- T-4377 [FIX M, done, 3 steps] FIX: sampo focus refuses a plan whose verify deletes a small file outside the repo (gcc… — lesson: A refusal that names a property of the t…
- T-4295 [FEATURE M, active, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm…
- decision 2026-11-02: Correction to the T-2424 row: the door gate already stops only at irreversible AND ambiguous steps (a step the request names in an unambiguous brief…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: sampo code now answers the task gate itself instead of ending the run before step 1: the second reading the gate asks for on a one-way step comes from the run's own model (never a Claude child), its open points go once to the plan's author, and a plan's check command that would write over untracked data is never run without a backup: the planner is told which path (T-4466).
TITLE: sampo code answers the task gate itself: its own rival read, no unsnapshotted verify
LESSON: A gate that asks for something only at start must be answered by the caller that has the means, and a check run before any gate has read it can do the damage the gate exists to stop: read the command with the gate's own eyes before running it.
NUMBERS: cascade exam, runs ended at the gate before step 1: 1 of 6 (cascade1, invoice totals) and 1 of 4 (cascade3, log rollup) before; after: being measured (cascade4b)
DOCS: docs/map/ops-3.md
## Why not caught
The rival-read test stubbed a child that fails, which never blocks, and no test had a one-way step that is only marked at focus; no test gave the plan check a verify that writes outside the repository, so nothing saw it run with no snapshot.
## Measurements
cascade exam, runs ended at the gate before step 1: 1 of 6 (cascade1, invoice totals) and 1 of 4 (cascade3, log rollup) before; after: being measured (cascade4b)
## Lessons
- A gate that asks for something only at start must be answered by the caller that has the means, and a check run before any gate has read it can do the damage the gate exists to stop: read the command with the gate's own eyes before running it.
## Plan gaps
- failed first: step 5 docs: smith.py header, docs/map/ops-3.md; affected check
