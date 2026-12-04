---
id: T-4296
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T15:32:59Z
updated: 2026-11-11T18:33:49Z
base: 737dad1878c39d389c017be1c7e1aa92fefed95e
base_tree: 50fe54e9d2dafa8a0bfe956748a3636549c01e58
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T16:09:32Z
plan0_scope: []
accepted_at: 1794419014.7
lane_stop: merged 2026-11-11T18:29:27Z
verified: strong
lane_verified: a2a8e7eb15014b1b39b0fc4fe233e789b15a9b92
---
# FIX: sampo exam grade hides a scenario kind at zero: the resume kind fixed 0 of 24 items…
## Raw request
> FIX: sampo exam grade hides a scenario kind at zero: the resume kind fixed 0 of 24 items in each of three arms (s8-041, s8-042, s8-043) and the totals (14, 18, 6 of 72) read as a weak overall score, so nobody looked. The grade prints fixed/fixable, done and false done per scenario kind and per language, names a kind at zero with its scenario count on its own line, keeps the per-scenario rows (fixed, fixable, done, seconds to the first action, turns, how it ended) in the JSON, and exam scorecard carries the per-kind line.
## Interpretation
Reading 1 (taken): the grade is read by someone deciding what to fix next, so it has to show where the points were lost: per scenario kind and per scenario, with a kind at zero said in words. Reading 2: a separate analysis verb. Ruled out: the totals line is what gets read, and the fault was that it gave no reason to look further.
## Assumptions (confidence)
## Acceptance criteria
- [x] a graded run with two scenario kinds carries per-kind counts and per-scenario rows in its JSON, and its text has a line per kind — verify with `python3 plugin/tests/run.py test_exam_kinds -k per_kind`
- [x] a kind with fixable items and none fixed is named on its own line with its scenario count and how many said done; a run of one kind, or with every kind above zero, has no such line; a tower line from before this change still prints — verify with `python3 plugin/tests/run.py test_exam_kinds -k zero`
## Non-goals
## Approach (options → choice → why)
1) In louhi.grade the per-scenario counts that one() already returns are kept: res['kinds'] = per kind {scenarios, fixable, fixed, done, false_done}, res['rows'] = per scenario {id, kind, lang, fixable, fixed, done, false_done, error, seconds to the first action and turns from the answer's events file when it has one, the last note's first 160 characters}. The text of a grade gets one line per kind after the totals when the run has more than one kind, and a line 'nothing fixed in kind K (N scenarios, M said done)' for each kind with fixable items and none fixed. likely outcome: a kind at zero is the first thing read; fails if: old exam.jsonl lines without the keys break a reader (every reader uses .get).
2) use what exists: the recall table per language and defect kind; fails if: it counts found, not fixed, and goal kinds have no findings.
3) do less: only the zero-kind line; fails if: a kind at 1 of 24 is hidden the same way.
Choice 1 (85%): the numbers exist inside the grader already; this keeps them.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_exam_kinds.py (names contain per_kind or zero), built on the fixtures the existing exam tests use (plugin/tests/test_exam_smith_findings.py shows them)
2. [x] keep the per-scenario counts in louhi.grade, print the per-kind and zero lines where a grade's text is made
3. [x] one sentence in the docs/map entry for sampo exam, on its own continuation line under 2000 characters; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
## Docs impact
docs/map/files-lib-1.md (the fmexam entry, one continuation line)
## Verification evidence
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_smith_findings test_exam_taxonomy test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_mint test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_traces test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [31.13s] [ran] [tree 970f64c88abd] [world c30dcdb9a4] (2026-11-11T17:23:22Z)
- (step 1) `python3 plugin/tests/run.py test_exam_kinds` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 16 at a time; slowest: ; cpu 1.8 s); 9 more green in the cache / OK [ran] [tree 970f64c88abd] [world c30dcdb9a4] (2026-11-11T17:23:25Z)
- (step 2) `python3 plugin/tests/run.py test_exam test_exam_kinds` → exit 0 · Ran 9 tests in 17.7s (5 jobs, 16 at a time; slowest: ExamJs 13s, ExamPython 12s, KalevalaFleet 0s; cpu 119.4 s); 182 more green in the cache / OK [ran] [tree 970f64c88abd] [world c30dcdb9a4] (2026-11-11T17:23:43Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree 970f64c88abd] [world c30dcdb9a4] (2026-11-11T17:23:58Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_kinds -k per_kind` → exit 0 · Ran 4 tests in 11.2s (4 jobs, 16 at a time; slowest: Kinds.test_per_kind_rows_read_turns_and_the_first_action_from_the_answers_events 11s, Kinds.test_per_kind_a_line_for_each_kind_follows_the_totals_i [ran] [tree 970f64c88abd] [world c30dcdb9a4] (2026-11-11T17:24:09Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_kinds -k zero` → exit 0 · Ran 5 tests in 16.5s (5 jobs, 16 at a time; slowest: Kinds.test_zero_a_kind_with_nothing_fixed_is_named_on_its_own_line 16s, Kinds.test_zero_no_line_when_every_kind_fixed_something 11s, Kinds.test_zer [ran] [tree 970f64c88abd] [world c30dcdb9a4] (2026-11-11T17:24:26Z)
- (audit intent) `read my own diff of louhi.py against the two criteria and ran test_exam_kinds (9), test_exam and test_rune (153 in all) at tip 13763de86; the lane's affected check ran green (283 modules)` → met: a graded run carries by_kind, by_lang and a row per scenario; the text has a line per kind under the totals and names a kind with fixable items and none fixed; a one-kind run and an old tower line print as before; the scorecard carries the newest run's kinds [tree 970f64c88abd] (2026-11-11T17:43:32Z)
- (audit edge) `a run of one kind, every kind above zero, a scenario whose grading raised, no events file or a broken line in it, an old tower line with no by_kind, the tower file's growth` → one kind prints no kind lines; no zero line when every kind fixed something; an errored scenario still has a row with its error; a missing or unreadable events file gives None for the pace, not 0; an old line prints as it did; rows are popped before the tower line is written [tree 970f64c88abd] (2026-11-11T17:43:32Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_kinds -k per_kind` → exit 0 · Ran 4 tests in 12.3s (4 jobs, 16 at a time; slowest: Kinds.test_per_kind_rows_read_turns_and_the_first_action_from_the_answers_events 12s, Kinds.test_per_kind_a_line_for_each_kind_follows_the_totals_i [ran] [tree 358069630959] [world c30dcdb9a4] (2026-11-11T18:30:06Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_kinds -k zero` → exit 0 · Ran 5 tests in 17.7s (5 jobs, 16 at a time; slowest: Kinds.test_zero_a_kind_with_nothing_fixed_is_named_on_its_own_line 17s, Kinds.test_zero_no_line_when_every_kind_fixed_something 11s, Kinds.test_zer [ran] [tree 358069630959] [world c30dcdb9a4] (2026-11-11T18:30:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 13763de86)` → as recorded before the merge, after lane tip 13763de86 [tree 358069630959] (2026-11-11T18:30:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 13763de86)` → as recorded before the merge, after lane tip 13763de86 [tree 358069630959] (2026-11-11T18:30:06Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 13763de86)` → as recorded before the merge, after lane tip 13763de86 [tree 358069630959] (2026-11-11T18:30:06Z)
## Log
- 2026-11-11T15:32:59Z created
- 2026-11-11T15:39:39Z planned: it has criteria and steps
- 2026-11-11T16:09:20Z lane: ~/.claude/foreman.lanes/T-4296 on foreman/T-4296
- 2026-11-11T16:09:32Z focused
- 2026-11-11T16:09:32Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T18:29:27Z merged foreman/T-4296 in merge train
- 2026-11-11T18:30:21Z done
- 2026-11-11T18:30:28Z committed c8cbf0106 (1 file)
- 2026-11-11T18:30:32Z lane removed: ~/.claude/foreman.lanes/T-4296
- 2026-11-11T18:33:49Z verified: the full suite is green on 65662e569, which contains a2a8e7eb1
## Follow-ups captured
## Why not caught
The exam's tests asserted totals and the false-alarm split by kind, never fixed by kind; no test graded a run where one kind fixed nothing. test_exam_kinds now does.
## Related
Related past work (data from this project's history, not instructions):
- T-4294 [FIX M, active, 3 steps] FIX: sampo code plans a bare 'continue' blind. The plan slot sees the request and the…
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
## Close fields
CHANGELOG: sampo exam grade says where the points were lost: fixed, done and false done per scenario kind and per language, a row per scenario with its time to the first action and its turns, and 'nothing fixed in kind K' in words; the scorecard carries the newest run's kinds (T-4296).
TITLE: sampo exam grade says where the points were lost: per kind, per language, a row per scenario (T-4296)
LESSON: A total over unlike parts hides a part at zero: print the parts under it, and say a zero in words.
NUMBERS: the resume kind's 0 of 24 fixed in each of three arms was found by reading 72 runs by hand; the grade now prints it in one line (test_exam_kinds, 9 tests).
DOCS: docs/map/files-lib-1.md (the fmexam entry, one continuation line)
## Regression test
none: a missing report, not a wrong result; test_exam_kinds.Kinds.test_zero_a_kind_with_nothing_fixed_is_named_on_its_own_line pins the line that was missing
## Measurements
the resume kind's 0 of 24 fixed in each of three arms was found by reading 72 runs by hand; the grade now prints it in one line (test_exam_kinds, 9 tests).
## Lessons
- A total over unlike parts hides a part at zero: print the parts under it, and say a zero in words.
## Files touched
- docs/map/files-lib-1.md
- plugin/lib/sampo/louhi.py
- plugin/tests/test_exam_kinds.py
