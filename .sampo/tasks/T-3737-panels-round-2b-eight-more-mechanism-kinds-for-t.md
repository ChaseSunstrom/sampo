---
id: T-3737
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-3662, T-3736]
source: user
created: 2026-11-07T22:17:03Z
updated: 2026-11-23T00:50:15Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-19T14:02:12Z
plan0_scope: []
builder_returned: 2026-11-19T15:10:51Z
lane_stop: merged 2026-11-21T21:02:59Z
verified: strong
unproven: [docs]
---
# panels round 2b: eight more mechanism kinds for time, scale and state: git metro map (branches as coloured lines, merges as interchange stations), flame/trace waterfall (spans nested over time), file treemap (size by area, churn as heat), event rain (log events falling as particles coloured by level), radar sweep (health checks as blips on a turning beam), hourglass budget (context or quota as sand), decision tree (branches with outcomes and confidence), circle-pack bloom (nested groups by size)
## Raw request
> panels round 2b: eight more mechanism kinds for time, scale and state: git metro map (branches as coloured lines, merges as interchange stations), flame/trace waterfall (spans nested over time), file treemap (size by area, churn as heat), event rain (log events falling as particles coloured by level), radar sweep (health checks as blips on a turning beam), hourglass budget (context or quota as sand), decision tree (branches with outcomes and confidence), circle-pack bloom (nested groups by size)
## Interpretation
Reading 1: eight new kinds in the existing panel kit, each a static SVG pair (dark and light, three styles) drawn from a typed spec, each also a `panel-KIND` calling card. This is how the 13 kinds already work (plugin/cards/_lib/panelkit.py, `@kind`).
Reading 2: eight new animated canvas panels on the live web Board (plugin/web/live/board.js, `PANELS`, `DRAW`). Ruled out: the acceptance criterion names "a typed spec", "calling card" and `test_panels`, and the Board's nine panels are fed by fixed snapshot data, not a spec. The words "rain", "sweep" and "hourglass" are drawn as a still frame here (a rain column, a beam at one angle, sand at one level).
Chosen: Reading 1. Round 2a (T-3736) adds eight other kinds to the same registry, so keep each kind self-contained and do not rename shared helpers.
## Assumptions (confidence)
## Acceptance criteria
- [x] each of the eight kinds renders dark and light in all three styles from a typed spec, is a calling card, and passes works check and a structure test — verify with `python3 plugin/tests/run.py test_panels`
## Non-goals
## Approach (options → choice → why)
A complete version has: eight `@kind` entries in plugin/cards/_lib/panelkit.py (metro, flame, treemap, rain, radar, hourglass, dtree, bloom), each with a schema, a sample, and a draw function that lays out at any size from MIN_W by MIN_H up and cuts long labels; eight `plugin/cards/panel-KIND/` cards in step with the registry; tests in plugin/tests/test_panels.py for registration, rendering in every style and scheme, the source gates, and label cutting; the count words (13) in MASTER.md, panels.py's docstring and cli.py's panels help updated; a contact sheet checked by eye against the Board look.
1) Use what exists: add the eight kinds to the `KINDS` registry with the existing helpers (`rect`, `path`, `circ`, `pill`, `fit`, `OBJ`, `ARR`, `rng`) and let `card_json`, `check_spec`, `panel_svg`, `sheet_svg` and `callcards.cards` pick them up unchanged. likely outcome: about 60 lines per kind, and the existing tests and render gates (`check_svg`, `works.inspect`) apply for free; fails if: treemap or circle pack needs a layout helper the kit lacks, so a shared squarify or pack helper must be added first.
2) Split by risk: land the five line-and-box kinds first (metro, flame, rain, hourglass, dtree), then the three that need real layout (treemap, radar, bloom) as a second task. likely outcome: a green merge sooner and a smaller review; fails if: the user wants all eight at once, since the title and AC say eight.
3) Draw them in board.js as live canvas panels instead of SVG. likely outcome: real motion (rain falls, beam turns); fails if: it skips the typed spec, the calling cards and `test_panels`, which the acceptance criterion requires.
4) Generate the SVG with a local model per kind. likely outcome: quick drafts; fails if: output is not deterministic, and `test_render_writes_dark_and_light_per_panel_and_a_second_run_is_identical` needs byte-identical reruns.
Choice 1 (80%): the registry already does everything but the drawing, and seeded `rng` keeps output deterministic. Do the layout helpers (treemap, pack) first, and update the "thirteen" test name and count words in one pass.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, docs/map/files-lib-5.md; past FIXes T-2969, T-3707.
## Execution prompt
## Steps
1. [x] failing tests per kind
2. [x] the eight kinds in panels.py's registry
3. [x] contact sheet QA against the Board reference
## Resume here
<!-- auto -->
- 2026-11-19T14:58:18Z step 1/3: failing tests per kind
- git: worktree-agent-af8bf5d3d0ab54cf7; 2 uncommitted: plugin/cards/_lib/panelkit.py, plugin/tests/test_panels.py
- touched since last checkpoint: .fm-scratch/rdbg.py, plugin/cards/_lib/panelkit.py, plugin/tests/test_panels.py
## Docs impact
MASTER.md:228, docs/map/files-lib-3.md:59, the panels.py docstring, the sampo panels help (29 kinds)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_panels -k Round2b` → ✗ exit 1 · Ran 13 tests in 11.6s (1 jobs, 8 at a time; slowest: Round2b 0s; cpu 3.5 s; waited 7 s of 12 s wall for a slot (60%), 7 s summed over jobs) / FAILED (1 classes: test_panels.Round2b) [ran] [tree f6f1bb2f74fc] [world c30dcdb9a4] (2026-11-19T14:12:07Z)
- (step 2) `python3 plugin/tests/run.py test_panels -k Round2b -k Registry -k Cards` → exit 0 · Ran 17 tests in 5.7s (3 jobs, 8 at a time; slowest: Cards 3s, Round2b 1s, Registry 0s; cpu 4.0 s) / OK [ran] [tree 20578b41c57b] [world c30dcdb9a4] (2026-11-19T14:31:35Z)
- (step 3) `python3 plugin/tests/run.py test_panels -k Render -k Specs -k Mechanisms` → exit 0 · Ran 15 tests in 3.3s (3 jobs, 8 at a time; slowest: Render 1s, Specs 0s, Mechanisms 0s; cpu 2.5 s) / OK [ran] [tree 20578b41c57b] [world c30dcdb9a4] (2026-11-19T14:32:05Z)
- (step 3) `python3 plugin/tests/run.py test_panels -k Round2b -k Render -k Specs -k Mechanisms` → exit 0 · Ran 32 tests in 23.3s (4 jobs, 8 at a time; slowest: Render 3s, Round2b 1s, Mechanisms 1s; cpu 3.8 s; waited 20 s of 23 s wall for a slot (86%), 41 s summed over jobs) / OK [ran] [tree 80dffab867a6] [world c30dcdb9a4] (2026-11-19T14:59:50Z)
- (audit design) `rendered the eight new kinds as a sheet in board dark and paper light with rsvg-convert at 1800 px, looked at each panel, sent four flaws back, re-rendered the fix commit 393722bc3` → met: metro names read whole and clear of tracks and stations, radar ring labels sit beside the axis on plates, rain shows no splash at rest, the right column's edges line up; one nit: at default size the 10,000ms and 1,000ms ring labels stack tight (legible) [tree 80dffab867a6] (2026-11-19T15:11:30Z)
- (audit intent) `the eight kinds against the brief: schema, sample, SMIL motion from real data, three styles in both schemes, a card each, tests` → met: 29 kinds listed by sampo panels sample, 32 touched tests green (builder), the help counts 29 [tree 80dffab867a6] (2026-11-19T15:11:31Z)
- (audit edge) `the builder's zeroed, single-item and huge-number specs at minimum and default sizes; label placement with no clear spot` → schemas refuse out-of-range values; a label with no clear spot is left out, never drawn over a line; placement tries a bounded candidate list, so it can't loop [tree 80dffab867a6] (2026-11-19T15:11:31Z)
- (audit operator) `render cost and output size` → pure SVG string building, no IO beyond the output files, deterministic for the same spec; the sheet of 8 renders in under a second here [tree 80dffab867a6] (2026-11-19T15:11:31Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ahead test_ambient test_anergy test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breakage_probe test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_bus test_callcards test_cardauthor test_cardmine test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_log test_check_paths test_check_progress test_ci_shards test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cost_sources test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_exam_gap test_exam_kinds test_exam_think test_execution test_export test_extras test_fast_equiv test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_script_size test_guard_state_key test_guard_try test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stale_lock test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_map_room test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outline_grep test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_profile_autonomy test_progress test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_recover test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_statusline_ui test_steer test_steer_compile test_steer_two_questions test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_reads test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_first_failure test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_vetoes test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → self docs: MASTER.md lacks fm measure, wired · ✗ exit 1 · 0 fail / Ran 217 tests across 9 files. [70.08s] [ran] [tree 80dffab867a6] [world c30dcdb9a4] (2026-11-21T15:22:15Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → ✗ exit 1 · Ran 29 tests in 8.7s (5 jobs, 16 at a time; slowest: Cards 3s, Look 1s, Width 1s; cpu 10.6 s); 73 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:48:30Z)
- (step 1) `python3 plugin/tests/run.py test_panels -k Round2b` → exit 0 · Ran 17 tests in 1.1s (1 jobs, 16 at a time; slowest: Round2b 0s; cpu 1.0 s) / OK [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:48:30Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fa17f31e4dbd] [world c30dcdb9a4] (2026-11-22T01:48:30Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → ✗ exit 1 · Ran 15 tests in 48.8s (4 jobs, 16 at a time; slowest: Browser 24s, Look 3s, Width 2s; cpu 27.7 s; waited 31 s of 49 s wall for a slot (63%), 48 s summed over jobs); 75 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:41:05Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:41:05Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → ✗ exit 1 · Ran 22 tests in 11.6s (5 jobs, 16 at a time; slowest: Cli 2s, Look 1s, Width 1s; cpu 13.2 s); 68 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:57:19Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:57:19Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → ✗ exit 1 · Ran 26 tests in 77.0s (12 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 30s, Browser 24s, Look 3s; cpu 45.0 s; waited 46 s of 77 s wall for a slot (59%), 152 s summed over jobs); 64 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:38:54Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:38:54Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → ✗ exit 1 · Ran 20 tests in 41.5s (11 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 21s, Look 2s, Width 2s; cpu 34.2 s; waited 22 s of 41 s wall for a slot (52%), 93 s summed over jobs); 70 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree 03d2b5868c24] [world c30dcdb9a4] (2026-11-22T06:50:32Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 03d2b5868c24] [world c30dcdb9a4] (2026-11-22T06:50:32Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → ✗ exit 1 · Ran 11 tests in 25.4s (4 jobs, 16 at a time; slowest: Look 2s, Width 2s, Registry 0s; cpu 15.2 s); 79 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width) [ran] [tree 773485d595b8] [world c30dcdb9a4] (2026-11-22T07:26:15Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 773485d595b8] [world c30dcdb9a4] (2026-11-22T07:26:15Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 39 tests in 38.7s (12 jobs, 16 at a time; slowest: Browser 27s, Project.test_both_pass_works_check_rendered 19s, Cards 7s; cpu 55.3 s); 56 more green in the cache / OK [ran] [tree a52df819af81] [world c30dcdb9a4] (2026-11-22T11:33:43Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a52df819af81] [world c30dcdb9a4] (2026-11-22T11:33:43Z)
- (audit design) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 393722bc3)` → as recorded before the merge, after lane tip 393722bc3 [tree a52df819af81] (2026-11-22T11:33:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 393722bc3)` → as recorded before the merge, after lane tip 393722bc3 [tree a52df819af81] (2026-11-22T11:33:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 393722bc3)` → as recorded before the merge, after lane tip 393722bc3 [tree a52df819af81] (2026-11-22T11:33:43Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 393722bc3)` → as recorded before the merge, after lane tip 393722bc3 [tree a52df819af81] (2026-11-22T11:33:43Z)
## Log
- 2026-11-07T22:17:03Z created
- 2026-11-18T23:04:25Z slice: T-5052 metro, flame, rain, hourglass
- 2026-11-18T23:04:26Z slice: T-5053 treemap, radar, dtree, bloom
- 2026-11-19T04:58:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3737.builder.md
- 2026-11-19T04:58:57Z builder slot freed
- 2026-11-19T04:58:57Z set depends_on=['T-3662', 'T-3736']
- 2026-11-19T04:58:58Z brief released: it edits panelkit's kinds section that T-3736 (accepted, not merged) also grows, so it waits for T-3736 to land; UI work, so an Opus builder
- 2026-11-19T14:01:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3737.builder.md
- 2026-11-19T14:02:12Z focused
- 2026-11-19T14:02:12Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-19T14:46:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T15:10:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-19T15:11:32Z check started on 393722bc3 (pid 1388460, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3737.log)
- 2026-11-19T15:25:24Z repo-shape modules green on 393722bc3: the check runs the rest without the classes
- 2026-11-19T15:25:24Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T18:57:19Z batch check of 8 lanes was cut off on 393722bc3: each lane is checked alone in turn
- 2026-11-19T21:37:10Z batch check of 8 lanes was cut off on 393722bc3: each lane is checked alone in turn
- 2026-11-21T15:22:16Z its lane's check is red: no failing class recorded (tip 393722bc3; no retry until the tip moves)
- 2026-11-21T21:02:59Z merged worktree-agent-af8bf5d3d0ab54cf7 in merge train
- 2026-11-21T21:09:58Z land: close refused: T-3737 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't name the module fleet; its lane is kept @ 92ae69be9433 393722bc3 5655358fee6c
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:48:30Z land: close refused: T-3737 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels → ✗ exit 1 · Ran 29 tests in 8.7s (5 jobs, 16 at a time; slowest: Cards 3s, Look 1s, Width 1s; cpu 10.6 s); 73 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width); test_panels_term.Look; test_panels_term.Width; its lane is kept @ 707545748f46 393722bc3 c17377dad809
- 2026-11-22T02:41:06Z land: close refused: T-3737 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels → ✗ exit 1 · Ran 15 tests in 48.8s (4 jobs, 16 at a time; slowest: Browser 24s, Look 3s, Width 2s; cpu 27.7 s; waited 31 s of 49 s wall for a slot (63%), 48 s summed over jobs); 75 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width); test_panels_term.Look; test_panels_te… @ d0f6c9352c1b 393722bc3 022bffa543a5
- 2026-11-22T03:57:19Z land: close refused: T-3737 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels → ✗ exit 1 · Ran 22 tests in 11.6s (5 jobs, 16 at a time; slowest: Cli 2s, Look 1s, Width 1s; cpu 13.2 s); 68 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width); test_panels_term.Look; test_panels_term.Width; its lane is kept @ 3aa123e08c6b 393722bc3 7cda9e40ea18
- 2026-11-22T04:38:55Z land: close refused: T-3737 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels → ✗ exit 1 · Ran 26 tests in 77.0s (12 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 30s, Browser 24s, Look 3s; cpu 45.0 s; waited 46 s of 77 s wall for a slot (59%), 152 s summed over jobs); 64 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Widt… @ be00d0f64ad9 393722bc3 21a0d53dc266
- 2026-11-22T06:50:32Z land: close refused: T-3737 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels → ✗ exit 1 · Ran 20 tests in 41.5s (11 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 21s, Look 2s, Width 2s; cpu 34.2 s; waited 22 s of 41 s wall for a slot (52%), 93 s summed over jobs); 70 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width); … @ d364394d52e0 393722bc3 32b796e78706
- 2026-11-22T07:26:16Z land: close refused: T-3737 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_panels → ✗ exit 1 · Ran 11 tests in 25.4s (4 jobs, 16 at a time; slowest: Look 2s, Width 2s, Registry 0s; cpu 15.2 s); 79 more green in the cache / FAILED (2 classes: test_panels_term.Look, test_panels_term.Width); test_panels_term.Look; test_panels_term.Width; its lane is kept @ 877a9b922927 393722bc3 bb893929c128
- 2026-11-22T08:32:48Z land: close refused: T-3737 not finished, nothing ran: 1 thing missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; its lane is kept @ 877a9b922927 393722bc3 ce39acb3012d
- 2026-11-22T11:33:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:34:12Z done
- 2026-11-22T11:34:12Z land: close commit pending
- 2026-11-22T11:34:23Z committed 4c18cf105 (1 file)
- 2026-11-22T11:34:27Z land: close committed
- 2026-11-22T11:34:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af8bf5d3d0ab54cf7
- 2026-11-23T00:50:15Z not reverted: test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_run.EnvClassified already fail on 591113c0f's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5053 [FEATURE M, planned, 3 steps] panel kinds treemap, radar, dtree, bloom (slice of T-3737)
- T-5052 [FEATURE M, planned, 3 steps] panel kinds metro, flame, rain, hourglass (slice of T-3737)
- T-3699 [FEATURE L, done, 7 steps] Sampo Code's terminal UI (sampo code tui) in the Board look the user picked from the live view's screenshot: numbered neon chips per pa…
- decision 2026-10-23: T-1314 (a half-block canvas for the token and time charts) is superseded, not built
- similar past tasks were L: consider --tier L
- the similar finished task took 7 steps
## Close fields
CHANGELOG: Panels gain eight more moving kinds drawn from real data: a git metro map, a trace waterfall, a treemap, log rain, a health radar, hourglass budgets, a decision tree and a circle pack, each with its calling card; metro names and radar ring labels keep clear of lines and stations, and panels in one sheet column share its width (T-3737)
TITLE: Eight more moving panel kinds: metro to bloom (T-3737)
LESSON: Draw every kind at its minimum size and in each style, then look at the picture: tests that check structure passed while ring labels collided, a branch name sat under its station and boxes were cut; then pin each flaw with a geometry test.
NUMBERS: panel kinds: 21 → 29 (`sampo panels sample` lists 29); Round2b tests 13 → 17; the sheet's right-column edge gap about 35 px → 0 px
DOCS: MASTER.md:228, docs/map/files-lib-3.md:59, the panels.py docstring, the sampo panels help (29 kinds)
## Measurements
panel kinds: 21 → 29 (`sampo panels sample` lists 29); Round2b tests 13 → 17; the sheet's right-column edge gap about 35 px → 0 px
## Lessons
- Draw every kind at its minimum size and in each style, then look at the picture: tests that check structure passed while ring labels collided, a branch name sat under its station and boxes were cut; then pin each flaw with a geometry test.
## Files touched
- plugin/tests/test_panels.py
- plugin/cards/_lib/panelkit.py
- .fm-scratch/mkcards.py
- plugin/cards/panel-bloom/card.json
- plugin/cards/panel-bloom/check.py
- plugin/cards/panel-bloom/gen.py
- plugin/cards/panel-bloom/tests.json
- plugin/cards/panel-dtree/card.json
- plugin/cards/panel-dtree/check.py
- plugin/cards/panel-dtree/gen.py
- plugin/cards/panel-dtree/tests.json
- plugin/cards/panel-flame/card.json
- plugin/cards/panel-flame/check.py
- plugin/cards/panel-flame/gen.py
- plugin/cards/panel-flame/tests.json
- plugin/cards/panel-hourglass/card.json
- plugin/cards/panel-hourglass/check.py
- plugin/cards/panel-hourglass/gen.py
- plugin/cards/panel-hourglass/tests.json
- plugin/cards/panel-metro/card.json
- plugin/cards/panel-metro/check.py
- plugin/cards/panel-metro/gen.py
- plugin/cards/panel-metro/tests.json
- plugin/cards/panel-radar/card.json
- plugin/cards/panel-radar/check.py
- plugin/cards/panel-radar/gen.py
- plugin/cards/panel-radar/tests.json
- plugin/cards/panel-rain/card.json
- plugin/cards/panel-rain/check.py
- plugin/cards/panel-rain/gen.py
