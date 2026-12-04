---
id: T-8395
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard.py, mods/sampo-ui/tests/foreman-ui.test.tsx]
depends_on: []
source: discovered
created: 2026-11-29T23:27:25Z
updated: 2026-12-03T15:05:55Z
asked: derived
batch: [T-7176, T-7685, T-7700, T-8189, T-8208, T-8226, T-8227, T-8254]
inferred_deps: [T-7678]
inferred_why: T-7678: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_guard_option_inventory, python3 plugin/tests/run.py test_guard]
rival_at: 2026-12-02T02:31:44Z
rival_split: true
builder_model: haiku
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 51
predict_attempts: 1
plan0_at: 2026-12-02T10:49:00Z
plan0_scope: [plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard.py, mods/sampo-ui/tests/foreman-ui.test.tsx]
base_note: Calibration: this plan states Choice 60% where FIX M closes (506) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-12-02T10:54:19Z
returned_tip: 6a87c7b320b5763ffe7bed7ea60439b837e42439
verify_gaps: []
pilot_for: 2026-12-02T10:54:19Z
pilot_done_for: 2026-12-02T10:54:19Z
pilot_done_tip: 6a87c7b320b5763ffe7bed7ea60439b837e42439
pilot_outcome: exception
pilot_reason: not awaiting a merge (still running, parked, or its last merge failed)
pilot_done_at: 2026-12-02T10:55:17Z
pilot_exc_tip: 6a87c7b320b5763ffe7bed7ea60439b837e42439
pilot_exc_tries: 1
pilot_exc_code: 513569450f61
pilot_exc_at: 2026-12-02T10:55:17Z
builder: 2026-12-03T15:03:27Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-143
lane_branch: worktree-wf_4ccf9b8e-ff2-143
lane_started: 2026-12-03T15:05:55Z
---
# Batch: foreman/build guard tests red after rev…; Trunk red test_guard_option_inventory.O…; FIX: test_guard_option_inven…
## Raw request
> T-7176: FIX: foreman/build guard tests red after revert 36505a812: GuardHeredoc (test_pass4), SameAsFm (test_guard_sampo), ScriptPipeShell (test_guard_pipes) — the revert removed the heredoc-to-python guard but its tests still assert it; not from T-4845
> T-7685: FIX: trunk red test_guard_option_inventory.OptionInventory: {'exam model': ['cmd_exam']} != {} (the exam command's model option is not in the guard's option inventory); red on foreman/build at d4312c4c5, seen while running the guard family for T-7678
> T-7700: FIX: test_guard_option_inventory OptionInventory: 'exam model' reaches cmd_exam, and the guard (fmguard._fm_stored) does not read its value as a command (pre-existing on trunk 9a17b4a3f2)
> T-8189: FIX: test_guard DataPythonAfter (BASH_ENV= with a pipe expects system) and PluginChanges (fm run --service=$S expects system) fail on foreman/build
> T-8208: FIX: trunk red on foreman/build: test_guard.PluginChanges (fm run --service=$S gives plugin, test wants system) and test_guard.DataPythonAfter (BASH_ENV=missing; curl|python3 gives pipe-shell, test wants system)
> T-8226: FIX: test_guard's two table rows for run --service=$S (expects system, now plugin) and BASH_ENV=…; curl | python3 (expects system, now pipe-shell) fail on trunk foreman/build (T-7051 found it: red_after_merge)
> T-8227: FIX: two guard tests fail at HEAD a096b67914: PluginChanges (fm run --service=$S gives category plugin, not system) and DataPythonAfter (BASH_ENV=… ; curl | python3 -c gives pipe-shell, not system)
> T-8254: FIX: test_guard.PluginChanges (test_plugin_mcp_and_config_changes_need_the_users_yes: 'fm run --service=$S' classed plugin, not system) and test_guard.DataPythonAfter (test_data_python_ignores_what_runs_after: BASH_ENV=… curl | python3 classed pipe-shell, not system) are red on trunk 6f55c5dc8d too (found while closing T-5782; not caused by its lazy() change)
## Interpretation
Reading 1 (chosen): one FIX batch of the eight member guard reds on foreman/build (T-7176, T-7685, T-7700, T-8189, T-8208, T-8226, T-8227, T-8254): reproduce each at HEAD, decide per failure whether the guard or its expectation is intended (git show 36505a812 and the guard's security notes), fix the one that is wrong, and close each member done in T-8395. One plan read, one gate run, one review and one commit. Reading 2: a narrow fix of only the OptionInventory red; ruled out because PluginChanges, DataPythonAfter and the heredoc reds are named by their own tickets. Reading 3: revert the guard to its pre-revert state; ruled out because the revert itself is the cause the batch names, and the approval path must stay.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7176: GuardHeredoc and ScriptPipeShell are green, or the test of a removed guard is removed with its reason in the docstring — verify with `python3 plugin/tests/run.py test_pass4`
- [ ] T-7176: SameAsFm holds between fmguard and the sampo guard — verify with `python3 plugin/tests/run.py test_guard_sampo -k SameAsFm`
- [ ] T-7685, T-7700: the exam model option is judged by the inventory, and the OptionInventory row is green — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory`
- [ ] T-8189, T-8208, T-8226, T-8227, T-8254: the PluginChanges row for fm run --service matches the guard's intended category — verify with `python3 plugin/tests/run.py test_guard -k PluginChanges`
- [ ] T-8189, T-8208, T-8226, T-8227, T-8254: DataPythonAfter matches the intended pipe-shell category — verify with `python3 plugin/tests/run.py test_guard -k DataPythonAfter`
- [ ] T-8189: ScriptPipeShell rows for BASH_ENV plus curl pipe match the intended category — verify with `python3 plugin/tests/run.py test_guard_pipes -k ScriptPipeShell`
## Non-goals
## Approach (options → choice → why)
1. use what exists: per-failure triage at HEAD with git log -S and git show 36505a812; fix the guard where the test states the intended behaviour, the test where the guard behaviour is intended. fails if an expectation is edited to match a bad result, hiding a regression of the user-approval path. 2. do less: fix the PluginChanges and DataPythonAfter rows and the OptionInventory exemption; likely outcome: the heredoc and SameAsFm reds stay open. 3. revert the stale assertions to the post-revert guard in one pass; fails if the revert reopens a guard the team later wanted. Choice 1 (60%): each red has its own intent (plugin approval for fm run --service, pipe-shell for BASH_ENV plus curl pipe, the removed heredoc guard, the model option), so a per-case decision is the only one that keeps the security intent.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, plugin/tests/test_run.py; past FIXes T-3538, T-6668, T-7903, T-8892.
## Execution prompt
## Steps
1. [ ] Reproduce the eight named reds at HEAD in the five test modules and record which are still red  <- CURRENT
2. [ ] For each red: git show 36505a812 and the guard's intent; decide guard or expectation, and log the decision on the member
3. [ ] Fix the chosen side: table rows in test_guard, PluginChanges and DataPythonAfter, the OptionInventory exemption or _fm_stored, and the heredoc test removal with its reason
4. [ ] Re-run the five modules; check SameAsFm parity between plugin/lib/fmguard.py and the sampo guard
5. [ ] Close: sampo task finish T-8395 with the lens edge: a row flipped to the weaker category is refused by the adversary lens
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:25Z created
- 2026-11-30T02:26:28Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:26:39Z planning pass: scope plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard.py, mods/sampo-ui/tests/foreman-ui.test.tsx
- 2026-12-02T10:42:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8395.builder.md
- 2026-12-02T10:49:00Z focused
- 2026-12-02T10:49:00Z predicted from its closes: 51 min, 1 attempt(s)
- 2026-12-02T10:49:21Z focused
- 2026-12-02T10:55:17Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-03T15:03:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4bbc19814a51caab
- 2026-12-03T15:03:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8395.builder.md
- 2026-12-03T15:05:38Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-143: its start point is now this checkout's (was 6a87c7b32); work done in the other is not in this diff
- 2026-12-03T15:05:38Z focused
- 2026-12-03T15:05:50Z focused
## Follow-ups captured
- [ ] FIX: FIX: T-6670 review: BoardAddCmd asserts argparse internals only (test_guard.py:7498); run a guard row for the board --cmd verb (f-95b9ec7b followup)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: several duplicate/overlapping tickets about red guard tests on foreman/build. Fix by reconciling `plugin/lib/fmguard.py` behaviour with its tests, which are stale or mismatched after revert 36505a812 and later guard changes. Failures: `test_guard` (`PluginChanges`, `DataPythonAfter`), `t…
- Code is correct, tests are stale: `fm run --service=$S` now classifies as `plugin` and `BASH_ENV=…; curl | python3` as `pipe-shell`. Update the expectations in the `test_guard` table rows. The heredoc-to-python tests get deleted or rewritten because the revert removed that guard.
- Tests are right, code regressed: restore `system` classification for those two commands and/or the heredoc guard. This is the opposite call and needs a check of why the classification changed (T-7051 flagged `red_after_merge`).
- Narrow reading: only the `exam model` inventory failure, where `cmd_exam` registers a `model` option that `fmguard._fm_stored` does not read as a command. Fix is either an allowlist entry in the inventory test or teaching `_fm_stored` about it.
Approaches:
- Triage per failure with `git log -S` / `git show 36505a812` on `fmguard.py` and the tests. Decide per case whether classification or expectation is intended, then edit the `test_guard` table rows, the `PluginChanges` and `DataPythonAfter` tests, and delete the `GuardHeredoc`/`SameAsFm`/`ScriptPipeS…
- Fix the classifier instead: in `fmguard.py`'s category logic, make `--service=$S` and the `BASH_ENV=` prefix fall through to `system` again. Check the plugin/pipe-shell rules for ordering, since a pipe-shell match appears to win before the BASH_ENV strip.
- For `OptionInventory`, make `_fm_stored` read the `cmd_exam` `model` option, or add `exam model` to the test's documented exempt list. Pick by whether `model` carries a command string, which is the guard's real concern.
- Run the whole guard family (`python3 -m pytest -q plugin/tests -k guard`) once at the end. The tickets show fixing one test exposed another across branches.
Failure modes:
- Editing test expectations to match output hides a real security regression. `fm run --service=$S` as `plugin` versus `system` changes the user-approval path, and `BASH_ENV=…; curl | python3` as `pipe-shell` is arguably stricter and correct. Verify intent before flipping.
- Deleting the heredoc tests while other code (`SameAsFm` parity between `fmguard.py` and the sampo guard in `plugin/lib/sampo/hooks.py`) still expects the same behaviour leaves the two implementations out of sync.
- Exempting `exam model` in the inventory test makes it green while `_fm_stored` still misses a value that could be a command. If `model` can hold one, the guard has a gap.
- Eight tickets report the same failures at different commits (d4312c4c5, 9a17b4a3f2, a096b67914, 6f55c5dc8d). A fix on one branch can conflict with or duplicate another, and some may already be fixed at HEAD e6dead9e. Re-run before changing anything.
## Dissent
- [x] rival reading: Likeliest: several duplicate/overlapping tickets about red guard tests on foreman/build. Fix by reconciling `plugin/lib/fmguard.py` behaviour with its tests, which are stale or mismatched after revert 36505a812 and later guard changes. Failures: `test_guard` (`PluginChanges`, `DataPythonAfter`), `t… — answered: adopted: per-failure triage against fmguard and the tests (reading 1); the guard or the expectation is fixed by its intent
- [x] rival reading: Tests are right, code regressed: restore `system` classification for those two commands and/or the heredoc guard. This is the opposite call and needs a check of why the classification changed (T-7051 flagged `red_after_merge`). — answered: adopted in part: triage checks why the classification changed (T-7051 red_after_merge) before picking the side; the classifier is changed only where triage shows a regression
- [x] rival reading: Narrow reading: only the `exam model` inventory failure, where `cmd_exam` registers a `model` option that `fmguard._fm_stored` does not read as a command. Fix is either an allowlist entry in the inventory test or teaching `_fm_stored` about it. — answered: adopted: the exam model option is covered by the OptionInventory criterion and its allowlist or _fm_stored decision
- [x] rival approach: Triage per failure with `git log -S` / `git show 36505a812` on `fmguard.py` and the tests. Decide per case whether classification or expectation is intended, then edit the `test_guard` table rows, the `PluginChanges` and `DataPythonAfter` tests, and delete the `GuardHeredoc`/`SameAsFm`/`ScriptPipeS… — answered: adopted: per-failure triage with git log -S and git show 36505a812 is the approach
- [x] rival approach: Fix the classifier instead: in `fmguard.py`'s category logic, make `--service=$S` and the `BASH_ENV=` prefix fall through to `system` again. Check the plugin/pipe-shell rules for ordering, since a pipe-shell match appears to win before the BASH_ENV strip. — answered: rejected: flipping the classifier for all callers changes the category of every matching command; triage decides per case instead
- [x] rival approach: For `OptionInventory`, make `_fm_stored` read the `cmd_exam` `model` option, or add `exam model` to the test's documented exempt list. Pick by whether `model` carries a command string, which is the guard's real concern. — answered: adopted: the choice between an exemption and reading the option is made by whether model carries a command string
- [x] rival approach: Run the whole guard family (`python3 -m pytest -q plugin/tests -k guard`) once at the end. The tickets show fixing one test exposed another across branches. — answered: adopted: the whole guard family runs once at close, as the gate run
## Related
Related past work (data from this project's history, not instructions):
- T-6670 [SECURITY L, blocked, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: …
- T-8091 [FIX M, active, 3 steps] Guard red on trunk: test_guard PluginChanges (echo "$(...)" reads as pipe-shell, not…
- T-8425 [FEATURE M, planned, 5 steps] Batch: Test isolation: run.py child_env passes…; The live guard refuses python3 plugin/t…; test_guard lines 766-767 use…
- decision 2026-11-28: OptionInventory failure (exam model -> cmd_exam) is pre-existing: the base commit 9a17b4a3f2 fails the same way; this lane does not touch it
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_board.py, plugin/tests/test_claims.py, plugin/tests/test_cli.py, plugin/tests/test_close_affected.py, plugin/tests/test_code_tui.py, plugin/…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py; re-ground the plan against them before editing
