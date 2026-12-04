---
id: T-3906
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T07:58:18Z
updated: 2026-11-20T08:40:25Z
rival_at: 2026-11-08T12:38:51Z
rival_split: true
builder_model: haiku
lane_branch: worktree-agent-acd80a9c36c371fb2
base: 94b2de197359c3686f0f7315e4a038477f3cf649
base_tree: e757a7e133248a503614b4045d1f950f0c68bb82
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T12:39:22Z
plan0_scope: []
builder_returned: 2026-11-08T13:08:30Z
lane_stop: refused 2026-11-08T19:54:45Z
---
# The native PreToolUse fast path (T-3571) never runs: nothing builds…
## Raw request
> The native PreToolUse fast path (T-3571) never runs: nothing builds plugin/native/sampo-fast or writes its .sha256 (install.sh, setup and the sync have no step for it), so on this machine and the JARVIS box every PreToolUse call still starts Python; the box's session tried a cargo build itself 2026-11-08 07:52 and the Ward refused it. Build it in install.sh/sampo setup/update when cargo is there (release build, copy, sha256 beside it, owner-only perms), doctor names it when missing or stale against its source, and measure hook CPU before and after (cgroup cpu.stat)
## Interpretation
Reading 1 (chosen): the Rust fast path must be built and kept current by Sampo itself wherever it installs or updates, and never run stale. Reading 2 (ruled out): drop the native path; it exists to cut PreToolUse CPU, the CPU goal stands.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo install-user builds plugin/native/sampo-fast with its .sha256 when cargo is present and the native sources changed since the last build, and says so in one line when cargo is absent — verify with `python3 plugin/tests/run.py -k test_native_build`
- [ ] a binary built from other sources than the checkout's is not run by hooks/fast, and doctor names a missing or stale binary with the command that rebuilds it — verify with `python3 plugin/tests/run.py -k test_native_build`
- [ ] PreToolUse CPU per call measured before and after on this machine — verify with `python3 plugin/tests/bench_hooks.py --runs 20`
## Non-goals
## Approach (options → choice → why)
A complete version has: one build step (cargo build --release --locked in plugin/native, the binary copied to plugin/native/sampo-fast with its .sha256 beside it, both owner-only, not links, as hooks/fast requires); it runs from install.sh, sampo install-user and every update path (git pull, the peer sync, self-update T-3881) whenever plugin/native's sources changed since the binary was built, and is skipped with one clear line when cargo is absent (hooks/fast already falls back to Python); a stale binary (built from older sources than the checkout's, or mirroring older Python rules: the MIRRORS hashes) is never run; doctor names a missing or stale binary and the build command; the hook CPU per PreToolUse is measured before and after (bench_hooks.py, cgroup cpu.stat).

1) do less: document `cargo build` in INSTALL.md. likely outcome: still never built (nobody ran it in the days since T-3571); fails if: the fast path must run on its own. confidence 20%.
2) Build in install.sh only. likely outcome: new installs get it; fails if: an update changes the Rust or the Python rules it mirrors and the old binary keeps answering with old rules (a guard that drifts from its source is a security bug).
3) Ship prebuilt binaries per platform in the repo or a release. likely outcome: no cargo needed; fails if: a binary in git is a supply-chain hole the doctor can't review.
4) use what exists: install.sh's numbered steps, sampo install-user (run by install and updates), hooks/fast's sha256 check, the native crate's MIRRORS hashes of the Python it mirrors, doctor's checks, bench_hooks.py. Add a `build_native()` in the setup module that install-user calls: build when cargo exists and the recorded source hash differs, write sampo-fast, its .sha256 and a .source hash; hooks/fast also refuses a binary whose .source doesn't match (cheap: compare one stored hash written at build vs one computed at install, not per call); doctor checks the same. likely outcome: built on this machine and the box at the next install-user or sync, rebuilt when its source moves; fails if: a cargo build takes minutes on a busy box (run it niced, once, and say so).

