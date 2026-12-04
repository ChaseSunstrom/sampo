---
id: T-4968
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T08:02:20Z
updated: 2026-11-27T11:24:40Z
base: 615ba0f020fcd82a86e9df9dbb68d0a0593761c2
lane_stop: merged 2026-11-27T11:23:48Z
lane_stop_tip: 6af5e87140cfc608c549242a524deb631796e50e
resume_why: the land parked the lane: merge_conflict
recoveries: [run_unfinished@2026-11-27T05:46:59Z]
builder_model: haiku
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-27T05:47:54Z
plan0_scope: []
review_tree: 734683c8dfd6
pilot_for: tip:95ca026e35a526f6908fe634b41fef2b5efe05f1
deferred_to: T-7238
deferred_tree: 734683c8dfd6
pilot_tip: 793be4630bdd7b3b9df19b7bf224bb3755064c20
pilot_code: d49b21196a3c
pilot_ok: [adversary:793be4630bdd7b3b9df19b7bf224bb3755064c20, operator:793be4630bdd7b3b9df19b7bf224bb3755064c20]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T07:57:19Z
changes_asked_tree: 734683c8dfd6
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
ptier: risky
ptier_why: sensitive: design/sampo/tokens.json, install.sh, mods/sampo-ui/hooks/hooks.json, 7 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/board-palette.ts, mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/hooks/hooks.json, 26 left out
pilot_done_for: tip:95ca026e35a526f6908fe634b41fef2b5efe05f1
pilot_done_tip: 95ca026e35a526f6908fe634b41fef2b5efe05f1
pilot_done_at: 2026-11-27T06:03:04Z
pilot_exc_tip: 95ca026e35a526f6908fe634b41fef2b5efe05f1
pilot_exc_tries: 1
verified: strong
unproven: [data, docs, infra, red, tui-unshot, ui-unshot]
builder_returned: 2026-11-27T06:06:28Z
reviewed_tip: 793be4630bdd7b3b9df19b7bf224bb3755064c20
accepted_tip: 793be4630bdd7b3b9df19b7bf224bb3755064c20
accepted_at: 1795776499.6
base_tree: 6b2ed21e832fcb73583bf58caf94db1ce36b1514
---
# The gate's stable cargo folder grows without bound: kith's reached 39 GB (26 GB incremental, 201 kithd builds) because the over-cap rule spares a folder used in the last hour and gates use it hourly; the run that holds its lock trims it, and throwaway runs build without incremental
## Raw request
> The gate's stable cargo folder grows without bound: kith's reached 39 GB (26 GB incremental, 201 kithd builds) because the over-cap rule spares a folder used in the last hour and gates use it hourly; the run that holds its lock trims it, and throwaway runs build without incremental
## Interpretation
Reading 1: The stable gate cargo folder must be bounded by the one run that holds its lock: that run removes leftover incremental folders and empties the folder when it is over half the lane cap, and throwaway runs (gate, train, ship, post-merge verify) build with CARGO_INCREMENTAL=0. Reading 2 (ruled out): only switch off incremental and keep the last-hour spare, which leaves the folder used hourly to grow without bound. Ruled out too: a fresh private folder per run, which means cold builds of 8-15 GB per run (T-4764 removed that).
## Assumptions (confidence)
## Acceptance criteria
- [x] a throwaway run's command sees CARGO_INCREMENTAL=0 unless the caller set it, and a lane's own run is unchanged — verify with `python3 plugin/tests/run.py test_cargo_lanes`
- [x] the run that takes the stable gate folder's lock removes its leftover incremental folders, and empties the folder when it is over half the lane cap; a private folder and a link are never touched — verify with `python3 plugin/tests/run.py test_cargo_lanes`
- [x] cargo lane and gate tests stay green — verify with `python3 plugin/tests/run.py test_cargo_disk test_cargo_lanes`
## Non-goals
## Approach (options → choice → why)
A complete version: throwaway runs (gate, train, ship, post-merge verify) build without incremental; the stable folder is held to a bound by the one run that holds its lock; private folders and links untouched; doctor/tidy unchanged. Options: (1) trim under the lock at the run's start: the holder is the only user, so the last-hour spare is moot; (2) let auto_prune/tidy take the gate when its lock is free, dropping the last-hour spare: needs a trigger, tidy is rare, a gate starting meanwhile is still guarded by the lock but the folder is busy most hours; (3) CARGO_INCREMENTAL=0 alone: stops the 26 GB of incremental but workspace crates still add a build per run to deps; (4) a fresh private folder each run: cold builds, the 8-15 GB per run T-4764 removed. Choice: 1 + 3: bounded by the holder, no new trigger, warm builds kept until the bound.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in test_cargo_disk (TheGateFolders)
2. [x] core.run_command: CARGO_INCREMENTAL=0 for throwaway runs; trim the stable folder under its lock
3. [x] docs: core docstrings, docs/map, CHANGELOG close fields
## Resume here
## Docs impact
docs/map/files-lib-5.md; core docstrings; CHANGELOG close field
## Verification evidence
- (step 1) `cd ~/.claude/foreman.lanes/T-4968 && python3 plugin/tests/run.py test_cargo_lanes -k TheGateRunsDoNotShareAFolder` → red as expected (exit 1) · Ran 11 tests in 1.2s (1 jobs, 8 at a time; slowest: TheGateRunsDoNotShareAFolder 1s; cpu 1.0 s) / FAILED (1 classes: test_cargo_lanes.TheGateRunsDoNotShareAFolder) [ran] [tree 0200ff70c8ef] [world c30dcdb9a4] (2026-11-18T08:03:42Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 0 tests in 6.8s (0 jobs, 8 at a time; slowest: ; cpu 3.1 s); 32 more green in the cache / OK [ran] [tree 4c58290999f3] [world c30dcdb9a4] (2026-11-18T08:06:25Z)
- (ac 2) `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 19 tests in 11.0s (2 jobs, 8 at a time; slowest: TheFolderEachLaneGets 2s, TheGatesOwnFolder 1s; cpu 7.1 s); 13 more green in the cache / OK [ran] [tree 4c58290999f3] [world c30dcdb9a4] (2026-11-18T08:06:37Z)
- (ac 3) `python3 plugin/tests/run.py test_cargo_disk test_cargo_lanes` → exit 0 · Ran 49 tests in 8.5s (2 jobs, 8 at a time; slowest: TheLaneConfig 2s, ThePrune 1s; cpu 8.5 s); 132 more green in the cache / OK [ran] [tree 4c58290999f3] [world c30dcdb9a4] (2026-11-18T08:06:46Z)
- (step 2) `python3 plugin/tests/run.py test_cargo_lanes test_cargo_disk` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 8 at a time; slowest: ; cpu 3.3 s); 181 more green in the cache / OK [ran] [tree 4c58290999f3] [world c30dcdb9a4] (2026-11-18T08:06:51Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_suite_hygiene` → exit 0 · Ran 46 tests in 31.8s (9 jobs, 8 at a time; slowest: DocsProof 3s, TaskLifecycle 3s, Site 3s; cpu 13.5 s; waited 20 s of 32 s wall for a slot (63%), 91 s summed over jobs; left free slots to others: a priority run 14 s of 32 s wall); 82 more green in the cache / OK [ran] [tree 4c58290999f3] [world c30dcdb9a4] (2026-11-18T08:07:23Z)
- (audit intent) `read the request against the diff: the folder that filled the disk (gate, 39 GB, 26 GB incremental) is bounded by the run that is its only user` → met: incremental off for throwaway runs, leftover incremental removed, emptied past half the cap; lane runs untouched (test) [tree 0200ff70c8ef] (2026-11-18T08:07:24Z)
- (audit adversary) `tried to make the trim remove something outside the cache: a link inside the gate whose target holds an incremental folder; a link as the gate itself; a run in a private folder while another holds the stable one` → held: links are skipped (is_dir without following, islink, realpath under the gate), a linked gate is left, only the lock holder trims (three tests); residual: a killed Sampo's orphaned cargo could still be building when the next holder empties the folder (the accepted T-4764 residual) [tree 0200ff70c8ef] (2026-11-18T08:07:24Z)
- (audit edge) `sizing a huge folder: bounded by GATE_SIZE_S, unsized is left; caller set CARGO_INCREMENTAL=1: kept; the folder missing: nothing done; emptied folder: the run still builds in the stable path (test)` → held [tree 0200ff70c8ef] (2026-11-18T08:07:24Z)
- (audit operator) `an operator sees a gate run start cold after the folder passes half the cap (once per fill, minutes for a Rust workspace) instead of a disk that fills; docs/map files-lib-5 names trim_gate, GATE_SHARE and GATE_SIZE_S` → acceptable: a cold build costs minutes, a full disk stops every session [tree 0200ff70c8ef] (2026-11-18T08:07:25Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 2 tests in 15.8s (1 jobs, 16 at a time; slowest: RealCargo 0s; cpu 5.8 s; waited 9 s of 16 s wall for a slot (56%), 9 s summed over jobs); 36 more green in the cache / OK [ran] [tree 2a3672ddad3a] [world c30dcdb9a4] (2026-11-27T05:55:03Z)
- (ac 2) `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 2 tests in 6.4s (1 jobs, 16 at a time; slowest: RealCargo 0s; cpu 5.7 s); 36 more green in the cache / OK [ran] [tree 2a3672ddad3a] [world c30dcdb9a4] (2026-11-27T05:55:11Z)
- (ac 3) `python3 plugin/tests/run.py test_cargo_disk test_cargo_lanes` → exit 0 · Ran 2 tests in 7.9s (1 jobs, 16 at a time; slowest: RealCargo 0s; cpu 7.1 s); 197 more green in the cache / OK [ran] [tree 2a3672ddad3a] [world c30dcdb9a4] (2026-11-27T05:55:19Z)
- `python3 plugin/tests/run.py test_cargo_lanes -k TheGateRunsDoNotShareAFolder` → ✗ exit 1 · run.py: no test matches test_cargo_lanes with -k TheGateRunsDoNotShareAFolder (start tree + this task's tests) [ran] [tree 2a3672ddad3a] [world c30dcdb9a4] (2026-11-27T05:56:12Z)
- `python3 plugin/tests/run.py test_cargo_lanes -k TheGateRunsDoNotShareAFolder` → exit 0 · Ran 11 tests in 2.4s (1 jobs, 16 at a time; slowest: TheGateRunsDoNotShareAFolder 1s; cpu 1.7 s) / OK [ran] [tree 2a3672ddad3a] [world c30dcdb9a4] (2026-11-27T05:56:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2a3672ddad3a] (2026-11-27T05:58:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2a3672ddad3a] (2026-11-27T05:58:11Z)
- (audit intent) `read the request against the merged diff: folder bounded by its lock holder, throwaway runs build without incremental` → met by code; warm-deps trade-off (wipe whole folder past cap/2) is the brief's chosen option, captured as a follow-up to document it and test a warm-deps case [tree 2a3672ddad3a] (2026-11-27T05:58:42Z)
- (audit adversary) `/security-review of the cargo trim: scandir paths, links skipped, rmtree only for basename gate under cargo_owned` → held: no link followed, a non-directory gate returns early; residual (symlinked parent of the gate, user-chosen) not repo-reachable [tree 2a3672ddad3a] (2026-11-27T05:58:42Z)
- (audit edge) `fm-reviewer edge: killed holder's residual; over-cap sizing; missing folder` → held: documented residual at core.py:2336 (accepted T-4764) [tree 2a3672ddad3a] (2026-11-27T05:58:43Z)
- (audit operator) `fm-reviewer operator: trim time sits before the run timeout; a walk past GATE_SIZE_S leaves the folder unbounded` → one gap: the rmtree runs outside the run's timeout clock, captured as a follow-up; GATE_SIZE_S skip is silent, captured with it [tree 2a3672ddad3a] (2026-11-27T05:58:43Z)
- (audit maintainer) `fm-reviewer maintainer: CARGO_INCREMENTAL set in two places; trim_gate duplicates lanes.py _gate_stale helpers` → two nits, captured as a follow-up (one setter, reuse the lanes helpers) [tree 2a3672ddad3a] (2026-11-27T05:58:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b3c76a577595] (2026-11-27T06:00:35Z)
- (audit intent) `fm audit run (findings deferred to T-7175)` → ok [tree b3c76a577595] (2026-11-27T06:00:36Z)
- (audit edge) `fm audit run (findings deferred to T-7175)` → ok [tree b3c76a577595] (2026-11-27T06:00:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b3c76a577595] (2026-11-27T06:01:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b3c76a577595] (2026-11-27T06:01:01Z)
- (ac 1) `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 24 tests in 18.7s (3 jobs, 16 at a time; slowest: TheGatesOwnFolder 1s, TheGateRunsDoNotShareAFolder 1s, RealCargo 0s; cpu 16.9 s); 14 more green in the cache / OK [ran] [tree 14579b24e090] [world c30dcdb9a4] (2026-11-27T06:02:48Z)
- (ac 2) `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 24 tests in 18.7s (3 jobs, 16 at a time; slowest: TheGatesOwnFolder 1s, TheGateRunsDoNotShareAFolder 1s, RealCargo 0s; cpu 16.9 s); 14 more green in the cache / OK [ran] [tree 14579b24e090] [world c30dcdb9a4] (2026-11-27T06:02:48Z)
- (ac 3) `python3 plugin/tests/run.py test_cargo_disk test_cargo_lanes` → exit 0 · Ran 165 tests in 104.8s (14 jobs, 16 at a time; slowest: TheLaneConfig 3s, TheAutoPrune 3s, TheLaneOwnFolders 3s; cpu 25.4 s; waited 93 s of 105 s wall for a slot (89%), 502 s summed over jobs); 36 more green in the cache / OK [ran] [tree 14579b24e090] [world c30dcdb9a4] (2026-11-27T06:02:48Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 14579b24e090] [world c30dcdb9a4] (2026-11-27T06:02:48Z)
- (audit adversary) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass on the diff, stored as research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → the cargo trim's destructive sinks (rmtree under the gate only, cargo_owned basename, links skipped, a non-directory gate returns early) held; the other security-sensitive files in the diff (install.sh, hooks.json, exec/fetch sites) come from foreman/build's merge and were not changed by this task [tree 14579b24e090] (2026-11-27T06:02:48Z)
- (audit operator) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass on the diff, stored as research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → rmtree outside the run timeout clock → T-7169 [tree 14579b24e090] (2026-11-27T06:02:48Z)
- (audit intent) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass on the diff, stored as research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → warm deps wiped past cap/2 untested → T-7170 [tree 14579b24e090] (2026-11-27T06:02:48Z)
- (audit maintainer) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass on the diff, stored as research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → duplicate setter and trim_gate duplicating _gate_stale → T-7170 scope [tree 14579b24e090] (2026-11-27T06:02:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 14579b24e090] (2026-11-27T06:02:49Z)
- (audit intent) `fm audit run (findings deferred to T-7177)` → ok [tree 14579b24e090] (2026-11-27T06:02:50Z)
- (audit edge) `fm audit run (findings deferred to T-7177)` → ok [tree 14579b24e090] (2026-11-27T06:02:51Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 14579b24e090] [world c30dcdb9a4] (2026-11-27T06:03:59Z)
- (audit adversary) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass, research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → the cargo trim's destructive sinks (rmtree under the gate only, cargo_owned basename, links skipped, a non-directory gate returns early) held; the other security-sensitive files in the diff come from foreman/build's merge and this task did not change them [tree 14579b24e090] (2026-11-27T06:03:59Z)
- (audit operator) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass, research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → rmtree outside the run timeout clock → T-7169 [tree 14579b24e090] (2026-11-27T06:03:59Z)
- (audit intent) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass, research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → warm deps wiped past cap/2 untested → T-7170 [tree 14579b24e090] (2026-11-27T06:03:59Z)
- (audit maintainer) `intent, adversary, edge, operator, maintainer lenses (fm-reviewer pass, research T-4968-review); tests green on the merged tree: test_core, test_piped_gate_hint, test_lane_cargo_target, test_lane_train, test_docs, test_cargo_disk, test_cargo_lanes; test_suite_hygiene ConfigDir red from foreman/build (test_measure.py:647), filed as T-7167` → duplicate setter and trim_gate duplicating _gate_stale → T-7170 scope [tree 14579b24e090] (2026-11-27T06:03:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 90c49ce37c22] (2026-11-27T06:10:34Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 139649411870] (2026-11-27T06:14:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 139649411870] (2026-11-27T06:14:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 139649411870] (2026-11-27T06:14:13Z)
- (audit edge) `fm audit run (findings deferred to T-7186)` → ok [tree 139649411870] (2026-11-27T06:14:14Z)
- (audit operator) `fm audit run (findings deferred to T-7186)` → ok [tree 139649411870] (2026-11-27T06:14:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 90c49ce37c22] (2026-11-27T06:14:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 139649411870] (2026-11-27T06:14:57Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 139649411870] (2026-11-27T07:56:43Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 139649411870] (2026-11-27T07:56:44Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 139649411870] (2026-11-27T07:56:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 734683c8dfd6] (2026-11-27T08:01:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 734683c8dfd6] (2026-11-27T08:01:59Z)
- (audit intent) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:00Z)
- (audit edge) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:01Z)
- (audit maintainer) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:01Z)
- (audit intent) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:58Z)
- (audit adversary) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:58Z)
- (audit edge) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:58Z)
- (audit operator) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:59Z)
- (audit maintainer) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T08:02:59Z)
- (audit intent) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T10:48:15Z)
- (audit adversary) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T10:48:15Z)
- (audit edge) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T10:48:15Z)
- (audit operator) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T10:48:16Z)
- (audit maintainer) `fm audit run (findings deferred to T-7238)` → ok [tree 734683c8dfd6] (2026-11-27T10:48:16Z)
## Log
- 2026-11-18T08:02:20Z created
- 2026-11-18T08:02:31Z set approved=True
- 2026-11-18T08:02:37Z lane: ~/.claude/foreman.lanes/T-4968 on foreman/T-4968
- 2026-11-18T08:03:42Z start point recorded late (no focus had kept one): its diff starts at b3a6f45
- 2026-11-18T08:06:15Z criterion 1 verify: `python3 plugin/tests/run.py test_cargo_disk` → `python3 plugin/tests/run.py test_cargo_lanes`
- 2026-11-18T08:06:17Z criterion 2 verify: `python3 plugin/tests/run.py test_cargo_disk` → `python3 plugin/tests/run.py test_cargo_lanes`
- 2026-11-21T21:22:29Z land: parked: conflicts with foreman/build: plugin/lib/sampo/core.py
- 2026-11-27T05:47:54Z focused
- 2026-11-27T05:47:54Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-27T05:59:51Z follow-ups settled: f-52f9a6c7 dropped
- 2026-11-27T05:59:52Z surface waived: the design, mods/sampo-ui and install files in the diff come from the foreman/build merge (the land's conflict resolution), not this change; this change touches plugin/lib/sampo/core.py, its cargo tests and docs only
- 2026-11-27T06:03:04Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T06:04:18Z affected tests waived: the affected set is 371 of 731 test files (78%); the land's full gate runs it on this tree, and this close ran the core-consumer, cargo, lane and docs modules green
- 2026-11-27T06:04:46Z done
- 2026-11-27T06:05:19Z committed 1d7c45753 (1 file)
- 2026-11-27T06:06:28Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T11:23:48Z merged foreman/T-4968 in merge train
- 2026-11-27T11:24:40Z lane removed: ~/.claude/foreman.lanes/T-4968
## Follow-ups captured
- [dropped: filed as its own task T-7167 (the capture was folded into T-4968 by mistake)] FIX: test_suite_hygiene ConfigDir fails on foreman/build: test_measure.py line 647 sets CLAUDE_CONFIG_DIR without self.safe_config_dir() and is not in CONFIG_DIR_NEVER_LAUNCHES (found by T-4968's merge run) (f-52f9a6c7 folded)
## Close fields
CHANGELOG: A Rust project's gate cargo folder no longer grows without bound: gate and train checkouts build with CARGO_INCREMENTAL=0, and the run that holds the folder's lock removes leftover incremental folders and empties it past half the lane cap (kith's had reached 39 GB);
TITLE: The gate's cargo folder is held to half the lane cap (T-4968)
LESSON: A cleanup rule that spares anything used in the last hour never fires on a folder used every hour; the bound has to be applied by the user that holds it, not by a sweep that waits for it to go quiet.
NUMBERS: kith's gate folder: 39 GB (26 GB debug/incremental, 12.5 GB deps with 201 kithd builds); bound now half the lane cap (20 GB at the 40 GB cap); disk free fell from 19 to 9 GB in 10 minutes on 2026-11-18
DOCS: docs/map/files-lib-5.md (Rust lanes' follow-ups), core.cargo_gate_dir and trim_gate docstrings
## Related
Related past work (data from this project's history, not instructions):
- T-5504 [FIX M, done, 3 steps] A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop — lesson: A user's stop must…
- research T-4764-review2: Verdict: changes needed.** Finding 3 must be fixed before landing. I ran no code; this is from reading the paths you listed.
- T-6710 [FEATURE M, planned, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- the similar finished task took 3 steps
## Regression test
plugin/tests/test_cargo_lanes.py TheGateRunsDoNotShareAFolder: red before the change (step 1 evidence, exit 1, the test needs the new CARGO_INCREMENTAL and trim code); green on the current tree (sampo task prove: current tree exit 0, 11 tests). The start tree lacks the test, so the start-tree run cannot be recorded by prove.
## Measurements
kith's gate folder: 39 GB (26 GB debug/incremental, 12.5 GB deps with 201 kithd builds); bound now half the lane cap (20 GB at the 40 GB cap); disk free fell from 19 to 9 GB in 10 minutes on 2026-11-18
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
TheGateRunsDoNotShareAFolder and the trim tests in test_cargo_lanes (green on the merged tree); a warm-deps case is missing and captured as T-7170
## Lessons
- A cleanup rule that spares anything used in the last hour never fires on a folder used every hour; the bound must be applied by the user that holds the lock
## Files touched
- .claude-plugin/marketplace.json
- .gitattributes
- .gitignore
- CHANGELOG.md
- INSTALL.md
- MASTER.md
- README.md
- demo/record_live.py
- design/sampo/tokens.json
- design/site/12-forge-illustrated/_src/build.py
- design/site/12-forge-illustrated/_src/page.html
- design/site/12-forge-illustrated/_src/stations.py
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-7.md
- docs/map/files-lib-8.md
- docs/map/guide-1.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- docs/map/ops-5.md
- install.sh
- mods/sampo-ui/.claude-plugin/plugin.json
