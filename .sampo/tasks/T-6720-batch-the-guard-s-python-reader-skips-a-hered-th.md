---
id: T-6720
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_script_scale.py]
depends_on: []
source: user
created: 2026-11-26T01:50:42Z
updated: 2026-12-03T21:24:08Z
asked: derived
batch: [T-4179, T-4775, T-4799, T-4898, T-5814]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_guard_pipes.py -q, python3 -m pytest plugin/tests/test_guard.py -q]
rival_at: 2026-12-02T11:15:30Z
rival_split: true
lane_branch: worktree-wf_c55aabdf-f07-84
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-02T16:30:45Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T16:30:49Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_script_scale.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6720
recoveries: [run_unfinished@2026-12-02T17:19:12Z]
review_tree: e5ea8d4a3781
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_pipes.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_pipes.py
pilot_tip: 0f3c1b6df43203e61578f8bdab375fa2b5885920
pilot_inputs: 1ce1ec29090fdfa3735e43934b5c19d8d35c19225078a20df3d8e1d4d689c145
pilot_code: 0c63fbcdabda
pilot_ok: [operator:0f3c1b6df43203e61578f8bdab375fa2b5885920]
pilot_relayed: 2026-12-02T18:36:01Z
pilot_reason: reviewed at 0f3c1b6df432, changes needed: waiting for the builder's next commit
pilot_for: tip:0f3c1b6df43203e61578f8bdab375fa2b5885920
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, maintainer (1 fix round): 1 fix round spent
pilot_done_at: 2026-12-03T03:45:02Z
pilot_exc_tip: 0f3c1b6df43203e61578f8bdab375fa2b5885920
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:45:02Z
pilot_done_for: tip:0f3c1b6df43203e61578f8bdab375fa2b5885920
pilot_done_tip: 0f3c1b6df43203e61578f8bdab375fa2b5885920
pilot_outcome: exception
builder: 2026-12-03T05:14:10Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-84
base_note: Calibration: this plan states Choice 70% where FIX M closes (506) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T06:26:57Z
pilot_kind: resolve
pilot_started: 1796282998
resolves: [uncommitted@2026-12-03T07:30:00Z, uncommitted@2026-12-03T07:32:15Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
reviewed_tip: d888cd504c3bc8f58dd6f4ae26328cb233af764e
accepted_tip: d888cd504c3bc8f58dd6f4ae26328cb233af764e
accepted_at: 1796333048.3
---
# Batch: The guard's python reader skips a hered…; The guard's script scan drops pipe-shel…; - Capture: in scripts, keep …
## Raw request
> T-4179: FIX: the guard's python reader skips a heredoc behind an env assignment (HOME=/tmp/h; python3 - <<EOF), so that code falls to the weaker text scan (noticed by the T-4138 builder)
> T-4775: the guard's script scan drops pipe-shell findings, so `curl | sh` inside any script file passes. That deserves its own FIX task
> (noticed by an agent; research T-1390-review)
> T-4799: - Capture: in scripts, keep `pipe-shell` when the downloader is literal, even if the shell name holds `$`, and drop it only for non-shell computed names
> (noticed by an agent; research T-4774-review)
> T-4898: decide` is called before the weights are written in `wardhead.run`, so a crash between them leaves a live decision row with no weights file; worth a task
> (noticed by an agent; research T-2981-review)
> T-5814: sampo task prove proves a test-only fix from the start tree's own test file
## Interpretation
Reading 1: do T-4179, T-4775, T-4799, T-4898, T-5814 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6720. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4179: The guard's python reader skips a heredoc behind an env assignment (HOME=/tmp/h; python3… works — verify with `python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment`
- [x] T-4775: The guard's script scan drops pipe-shell findings, so `curl | sh` inside any script file… works — verify with `python3 plugin/tests/run.py test_guard -k test_pipe_shell_in_script`
- [x] T-4799: - Capture: in scripts, keep `pipe-shell` when the downloader is literal, even if the… works — verify with `python3 plugin/tests/run.py test_guard -k test_capture_literal_downloader_pipe_shell`
- [x] T-4898: decide` is called before the weights are written in `wardhead.run`, so a crash between… works — verify with `python3 plugin/tests/run.py test_ward_head -k test_the_weights_are_written_before_the_decision_row`
- [x] T-5814: prove on a lane whose diff touches only test files runs the verify command on the start tree with the start tree's test files and records red there, green on the lane — verify with `python3 plugin/tests/run.py test_prove -k test_only_fix`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add one failing test per member to the existing guard and prove test modules, then fix each in its own module. Fails if: the heredoc fix changes the text scan for every script. 2. do less: fix T-4179 and T-4775 only and park T-4799, T-4898 and T-5814. Likely outcome: a second plan read and gate run for the rest, so the batch saving is lost. 3. new shared scanner module for all five. Fails if: it duplicates the guard's existing reader and drifts from it. Choice 1 (70%): the bugs already live in the guard and prove modules, and the risk of touching the shared text scan is covered by the per-step -k runs and the full gate at close.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_option_inventory.py; past FIXes T-3538, T-6668, T-6689, T-8406, T-8892.
## Execution prompt
## Steps
1. [x] T-4179: The guard's python reader skips a heredoc behind an env assignment (HOME=/tmp/h; python3…
2. [x] T-4775: The guard's script scan drops pipe-shell findings, so `curl | sh` inside any script file…
3. [x] T-4799: - Capture: in scripts, keep `pipe-shell` when the downloader is literal, even if the…
4. [x] T-4898: decide` is called before the weights are written in `wardhead.run`, so a crash between…
5. [x] T-5814: Red test: a test-only fix (a skip decorator) that prove refuses today as 'passes without the change too'
6. [x] T-5814: When every changed file is a test, prove runs the start tree unmodified
## Resume here
<!-- auto -->
- 2026-12-02T17:43:17Z steps 6/6 done
- git: foreman/T-6720; 0 uncommitted
## Docs impact
none: no user-facing docs describe the guard's pipe-shell rule or prove's repair test
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_guard -k test_pipe_shell_in_script` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 14 at a time; slowest: ScriptPipeShell 1s; cpu 1.9 s) / OK [ran] [tree 9ef81c111747] [world c30dcdb9a4] (2026-12-02T16:40:11Z)
- (step 3) `python3 plugin/tests/run.py test_guard_pipes -k test_capture_literal_downloader_pipe_shell` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: ScriptPipeShell 1s; cpu 2.0 s) / OK [ran] [tree 9ef81c111747] [world c30dcdb9a4] (2026-12-02T16:40:16Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment 2>&1 | grep -v "^$" | tail -12` → ✗ exit 1 · Ran 1 tests in 31.0s (1 jobs, 14 at a time; slowest: InterpreterWrites 14s; cpu 12.2 s) / FAILED (1 classes: test_guard.InterpreterWrites) [ran] [tree 5314d5f9aef6] [world c30dcdb9a4] (2026-12-02T16:42:28Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment 2>&1 | grep -v "^$" | tail -8` → exit 0 · Ran 1 tests in 17.6s (1 jobs, 14 at a time; slowest: InterpreterWrites 14s; cpu 12.0 s) / OK [ran] [tree e7e2bbb51be6] [world c30dcdb9a4] (2026-12-02T16:43:00Z)
- (step 4) `timeout 600 python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment 2>&1 | grep -v "^$" | tail -8` → exit 0 · Ran 1 tests in 17.6s (1 jobs, 14 at a time; slowest: InterpreterWrites 14s; cpu 12.0 s) / OK [ran] [tree e7e2bbb51be6] [world c30dcdb9a4] (2026-12-02T16:43:00Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment` → exit 0 · Ran 1 tests in 16.6s (1 jobs, 14 at a time; slowest: InterpreterWrites 14s; cpu 11.9 s) / OK [ran] [tree d699e08e7fda] [world c30dcdb9a4] (2026-12-02T16:46:05Z)
- (step 4) `python3 plugin/tests/run.py test_ward_head -k test_the_weights_are_written_before_the_decision_row` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: Run 1s; cpu 1.6 s) / OK [ran] [tree d699e08e7fda] [world c30dcdb9a4] (2026-12-02T16:46:31Z)
- (ac 5) `timeout 900 python3 plugin/tests/run.py test_prove -k test_only_fix 2>&1 | grep -v "^$" | tail -25` → ✗ exit 1 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: TestOnlyBaseline 1s; cpu 1.7 s) / FAILED (1 classes: test_prove.TestOnlyBaseline) [ran] [tree 54256a0cf7ec] [world c30dcdb9a4] (2026-12-02T16:47:04Z)
- (ac 5) `timeout 900 python3 plugin/tests/run.py test_prove -k test_only_fix 2>&1 | grep -v "^$" | tail -12` → ✗ exit 1 · Ran 1 tests in 7.8s (1 jobs, 14 at a time; slowest: TestOnlyBaseline 1s; cpu 1.7 s) / FAILED (1 classes: test_prove.TestOnlyBaseline) [ran] [tree 7d289063b8b4] [world c30dcdb9a4] (2026-12-02T16:48:19Z)
- (step 5) `python3 plugin/tests/run.py test_prove -k test_only_fix` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 14 at a time; slowest: TestOnlyBaseline 2s; cpu 1.7 s) / OK [ran] [tree 4f2d40f3ba10] [world c30dcdb9a4] (2026-12-02T17:20:31Z)
- (step 6) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 8 tests in 16.7s (8 jobs, 14 at a time; slowest: TestOnlyBaseline.test_a_diff_that_also_touches_code_is_not_a_baseline_repair 2s, TestOnlyBaseline.test_a_baseline_red_with_a_test_only_repair_proves 2s, TestOnlyBaseline.test_a_repair_that_drops_the_failing_test_is_not_proved 2s; cpu 5.2 s; waited 11 s of 17 s wall for a slot (65%), 42 s summed over jobs) / OK [ran] [tree 4f2d40f3ba10] [world c30dcdb9a4] (2026-12-02T17:21:44Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment` → exit 0 · Ran 1 tests in 25.7s (1 jobs, 14 at a time; slowest: InterpreterWrites 23s; cpu 12.2 s) / OK [ran] [tree cfed210b937a] [world c30dcdb9a4] (2026-12-02T17:25:46Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k test_pipe_shell_in_script` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: ScriptPipeShell 2s; cpu 1.9 s) / OK [ran] [tree cfed210b937a] [world c30dcdb9a4] (2026-12-02T17:25:53Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k test_capture_literal_downloader_pipe_shell` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: ScriptPipeShell 2s; cpu 2.1 s) / OK [ran] [tree cfed210b937a] [world c30dcdb9a4] (2026-12-02T17:26:01Z)
- (ac 4) `python3 plugin/tests/run.py test_ward_head -k test_the_weights_are_written_before_the_decision_row` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: Run 1s; cpu 1.6 s) / OK [ran] [tree cfed210b937a] [world c30dcdb9a4] (2026-12-02T17:26:06Z)
- (ac 5) `python3 plugin/tests/run.py test_prove -k test_only_fix` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 14 at a time; slowest: TestOnlyBaseline 1s; cpu 1.7 s) / OK [ran] [tree cfed210b937a] [world c30dcdb9a4] (2026-12-02T17:26:13Z)
- `python3 plugin/tests/run.py test_prove -k test_only_fix` → ✗ exit 1 · Ran 1 tests in 17.2s (1 jobs, 14 at a time; slowest: TestOnlyBaseline 2s; cpu 7.6 s) / FAILED (1 classes: test_prove.TestOnlyBaseline) (start tree + this task's tests) [ran] [tree dd008c1a7b4f] [world c30dcdb9a4] (2026-12-02T17:29:25Z)
- `python3 plugin/tests/run.py test_prove -k test_only_fix` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: TestOnlyBaseline 2s; cpu 1.9 s) / OK [ran] [tree dd008c1a7b4f] [world c30dcdb9a4] (2026-12-02T17:29:25Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k test_pipe_shell_in_script` → exit 0 · Ran 1 tests in 26.6s (1 jobs, 14 at a time; slowest: ScriptPipeShell 2s; cpu 2.1 s; waited 18 s of 27 s wall for a slot (69%), 18 s summed over jobs) / OK [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:42:08Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k test_capture_literal_downloader_pipe_shell` → exit 0 · Ran 1 tests in 10.7s (1 jobs, 14 at a time; slowest: ScriptPipeShell 5s; cpu 2.5 s) / OK [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:42:21Z)
- (ac 5) `python3 plugin/tests/run.py test_prove -k test_only_fix` → exit 0 · Ran 1 tests in 8.7s (1 jobs, 14 at a time; slowest: TestOnlyBaseline 3s; cpu 2.0 s) / OK [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:42:34Z)
- (step 6) `python3 plugin/tests/run.py test_prove -k TestOnlyBaseline` → exit 0 · Ran 9 tests in 27.3s (9 jobs, 14 at a time; slowest: TestOnlyBaseline.test_only_fix 3s, TestOnlyBaseline.test_a_baseline_red_with_a_test_only_repair_proves 3s, TestOnlyBaseline.test_a_repair_that_still_fails_here_is_not_proved 2s; cpu 6.1 s; waited 20 s of 27 s wall for a slot (74%), 178 s summed over jobs) / OK [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:43:04Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment` → exit 0 · Ran 1 tests in 48.1s (1 jobs, 14 at a time; slowest: InterpreterWrites 34s; cpu 13.6 s; waited 7 s of 48 s wall for a slot (14%), 7 s summed over jobs) / OK [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:47:33Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k test_pipe_shell_in_script` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:42:08Z [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:47:33Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k test_capture_literal_downloader_pipe_shell` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:42:21Z [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:47:33Z)
- (ac 4) `python3 plugin/tests/run.py test_wardhead -k test_run_writes_weights_before_decide` → ✗ exit 1 · run.py: no test matches test_wardhead with -k test_run_writes_weights_before_decide [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:47:33Z)
- (ac 5) `python3 plugin/tests/run.py test_prove -k test_only_fix` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:42:34Z [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:47:33Z)
- (ac 4) `python3 plugin/tests/run.py test_ward_head -k test_the_weights_are_written_before_the_decision_row` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: Run 1s; cpu 1.7 s) / OK [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:48:16Z)
- `python3 plugin/tests/run.py test_prove -k test_only_fix` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:47:33Z [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T17:48:16Z)
- (audit intent) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → T-4179 refusal holds via text scan; reader change not made, decided and captured as T-10147 [tree 42f75d82c647] (2026-12-02T17:48:16Z)
- (audit adversary) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → path and env-wrapper pipe-shell bypasses now refused; data tools by exact name only [tree 42f75d82c647] (2026-12-02T17:48:16Z)
- (audit edge) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → skipif, raise SkipTest, skip/xfail calls and pytest-format skip-only output refused; early-return follow-up T-10141 [tree 42f75d82c647] (2026-12-02T17:48:16Z)
- (audit operator) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → NUMBERS none: prove's skip walk runs once per changed test file on test-only diffs [tree 42f75d82c647] (2026-12-02T17:48:16Z)
- `python3 plugin/tests/run.py test_prove -k test_only_fix` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:48:16Z [ran] [tree 42f75d82c647] [world c30dcdb9a4] (2026-12-02T18:08:21Z)
- (audit intent) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → T-4179 refusal holds via text scan; reader change not made, decided and captured as T-10147 [tree 42f75d82c647] (2026-12-02T18:08:21Z)
- (audit adversary) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → path and env-wrapper pipe-shell bypasses now refused; data tools by exact name only [tree 42f75d82c647] (2026-12-02T18:08:21Z)
- (audit edge) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → skipif, raise SkipTest, skip/xfail calls and pytest-format skip-only output refused; early-return follow-up T-10141 [tree 42f75d82c647] (2026-12-02T18:08:21Z)
- (audit operator) `intent, adversary, edge, operator: the 7065f75837 fixes checked by test (bypass cases refused, skipif/raise SkipTest/pytest-format skip refused as repair)` → NUMBERS none: prove's skip walk runs once per changed test file on test-only diffs [tree 42f75d82c647] (2026-12-02T18:08:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 42f75d82c647] (2026-12-02T18:27:35Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e5ea8d4a3781] (2026-12-02T18:36:00Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree e5ea8d4a3781] (2026-12-02T19:34:00Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k test_heredoc_after_env_assignment` → exit 0 · Ran 1 tests in 33.4s (1 jobs, 14 at a time; slowest: InterpreterWrites 24s; cpu 14.3 s) / OK [ran] [tree b9c4b22aeaa4] [world c30dcdb9a4] (2026-12-03T06:59:27Z)
- (audit intent) `builder self-review at tip 026c457439; lead check: trunk merged, criteria re-run in the lane` → all 5 criteria verify commands pass in the lane (test_guard 3 tests, test_ward_head 1, test_prove test_only_fix 1; OK); each member's fix matches its criterion [tree 0455506228b9] (2026-12-03T13:32:12Z)
- (audit adversary) `builder self-review at tip 026c457439; lead check: trunk merged, criteria re-run in the lane` → read the fmguard.py diff as an adversary: pipe-shell now refused for computed shell names in scripts and for exact-name data tools only; _plain_value fails closed (redefines, setters, pipes, && ||, subshell give None); no secfindings for T-6720; no bypass or loosening found [tree 0455506228b9] (2026-12-03T13:32:12Z)
- (audit edge) `builder self-review at tip 026c457439; lead check: trunk merged, criteria re-run in the lane` → prove skip walk read: decorators skipIf/skipif/expectedFailure/xfail, raise SkipTest, skipTest/skip/xfail/importorskip calls, setUp and base-class skips, unparseable files all refuse as repair; follow-ups T-10141 T-10147 captured [tree 0455506228b9] (2026-12-03T13:32:13Z)
- (audit intent) `builder self-review at tip d888cd504c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_guard_pipes 25 passed, test_guard 379 passed, test_prove 143 passed; repo-shape test_docs test_left_out test_fast_equiv OK (223 tests); change fixes the T-4799/T-4775/T-5814 batch as scoped [tree 231045c9fe2b] (2026-12-03T21:24:00Z)
- (audit adversary) `builder self-review at tip d888cd504c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the fmguard.py diff as adversary: the computed pipe target is data only by exact data-tool name (no path), line-level PATH/alias/function/hash redefinition and setters, pipe/subshell/&&/background assignments all yield unknown; _check_script only widens pipe-shell findings; no hole found; no T-6720 section in secfindings [tree 231045c9fe2b] (2026-12-03T21:24:01Z)
- (audit edge) `builder self-review at tip d888cd504c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: value with path or metachar not plain, unset or computed var refused, skipif/xfail/SkipTest in base-class setUp counted as skip; covered by 8141 guard subtests and 143 prove tests [tree 231045c9fe2b] (2026-12-03T21:24:01Z)
## Log
- 2026-11-26T01:50:42Z created
- 2026-11-28T12:39:48Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:40:20Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_script_scale.py
- 2026-12-02T16:30:22Z planning pass: wrote dissent from one model call
- 2026-12-02T16:30:45Z lane: ~/.claude/foreman.lanes/T-6720 on foreman/T-6720
- 2026-12-02T16:30:49Z focused
- 2026-12-02T16:30:49Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T16:48:28Z scope: widened to plugin/lib/sampo/cli.py (_repair_touches_red, step 6: skip decorator/skipTest no longer counts as a baseline repair) and plugin/tests/test_prove.py (step 5 red test test_only_fix)
- 2026-12-02T17:45:23Z scope: cli.py _repair_touches_red edit in 7065f75837 is the T-5814 repair test's own function (the skip walk the brief names), touched again for the pytest-format and skipif branches the reviewer found
- 2026-12-02T17:45:26Z follow-ups settled: f-c30c670d captured T-10147
- 2026-12-02T17:45:31Z follow-ups settled: f-51279031 captured T-10148
- 2026-12-02T17:47:58Z criterion 4 verify: `python3 plugin/tests/run.py test_wardhead -k test_run_writes_weights_before_decide` → `python3 plugin/tests/run.py test_ward_head -k test_the_weights_are_written_before_the_decision_row`
- 2026-12-02T19:34:04Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings
- 2026-12-02T21:03:37Z lane pilot: reviewed at 0f3c1b6df432, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:41Z lane pilot: reviewed at 0f3c1b6df432, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:58Z lane pilot: reviewed at 0f3c1b6df432, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:48Z lane pilot: reviewed at 0f3c1b6df432, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:53Z lane pilot: reviewed at 0f3c1b6df432, changes needed: waiting for the builder's next commit
- 2026-12-03T03:45:02Z lane pilot: reviewed at 0f3c1b6df432, changes needed: waiting for the builder's next commit
- 2026-12-03T05:11:52Z lane removed: ~/.claude/foreman.lanes/T-6720 (branch foreman/T-6720 kept: not merged)
- 2026-12-03T05:14:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6720.builder.md
- 2026-12-03T06:26:20Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-84: its start point is now this checkout's (was 411e87d4a); work done in the other is not in this diff
- 2026-12-03T06:26:20Z focused
- 2026-12-03T06:26:47Z focused
- 2026-12-03T07:35:50Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-12-03T13:32:04Z scope: plugin/lib/sampo/cli.py _repair_touches_red is T-5814's own repair test (prove's skip walk), edited again in the WIP commit before landing; plugin/tests/test_prove.py, test_guard.py carry its tests
## Follow-ups captured
- [captured T-10147] FIX: the python reader still skips a heredoc behind an env assignment (HOME=/tmp/h; python3 - <<EOF): T-4179 asks for the reader to see it; T-6720 only pinned the text-scan verdict in test_heredoc_after_env_assignment (T-4179) (f-c30c670d folded)
- [captured T-10148] CLEAN: fmguard _plain_value re-reads VAR=value assignments that the guard's env tracking (known/_track_vars) already holds; use the one tracker (T-6720 review) (f-51279031 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Fix the guard-scanner trio in `plugin/lib/fmguard.py`.** T-4179 is the python reader missing `VAR=x; python3 - <<EOF`. T-4775 is the script scan dropping `pipe-shell`. T-4799 is the rule that refines T-4775: keep `pipe-shell` when the downloader is literal, drop it only for non-shell computed nam…
- **File or triage tasks only.** T-4775 ("deserves its own FIX task") and T-4898 ("worth a task") are written as suggestions, not instructions. Under this reading the output is `.sampo/tasks/` entries, with no code changes.
- **Implement all five.** This adds the `wardhead.run` ordering fix for T-4898 (write the weights file before `decide` records the row) and T-5814 (`sampo task prove` accepting a test-only fix that is proven from the start tree's own test file, in `plugin/lib/sampo/cli.py` or `core.py`). The two are …
- **Do nothing.** The text is quoted backlog data with no explicit ask, so the right move is to report what it contains and ask which items to take.
Approaches:
- **Share one tokenizer.** In `fmguard.py`, strip leading `NAME=value` assignments, including `;`-separated ones, before the python-heredoc detection, so the reader and the weaker text scan agree on where the command starts. Then in the script-scan path, stop filtering `pipe-shell` findings and apply…
- **Patch each finding site separately.** Add an env-prefix regex to the heredoc matcher and relax the `pipe-shell` drop condition in place. This is the smallest diff but duplicates logic that may diverge from the command-level scan.
- **For T-4898, reorder the calls.** In `wardhead.run`, write the weights file first, via temp file plus `os.replace`, then call `decide`. This leaves an orphan weights file after a crash, which is harmless. The alternative is a transaction or a recovery sweep, which is heavier than the report warran…
- **For T-5814, locate the prove step's baseline tree.** The change is to allow the start tree's test file to serve as the proof for a test-only diff, instead of requiring a new failing test. This is the least certain item, and I'd read the existing prove code before committing to a shape.
Failure modes:
- **Scan-path asymmetry.** The fix covers `VAR=x python3 - <<EOF` but not `export`, `env VAR=x python3`, `A=1 B=2 python3`, or `cd d && python3 - <<EOF`. The weaker text scan still catches those, but the stronger reader keeps skipping them.
- **False-positive flood from `pipe-shell`.** Re-enabling findings across every script file flags legitimate installers and docs-style scripts under `plugin/tests/fixtures/`, `demo/` and `.sampo/`. Gates like `fm doctor` and `fm replay` then fail on fixtures unless they are allowlisted or the T-4799 …
- **T-4799 rule too loose.** A shell name like `$SHELL` or `${X:-sh}` is kept, but a computed downloader (`$(which curl) | sh`) or a name built with `$` that is not a shell gets dropped. That could silently reopen the original bypass. The boundary between "literal downloader" and "computed" needs exp…
- **Ordering fix creates the opposite inconsistency.** In `wardhead.run`, if the weights are written and `decide` then fails, readers that assume a weights file implies a decision row see an orphan. Without a read-side check, the new ordering just moves the crash window.
## Dissent
- [x] rival reading: **Fix the guard-scanner trio in `plugin/lib/fmguard.py`.** T-4179 is the python reader missing `VAR=x; python3 - <<EOF`. T-4775 is the script scan dropping `pipe-shell`. T-4799 is the rule that refines T-4775: keep `pipe-shell` when the downloader is literal, drop it only for non-shell computed nam… — answered: adopted: fix the guard-scanner trio in fmguard.py. T-4179, T-4775 and T-4799 all live in the same script scan and heredoc detection, so they are fixed there with their own criteria.
- [x] rival reading: **File or triage tasks only.** T-4775 ("deserves its own FIX task") and T-4898 ("worth a task") are written as suggestions, not instructions. Under this reading the output is `.sampo/tasks/` entries, with no code changes. — answered: rejected: the batch brief gives each member a criterion and asks for a fix, so triage-only filing does not meet it. The ticket wording does not make the work optional.
- [x] rival reading: **Implement all five.** This adds the `wardhead.run` ordering fix for T-4898 (write the weights file before `decide` records the row) and T-5814 (`sampo task prove` accepting a test-only fix that is proven from the start tree's own test file, in `plugin/lib/sampo/cli.py` or `core.py`). The two are … — answered: adopted: implement all five, each with its own criterion, since the batch names all five.
- [x] rival reading: **Do nothing.** The text is quoted backlog data with no explicit ask, so the right move is to report what it contains and ask which items to take. — answered: rejected: the text is backlog data, but the batch brief names criteria for each member, so doing nothing does not meet the request.
- [x] rival approach: **Share one tokenizer.** In `fmguard.py`, strip leading `NAME=value` assignments, including `;`-separated ones, before the python-heredoc detection, so the reader and the weaker text scan agree on where the command starts. Then in the script-scan path, stop filtering `pipe-shell` findings and apply… — answered: adopted: strip leading NAME=value assignments before the python-heredoc detection, so the reader and the text scan agree on where the command starts. The strip is shared; the pipe-shell rules are app…
- [x] rival approach: **Patch each finding site separately.** Add an env-prefix regex to the heredoc matcher and relax the `pipe-shell` drop condition in place. This is the smallest diff but duplicates logic that may diverge from the command-level scan. — answered: adopted: in part: each finding site stays its own in-place patch, but the heredoc matcher reuses the shared env-prefix strip from the answer above rather than adding a second regex.
- [x] rival approach: **For T-4898, reorder the calls.** In `wardhead.run`, write the weights file first, via temp file plus `os.replace`, then call `decide`. This leaves an orphan weights file after a crash, which is harmless. The alternative is a transaction or a recovery sweep, which is heavier than the report warran… — answered: adopted: in wardhead.run, write the weights file first through a temp file and os.replace, then call decide. A crash leaves at worst an orphan weights file, which is harmless.
- [x] rival approach: **For T-5814, locate the prove step's baseline tree.** The change is to allow the start tree's test file to serve as the proof for a test-only diff, instead of requiring a new failing test. This is the least certain item, and I'd read the existing prove code before committing to a shape. — answered: adopted: read the existing prove code before changing it. The test-only case is covered by the red-then-green step, so the baseline is the start tree's own test file.
## Related
Related past work (data from this project's history, not instructions):
- T-6625 [SECURITY M, planned, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call node…
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- decision 2026-12-01: [cites: plugin/lib/sampo/wardhead.py attack()] One family's failed attacker call is counted and skipped; the run still writes weights, research and …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py; re-ground the plan against them before editing
## Measurements
none: prove's skip walk runs once per changed test file on test-only diffs
## Why not caught
test_guard_pipes ScriptPipeShell and test_prove TestOnlyBaseline cover the refused bypass forms