Choice 4 (75%): every path that installs or updates already runs install-user, so one function covers them; the source hash keeps a drifted binary from answering.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/tests/test_docs.py, README.md, plugin/tests/test_setup.py, .claude-plugin/marketplace.json; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] failing tests (fake cargo on PATH)
2. [x] build_native in install-user; .source hash; hooks/fast stale check
3. [x] doctor check; measure CPU; docs
## Resume here
## Docs impact
docs/map/files-1.md: the native build line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k test_native_build` → exit 0 · Ran 8 tests in 12.0s (3 jobs, 16 at a time; slowest: Build 0s, Shim 0s, Doctor 0s; cpu 0.9 s) / OK [ran] [tree 13253af68eef] [world 3c28630d6b] (2026-11-08T12:54:47Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_compact test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_smith_findings test_exam_taxonomy test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_help test_helpers_env test_hooks test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_native_build test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_run_cpu test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_skillroute test_slots test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads test_workflows && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [13.63s] [ran] [tree 13253af68eef] [world 3c28630d6b] (2026-11-08T13:02:39Z)
- (ac 1) `python3 plugin/tests/run.py -k test_native_build 2>&1 | tail -20` → exit 0 · Ran 10 tests in 70.3s (4 jobs, 16 at a time; slowest: Marker 1s, Shim 0s, Build 0s; cpu 2.1 s) / OK [ran] [tree f6de4ffd28c8] [world 3c28630d6b] (2026-11-08T13:05:43Z)
- (ac 2) `python3 plugin/tests/run.py -k test_native_build 2>&1 | tail -20` → exit 0 · Ran 10 tests in 70.3s (4 jobs, 16 at a time; slowest: Marker 1s, Shim 0s, Build 0s; cpu 2.1 s) / OK [ran] [tree f6de4ffd28c8] [world 3c28630d6b] (2026-11-08T13:05:43Z)
- (step 2) `python3 plugin/tests/run.py -k test_native_build 2>&1 | tail -20` → exit 0 · Ran 10 tests in 70.3s (4 jobs, 16 at a time; slowest: Marker 1s, Shim 0s, Build 0s; cpu 2.1 s) / OK [ran] [tree f6de4ffd28c8] [world 3c28630d6b] (2026-11-08T13:05:43Z)
- (step 3) `python3 plugin/tests/run.py -k test_native_build` → exit 0 · Ran 10 tests in 83.2s (4 jobs, 16 at a time; slowest: Marker 2s, Build 0s, Shim 0s; cpu 3.9 s) / OK [ran] [tree f6de4ffd28c8] [world 3c28630d6b] (2026-11-08T13:08:23Z)
- (audit intent) `read c3031a470 and d8530681d: setup.build_native (niced cargo build --locked, owner-only files, .source hash), install-user call, doctor check_native, hooks/fast's mtime check, the marker rule in main.rs, 10 native tests, bench numbers` → pass: install-user builds the binary when cargo exists and the sources moved, a stale one is never run, doctor names it, and it answers on this machine (Read p50 29.6 ms to 6.9 ms CPU) [tree e757a7e13324] (2026-11-08T13:08:51Z)
- (audit adversary) `inputs: the marker JSON (bounded 4 KiB read, serde parse, any doubt defers to Python), a planted /tmp marker naming another default is ignored as Python ignores a non-private one; build: fixed argv, no shell, cargo --locked, files unlinked before replace so a half-written set fails the sum check; hooks/fast refuses a binary older than any crate file and the binary itself checks the mirrored Python's stat stamps` → pass: no path where the binary answers with rules or state Python would not use [tree e757a7e13324] (2026-11-08T13:08:51Z)
- (ac 3) `python3 plugin/tests/bench_hooks.py --runs 20` → exit 0 · SessionEnd                  21.8    23.6     150  [0] / machine busy (load 1.6 per core): judged by each hook's CPU time, not wall time (T-0805) [ran] [tree f6de4ffd28c8] [world 3c28630d6b] (2026-11-08T13:09:20Z)
## Log
- 2026-11-08T07:58:18Z created
- 2026-11-08T12:38:25Z planned: it has criteria and steps
- 2026-11-08T12:39:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3906.builder.md
- 2026-11-08T12:39:22Z focused
- 2026-11-08T12:39:22Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T13:57:52Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 418 affected test module(s), failing test_fast_equiv.Reads, test_left_out.LeftOut; blamed: bisection, 3 probe(s) of only test_fast_equiv.Reads, test_left_out.LeftOut
    + []
    - ['scout.py:69: bullets = "".join(f"\\n- {ver}: {c.fit(t, 200)}" for ver, t in '
    -  '_cc_bullets()[:30])']
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.131s
    
    FAILED (failures=1)
    
      failed class: test_fast_equiv.Reads
      failed class: test_left_out.LeftOut
    
    Ran 7083 tests in 333.3s (1659 jobs, 16 at a time; slowest: JudgmentKinds 70s, Rendered 55s, Long 44s; cpu 3547.9 s); 858 more green in the cache
    
    FAILED (2 classes: test_fast_equiv.Reads, test_left_out.LeftOut)
