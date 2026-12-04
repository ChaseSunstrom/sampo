---
id: T-4297
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T15:33:25Z
updated: 2026-11-22T05:07:04Z
builder_model: haiku
base: b20c0160e321fc9a4d46f9d37cfdf32133487ef6
base_tree: c26f56d1d4161b8941d6f1ec585d369fbe8ad699
predict_minutes: 50
predict_attempts: 1
plan0_at: 2026-11-11T17:19:21Z
plan0_scope: []
builder_returned: 2026-11-11T17:55:58Z
accepted_at: 1794420632.2
lane_stop: merged 2026-11-11T19:06:41Z
lane_verified: a5dc12d267cca379a8bb17e37ce739e65d87ef3f
verified: strong
unproven: [meaning]
---
# FEATURE: sampo code's default thinking arm for a local profile is off, after T-4290 and…
## Raw request
> FEATURE: sampo code's default thinking arm for a local profile is off, after T-4290 and T-4291 land. Three-arm exam on one seed (24 scenarios, 72 fixable items each): off fixed 18 (7 scenarios better than native, 4 worse, 1 equal: not a significant difference), native 14, state layer 6; off answers a turn faster (5 of its 12 goal runs ended on the turn cap with 110 to 630 s of deadline unused, where 5 native runs ended on the deadline), so with the cap extending while a run progresses its speed becomes work. --reason native stays available; the choice is per profile in the model's kept record so a model that does better thinking keeps it; re-measure on the same seed after the change and keep the arm that fixes more.
## Interpretation
Reading 1 (taken): with no --reason, every model call of a sampo code run on a local profile starts with thinking off (the action turns and every slot call, whatever its max_tokens), and one model's kept record can say that model keeps thinking because it measured better. Reading 2 (ruled out): only make --reason off the flag's default: cloud and CLI profiles would lose thinking too, and no model could keep it. Why (the user, 2026-11-11): 'maybe you can try defaulting off thinking in the model'; the three-arm exam on one seed: off fixed 18 of 72, native 14, the state layer 6, and off answers a turn faster.
A complete version has:
- think_start: a run with no --reason on a local profile starts each call off, why 'local default' (journaled as the other whys are); a caller's think or think_budget, a cloud or CLI profile, and every explicit --reason arm are as they are today.
- The kept record (think-kept.json in the state) gains a per-model arm: {model: {'arm': 'native', 'run': RUN, 'native': N, 'off': M, 'ts': T}}; a model whose arm is native runs as today (the small-call and exhausted-size rules still apply to it). The old shape ({model: {size: count}}) is still read.
- Who writes the arm: sampo exam grade. When one run id has graded lines for the same model under the off arm and the native arm (find where the exam records a run's --reason; add it to the graded line if it is not there), the arm that fixed more is written with both counts; a tie or fewer keeps off (it is faster). One line in the grade's text says what was kept and why.
- The learned exhausted-size rule lapses: each size's entry carries the time it was last counted; an entry older than THINK_LAPSE_DAYS (14) is not applied, and a later call at that size that thought and answered removes it.
- A note once per run when the default turned thinking off for a local model ('thinking off by default for MODEL: --reason native turns it on'), so the operator sees why.
- Docs: the thinking sub-bullet of the sampo code entry in docs/map/ops-3.md; --reason's help text in cli.py.
## Assumptions (confidence)
## Acceptance criteria
- [x] with no --reason every call of a local profile's run starts with thinking off, the 8192-token slot and action calls too, with one note; a caller's think or think_budget, a cloud or CLI profile and --reason native are as before — verify with `python3 plugin/tests/run.py test_smith_think -k default_off`
- [x] a model whose kept record says native keeps thinking; the exam's grade writes that record when one run has both arms for the model and native fixed more, with the run and both counts; a tie or fewer keeps off — verify with `python3 plugin/tests/run.py test_smith_think test_exam_think -k kept_arm`
- [x] a learned exhausted size older than 14 days is not applied, a call that thought and answered at that size removes it, and a kept file in the old shape is still read — verify with `python3 plugin/tests/run.py test_smith_think -k lapse`
- [x] the neighbouring suites stay green — verify with `python3 plugin/tests/run.py test_smith_think test_code_retry test_budget test_smith_small test_exam_kinds`
## Non-goals
The state arm and the other --reason arms are not changed. No exam is run by the builder: the same-seed re-measure is run by the session after the merge.
## Approach (options → choice → why)
1) think_start gets one more rule (local profile, no --reason, the model's kept arm is not native: off), the kept record gains an arm and a time per size, and the exam's grade writes the arm when it has both arms of one run; fails if: the exam does not record a run's --reason, so that is added to the graded line first.
2) Make the argparse default of --reason 'off'; fails if: cloud profiles lose thinking, and a model that thinks better has no way to keep it.
3) use what exists: think_start, think_kept, think_record and the 'reason' journal lines of T-4290; louhi.grade's tower line; likely outcome: choice 1 on these.
4) do less: only the default, no kept arm; fails if: a model that does better with thinking is stuck off until someone edits code.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_exam.py, plugin/tests/test_louhi_models.py, plugin/lib/sampo/models.py, plugin/tests/test_code_loop_break.py; past FIXes T-2950, T-2961, T-3016, T-3707, T-3974.
## Execution prompt
## Steps
1. [x] red tests: in plugin/tests/test_smith_think.py (names contain default_off, kept_arm, lapse) and a new plugin/tests/test_exam_think.py (names contain kept_arm) on the fixtures test_exam_kinds.py uses
2. [x] think_start's local default, the kept arm and the lapse in plugin/lib/sampo/smith.py
3. [x] the exam's grade writes the kept arm (plugin/lib/sampo/louhi.py), one line in its text
4. [x] the thinking sub-bullet in docs/map/ops-3.md and --reason's help; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T17:46:45Z step 4/4: the thinking sub-bullet in docs/map/ops-3.md and --reason's help; python3 plugin/bin/sampo doctor shows 0 fail
- git: worktree-agent-a667b3a942fa2aa03; 3 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_exam_think.py, plugin/tests/test_smith_think.py
- touched since last checkpoint: plugin/tests/test_code_retry.py, plugin/tests/test_smith_think.py, plugin/lib/sampo/smith.py, plugin/tests/test_exam_think.py
## Docs impact
docs/map/ops-3.md (thinking bullet), CHANGELOG.md
## Verification evidence
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_tiers test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_ship test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_early_done test_smith_fit test_smith_record test_smith_small test_smith_think test_smoke test_smoke_profiles test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [38.31s] [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:07:10Z)
- (step 1) `python3 plugin/tests/run.py test_smith_think test_exam_think` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 69 more green in the cache / OK [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:07:15Z)
- (step 2) `python3 plugin/tests/run.py test_smith_think -k default_off -k lapse` → exit 0 · Ran 16 tests in 1.3s (2 jobs, 16 at a time; slowest: DefaultOff 0s, Lapse 0s; cpu 0.9 s) / OK [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:07:17Z)
- (step 3) `python3 plugin/tests/run.py test_exam_think -k kept_arm` → exit 0 · Ran 20 tests in 88.4s (20 jobs, 16 at a time; slowest: KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 87s, KeptArm.test_kept_arm_a_smaller_sample_never_replaces [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:08:46Z)
- (step 4) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:08:57Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_think -k default_off` → exit 0 · Ran 7 tests in 0.6s (1 jobs, 16 at a time; slowest: DefaultOff 0s; cpu 0.5 s) / OK [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:08:58Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_think test_exam_think -k kept_arm` → exit 0 · Ran 27 tests in 86.7s (21 jobs, 16 at a time; slowest: KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 86s, KeptArm.test_kept_arm_a_first_record_replaces_nothing [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:10:25Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_think -k lapse` → exit 0 · Ran 9 tests in 0.6s (1 jobs, 16 at a time; slowest: Lapse 0s; cpu 0.5 s) / OK [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:10:26Z)
- (ac 4) `python3 plugin/tests/run.py test_smith_think test_code_retry test_budget test_smith_small test_exam_kinds` → exit 0 · Ran 22 tests in 4.7s (4 jobs, 16 at a time; slowest: Agents 1s, Budget 1s, PlanFormRecord 0s; cpu 6.9 s); 126 more green in the cache / OK [ran] [tree 44478575c567] [world c30dcdb9a4] (2026-11-11T18:10:31Z)
- (audit intent) `one sampo:fm-reviewer pass over the first two commits (research/T-4297-review.md: approve with nits, no HIGH), its seven findings sent back and fixed in 540abc59f; I read think_keep and _think_update at the tip against findings 1 and 4` → met: with no --reason every call of a local profile starts with thinking off; the exam's grade keeps native only when a like-for-like pair (same split, fixable, planner, small, request) shows it fixed more, stores the sample size, never lets a smaller sample replace a larger record of the other arm and says what it kept, replaced or why no pair formed [tree 44478575c567] (2026-11-11T18:10:31Z)
- (audit edge) `the reviewer's edge findings, each fixed with a test: the record is read and written inside one lock and a read failure other than a missing file is never followed by a write; old-shape entries age from the file's modified time so they lapse after 14 days; a model name over 60 characters reads its arm through the one shared key` → holds; open and captured: louhi._smith_findings still calls the model with thinking on (T-4347); an unarmed old line and a --reason state run both read as unarmed in the no-pair message [tree 44478575c567] (2026-11-11T18:10:31Z)
- (audit adversary) `reviewer's adversary lens: looked for any path where a local profile still starts with thinking on by accident, and for a test that writes the real state folder` → clean: every code model call goes through complete_retrying; cloud and CLI profiles, explicit --reason arms and a caller's think or think_budget keep their behaviour; no test writes the real state folder [tree 44478575c567] (2026-11-11T18:10:32Z)
- `python3 plugin/tests/run.py test_smith_think test_exam_think` → ✗ exit 1 · Ran 69 tests in 228.3s (27 jobs, 16 at a time; slowest: KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 87s, KeptArm.test_kept_arm_a_first_record_replaces_nothin (start tree + this task's tests) [ran] [tree 2c9863887ace] [world c30dcdb9a4] (2026-11-12T06:29:20Z)
- `python3 plugin/tests/run.py test_smith_think test_exam_think` → exit 0 · Ran 49 tests in 33.5s (7 jobs, 16 at a time; slowest: Record 0s, DefaultOff 0s, KeptArm 0s; cpu 4.7 s; waited 121 s for a slot); 20 more green in the cache / OK [ran] [tree 2c9863887ace] [world c30dcdb9a4] (2026-11-12T06:29:20Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_think -k default_off` → exit 0 · Ran 7 tests in 0.9s (1 jobs, 16 at a time; slowest: DefaultOff 0s; cpu 0.7 s) / OK [ran] [tree 2c9863887ace] [world c30dcdb9a4] (2026-11-12T06:31:28Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_think test_exam_think -k kept_arm` → exit 0 · Ran 27 tests in 104.6s (21 jobs, 16 at a time; slowest: KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 87s, KeptArm.test_kept_arm_a_regrade_of_the_same_arm_uses [ran] [tree 2c9863887ace] [world c30dcdb9a4] (2026-11-12T06:31:28Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_think -k lapse` → exit 0 · Ran 9 tests in 1.0s (1 jobs, 16 at a time; slowest: Lapse 0s; cpu 0.7 s) / OK [ran] [tree 2c9863887ace] [world c30dcdb9a4] (2026-11-12T06:31:28Z)
- (ac 4) `python3 plugin/tests/run.py test_smith_think test_code_retry test_budget test_smith_small test_exam_kinds` → exit 0 · Ran 44 tests in 12.5s (6 jobs, 16 at a time; slowest: SessionStart 4s, Agents 2s, Budget 2s; cpu 13.8 s; waited 18 s for a slot); 127 more green in the cache / OK [ran] [tree 2c9863887ace] [world c30dcdb9a4] (2026-11-12T06:31:28Z)
- (audit intent) `red-green proof recorded; neighbouring suites green` → local profiles start with thinking off unless a kept record says native did better [tree 2c9863887ace] (2026-11-12T06:31:28Z)
- (audit edge) `red-green proof recorded; neighbouring suites green` → stale learned sizes lapse after 14 days; old-shape kept files still read (its tests) [tree 2c9863887ace] (2026-11-12T06:31:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 540abc59f)` → as recorded before the merge, after lane tip 540abc59f [tree 2c9863887ace] (2026-11-12T06:37:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 540abc59f)` → as recorded before the merge, after lane tip 540abc59f [tree 2c9863887ace] (2026-11-12T06:37:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 540abc59f)` → as recorded before the merge, after lane tip 540abc59f [tree 2c9863887ace] (2026-11-12T06:37:35Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree 838403e72a33] [world c30dcdb9a4] (2026-11-22T05:06:26Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve [tree 838403e72a33] (2026-11-22T05:06:26Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: no sha1; think-kept.json parsed defensively under a lock; names and sizes capped [tree 838403e72a33] (2026-11-22T05:06:26Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: lock and read per successful local call when a size is recorded; small [tree 838403e72a33] (2026-11-22T05:06:26Z)
## Log
- 2026-11-11T15:33:25Z created
- 2026-11-11T16:04:29Z from T-4290: the type and findings slot calls ask at MAX_TOKENS 8192, so T-4290's small-call rule misses them; the off default for local profiles must cover every slot call. Also: the learned think-off rule (think-kept.json) never decays; give it a revisit (a later success with thinking at that size, or an age)
- 2026-11-11T17:18:54Z set tier=M
- 2026-11-11T17:19:00Z planned: it has criteria and steps
- 2026-11-11T17:19:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4297.builder.md
- 2026-11-11T17:19:21Z focused
- 2026-11-11T17:19:21Z predicted from its closes: 50 min, 1 attempt(s)
- 2026-11-11T17:55:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T19:06:41Z merged worktree-agent-a667b3a942fa2aa03 in merge train
- 2026-11-11T19:06:44Z land: close refused: T-4297 not finished, nothing ran:; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-4297 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4297 --run "<test cmd>", both times), or say why there is none (sampo task set T-4297 --section "Regression test… @ 089c3c1857e6 540abc59f 674386cac79a
- 2026-11-11T19:12:59Z verified: the full suite is green on 0af157422, which contains a5dc12d26
- 2026-11-12T05:29:35Z land: close refused: T-4297 not finished, nothing ran:; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-4297 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4297 --run "<test cmd>", both times), or say why there is none (sampo task set T-4297 --section "Regression test… @ 089c3c1857e6 540abc59f eafd9aeb3dcf
- 2026-11-12T06:02:48Z land: close refused: T-4297 not finished, nothing ran:; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-4297 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4297 --run "<test cmd>", both times), or say why there is none (sampo task set T-4297 --section "Regression test… @ 089c3c1857e6 540abc59f 9b1a6ef682e0
- 2026-11-12T06:44:01Z done
- 2026-11-12T06:46:25Z done
- 2026-11-12T06:46:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a667b3a942fa2aa03
- 2026-11-22T05:07:04Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- T-4229 [FEATURE L, planned, 5 steps] FEATURE: (user 2026-11-11, verbatim) 'Maybe we need that AI architecture I was talking…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: none: the lane's own commit already added the T-4297 line to CHANGELOG.md
TITLE: sampo code: thinking off is the default for a local profile; the exam keeps the arm that fixed more (T-4297)
LESSON: A kept decision needs its evidence's size and provenance stored with it, or a later weaker run silently overwrites it; stamp the effective setting, not only the flag the user typed.
NUMBERS: before, three arms on the same 24 scenarios (2026-11-11): thinking off 18 of 72 fix points, native 14, state layer 6; the default now follows that measurement and each later like-for-like pair
DOCS: docs/map/ops-3.md (thinking bullet), CHANGELOG.md
## Measurements
before, three arms on the same 24 scenarios (2026-11-11): thinking off 18 of 72 fix points, native 14, state layer 6; the default now follows that measurement and each later like-for-like pair
## Lessons
- A kept decision needs its evidence's size and provenance stored with it, or a later weaker run silently overwrites it; stamp the effective setting, not only the flag the user typed.
- A kept decision needs its evidence's size and provenance stored with it, or a later weaker run silently overwrites it; stamp the effective setting, not only the flag the user typed.
- A kept decision needs its evidence's size and provenance stored with it, or a later weaker run silently overwrites it; stamp the effective setting, not only the flag the user typed.
## Files touched
- plugin/tests/test_smith_think.py
- plugin/tests/test_exam_think.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/cli.py
- docs/map/ops-3.md
- plugin/tests/test_code_retry.py
- CHANGELOG.md
