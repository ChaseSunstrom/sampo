---
id: T-3907
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T08:19:28Z
updated: 2026-11-08T20:50:19Z
builder_model: haiku
base: 8cd5af0a94651daef7f7637b85310fb352867f9c
base_tree: cb2ac1283a5c3f6e91c35b1b14b91224be0db6e2
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T12:37:15Z
plan0_scope: []
builder_returned: 2026-11-08T13:02:47Z
lane_stop: merged 2026-11-08T17:48:11Z
lane_verified: 2651d11681bceb51b0be0f05953d2f6f09e17838
verified: strong
unproven: [tui-unshot]
---
# A task closed inside its own lane (sampo task finish in foreman.lanes/T-N) is never…
## Raw request
> A task closed inside its own lane (sampo task finish in foreman.lanes/T-N) is never landed: sampo lane land --first T-3897 said 'not a finished lane waiting on a merge here (merged, parked or still building)' for done tasks whose lane branch holds unmerged commits (T-3897, T-3890, T-3858 on 2026-11-08); count a done task with an unmerged lane branch as finished, so the land trains it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a task closed inside its lane whose branch holds commits the build branch lacks counts as a finished lane: sampo lane land and --first take it into a train — verify with `python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then finished_lanes counts a done task with unmerged lane commits
## Resume here
## Docs impact
none: internal lane-selection behaviour, no user-facing doc names it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Land 0s; cpu 1.9 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree 2d0bea6b97e3] [world 3c28630d6b] (2026-11-08T12:38:07Z)
- (ac 1) `python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed 2>&1 | grep -v "^$" | head -20` → ✗ exit 1 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Land 0s; cpu 0.6 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree cc8e89457fdf] [world 3c28630d6b] (2026-11-08T12:38:27Z)
- (ac 1) `python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed 2>&1 | grep -v "^$" | head -20` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Land 0s; cpu 0.8 s) / OK [ran] [tree 6ed66424bffa] [world 3c28630d6b] (2026-11-08T12:38:36Z)
- (step 1) `python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed 2>&1 | grep -v "^$" | head -20` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Land 0s; cpu 0.8 s) / OK [ran] [tree 6ed66424bffa] [world 3c28630d6b] (2026-11-08T12:38:36Z)
- (step 1) `python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Land 0s; cpu 0.8 s) / OK [ran] [tree 6ed66424bffa] [world 3c28630d6b] (2026-11-08T12:38:39Z)
- (audit self) `read the diff of 16b13327d (core.finished_lanes filter, train._close done branch, test); counted lanes of done tasks holding commits main lacks: only T-3858, T-3897, T-3908, the intended ones, so the wider filter adds no stray trains; cherry-picked lanes show ahead=0 here` → pass: done-in-lane tasks with unmerged commits are trained and their lane removed; a failed removal is reported for a hand close [tree e757a7e13324] (2026-11-08T12:47:44Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_cards_at_prompt test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_fast_equiv test_find test_finish_proved test_finish_reuse test_finished_lanes_batch test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research test_research_rigor test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_files test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_more test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · test_bench_family.Ablation, test_bench_family.Duel, test_reaper.Hook, test_unattended.RunModels, test_bash_touch.BashTouches, test_code.Toolchain, test_ecosystem.VersionSkew, test_inbox_more.Prefer, test_judgment.BaseRateNote, test_oracle.Oracle, test_outcomes.CalibrationHarness, test_outcomes.ModelRouter, test_outcomes.TrackRecord, test_perf_bench.Bench, test_planning.TierDrift, test_profile.Profile, test_prove_steer.ProveSteer, test_readme.Plan, test_readme.Routing, test_redefinitions.Redefinitions, test_replan.Order, test_roles.Noticed, test_round_f.RoundF, test_round_g.RoundG, [ran] [tree 6ed66424bffa] [world 3c28630d6b] (2026-11-08T12:48:14Z)
- `nice -n 10 python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed` → ✗ exit 1 · Ran 1 tests in 22.2s (1 jobs, 16 at a time; slowest: Land 0s; cpu 3.3 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree 6ed66424bffa] [world 3c28630d6b] (2026-11-08T12:51:36Z)
- `nice -n 10 python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed` → exit 0 · Ran 1 tests in 23.2s (1 jobs, 16 at a time; slowest: Land 1s; cpu 1.1 s) / OK [ran] [tree 6ed66424bffa] [world 3c28630d6b] (2026-11-08T12:51:36Z)
- (audit self) `read git diff 2651d1168^1 2651d1168 (core.finished_lanes status filter CLOSED -> != dropped, train._close done-in-lane branch with lanes.remove and PolicyError/UsageError handling, test_a_lane_closed_in_place_is_landed): a done task holding its lane waits on unmerged commits like any other and its lane is removed after landing; a failed remove is reported, not raised; dropped still excluded` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:25Z)
- (ac 1) `python3 plugin/tests/run.py -k test_a_lane_closed_in_place_is_landed` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Land 0s; cpu 0.7 s) / OK [ran] [tree 765ef70d4006] [world 3c28630d6b] (2026-11-08T20:50:05Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 16b13327d)` → as recorded before the merge, after lane tip 16b13327d [tree 765ef70d4006] (2026-11-08T20:50:05Z)
## Log
- 2026-11-08T08:19:28Z created
- 2026-11-08T12:37:00Z planned: it has criteria and steps
- 2026-11-08T12:37:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3907.builder.md
- 2026-11-08T12:37:15Z focused
- 2026-11-08T12:37:15Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T17:48:11Z merged worktree-agent-ae1415e44c8189e9d in merge train
- 2026-11-08T17:54:24Z verified: the full suite is green on ba0d43dec, which contains 2651d1168
- 2026-11-08T17:55:25Z close-prep: sampo shape exists now (sampo shape --help works), so the self-docs refusal on fm shape is stale; recorded fresh self audit
- 2026-11-08T20:50:11Z done
- 2026-11-08T20:50:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae1415e44c8189e9d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-3135 [FIX S, done, 2 steps] The builder cap counts builders still working, not finished lanes waiting on a merge; unmerged finished lanes get their own larger cap, so …
- T-3500 [FEATURE M, done, 4 steps] Sampo lands its own lanes: the builder's return records the changelog line, lesson and numbers, and sampo lane land trains, closes, par…
- decision 2026-10-31: [reverses: a later Mission's lane waits only for earlier-Mission lanes launched before it] Mission-order merging, revised: lanes that are ready merg…
## Close fields
CHANGELOG: A task closed inside its own lane whose branch holds unmerged commits now counts as a finished lane, so sampo lane land and --first train it (T-3907).
TITLE: Land tasks closed inside their lane (T-3907)
DOCS: none: internal lane-selection behaviour, no user-facing doc names it
LESSON: When a state check filters out closed tasks, look for tasks that close before their work merges.
NUMBERS: none: a lane-selection fix with no metric
## Measurements
none: a lane-selection fix with no metric
## Lessons
- When a state check filters out closed tasks, look for tasks that close before their work merges.
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
- plugin/hooks/statusline
- plugin/lib/fmbenchswe.py
- plugin/lib/fmdockershim.py
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/dockershim.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_ambient.py
- plugin/tests/test_bench_swe.py
- plugin/tests/test_budget.py
- plugin/tests/test_diagnosis.py
- plugin/tests/test_docsdrift.py
- plugin/tests/test_exam.py
- plugin/tests/test_graph.py
- plugin/tests/test_incident.py
- plugin/tests/test_ledger_chain.py
- plugin/tests/test_mint.py
- plugin/tests/test_moons_scale.py
- plugin/tests/test_prove.py
- plugin/tests/test_reaper.py
- plugin/tests/test_showpieces.py
- plugin/tests/test_suite_hygiene.py
- plugin/tests/test_task_ergonomics.py
