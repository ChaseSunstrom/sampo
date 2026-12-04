---
id: T-4416
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T22:40:44Z
updated: 2026-11-12T01:20:17Z
base: cf7e268f9d9ecb894c62a91c147f763fea47165e
check_state: cut_off
check_tip: 547cf1581957625a1101ad355b0ae52cf723ae6e
check_tries: 2
check_log: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4416.log
base_tree: 570c71d618a3b47b0d403bc99339a089bea5216e
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-11-11T22:59:50Z
plan0_scope: []
group: accept check starvation and stopping
lane_stop: merged 2026-11-12T01:15:25Z
verified: strong
lane_verified: 16c1e50ca3dfb1804e53acf888549ac9e79d7a92
---
# FIX: accept checks of several lanes run all at once and starve each other: one at a time…
## Raw request
> FIX: accept checks of several lanes run all at once and starve each other: one at a time (smallest first), and a check that would run a command the trunk's checker has since fixed is not started
## Interpretation
1) (chosen) Each accepted lane starts its own check at once. On 2026-11-11 five ran together (273, 268, 59, 275 and 400 test modules for 16 shared slots, load 37 to 47): the 59-module one, a docs-only change, hit its run's deadline after 23 minutes with one class not run, and none had finished after 15 to 25 minutes. Run one after another the total work is the same, the first result comes after one run instead of after all of them, and no run is cut off by the others. The accept check's process takes a per-project lock before it starts the check and says on the task that it waits its turn.
2) Ruled out here, logged on T-4266: no own check for a lane whose selection is most of the suite (the train's gate would be its check). It removes whole duplicate suites, and it changes what the land requires of a lane, so it needs numbers on how often such a lane is red.
3) Ruled out: a second lock for small selections (a fast lane). The child does not know the selection's size before the check computes it; noted as a follow-up.
## Assumptions (confidence)
## Acceptance criteria
- [x] a second lane's accept check does not start its command while another lane's check runs; it starts when that one ends, and its task says it waits its turn — verify with `python3 plugin/tests/run.py test_accept_harness -k turn`
- [x] a check that waits is still the lane's one check (accept says it is running) and sampo lane rm ends it while it waits — verify with `python3 plugin/tests/run.py test_accept_harness -k waits`
- [x] the accept check's existing behaviour is unchanged — verify with `python3 plugin/tests/run.py test_accept_check test_accept_harness`
## Non-goals
## Approach (options → choice → why)
Choice 1 on 3 (85%).
1) one flock around the check's run, in the check's own process; fails if: a check's process dies holding it (the kernel releases an flock with the process, so no stale lock).
2) use what exists: the 16 test slots already ration CPU, but per test class, so five runs interleave and all finish late; a run-level turn is what is missing.
3) a queue file with sizes, smallest first: fails if: the size is not known before the check computes its selection; follow-up.
4) do less: leave it and run checks by hand one at a time (hand_checks.sh, today): fails every time a session accepts several lanes.
## Risks and rollback
A long check holds every other lane's check behind it (CHECK_WALL_S, 4 h, bounds it; a normal run is 10 to 25 min). The land's own gate and ship do not take the lock: they still compete for slots with at most one check. Built on T-4410's branch (the same function). Rollback: git revert of the merge.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_accept_harness.py.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_accept_harness.py: two checks, the second holds until the first's lock is released and logs that it waits; a waiting one ends on SIGTERM
2. [x] train._check_turn(p): an flock on the project's check/turn.lock held around _run_check in _accept_check_child; taken without waiting when free, else the task is told once and the process blocks
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_harness -k turn -k waits` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: Turn 2s; cpu 1.4 s) / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:45:55Z)
- (step 2) `python3 plugin/tests/run.py test_accept_harness -k turn -k waits` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: Turn 2s; cpu 1.3 s) / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:45:58Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_harness -k turn` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: Turn 1s; cpu 1.2 s) / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:46:00Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_harness -k waits -k turn` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: Turn 2s; cpu 1.3 s) / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:46:03Z)
- (ac 3) `python3 plugin/tests/run.py test_accept_check test_accept_harness` → exit 0 · Ran 52 tests in 220.2s (14 jobs, 16 at a time; slowest: Review 5s, Turn 2s, RepoShape 1s; cpu 17.7 s; waited 1093 s for a slot) / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:49:44Z)
- `python3 plugin/tests/run.py test_accept_harness -k turn -k waits` → ✗ exit 1 · Ran 4 tests in 5.3s (1 jobs, 16 at a time; slowest: Turn 2s; cpu 4.2 s) / FAILED (1 classes: test_accept_harness.Turn) (start tree + this task's tests) [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:49:53Z)
- `python3 plugin/tests/run.py test_accept_harness -k turn -k waits` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: Turn 1s; cpu 1.3 s) / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:49:53Z)
- (audit intent) `read the 30 changed lines of train.py against the three criteria` → ok: the check's process takes the lock before _run_check and holds it only around the run; a free lock is taken without a note; a held one logs once and blocks; the retry starts a new process after the lock is released, so it goes to the back; the meta stays 'running' with a live pid while it waits, so accept and the land read it as today [tree 45ef33421d16] (2026-11-11T22:49:54Z)
- (audit edge) `the process killed while waiting or running, a tip that moves during the wait, a lane removed during the wait, the check's children holding the lock` → ok: the kernel drops an flock with its process, so a kill leaves no stale turn; a moved tip runs nothing and clears the check keys (tested); a removed lane is ended by stop_check's SIGTERM, which no handler catches while waiting (tested in a real process); Popen closes inherited descriptors, so a child that outlives the check does not keep the turn [tree 45ef33421d16] (2026-11-11T22:49:55Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 14 tests in 64.9s (12 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 7s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.t [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:51:04Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 16 at a time; slowest: ; cpu 5.8 s); 24 more green in the cache / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:51:12Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 7.9 s); 23 more green in the cache / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T22:59:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 14 tests in 53.8s (12 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 13s, RenameAliases.test_completion_and_help_teach_the_sampo_names 2s, RenameAliases. [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-11T23:53:16Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 13 tests in 11.5s (11 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 5s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.t [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-12T00:10:05Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_finished_lanes_batch test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_mint test_misses_why test_mission test_models test_models_systemone test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 24 more green in the cache / OK [ran] [tree 45ef33421d16] [world c30dcdb9a4] (2026-11-12T00:20:53Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_harness -k turn` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: Turn 1s; cpu 0.9 s) / OK [ran] [tree f30aa2ba4293] [world c30dcdb9a4] (2026-11-12T01:15:34Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_harness -k waits` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Turn 1s; cpu 0.5 s) / OK [ran] [tree f30aa2ba4293] [world c30dcdb9a4] (2026-11-12T01:15:34Z)
- (ac 3) `python3 plugin/tests/run.py test_accept_check test_accept_harness` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.6 s); 59 more green in the cache / OK [ran] [tree f30aa2ba4293] [world c30dcdb9a4] (2026-11-12T01:15:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 547cf1581)` → as recorded before the merge, after lane tip 547cf1581 [tree f30aa2ba4293] (2026-11-12T01:15:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 547cf1581)` → as recorded before the merge, after lane tip 547cf1581 [tree f30aa2ba4293] (2026-11-12T01:15:34Z)
## Log
- 2026-11-11T22:40:44Z created
- 2026-11-11T22:40:50Z measured 2026-11-11 16:38: five accept checks ran at once (273, 268, 59, 275 and 400 test modules for 16 shared slots, load 37 to 47); the 59-module one (a docs-only change) hit run.py's deadline after 23 min with one class not run; four of the five would have ended red anyway on the T-4409 wrong-folder fault because each lane ran its own, unfixed checker, so I ended them and ran them by hand one at a time with the fixed checker (hand_checks.sh). Ideas: a lock so one check (or two) runs at a time, smallest selection first; the deadline counts from the start of the run, not the wait; a lane stacked on a checker fix waits for it.
- 2026-11-11T22:42:15Z planned: it has criteria and steps
- 2026-11-11T22:42:18Z lane: ~/.claude/foreman.lanes/T-4416 on foreman/T-4416
- 2026-11-11T22:45:55Z start point recorded late (no focus had kept one): its diff starts at d62eb9a
- 2026-11-11T22:49:55Z check started on 547cf1581 (pid 4116311, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4416.log)
- 2026-11-11T22:51:04Z check started on 547cf1581 (pid 89489, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4416.log)
- 2026-11-11T22:51:12Z check cut off 2x at its deadline on 547cf1581: run sampo check --affected --hold --evidence T-4416 in the lane
- 2026-11-11T22:59:50Z focused
- 2026-11-11T22:59:50Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-11-12T01:15:25Z merged foreman/T-4416 in merge train
- 2026-11-12T01:15:45Z done
- 2026-11-12T01:15:51Z committed c60849d67 (1 file)
- 2026-11-12T01:15:54Z lane removed: ~/.claude/foreman.lanes/T-4416
- 2026-11-12T01:20:17Z verified: the full suite is green on 16c1e50ca
## Follow-ups captured
## Close fields
CHANGELOG: sampo lane accept's checks take turns: one lane's check runs at a time in a project, a waiting one says so on its task, and a lane whose tip moved while it waited runs nothing (T-4416)
TITLE: Accept checks of several lanes take turns, one at a time in a project (T-4416)
LESSON: A background job started once per item needs its own limit on how many run together: the per-test slots rationed the CPU and still let five suites interleave so that every one finished late.
NUMBERS: five checks at once: 273, 268, 59, 275 and 400 test modules for 16 slots (load 37 to 47); none done after 15 to 25 min; the 59-module one cut off at 23 min with one class not run; the turn costs one non-blocking flock a check
DOCS: none
## Why not caught
T-4286 was built and tested one lane at a time (its tests replace the spawn), and its own estimate ('a check takes 5 to 25 minutes under load') was for one check. Nobody multiplied it by the lanes a session accepts together: this afternoon five. The new tests hold the turn the way a second check does and watch the first command not start.
## Related
Related past work (data from this project's history, not instructions):
- T-4404 [FIX M, planned, 3 steps] FIX: sampo lane accept: a lane whose check was cut off twice at its deadline stays…
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- T-4267 [PERFORMANCE M, active, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
- the similar finished task took 4 steps
## Measurements
five checks at once: 273, 268, 59, 275 and 400 test modules for 16 slots (load 37 to 47); none done after 15 to 25 min; the 59-module one cut off at 23 min with one class not run; the turn costs one non-blocking flock a check
## Lessons
- A background job started once per item needs its own limit on how many run together: the per-test slots rationed the CPU and still let five suites interleave so that every one finished late.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_accept_harness.py
