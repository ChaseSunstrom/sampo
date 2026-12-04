---
id: T-3662
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-3659]
source: user
created: 2026-11-07T16:28:36Z
updated: 2026-11-08T19:00:26Z
builder_model: haiku
base: 3d198acb624fc1e6a38489eab38031dc484b77ac
base_tree: 8c33d1d5a3172f0bec9a9048b251dea895d898f9
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T22:15:50Z
plan0_scope: []
builder_returned: 2026-11-08T00:34:46Z
lane_stop: merged 2026-11-08T03:34:54Z
lane_verified: 2fef703b5baac28946dc8c808bed7ef4e99b80ab
verified: strong
unproven: [docs, meaning]
---
# UI/SVG panel card skills: calling cards that render each Board panel kind (cluster…
## Raw request
> UI/SVG panel card skills: calling cards that render each Board panel kind as a static SVG in the board style from typed data, verified by check.py, plus a visuals skill that sends every visual through them.
> 2026-11-07 (user): "can we create a skill or something to create panes/diagrams like this (and somewhat different too), for other projects/architectures as well?"
## Interpretation
Reading 1 (chosen): a reusable panel kit any project can use. A typed JSON spec of panels renders each panel as a picture of a mechanism in the Board look or another style. The kinds are: cluster graph, flow/Sankey funnel through a gate, page → output transform, dotted globe over a histogram, pipeline lanes, file tree + doc card, terminal + status table, tanks/gauges, an orbit of nodes, a core map, a timeline river, a gate splitting into allowed and refused streams, and architecture boxes with flowing packets. It writes static SVG (dark and light) for READMEs and docs, and a skill drives it. This task is part 1, the kit and the renderer; T-3733 reads a project into a spec and adds the skill; T-3734 adds animated-page and terminal outputs. Reading 2 (ruled out): a prompt-only skill where the agent hand-draws SVG each time. Every project's panels would differ in quality, nothing would be verified, and small models couldn't do it (calling cards: verified generators small models call).
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo panels render SPEC.json writes one SVG per panel, dark and light, for each of the 13 panel kinds; each passes sampo works check and a structure test, with no network, no fonts fetched, and nothing but the spec's own words — verify with `python3 plugin/tests/run.py test_panels`
- [x] three styles from tokens: board (the Board's neon on navy, the default), blueprint (cyan line work on deep blue) and paper (ink on warm white); a project's DESIGN.md or CSS colours override them — verify with `python3 plugin/tests/run.py test_panels`
- [x] each kind is a calling card with typed inputs (sampo card), so a small model fills the data and the generator draws; a bad spec is refused with the field named — verify with `python3 plugin/tests/run.py test_panels test_cards`
## Non-goals
- The visuals skill that sends every visual through the kit, and reading other projects/architectures into panels: T-3733 (part 2, depends on this).
- The animated page and terminal outputs ("panes … and somewhat different too"): T-3734 (part 3). This task's three styles cover "somewhat different" for static panels.
## Approach (options → choice → why)
1) A stdlib Python kit, plugin/lib/sampo/panels.py: one draw function per kind from a typed spec, into SVG with the Board chrome (numbered chip, UPPERCASE title, corner brackets, footer stat) and style tokens. readme.diagram's panel() seam calls it. Likely: one verified renderer shared by READMEs, the site and the Board. Fails if: SVG text metrics without fonts make labels overflow (mitigation: monospace advance widths and truncation with an ellipsis). 2) Port board.js's canvas panels to SVG through a headless browser. Fails if: it needs Chromium per render, which is slow and missing on CI. 3) Use what exists: readme.py's diagram() (dark and light SVG from a spec, T-3703) and board-tokens.json. Likely: the base for architecture boxes and the palettes. Fails if: it is stretched to every kind without a kit, so 13 kinds end up in one function. 4) Do less: only a skill doc telling agents to hand-draw SVG. Fails if: quality and checks vary per run, and small models can't use it. Choice 1 on 3's base (80%): extend readme.diagram's seam into a kit, one function per kind.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: every kind renders dark and light from a sample spec and passes works check; a bad spec is refused naming the field; styles and project colours apply
2. [x] panels.py: spec types, chrome, tokens and styles, and the 13 kinds as SVG
3. [x] sampo panels render and calling cards per kind; readme.diagram's panel() uses the kit
4. [x] QA: a contact sheet of all 13 kinds × 3 styles, put next to the Board reference; render numbers
## Resume here
<!-- auto -->
- 2026-11-08T00:14:38Z steps 4/4 done
- git: worktree-agent-ab43f218abecef82d; 21 uncommitted: MASTER.md, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/readme.py, plugin/cards/_lib/panelkit.py, plugin/cards/panel-arch/, plugin/cards/panel-cluster/, plugin/cards/panel-coremap/, plugin/cards/panel-filetree/, plugin/cards/panel-funnel/
- touched since last checkpoint: plugin/tests/test_panels.py, plugin/lib/fmpanels.py
## Docs impact
MASTER.md bullet and docs/map/files-lib-3.md line for the new sampo.panels module
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 20 tests in 222.9s (14 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 23s, Cards.test_a_card_draws_the_pair_and_its_generator_names_a_deep_bad_field 3s, Project.test_rend [ran] [tree c9656b81f3c3] [world 3c28630d6b] (2026-11-07T23:35:39Z)
- (step 2) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 8 tests in 413.6s (8 jobs, 16 at a time; slowest: Project.test_both_pass_works_check_rendered 26s, Project.test_render_writes_dark_and_light_per_panel_and_a_second_run_is_identical 1s, Project.tes [ran] [tree c9656b81f3c3] [world 3c28630d6b] (2026-11-07T23:42:37Z)
- (step 3) `python3 plugin/tests/run.py test_panels test_cards test_readme` → exit 0 · Ran 40 tests in 408.6s (22 jobs, 16 at a time; slowest: Rendered 107s, Shots 13s, Diagram.test_both_pass_works_check_rendered 7s); 19 more green in the cache / OK [ran] [tree c9656b81f3c3] [world 3c28630d6b] (2026-11-07T23:49:27Z)
- (step 4) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 3 tests in 147.3s (2 jobs, 16 at a time; slowest: Specs 0s, Motion 0s); 17 more green in the cache / OK [ran] [tree c9656b81f3c3] [world 3c28630d6b] (2026-11-07T23:51:56Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_profile test_progress test_projects test_prompt_lock test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_stale test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_rename_aliases.RenameAliases, test_core.LazyPatterns, test_left_out.LeftOut · Ran 7451 tests in 897.5s (1774 jobs, 16 at a time; slowest: Page.test_the_board_takes_two_columns_on_a_tablet 117s, Page.test_the_board_takes_one_column_on_a_phone 94s, Long 76s); 87 more green in the [ran] [tree c9656b81f3c3] [world 3c28630d6b] (2026-11-08T00:07:04Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_profile test_progress test_projects test_prompt_lock test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_stale test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_live_page.Page.test_the_network_view_draws_three_columns_and_pulses_on_a_new_flow_at_both_widths, test_left_out.LeftOut, test_core.LazyPatterns · Ran 2561 tests in 596.9s (1431 jobs, 16 at a time; slowest: Rendered 145s, Page.test_the_board_takes_two_columns_on_a_tablet 116s, Page.test_the_board_takes_one_column_on_a_phone 99s); 4978 more green [ran] [tree daff5d67fa63] [world 3c28630d6b] (2026-11-08T00:26:49Z)
- (audit self) `merged foreman/build into its branch (it carried T-3703's earlier version, without 395da7b31's lazy hook patterns and left-out list wording); test_core LazyPatterns and test_left_out, the train's two red classes, now green in its worktree` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:25:27Z)
- (audit intent) `13 mechanism panels as calling cards that render each Board panel kind, as its request asked; screenshots reviewed before its first train` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:25:27Z)
- (audit self) `the 20:33 train left it out on test_readme.Diagram: the kit's chrome (now drawing readme.panel) never adjusted the chip fill, so a light diagram's chip read 4.29:1; fixed in 09fd54718 as readme.panel did (fill moved to 4.6:1), merged foreman/build again; test_readme, test_panels, test_core and test_left_out green` → no issues [tree 41ca6f323242] (2026-11-08T02:59:35Z)
- (audit intent) `13 mechanism panels as calling cards render each Board panel kind, and readme diagrams draw their groups with the same chrome` → no issues [tree 41ca6f323242] (2026-11-08T02:59:35Z)
- (audit intent) `read the landed merge diff (60 files): panelkit.py draws 13 kinds from a typed spec in board, blueprint and paper styles, each kind has a card dir (card.json, gen.py, check.py, tests.json) plus sampo panels render/sheet in panels.py, and readme.panel now delegates to the kit chrome; matches the three criteria in the brief` → no issues [tree 281b9f00f686] (2026-11-08T04:23:52Z)
- (audit adversary) `read panelkit.py, panels.py and readme.py: every spec word goes through html.escape(quote=True), check_svg refuses href/src/on*/url(/http attributes and script/foreignObject/image/style elements, render refuses a spec holding private text (readme.private_hits) before drawing, files are written only after all panels pass the gates, repo colours come through readme.palette` → no issues [tree 281b9f00f686] (2026-11-08T04:23:52Z)
- (audit edge) `read the draw functions and validate: labels are cut with fit() to a width, points are clamped inside the box (cluster min/max 6), a bad spec is refused with the field path, drawing is deterministic (seeded rng from labels), the sheet and per-panel paths create directories, and test_panels covers empty, deep-bad-field and both schemes` → no issues [tree 281b9f00f686] (2026-11-08T04:23:52Z)
- (ac 1) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 5 tests in 21.0s (1 jobs, 16 at a time; slowest: Render 1s); 40 more green in the cache / OK [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:35:27Z)
- (ac 2) `python3 plugin/tests/run.py test_panels` → exit 0 · Ran 5 tests in 21.0s (1 jobs, 16 at a time; slowest: Render 1s); 40 more green in the cache / OK [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:35:27Z)
- (ac 3) `python3 plugin/tests/run.py test_panels test_cards` → exit 0 · Ran 0 tests in 6.0s (0 jobs, 16 at a time; slowest: ); 106 more green in the cache / OK [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:35:27Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:35:27Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 65eea1a3e)` → as recorded before the merge, after lane tip 65eea1a3e [tree a50b804d23b0] (2026-11-08T06:35:27Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 65eea1a3e)` → as recorded before the merge, after lane tip 65eea1a3e [tree a50b804d23b0] (2026-11-08T06:35:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 65eea1a3e)` → as recorded before the merge, after lane tip 65eea1a3e [tree a50b804d23b0] (2026-11-08T06:35:27Z)
## Log
- 2026-11-07T16:28:36Z created
- 2026-11-07T16:28:40Z set depends_on=['T-3659']
- 2026-11-07T22:15:03Z planned: it has criteria and steps
- 2026-11-07T22:15:04Z set tier=M
- 2026-11-07T22:15:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3662.builder.md
- 2026-11-07T22:15:50Z focused
- 2026-11-07T22:15:50Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T00:27:09Z close fields from the foreman:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T02:45:32Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 386 affected test module(s), failing test_readme.Diagram; blamed: bisection, 2 probe(s) of only test_readme.Diagram
      ✗ contrast: 4.29:1 (bar 4.5:1)
      - unique: a figure: told apart by its text (bar > 4 of 576 cells off by > 96/255 from every earlier work that passed)
    1 of 2 works passed
    
    
    ----------------------------------------------------------------------
    Ran 4 tests in 6.529s
    
    FAILED (failures=1)
    
      failed class: test_readme.Diagram
    
    Ran 6764 tests in 357.3s (1566 jobs, 16 at a time; slowest: JudgmentKinds 70s, Rendered 58s, Ship 48s); 868 more green in the cache
    
    FAILED (1 classes: test_readme.Diagram)
- 2026-11-08T03:34:54Z merged worktree-agent-ab43f218abecef82d in merge train
- 2026-11-08T03:36:44Z verified: the full suite is green on b69c1086f, which contains 2fef703b5
- 2026-11-08T06:37:13Z done
- 2026-11-08T06:37:16Z committed a79e46367 (1 file)
- 2026-11-08T06:37:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab43f218abecef82d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3659 [FEATURE L, active, 9 steps] Live view Board: the reference board look (numbered neon panels, animated mechanisms) from one shared panel kit, every panel a real S…
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- T-3731 [FEATURE M, planned, 4 steps] Live Board: five new picture panels on real data: SESSIONS (every live session orbiting the machine, context ring gauges), ASKS (the…
- decision 2026-10-16: Pane remake drops spend-by-feature, bench, research, vetoes, files churn and the week's skills list; skill calls get a lane in Activity; small meter…
## Close fields
CHANGELOG: Panel kit: `sampo panels render` draws 13 mechanism panels (cluster, funnel, transform, globe, lanes, filetree, terminal, tanks, orbit, coremap, river, gate, arch) as static SVGs in board, blueprint and paper styles, each a typed calling card (T-3662)
TITLE: Panel kit: 13 mechanism panels as calling cards (T-3662)
LESSON: When one function's output must stay valid standalone and nested (bracket overhang), make the overhang a parameter and test the rendered clip gate, not just the XML.
NUMBERS: none: a new feature with no prior metric
DOCS: MASTER.md bullet and docs/map/files-lib-3.md line for the new sampo.panels module
## Measurements
none: a new feature with no prior metric
## Lessons
- When one function's output must stay valid standalone and nested (bracket overhang), make the overhang a parameter and test the rendered clip gate, not just the XML.
## Files touched
- plugin/cards/_lib/panelkit.py
- plugin/tests/test_panels.py
- plugin/lib/sampo/panels.py
- plugin/lib/fmpanels.py
- plugin/lib/sampo/cli.py
- .fm-scratch/mkcards.py
- plugin/cards/panel-arch/card.json
- plugin/cards/panel-arch/check.py
- plugin/cards/panel-arch/gen.py
- plugin/cards/panel-arch/tests.json
- plugin/cards/panel-cluster/card.json
- plugin/cards/panel-cluster/check.py
- plugin/cards/panel-cluster/gen.py
- plugin/cards/panel-cluster/tests.json
- plugin/cards/panel-coremap/card.json
- plugin/cards/panel-coremap/check.py
- plugin/cards/panel-coremap/gen.py
- plugin/cards/panel-coremap/tests.json
- plugin/cards/panel-filetree/card.json
- plugin/cards/panel-filetree/check.py
- plugin/cards/panel-filetree/gen.py
- plugin/cards/panel-filetree/tests.json
- plugin/cards/panel-funnel/card.json
- plugin/cards/panel-funnel/check.py
- plugin/cards/panel-funnel/gen.py
- plugin/cards/panel-funnel/tests.json
- plugin/cards/panel-gate/card.json
- plugin/cards/panel-gate/check.py
- plugin/cards/panel-gate/gen.py
- plugin/cards/panel-gate/tests.json
## Outcome
verb:panels

Read it: sampo outcomes --silent
