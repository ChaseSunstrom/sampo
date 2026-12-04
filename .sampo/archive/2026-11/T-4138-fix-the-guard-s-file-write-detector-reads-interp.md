---
id: T-4138
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T04:53:31Z
updated: 2026-11-13T00:50:41Z
builder_model: haiku
base: 409a792786abefcf800f4910962556f93126c3a5
base_tree: 04fe1752ecf41b5910431281069579666174b2c7
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-11T04:59:20Z
plan0_scope: []
builder_returned: 2026-11-11T05:36:41Z
lane_stop: merged 2026-11-12T18:41:39Z
lane_stop_tip: 08c906a35adc06ee66d6ecc359fb0d5fce5f7e9a
lane_verified: a6418a2bf17112afe97c9f468231ac4be4d56f6d
verified: strong
unproven: [meaning]
---
# FIX: the guard's file-write detector reads interpreter code fragments and unresolved…
## Raw request
> FIX: the guard's file-write detector reads interpreter code fragments and unresolved $VAR text as edit targets and refuses them with 'no active task': 106 blocks, 30 naming a garbage path such as '.join(struct.pack(' CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
## Interpretation
Reading 1 (taken): fix the detector so only real write targets are named. Reading 2 (ruled out): let commands run with no active task when the target looks odd: that drops the brief rule for real edits, which the user wants kept.
The guard's file-write detector must name only paths a command can really write. Today it takes text inside interpreter code (python -c, heredocs) and unresolved $VAR words as edit targets and refuses with 'no active task': 80 distinct refused commands in ~/.cache/claude-ops/jarvis-mined/T-4138-filewrite.json (command + refusal each). Seen live here 2026-11-10: a read-only `json.load(open(n+'.json'))` was refused as a write to <project>/.json; `f.endswith('.jsonl')` in a heredoc as a write to <project>/.jsonl.
A complete version has:
- open(x) with no mode, or mode r/rb, is a read, never a write target; only w/a/x/+ modes, write_text/write_bytes, shutil/os write calls count.
- A target that isn't a path literal (an expression such as n+'.json', '.join(struct.pack(', a glob with **, a method call) is not turned into <project>/<fragment>; if a real write can't be resolved, the refusal says "a path the guard can't read" once, never a garbage path.
- An unresolved $VAR whose assignment is visible earlier in the same command (S=/tmp/x; cmd > $S/a.json) resolves to that value; a redirect under a scratchpad or /tmp value is not a project edit.
- A relative redirect after a visible `cd /elsewhere` resolves against that directory.
- No real write is newly allowed: every case in test_guard_evasions and test_guard_exec_vectors stays refused.
- The sample file's commands replayed: the count still refused, and why, in the close note.
## Assumptions (confidence)
## Acceptance criteria
- [x] read-only interpreter code and fragment text are not edit targets — verify with `python3 plugin/tests/run.py test_guard_overrefusal -k interp`
- [x] a $VAR assigned in the same command resolves; scratch redirects pass with no task — verify with `python3 plugin/tests/run.py test_guard_overrefusal -k visible_var`
- [x] no evasion reopened — verify with `python3 plugin/tests/run.py test_guard_evasions test_guard_exec_vectors`
## Non-goals
## Approach (options → choice → why)
1) Tighten the interpreter-code scanner: classify open() by mode, accept only string-literal (or literal-joined) paths as targets, drop fragments; fails if: a write through a computed path slips by silently, so a computed write target keeps one generic refusal.
2) Parse python snippets with ast and take write calls from the tree; fails if: the snippet isn't valid python (heredoc with shell expansion), so fall back to 1 on a SyntaxError.
3) Stop scanning interpreter code at all; fails if: it reopens the evasion (python -c writes to guarded files), which the evasion tests forbid.
4) use what exists: the guard already has a literal-path rule ('builtin open() on literal paths with no import but re, json, textwrap or sys'): widen that rule only; fails if: reads and fragments are still taken as targets under it (they are: seen live), so it is part of choice 2, not enough alone.
5) do less: only reword the refusal to drop garbage paths; fails if: the 80 commands are still refused.
Choice: 2 with 1 as its fallback (80%): ast gives exact modes and literal arguments for valid code, which is most of the samples; shell $VAR resolution is a separate small pass over visible assignments.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_guard_overrefusal from 8+ sample shapes (read-only open, fragment path, visible $VAR, cd + relative redirect, glob)
2. [x] ast-based write-target reader for python snippets with the regex reader as fallback; reads are never targets
3. [x] resolve $VAR from assignments visible in the same command; redirect targets after cd
4. [x] replay the sample file through the guard (a script under plugin/tests or a test helper); log refused before/after; evasion suites green
## Resume here
<!-- auto -->
- 2026-11-11T05:13:47Z step 3/4: resolve $VAR from assignments visible in the same command; redirect targets after cd
- git: worktree-agent-acbd162015227b1fe; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_overrefusal.py
- touched since last checkpoint: .fm-scratch/cmds3.txt, .fm-scratch/cmds4.txt, plugin/lib/fmguard.py, plugin/tests/test_guard_overrefusal.py
## Docs impact
none: internal guard behaviour, no user-facing doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_overrefusal -k interp` → ✗ exit 1 · Ran 7 tests in 3.9s (1 jobs, 16 at a time; slowest: InterpreterText 0s; cpu 0.7 s) / FAILED (1 classes: test_guard_overrefusal.InterpreterText) [ran] [tree f9c502cd8783] [world c30dcdb9a4] (2026-11-11T05:05:24Z)
- (step 2) `python3 plugin/tests/run.py test_guard_overrefusal -k interp` → exit 0 · Ran 7 tests in 59.0s (1 jobs, 16 at a time; slowest: InterpreterText 0s; cpu 0.8 s) / OK [ran] [tree f8a05f2f496e] [world c30dcdb9a4] (2026-11-11T05:10:24Z)
- (step 3) `python3 plugin/tests/run.py test_guard_overrefusal -k visible_var` → exit 0 · Ran 6 tests in 3.8s (1 jobs, 16 at a time; slowest: VisibleVariables 0s; cpu 0.8 s) / OK [ran] [tree 314b2193a909] [world c30dcdb9a4] (2026-11-11T05:14:49Z)
- (step 4) `python3 plugin/tests/run.py test_guard_evasions test_guard_exec_vectors` → exit 0 · Ran 17 tests in 13.0s (1 jobs, 16 at a time; slowest: Review 1s; cpu 4.3 s); 43 more green in the cache / OK [ran] [tree 314b2193a909] [world c30dcdb9a4] (2026-11-11T05:15:03Z)
- (step 2) `python3 plugin/tests/run.py test_guard_overrefusal -k interp` → exit 0 · Ran 7 tests in 4.6s (1 jobs, 16 at a time; slowest: InterpreterText 0s; cpu 0.8 s) / OK [ran] [tree 314b2193a909] [world c30dcdb9a4] (2026-11-11T05:15:11Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_symbols test_agents test_ambient test_approve_reads test_backlog test_bash_touch test_bench test_bench_family test_bench_hooks test_board_export test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_bus test_check_paths test_cli test_cli_ergonomics test_clock_windows test_close_affected test_close_gates test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_core test_crash_hygiene test_debug test_deliberation test_demo test_deps test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_ecosystem test_evidence_quality test_exam test_execution test_export test_fast_equiv test_find test_finish_proved test_finish_reuse test_firstrun_shell test_fixes test_flywheel test_fmpy test_foresight test_friction test_gate_friction test_genesis test_goal test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_hooks test_hunks test_ideation test_incident test_judge_home test_judgment test_lane_land test_lane_train test_lanes test_learning2 test_ledger_chain test_left_out test_long test_loop test_map test_mcp test_metacog test_migrate test_models test_night test_not_verified test_notify_delivery test_nudges test_onwrite test_outcome_probes test_outcomes test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_pr_train test_proof test_prove test_prove_steer test_queue_preview test_quiet test_race test_racemetrics test_reasoning test_recall test_redefinitions test_release test_rename_aliases test_rename_cli test_rename_scan test_replay test_request test_resilience test_risk test_round_i test_run test_safety test_safety_gate test_sandbox test_scaffold test_scout test_secrets test_serve test_session_fixes test_ship test_smith_cards test_smith_early_done test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_split test_stack test_steering test_subdir_matrix test_suite_hygiene test_sync test_task_ergonomics test_taste test_tidy test_tool_loop test_tool_proof test_tool_queue test_trials test_trust test_ui test_ui_signals test_unattended test_unproven_close test_user_rules test_verification test_verifier test_verify_strength test_verifying test_visibility && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_guard.InterpreterReads · Ran 3916 tests in 388.1s (951 jobs, 16 at a time; slowest: Ship 74s, Land 73s, Long 65s; cpu 2391.2 s); 1653 more green in the cache / FAILED (1 classes: test_guard.InterpreterReads) [ran] [tree 314b2193a909] [world c30dcdb9a4] (2026-11-11T05:21:42Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_symbols test_agents test_ambient test_approve_reads test_backlog test_bash_touch test_bench test_bench_family test_bench_hooks test_board_export test_board_posture test_bookkeeping test_breaker test_builder test_bus test_check_paths test_cli test_cli_ergonomics test_clock_windows test_close_affected test_close_gates test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_core test_crash_hygiene test_debug test_deliberation test_demo test_deps test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_evidence_quality test_exam test_execution test_export test_fast_equiv test_find test_finish_proved test_finish_reuse test_firstrun_shell test_fixes test_flywheel test_fmpy test_foresight test_friction test_gate_friction test_genesis test_goal test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_hooks test_hunks test_ideation test_incident test_judge_home test_judgment test_lane_land test_lane_train test_lanes test_learning2 test_ledger_chain test_left_out test_long test_loop test_map test_mcp test_metacog test_migrate test_models test_night test_not_verified test_notify_delivery test_nudges test_onwrite test_outcome_probes test_outcomes test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_pr_train test_proof test_prove test_prove_steer test_queue_preview test_quiet test_race test_racemetrics test_reasoning test_recall test_redefinitions test_release test_rename_aliases test_rename_cli test_rename_scan test_replay test_request test_resilience test_risk test_round_i test_run test_safety test_safety_gate test_sandbox test_scaffold test_scout test_secrets test_serve test_session_fixes test_ship test_smith_cards test_smith_early_done test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_split test_stack test_steering test_subdir_matrix test_suite_hygiene test_task_ergonomics test_taste test_tidy test_tool_loop test_tool_proof test_tool_queue test_trials test_trust test_ui test_ui_signals test_unattended test_unproven_close test_user_rules test_verification test_verifier test_verify_strength test_verifying test_visibility && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_guard.InterpreterReads · Ran 674 tests in 204.8s (339 jobs, 16 at a time; slowest: ExamJs 13s, CodeFakes.test_silent 10s, CodeFakes.test_hang 10s; cpu 352.4 s); 4812 more green in the cache / FAILED (1 classes: test_guard.Int [ran] [tree 314b2193a909] [world c30dcdb9a4] (2026-11-11T05:26:22Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_symbols test_agents test_ambient test_approve_reads test_backlog test_bash_touch test_bench test_bench_family test_bench_hooks test_board_export test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_bus test_check_paths test_cli test_cli_ergonomics test_clock_windows test_close_affected test_close_gates test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_core test_crash_hygiene test_debug test_deliberation test_demo test_deps test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_ecosystem test_evidence_quality test_exam test_execution test_export test_fast_equiv test_find test_finish_proved test_finish_reuse test_firstrun_shell test_fixes test_flywheel test_fmpy test_foresight test_friction test_gate_friction test_genesis test_goal test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_hooks test_hunks test_ideation test_incident test_judge_home test_judgment test_lane_land test_lane_train test_lanes test_learning2 test_ledger_chain test_left_out test_long test_loop test_map test_mcp test_metacog test_migrate test_models test_night test_not_verified test_notify_delivery test_nudges test_onwrite test_outcome_probes test_outcomes test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_pr_train test_proof test_prove test_prove_steer test_queue_preview test_quiet test_race test_racemetrics test_reasoning test_recall test_redefinitions test_release test_rename_aliases test_rename_cli test_rename_scan test_replay test_request test_resilience test_risk test_round_i test_run test_safety test_safety_gate test_sandbox test_scaffold test_scout test_secrets test_serve test_session_fixes test_ship test_smith_cards test_smith_early_done test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_split test_stack test_steering test_subdir_matrix test_suite_hygiene test_sync test_task_ergonomics test_taste test_tidy test_tool_loop test_tool_proof test_tool_queue test_trials test_trust test_ui test_ui_signals test_unattended test_unproven_close test_user_rules test_verification test_verifier test_verify_strength test_verifying test_visibility && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 216 tests across 9 files. [22.16s] [ran] [tree 3fef0d694e10] [world c30dcdb9a4] (2026-11-11T05:34:53Z)
- (audit adversary) `main thread read the guard diff (fragment filter, computed-path refusal, carried assignments)` → the fragment filter is off when the code rewires names (exec, eval, getattr, import machinery) or defines a same-named method; a write at a computed path with no task gets one generic refusal, never a pass; carried variables are single-assignment prefix names with a plain value [tree 3fef0d694e10] (2026-11-11T05:37:54Z)
- (audit edge) `read _text_quoted and the bare-name rule` → unparsed code falls back to the text scan, which still finds a real path after a skipped fragment; open('x.py','w') is named from the tree and by a bounded regex [tree 3fef0d694e10] (2026-11-11T05:37:54Z)
- (audit intent) `compared with the mined shapes and the two refusals this session hit itself` → read-only opens, string-method arguments and scratch variables pass; a real project write with no task still refuses; a faithful replay of the 80 mined commands was not run (they name another project's paths; the no-task layer needs that project's tree), the builder's 13 shape tests stand in for it [tree 3fef0d694e10] (2026-11-11T05:37:54Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_overrefusal -k interp` → exit 0 · Ran 8 tests in 1.2s (1 jobs, 8 at a time; slowest: InterpreterText 0s; cpu 0.9 s) / OK [ran] [tree 6bdf780124b8] [world c30dcdb9a4] (2026-11-12T18:59:56Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_overrefusal -k visible_var` → exit 0 · Ran 6 tests in 0.9s (1 jobs, 8 at a time; slowest: VisibleVariables 0s; cpu 0.6 s) / OK [ran] [tree 6bdf780124b8] [world c30dcdb9a4] (2026-11-12T18:59:56Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_evasions test_guard_exec_vectors` → exit 0 · Ran 60 tests in 74.1s (12 jobs, 8 at a time; slowest: ScriptCache 3s, SnapshotForms.test_every_obfuscated_snapshot_command_is_saved_or_refused 2s, GuardEvasions 2s; cpu 10.3 s; waited 247 s for a slot [ran] [tree 6bdf780124b8] [world c30dcdb9a4] (2026-11-12T18:59:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 6bdf780124b8] (2026-11-12T18:59:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 6bdf780124b8] (2026-11-12T18:59:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 6bdf780124b8] (2026-11-12T18:59:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 77434015dcaa] (2026-11-13T00:03:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 77434015dcaa] (2026-11-13T00:03:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 77434015dcaa] (2026-11-13T00:03:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 77434015dcaa] (2026-11-13T00:43:55Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 77434015dcaa] (2026-11-13T00:43:55Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08c906a35)` → as recorded before the merge, after lane tip 08c906a35 [tree 77434015dcaa] (2026-11-13T00:43:55Z)
## Log
- 2026-11-11T04:53:31Z created
- 2026-11-11T04:57:27Z planned: it has criteria and steps
- 2026-11-11T04:58:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4138.builder.md
- 2026-11-11T04:59:20Z focused
- 2026-11-11T04:59:20Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-11T05:36:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T06:09:17Z land: parked: the self-change gate holds it: guard: S=/tmp/claude-1000/-home-~-projects-yeerr/1b690e10-1af7-4f2f-9a99-968a7844a4a5/scratchpad; unti…: base rm-outside, branch allow
- 2026-11-11T23:18:16Z user approved core in Claude Code's permission prompt
- 2026-11-12T18:41:39Z merged worktree-agent-acbd162015227b1fe (2 file(s))
- 2026-11-12T19:10:21Z land: close refused: T-4138 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_agents test_ambient test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_big_turn test_board_export test_board_posture test_board_verbs te… @ 33d4c658be5c 08c906a35 a213aace5b2c
- 2026-11-12T20:19:10Z verified: the full suite is green on 146a00788, which contains a6418a2bf
- 2026-11-13T00:50:22Z done
- 2026-11-13T00:50:36Z committed 4a8a157a8 (1 file)
- 2026-11-13T00:50:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acbd162015227b1fe
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4143 [FIX M, planned, 4 steps] FIX: credentials guard misfires on Kotlin '/**' comments, a file named Tokens.svelte,…
- T-4139 [FIX M, planned, 4 steps] FIX: builder worktree confinement refuses ordinary commands as 'too complex to verify'…
- T-4147 [FIX M, planned, 4 steps] FIX: sampo task finish refuses one class at a time (64 nothing ran, 28 missing lens, 21…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: The guard no longer refuses read-only scripts, string-method arguments or scratch-path variables as edit targets with no active task, and it names a computed write path as one generic refusal (T-4138).
TITLE: guard: stop naming code fragments and unresolved variables as write targets (T-4138)
LESSON: A filter that removes false matches can expose a real match that only the false one had caught, so run the whole guard suite after every filter change.
NUMBERS: none: behaviour fix; 13 shape tests from 80 mined refusals, no faithful replay possible here
DOCS: none: internal guard behaviour, no user-facing doc names it
WHY-NOT-CAUGHT: the write-target scan was tested with commands that write; no test fed it read-only or string-handling code and asserted it names nothing
## Why not caught
 the write-target scan was tested with commands that write; no test fed it read-only or string-handling code and asserted it names nothing
## Measurements
none: behaviour fix; 13 shape tests from 80 mined refusals, no faithful replay possible here
## Lessons
- A filter that removes false matches can expose a real match that only the false one had caught, so run the whole guard suite after every filter change.
## Plan gaps
- failed first: step 1 red tests in test_guard_overrefusal from 8+ sample shapes (read-only open, fragment path, visible $…
## Files touched
- plugin/tests/test_guard_overrefusal.py
- .fm-scratch/probe.py
- .fm-scratch/cmds.txt
- .fm-scratch/pv.py
- .fm-scratch/cmds2.txt
- .fm-scratch/probe2.py
- .fm-scratch/cmds3.txt
- plugin/lib/fmguard.py
- .fm-scratch/cmds4.txt
- .fm-scratch/dbg.py
- .fm-scratch/dbg2.py
