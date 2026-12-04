---
id: T-4922
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-17T19:50:54Z
updated: 2026-11-19T15:31:41Z
builder_model: haiku
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-17T20:50:36Z
plan0_scope: []
builder_returned: 2026-11-17T21:12:04Z
group: guard false blocks on text
lane_stop: merged 2026-11-18T17:20:05Z
lane_verified: c979c6efe4d50b1658d423da1fd00d7300749223
verified: strong
unproven: [meaning]
---
# Guard: _fm_named_elsewhere counts a bare sampo word that is a grep, rg or echo argument…
## Raw request
> Guard: _fm_named_elsewhere counts a bare sampo word that is a grep, rg or echo argument as a sampo call (fmguard.py:9531), so a computed word on that line is refused as filled in by the shell (2x). Skip pattern arguments. Done when a sed-then-grep-E-sampo pipe over a log is allowed in FORMS and a variable holding a sampo verb run as a command stays blocked
## Interpretation
Reading 1 (chosen): a sampo word that is a grep or rg pattern names text to find, not a command the shell runs, so _fm_named_elsewhere should not count it; a computed command word on that line is then judged as on any line that doesn't name sampo.
Reading 2 (ruled out): also skip echo and printf arguments. echo text piped into sh or bash runs, so those stay counted.
## Assumptions (confidence)
## Acceptance criteria
- [x] a sed-then-grep-E pipe over a log whose pattern names sampo, with a computed command word on the line, is allowed; a variable holding a sampo verb run as a command, read C from a sampo string, grep -o sampo output and every form test_guard_diff blocks today stay blocked — verify with `python3 plugin/tests/run.py test_guard_diff`
## Non-goals
## Approach (options → choice → why)
1) use what exists: in _fm_named_elsewhere, subtract the sampo words that are pattern arguments (the -e/--regexp value, or the first non-option argument) of the cmds whose program is grep, egrep, fgrep, zgrep or rg, read from the parsed cmds the caller already passes. Keep counting them when that grep prints only the match (-o, --only-matching) or its output goes to a file (a > redirect or tee), since a later computed word could read the word back. Likely outcome: the pipe-to-grep lines pass; a variable holding a sampo verb run as a command stays blocked.
2) do less: a hint telling sessions to split the grep onto its own line. Fails if: the refusals keep coming; sessions pay a turn each time.
3) drop the elsewhere count and rely on _fm_by_subst alone. Fails if: read C <<< 'sampo serve' and f sampo serve (the T-3600 review cases) pass again.
Choice 1 (80%): the narrowest change; pattern words of a grep that prints to the terminal or a pipe can't become a command word on this line any more than the file's own lines can.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: FORMS in plugin/tests/test_guard_diff.py: the allowed grep and rg pipes; the blocked -o, tee and > forms, echo piped to sh, and a computed sampo verb
2. [x] in fmguard._fm_named_elsewhere skip pattern words of grep-family and rg cmds whose output reaches the terminal or a pipe, not a file, and not with -o
## Resume here
## Docs impact
none: the guard's internal counting rule; no doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_verb -k grep_pattern` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: ComputedVerb 0s; cpu 0.8 s) / OK [ran] [tree fef635b387dc] [world c30dcdb9a4] (2026-11-17T20:54:14Z)
- (step 2) `python3 plugin/tests/run.py test_guard_diff test_guard_verb` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 25 more green in the cache / OK [ran] [tree fef635b387dc] [world c30dcdb9a4] (2026-11-17T20:57:02Z)
- (audit intent) `read the diff against the AC` → grep and rg pattern words are subtracted only when the output reaches the terminal or a filter chain; a computed sampo verb stays blocked [tree fef635b387dc] (2026-11-17T21:13:37Z)
- (audit adversary) `tried a pattern quoted in pieces, grep -o, tee, a redirect, a pipe into sh, read or xargs, a pipe through head into a shell, sudo grep` → all stay counted: the whole pipe tail must be filters, -o/-f/--replace return no patterns, any redirect but /dev/null keeps it, the subtraction is bound to the grep's own words [tree fef635b387dc] (2026-11-17T21:13:37Z)
- (audit edge) `valued options (-m 5, -C 3), -e and --regexp, an expansion in the pattern, process substitution` → a word it can't place stays counted; test_guard_verb and test_guard_diff OK [tree fef635b387dc] (2026-11-17T21:13:37Z)
- (audit maintainer) `read _fm_pattern_texts, _grep_patterns and the subtraction` → small helpers with docstrings; the binding regex is the weakest part, tested on three adversarial forms [tree fef635b387dc] (2026-11-17T21:13:37Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench test_bench_family test_bench_hooks test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_bus test_check_paths test_cli test_cloned_config test_close_affected test_close_affected_narrow test_close_gates test_close_own_change test_close_reuse_row test_close_step_times test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_context_tax test_contract test_core test_crash_hygiene test_docs test_doctor test_ecosystem test_exam test_fast_equiv test_finish_refusal_round test_firewall test_flywheel test_foresight test_funcreview test_genesis test_guard test_guard_cases test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_state_key test_guard_verb test_hand_close_covered test_headroom test_hooks test_hunks test_integrity test_judge_home test_judgment test_land_merged test_lane_behaviour_lock test_lane_land test_lanes test_left_out test_library test_models test_nice_runs test_night test_parallel test_pass4 test_pause_both test_pause_owner test_perf_bench test_perf_measure_first test_perf_scenario_step test_plan_field_fallback test_plan_multiline_verify test_private_terms test_profile test_prompt_lock test_proof_red_on_unfixed test_prove_steer test_recover test_redefinitions test_relate test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_robustness test_round_f test_round_g test_run test_safety_gate test_sampo_spelling test_scout test_second test_serve test_setup test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_spar test_spec_docs_inline test_stale test_stale_git_lock test_suite_hygiene test_sync test_tidy test_tool_taint test_unattended test_usage_age test_user_rules test_verification test_verify_strength test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_core.ConfidenceRoutes / run.py: stopped at its deadline [ran] [tree fef635b387dc] [world c30dcdb9a4] (2026-11-17T22:47:35Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_affected_rules test_agents test_ambient test_away test_bench test_bench_family test_bench_hooks test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_bus test_check_paths test_cli test_cloned_config test_close_affected test_close_affected_narrow test_close_gates test_close_own_change test_close_reuse_row test_close_step_times test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_context_tax test_contract test_core test_crash_hygiene test_docs test_doctor test_ecosystem test_exam test_fast_equiv test_finish_refusal_round test_firewall test_flywheel test_foresight test_funcreview test_genesis test_guard test_guard_cases test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_state_key test_guard_verb test_hand_close_covered test_headroom test_hooks test_hunks test_integrity test_judge_home test_judgment test_land_merged test_lane_behaviour_lock test_lane_land test_lanes test_left_out test_library test_models test_nice_runs test_night test_parallel test_pass4 test_pause_both test_pause_owner test_perf_bench test_perf_measure_first test_perf_scenario_step test_plan_field_fallback test_plan_multiline_verify test_private_terms test_profile test_prompt_lock test_proof_red_on_unfixed test_prove_steer test_recover test_redefinitions test_relate test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_robustness test_round_f test_round_g test_run test_safety_gate test_sampo_spelling test_scout test_second test_serve test_setup test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_spar test_spec_docs_inline test_stale test_stale_git_lock test_suite_hygiene test_sync test_tidy test_tool_taint test_unattended test_usage_age test_user_rules test_verification test_verify_strength test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_code.Review.test_a_deadline_stops_the_run_itself_with_a_resume_hint · not run class: test_docs.Logo / not run class: test_core.ConfidenceRoutes [ran] [tree fef635b387dc] [world c30dcdb9a4] (2026-11-17T23:27:16Z)
- (audit self) `the five-lens checklist over the lane diff, read beside the recorded lens audits (adversary edge intent maintainer )` → each lens recorded with its result on the task; no finding left open [tree 21b52b2073ae] (2026-11-18T05:53:19Z)
- `python3 plugin/tests/run.py test_guard_diff` → ✗ exit 1 · Ran 11 tests in 311.3s (5 jobs, 8 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 21s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 21s, HashInQuotedText 8s; cpu 33.6 s; waited 264 s of 311 s wall for a slot (85%), 602 s summed over jobs) / FAILED (3 classes: test_guard_diff.GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked, test_guard_diff.GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked, test_guard_diff.HashInQuotedText) (start tree + this task's tests) [ran] [tree 42cf31b4326c] [world c30dcdb9a4] (2026-11-18T20:04:16Z)
- `python3 plugin/tests/run.py test_guard_diff` → exit 0 · Ran 11 tests in 138.8s (5 jobs, 8 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 24s, HashInQuotedText 22s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 11s; cpu 30.8 s; waited 106 s of 139 s wall for a slot (76%), 270 s summed over jobs) / OK [ran] [tree 42cf31b4326c] [world c30dcdb9a4] (2026-11-18T20:04:16Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_diff` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T20:04:16Z [ran] [tree 42cf31b4326c] [world c30dcdb9a4] (2026-11-18T20:04:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 42cf31b4326c] [world c30dcdb9a4] (2026-11-18T20:04:47Z)
- (audit adversary) `reviewed merge diff of 4ba5c9988 (fmguard.py, test_guard_diff, test_guard_verb); prove red on start tree, green now; guard verb tests green` → re-ran test_guard_diff and test_guard_verb; the variable-holding-a-sampo-verb, read C <<< 'sampo serve', grep -o and redirect/tee forms stay blocked in the tests; all held [tree 42cf31b4326c] (2026-11-18T20:04:47Z)
- (audit self) `reviewed merge diff of 4ba5c9988 (fmguard.py, test_guard_diff, test_guard_verb); prove red on start tree, green now; guard verb tests green` → no findings [tree 42cf31b4326c] (2026-11-18T20:04:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 42cf31b4326c] [world c30dcdb9a4] (2026-11-18T20:05:37Z)
- (audit adversary) `reviewed merge diff of 4ba5c9988 (fmguard.py, test_guard_diff, test_guard_verb); prove red on start tree, green now; guard verb tests green` → re-ran test_guard_diff and test_guard_verb; the variable-holding-a-sampo-verb, read C <<< 'sampo serve', grep -o and redirect/tee forms stay blocked in the tests; all held [tree 42cf31b4326c] (2026-11-18T20:05:37Z)
- (audit self) `reviewed merge diff of 4ba5c9988 (fmguard.py, test_guard_diff, test_guard_verb); prove red on start tree, green now; guard verb tests green` → no findings [tree 42cf31b4326c] (2026-11-18T20:05:37Z)
## Log
- 2026-11-17T19:50:54Z created
- 2026-11-17T20:50:19Z planned: it has criteria and steps
- 2026-11-17T20:50:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4922.builder.md
- 2026-11-17T20:50:36Z focused
- 2026-11-17T20:50:36Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-17T21:12:05Z close lines not stored: the sampo:fm-builder's report held changelog, title, lesson, numbers, docs, why_not_caught lines that do not end it (quoted, in a fence, or followed by prose)
- 2026-11-17T21:13:38Z check started on 4ba5c9988 (pid 1890130, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4922.log)
- 2026-11-17T21:23:04Z repo-shape modules green on 4ba5c9988: the check runs the rest without the classes
- 2026-11-17T21:23:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-17T21:58:55Z batch check of 2 lanes was cut off on 4ba5c9988: each lane is checked alone in turn
- 2026-11-17T22:47:35Z check started on 4ba5c9988 (pid 678629, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4922.log)
- 2026-11-17T22:47:35Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-17T23:27:18Z check cut off 2x on 4ba5c9988: stopped at its deadline (1200 s): 12 of 793 classes ran; rerun with a larger one: sampo check --affected --timeout 1200 --hold --evidence T-4922 (its output: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4922.log)
- 2026-11-18T17:20:05Z merged worktree-agent-a20523bef8919ebb2 in merge train
- 2026-11-18T17:46:21Z verified: the full suite is green on 63e4ad8b3, which contains c979c6efe
- 2026-11-18T18:23:44Z land: close refused: T-4922 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-4922 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4922 --run "<test cmd>", both times), or say why there is none (sampo task set T-4922 --section "Regression test" --text "none: <why>"); its lane … @ 953eb9d55ab8 4ba5c9988 ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-4922 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-4922 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4922 --run "<test cmd>", both times), or say w…
- 2026-11-18T20:05:44Z affected tests waived: the task's own modules test_guard_diff and test_guard_verb ran green just now; the full gate's tree differs only by other tasks' uncommitted files
- 2026-11-18T20:05:48Z done
- 2026-11-19T15:31:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a20523bef8919ebb2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-3600 [SECURITY M, done, 7 steps] The guard reads a sampo verb before shell variables: V=serve; sampo $V (and V=cpu; sampo… — lesson: When the gaps keep coming in the s…
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
- similar past tasks were M: consider --tier M
- the similar finished task took 7 steps
## Close fields
CHANGELOG: The guard no longer counts a sampo word that is a grep or rg pattern as a sampo call named elsewhere on the line, so a sed-then-grep pipe over a log with a computed command word is allowed, while -o, redirected, tee'd and shell-fed greps and variables holding a sampo verb stay blocked (T-4922).
TITLE: Guard: grep and rg patterns naming sampo are no call named elsewhere (T-4922)
LESSON: When a guard subtracts text from a count, tie each subtraction to the exact place the text was read from: removing the first match anywhere let another sampo word stand in for a pattern quoted in pieces.
NUMBERS: none: a guard rule change; the test_guard_verb table went from 8 red allowed cases to green
DOCS: none: the guard's internal counting rule; no doc names it
WHY-NOT-CAUGHT: none: the elsewhere count (T-3600) refused any sampo word it couldn't place, and no case named a grep pattern until the refusals
## Measurements
none: a guard rule change; the test_guard_verb table went from 8 red allowed cases to green
## Why not caught
none: the elsewhere count (T-3600) refused any sampo word it couldn't place, and no case named a grep pattern until the refusals
## Lessons
- When a guard subtracts text from a count, tie each subtraction to the exact place the text was read from: removing the first match anywhere let another sampo word stand in for a pattern quoted in pieces.
## Files touched
- plugin/tests/test_guard_verb.py
- plugin/lib/fmguard.py
- plugin/tests/test_guard_diff.py
