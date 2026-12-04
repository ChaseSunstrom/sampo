---
id: T-3119
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-05T03:13:12Z
updated: 2026-11-09T05:28:24Z
rival_at: 2026-11-05T05:47:11Z
rival_split: true
builder_model: sonnet
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T18:34:15Z
plan0_scope: []
builder_returned: 2026-11-08T19:05:49Z
recoveries: [merge_conflict@2026-11-09T04:19:46Z]
base: ce048ca6f3dfeb22ac2253c3def33cbac4e6c947
base_tree: 12cd057fecf9f62a7b15ef3a5923a37f5ea508af
verified: strong
unproven: [perf-typed]
lane_stop: merged 2026-11-09T05:19:37Z
lane_verified: e678f05ef1449573cfebe519911be88ddc30948c
---
# Merge trains: land several green lanes with one self-change gate run and one suite run, bisecting a red train to the lane that broke it
## Raw request
> merge train: land several green lanes at once: merge them in order into a scratch tree, run the self-change gate and the suite once on the result, then move main to it; on red, bisect the train to the lane that broke it and land the rest; one bench and one suite per train instead of per lane
## Interpretation
Reading 1 (chosen): sampo lane merge A B C merges the lanes in order into a scratch worktree of main, runs the self-change gate once on the combined diff and the full suite once, then fast-forwards main to the train's result with one merge commit per lane kept in history; a red train is bisected (halves) to the first lane that turns it red, which stays out with the reason while the rest land. Reading 2: run each lane's tests in parallel worktrees; rejected, lanes that pass alone can still break together, and a train tests the combination that lands.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane merge T-A T-B T-C lands all three with one gate run and one suite run on the combined tree, main gets one merge commit per lane in order, and each task records it merged in a train — verify with `python3 plugin/tests/run.py test_lanes`
- [x] a train whose suite is red is bisected: the lane that turns it red stays unmerged with the failing test named, the others land; a conflict between two lanes in the train leaves the later one out with its conflict brief — verify with `python3 plugin/tests/run.py test_lanes`
- [x] parallel pre-verification: sampo lane merge --all checks every finished lane at once, each in its own scratch tree of main plus that lane (the self-change gate and the criteria there, up to the cap's worth at a time), then lands the green ones one after another in seconds; a lane is re-checked only when a lane landed before it touched the same files — verify with `python3 plugin/tests/run.py test_lanes`
- [x] no GIL bottleneck: each lane's parallel check runs in its own process (a subprocess per lane: its own sampo, gate bench and test runner), never as threads in one interpreter; a test runs two fake checks that each burn 1 s of CPU and finishes in well under 2 s — verify with `python3 plugin/tests/run.py test_lanes`
- [x] the self-change gate's timing bench never runs beside another bench: a bench lock serialises benches while every other check runs in parallel — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: lanes.merge's steps (guard check, selfgate.gate, conflict brief) applied to a scratch tree, then a fast-forward; likely outcome: N lanes cost one gate and one suite. 2. Do less: batch only the suite; fails if: the gate's bench, the slow part, still runs N times. 3. Speculative parallel trains; fails if: the extra worktrees' load skews each other's gate. Choice 1 (75%)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: a green train of three, a red train bisected, a conflict inside the train
2. [x] the train in lanes.merge and the CLI form
## Resume here
<!-- auto -->
- 2026-11-08T18:39:44Z step 1/2: failing tests: a green train of three, a red train bisected, a conflict inside the train
- git: worktree-agent-ac4d3a5dd0ccf6c2d; 3 uncommitted: plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py
## Docs impact
cli help for sampo lane (merge IDS and --all); MASTER.md and docs/map are generated
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k MergeTrain` → exit 0 · Ran 7 tests in 23.0s (1 jobs, 16 at a time; slowest: MergeTrain 8s; cpu 7.7 s) / OK [ran] [tree f0888af6cf54] [world 3c28630d6b] (2026-11-08T18:45:19Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k MergeTrain` → exit 0 · Ran 7 tests in 92.1s (1 jobs, 16 at a time; slowest: MergeTrain 7s; cpu 7.6 s) / OK [ran] [tree f0888af6cf54] [world 3c28630d6b] (2026-11-08T18:46:55Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cpu test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [15.48s] [ran] [tree f0888af6cf54] [world 3c28630d6b] (2026-11-08T19:05:37Z)
- (audit intent) `read train._check, _child_argv, _fan, _child_result, _main and the __main__ guard, lanes/cli merge IDS and --all routing, selfgate._paired's bench lock at 293912b2d` → met: each lane's criteria and probe tests run in their own interpreter with threads only waiting; lane merge with several ids or --all becomes one train; the timing bench is serialised machine-wide [tree f0888af6cf54] (2026-11-08T19:15:05Z)
- (audit edge) `a child that crashes or prints no SAMPO-CHECK line becomes a left-out lane with its exit and last stderr line; a hung child is killed at 7200 s (rc 124); the bench lock waits at most 3600 s then raises; criterion 3's same-file recheck relies on the existing combined-tree gate with no new test` → no issues for landing: a crash costs that lane only; the untested criterion 3 path is existing behaviour [tree f0888af6cf54] (2026-11-08T19:15:05Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 2 tests in 15.8s (2 jobs, 16 at a time; slowest: LaneList 0s, Collect 0s; cpu 3.1 s); 265 more green in the cache / OK [ran] [tree 0d1c80852424] [world 3c28630d6b] (2026-11-09T04:28:52Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_lane_land test_lane_train` → exit 0 · Ran 14 tests in 42.0s (4 jobs, 16 at a time; slowest: ProbeProvisional 3s, CloseFields 2s, LaneList 0s; cpu 9.7 s); 303 more green in the cache / OK [ran] [tree 0d1c80852424] [world 3c28630d6b] (2026-11-09T04:29:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:28:52Z [ran] [tree 0d1c80852424] [world 3c28630d6b] (2026-11-09T04:29:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:28:52Z [ran] [tree 0d1c80852424] [world 3c28630d6b] (2026-11-09T04:29:54Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:28:52Z [ran] [tree 0d1c80852424] [world 3c28630d6b] (2026-11-09T04:29:54Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:28:52Z [ran] [tree 0d1c80852424] [world 3c28630d6b] (2026-11-09T04:29:54Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:28:52Z [ran] [tree 0d1c80852424] [world 3c28630d6b] (2026-11-09T04:29:54Z)
- (audit edge) `self: read the library diff (4 files) on today's tree: lane merge IDS or --all hands the ids to train.cmd from the main checkout only; each lane's criteria and probe now run as python -m sampo.train with a JSON argument (no shell), the threads only wait on those processes, and the result comes back on one SAMPO-CHECK line; the hook bench takes a machine-wide lock so two benches never overlap` → a check process that crashes or prints no result line leaves its lane out with its exit code and last stderr line, never crashes the train; one over 2 hours is killed as exit 124; a host over 2x its CPUs runs one check at a time as before [tree 0d1c80852424] (2026-11-09T04:29:54Z)
- (audit adversary) `self: read the library diff (4 files) on today's tree: lane merge IDS or --all hands the ids to train.cmd from the main checkout only; each lane's criteria and probe now run as python -m sampo.train with a JSON argument (no shell), the threads only wait on those processes, and the result comes back on one SAMPO-CHECK line; the hook bench takes a machine-wide lock so two benches never overlap` → the child's argument is JSON in an argv list, never a shell string; it reads the task by id in the main checkout as the in-thread check did, so it runs nothing the old check didn't; the bench lock times out after an hour with the gate's own couldn't-run refusal [tree 0d1c80852424] (2026-11-09T04:29:54Z)
- (audit intent) `self: read the library diff (4 files) on today's tree: lane merge IDS or --all hands the ids to train.cmd from the main checkout only; each lane's criteria and probe now run as python -m sampo.train with a JSON argument (no shell), the threads only wait on those processes, and the result comes back on one SAMPO-CHECK line; the hook bench takes a machine-wide lock so two benches never overlap` → one gate and one suite run per train, a red train bisected, conflicts leave the later lane out, lane checks in their own processes and benches serialised, as the criteria ask [tree 0d1c80852424] (2026-11-09T04:29:54Z)
## Log
- 2026-11-05T03:13:12Z created
- 2026-11-05T03:23:18Z planned from capture
- 2026-11-05T03:23:19Z set approved=True
- 2026-11-05T03:23:19Z blocked: approved; builder slot after T-3091
- 2026-11-05T04:50:15Z user 2026-11-05: 'what about merges in parallel? so they go quicker?' (asked three times): the checks run in parallel, the landing stays serial (seconds); first builder after T-3135
- 2026-11-05T04:50:16Z set tier=M
- 2026-11-05T04:51:16Z user 2026-11-05: 'make sure it isnt bottlenecked by the python GIL': this machine's python3 is 3.14.8 with the GIL on, so parallel checks are processes, not threads
- 2026-11-05T05:46:51Z unblocked
- 2026-11-05T05:47:18Z grounding: T-3141 (land-then-verify, queued to merge) already moves the per-lane suite off main's critical path and reverts a red merge; the train must compose with it: one combined post-merge verify per train, bisect on red reusing T-3141's revert; T-3139's module map and T-3140's cache make each parallel scratch-tree check cheap; build after T-3141 and T-3139 land
- 2026-11-05T06:41:31Z measured 2026-11-05: quiet-merge.sh waited 46 min for T-3087 because the main thread's own evidence runs and closes kept the main checkout busy; merges must not need a quiet main checkout: verify in a scratch tree (T-3141) and move main by a ref update at the end, so the main thread's runs and merges stop starving each other
- 2026-11-05T06:43:39Z dissent 1 (resolved with a placeholder by mistake): adopted in spirit: the train is sampo lane merge with several ids, the existing verb, not a new subcommand
- 2026-11-05T06:43:48Z blocked: plan ready; builds after T-3139 and T-3141 merge (both queued in the merge chain), since the train reuses T-3141's revert and T-3139's module map
- 2026-11-06T03:53:33Z unblocked
- 2026-11-08T18:33:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3119.builder.md
- 2026-11-08T18:34:15Z focused
- 2026-11-08T18:34:15Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T19:05:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T19:54:51Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-09T04:19:46Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ac4d3a5dd0ccf6c2d removed, work kept on worktree-agent-ac4d3a5dd0ccf6c2d — recovery 1 of 2: merge conflict
- 2026-11-09T04:21:04Z lane: ~/.claude/foreman.lanes/T-3119 on foreman/T-3119
- 2026-11-09T04:21:07Z focused
- 2026-11-09T04:29:49Z recovery: the kept branch (worktree-agent-ac4d3a5dd0ccf6c2d) merged into a fresh lane on today's build branch; the one conflict was train.py's imports (main imports json inside two functions, the branch at the top; kept the top-level import, dropped an unused io); test_lanes, test_lane_land, test_lane_train, test_pr_train and test_bench_hooks pass on the merge (363 tests)
- 2026-11-09T04:39:03Z done
- 2026-11-09T04:39:12Z committed 78ef7c766 (1 file)
- 2026-11-09T05:19:37Z merged foreman/T-3119 in merge train
- 2026-11-09T05:19:39Z lane removed: ~/.claude/foreman.lanes/T-3119
- 2026-11-09T05:28:24Z verified: the full suite is green on e379bcf45, which contains e678f05ef
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a new `fm` subcommand (probably in `plugin/lib/fmcli.py`, with git plumbing in `plugin/lib/fmcore.py`) that takes N already-green lane branches, merges them in order into a scratch worktree, runs the self-change gate and `plugin/tests/run.py` once on the combined result, then fast-forwar…
- Alternative: this is a change to the existing per-lane landing path (whatever `fmcli.py` currently uses to land one lane), generalized so a batch of one equals today's behaviour, rather than a separate command.
- Alternative: a CI-style queue (lanes enqueue, a daemon forms trains). "Land several at once" and "per train" hint at batching, but nothing in the request mentions a queue or daemon, so I treat it as less likely.
- Ambiguity: "one bench and one suite per train" may mean the bench (`plugin/tests/bench_hooks.py --runs 20`) runs once on the train tip, or that the bench is skipped unless the train touches hooks. The request reads as the former.
Approaches:
- Scratch worktree plus ordered merge: `git worktree add` a temp tree off `main`, merge each lane with `--no-ff`, and stop at the first merge conflict, attributing it to that lane. Then run the gates once, and finally `git update-ref refs/heads/main <tip> <old-main>` as a compare-and-swap so a concur…
- Bisect by prefix: on red, binary-search the smallest failing prefix of the ordered lane list. Rebuild the scratch tree for each probe and rerun the suite. Eject the lane at that index and re-form the train from the remaining lanes, then rerun the gates once on the final set. This costs about log2(N…
- Reuse the existing gate runners: call the same functions that the single-lane path uses for the self-change gate and `run.py`, passing the scratch worktree path, instead of writing a second gate runner. That keeps one definition of "green".
- Put train state in a small record, such as lanes, order, tip, and ejected lanes with reasons. `fm replay` and `fm doctor` can then inspect a half-finished train, and a crash leaves the scratch worktree discoverable and cleanable.
Failure modes:
- Prefix bisection assumes a monotone failure: a lane that fails only in combination with a later lane, or a flaky test, makes the bisect eject the wrong lane or none. This needs an explicit result for "the prefix is green but the full train is red" (an interaction failure), and a rerun policy for fl…
- The self-change gate probably inspects the diff against `main` to decide what to check. Run on a combined tree, it can attribute changes to the wrong lane or miss per-lane rules. It might also read the live checkout instead of the scratch worktree's path, which would make it pass vacuously.
- `main` moves while the train runs, for example when a direct landing or another train finishes. If the final update isn't a compare-and-swap, it silently discards that commit. If it is, the train needs a defined retry: rebase the scratch tree and rerun the gates, rather than landing stale results.
- Hooks and caches (`fmhooks.py`, `fmguard.py`) may assume a single checkout, so merges, commits, or guards in a second worktree can trip guards, write state into the main tree, or leave stale worktrees and `.git/worktrees` entries after a failed train.
## Dissent
- [x] rival reading: Likeliest: a new `fm` subcommand (probably in `plugin/lib/fmcli.py`, with git plumbing in `plugin/lib/fmcore.py`) that takes N already-green lane branches, merges them in order into a scratch worktree, runs the self-change gate and `plugin/tests/run.py` once on the combined result, then fast-forwar… — answered: x
- [x] rival reading: Alternative: this is a change to the existing per-lane landing path (whatever `fmcli.py` currently uses to land one lane), generalized so a batch of one equals today's behaviour, rather than a separate command. — answered: adopted: the train generalises lane merge, a train of one is today's merge
- [x] rival reading: Alternative: a CI-style queue (lanes enqueue, a daemon forms trains). "Land several at once" and "per train" hint at batching, but nothing in the request mentions a queue or daemon, so I treat it as less likely. — answered: rejected: no daemon; the train forms from the ids given or --all
- [x] rival reading: Ambiguity: "one bench and one suite per train" may mean the bench (`plugin/tests/bench_hooks.py --runs 20`) runs once on the train tip, or that the bench is skipped unless the train touches hooks. The request reads as the former. — answered: adopted: the bench and the suite run once on the train's tip
- [x] rival approach: Scratch worktree plus ordered merge: `git worktree add` a temp tree off `main`, merge each lane with `--no-ff`, and stop at the first merge conflict, attributing it to that lane. Then run the gates once, and finally `git update-ref refs/heads/main <tip> <old-main>` as a compare-and-swap so a concur… — answered: adopted: scratch worktree off main, --no-ff per lane in order, a conflict ejects that lane, main moves by git update-ref main <tip> <old> (compare-and-swap) so the main checkout needn't be quiet (the…
- [x] rival approach: Bisect by prefix: on red, binary-search the smallest failing prefix of the ordered lane list. Rebuild the scratch tree for each probe and rerun the suite. Eject the lane at that index and re-form the train from the remaining lanes, then rerun the gates once on the final set. This costs about log2(N… — answered: adopted: bisect by prefix on red, eject the first failing lane, rerun the rest once
- [x] rival approach: Reuse the existing gate runners: call the same functions that the single-lane path uses for the self-change gate and `run.py`, passing the scratch worktree path, instead of writing a second gate runner. That keeps one definition of "green". — answered: adopted: the single-lane path's gate functions run with the scratch tree's path; one definition of green
- [x] rival approach: Put train state in a small record, such as lanes, order, tip, and ejected lanes with reasons. `fm replay` and `fm doctor` can then inspect a half-finished train, and a crash leaves the scratch worktree discoverable and cleanable. — answered: adopted: a train record (lanes, order, tip, ejected with reasons) in the project state, so a crash leaves it findable and cleanable
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3138 [PERFORMANCE L, blocked, 4 steps] Fast merges: seconds-to-minutes instead of an hour, still proven: a runtime map of what each hook loads, content-hashed test res…
- T-3380 [FEATURE M, done, 4 steps] Merge train: sampo lane train merges N reviewed lanes in a scratch integration worktree, runs the full gates once, bisects a red set to…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: sampo lane merge T-A T-B T-C and lane merge --all land several finished lanes as one train, each lane's checks and probe tests running in its own process (no shared GIL), with the self-change gate's timing bench behind a machine-wide lock (T-3119)
TITLE: Merge trains from lane merge IDS and --all, one process per lane check, bench lock (T-3119)
LESSON: A parallel check that must not share a GIL runs as a separate python -m process with threads only waiting on it; a ProcessPool of closures breaks under the forkserver default
NUMBERS: none: the timing test (two 1 s CPU checks finish well under 2 s) is pass/fail; no before/after bench was taken
DOCS: cli help for sampo lane (merge IDS and --all); MASTER.md and docs/map are generated
## Measurements
none: the timing test (two 1 s CPU checks finish well under 2 s) is pass/fail; no before/after bench was taken
## Why not caught
the train already existed for the land; the CLI form and the per-process checks are new
## Lessons
- A parallel check that must not share a GIL runs as a separate python -m process with threads only waiting on it; a ProcessPool of closures breaks under the forkserver default
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lanes.py
