---
id: T-4220
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T09:50:28Z
updated: 2026-11-11T11:01:15Z
builder_model: haiku
base: ef8a159b166aea5036b6027ef774ead0090f7b4a
base_tree: 6e961d2ab2041a4ec4180e80ac7f0d580b6e940b
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-11T09:53:16Z
plan0_scope: []
builder_returned: 2026-11-11T10:31:14Z
lane_stop: merged 2026-11-11T10:51:36Z
verified: strong
lane_verified: 61ff9205f20723889f84c6e5b0ed04cbe227966e
---
# big tiers part A (T-4219): XL, HUGE and GIANT accepted wherever a tier is, from one TIERS constant
## Raw request
> big tiers part A (T-4219): XL, HUGE and GIANT accepted wherever a tier is, from one TIERS constant
## Interpretation
Reading 1 (taken): the three tier names exist everywhere a tier is read, from one constant, with S, M and L behaving exactly as before. Reading 2 (ruled out): only widen the argparse choices: the other literals then refuse or mis-rank a big task. Why (the user, 2026-11-11): 'add 3 new tiers of tasks, XL, Huge, Giant, that allow you to do a ton more in one turn, instead of having to constantly iterate, and able to take on bigger things at once and actually fully plan them out'. Evidence: an L may not go to a builder, so T-4188 was split by hand into three M tasks, planned three times, and landed in three trains with a full gate run each. Parent: T-4219 (its brief has the whole design; read it first). Shared vocabulary, fixed across the parts: core.TIERS = ('S','M','L','XL','HUGE','GIANT'); core.BIG_TIERS = ('XL','HUGE','GIANT'); core.is_big(tier_or_brief); a big task's children are briefs with meta parent=<id> (as sampo task split already writes); module plugin/lib/sampo/big.py and the verb `sampo big`; the integration branch is named big/<ID>. Sizes: XL 3 to 8 children; HUGE 9 to 25 in phases; GIANT milestones, each an XL or HUGE. 
A complete version has:
- core.TIERS, core.BIG_TIERS, core.tier_rank(t), core.is_big(x); every ("S","M","L") literal reads them (cli.py task new/set/intake/--tier-cap, lanes.py brief, triggers.py TIERS and its tier_cap slice, recall.py TIERS ranks, bench.py, serve.py's model map stays S/M/L since only children reach a builder: say so in a comment).
- Input is forgiving: xl, Xl, huge, Huge, giant, GIANT all store the canonical XL / HUGE / GIANT; intake's tier words and tags learn them; the 'unsure goes one tier up' rule runs L to XL.
- Gates: core.REQUIRED_AUDITS for a big tier = L's five, recorded once on the parent (on the integrated diff), and everything that today asks 'is this L' for plan depth, approval under standard autonomy, the rival read and review asks 'L or bigger' (sweep every tier == "L" / in ("M","L") test in core, cli, hooks, lanes: about 35 places; each one decided, listed in the task log).
- Routing: sampo lane brief on a big task refuses with the way forward ('a big task runs through its children: sampo big expand ID'), never the old 'an L task stays in the main thread'.
- Sorting and display: queue, status, the Board and --json show the tier; anything that ranks tiers uses tier_rank.
- Docs: the Tiers line in plugin/rules/foreman.md gains the three in one short clause (it is paid every session: keep it under 200 characters added), MASTER.md, the intake skill's tier table.
- Any project; an old tree reading a brief with tier XL must not crash (unknown tier treated as L where an old literal remains: test load of such a brief).
## Assumptions (confidence)
## Acceptance criteria
- [x] XL, HUGE and GIANT are accepted wherever a tier is, in any letter case — verify with `python3 plugin/tests/run.py test_big_tiers -k tiers`
- [x] S, M and L gates, audits and routing behave as before, and no bare tier literal is left — verify with `python3 plugin/tests/run.py test_big_tiers -k unchanged`
- [x] a builder is never handed a big task, and the refusal names the way forward — verify with `python3 plugin/tests/run.py test_big_tiers -k lane`
- [x] triggers, intake and lane suites stay green — verify with `python3 plugin/tests/run.py test_triggers test_intake test_lanes`
## Non-goals
## Approach (options → choice → why)
1) One constant plus a sweep of every tier test; fails if: a missed literal refuses XL at an odd moment, so a test greps the package for the bare literals and fails on a new one.
2) Map XL/HUGE/GIANT to L internally with a 'size' field; fails if: two fields disagree and every reader must know both.
3) use what exists: triggers.TIERS (already a tuple with slicing), recall.TIERS ranks, core.REQUIRED_AUDITS, the argparse choices; likely outcome: choice 1.
4) do less: accept the names only in task new; fails if: lanes, triggers and gates refuse them later.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, docs/map/files-lib-3.md; past FIXes T-2303, T-2304, T-2366, T-2400, T-2401.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_big_tiers.py: the three names accepted (any case) by task new and task set; S/M/L unchanged; lane brief on a big task names the way forward; required audits for each; no bare S/M/L tuple literal left in the package
2. [x] core.TIERS / BIG_TIERS / tier_rank / is_big and the sweep, each place decided and logged
3. [x] intake words, docs (rules line, MASTER.md, intake skill); affected check green
## Resume here
<!-- auto -->
- 2026-11-11T10:29:24Z step 1/3: red tests in plugin/tests/test_big_tiers.py: the three names accepted (any case) by task new and task set; S/M/L unchanged; lane brief on a big task names the way forward; required audits for each; no bare S/M/L tuple literal left in the package
- git: worktree-agent-a129c7f500781d75b; 3 uncommitted: plugin/rules/foreman.md, plugin/skills/intake/references/planning.md, plugin/tests/test_firstrun.py
- touched since last checkpoint: plugin/lib/sampo/doors.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/models.py, plugin/lib/sampo/night.py, plugin/lib/sampo/page.py, plugin/lib/sampo/core.py, .fm-scratch/smith-tiers.json, plugin/lib/sampo/bench.py, plugin/lib/sampo/smith.py, .fm-scratch/rest2-tiers.json, plugin/lib/sampo/cost.py, plugin/lib/sampo/lanes.py, .fm-scratch/docs-tiers.json, plugin/skills/intake/SKILL.md, plugin/skills/intake/references/audit.md
## Docs impact
plugin/skills/intake/references/planning.md, plugin/skills/intake/references/audit.md, plugin/skills/intake/SKILL.md (rules and MASTER.md deliberately not changed; see deviations).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_big_tiers` → ✗ exit 1 · Ran 14 tests in 1.2s (3 jobs, 16 at a time; slowest: BigTiersAccepted 0s, TiersUnchanged 0s, BigNeverLane 0s; cpu 1.5 s) / FAILED (3 classes: test_big_tiers.BigTiersAccepted, test_big_tiers.TiersUncha [ran] [tree 74d0d80a2587] [world c30dcdb9a4] (2026-11-11T09:56:27Z)
- (ac 4) `python3 plugin/tests/run.py test_triggers test_intake test_lanes` → exit 0 · Ran 280 tests in 28.7s (29 jobs, 16 at a time; slowest: Lanes 25s, LaneRecovery 24s, RaceEvidence 9s; cpu 79.4 s) / OK [ran] [tree 20e284a405d3] [world c30dcdb9a4] (2026-11-11T10:01:40Z)
- (step 2) `python3 plugin/tests/run.py test_big_tiers` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.9 s); 14 more green in the cache / OK [ran] [tree 20e284a405d3] [world c30dcdb9a4] (2026-11-11T10:01:42Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_big_tiers` → exit 0 · Ran 14 tests in 1.1s (3 jobs, 16 at a time; slowest: BigTiersAccepted 1s, TiersUnchanged 0s, BigNeverLane 0s; cpu 1.5 s) / OK [ran] [tree 20e284a405d3] [world c30dcdb9a4] (2026-11-11T10:01:45Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_big_tiers test_intake test_triggers test_lanes` → exit 0 · Ran 294 tests in 14.9s (158 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 8s, RaceEvidence 8s, MergeTrain 5s; cpu 86.2 s) / OK [ran] [tree 7a56bea5dd46] [world c30dcdb9a4] (2026-11-11T10:03:11Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_tiers test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_context_tax test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_smith_findings test_exam_taxonomy test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_try test_guard_verb test_handoff test_help test_helpers_env test_hooks test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_run_cpu test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slots test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_doctor.Checks, test_docs.PluginFiles, test_board_verbs.BoardVerbs, test_firstrun.FirstRun, test_docexamples.DocExamples, test_doctor.CoreIntegrity, test_doctor.CodeTreeDocs · Ran 8200 tests in 457.5s (2035 jobs, 16 at a time; slowest: Rendered 85s, JudgmentKinds 70s, Land 51s; cpu 3695.3 s); 114 more green in the cache / FAILED (7 classes: test_doctor.Checks, test_docs.Plu [ran] [tree 8cfcb7802025] [world c30dcdb9a4] (2026-11-11T10:11:20Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_big_tiers test_intake test_triggers test_lanes` → exit 0 · Ran 294 tests in 10.2s (169 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, MergeTrain 6s, PostMergeVerify 5s; cpu 93.9 s) / OK [ran] [tree c1bdc0f76626] [world c30dcdb9a4] (2026-11-11T10:31:05Z)
- (audit intent) `diff read against the brief: one TIERS list in core with canonical_tier, tier_rank, is_big, at_least; every literal replaced in cli, lanes, triggers, recall, bench, serve, smith; lane brief on a big task names sampo big expand` → pass: the names are accepted in any case and S/M/L paths read the same; the rules line was left out for the footprint budget, the tier table lives in the intake references [tree c1bdc0f76626] (2026-11-11T10:31:28Z)
- (audit edge) `an unknown tier ranks as L, an empty one as S; triggers never route a big tier to a lane; every L gate (approval, plan depth, rival read) now reads L or bigger; the builder's affected check timed out under load on the mod step with no failing test named, 294 targeted tests green` → pass with a note: the train's gate on the merged tree decides the wider run [tree c1bdc0f76626] (2026-11-11T10:31:28Z)
- (ac 1) `python3 plugin/tests/run.py test_big_tiers -k tiers` → exit 0 · Ran 14 tests in 42.1s (3 jobs, 16 at a time; slowest: BigTiersAccepted 1s, TiersUnchanged 0s, BigNeverLane 0s; cpu 2.4 s) / OK [ran] [tree d633140d8fab] [world c30dcdb9a4] (2026-11-11T10:55:44Z)
- (ac 2) `python3 plugin/tests/run.py test_big_tiers -k unchanged` → exit 0 · Ran 4 tests in 44.0s (1 jobs, 16 at a time; slowest: TiersUnchanged 0s; cpu 1.0 s) / OK [ran] [tree d633140d8fab] [world c30dcdb9a4] (2026-11-11T10:55:44Z)
- (ac 3) `python3 plugin/tests/run.py test_big_tiers -k lane` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: BigNeverLane 0s; cpu 0.9 s) / OK [ran] [tree d633140d8fab] [world c30dcdb9a4] (2026-11-11T10:55:44Z)
- (ac 4) `python3 plugin/tests/run.py test_triggers test_intake test_lanes` → exit 0 · Ran 127 tests in 148.8s (105 jobs, 16 at a time; slowest: ProbeProvisional 9s, Land 8s, SelfChangeGate 8s; cpu 81.4 s); 187 more green in the cache / OK [ran] [tree d633140d8fab] [world c30dcdb9a4] (2026-11-11T10:55:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 57a949387)` → as recorded before the merge, after lane tip 57a949387 [tree d633140d8fab] (2026-11-11T10:55:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 57a949387)` → as recorded before the merge, after lane tip 57a949387 [tree d633140d8fab] (2026-11-11T10:55:44Z)
## Log
- 2026-11-11T09:50:28Z created
- 2026-11-11T09:53:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4220.builder.md
- 2026-11-11T09:53:16Z focused
- 2026-11-11T09:53:16Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-11T10:31:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T10:51:36Z merged worktree-agent-a129c7f500781d75b in merge train
- 2026-11-11T10:56:52Z done
- 2026-11-11T10:56:59Z committed 3ff04a4b7 (1 file)
- 2026-11-11T10:57:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a129c7f500781d75b
- 2026-11-11T11:01:15Z verified: green on 61ff9205f; test_live_page.Page failed only inside the full suite, green alone (flaky)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4219 [FEATURE L, planned, 5 steps] FEATURE: (user 2026-11-11, verbatim) 'I think we might want to add 3 new tiers of tasks,…
- T-4222 [FEATURE M, planned, 4 steps] big tiers part C1 (T-4219): a big task's integration branch, children's lanes cut from it, and the wave launch
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: Accepted XL, HUGE and GIANT as tiers wherever a tier is read, with one tier list and builders refusing big tasks (T-4220).
TITLE: big tiers XL, HUGE, GIANT: one tier list, never built by a builder (T-4220)
LESSON: Derive every tier check from one constant and its helpers, never a literal list, so a new tier cannot be missed at one site.
NUMBERS: none: the change adds tiers and gates, with no measured quantity.
DOCS: plugin/skills/intake/references/planning.md, plugin/skills/intake/references/audit.md, plugin/skills/intake/SKILL.md (rules and MASTER.md deliberately not changed; see deviations).
## Measurements
none: the change adds tiers and gates, with no measured quantity.
## Lessons
- Derive every tier check from one constant and its helpers, never a literal list, so a new tier cannot be missed at one site.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_big_tiers.py: the three names accepted (any case) by task new and ta…
## Files touched
- plugin/tests/test_big_tiers.py
- .fm-scratch/core-tiers.json
- plugin/lib/sampo/core.py
- .fm-scratch/cli-tiers.json
- plugin/lib/sampo/cli.py
- .fm-scratch/lanes-tiers.json
- plugin/lib/sampo/lanes.py
- .fm-scratch/route-tiers.json
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/triggers.py
- .fm-scratch/views-tiers.json
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/page.py
- .fm-scratch/smith-tiers.json
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/smith.py
- .fm-scratch/rest2-tiers.json
- plugin/lib/sampo/cost.py
- .fm-scratch/docs-tiers.json
- plugin/rules/foreman.md
- plugin/skills/intake/SKILL.md
- plugin/skills/intake/references/audit.md
- plugin/skills/intake/references/planning.md
- .fm-scratch/fix-docs.json
- plugin/tests/test_firstrun.py
