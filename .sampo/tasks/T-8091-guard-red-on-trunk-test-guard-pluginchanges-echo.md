---
id: T-8091
type: FIX
tier: M
status: dropped
priority: urgent
scope: [plugin/tests/test_guard.py, plugin/tests/fixtures/guard_cases.jsonl]
depends_on: []
source: discovered
created: 2026-11-29T16:49:36Z
updated: 2026-12-03T07:13:06Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_guard.PluginChanges]
rival_at: 2026-11-29T18:06:27Z
builder_model: sonnet
lane_branch: worktree-agent-a43530134e3c9306a
base: 6210503bf3c63c9d8daf267a1490d48c5b948114
base_tree: b5ae4b72bb925793dd46898dea42ff5ecdaa7af3
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T18:16:07Z
plan0_scope: [plugin/tests/test_guard.py, plugin/tests/fixtures/guard_cases.jsonl]
pilot_for: 2026-11-29T18:57:38Z
review_tree: f1db5da7854e
pilot_inputs: f90f8a3685a48a9185af14bd00c732589a38612cb5ab1c4b12eba7d6578e845a
pilot_ok: [edge:6175b53e9b866b968904d5380335b97037b0d88d, maintainer:6175b53e9b866b968904d5380335b97037b0d88d]
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, operator after 1 fix round (the fix session's edits could not be committed: 306a/index.lock': File exists. Another git process seems to be running in this repository, or the lock file may be stale); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-11-29T18:57:38Z
pilot_done_tip: 6175b53e9b866b968904d5380335b97037b0d88d
pilot_done_at: 2026-11-29T19:11:27Z
pilot_exc_tip: 6175b53e9b866b968904d5380335b97037b0d88d
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T19:11:27Z
pilot_started: 1795977675
resolves: [uncommitted@2026-11-29T18:41:16Z, uncommitted@2026-11-29T18:52:54Z]
reviewed_tip: f3f809f9a67b96a47ecd26cecb127259fa25a3e9
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
pilot_tip: 6175b53e9b866b968904d5380335b97037b0d88d
pilot_code: f763ae50c11c
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T19:06:04Z
changes_asked_tree: fbe5ced87af2
resolve_reported: cap
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a43530134e3c9306a
recoveries: [run_unfinished@2026-11-29T19:54:21Z, run_unfinished@2026-11-30T16:39:55Z, run_unfinished@2026-11-30T21:21:35Z]
parked_tip: 099527f9bc17e53cda611c1b6df36dc1cc43e151
parked_for: T-10029
---
# Guard red on trunk: test_guard PluginChanges (echo "$(...)" reads as pipe-shell, not…
## Raw request
> FIX: guard red on trunk: test_guard PluginChanges (echo "$(...)" reads as pipe-shell, not system) and DataPythonAfter, after the T-8041 guard commits (6914b5db46, 3538f35610, e9f1534e52)
## Interpretation
Reading 1 (chosen): T-8041's guard commits (6914b5db46, 3538f35610, e9f1534e52) moved two commands to the wrong category: a BASH_ENV= prefix and echo "$(...)" now read as pipe-shell, where test_guard PluginChanges and DataPythonAfter (and the guard before T-8041) say system, so the grant a person gives no longer matches what runs; trunk is red on both classes (re-run 2026-11-29: 'pipe-shell' != 'system' at test_guard.py:1921). Reading 2 (ruled out unless T-8041's brief or commit messages say so): the move was intended and only the two tests are stale; the builder reads T-8041's brief and commits first and says which reading holds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_guard PluginChanges and DataPythonAfter are green on the merged tree and every other test_guard class stays green — verify with `python3 plugin/tests/run.py test_guard`
- [ ] test_guard_pipes stays green — verify with `python3 plugin/tests/run.py test_guard_pipes`
## Non-goals
## Approach (options → choice → why)
1) Restore the order in fmguard so the system triggers (a BASH_ENV= prefix, a command substitution that reaches the system check) are decided before the pipe-shell rule T-8041 widened; likely outcome: both classes green and T-8041's own tests stay green. 2) Update the two tests to expect pipe-shell; fails if: system is the stricter grant and pipe-shell is granted more widely, so a test edit weakens the guard. 3) do less: revert T-8041's three commits; fails if: T-8041's fixes (evidence and prove waivers, test-runner passes) are lost and its own tests go red. 4) use what exists: add BASH_ENV and command-substitution cases to the existing system pattern list in fmguard without touching the order; likely outcome: green, but fails if the pipe-shell rule still matches first for echo "$(...)". Choice 1 (75%): it keeps the stricter category and T-8041's fixes with the smallest change.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md, plugin/tests/test_approve_reads.py; past FIXes T-3538, T-7903.
## Execution prompt
## Steps
1. [x] read T-8041's three commits (git show 6914b5db46 3538f35610 e9f1534e52) and its brief; run test_guard -k PluginChanges -k DataPythonAfter red first
2. [x] fix the categorization in fmguard so a BASH_ENV= prefix and echo "$(...)" read as system again (or, only if T-8041 moved them on purpose with a stated reason, update the two tests and say why in the report)
3. [x] run test_guard and test_guard_pipes full, then self-review the change as an adversary: no command that was refused before passes now
## Resume here
<!-- auto -->
- 2026-11-29T18:17:55Z step 1/3: read T-8041's three commits (git show 6914b5db46 3538f35610 e9f1534e52) and its brief; run test_guard -k PluginChanges -k DataPythonAfter red first
- git: worktree-agent-a43530134e3c9306a; 1 uncommitted: plugin/lib/fmguard.py
- touched since last checkpoint: .fm-scratch/probe_bash_env.py, plugin/lib/fmguard.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 921 tests in 187.0s (288 jobs, 16 at a time; slowest: OptionInventory 27s, ScriptReadSpeed 26s, Oracle.test_the_allow_corpus_agrees 18s; cpu 476.5 s; waited 136 s of 187 s wall for a slot (73%), 1471 s summed over jobs; left free slots to others: a priority run 7 s of 187 s wall) / FAILED (2 classes: test_guard.PluginChanges, test_guard.DataPythonAfter) [ran] [world c30dcdb9a4] (2026-11-29T18:11:01Z)
- (ac 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 161 tests in 62.7s (91 jobs, 16 at a time; slowest: Oracle.test_the_allow_corpus_agrees 18s, SameAsFm 17s, AllowCorpus.test_an_inherited_pythonpath_doesnt_change_the_replay 14s; cpu 165.5 s; waited 17 s of 63 s wall for a slot (28%), 127 s summed over jobs); 760 more green in the cache / OK [ran] [tree b4bc3e4046d4] [world c30dcdb9a4] (2026-11-29T18:22:52Z)
- (step 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 161 tests in 62.7s (91 jobs, 16 at a time; slowest: Oracle.test_the_allow_corpus_agrees 18s, SameAsFm 17s, AllowCorpus.test_an_inherited_pythonpath_doesnt_change_the_replay 14s; cpu 165.5 s; waited 17 s of 63 s wall for a slot (28%), 127 s summed over jobs); 760 more green in the cache / OK [ran] [tree b4bc3e4046d4] [world c30dcdb9a4] (2026-11-29T18:22:52Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 120 s [ran] [tree b4bc3e4046d4] [world c30dcdb9a4] (2026-11-29T18:26:01Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 120 s [ran] [tree b4bc3e4046d4] [world c30dcdb9a4] (2026-11-29T18:26:01Z)
- (ac 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 21 tests in 28.2s (12 jobs, 16 at a time; slowest: ScriptPipeShell 3s, DataRead 0s, IfsForms 0s; cpu 6.3 s; waited 26 s of 28 s wall for a slot (94%), 131 s summed over jobs; left free slots to others: a priority run 1 s of 28 s wall) / OK [ran] [tree b4bc3e4046d4] [world c30dcdb9a4] (2026-11-29T18:26:38Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 21 tests in 28.2s (12 jobs, 16 at a time; slowest: ScriptPipeShell 3s, DataRead 0s, IfsForms 0s; cpu 6.3 s; waited 26 s of 28 s wall for a slot (94%), 131 s summed over jobs; left free slots to others: a priority run 1 s of 28 s wall) / OK [ran] [tree b4bc3e4046d4] [world c30dcdb9a4] (2026-11-29T18:26:38Z)
- (ac 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 63 tests in 85.7s (62 jobs, 16 at a time; slowest: SameAsFm 23s, ScriptPipeShell 10s, SnapshotForms 9s; cpu 69.3 s; waited 41 s of 86 s wall for a slot (48%), 576 s summed over jobs; left free slots to others: a priority run 7 s of 86 s wall); 800 more green in the cache; joined 16 classes from a run beside this one (test_agents.Hook, test_board.Collect, test_friction.Friction, +13 more: 58 of this run's tests) / OK [ran] [tree 8c19d2573aef34e9087ba5e7485831baa817aac7] [world c30dcdb9a4] (2026-11-29T18:32:32Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 0 tests in 17.3s (0 jobs, 16 at a time; slowest: ; cpu 13.7 s); 21 more green in the cache / OK [ran] [tree 8c19d2573aef34e9087ba5e7485831baa817aac7] [world c30dcdb9a4] (2026-11-29T18:32:32Z)
- (ac 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 68 tests in 87.9s (62 jobs, 16 at a time; slowest: GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 11s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 10s, Oracle.test_the_allow_corpus_agrees 5s; cpu 63.1 s; waited 38 s of 88 s wall for a slot (43%), 482 s summed over jobs; left free slots to others: a priority run 6 s of 88 s wall); 800 more green in the cache; joined 6 classes from a run beside this one (test_guard.LaneAutoFocus, test_guard_evasions.SnapshotForms, test_guard_overrefusal.RuleError, +3 more: 53 of this run's tests) / OK [ran] [tree 8c19d2573aef34e9087ba5e7485831baa817aac7] [world c30dcdb9a4] (2026-11-29T18:32:39Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.5 s); 21 more green in the cache / OK [ran] [tree 8c19d2573aef34e9087ba5e7485831baa817aac7] [world c30dcdb9a4] (2026-11-29T18:32:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8c19d2573aef] (2026-11-29T18:34:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8c19d2573aef] (2026-11-29T18:34:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8c19d2573aef] (2026-11-29T18:35:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8c19d2573aef] (2026-11-29T18:35:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8c19d2573aef] (2026-11-29T18:35:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8c19d2573aef] (2026-11-29T18:35:46Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8c19d2573aef] (2026-11-29T18:35:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c50d954c62c6] (2026-11-29T18:38:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c50d954c62c6] (2026-11-29T18:38:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c50d954c62c6] (2026-11-29T18:38:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c50d954c62c6] (2026-11-29T18:38:14Z)
- (audit adversary) `read git diff 6210503bf3..f3f809f9a6 (test_guard.py only, 5+/4-): both changed rows still assert a block; the BASH_ENV row expects pipe-shell since a missing BASH_ENV file loads nothing; the --service row expects plugin as fmguard._run_service_on treats any shell-filled value but off/status as on; no guard code changed` → no weakening: every refused command stays refused, only the category follows trunk's guard [tree 83f7716ed39a] (2026-11-29T18:48:37Z)
- (audit intent) `task: trunk's test_guard is red on two rows whose expectations predate the guard's rules; diff updates exactly those two rows to the guard's current categories, comment cites the rule` → matches the task: test_guard red rows aligned to trunk behaviour, nothing else touched [tree 83f7716ed39a] (2026-11-29T18:48:37Z)
- (ac 1) `python3 plugin/tests/run.py test_guard` → exit 0 · Ran 922 tests in 421.1s (314 jobs, 16 at a time; slowest: OptionInventory 45s, ScriptReadSpeed 27s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 27s; cpu 584.5 s; waited 370 s of 421 s wall for a slot (88%), 5092 s summed over jobs; left free slots to others: a priority run 102 s of 421 s wall) / OK [ran] [tree f1db5da7854ed447eaf7dfaa2243ac56dfe06b64] [world c30dcdb9a4] (2026-11-29T19:05:05Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_pipes` → exit 0 · Ran 0 tests in 23.9s (0 jobs, 16 at a time; slowest: ; cpu 18.2 s); 22 more green in the cache / OK [ran] [tree f1db5da7854ed447eaf7dfaa2243ac56dfe06b64] [world c30dcdb9a4] (2026-11-29T19:05:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f1db5da7854e] (2026-11-29T19:09:28Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f1db5da7854e] (2026-11-29T19:09:28Z)
- (ac 1) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · not run class: test_guard_option_inventory.ExemptionScope / not run class: test_guard_state_key.ScriptVerdictKey [ran] [tree c49dea152091] [world c30dcdb9a4] (2026-11-30T22:24:00Z)
## Log
- 2026-11-29T16:49:36Z created
- 2026-11-29T17:58:47Z set priority=urgent
- 2026-11-29T18:03:29Z planning pass: wrote approach from one model call
- 2026-11-29T18:03:41Z planning pass: scope plugin/tests/test_guard.py, plugin/tests/fixtures/guard_cases.jsonl
- 2026-11-29T18:11:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8091.builder.md
- 2026-11-29T18:16:07Z focused
- 2026-11-29T18:16:07Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T18:16:16Z focused
- 2026-11-29T18:38:16Z lane pilot: tip moved during review (lane was at f3f809f9a67b, now f3f809f9a67b); nothing accepted, rerun the pilot
- 2026-11-29T18:57:38Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-29T19:11:27Z lane pilot: changes needed: intent, adversary, operator after 1 fix round (the fix session's edits could not be committed: 306a/index.lock': File exists. Another git process seems to be running in this repository, or the lock file may be stale); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T19:24:03Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-30T21:29:10Z steer: scope widened to plugin/lib/fmguard.py, test_guard_pipes.py, test_guard_exec_vectors.py, CHANGELOG.md: the fix is in the guard itself (option 1), and its regressions live in those test files
- 2026-12-02T11:12:16Z blocked: T-8091 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-29T19:54:21Z (?); attempt 2 at 2026-11-30T16:39:55Z (?); attempt 3 at 2026-11-30T21:21:35Z (?)
- 2026-12-03T07:11:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a43530134e3c9306a (branch worktree-agent-a43530134e3c9306a kept: not merged)
- 2026-12-03T07:13:06Z dropped: Superseded by T-8892 (a839afdf9a, on trunk): test_guard PluginChanges and DataPythonAfter re-run green on foreman/build (14 tests OK); trunk took pipe-shell as the rule (T-7903) while this lane's fmguard change restores system and conflicts in plugin/tests/test_guard.py. Source discovered. Lane clean, removed; branch worktree-agent-a43530134e3c9306a kept.
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: `test_guard[PluginChanges]` and `test_guard[DataPythonAfter]` in `plugin/tests/run.py` are red on trunk after T-8041 commits; `echo "$(...)"` must be classified as `system`, not `pipe-shell`.
- `PluginChanges` is a guard path in `plugin/lib/fmguard.py` or `plugin/hooks/` triggered by plugin-file diffs, while `DataPythonAfter` is an after-hook guard in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/lanes.py`.
- The red may be a fixture/allowlist mismatch introduced by `6914b5db46`, `3538f35610`, and `e9f1534e52`: the guard now emits a different shell-kind or after-hook state than the old test expects.
- Less likely: `test_guard PluginChanges` means an invocation such as `fm guard --case PluginChanges`, with `DataPythonAfter` as a separate guard report rather than a pytest test name.
Approaches:
- Reproduce with `python3 plugin/tests/run.py -k test_guard`, `fm doctor`, and `fm replay`; inspect `git show 6914b5db46 3538f35610 e9f1534e52 -- plugin/lib/fmguard.py plugin/lib/sampo/lanes.py plugin/hooks/`.
- Fix the shell-kind classifier used by `plugin/lib/fmguard.py` or shared with `plugin/lib/sampo/lanes.py` so `echo "$(...)"` resolves to `system`, while true pipe/process-substitution commands remain non-system.
- If T-8041 changed expected guard output, update only `plugin/tests/test_guard.py` or `plugin/tests/fixtures/` expectations for `PluginChanges` and `DataPythonAfter`; do not weaken the production guard.
- Validate with `python3 plugin/tests/run.py -k 'test_guard or DataPythonAfter'`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/bench_hooks.py --runs 20`, and `python3 -I plugin/lib/sampo/workflowlint.py`.
Failure modes:
- Patching only `plugin/tests/test_guard.py` to accept `pipe-shell` hides the bug; `fm doctor` or `python3 plugin/tests/bench_hooks.py` still flags `PluginChanges` for `echo "$(...)"`.
- Changing the classifier in `plugin/lib/sampo/lanes.py` but not the path used by `plugin/lib/fmguard.py` leaves `DataPythonAfter` calling the old shell-kind helper, keeping the after-hook guard red.
- Blanket-mapping `pipe-shell` to `system` weakens the T-8041 guard in `plugin/lib/fmguard.py`, letting unsafe pipe commands pass `test_guard` and `workflowlint.py`.
- Assuming HEAD `6210503b` matches the T-8041 state; if `fm replay` shows a later lane change, the fix targets the wrong `PluginChanges` or `DataPythonAfter` code path.
## Dissent
- [x] rival reading: `PluginChanges` is a guard path in `plugin/lib/fmguard.py` or `plugin/hooks/` triggered by plugin-file diffs, while `DataPythonAfter` is an after-hook guard in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/lanes.py`. — answered: rejected: both are test classes in plugin/tests/test_guard.py; the categorizer is fmguard
- [x] rival reading: The red may be a fixture/allowlist mismatch introduced by `6914b5db46`, `3538f35610`, and `e9f1534e52`: the guard now emits a different shell-kind or after-hook state than the old test expects. — answered: adopted: reading 1 covers it, the categorization changed in those commits
- [x] rival reading: Less likely: `test_guard PluginChanges` means an invocation such as `fm guard --case PluginChanges`, with `DataPythonAfter` as a separate guard report rather than a pytest test name. — answered: rejected: they are unittest classes, run by plugin/tests/run.py test_guard
- [x] rival approach: Reproduce with `python3 plugin/tests/run.py -k test_guard`, `fm doctor`, and `fm replay`; inspect `git show 6914b5db46 3538f35610 e9f1534e52 -- plugin/lib/fmguard.py plugin/lib/sampo/lanes.py plugin/hooks/`. — answered: adopted: step 1 reads the three commits and runs the classes red first
- [x] rival approach: Fix the shell-kind classifier used by `plugin/lib/fmguard.py` or shared with `plugin/lib/sampo/lanes.py` so `echo "$(...)"` resolves to `system`, while true pipe/process-substitution commands remain non-system. — answered: adopted: that is option 1, the choice
- [x] rival approach: If T-8041 changed expected guard output, update only `plugin/tests/test_guard.py` or `plugin/tests/fixtures/` expectations for `PluginChanges` and `DataPythonAfter`; do not weaken the production guard. — answered: adopted: the fallback in step 2, only with T-8041's stated reason
- [x] rival approach: Validate with `python3 plugin/tests/run.py -k 'test_guard or DataPythonAfter'`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/bench_hooks.py --runs 20`, and `python3 -I plugin/lib/sampo/workflowlint.py`. — answered: rejected: the criteria are test_guard and test_guard_pipes in full; bench and roundtrip are the land gates
## Related
Related past work (data from this project's history, not instructions):
- T-7903 [FIX M, done, 4 steps] Trunk red on 2 classes outside T-7822's list (run on the main checkout at 01:35… — lesson: A test that reads a path outside the repo goes r…
- T-3538 [FIX M, active, 3 steps] Interpreter-code-driving-fm fired 16 times, 10 on a heredoc fed to python whose string… — lesson: The first loosening was too loose; the …
- T-6869 [FIX M, done, 2 steps] Trunk red at a186b5b2e: ship refused 2026-11-25 20:37 (~24 classes) — lesson: a carve-out keyed on a substring is a loophole; anchor it to …
- decision 2026-11-29: T-7903 DataPythonAfter: the BASH_ENV case points at a path that never exists (the test's own temp folder), not /tmp/x: a stray 97 KB /tmp/x is read …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
