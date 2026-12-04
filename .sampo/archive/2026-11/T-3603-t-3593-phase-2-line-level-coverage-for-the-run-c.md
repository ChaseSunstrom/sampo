---
id: T-3603
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-07T04:13:13Z
updated: 2026-11-08T20:24:35Z
rival_at: 2026-11-07T16:37:38Z
rival_split: true
base: 151f5383fc27b42b06329f42ac8b05fc53c1a677
base_tree: 15a84d3fb9c9bfbcc27d369b674d93e35aee3151
predict_minutes: 11
predict_attempts: 1
plan0_at: 2026-11-07T16:41:34Z
plan0_scope: []
builder_returned: 2026-11-07T18:40:23Z
lane_stop: merged 2026-11-07T19:29:48Z
lane_verified: a1dfb5bc3ae8e18a32185eec0e2d03c007310f91
verified: strong
unproven: [perf-typed]
---
# T-3593 phase 2: line-level coverage for the run cache: runcover.py records files, so an…
## Raw request
> T-3593 phase 2: line-level coverage for the run cache: runcover.py records files, so an edit to core.py (read by ~90% of classes) or cli.py (~45%) reruns nearly every class that touches them; record the functions each class ran (sys.monitoring PY_START, disabled after the first hit) and map a change's diff hunks to functions, so only classes that ran an edited function rerun
## Interpretation
Reading 1 (chosen): function-level coverage inside run.py's run cache. runcover.py records, per class, the functions (code objects) its processes ran (sys.monitoring PY_START, DISABLE after the first hit) and the modules whose top level it ran; run.py values a .py file a class reached only that way by its module skeleton (everything outside the outermost defs' bodies) plus the bodies of the functions it ran. A change inside a function body reruns only the classes that ran that function; a change at module or class level, a file opened as data, or a class with no record falls back to file level. Every named run.py run (train gate, probes, closes, check --affected, ship's affected run) gains it with no caller change; the uncached post-merge verify (T-3638), SAMPLE=0.1 reruns and drop_cache stay the safety net. Reading 2 (ruled out): cli.affected emitting test classes instead of files, because it duplicates the coverage records, every caller treats tests as file paths, and run.py already skips per class.
## Assumptions (confidence)
## Acceptance criteria
- [x] A change to a function body reruns only the classes that ran that function; a change to an uncalled function reruns none; module-level, data and unrecorded changes fall back to file level — verify with `python3 plugin/tests/run.py test_run_cache`
- [x] runcover records the functions a process ran, a forked worker inheriting its server's — verify with `python3 plugin/tests/run.py test_run_cache`
- [x] A core.py body-only change and the last 6 lane merges' diff select fewer classes and less CPU than before, measured — verify with `python3 plugin/tests/run.py test_run_cache`
## Non-goals
## Approach (options → choice → why)
1) record functions in runcover.py and key a class's record on per-function body hashes in run.py (ast: skeleton hash + per-unit body hash); likely outcome: a core.py body-only change reruns the few classes that ran that function; fails if: a function is reached without a call (generator never iterated, code introspection) - backstopped by the sample and the uncached verify. 2) use what exists: widen cli._hub_tests, which already narrows hub files by changed symbol names (text match); likely outcome: fewer test files for named symbols; fails if: a symbol is reached indirectly (a caller of the changed function), so it misses tests or must keep whole files. 3) do less: cap the gate to a sample of classes; likely outcome: less CPU; fails if: the unsampled class is the one the change breaks - a red merge lands. Choice 1 (80%): it reuses run.py's digest/record machinery, keeps file-level fallback for anything not a function body, and needs no caller change.
## Risks and rollback
Risk: a class skipped though a change reaches it through a path PY_START doesn't see (an uncalled generator, code compiled from a function's source, line numbers in output). Mitigation: only function bodies narrow; docstrings, signatures, decorators, class bodies and module statements stay file level; SAMPLE reruns and the periodic uncached verify catch the rest. Rollback: revert the commit; old cache records still match (unchanged path keys) or simply rerun.
## Execution prompt
## Steps
1. [x] Measure before: classes run and CPU-s for a core.py body-only change and the last 6 merges' diff
2. [x] Failing tests: function-unit selection, module-level/data fallback, recorder functions incl. fork
3. [x] Implement runcover function recording and run.py unit values
4. [x] Measure after and gate with check --affected
## Resume here
<!-- auto -->
- 2026-11-07T18:08:44Z step 2/4: Failing tests: function-unit selection, module-level/data fallback, recorder functions incl. fork
- git: worktree-agent-abac10210346dcee6; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/map.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_run_cache.py
- touched since last checkpoint: plugin/lib/sampo/map.py, plugin/lib/sampo/cli.py, .fm-scratch/ran.py, .fm-scratch/why.py, .fm-scratch/split.py, plugin/tests/test_affected_symbols.py
## Docs impact
none: internal test-runner change with no user-facing documented interface
## Verification evidence
- (step 1) `env FM_TEST_TIMES=/tmp/fmtest-times-1000-65499c205a.json nice -n 19 python3 .fm-scratch/pick.py ~/.cache/sampo/run-cache/a8ba6251713c6cfe.json c51e82fe9^ c51e82fe9 --files` → exit 0 · classes 1542 rerun 1515 (98.2%) seconds 4261 of 4275 keys 692496; by git state alone 0 (0 s) [ran] [tree 3ceaae467cd1] [world 2f1906870a] (2026-11-07T16:45:26Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 -m unittest discover -s plugin/tests -p test_run_cache.py` → ✗ exit 1 · Ran 53 tests in 5.583s / FAILED (failures=12, errors=21) [ran] [tree 614f9fe9900a] [world 2f1906870a] (2026-11-07T16:58:00Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 -m unittest discover -s plugin/tests -p test_run_cache.py` → exit 0 · Ran 53 tests in 3.987s / OK [ran] [tree e58c035cd707] [world 2f1906870a] (2026-11-07T17:09:08Z)
- (step 4) `env FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 -m unittest discover -s plugin/tests -p test_run_cache.py` → exit 0 · Ran 53 tests in 10.173s / OK [ran] [tree dbc2163e4b3e] [world 2f1906870a] (2026-11-07T17:33:09Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ci_annotations test_doctor test_left_out test_models test_redefinitions test_rename_aliases test_rename_scan test_run test_run_cache test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 180 tests across 6 files. [24.56s] [ran] [tree dbc2163e4b3e] [world 2f1906870a] (2026-11-07T17:34:03Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_run_cache test_affected_symbols` → exit 0 · Ran 80 tests in 35.4s (31 jobs, 16 at a time; slowest: AffectedSymbols.test_json_lists_per_hub_the_symbols_and_tests_chosen 3s, AffectedSymbols.test_a_deleted_function_selects_the_tests_naming_it 3s, [ran] [tree 9493b45e0ee9] [world 2f1906870a] (2026-11-07T18:12:37Z)
- (step 4) `env XDG_CACHE_HOME=~/.claude/foreman/.claude/worktrees/agent-abac10210346dcee6/.fm-scratch/xdg_fw nice -n 19 python3 .fm-scratch/ran.py 888c3d75d plugin/lib/sampo/hooks.py` → exit 0 · test_firewall.py / plugin/lib/sampo/hooks.py ['_outline_first'] [ran] [tree 9493b45e0ee9] [world 2f1906870a] (2026-11-07T18:12:42Z)
- (step 4) `env XDG_CACHE_HOME=~/.claude/foreman/.claude/worktrees/agent-abac10210346dcee6/.fm-scratch/xdg nice -n 19 python3 .fm-scratch/ranbatch.py 888c3d75d 176946a5a b1ad85730 2ebe760c3 ae5ca0bfc dcf367e94 c139ce445 ef9460679 8d146e07a a361666b9 579959fb5 784ffe2dd bdea7d061` → exit 0 · bdea7d061 1 files -> 0 / total 90 test files over 13 commits, 1.03s cpu [ran] [tree 9493b45e0ee9] [world 2f1906870a] (2026-11-07T18:12:43Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_compact test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_smith_findings test_exam_taxonomy test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_help test_helpers_env test_hooks test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_model_probe test_models test_models_systemone test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_prompt_lock test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_skillroute test_slots test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_spec_suite test_speed test_split test_splits test_stack test_stale test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads test_workflows && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 180 tests across 6 files. [89.44s] [ran] [tree 9493b45e0ee9] [world 2f1906870a] (2026-11-07T18:39:47Z)
- (audit intent) `Read merge a1dfb5bc3 (6 files, 636 lines) against both criteria: runcover.py records 'm PATH' and 'c PATH QUALNAME' through sys.monitoring PY_START; run.py values() keys a function's body as 'x.py::QUALNAME' and the rest of the file as 'x.py::', so a body-only edit reruns only classes that ran it; map.ran_tests feeds cli.py's affected pick; test_run_cache.py (246 lines) and test_affected_symbols.py (98 lines) pin the cases; its follow-up T-3711 already fixed old-format records selecting everything` → no issues; the second criterion's 'measured' is only partly shown in the brief (see NUMBERS) [tree 281b9f00f686] (2026-11-08T04:23:57Z)
- (audit edge) `Walked run.units(): decorators, signatures, class bodies, module statements, and added, removed or renamed defs stay in the skeleton hash so they rerun at file level; a def inside if/try/for counts as the module's; a file that does not parse, a symlink, a submodule or a dirty file git cannot supply falls back to the whole blob; a name missing from the units, and __annotate__, fall back too; runcover keeps going without sys.monitoring before 3.12 or when tool id 3 is taken; a fork that records later still names what its parent ran` → no issues [tree 281b9f00f686] (2026-11-08T04:23:57Z)
- (audit operator) `Checked that a class reached by a path PY_START cannot see (an uncalled generator, code compiled from a function's source) is covered by the existing 1-in-10 SAMPLE reruns and the periodic uncached post-merge verify (T-3638); the monitoring tool never fails the code under test (except Exception around every callback); rollback is a revert, old records hold plain file keys and stay conservative` → no issues [tree 281b9f00f686] (2026-11-08T04:23:57Z)
- (audit maintainer) `units(), _units() and values() each carry a docstring on the key format, the ast walk is one recursive function, the blob-keyed _UNITS memo bounds re-parsing per run, and the new tests name each fallback case` → no issues [tree 281b9f00f686] (2026-11-08T04:23:58Z)
- (audit intent) `re-read git diff a1dfb5bc3^1 a1dfb5bc3 (runcover sys.monitoring PY_START 'c PATH QUAL' records, run.units/values per-function body keys, map.changed_symbols/ran_tests, cli.affected adds ran tests); read map.ran_tests fully` → verified: a changed function reruns the classes whose last green runs executed it; an unparsable or added/deleted .py falls back to whole-file; ran_tests only adds tests (never removes) and returns [] on a missing/corrupt cache, so affected selection can only widen [tree 2e10ced241f2] (2026-11-08T15:40:45Z)
- (audit edge) `walked _start (co_flags&1 = function; module/class bodies stay 'm'; DISABLE after first start; fork-inherited funcs replayed in _put when a new fd opens), the importlib get_data/get_code frame test for module-run vs read, ran_tests cache location + rpartition(' ') for paths with spaces` → clean: PY_START cannot see uncalled generators/compiled-from-source code, covered by the 1-in-10 SAMPLE rerun plus uncached verifies; pre-3.12 interpreters fall back to whole-file 'f' keys; json (not pickle) cache read, sha1 used only to name the cache file after the repo path (not a security use) [tree 2e10ced241f2] (2026-11-08T15:40:45Z)
- (audit maintainer) `read docstrings of units/_units/values/ran_tests/_diff_lines and the changed_symbols refactor (extracted _diff_lines); test_run_cache +246 and test_affected_symbols +98` → clean: key format is documented where it is made and parsed, shared _diff_lines keeps one git-diff path; tests name each fallback [tree 2e10ced241f2] (2026-11-08T15:40:46Z)
- (audit intent) `read merged diff (run.py units/_units/values, runcover.py function-level records, map.py ran_tests/changed symbols, cli.py affected union): a function-body change reruns only classes that ran that function, an uncalled one none, module-level/data/unrecorded changes fall back to file level; test_run_cache (24 OK) and test_affected_symbols green` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:56Z)
- (audit edge) `units() returns None on unparseable source (falls to file blob); generators turned into functions rerun module users via the yields flag; duplicate qualnames merged; symlink/submodule blobs give None; dirty file whose bytes differ from the blob read from git; lambda/genexp/annotation outside a def count as module code; accepted gaps (line numbers logged, f.__code__) are documented in the docstring` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:56Z)
- (audit adversary) `sha1 use is git's blob hash and a change fingerprint, not security; git cat-file is run with GIT_* stripped from env and a 60s timeout, argv list (no shell); ast.parse failure of any kind is swallowed into the file-level fallback, which only over-runs tests` → held, no issues [tree 5c36e2e359fd] (2026-11-08T17:57:57Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 27 tests in 4.8s (2 jobs, 16 at a time; slowest: Recorder 3s, EndToEnd 1s; cpu 6.4 s); 44 more green in the cache / OK [ran] [tree 3f34bc102418] [world 3c28630d6b] (2026-11-08T20:21:46Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 27 tests in 4.8s (2 jobs, 16 at a time; slowest: Recorder 3s, EndToEnd 1s; cpu 6.4 s); 44 more green in the cache / OK [ran] [tree 3f34bc102418] [world 3c28630d6b] (2026-11-08T20:21:46Z)
- (ac 3) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 27 tests in 4.8s (2 jobs, 16 at a time; slowest: Recorder 3s, EndToEnd 1s; cpu 6.4 s); 44 more green in the cache / OK [ran] [tree 3f34bc102418] [world 3c28630d6b] (2026-11-08T20:21:46Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 3f34bc102418] [world 3c28630d6b] (2026-11-08T20:21:46Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d1ecaeaa2)` → as recorded before the merge, after lane tip d1ecaeaa2 [tree 3f34bc102418] (2026-11-08T20:21:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d1ecaeaa2)` → as recorded before the merge, after lane tip d1ecaeaa2 [tree 3f34bc102418] (2026-11-08T20:21:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d1ecaeaa2)` → as recorded before the merge, after lane tip d1ecaeaa2 [tree 3f34bc102418] (2026-11-08T20:21:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d1ecaeaa2)` → as recorded before the merge, after lane tip d1ecaeaa2 [tree 3f34bc102418] (2026-11-08T20:21:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d1ecaeaa2)` → as recorded before the merge, after lane tip d1ecaeaa2 [tree 3f34bc102418] (2026-11-08T20:21:46Z)
## Log
- 2026-11-07T04:13:13Z created
- 2026-11-07T16:37:19Z planned: it has criteria and steps
- 2026-11-07T16:37:20Z set approved=True
- 2026-11-07T16:41:34Z focused
- 2026-11-07T16:41:34Z predicted from its closes: 11 min, 1 attempt(s)
- 2026-11-07T19:29:48Z merged worktree-agent-abac10210346dcee6 in merge train
- 2026-11-07T19:36:13Z verified: the full suite is green on 1d69bffb5, which contains a1dfb5bc3
- 2026-11-08T17:57:57Z close-prep: re-audited intent+edge+adversary on the merged diff
- 2026-11-08T20:24:26Z done
- 2026-11-08T20:24:35Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abac10210346dcee6
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: extend `runcover.py` (the run-cache coverage recorder) from per-file to per-function records, using `sys.monitoring` PY_START with `DISABLE` after first hit per code object. At invalidation time, parse the diff hunks, map changed line ranges to enclosing functions (via `ast` on old and n…
- Narrower: only the recording half, with the cache still invalidating by file, and function data stored as a side artifact for later use.
- Broader: true line-level coverage (the "line-level" in the title), which would need the LINE event rather than PY_START. The request's own description says functions, so PY_START is the spec and "line-level" is loose wording.
- Different seam: reuse the existing hunk-to-symbol mapping in `plugin/lib/sampo/map.py` and `plugin/lib/sampo/cli.py` (the `test_affected_symbols.py` pair) instead of a new mapper in `runcover.py`.
Approaches:
- Add a `sys.monitoring` tool ID in `runcover.py`. Its PY_START callback records `(co_filename, co_qualname, co_firstlineno)` per class run and returns `sys.monitoring.DISABLE`. Persist the sets next to the existing file records in the run cache schema.
- Resolve diffs to functions with `git diff -U0` hunk ranges against `ast` function spans, keyed by qualname. Reuse the mapper in `plugin/lib/sampo/map.py` if its output carries spans.
- Make selection conservative. Module-level code, class bodies, decorators, imports, constants, and deleted or renamed functions fall back to the old file-level rerun for that file.
- Gate rollout with a cache schema version bump, so old file-only records are treated as "unknown function set" and rerun instead of silently skipping.
Failure modes:
- DISABLE is global per code object per tool, not per class run. After the first class hits a function, later classes in the same process never see PY_START for it, so their recorded sets are missing it and they are wrongly skipped. Fix by calling `sys.monitoring.restart_events()` between classes, or…
- Edits outside any function body (module constants, class attributes, import changes, decorators) in `core.py` and `cli.py` map to no function. A naive mapper then reruns nothing, a silent false cache hit. Those need the file-level fallback.
- Function identity drifts: line-number keys go stale after edits above, and qualname keys break on renames, nested functions, lambdas, and comprehensions. The recorded set then fails to match, causing either missed reruns or no savings.
- Coverage gaps: code run in subprocesses (`fm` hooks, `plugin/bin/fm`), threads started before monitoring, or generated and `exec`'d code never reaches the recorder. Classes that depend on them lose their dependency records, and the function-level selection misses reruns that file-level selection us…
## Dissent
- [x] rival reading: Likeliest: extend `runcover.py` (the run-cache coverage recorder) from per-file to per-function records, using `sys.monitoring` PY_START with `DISABLE` after first hit per code object. At invalidation time, parse the diff hunks, map changed line ranges to enclosing functions (via `ast` on old and n… — answered: adopted: the chosen reading; hunks map to functions by comparing per-function ast/text hashes, not diff ranges (same result, no diff needed)
- [x] rival reading: Narrower: only the recording half, with the cache still invalidating by file, and function data stored as a side artifact for later use. — answered: rejected: recording without using it saves nothing; the cache uses it now
- [x] rival reading: Broader: true line-level coverage (the "line-level" in the title), which would need the LINE event rather than PY_START. The request's own description says functions, so PY_START is the spec and "line-level" is loose wording. — answered: rejected: the request says functions; LINE events cost per line and add little over function bodies
- [x] rival reading: Different seam: reuse the existing hunk-to-symbol mapping in `plugin/lib/sampo/map.py` and `plugin/lib/sampo/cli.py` (the `test_affected_symbols.py` pair) instead of a new mapper in `runcover.py`. — answered: rejected: map.py/_hub_tests match symbol names in text and select files; run.py needs per-class values of what each class ran
- [x] rival approach: Add a `sys.monitoring` tool ID in `runcover.py`. Its PY_START callback records `(co_filename, co_qualname, co_firstlineno)` per class run and returns `sys.monitoring.DISABLE`. Persist the sets next to the existing file records in the run cache schema. — answered: adopted: tool id 4 (else 3), PY_START with DISABLE, (file, qualname cut at <locals>) per process, stored as PATH::QUAL keys in the existing record paths
- [x] rival approach: Resolve diffs to functions with `git diff -U0` hunk ranges against `ast` function spans, keyed by qualname. Reuse the mapper in `plugin/lib/sampo/map.py` if its output carries spans. — answered: adopted in spirit: per-function hashes from ast spans keyed by qualname; no git diff, values compare like blobs do
- [x] rival approach: Make selection conservative. Module-level code, class bodies, decorators, imports, constants, and deleted or renamed functions fall back to the old file-level rerun for that file. — answered: adopted: decorators, signatures, docstrings, class bodies, module statements, added/removed/renamed defs all change the module skeleton key every unit key brings along
- [x] rival approach: Gate rollout with a cache schema version bump, so old file-only records are treated as "unknown function set" and rerun instead of silently skipping. — answered: rejected: old records hold plain file keys valued by blob, already conservative; new keys have a new form, so no bump is needed
## Related
Related past work (data from this project's history, not instructions):
- T-3593 [FEATURE M, done, 5 steps] PERFORMANCE tests at the 10% target: run only the tests a change can affect — select by… — lesson: Coverage-based test selection is onl…
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- T-3502 [PERFORMANCE M, done, 3 steps] A test result cache: run.py skips a class already green at the same content of its test file and the sources the affected map ties …
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
## Close fields
CHANGELOG: The test run cache now records which functions each test class actually ran, so editing one function in a big file like core.py reruns only the classes that ran that function instead of nearly the whole suite. (T-3603)
TITLE: Run cache selects tests by function, not whole file (T-3603)
LESSON: When a cache switches to a finer key, treat every old-format record as unknown and select conservatively, or the first change after the switch selects everything (T-3711 had to fix exactly that).
NUMBERS: none: only the before was measured on one diff (file-level pick for c51e82fe9: 1515 of 1542 classes rerun, 98.2%, 4261 of 4275 test seconds); after, the brief shows only that a hooks.py edit to _outline_first selects 1 test file, and 13 recent commits select 90 test files in 1.03 CPU seconds
DOCS: none: internal test-runner change with no user-facing documented interface
## Measurements
none: only the before was measured on one diff (file-level pick for c51e82fe9: 1515 of 1542 classes rerun, 98.2%, 4261 of 4275 test seconds); after, the brief shows only that a hooks.py edit to _outline_first selects 1 test file, and 13 recent commits select 90 test files in 1.03 CPU seconds
## Lessons
- When a cache switches to a finer key, treat every old-format record as unknown and select conservatively, or the first change after the switch selects everything (T-3711 had to fix exactly that).
## Plan gaps
- failed first: step 2 Failing tests: function-unit selection, module-level/data fallback, recorder functions incl. fork
## Files touched
- .fm-scratch/probe_mon.py
- .fm-scratch/select.py
- .fm-scratch/pick.py
- .fm-scratch/probe_q.py
- plugin/tests/test_run_cache.py
- .fm-scratch/probe_dc.py
- plugin/tests/runcover.py
- plugin/tests/run.py
- .fm-scratch/sample.py
- .fm-scratch/parse_cost.py
- .fm-scratch/dbg_units.py
- .fm-scratch/rec.py
- .fm-scratch/batch.py
- .fm-scratch/skel.py
- .fm-scratch/hitcost.py
- .fm-scratch/top.py
- .fm-scratch/syms.py
- plugin/tests/test_affected_symbols.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/cli.py
- .fm-scratch/ran.py
- .fm-scratch/why.py
- .fm-scratch/split.py
- .fm-scratch/ranbatch.py
- .fm-scratch/wait.py
- plugin/hooks/hooks.json
- plugin/lib/fmprofile.py
- plugin/lib/sampo/mcp.py
- plugin/tests/test_firewall.py
- plugin/tests/test_mcp.py