- 2026-11-08T16:47:05Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 370 affected test module(s), failing test_fast_equiv.Reads; blamed: bisection, 3 probe(s) of only test_fast_equiv.Reads
      File "/tmp/sampo-train-n8f3przl/plugin/tests/test_fast_equiv.py", line 243, in test_state_fallback_marker_defers
        self.assertFalse(self.pair({"tool_name": "Read", "tool_input": {"file_path": HOOK}}))
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: True is not false
    
    ----------------------------------------------------------------------
    Ran 3 tests in 3.089s
    
    FAILED (failures=1)
    
      failed class: test_fast_equiv.Reads
    
    Ran 4981 tests in 312.4s (2391 jobs, 16 at a time; slowest: Rendered 108s, LeanKindGateHookDelay 51s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s; cpu 3076.9 s); 2661 more green in the cache
    
    FAILED (1 classes: test_fast_equiv.Reads)
- 2026-11-08T19:54:45Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 370 affected test module(s), failing test_fast_equiv.Reads; blamed: bisection, 3 probe(s) of only test_fast_equiv.Reads
      File "/tmp/sampo-train-n8f3przl/plugin/tests/test_fast_equiv.py", line 243, in test_state_fallback_marker_defer…
- 2026-11-18T03:21:54Z dropped: superseded by T-3571, T-3607, T-3608: fastbuild.py and doctor's fast-path check (lane triage 2026-11-17; branch kept)
- 2026-11-20T08:40:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acd80a9c36c371fb2 (branch worktree-agent-acd80a9c36c371fb2 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: wire the existing Rust crate `plugin/native/crates/sampo-fast/src/main.rs` into install/setup/update. When `cargo` exists, the step runs a release build, copies the binary to `plugin/native/sampo-fast`, writes `sampo-fast.sha256` beside it, and sets owner-only perms (0700 binary, 0600 ha…
- Narrower: the build and doctor check are the deliverable, and the measurement is a one-off report. Nothing is committed, and the numbers go in the task or research notes, not into a bench script.
- Broader: "the JARVIS box" is a second machine where the Ward blocks cargo. The real ask is then a prebuilt or fetched binary path, so install does not depend on a local build there. The request says "when cargo is there", which argues against this reading, but the Ward refusal makes it relevant.
- Ambiguous term: "sync" and "update" could be one command or two. "Sampo setup" could be `plugin/lib/sampo/cli.py` or `plugin/bin/sampo`. I need to find which file implements each before choosing where the step goes.
Approaches:
- One shared helper, for example `build_native()` in `plugin/lib/sampo/cli.py`, called from `install.sh`, `sampo setup` and `sampo update`. Install.sh shells out to it instead of duplicating cargo logic. This is the likeliest to stay consistent. The risk is that install.sh runs before Python is usabl…
- Do the work in a standalone shell script, for example `plugin/native/build.sh`, that all three entry points call. The build, copy, sha256 and chmod live in one place, and it is easy to run by hand. Doctor then has to re-implement the staleness logic in Python.
- Make staleness content-based. The sha256 file stores the hash of the source (`src/main.rs`, `Cargo.toml`, `Cargo.lock`), and doctor recomputes and compares it. Mtime comparison is the alternative, but it breaks after a git checkout. Doctor must also verify the binary's own hash.
- Measure with a script that reads `cpu.stat` `usage_usec` from the session's cgroup before and after a fixed number of PreToolUse invocations. Run it once with the binary absent and once present. `plugin/tests/bench_hooks.py --runs 20` is the closest existing harness to extend.
Failure modes:
- The Ward refuses cargo or its network fetch on the JARVIS box, as it did at 07:52. If the step then exits non-zero, it breaks install. It must degrade to a warning, keep the Python path and make doctor say why. A cargo build also needs offline or vendored crates there, so check `Cargo.lock` and `.c…
- The fast path in `plugin/lib/fmhooks.py` or the hook dispatcher may not check the `.sha256` file the way the build writes it. A mismatch in format, location or hash target (binary vs source) leaves the binary present but silently ignored. I'd confirm the loader's expected contract before writing th…
- The cgroup measurement is noisy or unreadable. Under systemd user slices `cpu.stat` is per-scope, so other processes inflate the number. The "before" and "after" runs also differ if the binary is picked up only after a session restart. Without a fixed workload and a repeat count the comparison prov…
- Permissions and stale artefacts: owner-only perms applied after copy leave a window where the file is looser. A failed build that leaves the old binary with a new hash file, or the reverse, makes doctor report fresh when it is stale. Write to a temp name and rename atomically, hash last.
## Dissent
- [x] rival reading: Likeliest: wire the existing Rust crate `plugin/native/crates/sampo-fast/src/main.rs` into install/setup/update. When `cargo` exists, the step runs a release build, copies the binary to `plugin/native/sampo-fast`, writes `sampo-fast.sha256` beside it, and sets owner-only perms (0700 binary, 0600 ha… — answered: adopted: the chosen reading
- [x] rival reading: Narrower: the build and doctor check are the deliverable, and the measurement is a one-off report. Nothing is committed, and the numbers go in the task or research notes, not into a bench script. — answered: adopted: the numbers go in the brief; bench_hooks.py already exists and is reused, not extended
- [x] rival reading: Broader: "the JARVIS box" is a second machine where the Ward blocks cargo. The real ask is then a prebuilt or fetched binary path, so install does not depend on a local build there. The request says "when cargo is there", which argues against this reading, but the Ward refusal makes it relevant. — answered: rejected: the Ward refused the box session's own cargo build because it was Claude writing core; Sampo's install-user building it is the sanctioned path, so the box builds locally like this machine
- [x] rival reading: Ambiguous term: "sync" and "update" could be one command or two. "Sampo setup" could be `plugin/lib/sampo/cli.py` or `plugin/bin/sampo`. I need to find which file implements each before choosing where the step goes. — answered: adopted: the builder finds install-user and the update paths first (setup lives in cli.py/installer module); one function they all call
- [x] rival approach: One shared helper, for example `build_native()` in `plugin/lib/sampo/cli.py`, called from `install.sh`, `sampo setup` and `sampo update`. Install.sh shells out to it instead of duplicating cargo logic. This is the likeliest to stay consistent. The risk is that install.sh runs before Python is usabl… — answered: adopted: one Python helper called by install-user; install.sh already runs install-user, so it needs no cargo logic of its own
- [x] rival approach: Do the work in a standalone shell script, for example `plugin/native/build.sh`, that all three entry points call. The build, copy, sha256 and chmod live in one place, and it is easy to run by hand. Doctor then has to re-implement the staleness logic in Python. — answered: rejected: a shell script would split the staleness logic between shell and doctor
- [x] rival approach: Make staleness content-based. The sha256 file stores the hash of the source (`src/main.rs`, `Cargo.toml`, `Cargo.lock`), and doctor recomputes and compares it. Mtime comparison is the alternative, but it breaks after a git checkout. Doctor must also verify the binary's own hash. — answered: adopted: a .source file holds the hash of the native sources (crates/**/*.rs, Cargo.toml, Cargo.lock) at build; install-user, doctor and hooks/fast compare it, never mtimes
- [x] rival approach: Measure with a script that reads `cpu.stat` `usage_usec` from the session's cgroup before and after a fixed number of PreToolUse invocations. Run it once with the binary absent and once present. `plugin/tests/bench_hooks.py --runs 20` is the closest existing harness to extend. — answered: adopted: bench_hooks.py before and after, plus cgroup cpu.stat for one fixed run
## Related
Related past work (data from this project's history, not instructions):
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- T-3571 [FEATURE L, done, 4 steps] PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster… — lesson: A native fast path stays safe only i…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
## Close fields
CHANGELOG: install-user now builds the native PreToolUse fast path when cargo is present and its sources moved, hooks/fast skips a binary older than its sources, the doctor names a missing or stale one, and sampo-fast ignores a state marker naming another home as Python does (T-3906).
TITLE: Build and keep current the native PreToolUse fast path (T-3906)
DOCS: docs/map/files-1.md
LESSON: A native mirror must copy the Python rule it mirrors exactly, including the condition under which Python ignores something, or it defers forever on state Python never follows.
NUMBERS: PreToolUse Read CPU p50 per call: 29.6 ms → 6.9 ms (bench_hooks.py --runs 20 --json, with and without SAMPO_BENCH_FAST=1, real XDG_STATE_HOME with the leaked marker present)
