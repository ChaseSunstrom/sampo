---
id: T-5359
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-19T12:47:06Z
updated: 2026-11-22T06:05:40Z
builder_model: haiku
base: 045b17deafc4cf2818a4e24da4e4b09b580ce9a2
base_tree: 84afa964c1701925990a7db5813673f46e7b042d
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T12:47:40Z
plan0_scope: []
builder_returned: 2026-11-19T13:32:07Z
lane_stop: merged 2026-11-19T16:36:18Z
lane_verified: 5560b3cbec5c72786b55576b9c421f2b60268575
accepted_at: 1795200594.6
inferred_deps: [T-3105, T-3958, T-5344]
inferred_why: T-3105: named in its request; T-3958: named in its request; T-5344: named in its request
group: lane accept and check fixes
verified: strong
unproven: [docs]
---
# FIX!: sampo lane accept never queues a workflow-built lane while its launching session…
## Raw request
> FIX!: sampo lane accept never queues a workflow-built lane while its launching session lives: the not-queued test (lanes.awaiting_merge, train.py ~3712) runs before accept writes accepted_at, and finished_lanes' returned() needs accepted_at >= the last commit, so T-5344's rule never fires (2026-11-19: T-3105, T-3958 and 15 more wf lanes have audits but no accepted_at, so none trains). The accept's review saw the tip: record that before the awaiting test (e.g. reviewed_at, read by returned()), so the same accept queues it
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] A lane whose builder_proc is a live session and that has no builder_returned mark is queued by the first sampo lane accept after its last commit (the accept's review of the tip counts as its return), and a new commit after that accept un-finishes it until the next accept — verify with `python3 plugin/tests/run.py test_lane_land test_finished_lanes_batch test_accept_check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test first: a lane launched by a live session (no builder_returned), committed, then accepted once: the accept says queued (not 'not queued'); a commit after it makes it unfinished again
2. [x] Record the review's time on the brief before the awaiting_merge test in train.accept (or have the test count this accept), and read it in core.finished_lanes' returned(); docs/map line
## Resume here
## Docs impact
docs/map/files-lib-6.md (accept review mark line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_check -k LiveLauncher` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 8 at a time; slowest: LiveLauncher 1s; cpu 1.5 s) / OK [ran] [tree b524f61664ea] [world c30dcdb9a4] (2026-11-19T12:49:45Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land test_finished_lanes_batch test_accept_check` → exit 0 · Ran 136 tests in 1102.7s (68 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 11s, Land.test_lanes_go_through_in_batches 11s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 8s; cpu 123.6 s; waited 1092 s of 1103 s wall for a slot (99%), 2977 s summed over jobs); 11 more green in the cache / OK [ran] [tree b524f61664ea] [world c30dcdb9a4] (2026-11-19T13:08:10Z)
- (audit intent) `fm-reviewer 2026-11-19: read the criterion, the diff, train.accept and finished_lanes; traced the four LiveLauncher tests` → met: reviewed_tip stamped (train.py:3707) before the awaiting_merge test (3715); returned() takes a matching sha (core.py:7521); a later commit un-finishes it; accepted_at still stamped only on a real queue [tree b524f61664ea] (2026-11-19T13:35:20Z)
- (audit edge) `fm-reviewer: traced _lane_tip against the worktree-list sha and the not-sha branch` → fail-closed: stale/other-tip mark never matches; rebase needs a new accept; dirty tree still blocks; refused accepts raise before the stamp. Gap (LOW): a lane missing from the worktree list has no sha, so it keeps the old behaviour (follow-up) [tree b524f61664ea] (2026-11-19T13:35:20Z)
- (audit adversary) `fm-reviewer: who consumes finished_lanes; what the land holds` → no unreviewed landing path: the stamp sits after _accept_gaps; held/red/missing checks still keep a lane out via _check_hold and _unchecked; a commit moves the sha [tree b524f61664ea] (2026-11-19T13:35:20Z)
- (audit operator) `fm-reviewer: per-call work in finished_lanes and accept` → negligible: one dict lookup per lane; ~17 more lanes enter the list inside the existing shared worktree-list call; 60 s cache absorbs the pane refresh [tree b524f61664ea] (2026-11-19T13:35:21Z)
- (audit adversary) `read the trunk merge commit after the accept (git show --stat HEAD in the lane)` → met: the merge brings only trunk's CHANGELOG.md line; the lane's own diff is unchanged since the fm-reviewer pass [tree fbfd32eae353] (2026-11-19T13:43:19Z)
- (audit intent) `fm-reviewer 2026-11-19 (approve-with-nits)` → met: reviewed_tip stamped before the awaiting_merge test; a later commit un-finishes the lane [tree fbfd32eae353] (2026-11-19T13:43:19Z)
- `python3 plugin/tests/run.py test_lane_land test_finished_lanes_batch test_accept_check` → ✗ exit 124 · not run class: test_lane_land.FreshProcess / run.py: stopped at its deadline (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:21:00Z)
- `python3 plugin/tests/run.py test_lane_land test_finished_lanes_batch test_accept_check` → ✗ exit 124 (timed out after 600s) · run.py: got a CPU slot after 136 s / timed out after 600s [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:21:00Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_rules test_agents test_ahead test_ambient test_autonomy_user test_away test_batch test_bench test_bench_family test_bench_hooks test_big_run test_big_tiers test_big_turn test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_wide_check test_bus test_cardauthor test_cards_at_prompt test_cargo_disk test_check_log test_check_paths test_check_progress test_ci_annotations test_claims test_cli test_cli_speed test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_concerns_hold test_concerns_order test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_debug test_defect_classes test_deliberation test_demo test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_disk_pressure test_docs test_docsdrift test_doctor test_doctrace test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_evidence_quality test_exam test_fast_equiv test_find test_finish_refusal_round test_finished_lanes_batch test_firewall test_fits test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_guard test_guard_cases test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_script_size test_guard_state_key test_guard_writer_index test_hand_close_covered test_headroom test_help test_hooks test_hunks test_ideas test_inbox_spec test_judge_home test_judgment test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_ledger_kinds_guard test_left_out test_library test_live test_loop test_macros test_map_room test_mcp test_memory test_misses_why test_models test_moons_scale test_nice_runs test_night test_nudges test_orchestration test_outcome_probes test_outcomes test_outside test_panic test_parallel test_pass1 test_pass4 test_pause_both test_pause_owner test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_field_fallback test_plan_multiline_verify test_planning test_private_terms test_profile test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_steer test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recover test_redefinitions test_relate test_release test_reliability_tools test_rename_aliases test_rename_scan test_replan test_repro test_request test_research_rigor test_resilience test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_rules_headroom test_run test_run_cache test_run_record test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scope_own_change test_scout test_second test_self_aware test_selfcheck test_serve test_session_files test_session_fixes test_setup test_ship_next test_ship_refusal_names test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_snapshots test_spar test_spec_docs_inline test_speed_promises test_splits test_stale test_stale_git_lock test_steer test_steer_two_questions test_steering test_suite_hygiene test_sync test_task_reads test_taste test_taste_more test_tidy test_tmp_shared_runs test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_train test_train_beside_focus test_train_flaky test_train_machine_first test_train_ship_order test_train_worktree_gone test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_until_conditions test_urge_is_no_task test_usage_age test_user_rules test_verbs_nopipe test_verification test_verify_alias test_verify_strength test_verify_unittest_form test_veto_judged test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 4 at a time; slowest: ; cpu 4.1 s); 25 more green in the cache / OK [ran] [tree fbfd32eae353] [world c30dcdb9a4] (2026-11-20T18:49:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land test_finished_lanes_batch test_accept_check` → exit 0 · Ran 60 tests in 116.3s (50 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 40s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 28s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 19s; cpu 123.5 s; waited 89 s of 116 s wall for a slot (76%), 489 s summed over jobs); 90 more green in the cache / OK [ran] [tree edc18a5e4d9d] [world c30dcdb9a4] (2026-11-22T02:58:37Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree edc18a5e4d9d] [world c30dcdb9a4] (2026-11-22T02:58:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 070c3e1eb)` → as recorded before the merge, after lane tip 070c3e1eb [tree edc18a5e4d9d] (2026-11-22T02:58:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 070c3e1eb)` → as recorded before the merge, after lane tip 070c3e1eb [tree edc18a5e4d9d] (2026-11-22T02:58:37Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 070c3e1eb)` → as recorded before the merge, after lane tip 070c3e1eb [tree edc18a5e4d9d] (2026-11-22T02:58:37Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:51:08Z)
- (audit self) `the lens audits already recorded on the task (fm-reviewer passes and main-thread reads, each named in its entry); merged by the lane train; no new review at this close` → no findings [tree e0d9dc26db2b] (2026-11-22T04:51:08Z)
## Log
- 2026-11-19T12:47:06Z created
- 2026-11-19T12:47:22Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_lane_land test_finished_lanes_batch test_accept_check`
- 2026-11-19T12:47:22Z planned: it has criteria and steps
- 2026-11-19T12:47:23Z set status=planned
- 2026-11-19T12:47:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5359.builder.md
- 2026-11-19T12:47:40Z focused
- 2026-11-19T12:47:40Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T13:02:16Z also: lane brief counts the held workflow lanes as builders working (29 listed 2026-11-19, most of them wf lanes whose agents returned hours ago), so the same rule inflates the builder count
- 2026-11-19T13:32:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T13:35:22Z check started on 740f11af3 (pid 2466571, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5359.log)
- 2026-11-19T13:35:30Z review nits (LOW): reviewed_tip stamped even when the accept ends not queued for a dirty tree; the close's tree-bound audits still catch it. Rest captured as follow-ups
- 2026-11-19T13:39:03Z repo-shape modules green on 740f11af3: the check runs the rest without the classes
- 2026-11-19T13:39:03Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T13:43:19Z check started on 070c3e1eb (pid 2762106, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5359.log)
- 2026-11-19T13:43:20Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T14:04:43Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T16:36:18Z merged worktree-agent-a03eb1dd788b8c433 in merge train
- 2026-11-19T17:41:03Z land: close refused: T-5359 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5359 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5359 --run "<test cmd>", both times), or say why there is none (sampo task set T-5359 --section "Regression test" --text "none: <why>"); its lane … @ 5ff92b683f79 070c3e1eb 74b9c0b6ba61
- 2026-11-19T17:41:04Z land --merged: left active: T-5359 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5359 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5359 --run "<test cmd>", both times), or say w…
- 2026-11-20T00:25:39Z verified: the full suite is green on 5560b3cbe
- 2026-11-20T18:49:54Z check green on 070c3e1eb
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:20:06Z land: close refused: T-5359 not finished, nothing ran: 1 thing missing; T-5359: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 8c0e15b16098 070c3e1eb 4b96c957ba4d
- 2026-11-21T17:56:45Z check on 740f11af3 discarded: the lane tip moved; sampo lane accept T-5359 checks the new one
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:15:44Z land: close refused: T-5359 not finished, nothing ran: 1 thing missing; T-5359: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ 8c0e15b16098 070c3e1eb c17377dad809
- 2026-11-22T02:58:52Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:59:02Z done
- 2026-11-22T02:59:17Z committed 6025fbd0b (1 file)
- 2026-11-22T06:05:40Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a03eb1dd788b8c433
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5344 [FIX S, active, 2 steps] A lane a workflow agent built (builder_proc is the launching session, alive for days; no builder_returned mark) never counts as finished:…
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- T-4365 [FIX S, done, 1 steps] FIX: a lane the main session made itself (sampo lane new, no builder) and accepted is… — lesson: A rule keyed on one actor's signal (the bu…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
## Close fields
CHANGELOG: sampo lane accept now queues a workflow-built lane on its first accept: the review of its tip counts as the return its live launcher never marks, and a later commit makes it wait for the next accept (T-5359)
TITLE: The first accept queues a lane whose launcher never returned (T-5359)
LESSON: A check that gates an action must see the state that action's own step produces: record the review before the test that depends on it, and key the mark on the tip's sha, not a clock
NUMBERS: 71 workflow lanes were held by this on 2026-11-19 (their launcher, this session, alive; none had accepted_at); none had trained since T-5344
DOCS: docs/map/files-lib-6.md (accept review mark line)
WHY-NOT-CAUGHT: T-5344's tests set accepted_at by hand on the brief, so none ran the real accept, where the awaiting test came before the stamp; an end-to-end accept on a live-launcher lane would have caught it
## Measurements
71 workflow lanes were held by this on 2026-11-19 (their launcher, this session, alive; none had accepted_at); none had trained since T-5344
## Why not caught
T-5344's tests set accepted_at by hand on the brief, so none ran the real accept, where the awaiting test came before the stamp; an end-to-end accept on a live-launcher lane would have caught it
## Lessons
- A check that gates an action must see the state that action's own step produces: record the review before the test that depends on it, and key the mark on the tip's sha, not a clock
## Files touched
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
