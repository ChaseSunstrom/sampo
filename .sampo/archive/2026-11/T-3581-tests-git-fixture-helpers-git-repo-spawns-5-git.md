---
id: T-3581
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/tests/helpers.py, plugin/tests/test_helpers_env.py]
depends_on: []
source: discovered
created: 2026-11-07T02:49:34Z
updated: 2026-11-07T14:16:54Z
base: 778a10dc7330f1b50d0a2a28c4e2ffb42ba1e12d
base_tree: 2a8c3149a7d4e1cf674d25e401b5213aa4023877
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-07T04:25:33Z
plan0_scope: []
lane_stop: merged 2026-11-07T08:11:02Z
lane_verified: ac2894487fe01d7114df04cea407b7e244e693de
verified: strong
unproven: [meaning, perf-typed]
---
# Tests' git fixture: helpers.git_repo spawns 5 git processes per test (init, 2x config,…
## Raw request
> PERFORMANCE: tests' git fixture: helpers.git_repo spawns 5 git processes per test (init, 2x config, add, commit; ~35,000 per suite) and test_lane_train.Train makes ~124 git calls a test. A per-process template repo copied per test needs one 'git update-index -q --refresh' after the copy (measured: a copied index reads dirty to diff-files/diff-index until refreshed), and every test in a process then shares one init commit hash and time; sweep the suite before trusting it (from T-3572)
## Interpretation
Every SampoTestCase setUp (and each direct helpers.git_repo call) spawns 5 git processes: init, 2x config, add, commit. Cut that per test without changing what a test sees (same files, identity, branch, one fresh init commit made now).
## Assumptions (confidence)
## Acceptance criteria
- [x] helpers.git_repo spawns one git process per repo after a process's first, and the copied repo reads clean with its own commit made at call time — verify with `nice -n 10 python3 plugin/tests/run.py test_helpers_env`
- [x] every module that calls git_repo directly stays green — verify with `nice -n 10 python3 plugin/tests/run.py test_helpers_env test_projects test_ecosystem test_code_hardening test_serve test_repeats test_recall test_knowledge test_friction test_foresight test_find test_mint test_reliability_tools test_subdir_matrix test_doctor test_guard test_ci_watch`
## Non-goals
## Approach (options → choice → why)
Options: (a) per-process template repo with the commit already made, copied per test + one 'git update-index --refresh' (1 git/test, but every test shares one commit hash and an old commit time: lanes/rune/recall read commit times); (b) git init + identity written straight into .git/config + add + commit (3 git/test); (c) per-process template holding init + identity + the added README (no commit), copied per test, then only 'git commit' (1 git/test; commit refreshes the copied index itself, and the commit is made now, so hash and time match today's). Choice: (c): fewest processes and nothing a test can see changes. The template's identity is appended to .git/config as the exact text git config writes (2 fewer processes per class).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test in test_helpers_env: one git process per repo after the first, clean copy, commit made at call time
2. [x] helpers.git_repo copies a per-process template (init, identity, added README) and only runs git commit
3. [x] Run every direct git_repo caller module; measure git processes and wall/CPU before and after
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_helpers_env` → ✗ exit 1 · Ran 5 tests in 1.9s (3 jobs, 16 at a time; slowest: GitEnvIsolation 0s, ScratchRepoCost 0s, GateKeyIsolation 0s) / FAILED (1 classes: test_helpers_env.ScratchRepoCost) [ran] [tree f89b7fb41f02] [world 2f1906870a] (2026-11-07T04:26:59Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_helpers_env` → exit 0 · Ran 5 tests in 1.1s (3 jobs, 16 at a time; slowest: GitEnvIsolation 0s, ScratchRepoCost 0s, GateKeyIsolation 0s) / OK [ran] [tree 45d50547f299] [world 2f1906870a] (2026-11-07T04:27:39Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_helpers_env test_projects test_ecosystem test_code_hardening test_serve test_repeats test_recall test_knowledge test_friction test_foresight test_find test_mint test_reliability_tools test_subdir_matrix test_doctor test_guard test_ci_watch` → exit 0 · Ran 856 tests in 472.6s (306 jobs, 16 at a time; slowest: FindRenders 39s, GuardAgainstBash 39s, Mutation 32s) / OK [ran] [tree 45d50547f299] [world 2f1906870a] (2026-11-07T04:50:51Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 022e55a10bed] (2026-11-07T14:16:01Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_helpers_env` → exit 0 · Ran 5 tests in 0.6s (3 jobs, 16 at a time; slowest: GitEnvIsolation 0s, ScratchRepoCost 0s, GateKeyIsolation 0s) / OK [ran] [tree 022e55a10bed] [world 2f1906870a] (2026-11-07T14:16:32Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_helpers_env test_projects test_ecosystem test_code_hardening test_serve test_repeats test_recall test_knowledge test_friction test_foresight test_find test_mint test_reliability_tools test_subdir_matrix test_doctor test_guard test_ci_watch` → exit 0 · Ran 896 tests in 26.3s (299 jobs, 16 at a time; slowest: Run 16s, Mutation 16s, FindRenders 14s) / OK [ran] [tree 022e55a10bed] [world 2f1906870a] (2026-11-07T14:16:32Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 022e55a10bed] (2026-11-07T14:16:32Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 022e55a10bed] (2026-11-07T14:16:32Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 022e55a10bed] (2026-11-07T14:16:32Z)
- (audit self) `lane review before merge, review findings fixed in a further round; self audit after the merge` → no findings [tree 022e55a10bed] (2026-11-07T14:16:32Z)
## Log
- 2026-11-07T02:49:34Z created
- 2026-11-07T04:25:11Z set tier=S
- 2026-11-07T04:25:24Z planned: it has criteria and steps
- 2026-11-07T04:25:28Z lane: ~/.claude/foreman.lanes/T-3581 on foreman/T-3581
- 2026-11-07T04:25:33Z focused
- 2026-11-07T04:25:33Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-07T08:11:02Z merged foreman/T-3581 in merge train
- 2026-11-07T08:17:43Z verified: the full suite is green on 2f4e59e17, which contains ac2894487
- 2026-11-07T14:16:01Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/tests/helpers.py', 'plugin/tests/test_helpers_env.py']
- 2026-11-07T14:16:01Z scope: widened at merge to the reviewed lane's own diff (ac2894487), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T14:16:50Z done
- 2026-11-07T14:16:52Z committed ec190714f (1 file)
- 2026-11-07T14:16:54Z lane removed: ~/.claude/foreman.lanes/T-3581; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state
- T-3585 [PERFORMANCE M, active, 3 steps] finished_lanes (core.py) re-runs 3 git calls per lane (~250 git processes at 83 lanes,…
- decision 2026-11-04: [confidence: 90%] Snapshot before a one-way step: ground (done by recon: mods/foreman-ui kit.ts/register.tsx/rows.tsx, smithtui.py, tokens.json, pan…
- similar past tasks were L: consider --tier L
- the similar finished task took 4 steps
## Measurements
git processes per scratch repo 5.00 -> 1.02; fixture CPU 8.4 -> 4.0 ms/repo; wall ~21 -> 9 ms/repo (100-repo micro-bench, 3 runs, load ~35); 8 heavy modules 3911 -> 3209 git processes; ~28,000 fewer git processes per full suite (estimate)
## Lessons
- To make a cheaper fixture, keep from the template only what never changes, and redo per test anything a test can observe, like commit time and hash.
## Plan gaps
- failed first: step 1 Failing test in test_helpers_env: one git process per repo after the first, clean copy, commit made…
## Files touched
- CHANGELOG.md
- plugin/tests/helpers.py
- plugin/tests/test_helpers_env.py
