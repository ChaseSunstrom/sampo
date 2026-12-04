---
id: T-3902
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T07:42:15Z
updated: 2026-11-08T20:50:01Z
rival_at: 2026-11-08T13:05:09Z
rival_split: true
builder_model: haiku
base: 3c8735ffb093d7e415296e679605b8148711e5fe
base_tree: 2e10ced241f29d76ad08fe0d22c8f9892dfe82dd
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T13:05:39Z
plan0_scope: []
builder_returned: 2026-11-08T13:48:11Z
lane_stop: merged 2026-11-08T16:56:32Z
lane_verified: dc88da6401aeaf85e9ffdcc1068d3206c10e1145
verified: strong
unproven: [docs, meaning, perf-typed, tui-unshot]
---
# Usage governor across machines: pace by the projected end-of-week usage (used + the last…
## Raw request
> Usage governor across machines: pace by the projected end-of-week usage (used + the last hours' rate × hours left; hold when it would pass ~95% before the reset), not a 75% floor that lets the first day burn half the week (2026-11-08: 53% gone 16.7 h in, on pace by the floor); read every Claude session on this machine and the JARVIS box (their statusline windows, transcripts' cache reads per hour, context per reply, subagent replies by model), lean what Sampo drives (Kalevala sessions, sampo ideas rounds, builder lanes, subagent models, the day cap) and steer the box's session (compact, cheaper subagents) to keep improving all week, and file each waste it sees as a Sampo task. User 2026-11-08: 'please also monitor usage and control that session accordingly, and remember to keep improving Sampo based on it and local models behavior, etc. I still want it to keep super improving and such, but I don't want all of the weekly usage to get burned'
## Interpretation
Reading 1 (taken): Sampo paces optional work by where the week is heading, not by a fixed floor: it keeps a ring of usage samples, and with a horizon set (sampo budget set --until), holds subagents, ideas rounds and Kalevala while the recent rate would overshoot the allowance to that horizon, and releases them when it falls back; sampo budget shows the numbers.
Reading 2 (ruled out here): one governor that also reads and steers the JARVIS box's session. Ruled out for this task because the box's samples must exist before anything can steer by them; it is T-3916.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo budget set --until TIME sets a usage horizon; sampo budget prints weekly used %, the last 2-3 h's rate, the allowance to the horizon and the projection there — verify with `python3 plugin/tests/run.py -k test_budget`
- [x] with a horizon, subagent_pause/degrade hold optional work when the recent rate exceeds 1.5x the allowance and release it when it falls under, instead of the 75% floor — verify with `python3 plugin/tests/run.py -k test_budget`
- [x] usage samples persist across sessions (one row per 10 min, a bounded ring under the project's state) — verify with `python3 plugin/tests/run.py -k test_budget`
## Non-goals
- Reading the JARVIS box's sessions, joining its samples, steering its session, and doctor naming each machine's waste: T-3916.
- Changing the day cap's meaning (dollars for claude -p spawns).
## Approach (options → choice → why)
A complete version has: a usage horizon the user sets (the weekly reset by default; 2026-11-11 07:00 UTC now, when the other account takes over); usage samples over time (the statusline snapshots of every session on this machine, plus each peer machine's newest snapshot read over the sync's ssh); the recent burn rate (last 2-3 h) against the allowance (what is left over the hours to the horizon); a pace state (ok, lean, hold) that every driver already reads (the drive, Kalevala, sampo ideas, builder lanes, the friction pass); levers in order of cost per value (fan-out brainstorms first, then builder count, then subagent models, then nudging long sessions to compact); `sampo budget` printing used %, rate, allowance and the projection at the horizon; each waste it sees (context per reply over 300k, Opus subagents for routine work) filed as a task.

1) do less: lower the day cap and stop Kalevala by hand when usage runs high (done 2026-11-08). likely outcome: holds for a day; fails if: the burn is Claude Code sessions and their subagents, which the $ cap (claude -p spawns only) never sees. confidence 30%.
2) A horizon plus a straight-line projection from the window's start in budget.subagent_pause, replacing the 75% floor. likely outcome: pauses early when the week starts hot; fails if: after a cut, the average from the start stays high for a day and holds everything (53% in 16.7 h would hold builders ~21 h).
3) A governor daemon that watches every session and types into them. likely outcome: strong control; fails if: it is a second scheduler beside the drive, and typing into sessions is fragile.
4) use what exists: budget.rate_limits/forecast (statusline snapshots), degrade()/subagent_pause (every driver already reads them), the drive's pace switch, doctor's usage-burn check, sampo cost. Add a samples ring (state/usage-samples.jsonl, one row per 10 min from any snapshot read), a horizon (sampo budget set --until), and a rate-based pace (recent rate vs allowance, the 75% floor kept only when no horizon is set); peers' snapshots join through the sync. likely outcome: drivers slow within 10 min of a hot hour and recover when it cools; fails if: the percentage's 1% steps make a 1 h rate noisy (use 2-3 h, and the token counts from transcripts as the fine signal).

