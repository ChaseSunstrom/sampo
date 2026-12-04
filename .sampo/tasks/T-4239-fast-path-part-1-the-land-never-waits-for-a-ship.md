---
id: T-4239
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T10:28:31Z
updated: 2026-11-22T04:09:49Z
rival_at: 2026-11-11T10:29:11Z
rival_split: true
builder_model: haiku
base: 8525de6378f59d29a3c4ef19707b92f6b60d1981
base_tree: 7dc7bd636ca2295ba30159ff64f0cfc4dc430312
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-11T10:30:56Z
plan0_scope: []
lane_stop_tip: e5bbe5d18074dce7c12e3160205e0eea01e17277
recoveries: [red_after_merge@2026-11-11T15:14:04Z]
builder_returned: 2026-11-11T15:24:43Z
lane_stop: merged 2026-11-12T04:46:08Z
lane_verified: 4695b9f89539f7895dc49d96ed277d4438b7cd8d
accepted_at: 1794417703.1
verified: strong
unproven: [perf-typed]
review_tree: c536fea483cc
---
# Fast path part 1: the land never waits for a ship; every land line carries its time
## Raw request
> Fast path part 1: the land never waits for a ship; every land line carries its time
## Interpretation
Reading 1 (taken): sampo lane land runs its trains back to back; pushing happens behind them: after a train lands, one ship of the newest landed head is started (or, if one is running, marked to run again when it ends) on its own tree, and the land goes straight on to the next train. Reading 2 (ruled out): ship only at the end of the land: T-3849 added the between-train ship because the user asked why GitHub had not been pushed for hours; a long land must still push as it goes. Part of programme T-4232.
Measured (ledger, 2026-11-11 07:07 to 10:04 UTC): 11 lanes, 6 trains, 177 minutes; six ship_test runs of `python3 plugin/tests/run.py -j 6` took 946, 926, 994, 940, 1,131 and 780 s (95 minutes), each blocking the next train; the last lane went live 160 minutes after its accept. With the ships behind the trains the same lanes merge in about 80 minutes, and with coalescing two or three full runs replace six.
A complete version has:
- train.py's _ship(keep=True) between trains no longer blocks: it starts the ship as a detached child (the same `sampo ship --task <grant>` verb, niced as today) and returns; a ship already running is not doubled: a marker says 'ship again when done', and the running ship's wrapper starts one more for the newest head when it ends (coalescing: N trains during one ship cost one more ship, not N).
- The ship tests exactly what it will push: a detached worktree at the head it read when it started (never the live checkout, which the next train is changing); if release.ship already tests a snapshot, say so in the log and pin it with a test; it pushes that sha only (not a newer head it did not test).
- The publish grant's bookkeeping holds: 'keep' gives the grant back for the next ship as today; the land's last ship is awaited (bounded) so the land's final summary still says what was shipped, or says 'ship still running: <log path>' and the next land or sampo status reports its end. A ship's refusal or red run is a line and a ledger event, never a stopped land, and a red ship's failing tests are named from its own record.
- No two ships at once; a land that starts while a ship from the previous land runs joins the same marker; a crash leaves no stale marker (pid and start time in it; a dead pid is cleared).
- Every line the land prints to land.log starts with the local time (HH:MM:SS), and the final summary gives per train: lanes, minutes in the gate, minutes waiting; ledger events land_train (lanes, seconds) and ship_done (sha, seconds, exit), so accept-to-live and accept-to-pushed can be computed; `sampo status` shows the last land's accept-to-live median.
- sampo lane train (by hand) and a land of one train behave as today apart from the times.
- Any project; MASTER.md row; nothing new on a hook path.
## Assumptions (confidence)
## Acceptance criteria
- [x] a train lands while the previous train's ship is still running, and trains during one ship cause one more ship, not one each — verify with `python3 plugin/tests/run.py test_land_ship -k behind`
- [x] a ship pushes exactly the head it tested, and a dead ship's marker never blocks the next — verify with `python3 plugin/tests/run.py test_land_ship -k sha`
- [x] land lines carry their time and the ledger has train and ship durations — verify with `python3 plugin/tests/run.py test_land_ship -k times`
- [x] train and release suites stay green — verify with `python3 plugin/tests/run.py test_train test_release`
## Non-goals
## Approach (options → choice → why)
1) A detached, coalesced ship on its own tree, started by the land between trains; fails if: the ship and a train contend for the same test cache or lock, so the ship takes the locks it takes today and the train does not wait on them (verify by test: a train completes while a fake ship sleeps).
2) Ship only once at the end; fails if: hours without a push again (T-3849's reason).
3) use what exists: train._ship and its grant handling, release.ship (its test step and snapshot), core.nice_argv, the ledger's ship_test event, train._sampo for a fresh process; likely outcome: choice 1.
4) do less: only the timestamps; fails if: nothing gets faster.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_run.py, plugin/tests/test_genesis.py; past FIXes T-2303, T-2304, T-2366, T-2400, T-2401.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_land_ship.py (temp repo, fake ship verb that sleeps): a second train lands while the first ship still runs; three trains during one ship cause exactly one more ship; the ship pushes the sha it tested; a dead marker is cleared; land lines carry times
2. [x] the detached, coalesced ship and its marker; the ship tests a tree at its own sha
3. [x] times on land lines, land_train and ship_done events, the summary's per-train minutes, sampo status line
4. [x] MASTER.md; affected check green
## Resume here
<!-- auto -->
- 2026-11-11T11:43:16Z step 1/4: red tests in plugin/tests/test_land_ship.py (temp repo, fake ship verb that sleeps): a second train lands while the first ship still runs; three trains during one ship cause exactly one more ship; the ship pushes the sha it tested; a dead marker is cleared; land lines carry times
- git: worktree-agent-a1ac82f5366b4d62b; 0 uncommitted
- touched since last checkpoint: MASTER.md, .fm-scratch/note.txt, docs/map/files-lib-4.md, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_land_ship.py
## Docs impact
MASTER.md `lane land` ship row and docs/map/files-lib-4.md ship bullet.
## Verification evidence
- (step 1) `! timeout 100 python3 plugin/tests/run.py test_land_ship -k sha_a_dead` → ✗ exit 1 · FAILED (1 classes: test_land_ship.Sha) / fm: the output reports failing tests but the command exited 0 (a pipe such as | tail hides the exit), so it counts as a failure [ran] [tree 1081f3780d86] [world c30dcdb9a4] (2026-11-11T10:43:42Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_land_ship -k behind` → exit 0 · Ran 2 tests in 7.5s (2 jobs, 16 at a time; slowest: Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 7s, Behind.test_behind_a_refused_ship_is_a_line [ran] [tree 1f5e47c033de] [world c30dcdb9a4] (2026-11-11T11:19:28Z)
- (step 3) `timeout 600 python3 plugin/tests/run.py test_land_ship -k times` → exit 0 · Ran 4 tests in 25.0s (4 jobs, 16 at a time; slowest: Times.test_times_land_lines_carry_their_time_and_the_summary_names_each_trains_minutes 4s, Times.test_times_the_ledger_has_each_trains_and_each_shi [ran] [tree 1f5e47c033de] [world c30dcdb9a4] (2026-11-11T11:19:53Z)
- (step 4) `timeout 600 python3 plugin/tests/run.py test_land_ship -k sha` → exit 0 · Ran 4 tests in 11.5s (4 jobs, 16 at a time; slowest: Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 7s, Sha.test_sha_the_marker_holds_pid_and_start_time_of_the_running_ship 3s, [ran] [tree 1f5e47c033de] [world c30dcdb9a4] (2026-11-11T11:21:11Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_small test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_release.Release.test_dry_run_lists_every_step_and_changes_nothing / run.py: stopped at its deadline [ran] [tree 1f5e47c033de] [world c30dcdb9a4] (2026-11-11T11:31:45Z)
- (step 4) `SAMPO_SLOTS=0 timeout 500 python3 plugin/tests/run.py test_land_ship --timeout 480` → exit 0 · Ran 18 tests in 28.2s (13 jobs, 16 at a time; slowest: Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 23s, Sha.test_sha_the_ship_pushes_the_head_i [ran] [tree 41267e713798] [world c30dcdb9a4] (2026-11-11T12:02:43Z)
- (audit adversary) `one reviewer pass on the push path (untested head, two ships, grant give-back, env pin), then each finding checked in the code and fixed test-first by the builder (commit e5bbe5d18)` → 4 found, 4 fixed: the pin is popped from the env before the ship's suite runs (was: every pinned ship red); the grant returns only after this ship's own push and while a request waits or its land lives; an in-line ship joins a running detached ship; nothing untested can be pushed (the tested tree is the pushed tree, release.py 782-784) [tree 41267e713798] (2026-11-11T12:13:07Z)
- (audit edge) `reviewer read of liveness: stale or reused-pid marker, the again loop, the land's bounded wait, a grandchild holding the output pipe` → 1 found, fixed: the ship's output goes to a file and the cap is enforced with wait(timeout) then killpg (cap test 40 s before, 2 s now); the marker liveness uses pid plus start ticks; the land's wait is bounded at 1800 s [tree 41267e713798] (2026-11-11T12:13:07Z)
- (audit intent) `criteria a to c read against test_land_ship.py (Behind, Sha, Times, Grant, Cap: 18 tests) and the builder's two reports` → trains run back to back with one coalesced ship behind them; every land line, the ledger and sampo status carry times; not measured on a real land yet (NUMBERS says so): the first real land after it merges is the measurement [tree 41267e713798] (2026-11-11T12:13:07Z)
- (audit maintainer) `diff read: train.py ship helpers, release.py pin, helpers.py scrub` → noted, captured separately: _ship_run and release._run_test each hand-roll file-output-plus-deadline; a hand train can wait up to 30 minutes behind a running ship with one line; the affected check hit its deadline twice with no output (T-4253) [tree 41267e713798] (2026-11-11T12:13:08Z)
- (audit edge) `the land's four own settings (ship pin, ship timeout, ship wait, line stamp) reached the tests the gate runs inside it and one test fails any unclassified setting` → classified as operator switches in the runner; test_run test_land_ship test_lane_land test_lane_train test_ship: 373 tests OK on the lane merged with the build branch [tree 8ec7f67b675f] (2026-11-11T13:07:33Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship -k behind 2>&1 | tail -30` → exit 0 · Ran 2 tests in 12.9s (1 jobs, 16 at a time; slowest: Behind 12s; cpu 6.1 s) / OK [ran] [tree 35a7081bdd87] [world c30dcdb9a4] (2026-11-11T15:17:46Z)
- (ac 2) `python3 plugin/tests/run.py test_land_ship -k sha 2>&1 | tail -30` → exit 0 · Ran 5 tests in 18.7s (1 jobs, 16 at a time; slowest: Sha 18s; cpu 7.6 s) / OK [ran] [tree 35a7081bdd87] [world c30dcdb9a4] (2026-11-11T15:18:07Z)
- (ac 3) `python3 plugin/tests/run.py test_land_ship -k times 2>&1 | tail -30` → exit 0 · Ran 4 tests in 17.8s (1 jobs, 16 at a time; slowest: Times 17s; cpu 10.9 s) / OK [ran] [tree 35a7081bdd87] [world c30dcdb9a4] (2026-11-11T15:18:28Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship -k behind` → exit 0 · Ran 4 tests in 13.1s (4 jobs, 16 at a time; slowest: Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 12s, Behind.test_behind_a_refused_ship_is_a_li [ran] [tree 0d457f6ec0b0] [world c30dcdb9a4] (2026-11-11T16:25:13Z)
- (ac 2) `python3 plugin/tests/run.py test_land_ship -k sha` → exit 0 · Ran 7 tests in 18.0s (7 jobs, 16 at a time; slowest: Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 12s, Sha.test_sha_a_dead_ships_marker_never_blocks_the_next 4s, Sha.test_sha_ [ran] [tree 0d457f6ec0b0] [world c30dcdb9a4] (2026-11-11T16:25:31Z)
- (ac 3) `python3 plugin/tests/run.py test_land_ship -k times` → exit 0 · Ran 4 tests in 11.1s (4 jobs, 16 at a time; slowest: Times.test_times_the_ledger_has_each_trains_and_each_ships_duration 6s, Times.test_times_land_lines_carry_their_time_and_the_summary_names_each_tra [ran] [tree 0d457f6ec0b0] [world c30dcdb9a4] (2026-11-11T16:25:58Z)
- (ac 4) `python3 plugin/tests/run.py test_train test_release` → exit 0 · Ran 35 tests in 13.6s (28 jobs, 16 at a time; slowest: BoardVerbs 4s, Release.test_the_canary_runs_detached_and_its_failure_lands_in_the_inbox_and_the_notify_hook 4s, PrTrain 2s; cpu 21.2 s; waited 50 [ran] [tree 0d457f6ec0b0] [world c30dcdb9a4] (2026-11-11T16:26:12Z)
- (audit intent) `one independent reviewer pass on the lane's diff (7 findings), the builder's fixes at 11d3c90b4 read against the first three, and test_land_ship (22), test_train and test_release (50) run again by me at that tip` → met: the land never waits for a ship and each land line carries its time; the three findings on the failure paths are fixed test-first (a failed settle still honours a queued ship, a ship that did not start is said so and not counted as asked, only this land's ship record is reported); four lower ones are T-4300, the builder's leftovers T-4305 [tree 0ade8caccc24] (2026-11-11T16:52:34Z)
- (audit operator) `what the operator reads when a ship fails, never starts, or ends with no record, and what the next land does` → each case has its own line ('Ship not started: ... (the next land ships the head)', 'Ship ended without a result (the next land ships the head)'); a queued ship survives a failed one; today's two trains each ended with a 'Ship ... shipped N commits' line under the old path, so the new path's first real run is the next land [tree 0ade8caccc24] (2026-11-11T16:52:34Z)
- (audit intent) `one independent reviewer pass on the lane's diff (7 findings), the builder's fixes at 11d3c90b4 read against the first three, and test_land_ship (22), test_train and test_release (50) run again by me at that tip; the build branch holds the lane only up to the commit before the fixes` → met at tip 11d3c90b4: the land never waits for a ship and each land line carries its time; the three findings on the failure paths are fixed test-first (a failed settle still honours a queued ship, a ship that did not start is said so and not counted as asked, only this land's ship record is reported); four lower ones are T-4300, the builder's leftovers T-4305 [tree 0d457f6ec0b0] (2026-11-11T17:21:41Z)
- (audit operator) `what the operator reads when a ship fails, never starts, or ends with no record, and what the next land does` → each case has its own line ('Ship not started: ... (the next land ships the head)', 'Ship ended without a result (the next land ships the head)'); a queued ship survives a failed one [tree 0d457f6ec0b0] (2026-11-11T17:21:41Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship -k behind` → exit 0 · Ran 4 tests in 7.9s (4 jobs, 16 at a time; slowest: Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 7s, Behind.test_behind_a_refused_ship_is_a_line [ran] [tree d7df6c6f521f] [world c30dcdb9a4] (2026-11-12T04:47:13Z)
- (ac 2) `python3 plugin/tests/run.py test_land_ship -k sha` → exit 0 · Ran 7 tests in 19.4s (7 jobs, 16 at a time; slowest: Sha.test_sha_the_ship_pushes_the_head_it_read_while_later_trains_land 15s, Sha.test_sha_the_marker_holds_pid_and_start_time_of_the_running_ship 5s, [ran] [tree d7df6c6f521f] [world c30dcdb9a4] (2026-11-12T04:47:13Z)
- (ac 3) `python3 plugin/tests/run.py test_land_ship -k times` → exit 0 · Ran 4 tests in 11.5s (4 jobs, 16 at a time; slowest: Times.test_times_status_shows_the_last_lands_accept_to_live_median 6s, Times.test_times_land_lines_carry_their_time_and_the_summary_names_each_trai [ran] [tree d7df6c6f521f] [world c30dcdb9a4] (2026-11-12T04:47:13Z)
- (ac 4) `python3 plugin/tests/run.py test_train test_release` → exit 0 · Ran 3 tests in 12.8s (3 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 6s, Lifecycle 0s, BoardVerbs.test_release_check_child_env_keeps_only_the_ben [ran] [tree d7df6c6f521f] [world c30dcdb9a4] (2026-11-12T04:47:13Z)
- (step 1) `! timeout 100 python3 plugin/tests/run.py test_land_ship -k sha_a_dead` → ✗ exit 1 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: Sha 3s; cpu 1.8 s) / OK [ran] [tree d7df6c6f521f] [world c30dcdb9a4] (2026-11-12T04:47:13Z)
- (step 1) `! timeout 100 python3 plugin/tests/run.py test_land_ship -k sha_a_dead` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Sha 1s; cpu 1.5 s) / OK [ran] [tree 93ec836b28e5] [world c30dcdb9a4] (2026-11-12T05:42:34Z)
- (step 1) `! timeout 100 python3 plugin/tests/run.py test_land_ship -k sha_a_dead` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Sha 1s; cpu 1.7 s) / OK [ran] [tree 7b8823b097a6] [world c30dcdb9a4] (2026-11-12T06:02:37Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship` → exit 0 · Ran 22 tests in 17.9s (11 jobs, 16 at a time; slowest: Sha 15s, Behind.test_behind_a_train_lands_while_the_previous_ships_push_is_held_and_trains_cost_one_more_ship 8s, Times.test_times_land_lines_car [ran] [tree 2c9863887ace] [world c30dcdb9a4] (2026-11-12T06:59:44Z)
- (audit intent) `the merged change read at close: the ship is detached and coalesced, pushes the sha it tested; test_land_ship green (22 tests)` → a train lands while a ship runs and several trains cost one more ship; land lines carry times [tree 2c9863887ace] (2026-11-12T06:59:58Z)
- (audit edge) `the merged change read at close: the ship is detached and coalesced, pushes the sha it tested; test_land_ship green (22 tests)` → a dead ship's marker does not block the next (Sha class green) [tree 2c9863887ace] (2026-11-12T06:59:58Z)
- (audit intent) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: LOW an in-line ship leaves ship-last.json unseen, so the next land re-reports it [tree 8d6088ac117c] (2026-11-22T04:09:47Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: the head pin and the pid-plus-ticks liveness check hold [tree 8d6088ac117c] (2026-11-22T04:09:48Z)
- (audit edge) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: LOW a joined same-head ship prints 'Ship ended without a result'; _ship_child can lose the pid if the marker vanishes [tree 8d6088ac117c] (2026-11-22T04:09:48Z)
- (audit operator) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: one extra detached, niced ship per burst of trains, output and runtime capped [tree 8d6088ac117c] (2026-11-22T04:09:48Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: LOW _Stamped.flush splits partial lines; no test for a vanished marker [tree 8d6088ac117c] (2026-11-22T04:09:49Z)
- (audit design) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: not a UI diff [tree 8d6088ac117c] (2026-11-22T04:09:49Z)
## Log
- 2026-11-11T10:28:31Z created
- 2026-11-11T10:30:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4239.builder.md
- 2026-11-11T10:30:56Z focused
- 2026-11-11T10:30:56Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-11T11:32:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T12:12:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-11T12:35:20Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 437 affected test module(s), failing test_run.EnvClassified; blamed: its diff touches what test_run tests
      LAND_SHIP_WAIT_S: add 'LAND_SHIP_WAIT_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
      LAND_STAMP: add 'LAND_STAMP' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
      SHIP_AT: add 'SHIP_AT' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
      SHIP_TIMEOUT_S: add 'SHIP_TIMEOUT_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.083s
    
    FAILED (failures=1)
    
      failed class: test_run.EnvClassified
    
    Ran 8339 tests in 397.4s (1974 jobs, 16 at a time; slowest: Rendered 74s, JudgmentKinds 69s, Ship 50s; cpu 3790.0 s; waited 380 s for a slot)
    
    FAILED (1 classes: test_run.EnvClassified)
- 2026-11-11T13:39:18Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 437 affected test module(s), failing test_run.EnvClassified; blamed: its diff touches what test_run tests
      LAND_SHIP_WAIT_S: add 'LAND_SHIP_WAIT_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test)…
- 2026-11-11T15:14:04Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a1ac82f5366b4d62b removed, work kept on worktree-agent-a1ac82f5366b4d62b — recovery 1 of 2: red after merge
- 2026-11-11T15:14:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4239.builder.md
- 2026-11-11T15:15:14Z focused
- 2026-11-11T15:24:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-11T16:38:43Z merged worktree-agent-a278a59b2871c32c9 in merge train
- 2026-11-11T16:40:10Z verified: the full suite is green on 455db70c2, which contains 455db70c2
- 2026-11-12T04:46:08Z merged worktree-agent-a278a59b2871c32c9 in merge train
- 2026-11-12T04:47:13Z land: close refused: T-4239 not finished; failing (recorded):; step 1: ! timeout 100 python3 plugin/tests/run.py test_land_ship -k sha_a_dead → ✗ exit 1 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: Sha 3s; cpu 1.8 s) / OK; its lane is kept @ 07390254c6ac 11d3c90b4 4d1a50b57299
- 2026-11-12T04:47:51Z verified: the full suite is green on 4695b9f89, which contains 4695b9f89
- 2026-11-12T05:42:35Z land: close refused: T-4239 not finished; failing (recorded):; step 1: ! timeout 100 python3 plugin/tests/run.py test_land_ship -k sha_a_dead → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Sha 1s; cpu 1.5 s) / OK; its lane is kept @ f4b97eeb744c 11d3c90b4 eafd9aeb3dcf
- 2026-11-12T06:02:37Z land: close refused: T-4239 not finished; failing (recorded):; step 1: ! timeout 100 python3 plugin/tests/run.py test_land_ship -k sha_a_dead → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Sha 1s; cpu 1.7 s) / OK; its lane is kept @ 29b5908ee283 11d3c90b4 9b1a6ef682e0
- 2026-11-12T07:00:21Z done
- 2026-11-12T07:08:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a278a59b2871c32c9
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: in the foreman/sampo "land" flow (merging a task's work to main), the land step must not block on a still-running "ship" step (likely release/publish/push). Every line the land emits to its log/output (probably in `plugin/lib/fmcli.py` or `plugin/lib/sampo/cli.py`) gets a timestamp or du…
- "Land" and "ship" are two stages of a pipeline in a hook/guard flow (`plugin/lib/fmhooks.py`, `fmguard.py`). Land currently gates on ship's completion/lock/state. The fix is to decouple them so ship runs async/after, and "carries its time" means each land record in a state/ledger file stores a time…
- Performance reading: "fast path" refers to the native `plugin/native/crates/sampo-fast/src/main.rs` binary. Land is handled there without invoking Python or waiting on ship. Timing lines are for `plugin/tests/bench_hooks.py` to measure.
- Less likely: "time" means a timing budget/deadline (a land line carries a TTL), not a wall-clock stamp.
Approaches:
- Locate the land code path (grep "land" and "ship" in `plugin/lib/fmcore.py`, `fmcli.py`). Remove the wait/join/lock on ship, leaving ship as a fire-and-forget or deferred follow-up. Add a single shared formatter for land output lines that prefixes an ISO time and elapsed ms, so every emitter goes t…
- Make ship an explicit queued state: land writes "ship pending" and returns. A later `fm` invocation or hook picks it up. Timestamps are written into the land record in the same write, so replay (`fm replay`) can reconstruct ordering.
- Port the land fast path into `sampo-fast` (Rust) with the Python path as fallback. The time field comes from a monotonic clock plus wall time. Needs parity tests against the Python output.
- Keep the structure but add timeouts: land waits on ship for a bounded time, then proceeds. This is the cheapest option but violates "never waits".
Failure modes:
- Land lines emitted outside the shared formatter (direct `print`, hook stdout in `fmhooks.py`, or the Rust binary) lack times, so "every line" is not met. Existing parsers or tests (`plugin/tests/test_hooks.py`, `fm replay`) that match exact line text will break on the new prefix.
- Decoupling ship from land leaves ordering assumptions broken: something downstream (a ship precondition, a lock or ledger entry in `fmcore.py`) assumed ship finished first, giving a land with an unshipped or inconsistent state, or two concurrent writers racing on the same task file in `.sampo/tasks…
- Timestamps make output non-deterministic, so `roundtrip.py` and replay or golden comparisons fail unless the clock is injectable or normalised. Mixed local and UTC or monotonic and wall-clock times give negative or misordered durations across the Python and Rust paths.
- A hook latency regression: extra clock calls or file writes on the hot path push `bench_hooks.py --runs 20` past its threshold, undermining the "fast" goal.
## Dissent
- [x] rival reading: Likeliest: in the foreman/sampo "land" flow (merging a task's work to main), the land step must not block on a still-running "ship" step (likely release/publish/push). Every line the land emits to its log/output (probably in `plugin/lib/fmcli.py` or `plugin/lib/sampo/cli.py`) gets a timestamp or du… — answered: adopted: this is the plan's reading: the land (train.py) must not block on sampo ship; lines carry a wall-clock time
- [x] rival reading: "Land" and "ship" are two stages of a pipeline in a hook/guard flow (`plugin/lib/fmhooks.py`, `fmguard.py`). Land currently gates on ship's completion/lock/state. The fix is to decouple them so ship runs async/after, and "carries its time" means each land record in a state/ledger file stores a time… — answered: rejected: land and ship are stages of train.py's land loop, not of the hooks or the guard (train._ship, read today)
- [x] rival reading: Performance reading: "fast path" refers to the native `plugin/native/crates/sampo-fast/src/main.rs` binary. Land is handled there without invoking Python or waiting on ship. Timing lines are for `plugin/tests/bench_hooks.py` to measure. — answered: rejected: the cost is six 15-minute test runs in the land loop, not interpreter time; a native port changes nothing here
- [x] rival reading: Less likely: "time" means a timing budget/deadline (a land line carries a TTL), not a wall-clock stamp. — answered: rejected: the user asked where the time goes; a wall-clock stamp and durations answer it, a TTL does not
- [x] rival approach: Locate the land code path (grep "land" and "ship" in `plugin/lib/fmcore.py`, `fmcli.py`). Remove the wait/join/lock on ship, leaving ship as a fire-and-forget or deferred follow-up. Add a single shared formatter for land output lines that prefixes an ISO time and elapsed ms, so every emitter goes t… — answered: adopted: one shared formatter for the land's lines (time prefix); the ship becomes a detached follow-up
- [x] rival approach: Make ship an explicit queued state: land writes "ship pending" and returns. A later `fm` invocation or hook picks it up. Timestamps are written into the land record in the same write, so replay (`fm replay`) can reconstruct ordering. — answered: adopted in part: a marker (pid, start, 'again') is the queued state; the running ship's wrapper picks it up, so no later invocation is needed
- [x] rival approach: Port the land fast path into `sampo-fast` (Rust) with the Python path as fallback. The time field comes from a monotonic clock plus wall time. Needs parity tests against the Python output. — answered: rejected: same as 3
- [x] rival approach: Keep the structure but add timeouts: land waits on ship for a bounded time, then proceeds. This is the cheapest option but violates "never waits". — answered: rejected: a bounded wait still blocks the trains; only the land's last ship is awaited, bounded, for the summary
## Related
Related past work (data from this project's history, not instructions):
- T-4232 [FEATURE L, planned, 6 steps] PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU
- T-4223 [FEATURE M, planned, 4 steps] big tiers part D (T-4219): one turn and one report for a big task: the stop hold, sampo big status, numbers
- research steer-audit-2026-11-10: 134 steers found in 262 user messages (about 40 of the 262 are Sampo's own live-test prompts typed into test sessions, not steers; the r…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: `sampo lane land` no longer waits for a ship: one detached, coalesced ship per land tests and pushes the head it read, and every land.log line, the per-train summary, the ledger (`land_train`, `ship_done`) and `sampo status` carry their times (T-4239).
TITLE: The land never waits for a ship; every land line carries its time (T-4239)
LESSON: core.mirror_env renames SAMPO_X to FOREMAN_X at import, so read the FOREMAN_ name in code and set either name for a child; a test that passes the SAMPO_ name through the harness is the only thing that catches a wrong read.
NUMBERS: none: the land's wait is now bounded and the times are recorded, but no before/after land duration was measured on a real land.
DOCS: MASTER.md `lane land` ship row and docs/map/files-lib-4.md ship bullet.
## Measurements
none: the land's wait is now bounded and the times are recorded, but no before/after land duration was measured on a real land.
## Lessons
- core.mirror_env renames SAMPO_X to FOREMAN_X at import, so read the FOREMAN_ name in code and set either name for a child; a test that passes the SAMPO_ name through the harness is the only thing that catches a wrong read.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_land_ship.py (temp repo, fake ship verb that sleeps): a second train…
## Files touched
- plugin/tests/test_land_ship.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
- MASTER.md
- .fm-scratch/note.txt
- plugin/tests/helpers.py
- plugin/tests/run.py
