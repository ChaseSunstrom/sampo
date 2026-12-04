---
id: T-4353
type: CLEAN
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T18:04:17Z
updated: 2026-11-12T15:09:17Z
base: 0cea00fbaf48cb8432213f1eab2cb9d296150e2d
accepted_at: 1794487989.2
inferred_deps: [T-4221, T-4222, T-4223]
inferred_why: T-4221: named in its request; T-4222: named in its request; T-4223: named in its request
group: big-tier duplicate code and merge
lane_stop: merged 2026-11-12T13:50:37Z
lane_stop_tip: e0a58336cf104bff0fc872836d45eba0e558c79c
base_tree: d0421f2a10388a0af0f8a095ceca06dbdebf2f37
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-12T14:47:51Z
plan0_scope: []
lane_verified: e875b28e2e1923e394337efbf59fedca70c83ebd
verified: strong
---
# Integrate big tiers part C (T-4222) with part B's review fixes (T-4221) and part D (T-4223): one merged branch
## Raw request
> Integrate big tiers part C (T-4222) with part B's review fixes (T-4221) and part D (T-4223): one merged branch
## Interpretation
The three big-tier lanes each edited docs/map/files-lib-4.md, MASTER.md, big.py or cli.py; builders may not merge (fm-builder.md) and the session's guard refuses the main session in a builder's lane (T-4340), so nothing can bring them together where they are. The main session merges the three reviewed tips in a lane of its own and lands that one branch; T-4221, T-4222 and T-4223 are then merged by ancestry and close by hand. Non-goal: any new behaviour beyond what the three branches hold, except the one reader of a big task's children.
## Assumptions (confidence)
## Acceptance criteria
- [x] the three branches are merged on one branch with every conflict resolved by keeping both sides' behaviour — verify with `python3 plugin/tests/run.py test_big_plan test_big_run test_big_turn test_big_tiers`
- [x] the suites of the files the conflicts touched stay green — verify with `python3 plugin/tests/run.py test_lanes test_cli test_hooks test_bench_hooks`
## Non-goals
## Approach (options → choice → why)
1) one lane, three merges in order B-fixes, D, C, conflicts resolved by hand, the big suites run on the result (chosen: it is the only path that exists today). 2) wait for sampo lane sync (T-4349) and the guard fix (T-4340): hours, and T-4246 and T-4224 wait behind it. 3) ask each builder to move its lines apart: works for a docs line (done for T-4223), not for two edits of one function. Choice: 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] merge worktree-agent-a6a848dce7fdde597, worktree-agent-a33775daccc59bcc6 and worktree-agent-a385d229f5cb42fc0 in a lane; resolve docs/map/files-lib-4.md, MASTER.md, plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py
2. [x] big.kids_of and bigview._kids read children through T-4221's big._have; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-12T14:49:25Z steps 2/2 done
- git: foreman/build; 1 uncommitted: CHANGELOG.md
## Docs impact
MASTER.md and docs/map/files-lib-4.md hold both sides' lines
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_big_plan test_big_run test_big_turn test_big_tiers` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: TiersUnchanged 0s; cpu 2.9 s); 121 more green in the cache / OK [ran] [tree e963158981ef] [world c30dcdb9a4] (2026-11-11T18:06:22Z)
- (step 2) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree e963158981ef] [world c30dcdb9a4] (2026-11-11T18:06:39Z)
- (ac 1) `python3 plugin/tests/run.py test_big_plan test_big_run test_big_turn test_big_tiers` → exit 0 · Ran 12 tests in 5.0s (10 jobs, 16 at a time; slowest: Lane 2s, BigStatus.test_a_child_closed_by_finish_reports_its_real_minutes_and_attempts_status 2s, BigStatus.test_closing_the_big_task_appends_one_ [ran] [tree e963158981ef] [world c30dcdb9a4] (2026-11-11T18:06:44Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes test_cli test_hooks test_bench_hooks` → exit 0 · Ran 768 tests in 104.7s (474 jobs, 16 at a time; slowest: PreToolUse 12s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, NoTaskGateMulti.test_at_stop_the_requests_with_evidenc [ran] [tree e963158981ef] [world c30dcdb9a4] (2026-11-11T18:08:29Z)
- (audit intent) `I merged the three reviewed tips (T-4221 e630d3818, T-4223 f086e2ebe, T-4222 446e9fe10) and resolved four hunks by hand: big.cmd_big's dispatch table and the sampo big parser now hold all eight actions with T-4223's 'only status takes no ID' rule covering run and sync; the two docs files keep both sides; test_big_plan, test_big_run, test_big_turn and test_big_tiers ran on the result: 125 green` → met: one branch holds all three; each side's reviewed behaviour is unchanged [tree e963158981ef] (2026-11-11T18:08:30Z)
- (audit edge) `T-4222's parser had ID required and T-4223's made it optional for status --all: with the merged optional ID, run, sync, plan, check, expand, estimate and report without an ID are refused by cmd_big's own check; no docs line is over 2000 characters; the three readers of a big task's children still differ for an archived child and for one made just before a kill` → holds; the one-reader change is captured as T-4354 and not made in a merge [tree e963158981ef] (2026-11-11T18:08:30Z)
- (step 1) `python3 plugin/tests/run.py test_big_plan test_big_run test_big_turn test_big_tiers` → exit 0 · Ran 62 tests in 10.4s (13 jobs, 16 at a time; slowest: Check 5s, Expand 4s, Gate 4s; cpu 19.7 s; waited 10 s for a slot); 63 more green in the cache / OK [ran] [tree cda2bceaa874] [world c30dcdb9a4] (2026-11-11T18:37:56Z)
- (step 2) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree cda2bceaa874] [world c30dcdb9a4] (2026-11-11T18:38:19Z)
- (ac 1) `python3 plugin/tests/run.py test_big_plan test_big_run test_big_turn test_big_tiers` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 125 more green in the cache / OK [ran] [tree cda2bceaa874] [world c30dcdb9a4] (2026-11-11T18:38:22Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes test_cli test_hooks test_bench_hooks test_docs test_left_out test_rename_aliases test_run` → exit 0 · Ran 949 tests in 100.7s (528 jobs, 16 at a time; slowest: Stop 31s, TaskLifecycle 19s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 16s; cpu 408.6 s; waited 364 s for a slot); 234 more [ran] [tree cda2bceaa874] [world c30dcdb9a4] (2026-11-11T18:40:04Z)
- (audit intent) `the three reviewed tips merged (T-4221 e630d3818, T-4223 f086e2ebe, T-4222 446e9fe10), four hunks resolved by hand, then the four repo-shape gaps train 4 found in part D fixed in one commit (the bigview shim, the turn budget as an operator switch, joinmore for the milestone list); test_big_plan, test_big_run, test_big_turn, test_big_tiers and the four blamed classes ran on the result` → met: one branch holds all three, each side's reviewed behaviour unchanged, and the whole-repo checks that dropped it are green [tree cda2bceaa874] (2026-11-11T18:40:04Z)
- (audit edge) `with the merged optional ID, run, sync, plan, check, expand, estimate and report without an ID are refused by cmd_big's own check; a GIANT task with more than four ready milestones now names four and says how many it left out; an operator's FOREMAN_BIG_HOLD_S no longer reaches a test class (the hold tests set their own); the three readers of a big task's children still differ for an archived child and one made just before a kill` → holds; the one-reader change is T-4354 [tree cda2bceaa874] (2026-11-11T18:40:04Z)
- (audit edge) `its parked criterion (test_lanes test_cli test_hooks test_bench_hooks) rerun in the lane after merging the trunk: 770 tests green; the red was the land's environment fault (T-4455), not the lane's diff` → no change to the lane's work; the earlier review stands [tree dc18ca7805e2] (2026-11-12T09:43:50Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_help test_helpers_env test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_f test_round_i test_run test_run_cache test_run_cpu test_run_join test_run_record test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slots test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_parse test_smith_record test_smith_small test_smith_survey test_smith_think test_smoke test_smoke_profiles test_snapshots test_spar test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads test_workflows && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 7.7s (0 jobs, 16 at a time; slowest: ; cpu 6.2 s); 24 more green in the cache / OK [ran] [tree dc18ca7805e2] [world c30dcdb9a4] (2026-11-12T12:53:08Z)
- (ac 1) `python3 plugin/tests/run.py test_big_plan test_big_run test_big_turn test_big_tiers` → exit 0 · Ran 14 tests in 8.6s (2 jobs, 16 at a time; slowest: Gate 3s, Branch 2s; cpu 8.9 s); 111 more green in the cache / OK [ran] [tree 30032f551317] [world c30dcdb9a4] (2026-11-12T14:49:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes test_cli test_hooks test_bench_hooks` → exit 0 · Ran 328 tests in 96.2s (288 jobs, 16 at a time; slowest: NoTaskGateQueue 5s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, SessionStart.test_budget_holds_with_large_queue 4s; cpu 17 [ran] [tree 30032f551317] [world c30dcdb9a4] (2026-11-12T14:49:45Z)
- (audit intent) `read the merge commit: big.py, bigview.py, lanes.py, hooks.py and core.py hold part C's wave and lock, part B's review fixes and part D's one-turn report; the big suites ran green in the land's gate` → the three branches are on trunk in one merge with both sides' behaviour kept at each conflict; nothing of its own was added [tree 30032f551317] (2026-11-12T14:49:45Z)
- (audit maintainer) `read the merge commit: big.py, bigview.py, lanes.py, hooks.py and core.py hold part C's wave and lock, part B's review fixes and part D's one-turn report; the big suites ran green in the land's gate` → the parser, the dispatch table and the map line each hold all three parts' entries once; no duplicate verbs [tree 30032f551317] (2026-11-12T14:49:45Z)
- (audit adversary) `read the merge commit: big.py, bigview.py, lanes.py, hooks.py and core.py hold part C's wave and lock, part B's review fixes and part D's one-turn report; the big suites ran green in the land's gate` → the two sha1 calls are 12- and 16-character keys over a task's own status list, used to tell whether a big task's state changed since the last report; no secret, no trust decision rests on them, a collision only skips or repeats one report line [tree 30032f551317] (2026-11-12T14:49:45Z)
## Log
- 2026-11-11T18:04:17Z created
- 2026-11-11T18:04:28Z lane: ~/.claude/foreman.lanes/T-4353 on foreman/T-4353
- 2026-11-11T18:06:16Z steer: step 2's switch of kids_of and _kids to big._have is not done in this merge: it changes what the wave, status and the hold count (archived children, a child made just before a kill) and needs its own tests; captured as T-4354. Step 2 here is the doctor run only.
- 2026-11-11T18:06:22Z start point recorded late (no focus had kept one): its diff starts at 737dad1
- 2026-11-11T18:20:18Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 449 affected test module(s), failing test_docs.PluginFiles, test_left_out.LeftOut, test_rename_aliases.RenameAliases, test_run.EnvClassified; blamed: bisection, 2 probe(s) of only test_docs.PluginFiles, test_left_out.LeftOut, test_rename_aliases.RenameAliases, test_run.EnvClassified
    + [] : a bullet for no module
    
    ----------------------------------------------------------------------
    Ran 10 tests in 0.005s
    
    FAILED (failures=1)
    
      failed class: test_left_out.LeftOut
      failed class: test_run.EnvClassified
      failed class: test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one
      failed class: test_docs.PluginFiles
    
    Ran 8635 tests in 396.6s (3597 jobs, 16 at a time; slowest: Rendered 118s, Kinds 78s, Land 59s; cpu 4317.0 s; waited 68 s for a slot)
    
    FAILED (4 classes: test_left_out.LeftOut, test_run.EnvClassified, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one, test_docs.PluginFiles)
- 2026-11-11T18:40:04Z train 4 dropped this lane and T-4223 (2026-11-11 18:20Z, said in no line of the land's log: T-4252's fix is not landed) for four classes no lane run had included: test_docs.PluginFiles (MASTER names fmbigview, no such module), test_rename_aliases.RenameAliases (sampo.bigview had no old-path shim), test_run.EnvClassified (FOREMAN_BIG_HOLD_S unclassified), test_left_out.LeftOut (big.py cut a list at 4 silently). Fixed here: plugin/lib/fmbigview.py, BIG_HOLD_S in run.OPERATOR_SWITCHES, c.joinmore. Those four plus test_big_run and test_big_turn: 482 tests green.
- 2026-11-12T01:45:26Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 449 affected test module(s), failing test_docs.PluginFiles, test_left_out.LeftOut, test_rename_aliases.RenameAliases, test_run.EnvClassified; blamed: bisection, 2 probe(s) of only test_docs.PluginFiles, test_left_out.LeftOut, test_rename…
- 2026-11-12T05:29:38Z land: parked: T-4353: criterion 2 is red in ~/.claude/foreman.lanes/T-4353: `python3 plugin/tests/run.py test_lanes test_cli test_hooks test_bench_hooks` → exit 1
- 2026-11-12T09:43:52Z check started on 81a07dfcf (pid 3462511, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4353.log)
- 2026-11-12T09:43:52Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T12:53:09Z check green on 81a07dfcf
- 2026-11-12T13:50:37Z merged foreman/T-4353 in merge train
- 2026-11-12T13:50:48Z land: close refused: T-4353 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried a… @ 850b970b1635 81a07dfcf b19f3fd8839f
- 2026-11-12T14:44:48Z land: close refused: T-4353 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried a… @ 850b970b1635 81a07dfcf ce76a994e2a8
- 2026-11-12T14:47:49Z lane removed: ~/.claude/foreman.lanes/T-4353
- 2026-11-12T14:47:51Z focused
- 2026-11-12T14:47:51Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-12T14:49:27Z verified: the full suite is green on 76278a06f, which contains e875b28e2
- 2026-11-12T15:09:17Z done
## Follow-ups captured
## Close fields
CHANGELOG: none: the three merged tasks carry their own lines (T-4221, T-4222, T-4223)
TITLE: Merge big tiers part C with part B's fixes and part D (T-4353)
LESSON: Three lanes that each add to one command's parser, one dispatch table and one docs line cannot land without someone merging them; builders may not, so the main session needs a lane of its own for it until sampo lane sync exists (T-4349).
NUMBERS: none: a merge
DOCS: MASTER.md and docs/map/files-lib-4.md hold both sides' lines
## Regression test
none: a merge of three reviewed branches; their own suites (test_big_plan, test_big_run, test_big_turn, test_big_tiers: 125 tests) ran green on the merged tree
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-4222 [FEATURE M, active, 4 steps] big tiers part C1 (T-4219): a big task's integration branch, children's lanes cut from it, and the wave launch
- decision 2026-11-11: T-4219 big tiers: built as parent tasks with a checked full plan, children on an integration branch, wave launches and one close (not a longer singl…
## Measurements
none: a merge
## Lessons
- Three lanes that each add to one command's parser, one dispatch table and one docs line cannot land without someone merging them; builders may not, so the main session needs a lane of its own for it until sampo lane sync exists (T-4349).
## Files touched
- plugin/lib/fmbigview.py
- plugin/lib/sampo/big.py
- plugin/lib/sampo/bigview.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/tests/run.py
- plugin/tests/test_big_run.py
- plugin/tests/test_big_turn.py
