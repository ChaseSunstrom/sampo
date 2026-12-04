---
id: T-4785
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T05:56:22Z
updated: 2026-11-17T08:43:09Z
builder_model: haiku
base: fdf1f0e22779c0f80154b36cf10c5ddc31369eae
base_tree: d283a79f27761d1477c7c4d636026526823496c5
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-16T09:19:57Z
plan0_scope: []
builder_returned: 2026-11-16T20:53:01Z
lane_stop: merged 2026-11-16T21:31:28Z
verified: strong
unproven: [docs]
lane_verified: d24f70d71869473f47975789ae32ab85a741c23b
---
# Sampo check rm is not guarded against a builder session in a lane (fmguard.py:8132…
## Raw request
> sampo check rm is not guarded against a builder session in a lane (fmguard.py:8132 covers check add and check affected only): a builder can remove the project's gate, and the one-id lane merge then runs plain with a 'no gate ran' line. Also serve.py _integrate_lane fast-forwards after fm check and the self-change gate only: no per-file guard check, no private-term check, no criteria re-run; release.py:320 merges with a private-term check and no gates (found by T-4756's builder and reviewer)
## Interpretation
Four ways a change can still reach the trunk or the public repository without the checks the merge train runs (found by T-4756's and T-4783's builders and reviewers; none proved yet, each must be proved red first). (a) A builder session in a lane may run 'sampo check rm': the guard's rule for builders (fmguard.py, the text near 'fm check add/affected' about line 8386) covers add and affected only, so a builder can remove the project's gate and the one-id lane merge then runs plain with a 'no gate ran' line. (b) serve.py _integrate_lane (line 677) fast-forwards a lane after the check and the self-change gate only: no per-file guard check, no private-term check (lanes.private_refusal), no criteria re-run. (c) pr.py lands through the hosting CLI's merge and release.py (the merge near line 320) with a private-term check but no gate, or none at all. (d) An empty or unreadable private-term list passes silently at ship. Reading 1 (taken): every path that lands a lane calls one shared function that runs the same holds as the train (guard on changed files, self-change gate, private-term check through lanes.private_refusal, fail closed on any failed git call or scan), and the builder rule refuses every sampo check verb that changes the gate set (rm, add, set, off, whatever the argparse lists), by a rule over the verb's write/read nature, not a list of two names. Reading 2 (ruled out): fix only check rm; the other paths are the same class and the reviewer named them. Never read the user's real term list or the real vetoes file; tests use an invented term in a temp folder. Never write a private term, an address or a login into a test, message or event.
## Assumptions (confidence)
## Acceptance criteria
- [x] a builder session is refused every gate-changing sampo check verb and still allowed the read-only ones; serve's integrate, the pull-request landing and the release merge hold a lane that carries an invented private term or fails the guard, and hold when the scan or a git call fails; an unreadable term list is said, not passed — verify with `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors`
- [x] for every session, a sampo/fm line whose subcommand or verb words come from a variable the guard cannot prove was set before the call in the same shell is read as unresolvable, and the self-authorize, builder and other sampo-verb rules refuse it; the plain lines keep their verdicts — verify with `python3 plugin/tests/run.py test_guard_exec_vectors test_guard`
## Non-goals
No change to what the train itself checks. No change to the term list's format or where it lives. No new verbs.
## Approach (options → choice → why)
1) One function, lanes.land_holds(p, b, main, tip) (or the existing train._held made callable for one lane), returning the list of holds; _integrate_lane, the pull-request landing and the release merge call it before they move the trunk, and refuse with the train's own wording; the builder guard rule is rewritten to refuse any 'check' subverb that is not read-only (list, run, affected-free status), taken from the parser's own subcommands so a new verb is refused by default; an unreadable term list is a hold with a line saying so, an absent one a one-line notice (as T-4783 did for the train). likely outcome: about 120 lines and one test class per path, each red first. fails if: a path cannot call the holds without a full gate run that would double a ship's time (then call only the cheap holds there and say which gate is not run, in the output and the brief). 2) Remove the paths: make serve, pr and release call 'sampo lane train' as a subprocess; likely outcome: least code, one path; fails if: serve's integrate is used where a train's gate run is too slow or recursion with the server's own lock deadlocks. 3) use what exists: lanes.private_refusal, train._held, the guard's builder-session detection (the rule that already refuses check add); likely outcome: no new scan code, only new callers; fails if: private_refusal's arguments assume a lane record that a pull request or release merge does not have. 4) do less: only (a), the builder's check rm; fails if: the next private term lands through serve or a pull request. Choice 1 with 3 (80%); measure the added time on each path and report it.
## Risks and rollback
Risk: a hold added to serve's integrate path stalls headless runs: holds must print the reason and leave the lane intact, never loop. Risk: the builder rule refuses a read-only check verb builders need (sampo check list): test the allowed ones too. Risk: fail-open on error, the same defect T-4783's first version had: every git call and scan feeding a hold checks its return code, and a test makes each fail. Rollback: revert the commit.
Blast radius (sampo graph blast): unknown, no co-change history for release.py.
## Execution prompt
## Steps
1. [x] prove each of the four red with a test (invented term, temp repos); one shared holds function; guard rule from the parser's verbs; fail closed with a failing-call test per hold; time each path before and after; map note in files-lib-5
## Resume here
<!-- auto -->
- 2026-11-16T20:27:49Z steps 1/1 done
- git: worktree-agent-abee5effee7a74307; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/sync.py, plugin/lib/sampo/train.py, plugin/lib/sampo/release.py, plugin/tests/test_private_terms.py, .fm-scratch/probe11.py, .fm-scratch/try12.sh, plugin/tests/test_guard.py, plugin/lib/fmguard.py
## Docs impact
docs/map/files-lib-5.md (the shared `land_holds`, `private_list` statuses, builder check confine, the computed command word)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 128 tests in 16.0s (97 jobs, 8 at a time; slowest: DesignRace 6s, SelfChangeGate 6s, Land 3s; cpu 67.5 s; waited 11 s of 16 s wall for a slot (72%), 23 s summed over jobs); 291 more green in the cache / OK [ran] [tree 9a37fa0e9d2c] [world c30dcdb9a4] (2026-11-16T09:36:19Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → ✗ exit 1 · Ran 425 tests in 46.3s (244 jobs, 8 at a time; slowest: ScriptReadSpeed 10s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 7s; cpu 178.1 s; waited 32 s of 46 s wall for a slot (69%), 35 s summed over jobs) / FAILED (2 classes: test_lane_train.PrivateTerm.test_no_term_list_asks_nothing_of_a_clean_lane_and_the_train_says_so, test_lane_train.PrivateTerm.test_no_term_list_but_a_secrets_file_says_that_only_its_values_were_scanned) [ran] [tree 93d714c9224b] [world c30dcdb9a4] (2026-11-16T09:51:21Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 204 tests in 36.2s (197 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, OneId 5s, Land 5s; cpu 156.6 s; waited 31 s of 36 s wall for a slot (86%), 32 s summed over jobs); 221 more green in the cache / OK [ran] [tree 60b5b9f2f572] [world c30dcdb9a4] (2026-11-16T09:52:44Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 246 tests in 152.6s (165 jobs, 8 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, PostMergeVerify 6s, ProbeProvisional 4s; cpu 104.7 s; waited 147 s of 153 s wall for a slot (96%), 709 s summed over jobs); 181 more green in the cache / OK [ran] [tree 0bb888f53f07] [world c30dcdb9a4] (2026-11-16T10:12:41Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 333 tests in 50.6s (194 jobs, 8 at a time; slowest: ScriptReadSpeed 10s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 8s, RaceEvidence 8s; cpu 151.5 s; waited 44 s of 51 s wall for a slot (87%), 169 s summed over jobs); 95 more green in the cache / OK [ran] [tree 5a1d29fe3884] [world c30dcdb9a4] (2026-11-16T16:09:11Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 270 tests in 407.2s (180 jobs, 8 at a time; slowest: ScriptReadSpeed 10s, OneId 9s, PrivateTerm 8s; cpu 150.2 s; waited 401 s of 407 s wall for a slot (98%), 3018 s summed over jobs); 78 more green in the cache; joined 6 (82 tests green in a run beside this one) / OK [ran] [tree 4adf5be7b7e5] [world c30dcdb9a4] (2026-11-16T16:30:03Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 57 tests in 6.9s (5 jobs, 8 at a time; slowest: ScriptCache 3s, Land 3s, PlanRace 1s; cpu 11.2 s); 373 more green in the cache / OK [ran] [tree a5bab0d410db] [world c30dcdb9a4] (2026-11-16T16:32:12Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 67 tests in 29.8s (48 jobs, 8 at a time; slowest: Land 7s, ProbeDown 3s, PostMergeVerify.test_the_real_detached_runner_verifies_a_landed_merge 1s; cpu 22.2 s; waited 20 s of 30 s wall for a slot (68%), 114 s summed over jobs); 363 more green in the cache / OK [ran] [tree 9f9407e2370e] [world c30dcdb9a4] (2026-11-16T16:57:08Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 27 tests in 9.1s (6 jobs, 8 at a time; slowest: Land 4s, ProbeProvisional 4s, LanePrecheck 3s; cpu 15.7 s); 403 more green in the cache / OK [ran] [tree 33e016906acf] [world c30dcdb9a4] (2026-11-16T17:19:59Z)
- (step 1) `python3 plugin/tests/run.py test_guard_verb test_guard_exec_vectors -k loop -k confined` → exit 0 · Ran 3 tests in 1.7s (2 jobs, 8 at a time; slowest: BuilderCheckConfine 0s, ComputedVerb 0s; cpu 0.9 s) / OK [ran] [tree 257be22a139e] [world c30dcdb9a4] (2026-11-16T17:47:05Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k computed_command_word -k never_read_from_a_credited` → exit 0 · Ran 3 tests in 0.9s (2 jobs, 8 at a time; slowest: KnownVars 0s, ComputedVerb 0s; cpu 0.8 s) / OK [ran] [tree 257be22a139e] [world c30dcdb9a4] (2026-11-16T17:47:08Z)
- (step 1) `python3 plugin/tests/run.py test_guard_verb -k no_word_of_the_verb_chain` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 8 at a time; slowest: ComputedVerb 0s; cpu 0.9 s) / OK [ran] [tree 95493bb5f726] [world c30dcdb9a4] (2026-11-16T18:00:34Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_guard_verb test_guard_exec_vectors` → exit 0 · Ran 89 tests in 20.1s (27 jobs, 8 at a time; slowest: Mutation 11s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 4s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 4s; cpu 34.7 s); 485 more green in the cache / OK [ran] [tree 719c7d6bcc31] [world c30dcdb9a4] (2026-11-16T19:01:33Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_guard_verb test_guard_exec_vectors test_guard_interp_leftovers test_guard_pipes` → exit 0 · Ran 110 tests in 14.3s (27 jobs, 8 at a time; slowest: Mutation 9s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 4s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 3s; cpu 31.9 s); 494 more green in the cache / OK [ran] [tree 265b89ac993d] [world c30dcdb9a4] (2026-11-16T19:42:50Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_guard_verb test_guard_exec_vectors test_guard_interp_leftovers test_guard_pipes` → exit 0 · Ran 575 tests in 96.3s (126 jobs, 8 at a time; slowest: Mutation 16s, ScriptReadSpeed 10s, LaneAutoFocus 7s; cpu 74.9 s; waited 92 s of 96 s wall for a slot (95%), 549 s summed over jobs) / OK [ran] [tree ef5de2982904] [world c30dcdb9a4] (2026-11-16T20:02:35Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_guard_hardening test_guard_cases` → exit 0 · Ran 43 tests in 8.2s (14 jobs, 8 at a time; slowest: Hook 1s, PluginChanges 0s, CredentialReadHook 0s; cpu 7.1 s); 540 more green in the cache / OK [ran] [tree beade71b065b] [world c30dcdb9a4] (2026-11-16T20:34:12Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_guard_hardening test_guard_cases` → exit 0 · Ran 95 tests in 10.7s (31 jobs, 8 at a time; slowest: Hook 2s, LaneAutoFocus.test_a_slow_focus_gives_up_by_its_deadline_and_frees_the_locks 1s, LaneAutoFocus.test_a_single_unfocusable_task_is_refused_by_the_command_that_focuses_it_there 1s; cpu 12.8 s; waited 5 s of 11 s wall for a slot (50%), 27 s summed over jobs); 490 more green in the cache / OK [ran] [tree e4890de7e759] [world c30dcdb9a4] (2026-11-16T20:52:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lanes test_guard_exec_vectors` → exit 0 · Ran 94 tests in 21.6s (77 jobs, 8 at a time; slowest: Land 4s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 2s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 2s; cpu 43.0 s; waited 12 s of 22 s wall for a slot (54%), 50 s summed over jobs); 352 more green in the cache / OK [ran] [tree 7c8ec073d24d] [world c30dcdb9a4] (2026-11-16T21:33:16Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_exec_vectors test_guard` → exit 0 · Ran 106 tests in 17.2s (24 jobs, 8 at a time; slowest: Mutation 9s, Oracle 3s, ScriptPipeShell 2s; cpu 24.3 s); 536 more green in the cache / OK [ran] [tree 7c8ec073d24d] [world c30dcdb9a4] (2026-11-16T21:33:16Z)
- (audit intent) `self + independent: one fm-reviewer over 12 rounds (shared land holds; unreadable term list; builder check confine; the computed command word read through the shell tokenizer; function headers; the expansion net and its verb set), each finding fixed test-first by the builder; round 13 verified by hand: the six verbs the table-built net no longer lists (lane, ask, standing, sensitive, drive, trust) give no finding even typed literally (probe through fmguard.findings on trunk and lane), so the net loses nothing; train 1116i's gate (451 affected modules) passed with it merged` → every path that moves a trunk (serve integrate, PR train, train) calls one shared hold, an unreadable private-term list holds and refuses ship and release, and a sampo verb the shell computes is read as sampo and refused when it can't be read [tree 7c8ec073d24d] (2026-11-16T21:33:16Z)
- (audit adversary) `self + independent: one fm-reviewer over 12 rounds (shared land holds; unreadable term list; builder check confine; the computed command word read through the shell tokenizer; function headers; the expansion net and its verb set), each finding fixed test-first by the builder; round 13 verified by hand: the six verbs the table-built net no longer lists (lane, ask, standing, sensitive, drive, trust) give no finding even typed literally (probe through fmguard.findings on trunk and lane), so the net loses nothing; train 1116i's gate (451 affected modules) passed with it merged` → tried joined literals (sa"mpo"), variables, $(…) and backtick expansions before gated verbs, function headers (function f if/while/until), xargs and loops, alias and BASH_ALIASES; each is refused or read to the same verdict as the literal command; the replay of 5000 recorded commands showed 0 loosened and 0 tightened (builder reports) [tree 7c8ec073d24d] (2026-11-16T21:33:16Z)
- (audit edge) `self + independent: one fm-reviewer over 12 rounds (shared land holds; unreadable term list; builder check confine; the computed command word read through the shell tokenizer; function headers; the expansion net and its verb set), each finding fixed test-first by the builder; round 13 verified by hand: the six verbs the table-built net no longer lists (lane, ask, standing, sensitive, drive, trust) give no finding even typed literally (probe through fmguard.findings on trunk and lane), so the net loses nothing; train 1116i's gate (451 affected modules) passed with it merged` → the net reads only verbs from the guard's own tables (USER_ONLY_FM, FM_GATED, FM_STORING) with a test scanning check_bash, _fm_stored and _fm_runs for verb literals; a verb compared another way (not a literal) is outside that scan, recorded as the weakest link; the net is linear in a command's words (400-expansion test) [tree 7c8ec073d24d] (2026-11-16T21:33:16Z)
## Log
- 2026-11-16T05:56:22Z created
- 2026-11-16T07:33:59Z also from T-4783's review: pr.py lands through gh pr merge with no private-term check; an empty or unreadable term list passes silently at ship too
- 2026-11-16T09:19:37Z planned: it has criteria and steps
- 2026-11-16T09:19:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4785.builder.md
- 2026-11-16T09:19:57Z focused
- 2026-11-16T09:19:57Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-16T09:37:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T09:55:24Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T10:14:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:11:35Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:13:33Z scope widened (same root, same function): the guard's sampo-command reader (_line_literals/_fm_known, fmguard.py ~8547/~8798) trusts a value assigned anywhere on the line even when the assignment never runs before the call or runs in a subshell; measured with sampo guard try on 2026-11-16: '(V="status x"); sampo $V risk off', the same with pause off and mandate set, 'sampo $V risk off; V="status x"' and 'false && V="status x"; sampo $V risk off' are all ALLOWED for any session, while the plain lines are refused (self-authorize); the rm path sequences assignments correctly (its variants are refused). Round-4 review HIGH is an instance: V="check add"; sampo $V list
- 2026-11-16T16:33:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:57:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T17:21:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T17:47:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T18:12:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T18:13:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T19:03:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T19:43:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T20:04:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T20:34:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T20:53:01Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T21:31:28Z merged worktree-agent-abee5effee7a74307 in merge train
- 2026-11-16T21:33:30Z done
- 2026-11-16T21:35:09Z verified: the full suite is green on d24f70d71
- 2026-11-17T08:43:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abee5effee7a74307
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4783-review: Verdict: changes needed.** One fail-open the brief names; the rest is low.
- research T-4756-review: Verdict: changes needed.** The tip race below lets a lane skip the guard, self-change gate, private-term check and criteria. Pin that before land…
- T-4783 [SECURITY M, done, 1 steps] The multi-id merge train does not run the private-term check (T-3999) that the… — lesson: a runner that never raises turns a failure i…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 1 steps
## Close fields
CHANGELOG: Serve's integrate, the pull-request train and the train now share one landing hold (`lanes.land_holds`: private term, failed scan, guard, self-change gate), an unreadable private-term list holds a lane and refuses ship and release, a builder can no longer run gate-changing `sampo check` verbs, and the Bash guard reads a sampo verb the shell computes (joined literals, variables, expansions, function headers) through the shell tokenizer and fails closed, with a net that refuses an expansion followed by a gated verb, its verbs built from the guard's own tables (T-4785)
TITLE: One shared landing hold, unreadable term list fails closed, computed sampo verbs read and refused (T-4785)
LESSON: Every path that moves a trunk must call one shared hold function, not a copy of its checks; a gate that can read nothing must hold, never pass as an empty list; and a net's verb list is derived from the tables the checks use, with a test that scans the check sources, so a new gated verb fails a test rather than waiting for a review.
NUMBERS: guard replay of 5000 recorded commands: 0 loosened, 0 tightened (sampo replay --candidate HEAD); 1272 tests in the round-13 run (builder reports)
DOCS: docs/map/files-lib-5.md (the shared `land_holds`, `private_list` statuses, builder check confine, the computed command word)
WHY-NOT-CAUGHT: T-4783 added the private-term check to the train only, no test compared the holds across landing paths, and an unreadable term list read as an empty one; the guard matched sampo by its literal word, so a verb the shell builds passed, and the matrix had no computed-command-word rows. `IntegrateHolds`, `PrTrain`, the release/ship tests and the guard matrix now pin each path.
## Measurements
guard replay of 5000 recorded commands: 0 loosened, 0 tightened (sampo replay --candidate HEAD); 1272 tests in the round-13 run (builder reports)
## Why not caught
T-4783 added the private-term check to the train only, no test compared the holds across landing paths, and an unreadable term list read as an empty one; the guard matched sampo by its literal word, so a verb the shell builds passed, and the matrix had no computed-command-word rows. `IntegrateHolds`, `PrTrain`, the release/ship tests and the guard matrix now pin each path.
## Lessons
- Every path that moves a trunk must call one shared hold function, not a copy of its checks; a gate that can read nothing must hold, never pass as an empty list; and a net's verb list is derived from the tables the checks use, with a test that scans the check sources, so a new gated verb fails a test rather than waiting for a review.
## Files touched
- plugin/tests/test_guard_exec_vectors.py
- plugin/lib/fmguard.py
- plugin/tests/test_private_terms.py
- plugin/lib/sampo/core.py
- plugin/tests/test_parallel.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_pr_train.py
- plugin/tests/test_release_py.py
- plugin/tests/test_ship.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/pr.py
- plugin/lib/sampo/sync.py
- docs/map/files-lib-5.md
- plugin/tests/test_builder_wide_check.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_lanes.py
- .fm-scratch/time_holds.py
- plugin/tests/test_guard.py
- .fm-scratch/dbg.py
- .fm-scratch/dbg2.py
- .fm-scratch/dbg3.py
- .fm-scratch/dbg4.py
- .fm-scratch/dbg5.py
- .fm-scratch/try6.sh
- .fm-scratch/try7.sh
- plugin/tests/test_guard_verb.py
- .fm-scratch/try8.sh
