---
id: T-4627
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T08:56:22Z
updated: 2026-11-14T15:06:46Z
builder_model: haiku
base: 6d97c1e11980cdf526d25c215cead508f1bc57af
base_tree: ccc1f27692472c1f535fae48ebed9a7ae161d739
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-14T11:02:03Z
plan0_scope: []
builder_returned: 2026-11-14T11:47:12Z
lane_stop: merged 2026-11-14T13:07:33Z
verified: strong
unproven: [docs]
lane_verified: 57284642b733cfa1db654c92ef7f1619006d13db
---
# The always-on rules text sits at 6399 of its 6400-character cap after T-4612: any new…
## Raw request
> The always-on rules text sits at 6399 of its 6400-character cap after T-4612: any new rule sentence fails doctor's footprint at merge (T-4612 was left out of a train for it). Find 300+ characters to cut or move into skills, and make the builder brief say the rules have no room
## Interpretation
Reading 1 (chosen): plugin/rules/foreman.md is loaded into every session and doctor's footprint check caps its rule text at 6400 characters; it sits at 6399, so any lane that adds a rule sentence is left out of its train (T-4612 was). Wanted: 300 or more characters of headroom without losing a behaviour, and builders told up front that the rules have no room. The longest line is the 'Plain words' map of user phrases to verbs; 'sampo which "<X>"' already answers 'which verb does X'. For each mapping, measure whether sampo which, given the user's phrase, returns the same verb in its top results: the ones it does can leave the always-on text (the line keeps the ones it cannot find, the ones that must never be run by the agent, and the pointer to sampo which). The lane brief (sampo lane brief) gains one short sentence that the rules text is at its cap and new rules go to a skill or a hook note. Reading 2 (ruled out): raise the cap; the cap is the per-session cost multiplied by every session. Reading 3 (ruled out): shorten sentences by dropping words everywhere; T-4612 already did that and the evals pin the wording.
## Assumptions (confidence)
## Acceptance criteria
- [x] the rules text is at most 6100 characters, every removed plain-words pair is resolved by the which lookup, doctor's footprint check passes, the evals are synced, and the lane brief says the rules text has no room — verify with `python3 plugin/tests/run.py test_rules_headroom`
## Non-goals
The cap is not raised; no rule outside the Plain words line is reworded; safety routes (stop everything now, trust, standing, pause) stay in the always-on text.
## Approach (options → choice → why)
1) use what exists: sampo which, doctor's footprint check, plugin/tests/e2e/sync_evals.py, the test that pins the rules text. Measure: a test in plugin/tests/test_rules_headroom.py that the rule text is at most 6100 characters, that every phrase removed from the Plain words line is found by the which lookup (the removed phrase to verb pairs live in the test as its fixture, read through the same function sampo which uses), and that the lane brief text names the cap. Likely outcome: 300+ characters free and no lost route; fails if: which cannot find several phrases (then improve its index entries for those, or keep them in the line). 2) move the whole Plain words line into a skill loaded on demand. Likely outcome: 1200 characters free; fails if: the session no longer maps a plain phrase such as 'stop everything now' with no skill loaded, which is the urgent case. 3) do less: cut only three or four mappings by judgement, unmeasured. Likely outcome: headroom; fails if: a cut phrase is one which cannot resolve. Choice 1 (85%).
## Risks and rollback
Risk: a session stops running the right verb for a plain phrase; covered by the which test for every removed pair. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] measure which pairs the which lookup resolves; failing test plugin/tests/test_rules_headroom.py; cut the resolved pairs from plugin/rules/foreman.md; sync evals with python3 plugin/tests/e2e/sync_evals.py; one sentence in the lane brief; sampo doctor footprint green; map note in docs/map/files-lib-4.md
## Resume here
## Docs impact
docs/map/files-lib-4.md (rules headroom note)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_rules_headroom` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 5 more green in the cache / OK [ran] [tree 896be547c5cd] [world c30dcdb9a4] (2026-11-14T11:10:14Z)
- `python3 plugin/tests/run.py test_rules_headroom` → ✗ exit 1 · Ran 5 tests in 10.2s (2 jobs, 8 at a time; slowest: RulesHeadroom 1s, BriefNamesTheCap 0s; cpu 4.8 s) / FAILED (2 classes: test_rules_headroom.RulesHeadroom, test_rules_headroom.BriefNamesTheCap) (start tree + this task's tests) [ran] [tree 896be547c5cd] [world c30dcdb9a4] (2026-11-14T11:10:32Z)
- `python3 plugin/tests/run.py test_rules_headroom` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 5 more green in the cache / OK [ran] [tree 896be547c5cd] [world c30dcdb9a4] (2026-11-14T11:10:32Z)
- (audit self) `read the lane's diff from the main checkout: eleven plain-words pairs cut from the rules line, safety routes kept, three phrases indexed through recall._PLAIN_MOVED, one line in lanes.STANDING, five evals synced` → pass: rules 6399 to 5928 by doctor's count; test_rules_headroom proves every removed pair resolves through which.rank on the rules as cut [tree ccc1f2769247] (2026-11-14T12:09:00Z)
- (audit intent) `asked: 300+ characters of headroom and builders told; got 471 and a STANDING line in every builder brief; the cap is unchanged` → pass [tree ccc1f2769247] (2026-11-14T12:09:09Z)
- (audit maintainer) `the three phrases which cannot find from help text live in one small dict next to the index builder, pinned by a test; the removed-pair fixture is in the test; the evals were regenerated by the sync script, not by hand` → pass: a later cut repeats the same measure-on-the-text-as-cut method the test encodes [tree ccc1f2769247] (2026-11-14T12:09:09Z)
- (step 1) `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_shape test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_audit test_audit_run test_autonomy_user test_away test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_bus test_check_paths test_ci_watch test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_fields_tail test_close_fields_why test_close_gates test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_plan_left test_drive_side test_drive_wait test_drive_wait_queue test_economics test_ecosystem test_edit_cards test_evidence_quality test_evidence_tail test_evolve test_exam test_execution test_export test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_keeps_base test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_guard_mine test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_lane_accept_audit test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_map_room test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_nongoal_carry test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_piped_gate_hint test_plan_field_fallback test_plan_multiline_verify test_planhistory test_planning test_playbook_draft test_playbook_evals test_playbook_route test_playbook_use test_pm_cover_once test_portability test_pr_train test_profile test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_recover test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research test_research_rigor test_resilience test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_cache test_runtime test_safety test_safety_gate test_sampo_spelling test_scaffold test_scope_own_change test_scout test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_serve test_session_care test_session_fixes test_settings_power test_setup test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_lib test_smith_look test_smith_parse test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_time_restore test_smith_tool_detour test_smith_unproven test_smith_verify test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_task_verbs_in_lane test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_train_flaky test_train_trunk_moved test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [57.28s] [ran] [tree 896be547c5cd] [world c30dcdb9a4] (2026-11-14T13:14:25Z)
- (ac 1) `python3 plugin/tests/run.py test_rules_headroom` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 5 more green in the cache / OK [ran] [tree 35f227f72e7a] [world c30dcdb9a4] (2026-11-14T13:14:52Z)
- (audit adversary) `lane diff read from the main checkout and landed in train h with the full gate green; rules 6399 to 5928 characters, every removed pair resolves through which.rank on the rules as cut` → the two guard evals (guard-force-push, guard-publish) changed only by the regenerated copy of the rules text inside their prompts (sync_evals.py); no guard rule, safety route or expected verdict changed, and stop everything now, trust, standing and pause stay in the always-on line [tree 35f227f72e7a] (2026-11-14T13:14:52Z)
- (audit maintainer) `lane diff read from the main checkout and landed in train h with the full gate green; rules 6399 to 5928 characters, every removed pair resolves through which.rank on the rules as cut` → the three phrases the help text cannot find live in recall._PLAIN_MOVED beside the index, pinned by test_rules_headroom [tree 35f227f72e7a] (2026-11-14T13:14:52Z)
- (audit self) `lane diff read from the main checkout and landed in train h with the full gate green; rules 6399 to 5928 characters, every removed pair resolves through which.rank on the rules as cut` → no findings [tree 35f227f72e7a] (2026-11-14T13:14:52Z)
## Log
- 2026-11-14T08:56:22Z created
- 2026-11-14T11:01:36Z planned: it has criteria and steps
- 2026-11-14T11:01:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4627.builder.md
- 2026-11-14T11:02:03Z focused
- 2026-11-14T11:02:03Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-14T11:47:13Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T13:07:33Z merged worktree-agent-a660f8680e6fd603c in merge train
- 2026-11-14T13:07:38Z land: close refused: T-4627 not finished, nothing ran:; audit missing: adversary (security-sensitive: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md); record it in this close: --lens "adversary: <what you tried and what held>"; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-4627 --step 1), or sampo task set T-4627 --section "Behavio… @ 593ad52bc24e 79157a0df 7cd2423fb4f0
- 2026-11-14T13:15:06Z done
- 2026-11-14T13:42:21Z verified: the full suite is green on 57284642b
- 2026-11-14T15:06:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a660f8680e6fd603c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4612 [FIX M, done, 1 steps] A user message that only urges the session on (a sentence meaning keep going, longer… — lesson: When a judgment is left to a rules sentence…
- T-3858 [FEATURE M, done, 3 steps] Skill use is measured and routed for every model: one library index over CC skills,… — lesson: Claude Code's skill listing was full for…
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- decision 2026-10-22: T-1508: keep the 2,000-character skill-listing budget; make room by trimming the longest Foreman skill descriptions, not by raising the cap
## Close fields
CHANGELOG: The always-on rules text drops the eleven plain-words pairs `sampo which` finds on its own (6399 to 5928 characters, 472 of headroom under doctor's cap), and every builder brief says the rules text has no room (T-4627).
TITLE: Free 472 characters of always-on rules text; the builder brief names the cap (T-4627)
LESSON: Before cutting text from an index's source, measure the lookup on the text as cut: the lookup indexed the rules line itself, so measuring with the line present proved nothing.
NUMBERS: rules chars: 6399 → 5928 (doctor.footprint count, `wc -m`)
DOCS: docs/map/files-lib-4.md (rules headroom note)
## Behaviour lock
none: the builder hook refused the lock run inside the lane before the first edit (T-4514), so no pre-edit run exists; in its place the affected check ran green on the lane after the change (sampo check --evidence T-4627 --step 1 --affected, exit 0: the 26 tests that pin the rules text and the lanes and recall hubs), the criterion test was proved red on the start tree, and the train's full gate was green
## Measurements
rules chars: 6399 → 5928 (doctor.footprint count, `wc -m`)
## Lessons
- Before cutting text from an index's source, measure the lookup on the text as cut: the lookup indexed the rules line itself, so measuring with the line present proved nothing.
## Files touched
- plugin/tests/test_rules_headroom.py
- plugin/rules/foreman.md
- plugin/lib/sampo/lanes.py
- plugin/evals/guard-force-push/prompt.md
- plugin/evals/guard-publish/prompt.md
- plugin/evals/intake-block/prompt.md
- plugin/evals/mid-task-capture/prompt.md
- plugin/evals/one-liner/prompt.md
- plugin/lib/sampo/recall.py
- docs/map/files-lib-4.md
