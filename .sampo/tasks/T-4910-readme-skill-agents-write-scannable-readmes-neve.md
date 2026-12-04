---
id: T-4910
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-17T17:30:21Z
updated: 2026-11-19T15:31:39Z
base: eafb2bbffb64ef31c443b1331c6ed0237e79b6df
lane_stop: merged 2026-11-18T02:36:30Z
lane_stop_tip: 24f85f461278e2ebb58b6973f27654621e25f19c
base_tree: 0e45abdaf5fbf90161267778e72dbff481ea89a7
verified: strong
unproven: [docs, red]
lane_verified: 4cea97f3643ba409a0f70961ea1b5ecb1c4b56d3
---
# README skill: agents write scannable READMEs, never walls of text; sampo readme check flags them (user 2026-11-17: 'make it so the agents don't write READMEs with walls of text')
## Raw request
> README skill: agents write scannable READMEs, never walls of text; sampo readme check flags them (user 2026-11-17: 'make it so the agents don't write READMEs with walls of text')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo readme check names each wall of text in a README (a paragraph over 80 words, more than 3 prose paragraphs in a row with no list, table, code or figure between, an opening over 120 words before the first section) with its line, exit 1 — verify with `python3 plugin/tests/run.py test_readme`
- [x] the write-docs and readme-visuals skills and the docs playbook give the README shape (one-line pitch, figure, install in 10 lines, bullets and tables for lists, short paragraphs, details in linked pages) and say to run the check — verify with `grep -c 'wall of text' plugin/skills/write-docs/SKILL.md plugin/skills/playbooks/references/context/docs.md`
## Non-goals
## Approach (options → choice → why)
A complete version has: the README shape in the skills (one-line pitch, a figure, install and first command in ten lines, bullets and tables for lists, paragraphs of three sentences at most, depth moved to linked pages), and a check that holds it, so the rule is not memory alone.
Approaches: (1) skill text only: cheap, unenforced; (2) skill text plus structural findings in sampo readme check (paragraph words, prose runs, the opening's length): deterministic, cheap, runs where figures are already checked; (3) a local model scores readability: costs a model call per check, and length is structure, not meaning, so a count is honest; (4) a hook that refuses README writes with walls of text: blocks drafts mid-work.
Choice: (2). Rejected: 1 (a rule with no check drifts), 3 (cost for what counting answers), 4 (too intrusive while drafting).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: walls of text named by readme.check
2. [x] readme.check's prose findings
3. [x] skills and playbook: the README shape and the check
4. [x] docs map line, check, review
## Resume here
## Docs impact
plugin/skills/write-docs/SKILL.md, plugin/skills/readme-visuals/SKILL.md, the docs playbook context, docs/map/files-lib-3.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_readme.Check` → red as expected (exit 1) · Ran 4 tests in 4.8s (1 jobs, 8 at a time; slowest: Check 0s; cpu 4.1 s) / FAILED (1 classes: test_readme.Check) [ran] [tree 7499382a5bc3] [world c30dcdb9a4] (2026-11-17T17:31:34Z)
- (step 2) `python3 plugin/tests/run.py test_readme test_docs test_skills` → exit 0 · Ran 114 tests in 77.6s (41 jobs, 8 at a time; slowest: Rendered 56s, Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Diagram 3s; cpu 96.7 s; waited 27 s of 78 s wall for a slot (35%), 113 s summed over jobs); 60 more green in the cache / OK [ran] [tree 00f0b2738ab9] [world c30dcdb9a4] (2026-11-17T17:34:56Z)
- (step 3) `grep -c 'wall of text' plugin/skills/write-docs/SKILL.md plugin/skills/playbooks/references/context/docs.md plugin/skills/readme-visuals/SKILL.md` → exit 0 · plugin/skills/playbooks/references/context/docs.md:3 / plugin/skills/readme-visuals/SKILL.md:1 [ran] [tree 00f0b2738ab9] [world c30dcdb9a4] (2026-11-17T17:35:08Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_shape test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ahead test_ambient test_audit test_audit_run test_autonomy_user test_away test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_bus test_callcards test_cards_at_prompt test_cargo_disk test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_evidence_quality test_evidence_tail test_evolve test_exam test_execution test_export test_extras test_fast_equiv test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flywheel test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_state_key test_guard_try test_guard_verb test_hand_close_covered test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_map_room test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_recover test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research test_research_rigor test_resilience test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_cache test_runtime test_safety test_safety_gate test_sampo_spelling test_scaffold test_scene test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_serve test_session_care test_session_fixes test_setup test_shade test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_sampo test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_statusline_ui test_steer test_steer_two_questions test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_verbs_in_lane test_taste test_taste_ledger test_tidy test_todo test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_playbook_check.Repo · Ran 8972 tests in 5105.1s (3819 jobs, 8 at a time; slowest: LeanKindGateGuardAllow 37s, ExamGen.test_exists_parts_and_trigger_scenarios_render_check_and_grade 32s, TrunkMoves 31s; cpu 5099.4 s; waited 5079 s of 5105 s wall for a slot (99%), 32292 s summed over jobs; left free slots to others: a priority run 15 s, fair share 15 s of 5105 s wall); 1659 more green in the cache; joined 75 (218 tests green in a run beside this one) / FAILED (1 classes: test_playbook_check.Repo) [ran] [tree ad672c74fdee] [world c30dcdb9a4] (2026-11-17T19:57:41Z)
- (audit intent) `read the merged diff 4cea97f36 against the user's ask (agents don't write READMEs with walls of text): the write-docs and readme-visuals skills and the docs playbook now give the shape, and sampo readme check names each wall by line` → matches: the shape is in all three places agents read, and the check makes it hold (paragraph over 80 words, 3+ prose paragraphs in a row, opening over 120 words) [tree 4e7f8a0bc60c] (2026-11-18T02:42:03Z)
- (audit edge) `fenced and indented code, setext headings, tables, HTML, figures, lists, link targets in word counts (test_readme's 27 new lines), and the train's gate on 559 affected modules` → code, tables, lists and figures never count as prose; link targets and tags don't count as words; the train's gate went green with it [tree 4e7f8a0bc60c] (2026-11-18T02:42:03Z)
- (step 4) `python3 plugin/tests/run.py test_readme test_docs` → exit 0 · Ran 54 tests in 69.1s (18 jobs, 8 at a time; slowest: Rendered 60s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, Diagram 4s; cpu 90.2 s; waited 60 s of 69 s wall for a slot (86%), 268 s summed over jobs); 178 more green in the cache / OK [ran] [tree 4e7f8a0bc60c] [world c30dcdb9a4] (2026-11-18T02:43:37Z)
- (ac 1) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 8 at a time; slowest: ; cpu 2.7 s); 52 more green in the cache / OK [ran] [tree 4e7f8a0bc60c] [world c30dcdb9a4] (2026-11-18T02:43:49Z)
- (ac 2) `grep -c 'wall of text' plugin/skills/write-docs/SKILL.md plugin/skills/playbooks/references/context/docs.md` → exit 0 · plugin/skills/write-docs/SKILL.md:2 / plugin/skills/playbooks/references/context/docs.md:3 [ran] [tree 4e7f8a0bc60c] [world c30dcdb9a4] (2026-11-18T02:43:49Z)
## Log
- 2026-11-17T17:30:21Z created
- 2026-11-17T17:30:27Z lane: ~/.claude/foreman.lanes/T-4910 on foreman/T-4910
- 2026-11-17T17:31:34Z start point recorded late (no focus had kept one): its diff starts at d5c2e07
- 2026-11-17T20:32:31Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 548 affected test module(s), failing test_playbook_check.Repo; blamed: bisection, 3 probe(s) of only test_playbook_check.Repo
      not run class: test_session_fixes.AtomicWrite
      not run class: test_settings.PreviewApp
      not run class: test_setup.FmLink
      not run class: test_site_build.ModelBench
      not run class: test_site_build.PortTools
      not run class: test_site_build.ProductLines
      not run class: test_statusline_ui.Palette
      not run class: test_taste_ledger.Surfaces
      not run class: test_urge_is_no_task.Text
      not run class: test_brainstorm_skill.Canary
      not run class: test_modmutate.Flips
      not run class: test_piped_gate_hint.RefusalNamesTheCommand
      not run class: test_site_build.Motion
      not run class: test_verify_strength.VerifyStrength
      not run class: test_guard_hardening.Landlock
- 2026-11-17T22:08:21Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 548 affected test module(s), failing test_playbook_check.Repo; blamed: bisection, 3 probe(s) of only test_playbook_check.Repo
      not run class: test_session_fixes.AtomicWrite
      not run class: test_settings.PreviewApp
      not run…
- 2026-11-18T02:36:30Z merged foreman/T-4910 in merge train
- 2026-11-18T02:44:01Z done
- 2026-11-18T04:48:26Z verified: the full suite is green on 1dad56cb3, which contains 4cea97f36
- 2026-11-19T15:31:39Z lane removed: ~/.claude/foreman.lanes/T-4910
## Follow-ups captured
## Close fields
CHANGELOG: The docs skills now give READMEs a scannable shape (short sections, lists and tables, a quick start first), and sampo readme check names each wall of text by line (T-4910).
TITLE: READMEs are scanned, never walls of text (T-4910)
LESSON: A writing rule only holds when a check can name the breach: the skill text says the shape, and sampo readme check finds each wall by line so a session sees it before the user does.
NUMBERS: none: a check and skill text, no measured metric
DOCS: plugin/skills/write-docs/SKILL.md, plugin/skills/readme-visuals/SKILL.md, the docs playbook context, docs/map/files-lib-3.md
WHY-NOT-CAUGHT: none: nothing measured README paragraph length before; the user saw walls of text first
## Measurements
none: a check and skill text, no measured metric
## Why not caught
none: nothing measured README paragraph length before; the user saw walls of text first
## Lessons
- A writing rule only holds when a check can name the breach: the skill text says the shape, and sampo readme check finds each wall by line so a session sees it before the user does.
## Files touched
- docs/map/files-lib-3.md
- plugin/lib/sampo/readme.py
- plugin/skills/playbooks/references/context/docs.md
- plugin/skills/readme-visuals/SKILL.md
- plugin/skills/write-docs/SKILL.md
- plugin/tests/test_readme.py
