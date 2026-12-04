---
id: T-3625
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/train.py, plugin/tests/run.py, plugin/tests/test_lane_train.py, plugin/tests/test_run.py]
depends_on: []
source: discovered
created: 2026-11-07T05:39:33Z
updated: 2026-11-08T17:52:16Z
base_note: 
base: 92be1e7b9a468f09e5a9d52c4e82ad02310836a1
base_tree: e0ba145e1ee107f1ef565b901fc713735bd759ee
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T05:43:35Z
plan0_scope: []
builder_returned: 2026-11-07T09:46:06Z
lane_stop: merged 2026-11-07T10:05:17Z
lane_verified: 11af5613d8db8f5b85bfeec07c08a397a9cf9541
verified: strong
unproven: [docs]
---
# Test isolation: run.py hands each test class the caller's environment, so an operator…
## Raw request
> FIX: test isolation: run.py hands each test class the caller's environment, so an operator switch set for a merge runner (FOREMAN_LOAD_GATE=0) made test_lanes.LoadGates and test_lane_train.Train.test_probes_run_three_at_once... fail, and a whole express train (40 min) read the base as red and landed nothing. run.py (or helpers' base env) should drop operator switches (FOREMAN_LOAD_GATE, FOREMAN_FULL_GATE, FOREMAN_SENTINEL, FOREMAN_NO_BACKGROUND, SAMPO_SLOT_PRIORITY...) from a class's env, and a test that needs one sets it itself; plus: before a train's full gate, probe the base's affected classes first when the env differs from the last green base run, so a red base costs minutes, not the whole gate
## Interpretation
Reading 1 (chosen): run.py must not pass operator switches into test classes, and a train should find a red base cheaply before its full gate. Reading 2 (ruled out): only the merge runner was wrong to set FOREMAN_LOAD_GATE=0, so fix the runner. Ruled out because any caller (a builder's shell, the user's shell, a close) can carry the same switches, and the 40-min cost of a red base read is the train's, whatever caused it.
## Assumptions (confidence)
## Acceptance criteria
- run.py drops operator switches (FOREMAN_LOAD_GATE, FOREMAN_FULL_GATE, FOREMAN_SENTINEL, FOREMAN_NO_BACKGROUND, SAMPO_SLOT, SAMPO_SLOT_PRIORITY and any other FOREMAN_*/SAMPO_* switch that changes behaviour under test) from each test class's env, with a short allowlist for the ones run.py itself needs; a test that needs a switch sets it itself :: python3 plugin/tests/run.py test_run_env (new test: with FOREMAN_LOAD_GATE=0 in the caller env, test_lanes.LoadGates passes)
- before a train's full gate, the train runs the base's affected classes first when the env or base differs from the last green base run, so a red base is found in minutes, not after the whole gate :: python3 plugin/tests/run.py test_lane_train
- [x] run.py drops operator switches from each test class's env; with FOREMAN_LOAD_GATE=0 SAMPO_SLOT=none in the caller env, test_lanes.LoadGates and test_lane_train pass — verify with `FOREMAN_LOAD_GATE=0 SAMPO_SLOT=none python3 plugin/tests/run.py test_lanes test_lane_train test_run`
- [x] a train probes its base's affected classes before the full gate when base sha or env differs from the last green base run, so a red base costs minutes — verify with `python3 plugin/tests/run.py test_lane_train`
## Non-goals
## Approach (options → choice → why)
1) Strip operator switches where run.py builds each class's env (denylist by prefix FOREMAN_/SAMPO_ behaviour switches, allowlist what run.py itself needs). Likely outcome: one change covers every caller; fails if: a test relied on inheriting a switch, which the full suite shows at once. 2) Every test that reads a switch sets or clears it in setUp. Likely outcome: works per test; fails if: a new test forgets, which is how this happened. 3) Use what exists: helpers already build a clean env for some subprocess tests (grep the helpers for an env builder) - extend that to the class runner. Likely outcome: same as 1 if the helper fits run.py's spawn. 4) Do less: only the merge runner scrubs its env. Fails if: any other caller sets a switch. Choice 1 using the helper from 3 where it fits (85%): one place, all callers; tests that need a switch already set it. Base probe: reuse the train's per-lane precheck on the base commit, cached by base sha + env digest.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: operator switch in caller env reaches a class; strip list in run.py
2. [x] train base probe before the full gate, cached by base sha + env digest
## Resume here
<!-- auto -->
- 2026-11-07T09:44:54Z steps 2/2 done
- git: worktree-agent-ab47fb400f20cdb21; 2 uncommitted: plugin/tests/run.py, plugin/tests/test_run.py
- touched since last checkpoint: MASTER.md, docs/map/files-1.md, docs/map/files-lib-3.md, docs/map/ops-1.md, plugin/hooks/hook, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/grants.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/map.py, plugin/lib/sampo/py.py, plugin/lib/sampo/watch.py, plugin/tests/test_cli_speed.py
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_run test_ci_annotations` → exit 0 · Ran 111 tests in 38.4s (70 jobs, 16 at a time; slowest: UnknownNames 22s, Ship 22s, Bench 18s) / OK [ran] [tree 1dfe0ee5889e] [world 2f1906870a] (2026-11-07T05:49:12Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 21 tests in 15.0s (21 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, Train.test_a_middle_culprit_costs_one_regate_more 4s, AffectedGate.t [ran] [tree 1dfe0ee5889e] [world 2f1906870a] (2026-11-07T05:49:28Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_run -k ChildEnv` → ✗ exit 1 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: ChildEnv 0s) / FAILED (1 classes: test_run.ChildEnv) [ran] [tree 1fa74cd92e98] [world 2f1906870a] (2026-11-07T05:51:06Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_run -k ChildEnv` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: ChildEnv 0s) / OK [ran] [tree 009b4b39f637] [world 2f1906870a] (2026-11-07T05:51:11Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_lane_train test_run test_lanes` → exit 0 · Ran 339 tests in 27.2s (267 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the [ran] [tree 009b4b39f637] [world 2f1906870a] (2026-11-07T05:52:13Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 3ceaae467cd1] (2026-11-07T15:37:56Z)
- (ac 1) `FOREMAN_LOAD_GATE=0 SAMPO_SLOT=none python3 plugin/tests/run.py test_lanes test_lane_train test_run` → exit 0 · Ran 414 tests in 17.3s (243 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the [ran] [tree 3ceaae467cd1] [world 2f1906870a] (2026-11-07T15:38:27Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 36 tests in 7.0s (34 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 7s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_con [ran] [tree 3ceaae467cd1] [world 2f1906870a] (2026-11-07T15:38:27Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 3ceaae467cd1] (2026-11-07T15:38:27Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 3ceaae467cd1] (2026-11-07T15:38:27Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 3ceaae467cd1] (2026-11-07T15:38:27Z)
## Log
- 2026-11-07T05:39:33Z created
- 2026-11-07T05:42:50Z planned: it has criteria and steps
- 2026-11-07T05:43:04Z criterion 1 verify: `FOREMAN_LOAD_GATE=0 SAMPO_SLOT=none python3 plugin/tests/run.py test_lanes test_lane_train test_run_env` → `FOREMAN_LOAD_GATE=0 SAMPO_SLOT=none python3 plugin/tests/run.py test_lanes test_lane_train test_run`
- 2026-11-07T05:43:35Z focused
- 2026-11-07T05:43:35Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T09:46:12Z follow-up: EnvClassified scans lib/hooks/bin only; names read only in plugin/tests/run.py (e.g. NO_TEST_CACHE) are never flagged - extend the scan to run.py
- 2026-11-07T10:05:17Z merged worktree-agent-ab47fb400f20cdb21 in merge train
- 2026-11-07T10:12:57Z verified: the full suite is green on 11af5613d
- 2026-11-07T15:37:56Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/train.py', 'plugin/tests/run.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_run.py']
- 2026-11-07T15:37:56Z scope: widened at merge to the reviewed lane's own diff (11af5613d), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T15:38:45Z done
- 2026-11-07T15:38:48Z committed 176946a5a (1 file)
- 2026-11-08T17:52:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab47fb400f20cdb21
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3474 [PERFORMANCE M, done, 1 steps] Sampo lane train spends gate runs on lanes it could have known were unmergeable: run git… — lesson: A check that costs a full suite…
- T-3602 [FEATURE M, active, 4 steps] PERFORMANCE merge blame without reruns (user 2026-11-06: why rerun tests to find which…
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- similar finished tasks took 1–3 steps
## Measurements
a red base from an env change found before the full gate (minutes) instead of after it (40 min tonight); steady-state cost 0 extra runs (base check keyed on env digest); 339 tests OK
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- An operator switch set for a runner is part of the test's input unless the runner strips it: strip by an explicit list a test keeps complete, and check the base only when what changed (the env) could have turned it red.
## Files touched
- plugin/tests/run.py
- plugin/tests/test_run.py
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- MASTER.md
- docs/map/files-1.md
- docs/map/files-lib-3.md
- docs/map/ops-1.md
- plugin/hooks/hook
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/friction.py
- plugin/lib/sampo/grants.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/py.py
- plugin/lib/sampo/watch.py
- plugin/tests/test_cli_speed.py
- plugin/tests/test_core.py
- plugin/tests/test_fmpy.py
- plugin/tests/test_fmshot.py
- plugin/tests/test_ledger_kinds.py
- plugin/tests/test_run_cache.py
- plugin/tests/test_selfgate.py
- CHANGELOG.md
