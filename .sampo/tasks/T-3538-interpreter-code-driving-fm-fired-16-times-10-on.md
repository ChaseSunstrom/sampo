---
id: T-3538
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_pass4.py, plugin/tests/test_guard_diff.py, plugin/tests/fixtures/guard_fuzz_escapes.txt]
depends_on: []
source: self
created: 2026-11-06T21:55:04Z
updated: 2026-12-03T05:39:01Z
base: d1d82dfa90b293c7d0dfbb3a614e5efcf0ebca8b
base_tree: 6e2e22d5e887c7f067fa665e9045325e6668f784
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T00:38:56Z
plan0_scope: []
verified: strong
plan_verify: [python3 -m pytest plugin/tests/test_guard.py -q, python3 -m pytest plugin/tests/test_guard_overrefusal.py -q]
lane_branch: foreman/T-3538
builder_model: sonnet
review_tree: 8f024b22144a
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/fixtures/guard_fuzz_escapes.txt, plugin/tests/test_guard.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py, 1 left out
pilot_inputs: 4a7e6f11b8e627a2e9d52e843715a2194dcc1f934e78896ce10d49882c67f5cd
pilot_ok: [edge:ca835e8e164b5e13c5e8a6cd423dd96432111319, operator:ca835e8e164b5e13c5e8a6cd423dd96432111319, maintainer:ca835e8e164b5e13c5e8a6cd423dd96432111319]
pilot_reason: reviewed at ca835e8e164b, changes needed: waiting for the builder's next commit
pilot_started: 1795959418
resolves: [changes_asked@2026-11-29T12:13:13Z, changes_asked@2026-11-29T13:36:58Z]
pilot_exc_tip: ca835e8e164b5e13c5e8a6cd423dd96432111319
pilot_exc_tries: 2
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T16:31:06Z
pilot_for: tip:ca835e8e164b5e13c5e8a6cd423dd96432111319
pilot_tip: ca835e8e164b5e13c5e8a6cd423dd96432111319
pilot_code: c192014a5c17
changes_asked: a0712ff1a0539c4f9
changes_asked_at: 2026-11-30T17:21:26Z
changes_asked_tree: 8f024b22144a
pilot_done_at: 2026-11-30T16:25:26Z
resolve_causes: [no-commit]
pilot_done_for: tip:ca835e8e164b5e13c5e8a6cd423dd96432111319
pilot_done_tip: ca835e8e164b5e13c5e8a6cd423dd96432111319
pilot_outcome: exception
builder_returned: 2026-11-30T17:29:21Z
returned_tip: 63a268021db589d85484f6be4fac20705c5e9353
lane_stop_tip: 63a268021db589d85484f6be4fac20705c5e9353
resume_why: the land parked the lane: merge_conflict; its andon: # ANDON: plugin/lib/fmguard.py is leased by T-4151 (session e43fecc5) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at ca835e8e164b, changes needed: waiting for the builder's next commit
parked_tip: 63a268021db589d85484f6be4fac20705c5e9353
parked_for: T-9468
---
# Interpreter-code-driving-fm fired 16 times, 10 on a heredoc fed to python whose string…
## Raw request
> FIX: interpreter-code-driving-fm fired 16 times, 10 on a heredoc fed to python whose string literals merely mention plugin module paths (fmguard.py:2126-2138, 250): strip string literals before the internals match, with a FORMS row that passes
## Interpretation
Reading 1 (chosen): a python heredoc whose line isn't the strict unit form (cd DIR; python3 -, other commands chained before python with && or ;, flags like -B) is read as shell text, so an edit script whose string literals or comments merely name Sampo modules is refused; such bodies should get the AST reading units already get, which ignores strings and comments, while real imports, dynamic code and unknown run folders still refuse. Reading 2 (ruled out): strip quoted strings from all shell text, including grep patterns that name sampo imports: a shell string can be code (bash -c, eval, python -c), so it can't be blanked without a proof.
## Assumptions (confidence)
## Acceptance criteria
- [x] a python heredoc after cd DIR; or a chain of plain commands, or with -B, whose only Sampo mention is in strings or comments passes; one that imports sampo, execs its string or imports anything in an unknown folder is still refused — verify with `nice -n 10 python3 plugin/tests/run.py test_guard`
- [x] the FORMS corpus and the guard suites stay green — verify with `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal`
## Non-goals
## Approach (options → choice → why)
1) Blank string tokens of every heredoc body in the shell text before the internals match. Fails if: a bash or data body that tokenizes as python, or exec(s)/subprocess of a string, slips through. 2) Loosen _python_units for every caller. Fails if: _proved_writes and _quoted_paths trust a run folder they can't know. 3) use what exists: an opt-in loose mode of _python_units used only by _drives_fm, so the existing AST proof reads the body (strings and comments never count; exec, subprocess, odd imports refuse) with an unknown run folder (any import refuses). Likely outcome: the edit-script refusals pass, real use still refused. 4) do less: only accept cd DIR; before python. Likely outcome: half the cases (cp ... && python3 - stays refused). Choice 3 (85%): reuses the proof the strict form already has; the lead is checked plain (no quotes, parens, redirects, compound words, PATH/alias/eval, env-sensitive assignment), so it is no riskier than the same commands on an earlier line.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard_exec_vectors.py.
## Execution prompt
## Steps
1. [x] failing tests: loose-lead heredocs naming Sampo only in strings pass; real imports, exec and imports in an unknown folder still refuse
2. [x] loose mode in _python_units for _drives_fm; _run_dir returns None for a non-plain lead
3. [x] run the guard suites and the FORMS corpus
## Resume here
<!-- auto -->
- 2026-11-30T17:19:21Z steps 3/3 done
- git: foreman/T-3538; 4 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py, plugin/tests/test_guard_overrefusal.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard_overrefusal.py
- ruled out: join-only (hides a comment's cd), max of two readings (hook flagged), per-occurrence scan (too large for this fix). Verify: RunFolderForms, HeredocAfterALead, …
- failures met: secfind.stamp; assertionerror: 0 != 0; stderr:sampo: refused: t-0: capacity is never a block (a builder slot, the lane count, th…
## Docs impact
none: guard internals, comments and docstring updated in place
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py -k HeredocAfterALead -k the_hint_says_split test_guard_overrefusal test_guard` → ✗ exit 1 · Ran 4 tests in 23.6s (2 jobs, 16 at a time; slowest: HeredocAfterALead 0s, InterpreterWrites 0s) / FAILED (2 classes: test_guard_overrefusal.HeredocAfterALead, test_guard.InterpreterWrites) [ran] [tree 38f8a583e3eb] [world 2f1906870a] (2026-11-07T00:42:31Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py -k HeredocAfterALead -k the_hint_says_split test_guard_overrefusal test_guard` → exit 0 · Ran 4 tests in 15.5s (2 jobs, 16 at a time; slowest: HeredocAfterALead 0s, InterpreterWrites 0s) / OK [ran] [tree f204f17d644e] [world 2f1906870a] [rewound] (2026-11-07T00:47:41Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_overrefusal test_guard_cases test_guard_debris test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_mine test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_latency test_guard_diff` → exit 0 · Ran 346 tests in 34.2s (126 jobs, 16 at a time; slowest: Mutation 12s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 10s, Latency 7s) / OK [ran] [tree f204f17d644e] [world 2f1906870a] [rewound] (2026-11-07T00:48:24Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_overrefusal test_guard_cases test_guard_debris test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_mine test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_latency test_guard_diff` → exit 0 · Ran 346 tests in 14.6s (106 jobs, 16 at a time; slowest: Mutation 14s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 9s, GuardAgainstBash.test_every_form_that_runs_a_dangerou [ran] [tree e77bdef391f4] [world 2f1906870a] [rewound] (2026-11-07T00:57:41Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the brief's two criteria against the merged fmguard.py (_python_units loose mode, _PY_LOOSE, _LOOSE_DENY, _run_dir, _DYNAMIC, the _drives_fm call) and the tests the lane added in test_guard_overrefusal, test_guard a` → Both criteria are met on reading: a lead of plain commands or flags with Sampo named only in strings passes, while imports, exec, breakpoint, help, subprocess and imports from an unknown run folder (run None) still refuse. All three merge resolutions kept both sides: the T-3554 hint returns first wi [tree 2fc49c615572] (2026-11-19T13:54:03Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced lead shapes through the loose regex and deny list (earlier-line quotes, backslash continuations, groups and substitutions on earlier lines, heredoc bodies, duplicate cd, assignments), then _run_dir and the zip(uni` → Edge handling holds: an earlier-line quote or backslash trips _FILTER_REDEFINED, a bracket trips the [({`] test, and heredoc bodies stay out of `seen`. _run_dir returns None for any non-plain lead, and units and starters stay aligned. The only edge cost is that `before` is rebuilt from every earlier [tree 2fc49c615572] (2026-11-19T13:54:03Z)
- (audit adversary) `fm-reviewer 2026-11-19: Tried to bypass the loose lead with the redefinition routes (function, alias, hash, enable, printf -v, read, export, PYTHON* or PATH assignment, set -a), an expansion as a command word, a lead that opens a group, loop or` → No bypass found. Each route is caught by _LOOSE_DENY, _FILTER_REDEFINED, the bracket test, _PRE_DENY, the os.environ check or the _PY_LOOSE shape. Any Sampo import after a loose lead refuses because the run folder is None. The shadow-module plant before a plain import is the same file-run-later gap [tree 2fc49c615572] (2026-11-19T13:54:04Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out the added cost: no subprocess or I/O, and loose regexes run only on lines containing 'python' that failed the strict form, inside _drives_fm, which exits early unless the text names Sampo or an import call` → Cost per Bash call is a few anchored regex matches (microseconds), so there is nothing to multiply across sessions. The one scaling term is the repeated join of earlier lines for commands with very many python heredoc lines, which is unrealistic. Nothing is added to SessionStart or other hooks. [tree 2fc49c615572] (2026-11-19T13:54:04Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 117 tests in 14.1s (31 jobs, 16 at a time; slowest: Reach 8s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 7s, KnownVars 5s; cpu 38.8 s); 626 more green in the cache / FAILED (1 classes: test_guard.KnownVars) [ran] [tree baf6080621f6] [world c30dcdb9a4] (2026-11-21T21:19:41Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 103 tests in 21.2s (48 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 18s, SameAsFm 11s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 10s; cpu 70.9 s) / OK [ran] [tree baf6080621f6] [world c30dcdb9a4] (2026-11-21T21:19:41Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree baf6080621f6] [world c30dcdb9a4] (2026-11-21T21:19:41Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 424 tests in 151.3s (132 jobs, 16 at a time; slowest: Mutation 68s, ScriptReadSpeed 54s, Oracle.test_the_allow_corpus_agrees 43s; cpu 303.7 s; waited 129 s of 151 s wall for a slot (86%), 1394 s summed over jobs); 274 more green in the cache / OK [ran] [tree ce093fd05821] [world c30dcdb9a4] (2026-11-22T01:46:36Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree ce093fd05821] [world c30dcdb9a4] (2026-11-22T01:46:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c52fd5d88)` → as recorded before the merge, after lane tip c52fd5d88 [tree ce093fd05821] (2026-11-22T01:46:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c52fd5d88)` → as recorded before the merge, after lane tip c52fd5d88 [tree ce093fd05821] (2026-11-22T01:46:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c52fd5d88)` → as recorded before the merge, after lane tip c52fd5d88 [tree ce093fd05821] (2026-11-22T01:46:36Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c52fd5d88)` → as recorded before the merge, after lane tip c52fd5d88 [tree ce093fd05821] (2026-11-22T01:46:36Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_diff test_guard_sampo test_guard_overrefusal test_pass4 2>&1 | tail -25` → exit 0 · Ran 127 tests in 82.1s (67 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 18s, Oracle.test_the_allow_corpus_agrees 18s, SameAsFm 16s; cpu 109.4 s; waited 46 s of 82 s wall for a slot (56%), 482 s summed over jobs); 799 more green in the cache / OK [ran] [tree 0a8f21b9ff59] [world c30dcdb9a4] (2026-11-29T09:08:28Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_diff test_guard_sampo test_guard_overrefusal test_pass4 2>&1 | tail -25` → exit 0 · Ran 127 tests in 82.1s (67 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 18s, Oracle.test_the_allow_corpus_agrees 18s, SameAsFm 16s; cpu 109.4 s; waited 46 s of 82 s wall for a slot (56%), 482 s summed over jobs); 799 more green in the cache / OK [ran] [tree 0a8f21b9ff59] [world c30dcdb9a4] (2026-11-29T09:08:28Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_diff test_guard_sampo test_guard_overrefusal test_pass4 2>&1 | tail -25` → exit 0 · Ran 127 tests in 82.1s (67 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 18s, Oracle.test_the_allow_corpus_agrees 18s, SameAsFm 16s; cpu 109.4 s; waited 46 s of 82 s wall for a slot (56%), 482 s summed over jobs); 799 more green in the cache / OK [ran] [tree 0a8f21b9ff59] [world c30dcdb9a4] (2026-11-29T09:08:28Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_diff test_guard_sampo test_guard_overrefusal test_pass4` → exit 0 · Ran 20 tests in 24.1s (10 jobs, 16 at a time; slowest: Hook 2s, Collect 1s, PreToolUse 0s; cpu 25.2 s); 906 more green in the cache / OK [ran] [tree 0a8f21b9ff59] [world c30dcdb9a4] (2026-11-29T09:09:00Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 12.1 s); 172 more green in the cache / OK [ran] [tree 0a8f21b9ff59] [world c30dcdb9a4] (2026-11-29T09:09:18Z)
- `nice -n 10 python3 plugin/tests/run.py -k HeredocAfterALead -k KnownVars -k DataPythonAfter test_guard_overrefusal test_guard` → ✗ exit 1 · Ran 28 tests in 33.1s (3 jobs, 16 at a time; slowest: HeredocAfterALead 11s, KnownVars 5s, DataPythonAfter 3s; cpu 23.3 s; waited 12 s of 33 s wall for a slot (35%), 20 s summed over jobs) / FAILED (1 classes: test_guard_overrefusal.HeredocAfterALead) (start tree + this task's tests) [ran] [tree 0a8f21b9ff59] [world c30dcdb9a4] (2026-11-29T09:10:28Z)
- `nice -n 10 python3 plugin/tests/run.py -k HeredocAfterALead -k KnownVars -k DataPythonAfter test_guard_overrefusal test_guard` → exit 0 · Ran 28 tests in 18.0s (3 jobs, 16 at a time; slowest: HeredocAfterALead 12s, KnownVars 5s, DataPythonAfter 3s; cpu 18.3 s; waited 12 s of 18 s wall for a slot (64%), 12 s summed over jobs) / OK [ran] [tree 0a8f21b9ff59] [world c30dcdb9a4] (2026-11-29T09:10:28Z)
- (audit intent) `sampo:fm-reviewer pass` → Changes needed; FORMS row missing: added (cd /tmp; python3 - heredoc naming Sampo only in strings, then the payload) in test_guard_diff.py; the request's 'FORMS row that passes' is now met [tree 653b9a1d7251] (2026-11-29T09:20:11Z)
- (audit maintainer) `sampo:fm-reviewer pass` → Reviewer MEDIUM: BASH_ENV case accepts system or pipe-shell. Disputed: the assertion is exact (system for BASH_ENV= prefixes, pipe-shell otherwise); no change [tree 653b9a1d7251] (2026-11-29T09:20:12Z)
- (audit adversary) `sampo:fm-reviewer pass + fuzz seed 433 + direct bwrap probes` → Fuzz found 3 escapes (rm runs): reproduce on trunk d22abdf4c4 too, so not caused by this change; saved as open in guard_fuzz_escapes.txt, captured T-7974 (urgent). Reviewer's help/breakpoint over-refusal: probed, a .help attribute alone or naming Sampo only in strings passes; only a file that imports sampo is refused (already refused) [tree 653b9a1d7251] (2026-11-29T09:20:12Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_diff test_guard_sampo test_guard_overrefusal test_pass4` → exit 0 · Ran 20 tests in 31.7s (10 jobs, 16 at a time; slowest: Hook 3s, Collect 1s, RuleIds 1s; cpu 30.2 s); 906 more green in the cache / OK [ran] [tree 653b9a1d7251] [world c30dcdb9a4] (2026-11-29T09:20:48Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 172 more green in the cache / OK [ran] [tree 653b9a1d7251] [world c30dcdb9a4] (2026-11-29T09:21:02Z)
- (audit edge) `sampo:fm-reviewer pass (intent, maintainer, adversary); fuzz seed 433 and bwrap probes for the escapes; help/breakpoint over-refusal probed` → loose-lead heredocs with cd DIR; and chains of plain commands pass only when python names Sampo in strings; FORMS row and overrefusal suites green [tree 653b9a1d7251] (2026-11-29T09:21:13Z)
- (audit edge) `sampo:fm-reviewer pass (intent, maintainer, adversary); fuzz seed 433 and bwrap probes for the escapes; help/breakpoint over-refusal probed` → loose-lead heredocs after cd DIR; and chains of plain commands pass only when python names Sampo in strings; FORMS row and overrefusal suites green [tree 653b9a1d7251] (2026-11-29T09:21:36Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 905 tests in 99.1s (277 jobs, 16 at a time; slowest: ScriptReadSpeed 27s, OptionInventory 23s, SameAsFm 15s; cpu 397.0 s; waited 73 s of 99 s wall for a slot (74%), 771 s summed over jobs; left free slots to others: a priority run 2 s of 99 s wall); 11 more green in the cache / OK [ran] [tree 653b9a1d725112e933c1a66ac7f56dd62cd61fa3] [world c30dcdb9a4] (2026-11-29T10:03:12Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 172 more green in the cache / OK [ran] [tree 653b9a1d725112e933c1a66ac7f56dd62cd61fa3] [world c30dcdb9a4] (2026-11-29T10:03:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 653b9a1d7251] (2026-11-29T10:16:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 653b9a1d7251] (2026-11-29T10:16:41Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 761 tests in 129.8s (250 jobs, 16 at a time; slowest: OptionInventory 27s, ScriptReadSpeed 26s, Oracle 16s; cpu 451.2 s; waited 94 s of 130 s wall for a slot (73%), 1052 s summed over jobs; left free slots to others: a priority run 5 s of 130 s wall); 157 more green in the cache / OK [ran] [tree f7ff37f8ee6f58a2a430b3a642da7b06e691cbd1] [world c30dcdb9a4] (2026-11-29T10:21:46Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 16 at a time; slowest: ; cpu 13.6 s); 174 more green in the cache / OK [ran] [tree f7ff37f8ee6f58a2a430b3a642da7b06e691cbd1] [world c30dcdb9a4] (2026-11-29T10:21:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f7ff37f8ee6f] (2026-11-29T10:28:03Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py -k HeredocAfterALead -k python_heredoc_after_cd test_guard_overrefusal test_guard` → exit 0 · Ran 4 tests in 6.9s (2 jobs, 16 at a time; slowest: HeredocAfterALead 6s, InterpreterWrites 0s; cpu 6.7 s) / OK [ran] [tree d802384fc7c1] [world c30dcdb9a4] (2026-11-29T10:35:42Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 174 tests in 16.2s (116 jobs, 16 at a time; slowest: SameAsFm 15s, HeredocAfterALead 12s, HeredocFilterTail 12s; cpu 126.3 s; waited 8 s of 16 s wall for a slot (52%), 9 s summed over jobs) / OK [ran] [tree d802384fc7c1] [world c30dcdb9a4] (2026-11-29T10:35:59Z)
- `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_diff test_guard_sampo test_guard_overrefusal test_pass4` → exit 0 · Ran 929 tests in 169.3s (305 jobs, 16 at a time; slowest: OptionInventory 27s, ScriptReadSpeed 26s, SameAsFm 15s; cpu 419.2 s; waited 168 s of 169 s wall for a slot (99%), 1489 s summed over jobs) / OK [ran] [tree d802384fc7c1] [world c30dcdb9a4] (2026-11-29T10:39:35Z)
- (audit intent) `Lane pilot audits (intent, adversary, edge, operator, maintainer) on tree f7ff37f8 were triaged; the worker re-checked the delta (f-string removal, one new pass test) and probed the guard directly on HEAD and on trunk d22abdf4c4 (cd-lead cases, CDPATH, symlink cd, quoted and glob cd words)` → the cd-lead heredoc pass has its own test (test_guard); the FORMS row stays a payload bypass check; breakpoint/help and the T-3554 hint kept as decided [tree d802384fc7c1] (2026-11-29T10:39:35Z)
- (audit edge) `Lane pilot audits (intent, adversary, edge, operator, maintainer) on tree f7ff37f8 were triaged; the worker re-checked the delta (f-string removal, one new pass test) and probed the guard directly on HEAD and on trunk d22abdf4c4 (cd-lead cases, CDPATH, symlink cd, quoted and glob cd words)` → cd to a missing folder refuses (fail closed); CDPATH from the environment refuses; cd ~- refuses; the ~+x join and the untestable unlistable-folder branch are LOW, captured as T-7995 [tree d802384fc7c1] (2026-11-29T10:39:35Z)
- (audit maintainer) `Lane pilot audits (intent, adversary, edge, operator, maintainer) on tree f7ff37f8 were triaged; the worker re-checked the delta (f-string removal, one new pass test) and probed the guard directly on HEAD and on trunk d22abdf4c4 (cd-lead cases, CDPATH, symlink cd, quoted and glob cd words)` → f-string without placeholders fixed; duplicate _FILTER_REDEFINED and test helper nits captured as T-7995 [tree d802384fc7c1] (2026-11-29T10:39:35Z)
- (audit operator) `Lane pilot audits (intent, adversary, edge, operator, maintainer) on tree f7ff37f8 were triaged; the worker re-checked the delta (f-string removal, one new pass test) and probed the guard directly on HEAD and on trunk d22abdf4c4 (cd-lead cases, CDPATH, symlink cd, quoted and glob cd words)` → loose reading runs only on python lines that fail the strict form, inside the early-exit _drives_fm path; no new subprocess or I/O (pilot operator audit ok on f7ff37f8) [tree d802384fc7c1] (2026-11-29T10:39:35Z)
- `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_diff test_guard_sampo test_guard_overrefusal test_pass4` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:39:35Z [ran] [tree d802384fc7c1] [world c30dcdb9a4] (2026-11-29T10:40:04Z)
- (audit intent) `Lane pilot audits triaged on tree f7ff37f8; worker re-checked the delta and probed the guard on HEAD and trunk d22abdf4c4` → the cd-lead heredoc pass has its own test (test_guard); the FORMS row stays a payload bypass check; breakpoint/help and the T-3554 hint kept as decided [tree d802384fc7c1] (2026-11-29T10:40:04Z)
- (audit edge) `Lane pilot audits triaged on tree f7ff37f8; worker re-checked the delta and probed the guard on HEAD and trunk d22abdf4c4` → cd to a missing folder refuses (fail closed); CDPATH from the environment refuses; cd ~- refuses; the ~+x join and the unlistable-folder branch are LOW, captured as T-7995 [tree d802384fc7c1] (2026-11-29T10:40:04Z)
- (audit maintainer) `Lane pilot audits triaged on tree f7ff37f8; worker re-checked the delta and probed the guard on HEAD and trunk d22abdf4c4` → f-string without placeholders fixed; duplicate _FILTER_REDEFINED check and test helper nits captured as T-7995 [tree d802384fc7c1] (2026-11-29T10:40:04Z)
- (audit operator) `Lane pilot audits triaged on tree f7ff37f8; worker re-checked the delta and probed the guard on HEAD and trunk d22abdf4c4` → loose reading runs only on python lines failing the strict form, inside the early-exit _drives_fm path; no new subprocess or I/O (pilot operator audit ok) [tree d802384fc7c1] (2026-11-29T10:40:04Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 906 tests in 221.3s (278 jobs, 16 at a time; slowest: ScriptReadSpeed 28s, OptionInventory 27s, NativeBuild 17s; cpu 435.3 s; waited 182 s of 221 s wall for a slot (82%), 2277 s summed over jobs); 13 more green in the cache / OK [ran] [tree d802384fc7c1136f03c430bf5f65f15e6548ecf9] [world c30dcdb9a4] (2026-11-29T10:48:35Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 19.1s (0 jobs, 16 at a time; slowest: ; cpu 12.9 s); 174 more green in the cache / OK [ran] [tree d802384fc7c1136f03c430bf5f65f15e6548ecf9] [world c30dcdb9a4] (2026-11-29T10:48:35Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d802384fc7c1] (2026-11-29T10:54:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d802384fc7c1] (2026-11-29T10:54:44Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 923 tests in 330.7s (310 jobs, 16 at a time; slowest: ScriptReadSpeed 38s, OptionInventory 32s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 24s; cpu 478.4 s; waited 274 s of 331 s wall for a slot (83%), 3447 s summed over jobs; left free slots to others: fair share 1 s of 331 s wall) / OK [ran] [tree 4375ee02c86bb6be17c7df4ecce9feff0bf8e6eb] [world c30dcdb9a4] (2026-11-29T11:03:07Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 12.8 s); 178 more green in the cache / OK [ran] [tree 4375ee02c86bb6be17c7df4ecce9feff0bf8e6eb] [world c30dcdb9a4] (2026-11-29T11:03:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4375ee02c86b] (2026-11-29T11:17:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4375ee02c86b] (2026-11-29T11:17:44Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4375ee02c86b] (2026-11-29T11:17:44Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 929 tests in 85.5s (299 jobs, 16 at a time; slowest: OptionInventory 27s, ScriptReadSpeed 27s, Oracle 15s; cpu 445.5 s; waited 55 s of 86 s wall for a slot (65%), 436 s summed over jobs; left free slots to others: a priority run 1 s of 86 s wall) / OK [ran] [tree fa589620f0826dc2cc75dddcdcd2630f1a5c28b6] [world c30dcdb9a4] (2026-11-29T12:35:22Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 8.0s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 184 more green in the cache / OK [ran] [tree fa589620f0826dc2cc75dddcdcd2630f1a5c28b6] [world c30dcdb9a4] (2026-11-29T12:35:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fa589620f082] (2026-11-29T12:48:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fa589620f082] (2026-11-29T12:48:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree fa589620f082] (2026-11-29T12:48:20Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 775 tests in 135.2s (244 jobs, 16 at a time; slowest: ScriptReadSpeed 28s, RuleError 27s, OptionInventory 27s; cpu 579.6 s; waited 102 s of 135 s wall for a slot (75%), 972 s summed over jobs; left free slots to others: a priority run 9 s of 135 s wall); 157 more green in the cache / OK [ran] [tree 7492c4e0e9e3e521f3af700f93462e899981de6e] [world c30dcdb9a4] (2026-11-29T12:54:41Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 14.0s (0 jobs, 16 at a time; slowest: ; cpu 13.1 s); 187 more green in the cache / OK [ran] [tree 7492c4e0e9e3e521f3af700f93462e899981de6e] [world c30dcdb9a4] (2026-11-29T12:54:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7492c4e0e9e3] (2026-11-29T13:03:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7492c4e0e9e3] (2026-11-29T13:03:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7492c4e0e9e3] (2026-11-29T13:03:00Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 784a71e86f20] (2026-11-29T14:44:49Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 784a71e86f20] (2026-11-29T14:44:50Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 784a71e86f20] (2026-11-29T14:44:50Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 127 tests in 225.2s (54 jobs, 16 at a time; slowest: Hook 4s, Collect 1s, LoopVar 1s; cpu 53.2 s; waited 148 s of 225 s wall for a slot (66%), 1575 s summed over jobs); 809 more green in the cache / OK [ran] [tree b5e212d271cc] [world c30dcdb9a4] (2026-11-29T19:59:09Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 12.5 s); 191 more green in the cache / OK [ran] [tree b5e212d271cc] [world c30dcdb9a4] (2026-11-29T19:59:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 92392068cf59] (2026-11-29T21:43:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 92392068cf59] (2026-11-29T21:43:08Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 92392068cf59] (2026-11-29T21:43:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 92392068cf59] (2026-11-30T03:43:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 92392068cf59] (2026-11-30T03:43:20Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 92392068cf59] (2026-11-30T03:43:22Z)
- (audit intent) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → string-only Sampo mentions in a python heredoc after a cd lead pass (AC1 test now names a real sampo import in a string with re imported); a read-only import in an unfed heredoc now refused too (named, not wide) [tree 2ba3030cc73c] (2026-11-30T17:26:53Z)
- (audit edge) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → missing folders and listdir failures fail closed; CDPATH only with a relative cd; .. known only where logical and physical readings agree [tree 2ba3030cc73c] (2026-11-30T17:26:53Z)
- (audit operator) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → no new subprocess or hook cost; ast work runs only on units naming Sampo [tree 2ba3030cc73c] (2026-11-30T17:26:53Z)
- (audit maintainer) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → BASH_ENV row assertion restored (system or pipe-shell: trunk itself gives pipe-shell here); stale FORMS comment fixed; LaneAutoFocus flake from the capacity classifier captured T-8937 [tree 2ba3030cc73c] (2026-11-30T17:26:53Z)
- (audit intent) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → string-only Sampo mentions in a python heredoc after a cd lead pass (AC1 test now names a real sampo import in a string with re imported); a read-only import in an unfed heredoc now refused too (named, not wide) [tree 2ba3030cc73c] (2026-11-30T17:27:48Z)
- (audit edge) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → missing folders and listdir failures fail closed; CDPATH only with a relative cd; .. known only where logical and physical readings agree [tree 2ba3030cc73c] (2026-11-30T17:27:48Z)
- (audit operator) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → no new subprocess or hook cost; ast work runs only on units naming Sampo [tree 2ba3030cc73c] (2026-11-30T17:27:48Z)
- (audit maintainer) `one sampo:fm-reviewer pass (5 lenses) on the lane's real diff against foreman/build; findings verified and fixed test-first; guard suites test_guard, test_guard_overrefusal, test_guard_diff, test_guard_sampo green (557 tests)` → BASH_ENV row assertion restored (system or pipe-shell: trunk itself gives pipe-shell here); stale FORMS comment fixed; LaneAutoFocus flake from the capacity classifier captured T-8937 [tree 2ba3030cc73c] (2026-11-30T17:27:48Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard` → exit 0 · Ran 945 tests in 1255.3s (319 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 44s, Oracle.test_the_allow_corpus_agrees 32s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 29s; cpu 528.5 s; waited 1205 s of 1255 s wall for a slot (96%), 17040 s summed over jobs; left free slots to others: a priority run 76 s of 1255 s wall) / OK [ran] [tree 2ba3030cc73c48ed1f554c378da0a43f37962259] [world c30dcdb9a4] (2026-11-30T17:50:47Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard_diff test_guard_sampo test_guard_overrefusal` → exit 0 · Ran 0 tests in 27.6s (0 jobs, 16 at a time; slowest: ; cpu 14.1 s); 200 more green in the cache / OK [ran] [tree 2ba3030cc73c48ed1f554c378da0a43f37962259] [world c30dcdb9a4] (2026-11-30T17:50:47Z)
## Log
- 2026-11-06T21:55:04Z created
- 2026-11-07T00:38:35Z planned: it has criteria and steps
- 2026-11-07T00:38:39Z lane: ~/.claude/foreman.lanes/T-3538 on foreman/T-3538
- 2026-11-07T00:38:55Z focused
- 2026-11-07T00:38:56Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T00:48:34Z steer: T-3554 folded in (same rule, same lines): the hint says split into two commands when the refusal's write-then-run suffix applies; test_the_hint_says_split_when_the_refusal_does
- 2026-11-07T12:39:22Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_pass4.GuardHeredoc; blamed: bisection, 2 probe(s) of the whole red gate
      File "/tmp/sampo-train-c8wwdtkj/plugin/tests/test_pass4.py", line 25, in test_a_cd_prefix_is_parsed_like_a_bare_heredoc
        self.assertTrue(self.driving(f"{pre}python3 - <<'PY'\n{edit}PY"), pre)
        ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: False is not true : cd /tmp/x; 
    
    ----------------------------------------------------------------------
    Ran 4 tests in 0.120s
    
    FAILED (failures=1)
    
      failed class: test_pass4.GuardHeredoc
    
    Ran 7534 tests in 309.6s (3111 jobs, 16 at a time; slowest: LeanKindGateHookDelay 123s, Rendered 111s, LeanKindGateSessionLine 83s)
    
    FAILED (1 classes: test_pass4.GuardHeredoc)
- 2026-11-07T16:56:28Z focused
- 2026-11-08T23:49:51Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 2 probe(s) of the whole red gate
    WARN  briefs               foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             67 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  model pins           no answer from haiku (pinned in rune); sonnet (pinned in rune, louhi, steer); opus (pinned in rune); fable (pinned in rune, moons): update the pin or check the login
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 283k over 11901 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 34% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 128 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          479 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 203.9ms > 150ms
    
    fm doctor: FAILED (58 pass, 18 warn, 1 fail)
- 2026-11-09T03:37:08Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 324 affected test module(s), failing test_fast_equiv.Reads, test_lane_land.Land; blamed: its diff touches what test_fast_equiv tests
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'sta[946 chars].last': b'1794195224 2b91b7091fc9a763a7e802ea6af4e8c3a91e189a'} != {'sta[946 chars].last': b'1794195225 2b91b7091fc9a763a7e802ea6af4e8c3a91e189a'}
    Diff is 1807 characters long. Set self.maxDiff to None to see it. : b'{nope'
    
    ----------------------------------------------------------------------
    Ran 3 tests in 2.393s
    
    FAILED (failures=1)
    
      failed class: test_lane_land.Land
      failed class: test_fast_equiv.Reads
    
    Ran 6393 tests in 334.8s (1541 jobs, 16 at a time; slowest: Rendered 70s, JudgmentKinds 70s, Ship 44s; cpu 3393.0 s); 754 more green in the cache
    
    FAILED (2 classes: test_lane_land.Land, test_fast_equiv.Reads)
- 2026-11-09T04:16:57Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 324 affected test module(s), failing test_fast_equiv.Reads, test_lane_land.Land; blamed: its diff touches what test_fast_equiv tests