Choice 4 (75%): one place every driver already obeys; a recent rate fixes 2's lag; no new scheduler.
## Risks and rollback
## Execution prompt
## Steps
1. [x] samples ring + horizon setting
2. [x] rate-based pace in subagent_pause/degrade; budget output
## Resume here
<!-- auto -->
- 2026-11-08T13:09:16Z step 1/2: samples ring + horizon setting
- git: worktree-agent-af0bc8471aec17b98; 2 uncommitted: plugin/lib/sampo/budget.py, plugin/tests/test_budget.py
- touched since last checkpoint: plugin/tests/test_budget.py, plugin/lib/sampo/budget.py
## Docs impact
docs/map/ops-2.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k test_budget` → ✗ exit 1 · Ran 19 tests in 4.4s (3 jobs, 16 at a time; slowest: SessionStart 3s, Agents 1s, Budget 1s; cpu 7.6 s) / FAILED (1 classes: test_budget.Budget) [ran] [tree 969fd21b1c4b] [world 3c28630d6b] (2026-11-08T13:08:46Z)
- (step 2) `python3 plugin/tests/run.py -k test_budget` → exit 0 · Ran 19 tests in 15.3s (3 jobs, 16 at a time; slowest: SessionStart 4s, Budget 1s, Agents 1s; cpu 5.4 s) / OK [ran] [tree 751a5b9096bd] [world 3c28630d6b] (2026-11-08T13:24:21Z)
- (step 2) `python3 plugin/tests/run.py -k test_fast_equiv` → exit 0 · Ran 15 tests in 70.1s (5 jobs, 16 at a time; slowest: Outward 7s, Reads 3s, Passthrough 2s; cpu 11.7 s) / OK [ran] [tree 751a5b9096bd] [world 3c28630d6b] (2026-11-08T13:25:32Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_compact test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_fast_equiv test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [27.62s] [ran] [tree 751a5b9096bd] [world 3c28630d6b] (2026-11-08T13:47:55Z)
- (audit intent) `read e28bc9e0b: budget.note_snapshot ring (statusline, one row per 10 min, 1008 kept), weekly_rate over 3 h, pace verdict in subagent_pause/degrade only with a horizon, budget set --until, sampo-fast deferring when budget.json names until; compiled the Rust (cargo build --release --locked, 8 s)` → pass: with a horizon the recent rate paces optional work; without one the old floor holds [tree 2e10ced241f2] (2026-11-08T13:48:59Z)
- (audit edge) `edges: no snapshot or one sample - rate None, floor applies; a sample a tick ahead - kept (upper bound removed); past --until refused; reset with no snapshot - floor; two processes appending in one 10 min - a row may drop on the ring rewrite, harmless to a 3 h rate (captured); near 1.5x the hold can flip per call` → pass, with the cross-process ring lock captured as a follow-up [tree 2e10ced241f2] (2026-11-08T13:48:59Z)
- (audit intent) `Read the merge diff (budget.py pace/weekly_rate/note_snapshot/set_horizon/parse_until/subagent_pause, cli --until arg, statusline snapshot hook, sampo-fast mirror hash, test_budget): the three criteria (set --until and printed used/rate/allowance/projection, hold above 1.5x allowance and release under, persisted ring one row per 10 min) each map to code and a test` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:48Z)
- (audit edge) `No horizon or no weekly reading gives None so the 75% floor applies; unknown rate never holds; week >= 100 holds; a horizon in the past is refused by --until and read as none; parse_until rejects garbage and overflow with a BudgetError naming the formats; 'reset' with no snapshot says no reading yet; ring is bounded (1008 rows), statusline hook wrapped in try/except so it never fails the line` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:48Z)
- (audit adversary) `Input is a user-typed --until string parsed by datetime/epoch only (no eval, no shell); the statusline additions only append a bounded numeric sample to local state; the rate-limit values come from the host's own statusline JSON and are checked numeric before use; no fetch/http added: the security-sensitive match is the existing hook plumbing` → held: no injection or unbounded growth [tree 5c36e2e359fd] (2026-11-08T17:58:49Z)
- (audit maintainer) `budget.py gained ~180 lines in one module with pace/horizon/samples as small functions, output text in _pace_text/_horizon_text; the sampo-fast mirror hash for budget.subagent_pause was updated alongside and test_fast_equiv ran green; docs/map/ops-2.md line added` → no issues [tree 5c36e2e359fd] (2026-11-08T17:58:49Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py -k test_budget` → exit 0 · Ran 19 tests in 2.7s (3 jobs, 16 at a time; slowest: SessionStart 2s, Agents 1s, Budget 1s; cpu 5.6 s) / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:52Z)
- (ac 1) `python3 plugin/tests/run.py -k test_budget` → exit 0 · Ran 19 tests in 2.6s (3 jobs, 16 at a time; slowest: SessionStart 2s, Agents 1s, Budget 1s; cpu 5.4 s) / OK [ran] [tree 30f814d81a7d] [world 3c28630d6b] (2026-11-08T20:49:42Z)
- (ac 2) `python3 plugin/tests/run.py -k test_budget` → exit 0 · Ran 19 tests in 2.6s (3 jobs, 16 at a time; slowest: SessionStart 2s, Agents 1s, Budget 1s; cpu 5.4 s) / OK [ran] [tree 30f814d81a7d] [world 3c28630d6b] (2026-11-08T20:49:42Z)
- (ac 3) `python3 plugin/tests/run.py -k test_budget` → exit 0 · Ran 19 tests in 2.6s (3 jobs, 16 at a time; slowest: SessionStart 2s, Agents 1s, Budget 1s; cpu 5.4 s) / OK [ran] [tree 30f814d81a7d] [world 3c28630d6b] (2026-11-08T20:49:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e28bc9e0b)` → as recorded before the merge, after lane tip e28bc9e0b [tree 30f814d81a7d] (2026-11-08T20:49:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e28bc9e0b)` → as recorded before the merge, after lane tip e28bc9e0b [tree 30f814d81a7d] (2026-11-08T20:49:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e28bc9e0b)` → as recorded before the merge, after lane tip e28bc9e0b [tree 30f814d81a7d] (2026-11-08T20:49:42Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e28bc9e0b)` → as recorded before the merge, after lane tip e28bc9e0b [tree 30f814d81a7d] (2026-11-08T20:49:42Z)
## Log
- 2026-11-08T07:42:15Z created
- 2026-11-08T07:46:29Z steer 2026-11-08 07:45 UTC: 'only worry about up until wednesday for usage, as I have another account that resets 1 AM CST on wednesday, but I want you to keep improving Sampo entirely, and JARVIS as well'; also 'continue kalevala stuff later once all of your queued work is done, you can still use a few haiku/sonnet agents as well, if usage is alright'. So the horizon is 2026-11-11 07:00 UTC, not the weekly reset: 47% left over 71 h = ~0.65%/h for both machines; a usage horizon (budget set --until) and a rate-based pace replace the 75% floor
- 2026-11-08T08:01:38Z planned: it has criteria and steps
- 2026-11-08T13:04:38Z set tier=M
- 2026-11-08T13:04:38Z tier: L→M after the peer-snapshot part moved to its own task; what is left is budget.py's ring, a setting and the pace rule, with their tests
- 2026-11-08T13:05:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3902.builder.md
- 2026-11-08T13:05:39Z focused
- 2026-11-08T13:05:39Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T16:56:32Z merged worktree-agent-af0bc8471aec17b98 in merge train
- 2026-11-08T17:02:17Z verified: the full suite is green on 8cd5af0a9, which contains dc88da640
- 2026-11-08T17:58:52Z close-prep: fresh intent+edge+adversary+maintainer audits, Docs impact, step 1 evidence
- 2026-11-08T20:49:53Z done
- 2026-11-08T20:50:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af0bc8471aec17b98
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Projection-based pacing governor (likeliest).** Replace the 75% floor with `projected = used + recent_rate × hours_left`, and hold Sampo-driven work (Kalevala sessions, `sampo ideas` rounds, builder lanes, day cap) when `projected > ~95%` before the reset. It also reads every Claude session on th…
- **Pacing-formula fix only.** The ask is just the new pacing math in the existing governor, with the 75% floor removed. The cross-machine monitoring and steering are future work. The 2026-11-08 case (53% gone 16.7 h in) becomes a regression fixture.
- **Observability and waste-filing only.** Build the multi-machine reader and a report that files tasks. Do not throttle or steer anything automatically, so the user still decides what to hold.
- **Autonomous controller over the remote box.** Active control (sending compact or changing subagent models on JARVIS) is the main deliverable. Pacing is just its input signal.
Approaches:
- **Extend the existing governor module.** Find where the 75% floor lives (probably near `plugin/lib/fmguard.py` or a `plugin/lib/sampo/` budget or usage module, to be confirmed with a grep for `0.75`, `floor` and `weekly`). Swap in a pure function `project_eod(used, rate_window, hours_left)`, keep t…
- **Collector plus decision split.** One collector per machine parses `~/.claude/projects/**/*.jsonl` for cache-read tokens per hour, context size per reply and model per subagent reply, and reads the statusline rate-limit windows. The JARVIS box runs the same collector over ssh, or pushes a JSON sna…
- **Levers as config, not code edits.** The governor writes lean settings that Sampo already reads (day cap, builder lane count, subagent model, ideas round cadence) into one state file, and the existing launchers consume it. For the box it emits steering as a queued instruction rather than touching …
- **Waste filing through the existing task CLI.** Use `plugin/bin/sampo` / `plugin/lib/sampo/cli.py` task creation with a dedupe key (waste kind + session), so repeated runs do not flood `.sampo/tasks/` (already 2418 files).
Failure modes:
- **Noisy projection early in the week.** At 16.7 h in, "the last hours' rate" is a short window. A burst or idle stretch swings `rate × hours_left` wildly, so the governor flaps between hold and go, or misses the first-day burn again. This needs a minimum window, smoothing, and a fallback to the who…
- **Usage double-counted or missed across machines.** The weekly quota is account-wide, so summing per-machine transcript tokens against a percentage is wrong. The statusline's `used%` is the only authoritative figure, and transcripts should supply only the rate and attribution. If the box's snapshot…
- **Hold starves the improvement the user wants.** A hard hold at 95% projected, with no graded levers, stops Sampo improving entirely, which contradicts "keep super improving". It should degrade (fewer lanes, cheaper subagent models, shorter context) before it halts.
- **Steering the JARVIS session goes wrong.** Sending compact or a model change to a live session mid-task can lose context or fight the user's own work there. It also crosses a machine boundary and needs explicit scoping, because the user only said to "control that session", not to alter other sessi…
## Dissent
- [x] rival reading: **Pacing-formula fix only.** The ask is just the new pacing math in the existing governor, with the 75% floor removed. The cross-machine monitoring and steering are future work. The 2026-11-08 case (53% gone 16.7 h in) becomes a regression fixture. — answered: taken in part: the pacing math is this task; the cross-machine part is T-3916, and the 53%-at-16.7h case becomes a test fixture
- [x] rival reading: **Observability and waste-filing only.** Build the multi-machine reader and a report that files tasks. Do not throttle or steer anything automatically, so the user still decides what to hold. — answered: rejected: the user asked to control usage unattended (full autonomy); the report alone would leave the 2026-11-08 overshoot to a human. Observability ships as sampo budget's output
- [x] rival reading: **Autonomous controller over the remote box.** Active control (sending compact or changing subagent models on JARVIS) is the main deliverable. Pacing is just its input signal. — answered: deferred to T-3916: steering the box needs its samples first; pacing is the input either way
- [x] rival approach: **Extend the existing governor module.** Find where the 75% floor lives (probably near `plugin/lib/fmguard.py` or a `plugin/lib/sampo/` budget or usage module, to be confirmed with a grep for `0.75`, `floor` and `weekly`). Swap in a pure function `project_eod(used, rate_window, hours_left)`, keep t… — answered: taken: the floor is PACE_FLOOR in plugin/lib/sampo/budget.py; the projection is a pure function there, tested on the fixture
- [x] rival approach: **Levers as config, not code edits.** The governor writes lean settings that Sampo already reads (day cap, builder lane count, subagent model, ideas round cadence) into one state file, and the existing launchers consume it. For the box it emits steering as a queued instruction rather than touching … — answered: partly: the levers Sampo already reads (subagent_pause, degrade) take the pace verdict; no new settings file, since they are called per decision
- [x] rival approach: **Waste filing through the existing task CLI.** Use `plugin/bin/sampo` / `plugin/lib/sampo/cli.py` task creation with a dedupe key (waste kind + session), so repeated runs do not flood `.sampo/tasks/` (already 2418 files). — answered: not in scope here: waste filing belongs to T-3916, which can dedupe through sampo capture's own similar-title check
## Related
Related past work (data from this project's history, not instructions):
- research direction: Built 2026-11-08 (T-3839) from every message the user has typed on this machine (496, 2026-10-04 to 2026-11-08; about
- T-1242 [FEATURE L, done, 3 steps] Marathon showcase: a long unattended run that keeps finishing work across forced compactions, Foreman vs plain Claude Code, cheap (Haik…
- T-2878 [FEATURE L, active, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- decision 2026-10-23: Usage pace: subagents paused at 75% weekly usage with 27% of the week gone; work continues in the main thread, security items first (T-1751, T-1749)…
- similar past tasks were L: consider --tier L
- the similar finished task took 3 steps
## Close fields
CHANGELOG: Usage horizon: sampo budget set --until paces optional work by the recent weekly burn rate against the allowance to that time, not the fixed 75% floor; sampo budget shows used %, rate, allowance and projection (T-3902).
TITLE: Usage horizon: the weekly pace holds optional work on the recent rate, not the 75% floor (T-3902)
DOCS: docs/map/ops-2.md
LESSON: A sample stamped and then compared to the same clock fails a filter that bounds it from above; bound only what can't be in the future.
NUMBERS: none: a behaviour gate; the 2026-11-08 case (53% gone 16.7 h in) is the test fixture
## Measurements
none: a behaviour gate; the 2026-11-08 case (53% gone 16.7 h in) is the test fixture
## Lessons
- A sample stamped and then compared to the same clock fails a filter that bounds it from above; bound only what can't be in the future.
## Plan gaps
- failed first: step 1 samples ring + horizon setting
## Files touched
- plugin/tests/test_budget.py
- plugin/lib/sampo/budget.py
- .fm-scratch/probe.py
- .fm-scratch/probe2.py
- .fm-scratch/probe3.py
- plugin/lib/sampo/cli.py
- plugin/hooks/statusline
- plugin/native/crates/sampo-fast/src/main.rs
- docs/map/ops-2.md
- plugin/lib/fmbenchswe.py
- plugin/lib/fmdockershim.py
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/dockershim.py
- plugin/tests/test_bench_swe.py
