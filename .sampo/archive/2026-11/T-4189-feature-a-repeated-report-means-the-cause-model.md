---
id: T-4189
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-4188]
source: user
created: 2026-11-11T05:49:45Z
updated: 2026-11-14T00:49:06Z
builder_model: haiku
base: 00da74bc4f87b704ed210b70957808e9a3cef5f7
base_tree: 2cdfc6ae9a34f7a53515b615aadfbc11a60f64b3
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-11-12T18:32:19Z
plan0_scope: []
builder_returned: 2026-11-13T05:24:27Z
lane_stop: merged 2026-11-13T07:00:45Z
lane_verified: febea0de25d97782cfc6740421ab040b8ebe8689
verified: strong
unproven: [docs]
---
# FEATURE!: a repeated report means the cause model is wrong (part of the concerns…
## Raw request
> FEATURE!: a repeated report means the cause model is wrong (part of the concerns ledger): when the user reports a symptom a second time (JARVIS: the car map 11 times in 3 days, each closed on green unit tests; here: 'why isn't GitHub pushed' 6 times, 'why is the CPU at 100%' 5 times), the linked task reopens and its first step is forced: instrument or look at the real surface (device log, live page, the pushed ref, a measurement) before any fix; a FIX whose defect lives on a real surface cannot close on unit tests alone, it needs the surface proof; a claimed fix is re-measured a day later against the complaint that caused it ('I thought this was fixed 600 tasks ago')
## Interpretation
Reading 1 (taken): when a concern is said a second time after its task closed (or after a fix was claimed), Sampo treats the cause model as wrong: the task reopens (or a follow-up FIX is made and linked) with a forced first step, "look at the real surface before any change: reproduce or instrument there (device log, the live page, the pushed ref, a measurement) and record what it shows", and that task cannot be finished on unit tests alone. Reading 2 (ruled out): raise its priority only: the same wrong fix is then made faster.
Evidence: one device bug was reported 11 times in 3 days, each time closed on red-then-green unit tests; logging of the real replies was added on about the 8th report. "I thought performance was fixed 600 tasks ago."
A complete version has:
- concerns.repeated(p): concerns said again after a linked task's close or after a shown proof (the proof is thereby wrong: state back to open, the proof kept as 'refuted').
- On detection (in the steermeter tick, off the hook path): the linked task is reopened if it closed within 7 days, else a FIX is captured and linked; either gets the forced first step and the brief line "reported again on <date>: the earlier cause was wrong or incomplete; earlier fix: <commit>".
- Finish gate: `sampo task finish` on a task carrying that step refuses until the step has evidence that is not a unit-test run: a `sampo concerns show --proof` on the concern, or evidence whose command is named in the project's surface commands (sampo smoke, shot, a deploy or build verb, curl of the surface) ; the refusal says which.
- Re-measure: a concern shown with a number is re-checked once, a day later, by the same command in the detached tick; a worse number reopens it.
- Any project; no model call beyond the reader's.
## Assumptions (confidence)
## Acceptance criteria
- [x] a repeat after a close reopens the task with the surface-first step — verify with `python3 plugin/tests/run.py test_concerns_repeat -k reopen`
- [x] finish refuses until the surface step has non-unit-test evidence, and says which — verify with `python3 plugin/tests/run.py test_concerns_repeat -k gate`
- [x] a shown number that got worse a day later reopens the concern — verify with `python3 plugin/tests/run.py test_concerns_repeat -k remeasure`
- [x] a repeated report means the cause model is wrong: a concern the user reports a second time after its linked task closed is found by concerns.repeated and its earlier proof is marked refuted — verify with `python3 plugin/tests/run.py test_concerns_repeat`
## Non-goals
## Approach (options → choice → why)
1) Reopen with a forced surface-first step and a finish gate on it; fails if: a project has no reachable surface (a library), so a concern whose surface is none is exempt and says so.
2) Ask a stronger model to re-diagnose on every repeat; fails if: it guesses from the same code without the surface, at frontier cost.
3) use what exists: concerns (T-4188), task reopen and step add, the finish gates in sampo gates, sampo smoke/shot; likely outcome: choice 1 is one detector, one step template and one gate.
4) do less: only a line in sampo next; fails if: a note again.
Choice: 1 on 3 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md; past FIXes T-2430, T-2439, T-2449, T-2474, T-2482.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_concerns_repeat.py: a concern said again after its task closed reopens the task with the surface-first step; finish refuses on unit-test evidence alone; surface none is exempt
2. [x] detector in the tick, reopen or linked FIX, the step template and brief line
3. [x] the finish gate and its refusal text; the day-later re-measure
4. [x] MASTER.md row; affected check green
## Resume here
<!-- auto -->
- 2026-11-12T18:44:30Z step 1/4: red tests in plugin/tests/test_concerns_repeat.py: a concern said again after its task closed reopens the task with the surface-first step; finish refuses on unit-test evidence alone; surface none is exempt
- git: worktree-agent-a6be5cb689aab2630; 2 uncommitted: plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py
- touched since last checkpoint: plugin/lib/sampo/concerns.py
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_concerns_repeat -k gate` → exit 0 · Ran 10 tests in 2.3s (1 jobs, 8 at a time; slowest: Gate 1s; cpu 1.4 s) / OK [ran] [tree 4745f81eb422] [world c30dcdb9a4] (2026-11-12T18:54:29Z)
- (step 3) `python3 plugin/tests/run.py test_concerns_repeat -k remeasure` → exit 0 · Ran 8 tests in 1.8s (1 jobs, 8 at a time; slowest: Remeasure 1s; cpu 1.0 s) / OK [ran] [tree 4745f81eb422] [world c30dcdb9a4] (2026-11-12T18:54:29Z)
- (step 4) `python3 plugin/tests/run.py test_concerns_repeat` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.0 s); 25 more green in the cache / OK [ran] [tree 4745f81eb422] [world c30dcdb9a4] (2026-11-12T18:54:30Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat -k reopen` → exit 0 · Ran 11 tests in 59.2s (3 jobs, 8 at a time; slowest: Reopen 1s, Remeasure 0s, Gate 0s; cpu 1.6 s; waited 117 s for a slot) / OK [ran] [tree 4745f81eb422] [world c30dcdb9a4] (2026-11-12T18:55:24Z)
- (audit intent) `read concerns.repeated, act, surface_gaps and the finish edit against the brief's Reading 1` → a concern said again after its linked task closed, after a shown proof, or re-measured worse, reopens the task (or files a linked FIX past 7 days) with the surface-first step; finish refuses that step on unit-test evidence and says which [tree 4745f81eb422] (2026-11-12T18:56:03Z)
- (audit edge) `read for a concern with an open task, one already handled, a paused Sampo, a quiet ledger, a surface of none` → an open task is left alone; a handled repeat is not acted on twice (the repeat event's since); act and tick do nothing while paused; a quiet ledger costs two stats; surface none is exempt [tree 4745f81eb422] (2026-11-12T18:56:03Z)
- (audit adversary) `asked what the re-measure runs and whether a brief's text can pass the gate falsely` → the re-measure runs the stored command without a shell under a 120 s cap; the gate counts only evidence lines Sampo ran itself (the ran mark), not typed ones; the command list is a heuristic and its limits are captured as a follow-up [tree 4745f81eb422] (2026-11-12T18:56:03Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_ci_watch test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_concerns_repeat test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research_rigor test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_files test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_lib test_smith_look test_smith_parse test_smith_small test_smith_survey test_smith_unproven test_smith_verify test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_more test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: docs/map/files-lib-4.md:44 is over 2000 characters · ✗ exit 1 · test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home, test_affected_rules.SelfDocsAffected · not run class: test_suite_hygiene.SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own / not run class: test_anergy.Anergy [ran] [tree 4745f81eb422] [world c30dcdb9a4] (2026-11-12T21:40:51Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_ci_watch test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_concerns_repeat test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research_rigor test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_files test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_lib test_smith_look test_smith_parse test_smith_small test_smith_survey test_smith_unproven test_smith_verify test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_more test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: docs/map/files-lib-4.md:44 is over 2000 characters · ✗ exit 1 · test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home · not run class: test_suite_hygiene.SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own / not run class: test_round_f.RoundF [ran] [tree 4745f81eb422] [world c30dcdb9a4] (2026-11-12T23:50:37Z)
- (audit intent) `read the merge of trunk and the fix commit b9f74126f: the one conflict hunk in concerns.fold and the two-line fix` → fold keeps both the lane's refuted-proof keys and trunk's named-documents key that note_plans reads; the surface refusal's list now says how many more it left out; the map text is its own line [tree efd8c2798f89] (2026-11-13T05:28:12Z)
- (audit edge) `read the fold hunk for a concern with neither a refuted proof nor a named document, and the refusal with more than three commands` → both keys are simply absent or empty; joinmore names the rest as a count [tree efd8c2798f89] (2026-11-13T05:28:13Z)
- (audit adversary) `asked whether the merged fold can lose trunk's plan-left behaviour` → test_drive_plan_left passes alone (9 of 9) and failed once in a combined run under load with an idle-line output; the builder calls it load flakiness, which is unproven: the train's gate decides [tree efd8c2798f89] (2026-11-13T05:28:13Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k reopen` → exit 0 · Ran 11 tests in 2.3s (3 jobs, 8 at a time; slowest: Reopen 1s, Remeasure 0s, Gate 0s; cpu 1.6 s) / OK [ran] [tree 433f1ff74770] [world c30dcdb9a4] (2026-11-14T00:48:18Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_repeat -k gate` → exit 0 · Ran 10 tests in 2.9s (1 jobs, 8 at a time; slowest: Gate 2s; cpu 1.5 s) / OK [ran] [tree 433f1ff74770] [world c30dcdb9a4] (2026-11-14T00:48:18Z)
- (ac 3) `python3 plugin/tests/run.py test_concerns_repeat -k remeasure` → exit 0 · Ran 8 tests in 2.0s (1 jobs, 8 at a time; slowest: Remeasure 1s; cpu 1.1 s) / OK [ran] [tree 433f1ff74770] [world c30dcdb9a4] (2026-11-14T00:48:18Z)
- (ac 4) `python3 plugin/tests/run.py test_concerns_repeat` → exit 0 · Ran 7 tests in 6.4s (1 jobs, 8 at a time; slowest: Reopen 1s; cpu 4.0 s); 18 more green in the cache / OK [ran] [tree 433f1ff74770] [world c30dcdb9a4] (2026-11-14T00:48:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b9f74126f)` → as recorded before the merge, after lane tip b9f74126f [tree 433f1ff74770] (2026-11-14T00:48:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b9f74126f)` → as recorded before the merge, after lane tip b9f74126f [tree 433f1ff74770] (2026-11-14T00:48:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b9f74126f)` → as recorded before the merge, after lane tip b9f74126f [tree 433f1ff74770] (2026-11-14T00:48:18Z)
## Log
- 2026-11-11T05:49:45Z created
- 2026-11-11T06:07:51Z planned: it has criteria and steps
- 2026-11-11T06:07:53Z set depends_on=['T-4188']
- 2026-11-12T18:31:12Z JARVIS logs, second read (2026-11-12): the pattern repeated on two more subjects in 38 hours. The car map's detail was asked for 4 times (11-11 15:07, 17:17; 11-12 00:05, 16:07) and the car voice's stutter 4 times (11-11 16:57; 11-12 00:27, 16:07, 16:23); between them T-1073, T-1104 and T-1105 there closed as done on unit tests and goldens only, and the fourth message lists the same things as missing (signs, depth, height, bridges). Raised to the front of the queue.
- 2026-11-12T18:31:13Z set priority=urgent
- 2026-11-12T18:32:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4189.builder.md
- 2026-11-12T18:32:19Z focused
- 2026-11-12T18:32:19Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-11-12T18:56:04Z check started on d41032e27 (pid 3387003, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4189.log)
- 2026-11-12T18:56:04Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T21:40:51Z check started on d41032e27 (pid 3726629, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4189.log)
- 2026-11-12T21:40:51Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T23:50:38Z check cut off 2x at its deadline on d41032e27: run sampo check --affected --hold --evidence T-4189 in the lane
- 2026-11-13T07:00:45Z merged worktree-agent-a6be5cb689aab2630 in merge train
- 2026-11-13T10:02:13Z verified: the full suite is green on b874db70a, which contains febea0de2
- 2026-11-14T00:48:52Z done
- 2026-11-14T00:49:00Z committed 0127b66cf (1 file)
- 2026-11-14T00:49:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6be5cb689aab2630
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4188 [FEATURE L, planned, 4 steps] FEATURE!: the user's side of the state: a concerns ledger that orders the work (from…
- T-4200 [FEATURE M, done, 3 steps] FEATURE: concerns ledger (T-4188 part A): concerns folded from the steer meter's rows,… — lesson: Green tests on fake rows hid that no …
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: a concern the user reports again after its task closed (or after a shown proof, or when its shown number is worse a day later) reopens that task, or captures a linked FIX, with a forced 'look at the real surface first' step, and sampo task finish refuses it on unit-test evidence alone (T-4189)
TITLE: A repeated report reopens its task with a surface-first step (T-4189)
LESSON: when a symptom is reported again the cause model is wrong, so the fix path forces a look at the real surface; green unit tests are not evidence about what the user sees.
NUMBERS: JARVIS box: the car map 11 times in 3 days, then 4 more times and the car voice 4 times in the 38 hours to 2026-11-12, each closed on unit tests.
DOCS: docs/map/files-lib-4.md
## Measurements
JARVIS box: the car map 11 times in 3 days, then 4 more times and the car voice 4 times in the 38 hours to 2026-11-12, each closed on unit tests.
## Lessons
- when a symptom is reported again the cause model is wrong, so the fix path forces a look at the real surface; green unit tests are not evidence about what the user sees.
## Files touched
- plugin/tests/test_concerns_repeat.py
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/steermeter.py
- .fm-scratch/note.txt
- docs/map/files-lib-4.md
- CHANGELOG.md
- MASTER.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- plugin/agents/fm-builder.md
- plugin/lib/fmguard.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/train.py
- plugin/tests/test_accept_batch.py
- plugin/tests/test_bench_swe.py
- plugin/tests/test_close_fields_why.py
- plugin/tests/test_drive_plan_left.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_overrefusal.py
- plugin/tests/test_land_refused_active.py
- plugin/tests/test_self_match_wait.py
- plugin/tests/test_smith_carry.py
