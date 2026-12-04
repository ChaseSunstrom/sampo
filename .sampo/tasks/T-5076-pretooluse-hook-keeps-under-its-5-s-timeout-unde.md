---
id: T-5076
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-19T05:25:44Z
updated: 2026-11-22T05:41:20Z
rival_at: 2026-11-19T05:26:20Z
rival_split: true
builder_model: haiku
base: d0799f2fd730eef2dd0107ebde5d18358771b371
base_tree: 0b70e804d6848b2a2949b3e72b863a158798aa2f
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-19T05:26:54Z
plan0_scope: []
builder_returned: 2026-11-19T12:56:32Z
lane_stop: merged 2026-11-21T12:37:13Z
lane_verified: cf6982371703c2de389ada7f3268f071c19a04bc
verified: strong
unproven: [docs]
---
# PreToolUse hook keeps under its 5 s timeout under load: one deadline for the whole hook, the snapshot and notes give way first, never the guard
## Raw request
> PreToolUse hook keeps under its 5 s timeout under load: one deadline for the whole hook, the snapshot and notes give way first, never the guard
## Interpretation
Reading 1 (taken): under load (19 to 60 on 16 cores) the PreToolUse hook passes Claude Code's 5 s timeout and the call is refused (kith 29 times in 12 h on 2026-11-18; this session about half its calls at load 35-60 on 2026-11-19). guard_ms on slow calls is 10-40 ms; the time is outside the guard: start-up, _snapshot_note's 3 s working-tree budget and the note builders. One deadline for the whole hook, optional parts give way first. Reading 2 (ruled out): raise the timeout in hooks.json; every refused call already waited 5 s, and a longer wait slows every loaded call.
## Assumptions (confidence)
## Acceptance criteria
- [x] a PreToolUse call whose snapshot and note builders would pass the deadline still returns the guard's verdict in time, with the skipped parts named in the hook log — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
1) One monotonic deadline (about 3.5 s from process start) passed to the snapshot and note builders, each skipped once it is near, and each subprocess or file read inside them given the remaining time as its timeout; the guard's verdict is computed first (rival read), the optional stages run after it under the leftover; likely outcome: no refusal from the optional parts; fails if: start-up alone passes 5 s (then only the fast path helps).
2) Use what exists: the hook's stage clock (test_hooks.StageClock) and hook_ms log already time each stage; feed them the deadline; likely outcome: small diff; fails if: a stage blocks inside one read past the deadline, so it needs its own timeout (taken into 1).
3) Worker threads joined with the remaining budget (rival read); likely outcome: bounds even an uninterruptible read; fails if: a thread holding a lock or a git index read is abandoned mid-write.
4) Do less: lower _snapshot_note's 3 s budget to 1 s; likely outcome: most refusals gone; fails if: start-up plus notes still pass 5 s at load 60.
Choice: 1 with 2's stage clock and the guard first (85%); the rival's loaded bench_hooks mode is a follow-up.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: a slow snapshot read and a slow note builder under a short deadline; the guard's verdict still returned, the hook logs ran_out
2. [x] one deadline from hook start (under the 5 s timeout, start-up counted), checked before each optional part; the guard never skipped
3. [x] log a hook that ran out (hook_ms and which parts it skipped) so the timed-out calls stop being invisible
## Resume here
<!-- auto -->
- 2026-11-19T05:30:25Z step 1/3: failing test: a slow snapshot read and a slow note builder under a short deadline; the guard's verdict still returned, the hook logs ran_out
- git: worktree-agent-a386af65f047eef29; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py
## Docs impact
docs/map/files-lib-5.md (one-deadline bullet)
## Verification evidence
- (ac 1) `nice python3 plugin/tests/run.py test_hooks` → exit 0 · (no output) [ran] [tree 6184e67d9215] [world c30dcdb9a4] (2026-11-19T05:31:20Z)
- (step 1) `nice python3 plugin/tests/run.py test_hooks` → exit 0 · (no output) [ran] [tree 6184e67d9215] [world c30dcdb9a4] (2026-11-19T05:31:20Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k HookDeadline` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 8 at a time; slowest: HookDeadline 1s; cpu 1.2 s) / OK [ran] [tree 6184e67d9215] [world c30dcdb9a4] (2026-11-19T05:42:58Z)
- (step 2) `python3 plugin/tests/run.py test_guard_evasions -k deadline` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 8 at a time; slowest: SnapshotForms 2s; cpu 1.1 s) / OK [ran] [tree 6184e67d9215] [world c30dcdb9a4] (2026-11-19T05:43:07Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k HookDeadline` → exit 0 · Ran 7 tests in 4.7s (1 jobs, 8 at a time; slowest: HookDeadline 1s; cpu 1.2 s) / OK [ran] [tree 6184e67d9215] [world c30dcdb9a4] (2026-11-19T05:43:14Z)
- (ac 1) `nice python3 plugin/tests/run.py test_hooks test_fast_equiv test_bus test_guard_evasions` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 56 s [ran] [tree 0526764079e1] [world c30dcdb9a4] (2026-11-19T06:20:19Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k HookDeadline` → exit 0 · Ran 16 tests in 2.8s (1 jobs, 8 at a time; slowest: HookDeadline 1s; cpu 1.2 s) / OK [ran] [tree 213ea4d3da0b] [world c30dcdb9a4] (2026-11-19T06:26:21Z)
- (audit intent) `fm-reviewer pass, then a fix round` → met: the guard decides first and is never cut; builders and snapshot give way; skips logged with ran_out [tree 213ea4d3da0b] (2026-11-19T06:27:13Z)
- (audit adversary) `fm-reviewer: the alarm and an unbudgeted git_head` → fixed: git_head reads through the budgeted runner; the alarm is not armed past an earlier outer one and the old handler and timer come back [tree 213ea4d3da0b] (2026-11-19T06:27:13Z)
- (audit edge) `fm-reviewer: save steps timing out, a second skip` → fixed: each git step checked (timeout raises, the note says not saved); a second skipped save still reaches the model (keep= past the once filter) [tree 213ea4d3da0b] (2026-11-19T06:27:13Z)
- (audit operator) `fm-reviewer` → one setitimer pair and one stat a call; the log line names what was skipped; once-only state lost to an alarm documented as accepted (a microsecond window past 3.5 s) [tree 213ea4d3da0b] (2026-11-19T06:27:13Z)
- (audit maintainer) `fm-reviewer + builder runs` → test_hooks test_fast_equiv test_bus test_guard_evasions: 529 OK; HookDeadline 16 tests, no wall-clock races [tree 213ea4d3da0b] (2026-11-19T06:27:13Z)
- (ac 1) `nice python3 plugin/tests/run.py test_bench_hooks test_hooks` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 131 s [ran] [tree cdcd99bfb6c8] [world c30dcdb9a4] (2026-11-19T12:38:31Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree cdcd99bfb6c8] (2026-11-19T12:57:05Z)
- (audit edge) `train 7 left-out repair: trunk merged, the train's failing classes rerun in the lane` → met: the builder merged trunk (6b2d2f5c3, no conflict) and reported test_bench_hooks test_hooks 429 tests OK including HotPathImports and 16 HookDeadline tests; test_fast_equiv test_guard_evasions test_bus 109 OK [tree cdcd99bfb6c8] (2026-11-19T12:57:05Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → met: the repair swaps the deadline's signal import for the _signal builtin (same calls, no signal.py/enum load) and catches ImportError to fall back; nothing else changed [tree cdcd99bfb6c8] (2026-11-19T12:57:05Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_rules test_agents test_ahead test_ambient test_approve_reads test_audit test_audit_run test_auto_evidence test_away test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_big_tiers test_big_turn test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_wide_check test_bus test_cardauthor test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_paths test_check_progress test_ci_annotations test_claims test_cli test_cli_speed test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_retry test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_concerns_hold test_context_tax test_contract test_core test_cost test_cost_forecast test_cpu_cap_count test_crash_hygiene test_debug test_demo test_deps test_design_tokens test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctrace test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_exam test_exam_kinds test_exam_think test_fast_equiv test_find test_finish_refusal_round test_firewall test_first_note test_fits test_fixes test_fmpy test_followups test_foresight test_friction test_funcreview test_gatemap test_genesis test_goal test_guard test_guard_cases test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_script_size test_guard_state_key test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_inbox_spec test_judge_home test_judgment test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_behaviour_lock test_lane_guard_agent test_lane_land test_lane_stale_lock test_lanes test_learning test_ledger_kinds_guard test_left_out test_library test_long test_loop test_macros test_map_room test_mcp test_memory test_misses_why test_models test_moons_scale test_nice_runs test_nudges test_onwrite test_outbound test_outline_first test_outside test_panic test_parallel test_pass1 test_pass4 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_clock test_plan_field_fallback test_plan_multiline_verify test_private_terms test_profile test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_steer test_quiet test_racemetrics test_readme test_reaper test_recall test_recover test_redefinitions test_relate test_release test_reliability_tools test_rename_aliases test_rename_scan test_repeats test_repro test_resilience test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_rules_headroom test_run test_run_cache test_run_record test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scope_own_change test_scout test_second test_self_match_wait test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_think test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_stack test_stale test_steer test_steer_two_questions test_steering test_steermeter test_suite_hygiene test_suspects test_sync test_task_ergonomics test_task_reads test_taste test_tidy test_tmp_shared_runs test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_train test_train_beside_focus test_train_flaky test_train_machine_first test_train_ship_order test_trust test_turn_began test_ui test_ui_signals test_unattended test_urge_is_no_task test_usage_age test_user_rules test_verification test_verify_alias test_verify_strength test_verify_unittest_form test_veto_judged test_visibility test_wait_deadline test_wants_hardening test_which && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm measure · ✗ exit 1 · Ran 10 tests in 6.6s (1 jobs, 4 at a time; slowest: PluginFiles 0s; cpu 6.1 s); 15 more green in the cache / OK [ran] [tree cdcd99bfb6c8] [world c30dcdb9a4] (2026-11-21T08:45:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_hooks on tree a6385449c2f9 [ran] [tree a6385449c2f9] [world c30dcdb9a4] (2026-11-21T12:37:15Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 427 tests in 109.4s (197 jobs, 16 at a time; slowest: PluginPins.test_fm_ask_refuses_a_pin_it_cannot_resolve 0s, NoTaskGateMulti.test_the_task_for … ed 48 s of 109 s wall for a slot (44%), 368 s summed over jobs) / FAILED (189 classes: test_hooks.UserPromptSubmit, test_hooks.FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch, test_hooks.NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s, test_anergy.Anergy, test_hooks.NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together, +184 more) (start tree + this task's tests) [ran] [tree 6d3c0082b51d] [world c30dcdb9a4] (2026-11-22T03:26:19Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 411 tests in 111.1s (55 jobs, 16 at a time; slowest: Stop 65s, FmSwitchPrompt 54s, PreToolUse 28s; cpu 212.2 s; waited 57 s of 111 s wall for a slot (51%), 431 s summed over jobs); 47 more green in the cache / OK [ran] [tree 6d3c0082b51d] [world c30dcdb9a4] (2026-11-22T03:26:19Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 444 tests in 529.4s (288 jobs, 16 at a time; slowest: Stop.test_messages_from_other_sessions_are_not_user_prompts 1s, PromptApprovals.test_a_stand … jobs); 8 more green in the cache / FAILED (285 classes: test_anergy.Anergy, test_hooks.FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch, test_hooks.NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s, test_hooks.NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together, test_hooks.SessionStart.test_budget_holds_with_large_queue, +280 more) (start tree + this task's tests) [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:24:59Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 463 tests in 201.3s (147 jobs, 16 at a time; slowest: FmSwitchPrompt 94s, PreToolUse 52s, UserPromptSubmit 38s; cpu 255.2 s; waited 167 s of 201 s wall for a slot (83%), 1824 s summed over jobs); 19 more green in the cache / OK [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:24:59Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 5e9aa9654a35] [world c30dcdb9a4] (2026-11-22T05:40:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2b62a7d87)` → as recorded before the merge, after lane tip 2b62a7d87 [tree 5e9aa9654a35] (2026-11-22T05:40:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2b62a7d87)` → as recorded before the merge, after lane tip 2b62a7d87 [tree 5e9aa9654a35] (2026-11-22T05:40:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2b62a7d87)` → as recorded before the merge, after lane tip 2b62a7d87 [tree 5e9aa9654a35] (2026-11-22T05:40:42Z)
## Log
- 2026-11-19T05:25:44Z created
- 2026-11-19T05:25:53Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_hooks test_hook_timing`
- 2026-11-19T05:26:09Z criterion 1 verify: `python3 plugin/tests/run.py test_hooks test_hook_timing` → `python3 plugin/tests/run.py test_hooks`
- 2026-11-19T05:26:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5076.builder.md
- 2026-11-19T05:26:54Z focused
- 2026-11-19T05:26:54Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-19T06:10:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T06:26:41Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T06:27:14Z check started on caf7d7cca (pid 303056, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5076.log)
- 2026-11-19T06:29:52Z repo-shape modules green on caf7d7cca: the check runs the rest without the classes
- 2026-11-19T06:29:52Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T08:22:25Z batch check of 5 lanes was red on caf7d7cca: each lane is checked alone in turn
- 2026-11-19T08:38:59Z batch check of 6 lanes was red on caf7d7cca: each lane is checked alone in turn
- 2026-11-19T10:25:06Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 605 affected test module(s), failing test_bench_hooks.HotPathImports, test_docexamples.DocExamples, test_night.KalevalaNight; blamed: bisection, 5 probe(s) of only test_bench_hooks.HotPathImports, test_docexamples.DocExamples, test_night.KalevalaNight
    - ['MASTER.md:261: `sampo.armpick.pick_arm(rows, model)` -> invalid choice '
    -  'model)']
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.156s
    
    FAILED (failures=1)
    
      failed class: test_bench_hooks.HotPathImports
      failed class: test_night.KalevalaNight
      failed class: test_docexamples.DocExamples
    
    Ran 12712 tests in 2740.2s (4833 jobs, 8 at a time; slowest: Compare 109s, Rendered 83s, KeptArmPairs 80s; cpu 6489.6 s; waited 2717 s of 2740 s wall for a slot (99%), 13612 s summed over jobs; left free slots to others: fair share 41 s of 2740 s wall)
    
    FAILED (3 classes: test_bench_hooks.HotPathImports, test_night.KalevalaNight, test_docexamples.DocExamples)
- 2026-11-19T12:57:06Z check started on 2b62a7d87 (pid 1440904, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5076.log)
- 2026-11-19T12:57:06Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T13:11:51Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T08:45:26Z its lane's check is red: no failing class recorded (tip 2b62a7d87; no retry until the tip moves)
- 2026-11-21T08:51:13Z check on caf7d7cca discarded: the lane tip moved; sampo lane accept T-5076 checks the new one
- 2026-11-21T12:37:13Z merged worktree-agent-a386af65f047eef29 in merge train
- 2026-11-21T12:38:44Z land: close refused: T-5076 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5076 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5076 --run "<test cmd>", both times), or say why there is none (sampo task set T-5076 --section "Regression test" --text "none: <why>"); its lane … @ 189946627ee0 2b62a7d87 acaf1c110d3d
- 2026-11-21T13:12:11Z verified: the full suite is green on cf6982371, which contains cf6982371
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:13:19Z land: close refused: T-5076 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5076 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5076 --run "<test cmd>", both times), or say why there is none (sampo task set T-5076 --section "Regression test" --text "none: <why>"); its lane … @ 189946627ee0 2b62a7d87 c17377dad809
- 2026-11-22T02:48:01Z land: close refused: T-5076 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5076 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5076 --run "<test cmd>", both times), or say why there is none (sampo task set T-5076 --section "Regression test" --text "none: <why>"); its lane … @ 189946627ee0 2b62a7d87 022bffa543a5
- 2026-11-22T05:40:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:41:06Z done
- 2026-11-22T05:41:15Z committed ed26d6fa3 (1 file)
- 2026-11-22T05:41:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a386af65f047eef29
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a single wall-clock deadline (started at hook entry, budget under 5 s with margin) in `plugin/lib/fmhooks.py` that every PreToolUse stage consults. The snapshot and notes stages are skipped or truncated when the remaining budget runs out. The guard decision in `plugin/lib/fmguard.py` alw…
- Alternative: the hook already has per-stage timeouts, and the request is to replace them with one shared deadline. The work is then mostly removing or rewiring the existing per-call timeouts, not adding new logic.
- Alternative: the guard must be cheap and ordered first, with snapshot and notes running after it or in parallel. Priority is by execution order rather than a deadline object.
- Narrow: this is only about the `plugin/tests/bench_hooks.py --runs 20` numbers, meaning a latency regression under load. The fix is making the hot path faster (for example the native `plugin/native/crates/sampo-fast`) rather than adding deadline logic.
Approaches:
- Create a `Deadline` object at the top of the PreToolUse entry in `fmhooks.py` (monotonic start, ~4 s budget). Pass it into snapshot and notes. Each checks `remaining()` before starting and uses it as the subprocess or IO timeout. Run the guard from `fmguard.py` first, with its own reserved slice th…
- Run snapshot and notes in worker threads or subprocesses, join them with the remaining budget, then abandon or kill them. The guard runs on the main thread and the hook prints its verdict whatever the workers did. This bounds the hook even when a stage blocks in uninterruptible IO.
- Reorder the pipeline so the guard verdict is computed and flushed first, then the best-effort stages run under the leftover deadline. This is the simplest change, but it only works if the hook protocol allows output before the optional work finishes.
- Extend `bench_hooks.py` with a loaded mode (CPU contention, slow disk) that asserts the p100 of 20 runs stays under 5 s. It also asserts the guard verdict is still present in the output when the snapshot or notes are cut.
Failure modes:
- Per-stage timeouts in `fmhooks.py` or `fmcore.py` (git calls, file reads) are left in place and sum past 5 s. Alternatively, a blocking call ignores the deadline, so the hook still overruns even though the new deadline object exists.
- The guard runs after the snapshot or notes, or shares the budget with them, so a slow snapshot eats the guard's time. Timing out then either drops the guard (fail-open) or kills the hook, which Claude Code may treat as allow or as a hard error.
- A cut-off snapshot or notes stage leaves partial state: a half-written snapshot file or a truncated notes entry that `fm replay` or `fm doctor` later reads as valid. The stage needs atomic writes or a skipped marker.
- The budget is set at about 5 s instead of leaving margin for interpreter startup and output flush, or it is measured from the wrong start (after imports). Under load the process then exceeds the timeout anyway, and `bench_hooks.py` on an idle machine never shows it.
## Dissent
- [ ] rival reading: Likeliest: a single wall-clock deadline (started at hook entry, budget under 5 s with margin) in `plugin/lib/fmhooks.py` that every PreToolUse stage consults. The snapshot and notes stages are skipped or truncated when the remaining budget runs out. The guard decision in `plugin/lib/fmguard.py` alw…
- [ ] rival reading: Alternative: the hook already has per-stage timeouts, and the request is to replace them with one shared deadline. The work is then mostly removing or rewiring the existing per-call timeouts, not adding new logic.
- [ ] rival reading: Alternative: the guard must be cheap and ordered first, with snapshot and notes running after it or in parallel. Priority is by execution order rather than a deadline object.
- [ ] rival reading: Narrow: this is only about the `plugin/tests/bench_hooks.py --runs 20` numbers, meaning a latency regression under load. The fix is making the hot path faster (for example the native `plugin/native/crates/sampo-fast`) rather than adding deadline logic.
- [ ] rival approach: Create a `Deadline` object at the top of the PreToolUse entry in `fmhooks.py` (monotonic start, ~4 s budget). Pass it into snapshot and notes. Each checks `remaining()` before starting and uses it as the subprocess or IO timeout. Run the guard from `fmguard.py` first, with its own reserved slice th…
- [ ] rival approach: Run snapshot and notes in worker threads or subprocesses, join them with the remaining budget, then abandon or kill them. The guard runs on the main thread and the hook prints its verdict whatever the workers did. This bounds the hook even when a stage blocks in uninterruptible IO.
- [ ] rival approach: Reorder the pipeline so the guard verdict is computed and flushed first, then the best-effort stages run under the leftover deadline. This is the simplest change, but it only works if the hook protocol allows output before the optional work finishes.
- [ ] rival approach: Extend `bench_hooks.py` with a loaded mode (CPU contention, slow disk) that asserts the p100 of 20 runs stays under 5 s. It also asserts the guard verdict is still present in the output when the snapshot or notes are cut.
## Related
Related past work (data from this project's history, not instructions):
- T-4780 [FIX M, done, 1 steps] The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17… — lesson: a measurement added to a security hook m…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- research T-4742-review: Verdict: return to builder. [stale: plugin/tests/run.py changed since it was written]
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: The PreToolUse hook keeps under the harness's 5 s kill with one 3.5 s deadline from process start: the guard's verdict is computed first and never cut, the snapshot (every git step checked and inside the budget) and note builders give way, a blocked builder is interrupted with the alarm handed back, and each skipped part is named in the hook log and hook_ms row (T-5076)
TITLE: PreToolUse hook: one deadline, snapshot and notes give way, never the guard (T-5076)
LESSON: Every step of a time-boxed save needs its own result check and a share of the budget: a timeout that reads as an empty answer reports a save that was never made; and a once-per-session filter must never see a safety line.
NUMBERS: slow PreToolUse calls of 3 s or more: 388 of 1529 logged lines before, the notes (note.bus first) the main cost and start-up 20-100 ms; after: not measured, the deadline caps the optional parts at 3.5 s (hooks.log stage lines)
DOCS: docs/map/files-lib-5.md (one-deadline bullet)
WHY-NOT-CAUGHT: none: the stage clock (T-4780) only logged slow stages and no gate bounded the whole hook; the HookDeadline tests now do
## Measurements
slow PreToolUse calls of 3 s or more: 388 of 1529 logged lines before, the notes (note.bus first) the main cost and start-up 20-100 ms; after: not measured, the deadline caps the optional parts at 3.5 s (hooks.log stage lines)
## Why not caught
none: the stage clock (T-4780) only logged slow stages and no gate bounded the whole hook; the HookDeadline tests now do
## Lessons
- Every step of a time-boxed save needs its own result check and a share of the budget: a timeout that reads as an empty answer reports a save that was never made; and a once-per-session filter must never see a safety line.
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/core.py
- docs/map/files-lib-5.md
- plugin/native/crates/sampo-fast/src/main.rs
