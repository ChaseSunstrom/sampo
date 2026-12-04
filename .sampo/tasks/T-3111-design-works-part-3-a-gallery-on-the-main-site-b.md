---
id: T-3111
type: FEATURE
tier: M
status: active
priority: normal
scope: [site/pages.py, site/build.py, site/sections.css, plugin/lib/sampo/works.py, plugin/lib/sampo/worksgrow.py, plugin/tests/test_site_gallery.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/live.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/worksgallery.py, plugin/tests/test_live.py, plugin/tests/test_run.py, plugin/tests/test_genesis.py, plugin/web/live/index.html, plugin/web/live/live.css, plugin/web/live/works.html, plugin/web/live/works.js, plugin/web/live/works.css, site/works.js, plugin/lib/fmworksgallery.py, docs/map/files-lib-4.md, MASTER.md]
depends_on: []
source: user
created: 2026-11-05T03:08:03Z
updated: 2026-12-03T21:34:39Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:47:21Z
plan0_scope: []
plan_verify: [python3 -m pytest plugin/tests/test_site_gallery.py -q, python3 -m pytest plugin/tests/test_design_works.py -q]
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
review_tree: 4bf7034da722
pilot_started: 1795782005
resolves: [uncommitted@2026-11-27T10:44:39Z, changes_asked@2026-11-27T11:24:41Z, changes_asked@2026-11-27T12:20:06Z, uncommitted@2026-11-27T12:24:37Z]
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a1b3c1def0b3745d1
pilot_for: 2026-12-01T16:14:15Z
deferred_to: T-7350
deferred_tree: b0c98addba73
pilot_tip: d06399a4682dfb0126ed030a8a742f8bf3b34e02
pilot_code: b7b3e25f864d
pilot_ok: [intent:d06399a4682dfb0126ed030a8a742f8bf3b34e02, operator:d06399a4682dfb0126ed030a8a742f8bf3b34e02, maintainer:d06399a4682dfb0126ed030a8a742f8bf3b34e02]
pilot_reason: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-12-01T16:45:04Z
pilot_exc_tip: ff80601b170c11e1643f918c211025433488680e
pilot_exc_tries: 1
changes_asked: lane-pilot
changes_asked_tree: 9cfc88a550f5
resolve_reported: cap
ptier: risky
ptier_why: sensitive: fetch(, http.client
pilot_done_for: 2026-12-01T16:14:15Z
pilot_done_tip: ff80601b170c11e1643f918c211025433488680e
pilot_outcome: exception
parked_tip: 955800278d3ce0c9d239e48e28259b3c99b5f306
parked_for: T-9462
lane_branch: worktree-wf_c55aabdf-f07-93
verify_gaps: []
dead_ask_said: d06399a4682dfb0126ed030a8a742f8bf3b34e02
pilot_inputs: b7aacd47cf7c60d48b4a5903a503f5ee0f6f58b25a66a49c99ccc52ee6624eeb
changes_asked_at: 2026-12-01T16:35:20Z
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:45:04Z
builder: 2026-12-03T05:33:25Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-93
lane_started: 2026-12-03T06:46:07Z
reviewed_tip: 696260b0f08e87af09be0367bffd4604ff084a9a
accepted_tip: 696260b0f08e87af09be0367bffd4604ff084a9a
accepted_at: 1796333679.6
---
# Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
## Raw request
> Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
## Interpretation
Reading 1 (chosen): works.py has part 1 (inspect/gates/duplicates, plugin/lib/sampo/works.py:318,394) but no store or gallery exists yet (T-3110 builds the JSONL store in worksgrow.py, planned, unbuilt). This unit builds only the reader side in a NEW module plugin/lib/sampo/worksgallery.py: read a works JSONL (rows id,type,svg,rank,writer; the shape T-3110 writes), a separate picks.jsonl of user labels (id,label pick|veto,ts), rank moves (pick up, veto down), a vetoed style (3 vetoes) flagged for prompt rewrite as a row for the writer, a site export like export_cards (site/build.py:673) into site/works/ plus a Works page with type filter, large view, light and dark renders, and a live page POST act that records a pick or veto through a new sampo works pick verb. Tests use a fixture store, so no dependency on T-3110. Reading 2 (ruled out): wait for T-3110 and build all in one; ruled out because the reader contract is fixed by a fixture and the lanes would idle.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the site's Works page shows every kept work by type with its render in both themes; the live page records a pick or veto per work with the time, and ranks move — verify with `python3 plugin/tests/run.py test_works_gallery test_site_build test_live`
## Non-goals
## Approach (options → choice → why)
1) use what exists: new worksgallery.py with the store reader and picks log, export in site/build.py patterned on export_cards, a verb works pick, one live ACTIONS entry (plugin/lib/sampo/live.py:693), the page in plugin/web/live; likely outcome: a gallery the user steers in a click, tested on a fixture store. 2) do less: gallery with no picks; fails if: the bar never learns the taste. 3) picks through an artifact database; fails if: the picks live outside Sampo state. Choice 1 (85%): smallest reuse of the proven cards export and the act route.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_live.py, plugin/tests/test_design_works.py, plugin/tests/test_site_build.py, docs/map/files-lib-3.md, CHANGELOG.md; past FIXes T-3199, T-3226, T-3996.
## Execution prompt
## Steps
1. [x] failing tests: export, page, pick and veto rows, rank moves, a vetoed style's prompt change
2. [x] the page, the pick route, the rank update
## Resume here
<!-- auto -->
- 2026-12-01T16:01:01Z steps 2/2 done
- git: worktree-agent-a1b3c1def0b3745d1; 3 uncommitted: plugin/lib/sampo/live.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/worksgallery.py
- touched since last checkpoint: plugin/tests/test_site_build.py, plugin/lib/sampo/live.py, plugin/lib/sampo/worksgallery.py, plugin/lib/sampo/rune.py
## Docs impact
docs/map/files-lib-4.md: labels.jsonl renamed to picks.jsonl (the pick and veto store). MASTER.md: the works gallery line. Store path: picks and renders read the store the grow writes (<project>/research/genesis/works, or SAMPO_WORKS when set), see worksgallery.store_dir.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_works_gallery -k Verb` → ✗ exit 1 · Ran 4 tests in 22.5s (1 jobs, 8 at a time; slowest: Verb 0s; cpu 1.3 s; waited 20 s of 22 s wall for a slot (87%), 20 s summed over jobs) / FAILED (1 classes: test_works_gallery.Verb) [ran] [tree a34c55559ca8] [world c30dcdb9a4] (2026-11-18T22:57:39Z)
- (ac 1) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 182 s [ran] [tree f0978916cc26] [world c30dcdb9a4] (2026-11-18T23:16:26Z)
- (step 2) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 41 tests in 488.3s (38 jobs, 8 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 45s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 31s, CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 28s; cpu 296.5 s; waited 469 s of 488 s wall for a slot (96%), 2743 s summed over jobs); 143 more green in the cache / OK [ran] [tree f0978916cc26] [world c30dcdb9a4] [rewound] (2026-11-18T23:25:06Z)
- (step 2) `python3 plugin/tests/run.py test_works_gallery test_genesis test_live test_site_build` → exit 0 · Ran 143 tests in 284.2s (104 jobs, 8 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 70s, GenesisSweep 70s, GenerationReview 47s; cpu 344.6 s; waited 240 s of 284 s wall for a slot (85%), 1234 s summed over jobs); 278 more green in the cache / OK [ran] [tree 20d8a0626f95] [world c30dcdb9a4] [rewound] (2026-11-18T23:56:24Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the criterion against the diff, then checked that test_works_gallery, test_site_build (WorksExport/WorksPage) and test_live (WorksLive) exist and assert the behaviour.` → Met: the site page and the live /works page show kept works by type with light and dark renders, a pick or veto is a picks.jsonl row with ts, and rank moves by 100; one doc line names the wrong log file (labels.jsonl). [tree 20d8a0626f95] (2026-11-19T12:54:42Z)
- (audit edge) `fm-reviewer 2026-11-19: Read worksgallery.load/_rows/_flag/record, site export_works and rune._refresh_works for empty, huge, damaged and concurrent inputs.` → Mostly sound: bad rows, ids, ranks, missing store, a torn log and lock failure are handled and tested; the load cache can raise KeyError under threads, and the publish guard freezes the export after a work is dropped. [tree 20d8a0626f95] (2026-11-19T12:54:42Z)
- (audit adversary) `fm-reviewer 2026-11-19: Traced the work id from the POST body through valid_id, argv and the file routes, and the SVG through works.inspect, themed and the CSP.` → No bypass found: ids are fullmatched against a strict regex, the SVG is re-sanitised and served as an img under CSP default-src 'none'; sandbox, all site text uses textContent, and the writer and time stay out of the published export. [tree 20d8a0626f95] (2026-11-19T12:54:42Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out the per-request and per-pick cost: load is cached by mtime, but each pick forks a new sampo process, and the publish step adds one subprocess.` → Acceptable: a pick re-reads and re-inspects the whole works.jsonl in a fresh process, which is O(store) and cheap at gallery sizes; the publish step skips when no store exists and mirrors the cards export; nothing is added to a hook or hot path. [tree 20d8a0626f95] (2026-11-19T12:54:42Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the single criterion against the diff and confirmed test_works_gallery (Store, Reader, Themes, Picks, Ranks, Rewrites, Export, Verb), the WorksExport, WorksPage and WorksLive classes in test_site_build and test_live` → Met: kept works list by type with light and dark renders, a pick or veto is a picks.jsonl row with a ts, rank moves by 100; the rune.py merge keeps both sides (`late` in the tail at line 1821, the works flag in the up-to-date check at 1822, the throttle check at 1833, the git add at 1840 and the str [tree 51c197f7930c] (2026-11-19T15:13:14Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced worksgallery._rows, load, record and _flag and rune._refresh_works for torn or oversized lines, missing stores, concurrent picks and a shrinking store.` → Damaged input and locking are handled; two real nits remain: the load cache can raise KeyError under threads, and the works count guard freezes the export after a work is dropped. [tree 51c197f7930c] (2026-11-19T15:13:14Z)
- (audit adversary) `fm-reviewer 2026-11-19: Followed the work id through ID.fullmatch and the SVG through w.inspect and themed, and checked that the publish path keeps the stray-path guard and the private-term scan (_private_hits) over site/works.` → No bypass found: ids are strictly matched, SVGs are re-sanitised and shown only as img, and the new WORKS prefix is added to the stray-file check without weakening it. [tree 51c197f7930c] (2026-11-19T15:13:14Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out per-pick and per-publish cost: _refresh_works runs only when 'stats' is true (once per day), as one subprocess with a 300 s timeout, and skips if there is no works store.` → Cost is one extra subprocess per day per publish plus one fork per pick; nothing is added to a hook or hot path. [tree 51c197f7930c] (2026-11-19T15:13:14Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the single criterion against the diff and confirmed test_works_gallery (Store, Reader, Themes, Picks, Ranks, Rewrites, Export, Verb), th` → Met: kept works list by type with light and dark renders, a pick or veto is a picks.jsonl row with a ts, rank moves by 100; the rune.py merge keeps both sides (`late` in the tail at line 1821, the works flag in the up-to-date check at 1822, the throttle check at 1833, the git add at 1840 and the str [tree 0daef6d30b4d] (2026-11-19T16:52:39Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed the work id through ID.fullmatch and the SVG through w.inspect and themed, and checked that the publish path keeps the stray-path` → No bypass found: ids are strictly matched, SVGs are re-sanitised and shown only as img, and the new WORKS prefix is added to the stray-file check without weakening it. [tree 0daef6d30b4d] (2026-11-19T16:52:39Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced worksgallery._rows, load, record and _flag and rune._refresh_works for torn or oversized lines, missing stores, concurrent picks and a s` → Damaged input and locking are handled; two real nits remain: the load cache can raise KeyError under threads, and the works count guard freezes the export after a work is dropped. [tree 0daef6d30b4d] (2026-11-19T16:52:40Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out per-pick and per-publish cost: _refresh_works runs only when 'stats' is true (once per day), as one subprocess with a 300 s` → Cost is one extra subprocess per day per publish plus one fork per pick; nothing is added to a hook or hot path. [tree 0daef6d30b4d] (2026-11-19T16:52:40Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared the docs map and the code, the test seams, and the shim naming.` → changes needed: docs/map says labels.jsonl but the code uses picks.jsonl. The browser test bypasses the real out/ copy. rewrites.jsonl flags are produced but nothing consumes them. I checked the fm shim test (test_rename_aliases), which counts every sampo module needing a shim, and did not confirm t [tree 0daef6d30b4d] (2026-11-19T16:52:40Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_subprocess test_affected_symbols test_agents test_ahead test_ambient test_anergy test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breakage_probe test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_burden_sources test_bus test_callcards test_cardauthor test_cardmine test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_log test_check_paths test_check_progress test_ci_annotations test_ci_shards test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_compact test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cost_sources test_cpu test_cpu_cap_count test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_helpers_env test_home_slug test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_install test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stale_lock test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macos_portable test_macros test_mandate test_map test_map_room test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outline_grep test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_clock test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_profile_autonomy test_progress test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_recover test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_bounded_closes test_run_cache test_run_cpu test_run_join test_run_lend test_run_orphan test_run_record test_run_small_slot test_run_wait_wall test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slot_own_share test_slot_priority test_slot_small_wait test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_think test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_state_volatile test_statusline_ui test_steer test_steer_compile test_steer_two_questions test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_reads test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_taste_more test_tidy test_tmp_shared_runs test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_first_failure test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_vetoes test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads test_workflow_lint test_works_gallery && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_site_sections.Built · Ran 10561 tests in 4370.0s (4183 jobs, 4 at a time; slowest: Compare 108s, KeptArmPairs 83s, Rendered 79s; cpu 5951.8 s; waited 4309 s of 4370 s wall for a slot (99%), 10132 s summed over jobs); 2150 more green in the cache; joined 15 (50 tests green in a run beside this one) / FAILED (1 classes: test_site_sections.Built) [ran] [tree 0daef6d30b4d] [world c30dcdb9a4] (2026-11-20T11:25:47Z)
- (step 2) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 72 tests in 85.4s (71 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 71s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 31s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s; cpu 508.9 s; waited 34 s of 85 s wall for a slot (40%), 241 s summed over jobs); 210 more green in the cache / OK [ran] [tree c7f2d2e77604] [world c30dcdb9a4] (2026-11-27T10:21:33Z)
- (step 1) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 72 tests in 113.2s (71 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 55s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 29s, Page.test_the_board_edit_mode_reorders_resizes_hides_and_restores_and_a_reload_keeps_it 28s; cpu 569.6 s; waited 98 s of 113 s wall for a slot (87%), 817 s summed over jobs); 210 more green in the cache / OK [ran] [tree c7f2d2e77604] [world c30dcdb9a4] (2026-11-27T10:23:31Z)
- (step 1) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 72 tests in 154.1s (71 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 87s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 30s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s; cpu 539.4 s; waited 115 s of 154 s wall for a slot (74%), 1188 s summed over jobs); 211 more green in the cache / OK [ran] [tree 83c1ddb16973] [world c30dcdb9a4] (2026-11-27T10:32:42Z)
- (step 2) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 72 tests in 161.6s (71 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 67s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 29s; cpu 534.0 s; waited 91 s of 162 s wall for a slot (56%), 899 s summed over jobs); 211 more green in the cache / OK [ran] [tree 83c1ddb16973] [world c30dcdb9a4] (2026-11-27T10:35:25Z)
- (step 2) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 172 tests in 148.8s (155 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 84s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 29s; cpu 577.7 s; waited 102 s of 149 s wall for a slot (69%), 1108 s summed over jobs); 102 more green in the cache; joined 2 (9 tests green in a run beside this one) / OK [ran] [tree d69a9b581c82] [world c30dcdb9a4] (2026-11-27T10:47:50Z)
- (step 2) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 72 tests in 96.8s (71 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 54s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 32s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 30s; cpu 496.2 s; waited 42 s of 97 s wall for a slot (43%), 260 s summed over jobs); 211 more green in the cache / OK [ran] [tree d69a9b581c82] [world c30dcdb9a4] (2026-11-27T10:52:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d69a9b581c82] (2026-11-27T10:56:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e6e977698c6a] (2026-11-27T11:07:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f6ab2e2d6a92] (2026-11-27T11:16:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f6ab2e2d6a92] (2026-11-27T11:16:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f6ab2e2d6a92] (2026-11-27T11:16:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f6ab2e2d6a92] (2026-11-27T11:16:26Z)
- (audit maintainer) `fm audit run (findings deferred to T-7321)` → ok [tree f6ab2e2d6a92] (2026-11-27T11:16:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5467ad5fd8b0] (2026-11-27T11:55:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5467ad5fd8b0] (2026-11-27T11:56:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5467ad5fd8b0] (2026-11-27T11:56:00Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b14039f48311] (2026-11-27T12:02:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b14039f48311] (2026-11-27T12:02:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b14039f48311] (2026-11-27T12:02:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2387d214a7c3] (2026-11-27T12:40:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2387d214a7c3] (2026-11-27T12:40:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2387d214a7c3] (2026-11-27T12:40:37Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2387d214a7c3] (2026-11-27T12:45:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2387d214a7c3] (2026-11-27T12:45:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2387d214a7c3] (2026-11-27T12:45:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e9f755d5d15d] (2026-11-27T12:48:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e9f755d5d15d] (2026-11-27T12:48:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e9f755d5d15d] (2026-11-27T12:48:25Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e9f755d5d15d] (2026-11-27T12:48:26Z)
- (audit intent) `fm audit run (findings deferred to T-7337)` → ok [tree e9f755d5d15d] (2026-11-27T12:48:26Z)
- (audit intent) `fm audit run (findings deferred to T-7337)` → ok [tree e9f755d5d15d] (2026-11-27T12:50:46Z)
- (audit adversary) `fm audit run (findings deferred to T-7337)` → ok [tree e9f755d5d15d] (2026-11-27T12:50:46Z)
- (audit edge) `fm audit run (findings deferred to T-7337)` → ok [tree e9f755d5d15d] (2026-11-27T12:50:46Z)
- (audit operator) `fm audit run (findings deferred to T-7337)` → ok [tree e9f755d5d15d] (2026-11-27T12:50:46Z)
- (audit maintainer) `fm audit run (findings deferred to T-7337)` → ok [tree e9f755d5d15d] (2026-11-27T12:50:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e9f755d5d15d] (2026-11-27T12:51:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e9f755d5d15d] (2026-11-27T12:51:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e9f755d5d15d] (2026-11-27T12:51:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 74c39e0272c8] (2026-11-27T12:56:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 74c39e0272c8] (2026-11-27T12:56:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 74c39e0272c8] (2026-11-27T12:56:33Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 74c39e0272c8] (2026-11-27T12:56:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 74c39e0272c8] (2026-11-27T12:58:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 74c39e0272c8] (2026-11-27T12:58:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 74c39e0272c8] (2026-11-27T12:58:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7a11a19abf2a] (2026-11-27T13:03:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7a11a19abf2a] (2026-11-27T13:03:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7a11a19abf2a] (2026-11-27T13:03:39Z)
- (audit intent) `fm audit run (findings deferred to T-7344)` → ok [tree 7a11a19abf2a] (2026-11-27T13:03:40Z)
- (audit maintainer) `fm audit run (findings deferred to T-7344)` → ok [tree 7a11a19abf2a] (2026-11-27T13:03:41Z)
- (audit intent) `fm audit run (findings deferred to T-7344)` → ok [tree 7a11a19abf2a] (2026-11-27T13:06:54Z)
- (audit adversary) `fm audit run (findings deferred to T-7344)` → ok [tree 7a11a19abf2a] (2026-11-27T13:06:55Z)
- (audit edge) `fm audit run (findings deferred to T-7344)` → ok [tree 7a11a19abf2a] (2026-11-27T13:06:55Z)
- (audit operator) `fm audit run (findings deferred to T-7344)` → ok [tree 7a11a19abf2a] (2026-11-27T13:06:55Z)
- (audit maintainer) `fm audit run (findings deferred to T-7344)` → ok [tree 7a11a19abf2a] (2026-11-27T13:06:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7a11a19abf2a] (2026-11-27T13:08:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7a11a19abf2a] (2026-11-27T13:08:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7a11a19abf2a] (2026-11-27T13:08:10Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7a11a19abf2a] (2026-11-27T13:08:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b0c98addba73] (2026-11-27T13:14:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b0c98addba73] (2026-11-27T13:14:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b0c98addba73] (2026-11-27T13:14:28Z)
- (audit intent) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:14:28Z)
- (audit maintainer) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:14:29Z)
- (audit intent) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:15:15Z)
- (audit adversary) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:15:15Z)
- (audit edge) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:15:15Z)
- (audit operator) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:15:15Z)
- (audit maintainer) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:15:15Z)
- (audit intent) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:16:37Z)
- (audit adversary) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:16:37Z)
- (audit edge) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:16:37Z)
- (audit operator) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:16:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T13:16:38Z)
- (audit intent) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:19:18Z)
- (audit adversary) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:19:18Z)
- (audit edge) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:19:18Z)
- (audit operator) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:19:19Z)
- (audit maintainer) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:19:19Z)
- (audit intent) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:26:05Z)
- (audit adversary) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:26:05Z)
- (audit edge) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:26:05Z)
- (audit operator) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:26:06Z)
- (audit maintainer) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:26:06Z)
- (audit intent) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:33:48Z)
- (audit adversary) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:33:49Z)
- (audit edge) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:33:49Z)
- (audit operator) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:33:49Z)
- (audit maintainer) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T14:33:50Z)
- (audit intent) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T15:23:36Z)
- (audit adversary) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T15:23:36Z)
- (audit edge) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T15:23:36Z)
- (audit operator) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T15:23:36Z)
- (audit maintainer) `fm audit run (findings deferred to T-7350)` → ok [tree b0c98addba73] (2026-11-27T15:23:36Z)
- (ac 1) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → exit 0 · Ran 205 tests in 578.0s (192 jobs, 14 at a time; slowest: PipelineLanesTrainFirst 102s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 36s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 32s; cpu 597.7 s; waited 547 s of 578 s wall for a slot (95%), 6928 s summed over jobs; left free slots to others: a priority run 153 s of 578 s wall); 135 more green in the cache / OK [ran] [tree 368db498cbbdda9657932c025b7b055815a9848c] [world c30dcdb9a4] (2026-12-01T16:23:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 368db498cbbd] (2026-12-01T16:34:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 368db498cbbd] (2026-12-01T16:34:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 368db498cbbd] (2026-12-01T16:34:07Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 368db498cbbd] (2026-12-01T16:34:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9cfc88a550f5] (2026-12-01T16:44:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9cfc88a550f5] (2026-12-01T16:45:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9cfc88a550f5] (2026-12-01T16:45:01Z)
- (ac 1) `python3 plugin/tests/run.py test_works_gallery test_site_build test_live` → ✗ exit 1 · run.py: no test matches test_works_gallery [ran] [world c30dcdb9a4] (2026-12-03T05:32:36Z)
- `python3 plugin/tests/run.py test_genesis.GenesisLive test_genesis.CardsDegraded` → ✗ exit 1 · Ran 29 tests in 82.5s (2 jobs, 16 at a time; slowest: GenesisLive 22s, CardsDegraded 0s; cpu 31.0 s; waited 18 s of 82 s wall for a slot (22%), 21 s summed over jobs) / FAILED (2 classes: test_genesis.GenesisLive, test_genesis.CardsDegraded) (start tree + this task's tests) [ran] [tree 4bf7034da722] [world c30dcdb9a4] (2026-12-03T13:28:02Z)
- `python3 plugin/tests/run.py test_genesis.GenesisLive test_genesis.CardsDegraded` → exit 0 · Ran 29 tests in 42.5s (2 jobs, 16 at a time; slowest: GenesisLive 24s, CardsDegraded 0s; cpu 33.9 s; waited 9 s of 43 s wall for a slot (20%), 9 s summed over jobs) / OK [ran] [tree 4bf7034da722] [world c30dcdb9a4] (2026-12-03T13:28:02Z)
- (audit intent) `builder self-review at tip 45e2c9ad02; lead check: trunk merged, criteria re-run in the lane` → python3 plugin/tests/run.py test_works_gallery test_site_build test_live -> Ran 280 tests, OK; test_genesis GenesisLive+CardsDegraded proved red at start tree, green now; gallery by type with both themes, pick/veto recorded with time, ranks move [tree 4bf7034da722] (2026-12-03T13:28:23Z)
- (audit adversary) `builder self-review at tip 45e2c9ad02; lead check: trunk merged, criteria re-run in the lane` → read live.py works_pick/_work and worksgallery render/THEME_FILE/valid_id: id fullmatch-validated, label allow-listed, act nonce required, render served with CSP default-src none + sandbox; client JS textContent only; export refuses linked folders before reading; no guard/consent files touched; no hole found [tree 4bf7034da722] (2026-12-03T13:28:23Z)
- (audit edge) `builder self-review at tip 45e2c9ad02; lead check: trunk merged, criteria re-run in the lane` → 280-test run covers empty store, unreadable works, oversize lines, links to /dev/zero, future-dated commits, bad FOREMAN_TOWER_GAP; all OK [tree 4bf7034da722] (2026-12-03T13:28:24Z)
- (audit intent) `builder self-review at tip 696260b0f0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_works_gallery test_site_build test_live: 341 tests OK; test_docs test_left_out test_fast_equiv: 234 tests OK; the gallery shows kept works by type in both themes and a pick or veto logs a row with its time [tree 9c50fef056e7] (2026-12-03T21:34:30Z)
- (audit adversary) `builder self-review at tip 696260b0f0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read live.py works_pick and /works routes and worksgallery ID regex: ids fullmatch a strict regex starting alnum (no path, no flag), label from a fixed set, act token gate, SVG served with default-src none and sandbox; no guard files touched, no secfindings section [tree 9c50fef056e7] (2026-12-03T21:34:31Z)
- (audit edge) `builder self-review at tip 696260b0f0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: 341 and 234 tests green after merging trunk; torn rows, missing store, bad offsets (ascii digit check, 9 digit cap) covered by tests in test_works_gallery and test_live [tree 9c50fef056e7] (2026-12-03T21:34:31Z)
## Log
- 2026-11-05T03:08:03Z created
- 2026-11-05T03:08:10Z set approved=True
- 2026-11-05T03:08:34Z blocked: approved; waits for a builder slot (lanes free as the merge queue lands)
- 2026-11-06T03:53:46Z unblocked
- 2026-11-18T21:00:22Z criterion 1 verify: `python3 plugin/tests/run.py test_design_works test_site_build test_live` → `python3 plugin/tests/run.py test_works_gallery test_site_build test_live`
- 2026-11-18T22:47:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3111.builder.md
- 2026-11-18T22:47:21Z focused
- 2026-11-18T22:47:21Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:40:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:54:40Z review nit (LOW) plugin/lib/sampo/worksgallery.py:320: load() keeps its cache as separate keys in a shared dict. It checks `_CACHE.get("key") == key`, then reads `_CACHE["works"]`. A second server thread running `_CACHE.clear()` then `update()` between the two reads leaves "works" missing, so the first request raises KeyError and returns a 500. The live server is threaded, and this fires when works.jsonl changes. Fix: Store one tuple, `_CACHE["v"] = (key, out)`, and read it once: `hit = _CACHE.get("v"); if hit and hit[0] == key: return hit[1]`.
- 2026-11-19T12:54:41Z review nit (LOW) docs/map/files-lib-4.md:21: The map entry says `sampo works pick` appends to the store's `labels.jsonl`. The code, the module docstring and the tests all use `picks.jsonl` (worksgallery.PICKS), so the map points a reader at a file that never exists. Fix: Change `labels.jsonl` to `picks.jsonl` in the entry.
- 2026-11-19T12:54:41Z review nit (LOW) plugin/lib/sampo/rune.py:1172: _refresh_works returns "works not refreshed" whenever after < before. When a writer drops a work (`kept: false`) the store's count falls below the committed export's, so the site's Works page stops updating, including new picks and vetoes, until the count climbs back. The comment says this guards against a smaller store, but a legitimately dropped work looks the same. Fix: Compare against the machine's own previous count (or the ids), or let the guard apply only when the store is empty or missing. Alternatively say in the note that a drop needs a manual `build.py --works`.
- 2026-11-19T15:13:12Z review nit (LOW) plugin/lib/sampo/worksgallery.py:320: load() keeps its cache as separate keys: it checks _CACHE.get("key") and then reads _CACHE["works"]. A threaded live-server request that runs _CACHE.clear() and update() between the two reads leaves "works" missing, so the first request raises KeyError and returns a 500. Fix: Store one tuple, _CACHE["v"] = (key, out), and read it once: hit = _CACHE.get("v"); if hit and hit[0] == key: return hit[1].
- 2026-11-19T15:13:13Z review nit (LOW) plugin/lib/sampo/rune.py:1712: _refresh_works returns "works not refreshed" whenever after < before. When a writer drops a work (kept: false), the count falls below the committed export's, so the site's Works page stops updating, including new picks and vetoes, until the count climbs back. Fix: Apply the guard only when the store is empty or missing, or compare against this machine's own previous count. Alternatively, say in the note that a drop needs a manual build.py --works.
- 2026-11-19T15:13:13Z review nit (LOW) docs/map/files-lib-4.md:21: The map entry says `sampo works pick` appends to labels.jsonl. The code and tests use picks.jsonl (worksgallery.PICKS). A grep found labels.jsonl at line 75 of the lane's copy, so the check may need a re-run after the merge. Fix: Change labels.jsonl to picks.jsonl in the entry.
- 2026-11-19T16:52:42Z check started on 8167d71c7 (pid 1006118, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3111.log)
- 2026-11-19T16:52:42Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:57:28Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T11:25:47Z its lane's check is red: test_site_sections.Built (tip 8167d71c7; no retry until the tip moves)
- 2026-11-21T21:22:31Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/cli.py
- 2026-11-22T04:01:27Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_0b99caae-e70-46 removed, work kept on worktree-wf_0b99caae-e70-46 — recovery 1 of 2: merge conflict
- 2026-11-22T04:01:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3111.builder.md
- 2026-11-27T10:11:52Z planning pass: scope site/pages.py, site/build.py, site/sections.css, plugin/lib/sampo/works.py, plugin/lib/sampo/worksgrow.py, plugin/tests/test_site_gallery.py
- 2026-11-27T10:11:54Z lane: ~/.claude/foreman.lanes/T-3111 on foreman/T-3111
- 2026-11-27T10:11:55Z focused
- 2026-11-27T10:12:03Z rewind: the working files (tree 9cb2ee1959a2) are back to before the proof of step(s) 2: reopened, their proofs kept as rewound
- 2026-11-27T10:14:28Z set scope=['site/pages.py', 'site/build.py', 'site/sections.css', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/worksgrow.py', 'plugin/tests/test_site_gallery.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/rune.py', 'plugin/lib/sampo/worksgallery.py', 'plugin/tests/test_live.py', 'plugin/tests/test_run.py', 'plugin/tests/test_genesis.py', 'plugin/web/live/index.html', 'plugin/web/live/live.css', 'plugin/web/live/works.html', 'plugin/web/live/works.js', 'plugin/web/live/works.css', 'site/works.js', 'plugin/lib/fmworksgallery.py', 'docs/map/files-lib-4.md', 'MASTER.md']
- 2026-11-27T10:14:30Z scope widened: the prior T-3111 commits (90f3e12c2, 8d851a4ac; the store, the live /works page, the cli pick verb, the rune refresh) cherry-picked onto this lane; their files are the gallery's own wiring
- 2026-11-27T10:51:36Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T11:16:29Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T11:47:56Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T12:02:33Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T12:11:57Z lane pilot: reviewed at 12d2b96fdeea, changes needed: waiting for the builder's next commit
- 2026-11-27T12:33:38Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T12:48:34Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T12:49:02Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-27T12:50:48Z lane pilot: Next: sampo next
- 2026-11-27T13:03:43Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T13:06:57Z lane pilot: Next: sampo next
- 2026-11-27T13:16:39Z lane pilot: Next: sampo next
- 2026-11-27T13:19:45Z blocked: the lane pilot gave up resolving its park; the pilot's findings: Next: sampo next (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T14:33:51Z lane pilot: Next: sampo next
- 2026-11-27T15:23:37Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/rune.py: r = subprocess.run([sys.executable, mine, flag, folder], cwd=wt, capture_output… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T15:29:40Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T15:29:40Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-01T15:52:27Z builder stopped: lane ~/.claude/foreman.lanes/T-3111 removed, work kept on foreman/T-3111
- 2026-12-01T15:52:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3111.builder.md
- 2026-12-01T15:54:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a1b3c1def0b3745d1: its start point is now this checkout's (was db29d0bb2); work done in the other is not in this diff
- 2026-12-01T15:54:37Z focused
- 2026-12-01T15:54:49Z focused
- 2026-12-01T16:13:55Z follow-ups settled: f-96000181 x
- 2026-12-01T16:13:58Z follow-ups settled: f-b3dc1621 x
- 2026-12-01T16:14:00Z follow-ups settled: f-388bd5a3 x
- 2026-12-01T16:45:05Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T17:15:45Z scope: CHANGELOG.md for the operator finding (user-visible verb and pages had no line); rune.py and test_genesis.py for the adversary/edge findings
- 2026-12-01T17:27:38Z round-2 fixes committed 955800278d on worktree-agent-a1b3c1def0b3745d1: adversary MEDIUM (link check before index read, works/cards/genesis), edge MEDIUM (future commit holds nothing; held works push re-arms kick without export via works_hold), LOWs: _gap fallback, held flag not substring, no-store note only with a works export on main, CHANGELOG line; labels-cache LOW dismissed (append-only log). Green: test_genesis, test_works_gallery+test_site_build+test_live+test_works_grow, test_site_gallery+test_design_works
- 2026-12-02T11:11:40Z blocked: T-3111 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T04:01:27Z (merge conflict); attempt 2 at 2026-11-27T10:48:27Z (?); attempt 3 at 2026-12-01T17:00:58Z (?)
- 2026-12-03T05:28:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1b3c1def0b3745d1 (branch foreman/T-3111, worktree-agent-a1b3c1def0b3745d1 kept: not merged); dropped: night pass: stopped lane (no process in it), branch worktree-agent-a1b3c1def0b3745d1 kept and rebuilt by a fresh builder
- 2026-12-03T05:30:18Z unblocked
- 2026-12-03T05:33:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3111.builder.md
- 2026-12-03T06:43:49Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-93: its start point is now this checkout's (was f2316e74e); work done in the other is not in this diff
- 2026-12-03T06:43:49Z focused
- 2026-12-03T06:44:45Z focused
- 2026-12-03T06:45:08Z focused
- 2026-12-03T13:28:25Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/rune.py: r = subprocess.run([sys.executable, mine, flag, folder], cwd=wt, capture_output… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T21:34:32Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/rune.py: r = subprocess.run([sys.executable, mine, flag, folder], cwd=wt, capture_output… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [x] FIX: wire the T-3110 writer to read rewrites.jsonl (style flags after 3 vetoes); worksgallery docstring says it does not yet (T-3111 follow-up) (f-96000181 folded)
- [x] FIX: rune._refresh_works skips publish silently when the works store is absent; surface it (T-3111 follow-up) (f-b3dc1621 folded)
- [x] FIX: site/build.py standalone store default is the state dir; only correct when run with SAMPO_WORKS (T-3111 follow-up) (f-388bd5a3 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-3110 [FEATURE M, planned, 2 steps] Design works part 2: a types grid and the writer loop: best of N, critique of the render, revise, pairwise rank (T-3104)
- T-4662 [FEATURE M, done, 1 steps] Foresight part A (T-4185): sampo ahead writes checked predictions of the user's next steer as rows — lesson: A foresight feature is onl…
- playbook Design direction before pixels (fm playbooks show ui/design-direction)
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- the similar finished task took 1 steps
## Close fields
CHANGELOG: The Works page on the site and on the live board shows every kept work by type with its render in both themes, and `sampo works pick ID pick|veto` records the user's verdict with the time so ranks move and a style with three vetoes is flagged for a rewrite (T-3111).
TITLE: Works gallery by type with picks and vetoes that move ranks (T-3111)
LESSON: A new reader module should read the store path under both the SAMPO_ and FOREMAN_ names, since sampo.core renames the first at import, and a new env name must be added to the test suite's classified-name list.
NUMBERS: none: a new feature, no before-and-after metric.
DOCS: MASTER.md (fmworksgallery bullet), docs/map/files-lib-4.md (fmworksgallery entry)
## Preflight
Changed in scope since this was planned (2026-11-05): MASTER.md, docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/live.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/works.py, plugin/lib/sampo/worksgrow.py, plugin/tests/test_genesis.py…; re-ground the plan against them before editing
