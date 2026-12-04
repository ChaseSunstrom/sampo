---
id: T-6797
type: CLEAN
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/outside.py, plugin/lib/sampo/fastbuild.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_outside.py, plugin/tests/fixtures/hostile/corpus.json, plugin/tests/test_wrapper_sets.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/sinks.py]
depends_on: []
source: followup
created: 2026-11-26T01:51:22Z
updated: 2026-11-29T02:47:42Z
asked: derived
batch: [T-5383, T-6217]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_fast_equiv.py plugin/tests/test_outside.py, python3 -m pytest -q plugin/tests/test_guard_hardening.py]
base: a1f413e4c9fa57a108e997c169376a3d99109427
base_tree: 3316cc167cc97be93033f188e03b8e79a840e601
predict_minutes: 7
predict_attempts: 1
plan0_at: 2026-11-27T20:22:03Z
plan0_scope: [plugin/lib/sampo/outside.py, plugin/lib/sampo/fastbuild.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_outside.py, plugin/tests/fixtures/hostile/corpus.json]
base_note: Calibration: this plan states Choice 68% where CLEAN M closes (24) held on the first finish 95% of the time: 27 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: 3f464ac7e161
ptier: normal
ptier_why: claimed M; 8 files; 98 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/fastbuild.py, 3 left out
verified: strong
unproven: [meaning]
pilot_reason: 
pilot_tip: d863fea226a9fbebcbbafc525481ea196c12ef54
pilot_code: d9e014d6089a
pilot_ok: []
pilot_for: tip:57f04871217cb6d31d047b8e67d1577b6f8b0a29
pilot_done_at: 2026-11-28T06:38:31Z
pilot_exc_tip: deb4bb50603db166a6fc340adb60e2b165da999d
pilot_exc_tries: 1
run_kept: ~/.claude/foreman.lanes/T-6797
resume_why: its builder stopped with nothing running in its lane for 1.0 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-27T22:47:54Z, run_unfinished@2026-11-28T04:45:13Z]
changes_asked: acf09e477c8f6f573
changes_asked_at: 2026-11-28T05:39:46Z
changes_asked_tree: 33cb01abbe28
pilot_done_for: tip:57f04871217cb6d31d047b8e67d1577b6f8b0a29
pilot_done_tip: 57f04871217cb6d31d047b8e67d1577b6f8b0a29
pilot_outcome: accepted
deferred_to: T-7596
deferred_tree: 3f464ac7e161
reviewed_tip: 57f04871217cb6d31d047b8e67d1577b6f8b0a29
accepted_tip: 57f04871217cb6d31d047b8e67d1577b6f8b0a29
accepted_at: 1795847910.2
lane_stop: merged 2026-11-28T06:58:03Z
---
# Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke…
## Raw request
> T-5383: Wrapper sets outside the guard drift from fmguard._WRAPPER_SPEC: hooks.py _CMD_WRAPPERS, cost.py, core.py and smith.py each keep their own; read the one table (T-4859 follow-up)
> (a follow-up captured on T-3431)
> T-6217: fastbuild.corpus and test_fast_equiv keep separate Agent probe case lists: one shared table both read, so an agent_ok change can't drift between them (T-5837 note)
## Interpretation
Reading 1: do T-5383, T-6217 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6797. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5383: Wrapper sets outside the guard drift from fmguard._WRAPPER_SPEC: hooks.py _CMD_WRAPPERS,… works — verify with `python3 plugin/tests/run.py -k wrapper_sets_single_source`
- [x] T-6217: fastbuild.corpus and test_fast_equiv keep separate Agent probe case lists: one shared… works — verify with `python3 plugin/tests/run.py -k agent_probe_cases_shared`
## Non-goals
## Approach (options → choice → why)
1. Batch as Reading 1: write the failing tests for T-5383 and T-6217 together, then point the wrapper sets and the Agent probe list at one shared table each, with -k tests per member. Likely outcome: both changes are small and touch separate files, so the gate run is the only shared step. 2. use what exists: fmguard._WRAPPER_SPEC for T-5383, and a shared case list read by fastbuild.corpus and test_fast_equiv for T-6217. Fails if: the four wrapper sets in hooks.py, cost.py, core.py and smith.py differ in content, so importing the spec changes behaviour and must be reconciled first. 3. do less: point only hooks.py _CMD_WRAPPERS at the spec and leave cost.py, core.py and smith.py alone. Likely outcome: drift remains in three files. Choice 1 (68%): both changes are small, and the test-first step will show any set difference before code changes, so batching saves a plan read and a gate run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] T-5383: Wrapper sets outside the guard drift from fmguard._WRAPPER_SPEC: hooks.py _CMD_WRAPPERS,…
2. [x] T-6217: fastbuild.corpus and test_fast_equiv keep separate Agent probe case lists: one shared…
## Resume here
<!-- auto -->
- 2026-11-28T05:36:01Z steps 2/2 done
- git: foreman/T-6797; 0 uncommitted
- failures met: sed: can't read fmguard.py: no such file or directory
## Docs impact
CHANGELOG.md: the T-6797 entry under Everything else (already on trunk); no other docs describe the wrapper set.
## Verification evidence
- (ac 2) `timeout 900 python3 plugin/tests/run.py -k agent_probe_cases_shared 2>&1 | tail -8` → ✗ exit 1 · Ran 1 tests in 1.7s (1 jobs, 8 at a time; slowest: Agents 0s; cpu 1.2 s) / FAILED (1 classes: test_fast_equiv.Agents) [ran] [tree cb99e019d2dd] [world c30dcdb9a4] (2026-11-27T20:24:32Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py -k wrapper_sets_single_source 2>&1 | tail -25` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 8 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.6 s) / OK [ran] [tree b9ec5d327b29] [world c30dcdb9a4] (2026-11-27T20:24:50Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py -k wrapper_sets_single_source 2>&1 | tail -25` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 8 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.6 s) / OK [ran] [tree b9ec5d327b29] [world c30dcdb9a4] (2026-11-27T20:24:50Z)
- (ac 2) `timeout 110 python3 plugin/tests/run.py -k agent_probe_cases_shared 2>&1 | tail -20` → exit 0 · Ran 1 tests in 15.0s (1 jobs, 16 at a time; slowest: Agents 13s; cpu 14.7 s) / OK [ran] [tree 7d954024df81] [world c30dcdb9a4] (2026-11-27T20:27:23Z)
- (step 2) `timeout 110 python3 plugin/tests/run.py -k agent_probe_cases_shared 2>&1 | tail -20` → exit 0 · Ran 1 tests in 15.0s (1 jobs, 16 at a time; slowest: Agents 13s; cpu 14.7 s) / OK [ran] [tree 7d954024df81] [world c30dcdb9a4] (2026-11-27T20:27:23Z)
- (step 1) `python3 plugin/tests/run.py -k wrapper_sets_single_source` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.3 s) / OK [ran] [tree 7d954024df81] [world c30dcdb9a4] (2026-11-27T20:27:28Z)
- (step 2) `python3 plugin/tests/run.py -k agent_probe_cases_shared` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 16 at a time; slowest: Agents 11s; cpu 12.0 s) / OK [ran] [tree 7d954024df81] [world c30dcdb9a4] (2026-11-27T20:27:43Z)
- (step 1) `python3 plugin/tests/run.py -k wrapper_sets_single_source` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.0 s) / OK [ran] [tree 27da91ed5b58] [world c30dcdb9a4] (2026-11-27T20:35:56Z)
- (step 2) `python3 plugin/tests/run.py -k agent_probe_cases_shared` → exit 0 · Ran 1 tests in 10.8s (1 jobs, 16 at a time; slowest: Agents 10s; cpu 10.3 s) / OK [ran] [tree 27da91ed5b58] [world c30dcdb9a4] (2026-11-27T20:36:08Z)
- (ac 1) `python3 plugin/tests/run.py -k wrapper_sets_single_source` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.2 s) / OK [ran] [tree a5de980df81c] [world c30dcdb9a4] (2026-11-27T20:44:31Z)
- (ac 2) `python3 plugin/tests/run.py -k agent_probe_cases_shared` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 1.2 s) / OK [ran] [tree a5de980df81c] [world c30dcdb9a4] (2026-11-27T20:44:31Z)
- (audit intent) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green (841 tests, cache reused the rest); the post-fix review was not re-run` → the shared table reads one object in five scans; the criteria pass [tree a5de980df81c] (2026-11-27T20:44:31Z)
- (audit adversary) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green (841 tests, cache reused the rest); the post-fix review was not re-run` → sudo/env/exec/time/xargs/npx flag holes traced and closed by test; /security-review not run [tree a5de980df81c] (2026-11-27T20:44:31Z)
- (audit edge) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green (841 tests, cache reused the rest); the post-fix review was not re-run` → rustup as a plain prefix, sudo -n, env -i (now no test run), the Agent cases skip without a binary [tree a5de980df81c] (2026-11-27T20:44:31Z)
- (audit operator) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green (841 tests, cache reused the rest); the post-fix review was not re-run` → the scans read a module alias; no new config or state [tree a5de980df81c] (2026-11-27T20:44:31Z)
- (audit maintainer) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green (841 tests, cache reused the rest); the post-fix review was not re-run` → test_budget_cases keeps its own table by decision; regex wrapper lists in risk.py and hooks left as follow-up [tree a5de980df81c] (2026-11-27T20:44:31Z)
- (audit intent) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green; the post-fix review was not re-run` → the shared table reads one object in five scans; the criteria pass [tree a5de980df81c] (2026-11-27T20:44:58Z)
- (audit adversary) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green; the post-fix review was not re-run` → sudo/env/exec/time/xargs/npx flag holes traced and closed by test; /security-review not run [tree a5de980df81c] (2026-11-27T20:44:58Z)
- (audit edge) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green; the post-fix review was not re-run` → rustup as a plain prefix, sudo -n, env -i (now no test run), the Agent cases skip without a binary [tree a5de980df81c] (2026-11-27T20:44:58Z)
- (audit operator) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green; the post-fix review was not re-run` → the scans read a module alias; no new config or state [tree a5de980df81c] (2026-11-27T20:44:58Z)
- (audit maintainer) `fresh reviewer pass on the first diff (changes needed: sudo flag hole, rustup, Agent cases skip, budget duplicate, out-of-scope regexes); fixed test-first: any wrapper's flag = no test run, rustup excluded, sharing check split from the binary-gated agreement check; criterion verifies and affected modules re-run green; the post-fix review was not re-run` → test_budget_cases keeps its own table by decision; regex wrapper lists in risk.py and hooks left as follow-up [tree a5de980df81c] (2026-11-27T20:44:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8d9cc54db556] (2026-11-27T21:11:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8d9cc54db556] (2026-11-27T21:11:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8d9cc54db556] (2026-11-27T21:11:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a6dadf1b3127] (2026-11-27T21:19:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a6dadf1b3127] (2026-11-27T21:19:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a6dadf1b3127] (2026-11-27T21:20:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a6dadf1b3127] (2026-11-27T21:20:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 58102cba6678] (2026-11-27T21:26:03Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree b671dd2a690f] (2026-11-27T21:45:10Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree b671dd2a690f] (2026-11-27T22:52:07Z)
- (step 1) `python3 plugin/tests/run.py -k wrapper_sets` → exit 0 · Ran 6 tests in 1.9s (2 jobs, 16 at a time; slowest: WrapperSetsSingleSource 0s, InterpreterSystemWritesRoundThree 0s; cpu 1.5 s) / OK [ran] [tree 28b3f3e9121c] [world c30dcdb9a4] (2026-11-27T23:04:08Z)
- (audit intent) `sampo:fm-reviewer a1d74e099adfe930e` → approve with nits, 1 finding [tree 4d134d3dde38] (2026-11-27T23:45:00Z)
- (audit adversary) `sampo:fm-reviewer a1d74e099adfe930e` → approve with nits, 0 findings [tree 4d134d3dde38] (2026-11-27T23:45:00Z)
- (audit edge) `sampo:fm-reviewer a1d74e099adfe930e` → approve with nits, 0 findings [tree 4d134d3dde38] (2026-11-27T23:45:00Z)
- (audit operator) `sampo:fm-reviewer a1d74e099adfe930e` → approve with nits, 0 findings [tree 4d134d3dde38] (2026-11-27T23:45:00Z)
- (audit maintainer) `sampo:fm-reviewer a1d74e099adfe930e` → approve with nits, 3 findings [tree 4d134d3dde38] (2026-11-27T23:45:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9222a9f63e89] (2026-11-28T01:19:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9222a9f63e89] (2026-11-28T01:19:51Z)
- (step 1) `python3 plugin/tests/run.py -k wrapper_sets_single_source` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.4 s) / OK [ran] [tree 9222a9f63e89] [world c30dcdb9a4] (2026-11-28T04:52:28Z)
- (step 2) `python3 plugin/tests/run.py -k agent_probe_cases_shared` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 1.3 s) / OK [ran] [tree 9222a9f63e89] [world c30dcdb9a4] (2026-11-28T04:52:32Z)
- (step 2) `python3 plugin/tests/run.py -p 'test_fast_equiv*' -p 'test_outside*' -p 'test_guard_hardening*' -p 'test_wrapper_sets*'` → exit 0 · Ran 138 tests in 262.9s (94 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 62s, Outward.test_schedulers_and_guarded_tools_defer 24s, Reads.test_proc_and_letter_case_reads_go_to_the_guard 16s; cpu 387.1 s; waited 228 s of 263 s wall for a slot (87%), 2394 s summed over jobs; left free slots to others: a priority run 4 s of 263 s wall) / OK [ran] [tree 9222a9f63e89] [world c30dcdb9a4] (2026-11-28T04:56:56Z)
- (step 1) `python3 plugin/tests/run.py -k wrapper_sets_single_source` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.3 s) / OK [ran] [tree 33cb01abbe28] [world c30dcdb9a4] (2026-11-28T05:22:06Z)
- (step 2) `python3 plugin/tests/run.py -p 'test_wrapper_sets*' -p 'test_close_one_view*' -p 'test_plan_gate_reads*' -p 'test_release*' -p 'test_guard_hardening*' -p 'test_fast_equiv*' -p 'test_outside*'` → exit 0 · Ran 294 tests in 502.8s (185 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 55s, Outward.test_schedulers_and_guarded_tools_defer 23s, Reads.test_proc_and_letter_case_reads_go_to_the_guard 15s; cpu 477.8 s; waited 478 s of 503 s wall for a slot (95%), 6623 s summed over jobs; left free slots to others: a priority run 40 s of 503 s wall) / OK [ran] [tree 33cb01abbe28] [world c30dcdb9a4] (2026-11-28T05:30:30Z)
- (step 2) `python3 plugin/tests/run.py -p 'test_wrapper_sets*' -p 'test_guard.py' -p 'test_guard_cases.py' -p 'test_fast_equiv*' -p 'test_outside*' -p 'test_close_one_view*' -p 'test_plan_gate_reads*' -p 'test_release*' -p 'test_guard_hardening*'` → exit 0 · Ran 676 tests in 87.8s (297 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 49s, Outward.test_schedulers_and_guarded_tools_defer 22s, Reads.test_proc_and_letter_case_reads_go_to_the_guard 14s; cpu 564.5 s; waited 71 s of 88 s wall for a slot (81%), 556 s summed over jobs; left free slots to others: a priority run 2 s of 88 s wall) / OK [ran] [tree 3f464ac7e161] [world c30dcdb9a4] (2026-11-28T05:45:06Z)
- (step 1) `python3 plugin/tests/run.py -k wrapper_sets_single_source` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: WrapperSetsSingleSource 0s; cpu 1.0 s) / OK [ran] [tree 3f464ac7e161] [world c30dcdb9a4] (2026-11-28T05:45:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3f464ac7e161] (2026-11-28T06:38:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3f464ac7e161] (2026-11-28T06:38:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3f464ac7e161] (2026-11-28T06:38:23Z)
- (audit intent) `fm audit run (findings deferred to T-7596)` → ok [tree 3f464ac7e161] (2026-11-28T06:38:24Z)
- (audit adversary) `fm audit run (findings deferred to T-7596)` → ok [tree 3f464ac7e161] (2026-11-28T06:38:25Z)
- (audit intent) `Read the merged core.py _is_test_run and _wrapper_flag_takes_no_value, the one WRAPPER_NAMES set and its readers in cost, hooks, sinks, smith, the AGENT_PROBE table shared with test_fast_equiv; checked each part of the criterion: one shared set, boolean flags keep the run, valued flags after a wrapper fail closed` → pass: the code matches the stated rule; one regression noted under adversary [tree 1a93bd215ca8] (2026-11-29T02:35:51Z)
- (audit adversary) `Read the classifier as an attacker would: python -W/-X/-c/- and -- hide the script, valued wrapper flags fail closed, npx and bunx anywhere before the command word are no test run, flock out of the shared set; probed nothing live. Found no bypass that makes a non-test run count as a test run; found that nice with a separate value (nice -n 10 python3 plugin/tests/run.py) is read as no test run, verified by calling _is_test_run in the main checkout` → pass with note: no bypass (the change only fails closed); the nice -n 10 form regressed to no-test-run, filed to T-5107's follow-ups [tree 1a93bd215ca8] (2026-11-29T02:35:53Z)
- (audit edge) `Read the boundaries: no words, a lone wrapper, timeout with a digit duration then a flag (refused), nice -10 and nice -n, python with no script, python -m pytest and python -Bc, the empty part; probed nice -n 10 python3 plugin/tests/run.py (False), nice -10 python3 plugin/tests/run.py (True), timeout 10 pytest -q (True), python3 -m pytest (True)` → pass with note: edges read as the rule says; the nice -n separate-value form is the one miss, noted above [tree 1a93bd215ca8] (2026-11-29T02:35:56Z)
- (audit maintainer) `Read the one table WRAPPER_NAMES and its four readers, the _WRAPPER_BOOL_FLAGS table and its comment, the AGENT_PROBE table moved into fastbuild and its use in test_fast_equiv; the test_wrapper_sets module pins the readers to the one table` → pass: one source of truth for the wrapper names; the flag table is documented beside it [tree 1a93bd215ca8] (2026-11-29T02:35:58Z)
- (audit operator) `Read the classifier: a loop over the words of one shell part with string tests, no subprocess or file read; the wrapper set grew by a few names, the hook path cost is the same per call` → pass: no new subprocess, read or scan per call [tree 1a93bd215ca8] (2026-11-29T02:36:00Z)
- (ac 2) `python3 plugin/tests/run.py -k agent_probe_cases_shared` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 1.4 s; waited 10 s of 12 s wall for a slot (83%), 10 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:46:38Z)
## Log
- 2026-11-26T01:51:22Z created
- 2026-11-27T14:01:45Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:01:54Z planning pass: scope plugin/lib/sampo/outside.py, plugin/lib/sampo/fastbuild.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_outside.py, plugin/tests/fixtures/hostile/corpus.json
- 2026-11-27T20:22:01Z lane: ~/.claude/foreman.lanes/T-6797 on foreman/T-6797
- 2026-11-27T20:22:03Z focused
- 2026-11-27T20:22:03Z predicted from its closes: 7 min, 1 attempt(s)
- 2026-11-27T20:22:18Z focused
- 2026-11-27T20:24:15Z set scope=['plugin/lib/sampo/outside.py', 'plugin/lib/sampo/fastbuild.py', 'plugin/tests/test_fast_equiv.py', 'plugin/tests/test_outside.py', 'plugin/tests/fixtures/hostile/corpus.json', 'plugin/tests/test_wrapper_sets.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/sinks.py']
- 2026-11-27T20:24:16Z scope widened: test_wrapper_sets.py (T-5383's failing test) and the four scans that read core.WRAPPER_NAMES; the one-table fix needs them
- 2026-11-27T20:44:17Z follow-ups settled: f-6f97c631 dropped
- 2026-11-27T20:45:11Z affected tests waived: the affected set is 80 of 741 files, too long for a close (the hook forbids sampo check in a lane); the modules that touch the change ran green on this tree (test_hooks, test_sinks, test_cost, test_co
- 2026-11-27T20:45:23Z done
- 2026-11-27T20:45:35Z committed 6a7d74977 (9 files)
- 2026-11-27T21:06:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T21:45:16Z lane pilot: changes needed: intent, edge, operator, maintainer with no fix round run (the lane holds uncommitted work before the fix session (plugin/tests/test_wrapper_sets.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T22:34:48Z lane pilot: reviewed at b3ee35be4525, changes needed: waiting for the builder's next commit
- 2026-11-27T23:05:22Z scope: CHANGELOG.md line 13 described the old flag rule (every flag after a wrapper is no test run); it now names the boolean-flag rule this fix adds
- 2026-11-27T23:06:09Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T01:19:53Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 3 fix rounds (fm audit run: no verdict for adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T02:08:47Z lane pilot: reviewed at d863fea226a9, changes needed: waiting for the builder's next commit
- 2026-11-28T02:58:52Z lane pilot: reviewed at d863fea226a9, changes needed: waiting for the builder's next commit
- 2026-11-28T05:11:56Z scope: the boolean-flag rule (_WRAPPER_BOOL_FLAGS) is the classifier's half of the one-table change: the shared set adds sudo/doas/nice flags the classifier must read; intent lens flagged it, kept and pinned by tests
- 2026-11-28T05:17:19Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T06:43:17Z blocked: its builder stopped with nothing running in its lane for 1.0 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T06:58:03Z merged foreman/T-6797 in merge train
- 2026-11-29T00:16:21Z lane removed: ~/.claude/foreman.lanes/T-6797
- 2026-11-29T02:35:45Z scope: CHANGELOG.md (the entry) is outside the scope globs; the one-line changelog for this batch's wrapper change, the only edit there
- 2026-11-29T02:35:46Z lesson: a flag after any wrapper hides the command word, so a shared wrapper set must fail closed on flags; a name that strips only a sub-form cannot be a plain prefix
## Follow-ups captured
- [dropped: duplicate: filed as T-7464] FEATURE: fastbuild._rm_tree (~721-727): a top-level workdir entry that is a symlink gets its entries chmod 0700 before rmtree refuses the link; pre-existing, found in the T-6797 review (f-6f97c631 folded)
- [ ] FEATURE: Wrapper scans in hooks.py (~8431), cost.py (~408), smith.py (~977, ~1116) and sinks.py (~326) skip npx/bunx to the next word, so npx pytest reads as the command pytest there; core's _is_test_run now refuses it (T-6797 re-audit) (f-43be9eb3 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- T-6855 [FEATURE M, blocked, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silen…
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- similar finished tasks took 4–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_outside.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_fast_equiv.py; re-ground the plan against them before editing
## Behaviour lock
existing: the scan modules' suites (test_hooks, test_sinks, test_cost, test_cost_sources, test_ci_watch, test_risk, test_smith_lib, test_smith_verify, test_core, test_fast_equiv, test_outside, test_guard_hardening; 1099 tests green before the change, 841 after the flag fix, cache-reused rest) pin the scan behaviour; the new tests in test_wrapper_sets are written red first
## Measurements
NUMBERS: none: module-level alias, no added work per call; the flag guard adds one comparison per flag word
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a flag after any wrapper hides the command word: a shared wrapper set must fail closed on flags, and own-kind names that strip only a sub-form (rustup run) can't be plain prefixes
## Files touched
- plugin/tests/test_wrapper_sets.py
- plugin/tests/test_fast_equiv.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/sinks.py
- plugin/lib/sampo/fastbuild.py
## Close fields
CHANGELOG: Command wrappers are one shared set in every sampo scan, and a wrapper's boolean flags keep its test run (sudo -nE, env -i -0, time -p, nice -10) while a valued flag after a wrapper (sudo -u, env -u, xargs -I) is never read as a test run; the Agent probe table is shared by the corpus and the tests (T-6797).
TITLE: Wrapper sets and the Agent probe table each have one source (T-6797)
LESSON: A flag after any wrapper hides the command word, so a shared wrapper set must fail closed on flags; a name that strips only a sub-form cannot be a plain prefix.
NUMBERS: none: a classifier and a shared-table change with no timing metric
DOCS: CHANGELOG.md (the entry); no other docs describe the wrapper set
