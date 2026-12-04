---
id: T-4247
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T10:43:45Z
updated: 2026-11-11T11:32:51Z
builder_model: haiku
base: 3ff04a4b789a71fd91352cf63da161bf125c6ea3
base_tree: 1fe89dcc9dfc5f58c36e7ea2df7af4c4bd792263
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-11T10:44:57Z
plan0_scope: []
builder_returned: 2026-11-11T11:05:22Z
lane_stop: merged 2026-11-11T11:29:00Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: df63825a0ebc249b18c4686588be2f10beea0555
---
# A small test run never waits behind a gate: one or two test classes take an express slot at once
## Raw request
> A small test run never waits behind a gate: one or two test classes take an express slot at once
## Interpretation
Reading 1 (taken): a test run of one or two classes (what a builder, a local model's step, and a criterion's evidence run all day) starts at once even while a merge train's gate holds or waits for every slot; the gate loses nothing it can measure. Reading 2 (ruled out): drop T-3614's priority for the gate: the gate was starved to 1/N of the slots by ten testing builders before it.
Part of programme 1 (Fast path, T-4232; milestone 3, tests cost what changed).
Measured (2026-11-11 04:33 to 04:45 local): `python3 plugin/tests/run.py test_fixes -k degenerate` took a few seconds when a local model ran it with SAMPO_SLOTS=0, and then sat over 10 minutes as the same task's evidence run, waiting for a slot: plugin/tests/run.py's cpu_slot makes a non-priority run leave every freed slot to a waiting priority run for half its wait (wait defaults to 3600 s, so up to 30 minutes), and during a gate a priority run is always waiting (it has more classes than slots). Builders re-ran checks three times for the same reason, and a local-model run's close can outlive its wrapper's timeout, so the run is scored 'not finished' for a reason that is not the model's.
A complete version has:
- express slots: EXPRESS (2) lock files beside the pool's (names x0, x1 in the same slot folder, same flock rules, freed by the kernel when the holder dies); a run whose whole selection is at most EXPRESS_CLASSES (2) test classes tries an express slot first, without deferring to priority waiters; when both are taken it competes for a pool slot as today (deferring as today). A larger run never takes an express slot. The class's children see SAMPO slot env exactly as with a pool slot (nested runs never queue).
- run.py's main knows the selection size before it starts classes: it passes small=True down to run_one / cpu_slot (a parameter, no global); a -k that narrows within a class still counts classes, not tests.
- the per-class timeout still applies, so an express slot is held for at most the class's cap; SAMPO_SLOTS=0 and nested runs behave as today; slot_count() is unchanged (the pool is still the CPUs), so the machine is oversubscribed by at most 2 short classes.
- the defer for a larger non-priority run is bounded: it leaves freed slots to a priority waiter for half its wait or DEFER_MAX (300 s), whichever is less, then competes (today: up to 1800 s).
- how long each class waited for its slot is kept: the run's summary line (and its JSON/record where the per-class seconds are written) says 'waited N s for a slot' when the total wait is over 5 s, so a slow check is told apart from a queued one (T-4242's symptom).
- tests in plugin/tests/test_slots.py beside the existing ones (same helpers: a temp slot folder, held locks): a small run takes an express slot while every pool slot is held and a priority marker is waiting; a third small run falls back to the pool; a large run never takes an express slot; a dead express holder frees it; the bounded defer; the waited seconds are reported.
- MASTER.md's line for the slots; nothing on a hook path.
## Assumptions (confidence)
## Acceptance criteria
- [x] a run of one or two classes starts while every pool slot is held and a priority run waits; a third falls back; a large run never takes an express slot — verify with `python3 plugin/tests/run.py test_slots -k express`
- [x] a non-priority run defers to a priority waiter for at most 300 s, and a run says how long it waited for slots — verify with `python3 plugin/tests/run.py test_slots -k defer -k waited`
- [x] the slot suite stays green — verify with `python3 plugin/tests/run.py test_slots`
## Non-goals
## Approach (options → choice → why)
1) Two express lock files for runs of at most two classes, plus a capped defer and the wait reported; fails if: express runs pile up CPU beside a gate, so there are only two and each is bounded by the class cap.
2) Give lanes a share of the pool again; fails if: T-3614's starvation of the gate returns with ten builders.
3) use what exists: cpu_slot, _take, _slot_folder, the prio marker, test_slots.py's helpers, the per-class record; likely outcome: choice 1.
4) do less: only cap the defer; fails if: a one-test run still waits five minutes behind every gate.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_run.py, plugin/tests/test_genesis.py; past FIXes T-2303, T-2304, T-2366, T-2400, T-2401.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_slots.py: express while the pool is held and a priority run waits; fallback; large runs excluded; dead holder; capped defer; waited seconds reported
2. [x] express slots, small passed from main, DEFER_MAX, the wait kept and printed in plugin/tests/run.py
3. [x] MASTER.md; the affected check once
## Resume here
<!-- auto -->
- 2026-11-11T10:50:10Z step 3/3: MASTER.md; the affected check once
- git: worktree-agent-a93d31d3e7b2ebec5; 3 uncommitted: docs/map/ops-1.md, plugin/tests/run.py, plugin/tests/test_slots.py
- touched since last checkpoint: plugin/tests/run.py, .fm-scratch/measure_t4247.py, docs/map/ops-1.md, plugin/tests/test_slots.py
## Docs impact
docs/map/ops-1.md (the slot description).
## Verification evidence
- (step 1) `SAMPO_SLOTS=0 timeout 300 python3 plugin/tests/run.py test_slots` → ✗ exit 1 · Ran 22 tests in 29.8s (2 jobs, 16 at a time; slowest: Slots 23s, Idle 0s; cpu 6.1 s) / FAILED (1 classes: test_slots.Slots) [ran] [tree 1f39fa324449] [world c30dcdb9a4] (2026-11-11T10:47:42Z)
- (step 2) `SAMPO_SLOTS=0 timeout 300 python3 plugin/tests/run.py test_slots` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 22 more green in the cache / OK [ran] [tree fecb9aa04af5] [world c30dcdb9a4] (2026-11-11T10:48:54Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 SAMPO_SLOTS=0 timeout 300 python3 plugin/tests/run.py test_slots` → exit 0 · Ran 22 tests in 5.3s (2 jobs, 16 at a time; slowest: Slots 4s, Idle 0s; cpu 1.3 s) / OK [ran] [tree fecb9aa04af5] [world c30dcdb9a4] (2026-11-11T10:49:04Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 SAMPO_SLOTS=0 timeout 300 python3 plugin/tests/run.py test_slots` → exit 0 · Ran 22 tests in 2.5s (21 jobs, 16 at a time; slowest: Slots.test_a_waiting_priority_run_gets_the_freed_slot_before_a_lane_run 2s, Slots.test_run_one_keeps_the_seconds_its_class_waited_for_a_slot 1s, S [ran] [tree 811792eed90a] [world c30dcdb9a4] (2026-11-11T10:50:50Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_smith_findings test_exam_taxonomy test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_help test_helpers_env test_hooks test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_run_cpu test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slots test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_spar test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads test_workflows && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_run.DeadlineIsNotFailure · not run class: test_verifying.Observable / not run class: test_verifying.Stale [ran] [tree f95d5eee87e2] [world c30dcdb9a4] (2026-11-11T11:04:16Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 SAMPO_SLOTS=0 timeout 300 python3 plugin/tests/run.py test_run test_slots` → exit 0 · Ran 228 tests in 15.0s (97 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 14s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder [ran] [tree 4f41bc4236c5] [world c30dcdb9a4] (2026-11-11T11:05:13Z)
- (audit intent) `read the whole run.py diff against the brief: two express lock files x0 and x1 in the slot folder, taken first by a run whose selection is at most two classes and never by a larger one; the defer to a priority waiter is min(half the wait, 300 s); the seconds each class waited are kept and printed past 5 s` → pass: test_run and test_slots 228 OK at tip 211b8d8c7; the affected check was red on the first commit for one fake's signature, fixed in the second, and not rerun [tree 4f41bc4236c5] (2026-11-11T11:14:37Z)
- (audit edge) `nested runs and SAMPO_SLOTS=0 take no express slot; a dead express holder's lock is freed by the kernel like a pool slot; a run with all but two classes cached counts as small, which is the intent (it is small work); the pool size is unchanged so at most two short classes oversubscribe the machine, each bounded by the class cap` → pass; the train's gate runs the wider suites, including test_verifying which the lane's check listed as not run [tree 4f41bc4236c5] (2026-11-11T11:14:37Z)
- (audit maintainer) `the change is local to run.py (cpu_slot, _take, defer_for, small_selection, run_one, main's call) with its tests beside the slot tests; the builder's stray check log was moved out of the worktree` → pass: no new module; noted: waited_note sits between the module constants [tree 32b2e4f83995] (2026-11-11T11:14:50Z)
- (audit operator) `the run's summary says how long its classes waited for slots once that passes 5 s, so a queued check is told apart from a slow one` → pass [tree 32b2e4f83995] (2026-11-11T11:15:19Z)
- (audit operator) `as recorded` → pass [tree 32b2e4f83995] (2026-11-11T11:15:43Z)
- (ac 1) `python3 plugin/tests/run.py test_slots -k express` → exit 0 · Ran 4 tests in 2.1s (1 jobs, 16 at a time; slowest: Slots 1s; cpu 0.8 s) / OK [ran] [tree d63069b0ab47] [world c30dcdb9a4] (2026-11-11T11:29:15Z)
- (ac 2) `python3 plugin/tests/run.py test_slots -k defer -k waited` → exit 0 · Ran 5 tests in 2.5s (1 jobs, 16 at a time; slowest: Slots 2s; cpu 0.7 s) / OK [ran] [tree d63069b0ab47] [world c30dcdb9a4] (2026-11-11T11:29:15Z)
- (ac 3) `python3 plugin/tests/run.py test_slots` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 22 more green in the cache / OK [ran] [tree d63069b0ab47] [world c30dcdb9a4] (2026-11-11T11:29:15Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 211b8d8c7)` → as recorded before the merge, after lane tip 211b8d8c7 [tree d63069b0ab47] (2026-11-11T11:29:15Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 211b8d8c7)` → as recorded before the merge, after lane tip 211b8d8c7 [tree d63069b0ab47] (2026-11-11T11:29:15Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 211b8d8c7)` → as recorded before the merge, after lane tip 211b8d8c7 [tree d63069b0ab47] (2026-11-11T11:29:15Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 211b8d8c7)` → as recorded before the merge, after lane tip 211b8d8c7 [tree d63069b0ab47] (2026-11-11T11:29:15Z)
## Log
- 2026-11-11T10:43:45Z created
- 2026-11-11T10:44:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4247.builder.md
- 2026-11-11T10:44:57Z focused
- 2026-11-11T10:44:57Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-11T11:29:00Z merged worktree-agent-a93d31d3e7b2ebec5 in merge train
- 2026-11-11T11:29:29Z done
- 2026-11-11T11:29:34Z committed a0103d3b9 (1 file)
- 2026-11-11T11:29:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a93d31d3e7b2ebec5
- 2026-11-11T11:32:51Z verified: the full suite is green on df63825a0
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3614 [PERFORMANCE M, done, 4 steps] PERFORMANCE (merge latency, user 2026-11-06: why is merging so slow): the merge train's… — lesson: A shared pool with no waiting or…
- T-4239 [PERFORMANCE M, active, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: Small test runs take an express slot beside a gate, and a non-priority run defers to a priority waiter for at most 300 s (T-4247).
TITLE: A small test run takes an express slot, never waits behind a gate (T-4247)
LESSON: A throttle that defers to a waiter must cap the wait absolutely and let small work skip the queue; a changed call signature needs every fake updated.
NUMBERS: seconds until a one-class run starts with the pool held and a priority marker waiting: before never (not started at 20 s) → after 0.0 s; pool freed at 2 s: before 10.0 s → after 0.0 s (private slot folder, 20 s wait).
DOCS: docs/map/ops-1.md (the slot description).
## Measurements
seconds until a one-class run starts with the pool held and a priority marker waiting: before never (not started at 20 s) → after 0.0 s; pool freed at 2 s: before 10.0 s → after 0.0 s (private slot folder, 20 s wait).
## Lessons
- A throttle that defers to a waiter must cap the wait absolutely and let small work skip the queue; a changed call signature needs every fake updated.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_slots.py: express while the pool is held and a priority run waits; f…
## Files touched
- plugin/tests/test_slots.py
- plugin/tests/run.py
- .fm-scratch/measure_t4247.py
- docs/map/ops-1.md
- plugin/tests/.t4247-check.log
- plugin/tests/test_run.py
