---
id: T-3516
type: CLEAN
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:11:45Z
updated: 2026-12-03T20:36:51Z
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T19:13:27Z
plan0_scope: []
recoveries: [run_unfinished@2026-11-27T05:46:57Z, run_unfinished@2026-11-27T12:20:30Z, run_unfinished@2026-12-01T17:01:00Z]
builder_model: sonnet
ptier: risky
ptier_why: sensitive: .github/workflows/test.yml, design/sampo/tokens.json, install.sh, 7 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/board-palette.ts, mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/hooks/hooks.json, 38 left out
verified: strong
unproven: [data, docs, infra, tui-unshot, ui-unshot]
review_tree: 54a57444fd19
deferred_to: T-7233
deferred_tree: 81d9cdaff5e6
pilot_tip: 6763cc42406d7cf46c73cde1f6cc7949f1532b23
pilot_code: b7b3e25f864d
pilot_ok: [adversary:6763cc42406d7cf46c73cde1f6cc7949f1532b23, edge:6763cc42406d7cf46c73cde1f6cc7949f1532b23, operator:6763cc42406d7cf46c73cde1f6cc7949f1532b23, maintainer:6763cc42406d7cf46c73cde1f6cc7949f1532b23]
pilot_reason: reviewed at 6763cc42406d, changes needed: waiting for the builder's next commit
parked_tip: 3c67a3feaa8deb1bb937e107fd23074b70a79516
parked_for: T-9467
builder: 2026-12-01T15:44:48Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-a1f994d44548d4471
lane_branch: worktree-agent-a1f994d44548d4471
lane_started: 2026-12-01T15:46:34Z
verify_gaps: []
pilot_for: tip:3c67a3feaa8deb1bb937e107fd23074b70a79516
lane_passed: {"tree": "54a57444fd19f89ce70619f791a18caaba64aff8", "cmds": ["python3 plugin/tests/run.py test_doctor"]}
dead_ask_said: 6763cc42406d7cf46c73cde1f6cc7949f1532b23
pilot_inputs: 5a330db9795b3658fb94fbc775a6b01d7e67ce25988e5e66d3a27998937ba809
pilot_escalated: 1 fix round made no commit: intent
pilot_done_at: 2026-12-01T16:59:28Z
pilot_exc_tip: 6763cc42406d7cf46c73cde1f6cc7949f1532b23
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T16:59:28Z
pilot_done_for: 2026-12-01T15:59:52Z
pilot_done_tip: 6763cc42406d7cf46c73cde1f6cc7949f1532b23
pilot_outcome: exception
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a1f994d44548d4471
pilot_pid: 105993
reviewed_tip: b097db9f54753a40e4d40ede929708992aee247d
accepted_tip: b097db9f54753a40e4d40ede929708992aee247d
accepted_at: 1796330211.7
---
# MASTER.md's module index lists all 140 modules under their old fm* names (fmcli,…
## Raw request
> CLEAN: MASTER.md's module index lists all 140 modules under their old fm* names (fmcli, fmagents, …) though the code is plugin/lib/sampo/*.py and the fm* files are 157-byte shims (T-2742): regenerate it with the new names
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] MASTER.md's module index names plugin/lib/sampo/<name>.py modules, not the fm* shims, and doctor's map check passes — verify with `python3 plugin/tests/run.py test_doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] regenerate the index with the new names
## Resume here
<!-- auto -->
- 2026-12-01T15:53:12Z steps 1/1 done
- git: worktree-agent-a1f994d44548d4471; 7 uncommitted: MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, plugin/lib/sampo/doctor.py, plugin/tests/test_docs.py, plugin/tests/test_planning.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_doctor.MapNamesRealModules` → ✗ exit 1 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: MapNamesRealModules 0s) / FAILED (1 classes: test_doctor.MapNamesRealModules) [ran] [tree 932c6770427b] [world 2f1906870a] (2026-11-06T19:15:15Z)
- (step 1) `python3 plugin/tests/run.py test_doctor test_docs.MapShards` → ✗ exit 1 · Ran 124 tests in 90.1s (46 jobs, 16 at a time; slowest: ViewsRepair 9s, Command 5s, LockProbe 5s) / FAILED (2 classes: test_doctor.Checks, test_docs.MapShards) [ran] [tree 749d57afc3cf] [world 2f1906870a] (2026-11-06T19:22:16Z)
- (step 1) `python3 plugin/tests/run.py test_doctor test_docs.MapShards` → exit 0 · Ran 124 tests in 48.6s (48 jobs, 16 at a time; slowest: ViewsRepair 6s, LockProbe 3s, Timing 3s) / OK [ran] [tree 749d57afc3cf] [world 2f1906870a] (2026-11-06T19:23:27Z)
- (step 1) `python3 plugin/tests/run.py test_doctor test_docs.MapShards` → exit 0 · Ran 123 tests in 86.7s (45 jobs, 16 at a time; slowest: ViewsRepair 9s, Command 8s, Timing 6s) / OK [ran] [tree d53a757e51ca] [world 2f1906870a] (2026-11-06T19:25:40Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 75 tests in 189.5s (49 jobs, 16 at a time; slowest: ViewsRepair 8s, HookFallback.test_sampo_doctor_reports_it 6s, Fits 6s; cpu 83.3 s; waited 156 s of 189 s wall for a slot (82%), 1834 s summed over jobs; left free slots to others: a priority run 4 s of 189 s wall); 129 more green in the cache / OK [ran] [tree 1224413f4070] [world c30dcdb9a4] (2026-11-27T06:03:07Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 1 unproven [ran] [tree 1224413f4070] [world c30dcdb9a4] (2026-11-27T06:03:07Z)
- (audit adversary) `Merged foreman/build into the lane (the land's merge_conflict fix): MASTER.md and files-lib-1/2/3 take build's text, each fmX bullet renamed to sampo/X.py where plugin/lib/sampo/X.py exists; fmguard and shim-named-differently bullets keep fmX as test_docs requires; test_doctor takes build's file. python3 plugin/tests/run.py test_doctor test_docs: 241 tests OK, exit 0.` → the diff is markdown index text and one test file; no executable code changed by this lane. Checked for leftover conflict markers (none) and that every module still has a bullet (test_docs green); the security-sensitive paths in the diff are build's, merged unchanged. [tree 1224413f4070] (2026-11-27T06:03:07Z)
- (audit self) `Merged foreman/build into the lane (the land's merge_conflict fix): MASTER.md and files-lib-1/2/3 take build's text, each fmX bullet renamed to sampo/X.py where plugin/lib/sampo/X.py exists; fmguard and shim-named-differently bullets keep fmX as test_docs requires; test_doctor takes build's file. python3 plugin/tests/run.py test_doctor test_docs: 241 tests OK, exit 0.` → no findings [tree 1224413f4070] (2026-11-27T06:03:07Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 1 unproven [ran] [tree 3c7f5e679fb7] [world c30dcdb9a4] (2026-11-27T06:08:20Z)
- (audit adversary) `test_map_room test_docs test_doctor: 247 tests OK (exit 0); every file-map index line is 160 characters or fewer; PluginFiles and MapShards pass` → the 54 cut lines keep their backtick names and shard links, so the PluginFiles and MapShards checks still find every module; the cut only removes description text, which lives in the shards [tree 3c7f5e679fb7] (2026-11-27T06:08:20Z)
- (audit self) `test_map_room test_docs test_doctor: 247 tests OK (exit 0); every file-map index line is 160 characters or fewer; PluginFiles and MapShards pass` → no findings [tree 3c7f5e679fb7] (2026-11-27T06:08:20Z)
- (step 1) `python3 plugin/tests/run.py test_doctor test_docs.MapShards` → exit 0 · Ran 144 tests in 55.1s (63 jobs, 16 at a time; slowest: ViewsRepair 8s, Fits 6s, HookFallback.test_sampo_doctor_reports_it 6s; cpu 84.7 s; waited 17 s of 55 s wall for a slot (30%), 215 s summed over jobs); 60 more green in the cache / OK [ran] [tree 79ea5baeb4c7] [world c30dcdb9a4] (2026-11-27T06:11:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 79ea5baeb4c7] (2026-11-27T06:43:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 79ea5baeb4c7] (2026-11-27T06:44:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 79ea5baeb4c7] (2026-11-27T06:44:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d447899b7dbd] (2026-11-27T06:49:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d447899b7dbd] (2026-11-27T06:49:18Z)
- (audit intent) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:49:19Z)
- (audit adversary) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:49:20Z)
- (audit maintainer) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:49:21Z)
- (audit intent) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:50:59Z)
- (audit adversary) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:51:00Z)
- (audit edge) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:51:00Z)
- (audit operator) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:51:00Z)
- (audit maintainer) `fm audit run (findings deferred to T-7204)` → ok [tree d447899b7dbd] (2026-11-27T06:51:01Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree d447899b7dbd] (2026-11-27T07:45:32Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree d447899b7dbd] (2026-11-27T07:45:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:49:28Z)
- (audit intent) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:49:28Z)
- (audit adversary) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:49:29Z)
- (audit edge) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:49:29Z)
- (audit maintainer) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:49:29Z)
- (audit intent) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:50:22Z)
- (audit adversary) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:50:22Z)
- (audit edge) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:50:22Z)
- (audit operator) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:50:22Z)
- (audit maintainer) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T07:50:23Z)
- (audit intent) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T10:47:00Z)
- (audit adversary) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T10:47:01Z)
- (audit edge) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T10:47:01Z)
- (audit operator) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T10:47:02Z)
- (audit maintainer) `fm audit run (findings deferred to T-7233)` → ok [tree 81d9cdaff5e6] (2026-11-27T10:47:02Z)
- (step 1) `python3 plugin/tests/run.py test_doctor test_docs test_planning` → exit 0 · Ran 73 tests in 80.1s (43 jobs, 16 at a time; slowest: LockProbe 6s, Fits 6s, DocsProof 3s; cpu 51.8 s; waited 54 s of 80 s wall for a slot (67%), 542 s summed over jobs); 314 more green in the cache / OK [ran] [tree 77f403990597] [world c30dcdb9a4] (2026-11-27T12:29:24Z)
- (audit self) `intent: fixes the relay's two findings (doctor counts only sampo/X names; MASTER's plugin/lib section names sampo.X, not fmX shims); MapShards' shim check now uses the shim's sampo target, as PluginFiles does` → clean: 0 findings; inline fm names in docs/map shards are out of scope, captured as T-7330 [tree 77f403990597] (2026-11-27T12:29:31Z)
- (audit self) `adversary: test and doc text only, no input, subprocess, env, path or hook code touched` → clean: 0 findings [tree 77f403990597] (2026-11-27T12:29:32Z)
- (audit self) `edge: no TTY, state or branch dependency; the tests run on the tree as it stands` → clean: 0 findings [tree 77f403990597] (2026-11-27T12:29:32Z)
- (audit self) `operator: MASTER.md wording and one test helper; no install, default, hook or cost change; test_doctor and test_docs map checks green` → clean: 0 findings [tree 77f403990597] (2026-11-27T12:29:33Z)
- (audit self) `maintainer: MapShards was red at HEAD (fmcodebench checked as sampo/codebench.py, real target sampo/smithbench.py); the helper now reads the shim header as PluginFiles does, no duplicate logic left` → clean: 0 findings [tree 77f403990597] (2026-11-27T12:29:33Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 1 unproven [ran] [tree 77f403990597] [world c30dcdb9a4] (2026-11-27T12:32:00Z)
- (audit adversary) `self: five lenses at the final tree; test_doctor, test_docs, test_planning green (243 + 73 tests)` → test and doc text only, no input, subprocess, env, path or hook code; the shard-name check reads the repo's own lib headers, nothing outside it [tree 77f403990597] (2026-11-27T12:32:00Z)
- (audit self) `self: five lenses at the final tree; test_doctor, test_docs, test_planning green (243 + 73 tests)` → no findings [tree 77f403990597] (2026-11-27T12:32:00Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 1 unproven [ran] [tree 77f403990597] [world c30dcdb9a4] (2026-11-27T12:33:44Z)
- (audit adversary) `self: five lenses at the final tree; test_doctor, test_docs, test_planning green (243 + 73 tests)` → test and doc text only, no input, subprocess, env, path or hook code; the shard-name check reads the repo's own lib headers, nothing outside it [tree 77f403990597] (2026-11-27T12:33:44Z)
- (audit self) `self: five lenses at the final tree; test_doctor, test_docs, test_planning green (243 + 73 tests)` → no findings [tree 77f403990597] (2026-11-27T12:33:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 77f403990597] (2026-11-27T12:42:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 77f403990597] (2026-11-27T12:42:39Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 77f403990597] (2026-11-27T12:42:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 77f403990597] (2026-11-27T12:42:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 77f403990597] (2026-11-27T12:44:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 77f403990597] (2026-11-27T12:44:54Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:46:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:46:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:46:29Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:46:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:50:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:50:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:50:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a0f07e8df567] (2026-11-27T12:50:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ac4ae5e75428] (2026-11-27T12:53:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ac4ae5e75428] (2026-11-27T12:53:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ac4ae5e75428] (2026-11-27T12:53:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ac4ae5e75428] (2026-11-27T12:53:58Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ac4ae5e75428] (2026-11-27T12:53:58Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 202 tests in 37.5s (79 jobs, 14 at a time; slowest: ViewsRepair 12s, Fits 10s, HookFallback.test_sampo_doctor_reports_it 9s; cpu 89.5 s; waited 7 s of 37 s wall for a slot (19%), 48 s summed over jobs); 11 more green in the cache / OK [ran] [tree 47046d6c0573] [world c30dcdb9a4] (2026-12-01T15:49:57Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 80 s [ran] [tree 54a57444fd19] [world c30dcdb9a4] (2026-12-01T15:58:45Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 75 tests in 152.0s (49 jobs, 14 at a time; slowest: ViewsRepair 25s, HookFallback.test_sampo_doctor_reports_it 14s, LockProbe 12s; cpu 111.3 s; waited 107 s of 152 s wall for a slot (71%), 1125 s summed over jobs; left free slots to others: a priority run 16 s of 152 s wall); 142 more green in the cache / OK [ran] [tree 54a57444fd19f89ce70619f791a18caaba64aff8] [world c30dcdb9a4] (2026-12-01T16:02:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 54a57444fd19] (2026-12-01T16:09:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54a57444fd19] (2026-12-01T16:09:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54a57444fd19] (2026-12-01T16:09:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 54a57444fd19] (2026-12-01T16:09:24Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor test_docs test_planning test_map_room` → exit 0 · Ran 229 tests in 441.2s (107 jobs, 14 at a time; slowest: CalibrationLedger.test_slow_gates_m_not_s_and_the_digest_says_so 20s, ViewsRepair 15s, HookFallback.test_sampo_doctor_reports_it 13s; cpu 162.2 s; waited 399 s of 441 s wall for a slot (90%), 4953 s summed over jobs; left free slots to others: a priority run 28 s of 441 s wall); 202 more green in the cache / OK [ran] [tree 59f8fffd66a4] [world c30dcdb9a4] (2026-12-01T17:23:42Z)
- (audit intent) `builder self-review at tip cb740be89a; lead check: trunk merged, criteria re-run in the lane` → python3 plugin/tests/run.py test_doctor: 126 tests OK; MASTER.md module index names sampo/X.py modules and doctor's map check passes [tree 74099eea2c35] (2026-12-03T13:16:30Z)
- (audit adversary) `builder self-review at tip cb740be89a; lead check: trunk merged, criteria re-run in the lane` → read the diff: doctor.py missing_modules regex only (no input, exec, path or guard code); rest is MASTER.md/docs map text and tests; no secfindings section for T-3516 [tree 74099eea2c35] (2026-12-03T13:16:31Z)
- (audit edge) `builder self-review at tip cb740be89a; lead check: trunk merged, criteria re-run in the lane` → regex rejects sampo.core.unproven and sampo/core/x folder paths as module names; test_doctor 126 OK [tree 74099eea2c35] (2026-12-03T13:16:31Z)
- (audit intent) `builder self-review at tip b097db9f54; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_doctor: 214 OK; test_docs (after dropping a stale duplicate auto_evidence shim bullet the trunk merge brought): OK; test_left_out test_fast_equiv: 75 OK; diff is docs map plus doctor.missing_modules and tests [tree e4a4fb96ff2b] (2026-12-03T20:36:42Z)
- (audit adversary) `builder self-review at tip b097db9f54; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the doctor.py and test diffs: regex-only module-name check, no guard/exec/secret code touched; no T-3516 secfindings [tree e4a4fb96ff2b] (2026-12-03T20:36:43Z)
- (audit edge) `builder self-review at tip b097db9f54; lead check: trunk merged, criteria and repo-shape re-run in the lane` → missing_modules regex rejects sampo.core.unproven and sampo/core/x as names; tests cover both; duplicate-bullet edge from trunk merge fixed [tree e4a4fb96ff2b] (2026-12-03T20:36:43Z)
## Log
- 2026-11-06T19:11:45Z created
- 2026-11-06T19:12:39Z set tier=S
- 2026-11-06T19:12:40Z planned: it has criteria and steps
- 2026-11-06T19:12:43Z lane: ~/.claude/foreman.lanes/T-3516 on foreman/T-3516
- 2026-11-06T19:13:26Z focused
- 2026-11-06T19:13:27Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T19:15:36Z focused
- 2026-11-06T19:15:49Z focused
- 2026-11-06T19:18:03Z focused
- 2026-11-06T19:20:09Z focused
- 2026-11-06T19:20:43Z focused
- 2026-11-06T19:21:32Z focused
- 2026-11-06T19:21:38Z focused
- 2026-11-06T19:21:48Z focused
- 2026-11-06T19:21:56Z focused
- 2026-11-06T19:22:37Z focused
- 2026-11-06T19:23:33Z focused
- 2026-11-06T19:24:04Z focused
- 2026-11-06T19:24:07Z focused
- 2026-11-06T19:24:12Z focused
- 2026-11-06T19:25:45Z focused
- 2026-11-07T06:01:37Z focused
- 2026-11-07T09:52:28Z focused
- 2026-11-08T06:09:32Z land: parked: conflicts with foreman/build: MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-3.md, plugin/tests/test_doctor.py
- 2026-11-18T03:23:44Z lane triage 2026-11-17: REWORK on today's trunk: Renames MASTER.md and docs/map bullets from fmX to sampo/X.py. Trunk still uses fmX (177 bullets in MASTER.md, 31 in files-lib-1) and has had 5+ days of map edits. / Conflicts: MASTER.md, test_doctor.py; 270-line rename churn. Redo as a scripted rename on current trunk plus the doctor/test_docs bullet-matcher change. Task stays open (low priority).
- 2026-11-27T05:47:16Z focused
- 2026-11-27T05:58:34Z surface waived: this lane's own change is the MASTER.md and docs/map index text plus test_docs; the UI and site files in the diff come from foreman/build's merge and this lane does not change them; no served page is affected
- 2026-11-27T06:08:46Z affected tests waived: affected test set 4841 s exceeds the 1500 s gate limit in a worker lane; the targeted run above covers it, and the full gate runs at the land
- 2026-11-27T06:09:40Z done
- 2026-11-27T11:39:56Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-11-27T11:42:53Z land: parked: its merge turns the repo-shape classes red (test_docs.MapShards, test_docs.PluginFiles)
- 2026-11-27T12:30:51Z follow-ups settled: f-d4dd407c dropped
- 2026-11-27T12:34:11Z affected tests waived: sampo run worker: the affected set (237 of 731 test files, 60% of recorded seconds) is too large for a close; the lane's land runs the full gate once; the tests that read MASTER.md and the doctor map 
- 2026-11-27T12:35:03Z done
- 2026-11-27T12:36:33Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T12:48:26Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-27T12:48:27Z land: parked: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-27T13:52:04Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-27T13:53:57Z land: parked: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-27T13:55:29Z blocked: the land parked the lane: red_after_merge (resumed 2 times by the queue runner: no more resumes)
- 2026-12-01T15:44:42Z builder stopped: lane ~/.claude/foreman.lanes/T-3516 removed, work kept on foreman/T-3516
- 2026-12-01T15:44:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3516.builder.md
- 2026-12-01T15:46:19Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a1f994d44548d4471: its start point is now this checkout's (was 8b61cb108); work done in the other is not in this diff
- 2026-12-01T15:46:19Z focused
- 2026-12-01T15:46:29Z focused
- 2026-12-01T16:10:24Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): The MASTER.md edits are not made: every Edit on that file is refused by a Sampo lease held by T-3111 (session e43fecc5) for about 5 more minutes. A retry was refused too. I raised an andon instead.- ✗ Modu
- 2026-12-01T16:59:28Z lane pilot: reviewed at 6763cc42406d, changes needed: waiting for the builder's next commit
- 2026-12-02T11:11:46Z blocked: T-3516 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-27T05:46:57Z (?); attempt 2 at 2026-11-27T12:20:30Z (?); attempt 3 at 2026-12-01T17:01:00Z (?)
## Follow-ups captured
- [dropped: filed as T-7330 (sampo capture --new)] CLEAN: docs/map shards still cite the old fm* shim names inline (about 400 lines in files-lib-*, ops-*, guide-1, files-1; MASTER's plugin/lib section is done under T-3516) (f-d4dd407c folded)
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-2748 [CLEAN M, done, 4 steps] Internals become Sampo (T-2742 step 4): plugin/lib/fmX.py moves to the package plugin/lib/sampo/ under the decided map, each old fmX.py s…
- T-2780 [CLEAN S, done, 1 steps] test_evolve_never_revises_the_guards_own_files tries the guard's files under their sampo names too (plugin/lib/sampo/hooks.py, replay, ev…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- .claude-plugin/marketplace.json
- .gitattributes
- .github/workflows/test.yml
- .gitignore
- BUILD_PROMPT.md
- CHANGELOG.md
- DESIGN.md
- INSTALL.md
- MASTER.md
- README.md
- bench/spec-suite/README.md
- bench/spec-suite/make.py
- bench/spec-suite/queue_suite.py
- demo/code-tui-tour.svg
- demo/code-tui.jsonl
- demo/code-tui.mp4
- demo/demo.cast
- demo/demo.mp4
- demo/demo.svg
- demo/figures/chart-closed-dark.svg
- demo/figures/chart-closed-light.svg
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/chart-tests-dark.svg
- demo/figures/chart-tests-light.svg
- demo/figures/data.json
- demo/figures/documentation-dark.svg
- demo/figures/documentation-light.svg
- demo/figures/features-dark.svg
- demo/figures/features-light.svg
