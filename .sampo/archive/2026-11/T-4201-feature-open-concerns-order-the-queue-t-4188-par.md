---
id: T-4201
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-4200]
source: followup
created: 2026-11-11T07:33:01Z
updated: 2026-11-11T09:51:50Z
builder_model: haiku
base: 0c7f35f524761c27ca4cebd7787039d8369c61f0
base_tree: 8e0958d08faf3790998609e68e642719567c8de1
predict_minutes: 47
predict_attempts: 1
plan0_at: 2026-11-11T09:02:38Z
plan0_scope: []
builder_returned: 2026-11-11T09:27:57Z
lane_stop: merged 2026-11-11T09:50:42Z
verified: strong
unproven: [docs]
lane_verified: 932d133e1461430391946d70233abb7767ab86a2
---
# FEATURE: open concerns order the queue (T-4188 part B): tasks linked to open concerns…
## Raw request
> FEATURE: open concerns order the queue (T-4188 part B): tasks linked to open concerns first, most-said first; sampo next, queue and status name them. #T-4200
## Interpretation
Reading 1 (taken): open concerns decide what is worked next: core.order_queue puts tasks linked to open concerns first, most-said first, then oldest (dependencies and the baseline/security hoists still win); `sampo next` names the top concern and its task as the required action; `sampo queue` shows the concern beside the task; `sampo status` gets one line (open concerns, the oldest, how many said twice or more). Reading 2 (ruled out): a priority field the agent sets: it would be set by the same focus that ignored the asks. Evidence (a direct read of 575 user messages): 'why isn't it pushed' 6 times, 'where can I see it' 9, one device bug 11 times while its unit tests were green; Sampo holds the tasks' side of the state and nothing holds the user's. Parent: T-4188 (its brief has the full design). Depends on the concerns module (the sibling task T-4200).
A complete version has:
- Ordering is structural (in order_queue), not a note; with no concerns the order is exactly today's.
- sampo next / queue / status lines as above; --json carries the concern id and times said.
## Assumptions (confidence)
## Acceptance criteria
- [x] tasks linked to open concerns are ordered first, most-said first, and sampo next names the top one — verify with `python3 plugin/tests/run.py test_concerns_order -k order`
- [x] dependencies and the baseline/security hoists still win, and no concerns means today's order — verify with `python3 plugin/tests/run.py test_concerns_order -k hoist`
- [x] queue suites stay green — verify with `python3 plugin/tests/run.py test_queue`
## Non-goals
## Approach (options → choice → why)
1) A sort key in core.order_queue from concerns.open(p); fails if: it reorders under the existing hoists, so the hoists stay first and a test pins that.
2) Raise priority on the briefs; fails if: state is duplicated and goes stale when a concern is shown.
3) use what exists: core.order_queue and its hoists, the next/queue/status renderers, concerns.open; likely outcome: choice 1.
4) do less: only the status line; fails if: a note again.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, README.md; past FIXes T-2266, T-2303, T-2304, T-2366, T-2400.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_concerns_order.py: linked tasks first, most-said first; hoists and dependencies still win; no concerns means today's order
2. [x] the sort key and the next/queue/status lines; MASTER.md; affected check green
## Resume here
<!-- auto -->
- 2026-11-11T09:09:15Z step 2/2: the sort key and the next/queue/status lines; MASTER.md; affected check green
- git: worktree-agent-afe8412ec0bde0ca1; 0 uncommitted
- touched since last checkpoint: .fm-scratch-red.txt, plugin/lib/sampo/core.py, plugin/tests/test_concerns_order.py, docs/map/files-lib-4.md, plugin/lib/sampo/concerns.py, plugin/lib/sampo/cli.py
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- `python3 plugin/tests/run.py test_concerns_order` → ✗ exit 1 · Ran 14 tests in 24.0s (2 jobs, 16 at a time; slowest: Verbs 2s, OrderKey 0s; cpu 5.2 s) / FAILED (2 classes: test_concerns_order.OrderKey, test_concerns_order.Verbs) (start tree + this task's tests) [ran] [tree 879994f87118] [world c30dcdb9a4] (2026-11-11T09:05:23Z)
- `python3 plugin/tests/run.py test_concerns_order` → ✗ exit 1 · Ran 14 tests in 14.2s (2 jobs, 16 at a time; slowest: Verbs 1s, OrderKey 0s; cpu 2.2 s) / FAILED (2 classes: test_concerns_order.Verbs, test_concerns_order.OrderKey) [ran] [tree 879994f87118] [world c30dcdb9a4] (2026-11-11T09:05:23Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_order` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 15 more green in the cache / OK [ran] [tree 3220b5458c8c] [world c30dcdb9a4] (2026-11-11T09:08:18Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_concerns_order test_queue` → exit 0 · Ran 6 tests in 106.4s (6 jobs, 16 at a time; slowest: QueueQuote 9s, QueuePreview 2s, Night 1s; cpu 7.9 s); 15 more green in the cache / OK [ran] [tree 206358f82569] [world c30dcdb9a4] (2026-11-11T09:15:28Z)
- `python3 plugin/tests/run.py test_concerns_order` → ✗ exit 1 · Ran 15 tests in 16.3s (2 jobs, 16 at a time; slowest: Verbs 1s, OrderKey 0s; cpu 4.7 s) / FAILED (2 classes: test_concerns_order.Verbs, test_concerns_order.OrderKey) (start tree + this task's tests) [ran] [tree 206358f82569] [world c30dcdb9a4] (2026-11-11T09:15:52Z)
- `python3 plugin/tests/run.py test_concerns_order` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 15 more green in the cache / OK [ran] [tree 206358f82569] [world c30dcdb9a4] (2026-11-11T09:15:52Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_cards_at_prompt test_check_paths test_ci_watch test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_gates test_design_sprint test_design_surfaces test_design_tokens test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_execution test_export test_fast_equiv test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research test_research_rigor test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_files test_session_fixes test_settings_scopes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [44.31s] [ran] [tree 206358f82569] [world c30dcdb9a4] (2026-11-11T09:27:44Z)
- (audit intent) `read the real queue the lane prints from the main project's state` → the first tasks are ones a said-again concern waits on, each with its concern line; with no concerns the order is today's [tree 206358f82569] (2026-11-11T09:28:15Z)
- (audit edge) `active and urgent hoists, dependencies, a concern whose task is closed` → hoists and dependencies still win; a closed task orders nothing [tree 206358f82569] (2026-11-11T09:28:15Z)
- (audit adversary) `15 order tests proved red then green, 206 queue tests, affected check exit 0 at 7057acb57; a test pins that hook paths never fold the ledger` → weakest: sampo next still names lane-merge and friction actions ahead of the top concern (captured) [tree 206358f82569] (2026-11-11T09:28:15Z)
- (audit operator) `sampo queue, next and status run on the real project` → queue lines carry 'the user is waiting: K-… said Nx' [tree 206358f82569] (2026-11-11T09:28:15Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_order -k order` → exit 0 · Ran 15 tests in 16.3s (2 jobs, 16 at a time; slowest: Verbs 1s, OrderKey 0s; cpu 1.8 s) / OK [ran] [tree 092061b72b2d] [world c30dcdb9a4] (2026-11-11T09:51:34Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns_order -k hoist` → exit 0 · Ran 3 tests in 0.9s (1 jobs, 16 at a time; slowest: OrderKey 0s; cpu 0.6 s) / OK [ran] [tree 092061b72b2d] [world c30dcdb9a4] (2026-11-11T09:51:34Z)
- (ac 3) `python3 plugin/tests/run.py test_queue` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 16 at a time; slowest: StateViews 0s; cpu 3.4 s); 39 more green in the cache / OK [ran] [tree 092061b72b2d] [world c30dcdb9a4] (2026-11-11T09:51:34Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7057acb57)` → as recorded before the merge, after lane tip 7057acb57 [tree 092061b72b2d] (2026-11-11T09:51:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7057acb57)` → as recorded before the merge, after lane tip 7057acb57 [tree 092061b72b2d] (2026-11-11T09:51:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7057acb57)` → as recorded before the merge, after lane tip 7057acb57 [tree 092061b72b2d] (2026-11-11T09:51:34Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7057acb57)` → as recorded before the merge, after lane tip 7057acb57 [tree 092061b72b2d] (2026-11-11T09:51:34Z)
## Log
- 2026-11-11T07:33:01Z created
- 2026-11-11T07:33:06Z planned: it has criteria and steps
- 2026-11-11T09:02:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4201.builder.md
- 2026-11-11T09:02:38Z focused
- 2026-11-11T09:02:38Z predicted from its closes: 47 min, 1 attempt(s)
- 2026-11-11T09:27:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T09:50:42Z merged worktree-agent-afe8412ec0bde0ca1 in merge train
- 2026-11-11T09:51:46Z done
- 2026-11-11T09:51:46Z verified: the full suite is green on 932d133e1, which contains 932d133e1
- 2026-11-11T09:51:49Z committed bcacd903b (1 file)
- 2026-11-11T09:51:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afe8412ec0bde0ca1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4188 [FEATURE L, planned, 4 steps] FEATURE!: the user's side of the state: a concerns ledger that orders the work (from…
- T-4202 [FEATURE M, planned, 2 steps] FEATURE: a concern opened this turn with no task, proof or answer holds the stop once…
- T-4200 [FEATURE M, active, 3 steps] FEATURE: concerns ledger (T-4188 part A): concerns folded from the steer meter's rows,…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
## Close fields
CHANGELOG: Open concerns order the queue: tasks linked to a concern the user raised come first, most-said first, and sampo next, queue and status name the concern (T-4201)
TITLE: open concerns order the queue (T-4201)
LESSON: A new sort key goes in the existing key tuple, after the hoists and before the type rank, and its input comes from opt-in verbs only so hook paths stay model-free and fast.
NUMBERS: queue verb with concerns folded: about 0.37 s on the real project (status 0.5 s; state --line unchanged at 0.1 s)
DOCS: docs/map/files-lib-4.md
## Measurements
queue verb with concerns folded: about 0.37 s on the real project (status 0.5 s; state --line unchanged at 0.1 s)
## Lessons
- A new sort key goes in the existing key tuple, after the hoists and before the type rank, and its input comes from opt-in verbs only so hook paths stay model-free and fast.
## Files touched
- plugin/tests/test_concerns_order.py
- .fm-scratch-red.txt
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
