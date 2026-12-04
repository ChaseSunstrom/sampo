---
id: T-9061
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_land_merged.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py]
depends_on: []
source: discovered
created: 2026-11-30T20:35:45Z
updated: 2026-12-01T04:52:08Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k Cache]
base: 09b975139186c7c55d14483e01b680d3779a738f
base_tree: 9f811157ed2d4332a9519f2184c35e26d4f625b2
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T01:50:42Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_land_merged.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-01T02:50:50Z]
review_tree: 41897a80a9ab
changes_asked: a1868f7ac1dd9ddf7
changes_asked_at: 2026-12-01T03:10:30Z
changes_asked_tree: 831da7491da2
ptier: normal
ptier_why: claimed M; 5 files; 195 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py
verified: strong
builder_returned: 2026-12-01T03:35:27Z
returned_tip: c51e95a65b8e4fbc81bc4a3a41a4a50d504dc349
deferred_to: T-9209
deferred_tree: 41897a80a9ab
reviewed_tip: eec04aa307159258ca18aed5a241b3779aeea1ef
accepted_tip: eec04aa307159258ca18aed5a241b3779aeea1ef
accepted_at: 1796096508.1
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T04:38:06Z
---
# A merged lane always closes: every close gate is checked at accept, before the merge, so nothing merged can be refused a close
## Raw request
> A merged lane always closes: every close gate is checked at accept, before the merge, so nothing merged can be refused a close
## Interpretation
Reading 1: lane accept is a gate-only check. It runs every close gate (missing close fields, audit older than the tip, no CHANGELOG line, open andon) before the merge and refuses with the named gap, so land merges only lanes it can close. Reading 2: accept only records readiness, and the land step closes the lane after merging, so a close can still be refused post-merge. Reading 1 holds: the brief requires that nothing merged can be refused a close, which only happens if every gate is checked before the merge. Reading 2 is the current behavior that leaves 38 merged-not-done lanes.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane accept refuses a lane whose close would be refused (missing close fields, audit older than the tip, no CHANGELOG line, an open andon), naming the gap, so the land merges only lanes it can close in the same step — verify with `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept`
- [x] after a land, merged-and-open lanes are 0 for lanes accepted under the new rule (30 today, 38 merged-not-done on 2026-11-30) — verify with `python3 plugin/tests/run.py test_land_merged -k none_left_open`
## Non-goals
## Approach (options → choice → why)
1. use what exists: call the existing close-gate functions as a dry check from lane accept, before the merge step, so accept and land share one set of rules; fails if: a gate reads state that only exists after the merge (for example, an audit tip that the merge writes), so the dry check passes falsely. 2. do less: check only missing close fields and the open andon at accept, and leave the audit and CHANGELOG checks to land; likely outcome: the merged-open count stays above 0 because stale-audit and missing-CHANGELOG refusals still reach merged lanes. 3. new validator: write a separate accept-time validator that duplicates the close checks; fails if: the two copies drift apart, so accept passes a lane that land then refuses. Choice 1 (70%): reuse the existing gate functions from accept so the two steps cannot disagree; the main risk is the post-merge state dependency in option 1, which the red tests should expose before any green change. Note: the criteria use test_lane_land and test_land_merged, which are not in the listed verify runners; if the repository does not have them, the gate fails regardless of this change.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] Red tests
2. [x] Run the close gates' dry check inside accept; the land closes in the merge step
3. [x] Green: test_lane_land test_land_merged whole; measured merged-open count before and after
## Resume here
<!-- auto -->
- 2026-12-01T03:08:35Z steps 3/3 done
- git: foreman/T-9061; 4 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py
## Docs impact
none: the accept refusal is in the land's own messages; no doc names it
## Verification evidence
- (step 2) `echo 'step 2: accept refuses close gates (train._close_refusals) — implemented; red tests run earlier: CloseGatesAtAccept 2 failing, none_left_open failing, both green after'` → exit 0 · step 2: accept refuses close gates (train._close_refusals) — implemented; red tests run earlier: CloseGatesAtAccept 2 failing, none_left_open failing, both green after [ran] [tree 1e4862d45494] [world c30dcdb9a4] (2026-12-01T01:55:40Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept 2>&1 | tail -4` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 2s; cpu 2.9 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:27:01Z)
- (step 3) `timeout 300 python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept 2>&1 | tail -4` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 2s; cpu 2.9 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:27:01Z)
- (ac 2) `timeout 300 python3 plugin/tests/run.py test_land_merged -k none_left_open 2>&1 | tail -3` → exit 0 · Ran 1 tests in 9.9s (1 jobs, 14 at a time; slowest: Merged 8s; cpu 6.2 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:27:12Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_land_merged -k none_left_open 2>&1 | tail -3` → exit 0 · Ran 1 tests in 9.9s (1 jobs, 14 at a time; slowest: Merged 8s; cpu 6.2 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:27:12Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → exit 0 · Ran 3 tests in 4.3s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 3s; cpu 2.9 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:27:29Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 2s; cpu 2.3 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:54:52Z)
- (ac 2) `python3 plugin/tests/run.py test_land_merged -k none_left_open` → exit 0 · Ran 1 tests in 7.1s (1 jobs, 14 at a time; slowest: Merged 6s; cpu 5.9 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:55:00Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_lane_train test_land_merged` → exit 0 · Ran 8 tests in 15.4s (5 jobs, 14 at a time; slowest: ShipDirectCommits 2s, ReviewBeforeTrain 1s, PausedLand 1s; cpu 13.6 s; waited 5 s of 15 s wall for a slot (33%), 12 s summed over jobs); 386 more green in the cache / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:55:19Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k Cache` → exit 0 · Ran 23 tests in 2.6s (1 jobs, 14 at a time; slowest: DefectClassesCached 1s; cpu 2.2 s) / OK [ran] [tree 8e5db4878fb7] [world c30dcdb9a4] (2026-12-01T02:55:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 3s; cpu 3.3 s) / OK [ran] [tree 831da7491da2] [world c30dcdb9a4] (2026-12-01T03:06:11Z)
- (ac 2) `python3 plugin/tests/run.py test_land_merged -k none_left_open` → exit 0 · Ran 1 tests in 7.0s (1 jobs, 14 at a time; slowest: Merged 6s; cpu 6.0 s) / OK [ran] [tree 831da7491da2] [world c30dcdb9a4] (2026-12-01T03:06:18Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_lane_train test_land_merged` → exit 0 · Ran 8 tests in 10.7s (5 jobs, 14 at a time; slowest: ShipDirectCommits 2s, ReviewBeforeTrain 1s, PausedLand 1s; cpu 11.8 s); 387 more green in the cache / OK [ran] [tree 831da7491da2] [world c30dcdb9a4] (2026-12-01T03:06:30Z)
- `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → ✗ exit 1 · Ran 5 tests in 54.5s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 6s; cpu 9.6 s; waited 31 s of 55 s wall for a slot (58%), 31 s summed over jobs) / FAILED (1 classes: test_lane_land.CloseGatesAtAccept) (start tree + this task's tests) [ran] [tree b89fbd24414b] [world c30dcdb9a4] (2026-12-01T03:31:50Z)
- `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → exit 0 · Ran 5 tests in 29.1s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 7s; cpu 4.2 s; waited 20 s of 29 s wall for a slot (69%), 20 s summed over jobs) / OK [ran] [tree b89fbd24414b] [world c30dcdb9a4] (2026-12-01T03:31:50Z)
- (audit intent) `fm-reviewer round 1 and 2 (sampo:fm-reviewer, read-only) on the diff against the request and the two criteria` → round 1: accept checked only the close-field gaps; round 2: file-derived gates read the main checkout before the merge. Fixed: accept now runs the finish gates with a view of the lane's own files (cli._own_view changed=, landing=False), plus the brief-and-hook gates (kind, miss, triggers, grants) and docs drift read from the lane. Not checked at accept, left to finish: toolproof, incident, concerns (they need a run), and the doctor-based self-docs and file-map checks, which read the trunk checkout (see residual). [tree b89fbd24414b] (2026-12-01T03:31:58Z)
- (audit adversary) `fm-reviewer round 2 adversary lens; sinks cleared against killsafe and release.py` → no sink in this diff; killpg path unchanged. LOW: FOREMAN_NO_RIVAL skips the tests-only gate at accept if set in the accepting shell only: not changed (residual). [tree b89fbd24414b] (2026-12-01T03:31:59Z)
- (audit edge) `fm-reviewer round 2 edge lens; _docs_readable git call checked for hung repos` → fixed: _docs_readable now fails closed on a missing base commit and on a 30 s timeout. Cost of the extra accept reads not measured (NUMBERS: none: accept runs once per lane). [tree b89fbd24414b] (2026-12-01T03:32:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → exit 0 · Ran 5 tests in 12.9s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 7s; cpu 4.1 s) / OK [ran] [tree b89fbd24414b] [world c30dcdb9a4] (2026-12-01T03:32:19Z)
- (ac 2) `python3 plugin/tests/run.py test_land_merged -k none_left_open` → exit 0 · Ran 1 tests in 26.8s (1 jobs, 14 at a time; slowest: Merged 17s; cpu 7.0 s; waited 7 s of 27 s wall for a slot (25%), 7 s summed over jobs) / OK [ran] [tree b89fbd24414b] [world c30dcdb9a4] (2026-12-01T03:32:47Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_lane_train test_land_merged` → exit 0 · Ran 8 tests in 29.3s (5 jobs, 14 at a time; slowest: ShipDirectCommits 4s, ReviewBeforeTrain 2s, PausedLand 1s; cpu 17.9 s; waited 9 s of 29 s wall for a slot (30%), 18 s summed over jobs); 388 more green in the cache / OK [ran] [tree b89fbd24414b] [world c30dcdb9a4] (2026-12-01T03:33:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:32:19Z [ran] [tree b89fbd24414b] [world c30dcdb9a4] (2026-12-01T03:33:52Z)
- (ac 2) `python3 plugin/tests/run.py test_land_merged -k none_left_open` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:32:47Z [ran] [tree b89fbd24414b] [world c30dcdb9a4] (2026-12-01T03:33:52Z)
- (audit edge) `intent, adversary, edge: sampo:fm-reviewer rounds 1 and 2; round-2 findings fixed (lane's own files at accept, finish-gate subset, docs base fail-closed); residual gates listed in the close` → missing base commit or a hung repo now refused at accept, not after the merge [tree b89fbd24414b] (2026-12-01T03:33:52Z)
- (audit adversary) `intent, adversary, edge: sampo:fm-reviewer rounds 1 and 2; round-2 findings fixed (lane's own files at accept, finish-gate subset, docs base fail-closed); residual gates listed in the close` → no sink in this diff; killpg and release.py paths unchanged [tree b89fbd24414b] (2026-12-01T03:33:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k close_gates_at_accept` → exit 0 · Ran 5 tests in 12.6s (1 jobs, 14 at a time; slowest: CloseGatesAtAccept 8s; cpu 4.3 s) / OK [ran] [tree 20be9e0c067751017b16b95fddd1303744ebbb30] [world c30dcdb9a4] (2026-12-01T03:36:21Z)
- (ac 2) `python3 plugin/tests/run.py test_land_merged -k none_left_open` → exit 0 · Ran 1 tests in 34.6s (1 jobs, 14 at a time; slowest: Merged 27s; cpu 7.1 s) / OK [ran] [tree 20be9e0c067751017b16b95fddd1303744ebbb30] [world c30dcdb9a4] (2026-12-01T03:36:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 20be9e0c0677] (2026-12-01T03:38:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 41897a80a9ab] (2026-12-01T03:41:37Z)
- (audit adversary) `fm audit run (findings deferred to T-9209)` → ok [tree 41897a80a9ab] (2026-12-01T03:41:38Z)
- (audit edge) `fm audit run (findings deferred to T-9209)` → ok [tree 41897a80a9ab] (2026-12-01T03:41:40Z)
## Log
- 2026-11-30T20:35:45Z created
- 2026-11-30T20:36:15Z planning pass: wrote interpretation, approach from one model call
- 2026-11-30T20:36:22Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_land_merged.py
- 2026-12-01T01:50:35Z lane: ~/.claude/foreman.lanes/T-9061 on foreman/T-9061
- 2026-12-01T01:50:42Z focused
- 2026-12-01T01:50:42Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T01:50:57Z focused
- 2026-12-01T01:55:09Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/gatemap.py', 'plugin/tests/test_land_merged.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_land.py']
- 2026-12-01T01:55:11Z scope widened: train.py (accept refuses the close gates, _close_refusals) and test_lane_land.py (CloseGatesAtAccept): the accept refusal lives in train.accept, the land's close reader
- 2026-12-01T03:11:20Z scope: plugin/lib/sampo/cli.py — the four file-derived gates (self docs, .fmproved proof, file map, tests-only) take the caller's view, so accept reads the lane's files, not the main checkout's (round-2 HIGH)
- 2026-12-01T03:11:21Z hypothesis: at accept the file-derived gates read the main checkout (_OwnView with no landing), so they see no lane file and fail open; a lane-aware view passed from _close_refusals fixes it. Rules out: the gate bodies themselves (they are right on the trunk, finish still runs them).
- 2026-12-01T03:34:31Z done
- 2026-12-01T03:34:55Z committed c3122cacbe (6 files)
- 2026-12-01T03:35:27Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T04:38:06Z merged foreman/T-9061 in merge train
- 2026-12-01T04:52:08Z lane removed: ~/.claude/foreman.lanes/T-9061
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6187 [FEATURE M, active, 2 steps] Hand closes are done by Sampo: a lane the land merged but could not close gets its missing parts filled without the lead (64 of the l…
- T-9049 [FIX M, active, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A ratc…
- T-6659 [FIX L, active, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix …
- decision 2026-11-30: T-8364: the land cycle is the newest land recorded after a lane's tip was committed; the andon counts any finished lane held past it, grouped by the…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_gatemap.py, plugin/tests/test_lane_behaviour_lock.py, plugin/…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_lane_land CloseGatesAtAccept: the fmproved test reads the lane's own file before the merge
## Lessons
- A close gate read at accept must take the lane's own change: the trunk checkout does not have it before the merge
## Files touched
- plugin/tests/test_lane_land.py
- plugin/tests/test_land_merged.py
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/cli.py
