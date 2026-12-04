---
id: T-6358
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py]
depends_on: [T-6158]
source: discovered
created: 2026-11-25T09:34:14Z
updated: 2026-11-26T08:45:02Z
asked: derived
builder_model: haiku
lane_branch: foreman/T-6358
base: 32c967bb6d6af7b02766b0ef59c108505f43515e
base_tree: 6a5e68c93e495b1085669b98411f94c8a3927e62
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T20:26:12Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py]
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-25T20:47:56Z
review_tree: 05938271e359
pilot_tip: 8408b0c0d0c9dd40913fc0f7774d14603575b5db
pilot_code: f75f65affe82
pilot_ok: [intent:8408b0c0d0c9dd40913fc0f7774d14603575b5db, operator:8408b0c0d0c9dd40913fc0f7774d14603575b5db]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T22:31:56Z
changes_asked_tree: 05938271e359
pilot_outcome: exception
---
# T-6158 review follow-ups: MultiEdit regions against the post-edit text, future lane-start memo entries, default trailers that hide an unstated lesson, and a test for _locks_left_by_kill
## Raw request
> T-6158 review follow-ups: MultiEdit regions against the post-edit text, future lane-start memo entries, default trailers that hide an unstated lesson, and a test for _locks_left_by_kill
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a MultiEdit whose second old_string exists only after its first edit is checked against the edited text and refused on a held symbol; a future-dated lane-start memo entry expires; an M or L lane whose builder stated no LESSON gets no silent 'none' default; _locks_left_by_kill's remove and keep paths are tested — verify with `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: BuilderChoresFollowUp red on trunk
2. [x] fix: bus.conflict/auto_take apply MultiEdit edits in order (bus.py ~785); hooks memo treats a future 'at' as expired (~1713, prune ~1718); add_trailers writes defaults only for S lanes, an M/L lane missing LESSON or WHY-NOT-CAUGHT is named at precheck (lanes.py ~5607); tests for _locks_left_by_kill (hooks.py ~1808); LOWs: reftable in _lane_head, future timestamp in fresh(), memo race across two PreToolUse processes, wall-clock test near test_lanes ~8172
## Resume here
<!-- auto -->
- 2026-11-25T20:30:48Z step 2/2: fix: bus.conflict/auto_take apply MultiEdit edits in order (bus.py ~785); hooks memo treats a future 'at' as expired (~1713, prune ~1718); add_trailers writes defaults only for S lanes, an M/L lane missing LESSON or WHY-NOT-CAUGHT is named at precheck (lanes.py ~5607); tests for _locks_left_by_kill (hooks.py ~1808); LOWs: reftable in _lane_head, future timestamp in fresh(), memo race across two PreToolUse processes, wall-clock test near test_lanes ~8172
- git: foreman/T-6358; 3 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/lib/sampo/bus.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp 2>&1 | tail -60` → ✗ exit 1 · Ran 8 tests in 8.7s (1 jobs, 16 at a time; slowest: BuilderChoresFollowUp 2s; cpu 5.9 s) / FAILED (1 classes: test_lanes.BuilderChoresFollowUp) [ran] [tree 1e50d8c0b178] [world c30dcdb9a4] (2026-11-25T20:28:29Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp 2>&1 | tail -30` → ✗ exit 1 · Ran 8 tests in 4.3s (1 jobs, 16 at a time; slowest: BuilderChoresFollowUp 2s; cpu 2.3 s) / FAILED (1 classes: test_lanes.BuilderChoresFollowUp) [ran] [tree 5e75b24cb62b] [world c30dcdb9a4] (2026-11-25T20:29:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp 2>&1 | tail -4` → exit 0 · Ran 8 tests in 3.1s (1 jobs, 16 at a time; slowest: BuilderChoresFollowUp 2s; cpu 2.4 s) / OK [ran] [tree 5cad51ff6266] [world c30dcdb9a4] (2026-11-25T20:42:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp 2>&1 | tail -4` → exit 0 · Ran 8 tests in 3.1s (1 jobs, 16 at a time; slowest: BuilderChoresFollowUp 2s; cpu 2.4 s) / OK [ran] [tree 5cad51ff6266] [world c30dcdb9a4] (2026-11-25T20:42:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp` → exit 0 · Ran 8 tests in 3.1s (1 jobs, 16 at a time; slowest: BuilderChoresFollowUp 2s; cpu 2.3 s) / OK [ran] [tree e4b697d07d69] [world c30dcdb9a4] (2026-11-25T20:43:38Z)
- `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp` → ✗ exit 1 · Ran 8 tests in 9.4s (1 jobs, 16 at a time; slowest: BuilderChoresFollowUp 2s; cpu 6.9 s) / FAILED (1 classes: test_lanes.BuilderChoresFollowUp) (start tree + this task's tests) [ran] [tree e4b697d07d69] [world c30dcdb9a4] (2026-11-25T20:46:38Z)
- `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp` → exit 0 · Ran 8 tests in 2.8s (1 jobs, 16 at a time; slowest: BuilderChoresFollowUp 2s; cpu 2.3 s) / OK [ran] [tree e4b697d07d69] [world c30dcdb9a4] (2026-11-25T20:46:38Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T20:46:38Z [ran] [tree e4b697d07d69] [world c30dcdb9a4] (2026-11-25T20:46:55Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T20:46:38Z [ran] [tree e4b697d07d69] [world c30dcdb9a4] (2026-11-25T20:46:55Z)
- (audit self) `self: MultiEdit edits applied in order for conflict and auto_take; future memo entries expire; M/L add_trailers no silent none; owed_lines named at precheck; _locks_left_by_kill remove and keep tests. test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on HEAD lanes.py too (pre-existing, not this change)` → no findings [tree e4b697d07d69] (2026-11-25T20:46:55Z)
- `python3 plugin/tests/run.py test_lanes -k BuilderChoresFollowUp` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T20:46:55Z [ran] [tree e4b697d07d69] [world c30dcdb9a4] (2026-11-25T20:47:19Z)
- (audit self) `self: MultiEdit edits applied in order for conflict and auto_take; future memo entries expire; M/L add_trailers no silent none; owed_lines named at precheck; _locks_left_by_kill remove and keep tests. test_lanes RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on HEAD lanes.py too (pre-existing, not this change)` → no findings [tree e4b697d07d69] (2026-11-25T20:47:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c120c92ca4be] (2026-11-25T20:52:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c120c92ca4be] (2026-11-25T20:52:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c120c92ca4be] (2026-11-25T22:29:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 05938271e359] (2026-11-25T22:36:29Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 05938271e359] (2026-11-25T22:36:30Z)
## Log
- 2026-11-25T09:34:14Z created
- 2026-11-25T20:26:03Z lane: ~/.claude/foreman.lanes/T-6358 on foreman/T-6358
- 2026-11-25T20:26:12Z focused
- 2026-11-25T20:26:12Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T20:26:15Z focused
- 2026-11-25T20:46:50Z follow-ups settled: f-5bcdbe3a x
- 2026-11-25T20:47:28Z affected tests waived: worker lane: the 269-file affected set is too large for a close; ran test_lanes (all but one RedFirst test, which also fails on HEAD lanes.py), test_bus and test_hooks green; the train's full sampo ch
- 2026-11-25T20:47:31Z done
- 2026-11-25T20:47:41Z committed 492195ac1 (5 files)
- 2026-11-25T20:47:56Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T08:45:02Z lane removed: ~/.claude/foreman.lanes/T-6358 (branch foreman/T-6358 kept: not merged)
## Follow-ups captured
- [x] FIX: FIX: T-6158 review LOWs left out of T-6358: _lane_head returns "" under the reftable backend so the start memo's key drops the HEAD; two PreToolUse processes read-modify-write lane-start-memo.json with no lock (one attempt is dropped, a se… (f-5bcdbe3a folded) — whole text: audits/T-6358.finding-5bcdbe3a.md
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6355 [FIX S, planned, 2 steps] T-5960 review follow-ups: headless_run's LockTimeout paths, a refused headless launch keeps its lane, and the opt-in Stop kick
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_bus.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_hooks…
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
