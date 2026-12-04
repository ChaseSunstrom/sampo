---
id: T-4914
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-17T17:45:25Z
updated: 2026-11-19T16:29:20Z
base_note: 
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
group: plain writing and skills
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
lane_stop: merged 2026-11-19T12:23:30Z
verified: strong
unproven: [docs]
lane_verified: 55b281595481bfe96366415cbe2f617b1e781fe3
---
# FEATURE: plain writing everywhere, not only READMEs (follows T-4910, from the user's 'no…
## Raw request
> FEATURE: plain writing everywhere, not only READMEs (follows T-4910, from the user's 'no walls of text'): one write-plainly section the docs, research, reflect and release skills load, and sampo readme check's prose findings run on what agents write besides READMEs (research/*.md reports, PR bodies, CHANGELOG entries, task Close fields, the programmes page text), each wall named by line
## Interpretation
Reading 1: one shared "write plainly" section that the write-docs, research, reflect and release skills load, plus `sampo readme check`'s wall-of-text rule (prose_findings in plugin/lib/sampo/readme.py) run on the other things agents write: research/*.md reports, PR bodies, CHANGELOG entries, task Close fields, the programmes page text. Reading 2: widen only the checker and leave the skills alone; ruled out because agents write the wall before any check runs, so the skills must say it first.

Chosen: Reading 1. The check stays counted, never judged (the same limits as T-4910), and applies per target kind with its own limits where a CHANGELOG line or a Close field is short by nature.
## Assumptions (confidence)
## Acceptance criteria
- [x] plugin/skills/playbooks/references/context/write-plainly.md exists, and write-docs, research, reflect and release each point at it in one line that resolves on disk — verify with `python3 plugin/tests/run.py test_docs`
- [x] sampo readme check --prose PATH names a paragraph over 80 words by line, skips the image check, and passes a short list-first file — verify with `python3 plugin/tests/run.py test_readme`
- [x] a CHANGELOG line and a Close field are judged by their own limits: a normal one-line entry passes, a 100-word one is named — verify with `python3 plugin/tests/run.py test_readme`
- [x] sampo check reports a wall in research/*.md as a warning naming file:line, never a failure — verify with `python3 plugin/tests/run.py test_readme test_check`
## Non-goals
## Approach (options → choice → why)
A complete version has: one write-plainly reference (short sentences, lead with the answer, list or table before a paragraph, a paragraph over 80 words split) at plugin/skills/playbooks/references/context/write-plainly.md; the write-docs, research, reflect and release skills each point at it in one line; `sampo readme check` takes any Markdown path and `sampo check` reports walls in research/*.md; each wall named by line; limits per target kind (a CHANGELOG line and a Close field have their own).

1) Use what exists. plugin/skills/write-docs/SKILL.md line 12 and plugin/skills/playbooks/references/context/docs.md item 8 already hold the scannable rule, and prose_findings(doc, name) in plugin/lib/sampo/readme.py already takes any document and a name. Run `sampo readme check PATH` by hand on other files. likely outcome: nothing to build; fails if: no skill but write-docs loads the rule, and the check does not run unasked.
2) Extract the rule to the shared reference, add one line to each of the four skills, and add a `--prose` mode to cmd_readme (plugin/lib/sampo/readme.py) that skips the image check for non-README files and names each wall by line, with per-kind limits; `sampo check` reports research/*.md walls as a warning. likely outcome: every writing skill loads the rule and any file can be checked; fails if: counted limits flag normal CHANGELOG lines or Close fields, so it starts as a warning.
3) Hook the check into `sampo task finish` for Close fields and PR bodies only. likely outcome: strict where agents write most; fails if: it blocks closes on counted limits without the skills teaching the rule first.
4) Do less: only the shared reference and the four one-line pointers, no checker change. likely outcome: every writing skill teaches the rule, a small safe change; fails if: agents still write walls into reports and Close fields with nothing to name them.

Choice 2 (85%): teaching the rule and a counted check together cost the least; closing-time enforcement waits until the false-positive rate is seen. The programmes page named in the request is built outside this repo, so it is out of scope here.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests first: ProseCheck and ProseGate classes in plugin/tests/test_readme.py (a long paragraph, a short list, a CHANGELOG line, a Close field, a research note)
2. [x] --prose mode with per-kind limits in readme.py, reusing prose_findings; wire it in cmd_readme
3. [x] write-plainly.md; docs.md item 8 and write-docs line 12 become pointers; one pointer line in research, reflect and release; the research/*.md warning in sampo check
## Resume here
## Docs impact
docs/map/files-lib-3.md (fmreadme); plugin/skills/playbooks/references/context/write-plainly.md; plugin/skills/playbooks/references/context/INDEX.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_readme -k ProseCheck -k ProseGate` → ✗ exit 1 · Ran 5 tests in 3.1s (2 jobs, 8 at a time; slowest: ProseCheck 0s, ProseGate 0s; cpu 3.3 s) / FAILED (2 classes: test_readme.ProseCheck, test_readme.ProseGate) [ran] [tree 369e02349a85] [world c30dcdb9a4] (2026-11-18T10:40:45Z)
- (step 2) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 15 tests in 89.1s (5 jobs, 8 at a time; slowest: Rendered 76s, Diagram 5s, ProseCheck 1s; cpu 89.7 s; waited 14 s of 89 s wall for a slot (15%), 37 s summed over jobs); 45 more green in the cache / OK [ran] [tree 98f5fca4b0e9] [world c30dcdb9a4] (2026-11-18T10:50:54Z)
- (step 3) `python3 plugin/tests/run.py test_readme test_docs test_check` → exit 0 · Ran 100 tests in 29.3s (47 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, CheckLog 5s, Toolchain 2s; cpu 38.1 s; waited 16 s of 29 s wall for a slot (54%), 77 s summed over jobs); 152 more green in the cache / OK [ran] [tree 98f5fca4b0e9] [world c30dcdb9a4] (2026-11-18T10:51:24Z)
- (ac 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 57 tests in 14.2s (11 jobs, 8 at a time; slowest: Site 2s, DocsProof 2s, TaskLifecycle 1s; cpu 11.0 s); 65 more green in the cache / OK [ran] [tree 98f5fca4b0e9] [world c30dcdb9a4] (2026-11-18T10:51:40Z)
- (ac 2) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 5 tests in 18.1s (3 jobs, 8 at a time; slowest: Shots 11s, Check 1s, BoardDoctor 0s; cpu 7.1 s); 55 more green in the cache / OK [ran] [tree 98f5fca4b0e9] [world c30dcdb9a4] (2026-11-18T10:51:58Z)
- (ac 3) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 2 tests in 6.0s (2 jobs, 8 at a time; slowest: Names 0s, BoardDoctor 0s; cpu 5.4 s); 58 more green in the cache / OK [ran] [tree 98f5fca4b0e9] [world c30dcdb9a4] (2026-11-18T10:52:05Z)
- (ac 4) `python3 plugin/tests/run.py test_readme test_check` → exit 0 · Ran 35 tests in 25.3s (26 jobs, 8 at a time; slowest: Shots 11s, QueueRound 2s, Toolchain 2s; cpu 21.9 s; waited 10 s of 25 s wall for a slot (38%), 47 s summed over jobs); 100 more green in the cache / OK [ran] [tree 98f5fca4b0e9] [world c30dcdb9a4] (2026-11-18T10:52:31Z)
- (step 3) `python3 plugin/tests/run.py test_readme test_docs test_check` → exit 0 · Ran 152 tests in 59.8s (67 jobs, 8 at a time; slowest: Rendered 54s, Shots 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 8s; cpu 125.8 s; waited 21 s of 60 s wall for a slot (35%), 70 s summed over jobs); 100 more green in the cache / OK [ran] [tree 02b975e02184] [world c30dcdb9a4] (2026-11-18T10:54:40Z)
- (audit intent) `read the raw request and the four criteria against the diff: one shared playbook, four skill pointers that resolve on disk, --prose by kind, research walls warned in sampo check` → met: write-plainly.md is the one source; write-docs and docs.md item 8 now point at it instead of repeating the rule; research, reflect and release carry one pointer line each; option 3 (enforcing at task finish) stays deferred as the brief chose, captured as a follow-up on T-3268 [tree 02b975e02184] (2026-11-18T10:55:25Z)
- (audit edge) `ran --prose on an empty file, a 120-word code fence, a 120-word table cell, a close file with a keyless prose line, a nested CHANGELOG bullet, a missing path, Sampo's own CHANGELOG.md and the new playbook itself` → empty, fence and table pass; a keyless line counts toward the field above it; a nested bullet counts with its entry (123 words, named at the entry's line); the missing path only printed the usage, now names the file with a test; the real CHANGELOG has 7 entries over 80 words; the playbook passes its own check [tree 02b975e02184] (2026-11-18T10:55:26Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree ad0bc8a0533e] (2026-11-19T06:49:29Z)
- (audit edge) `train 5 left-out repair: trunk merged, the train's failing classes rerun in the lane` → test_playbook_check green; 131 tests OK with trunk merged [tree ad0bc8a0533e] (2026-11-19T06:49:29Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → the repair rewords one playbook's Use-when line; the flagged guard, install and hooks.json files came in with the trunk merge (T-5341); the lane's own diff adds no input path [tree ad0bc8a0533e] (2026-11-19T06:49:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ahead test_ambient test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_bus test_cargo_disk test_check_paths test_check_progress test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_execution test_export test_extras test_fast_equiv test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_genesis test_goal test_graph test_guard test_guard_cases test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_script_size test_guard_state_key test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moonshot test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_recover test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research test_research_rigor test_resilience test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_runtime test_safety test_safety_gate test_sampo_spelling test_scaffold test_scene test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_serve test_session_care test_session_fixes test_setup test_shade test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_showpieces test_site test_site_build test_site_gallery test_site_sampo test_site_shell test_skillroute test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_statusline_ui test_steer test_steer_two_questions test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 124 · not run class: test_suite_hygiene.SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own / run.py: stopped at its deadline [ran] [tree ad0bc8a0533e] [world c30dcdb9a4] (2026-11-19T11:22:46Z)
- (ac 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 57 tests in 75.2s (18 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Site 2s, DocsProof 2s; cpu 18.1 s; waited 62 s of 75 s wall for a slot (83%), 363 s summed over jobs); 103 more green in the cache / OK [ran] [tree 1ba121421cd5] [world c30dcdb9a4] (2026-11-19T12:52:11Z)
- (ac 2) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 7 tests in 86.4s (7 jobs, 8 at a time; slowest: Rendered 77s, Diagram.test_both_pass_works_check_rendered 5s, Diagram.test_a_bad_spec_is_named 0s; cpu 86.5 s; waited 20 s of 86 s wall for a slot (23%), 107 s summed over jobs); 55 more green in the cache / OK [ran] [tree 1ba121421cd5] [world c30dcdb9a4] (2026-11-19T12:52:11Z)
- (ac 3) `python3 plugin/tests/run.py test_readme` → exit 0 · Ran 7 tests in 86.4s (7 jobs, 8 at a time; slowest: Rendered 77s, Diagram.test_both_pass_works_check_rendered 5s, Diagram.test_a_bad_spec_is_named 0s; cpu 86.5 s; waited 20 s of 86 s wall for a slot (23%), 107 s summed over jobs); 55 more green in the cache / OK [ran] [tree 1ba121421cd5] [world c30dcdb9a4] (2026-11-19T12:52:11Z)
- (ac 4) `python3 plugin/tests/run.py test_readme test_check` → exit 0 · Ran 13 tests in 499.8s (11 jobs, 8 at a time; slowest: Toolchain 4s, QueueRound 2s, Smoke 2s; cpu 19.2 s; waited 489 s of 500 s wall for a slot (98%), 1610 s summed over jobs); 241 more green in the cache / OK [ran] [tree 1ba121421cd5] [world c30dcdb9a4] (2026-11-19T12:52:11Z)
- (step 1) `python3 plugin/tests/run.py test_readme -k ProseCheck -k ProseGate` → exit 0 · Ran 5 tests in 3.0s (2 jobs, 8 at a time; slowest: ProseGate 1s, ProseCheck 1s; cpu 1.8 s) / OK [ran] [tree 1ba121421cd5] [world c30dcdb9a4] (2026-11-19T12:52:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e43e9e26d)` → as recorded before the merge, after lane tip e43e9e26d [tree 1ba121421cd5] (2026-11-19T12:52:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e43e9e26d)` → as recorded before the merge, after lane tip e43e9e26d [tree 1ba121421cd5] (2026-11-19T12:52:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e43e9e26d)` → as recorded before the merge, after lane tip e43e9e26d [tree 1ba121421cd5] (2026-11-19T12:52:11Z)
## Log
- 2026-11-17T17:45:25Z created
- 2026-11-18T04:35:33Z planned: it has criteria and steps
- 2026-11-18T10:39:03Z lane: ~/.claude/foreman.lanes/T-4914 on foreman/T-4914
- 2026-11-18T10:40:45Z start point recorded late (no focus had kept one): its diff starts at 9a38853
- 2026-11-19T04:14:14Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 598 affected test module(s), failing test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_map_room.MapRoom, test_playbook_check.Repo, test_run.EnvClassified; blamed: bisection, 4 probe(s) of only test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_map_room.MapRoom, 2 left out
    ----------------------------------------------------------------------
    Ran 1 test in 0.096s
    
    FAILED (failures=1)
    
      failed class: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept
      failed class: test_hooks.StageClock
      failed class: test_playbook_check.Repo
      failed class: test_map_room.MapRoom
      failed class: test_core.LazyPatterns
      failed class: test_run.EnvClassified
    
    Ran 10197 tests in 2705.3s (4248 jobs, 8 at a time; slowest: Compare 111s, KeptArmPairs 80s, Rendered 67s; cpu 6417.9 s; waited 2682 s of 2705 s wall for a slot (99%), 12949 s summed over jobs; left free slots to others: fair share 69 s of 2705 s wall); 2311 more green in the cache
    
    FAILED (6 classes: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept, test_hooks.StageClock, test_playbook_check.Repo, test_map_room.MapRoom, test_core.LazyPatterns, +1 more)
- 2026-11-19T06:47:43Z train 5 left it out; repaired 2026-11-19: trunk merged in, test_playbook_check green, 131 tests OK with trunk merged
- 2026-11-19T06:49:30Z check started on e43e9e26d (pid 998079, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4914.log)
- 2026-11-19T07:04:11Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T11:22:47Z check started on e43e9e26d (pid 2510079, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4914.log)
- 2026-11-19T11:22:47Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T12:23:30Z merged foreman/T-4914 in merge train
- 2026-11-19T12:52:28Z done
- 2026-11-19T12:52:35Z committed 6b2d2f5c3 (1 file)
- 2026-11-19T12:52:47Z lane removed: ~/.claude/foreman.lanes/T-4914; ended 1 leftover process: python3
- 2026-11-19T16:29:20Z verified: the full suite is green on 787233b4a, which contains 55b281595
## Follow-ups captured
## Close fields
CHANGELOG: One write-plainly playbook (lead with the answer, a list before a paragraph, 80-word paragraphs) now guides the write-docs, research, reflect and release skills. `sampo readme check --prose PATH` checks any report, research note, CHANGELOG or close by its own limits, and `sampo check` warns on walls in the last day's research notes.
TITLE: Plain writing everywhere, checked by kind (T-4914)
LESSON: A writing rule that lives in one skill reaches one kind of output: put it in a shared playbook and give each kind its own counted limit, so a short-by-nature field isn't judged like a page.
NUMBERS: Sampo's own CHANGELOG.md has 7 entries over 80 words (189 at most); write-plainly.md itself passes; 4 skills point at one 33-line playbook instead of two copies of the rule
DOCS: docs/map/files-lib-3.md (fmreadme); plugin/skills/playbooks/references/context/write-plainly.md; plugin/skills/playbooks/references/context/INDEX.md
## Measurements
Sampo's own CHANGELOG.md has 7 entries over 80 words (189 at most); write-plainly.md itself passes; 4 skills point at one 33-line playbook instead of two copies of the rule
## Lessons
- A writing rule that lives in one skill reaches one kind of output: put it in a shared playbook and give each kind its own counted limit, so a short-by-nature field isn't judged like a page.
## Plan gaps
- failed first: step 1 failing tests first: ProseCheck and ProseGate classes in plugin/tests/test_readme.py (a long paragr…
## Files touched
- plugin/lib/sampo/readme.py
- plugin/skills/playbooks/references/context/INDEX.md
- plugin/skills/playbooks/references/context/docs.md
- plugin/skills/playbooks/references/context/write-plainly.md
- plugin/skills/reflect/SKILL.md
- plugin/skills/release/SKILL.md
- plugin/skills/research/SKILL.md
- plugin/skills/write-docs/SKILL.md
- plugin/tests/test_readme.py
