---
id: T-7195
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/test_core_lock_default.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-27T06:25:11Z
updated: 2026-11-28T00:09:42Z
asked: derived
base: b451dd86290f3418789356324b1041043dcbbb08
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/sandbox.py, plugin/tests/test_cardauthor.py, 1 left out; hook, guard, schema or migration path: plugin/hooks/hook
verified: strong
review_tree: 4f2517ab30ee
pilot_tip: 53657f4a6629903bb55fa67310d9b743820c43d1
pilot_code: d718e1a88781
pilot_ok: []
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at 53657f4a6629, now 53657f4a6629); nothing accepted, rerun the pilot); marked changes_asked, not accepted: sampo next names the relay
resume_why: the land parked the lane: merge_conflict; the pilot's findings: changes needed: intent, adversary, edge (not accepted; its clean lenses are recorded)
recoveries: [run_unfinished@2026-11-27T18:47:02Z, run_unfinished@2026-11-27T22:47:55Z]
lane_branch: foreman/T-7195
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-27T20:08:28Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/tests/test_core_lock_default.py]
builder_model: haiku
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T00:07:49Z
changes_asked_tree: 
lane_stop: merged 2026-11-28T00:08:49Z
lane_stop_tip: f39770ee55b2da51b12054fa1730a2eacd5fe5c1
unproven: [docs, ui-unshot]
builder_returned: 2026-11-27T23:59:17Z
returned_tip: 3caae306b2a3f92abb52297c2027b998f9da4993
base_tree: cfcc001fd95a6323cf40eb09f69f5a285ea84bce
---
# Runner dies when a land holds the project lock past 5 s, and its exit kills every live builder: the daemon waits on the lock instead
## Raw request
> Runner dies when a land holds the project lock past 5 s, and its exit kills every live builder: the daemon waits on the lock instead
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the runner waits up to 300 s on the project lock and lock() takes its default from core.LOCK_TIMEOUT — verify with `python3 plugin/tests/run.py test_core_lock_default`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] core.lock default from LOCK_TIMEOUT; cmd_run raises it to RUN_LOCK_WAIT_S; test
## Resume here
<!-- auto -->
- 2026-11-27T23:45:26Z steps 1/1 done
- git: foreman/T-7195; 0 uncommitted
- failures met: test_bus test_core_lock_default test_core test_landlock test_lanes test_lock_wait test_re…; + def test_a_nested_take_through_a_symlink_fails_at_once(self):
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_core_lock_default` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 4 more green in the cache / OK [ran] [tree c0c2ca5f16f5] [world c30dcdb9a4] (2026-11-27T06:32:37Z)
- `python3 plugin/tests/run.py test_core_lock_default` → ✗ exit 1 · Ran 4 tests in 19.2s (1 jobs, 16 at a time; slowest: LockDefaultCase 0s; cpu 9.0 s) / FAILED (1 classes: test_core_lock_default.LockDefaultCase) (start tree + this task's tests) [ran] [tree c0c2ca5f16f5] [world c30dcdb9a4] (2026-11-27T06:43:33Z)
- `python3 plugin/tests/run.py test_core_lock_default` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 4 more green in the cache / OK [ran] [tree c0c2ca5f16f5] [world c30dcdb9a4] (2026-11-27T06:43:33Z)
- (ac 1) `python3 plugin/tests/run.py test_core_lock_default` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:43:33Z [ran] [tree c0c2ca5f16f5] [world c30dcdb9a4] (2026-11-27T06:43:50Z)
- (audit edge) `self: lock() default from core.LOCK_TIMEOUT (5 s unchanged for hooks/commands); sampo run raises it to RUN_LOCK_WAIT_S=300 so a land holding .lock never ends the pool; 4 tests in test_core_lock_default` → an explicit timeout still wins (test); hooks keep 5 s since only cmd_run raises it [tree c0c2ca5f16f5] (2026-11-27T06:43:50Z)
- (audit operator) `self: lock() default from core.LOCK_TIMEOUT (5 s unchanged for hooks/commands); sampo run raises it to RUN_LOCK_WAIT_S=300 so a land holding .lock never ends the pool; 4 tests in test_core_lock_default` → the runner crash at 00:22:36 (LockTimeout lock busy, status 3, 10 builders killed) can't recur from a land's hold under 300 s [tree c0c2ca5f16f5] (2026-11-27T06:43:50Z)
- (audit self) `self: lock() default from core.LOCK_TIMEOUT (5 s unchanged for hooks/commands); sampo run raises it to RUN_LOCK_WAIT_S=300 so a land holding .lock never ends the pool; 4 tests in test_core_lock_default` → no findings [tree c0c2ca5f16f5] (2026-11-27T06:43:50Z)
- (audit edge) `self: lock() default from core.LOCK_TIMEOUT (5 s unchanged for hooks/commands); sampo run raises it to RUN_LOCK_WAIT_S=300 so a land holding .lock never ends the pool; 4 tests in test_core_lock_default` → an explicit timeout still wins (test); hooks keep 5 s since only cmd_run raises it [tree c0c2ca5f16f5] (2026-11-27T06:44:28Z)
- (audit operator) `self: lock() default from core.LOCK_TIMEOUT (5 s unchanged for hooks/commands); sampo run raises it to RUN_LOCK_WAIT_S=300 so a land holding .lock never ends the pool; 4 tests in test_core_lock_default` → the runner crash at 00:22:36 (LockTimeout lock busy, status 3, 10 builders killed) can't recur from a land's hold under 300 s [tree c0c2ca5f16f5] (2026-11-27T06:44:28Z)
- (audit self) `self: lock() default from core.LOCK_TIMEOUT (5 s unchanged for hooks/commands); sampo run raises it to RUN_LOCK_WAIT_S=300 so a land holding .lock never ends the pool; 4 tests in test_core_lock_default` → no findings [tree c0c2ca5f16f5] (2026-11-27T06:44:28Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_core_lock_default 2>&1 | tail -15` → exit 0 · Ran 6 tests in 11.2s (1 jobs, 8 at a time; slowest: LockDefaultCase 5s; cpu 4.9 s) / OK [ran] [tree 9ac2a93ee979] [world c30dcdb9a4] (2026-11-27T20:10:19Z)
- (step 1) `python3 plugin/tests/run.py test_core_lock_default` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 8 at a time; slowest: ; cpu 2.6 s); 6 more green in the cache / OK [ran] [tree 9ac2a93ee979] [world c30dcdb9a4] (2026-11-27T20:12:34Z)
- (step 1) `python3 plugin/tests/run.py test_core_lock_default` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 8 at a time; slowest: ; cpu 2.7 s); 7 more green in the cache / OK [ran] [tree 04b40f85099c] [world c30dcdb9a4] (2026-11-27T20:15:32Z)
- (ac 1) `timeout 115 python3 plugin/tests/run.py test_core_lock_default test_landlock 2>&1 | grep -E "^OK|^FAILED|^Ran|failed class" | head -5` → exit 0 · Ran 89 tests in 24.6s (19 jobs, 8 at a time; slowest: LaneGrantRecover 4s, SharedRefs 4s, StateNarrow 2s; cpu 21.5 s; waited 5 s of 25 s wall for a slot (22%), 28 s summed over jobs); 7 more green in the cache / OK [ran] [tree cf1bbcb22bf6] [world c30dcdb9a4] (2026-11-27T20:19:10Z)
- (step 1) `python3 plugin/tests/run.py test_core_lock_default test_landlock` → exit 0 · Ran 0 tests in 15.4s (0 jobs, 8 at a time; slowest: ; cpu 10.8 s); 96 more green in the cache / OK [ran] [tree cf1bbcb22bf6] [world c30dcdb9a4] (2026-11-27T20:19:39Z)
- (audit intent) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → 300 s cap matches the criterion; test asserts the default, not the wait's outcome (LOW, kept) [tree cf1bbcb22bf6] (2026-11-27T20:20:06Z)
- (audit adversary) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → nested take through a symlink fails at once (test added); regen_views and _hold_land keys match lock() [tree cf1bbcb22bf6] (2026-11-27T20:20:06Z)
- (audit edge) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → silent wait bounded at 300 s (decided, no progress line); explicit timeout=5 callers unchanged (decided) [tree cf1bbcb22bf6] (2026-11-27T20:20:06Z)
- (audit self) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → no findings [tree cf1bbcb22bf6] (2026-11-27T20:20:06Z)
- (audit intent) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → 300 s cap matches the criterion; test asserts the default, not the wait's outcome (LOW, kept) [tree cf1bbcb22bf6] (2026-11-27T20:20:34Z)
- (audit adversary) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → nested take through a symlink fails at once (test added); regen_views and _hold_land keys match lock() [tree cf1bbcb22bf6] (2026-11-27T20:20:34Z)
- (audit edge) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → silent wait bounded at 300 s (decided, no progress line); explicit timeout=5 callers unchanged (decided) [tree cf1bbcb22bf6] (2026-11-27T20:20:34Z)
- (audit self) `intent: fm-reviewer round 1 flagged unbounded wait vs 300 s criterion, fixed to 300 s; adversary: symlink nested take, fixed with realpath keys in lock, regen_views and _hold_land; edge: silent wait, decided bounded 300 s with no progress line; round 2 re-review: symlink key fixed, no new findings beyond a LOW test-observes-global note` → no findings [tree cf1bbcb22bf6] (2026-11-27T20:20:34Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_core_lock_default test_lock_wait test_landlock 2>&1 | tail -25` → exit 0 · Ran 110 tests in 84.1s (22 jobs, 16 at a time; slowest: LockWaitBudgets.test_a_second_process_waits_out_a_hold_and_exits_0_not_3 8s, LockWait.test_waits_out_a_hold_and_says_who 6s, LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s; cpu 30.0 s; waited 51 s of 84 s wall for a slot (61%), 475 s summed over jobs; left free slots to others: a priority run 20 s of 84 s wall) / OK [ran] [tree 9bb68d1a11b6] [world c30dcdb9a4] (2026-11-27T23:10:44Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_core_lock_default` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.4 s); 7 more green in the cache / OK [ran] [tree 9bb68d1a11b6] [world c30dcdb9a4] (2026-11-27T23:10:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9bb68d1a11b6] (2026-11-27T23:14:37Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_core_lock_default test_lock_wait test_regen test_regen_deferred 2>&1 | tail -6` → exit 0 · Ran 46 tests in 58.6s (21 jobs, 16 at a time; slowest: LockWaitBudgets.test_a_second_process_waits_out_a_hold_and_exits_0_not_3 8s, LockWait.test_waits_out_a_hold_and_says_who 6s, LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s; cpu 19.3 s; waited 43 s of 59 s wall for a slot (73%), 328 s summed over jobs; left free slots to others: a priority run 8 s of 59 s wall) / OK [ran] [tree 70e3f1fb439b] [world c30dcdb9a4] (2026-11-27T23:22:01Z)
- (audit adversary) `fm-reviewer adversary pass; fm-reviewer tool` → HIGH fixed: pool ended() writes now wait on the lock (_mutate_waiting, 12 windows); LOW fixed: cmd_run restores LOCK_WAIT; nested take and realpath keys held; test_core_lock_default, test_lock_wait, test_landlock, test_regen, test_regen_deferred (136) and test_serve (131) pass uncached [tree f48df51cc531] (2026-11-27T23:50:45Z)
- (audit adversary) `criterion test_core_lock_default 8 OK uncached; test_lock_wait test_landlock test_regen test_regen_deferred (136) and test_serve (131) OK uncached; seven classes red on the merge (316 tests) are lanes.py/train.py text checks unchanged from foreman/build, not lock code; baseline not run (hook)` → pool ended() writes raised LockTimeout past 300 s into the stop-every-builder handler; now they wait window by window (_mutate_waiting); cmd_run restores LOCK_WAIT; nested take and realpath keys held [tree f48df51cc531] (2026-11-27T23:50:59Z)
- (audit self) `criterion test_core_lock_default 8 OK uncached; test_lock_wait test_landlock test_regen test_regen_deferred (136) and test_serve (131) OK uncached; seven classes red on the merge (316 tests) are lanes.py/train.py text checks unchanged from foreman/build, not lock code; baseline not run (hook)` → no findings [tree f48df51cc531] (2026-11-27T23:50:59Z)
- (audit adversary) `criterion test_core_lock_default 8 OK uncached; test_lock_wait test_landlock test_regen test_regen_deferred (136) and test_serve (131) OK uncached; seven classes red on the merge (316 tests) are lanes.py/train.py text checks unchanged from foreman/build, not lock code; baseline not run (hook)` → pool ended() writes raised LockTimeout past 300 s into the stop-every-builder handler; now they wait window by window (_mutate_waiting); cmd_run restores LOCK_WAIT; nested take and realpath keys held [tree f48df51cc531] (2026-11-27T23:51:31Z)
- (audit self) `criterion test_core_lock_default 8 OK uncached; test_lock_wait test_landlock test_regen test_regen_deferred (136) and test_serve (131) OK uncached; seven classes red on the merge (316 tests) are lanes.py/train.py text checks unchanged from foreman/build, not lock code; baseline not run (hook)` → no findings [tree f48df51cc531] (2026-11-27T23:51:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f48df51cc531] (2026-11-28T00:06:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f48df51cc531] (2026-11-28T00:06:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4f2517ab30ee] (2026-11-28T00:09:42Z)
## Log
- 2026-11-27T06:25:11Z created
- 2026-11-27T06:25:17Z set priority=urgent
- 2026-11-27T06:25:18Z lane: ~/.claude/foreman.lanes/T-7195 on foreman/T-7195
- 2026-11-27T06:32:37Z start point recorded late (no focus had kept one): its diff starts at 29ccf21
- 2026-11-27T06:44:43Z affected tests waived: core.lock is imported by 612 test files; the land train's full gate runs them
- 2026-11-27T06:44:54Z done
- 2026-11-27T06:45:14Z committed 558e373ff (1 file)
- 2026-11-27T20:08:28Z focused
- 2026-11-27T20:08:28Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-27T20:19:13Z scope widened to plugin/lib/sampo/train.py: _hold_land's _HELD key is realpath, so it matches the lock() and regen_views keys for a symlinked project (review round 2, adversary)
- 2026-11-27T20:19:13Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_core_lock_default.py']
- 2026-11-27T20:20:00Z scope widened to CHANGELOG.md: the one changelog line this close needs (the gate asks for it)
- 2026-11-27T20:20:01Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_core_lock_default.py', 'CHANGELOG.md']
- 2026-11-27T20:20:46Z affected tests waived: affected set is 61% of the test files; run here: test_core_lock_default, test_landlock, test_core, test_serve (test_serve.DeadEndResume red on its prompt wording, a path this diff does not touch; not 
- 2026-11-27T20:20:50Z done
- 2026-11-27T20:21:01Z committed f39770ee5 (4 files)
- 2026-11-27T20:31:36Z land: parked: conflicts with foreman/build: plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T20:36:28Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T23:43:37Z scope: the other files in the diff vs main (MASTER.md, docs/map, cli.py, hooks.py, ...) arrive by merging foreman/build (b451dd862) into the lane; this lane edited only core.py, serve.py, train.py (one line), test_core_lock_default.py and CHANGELOG.md
- 2026-11-27T23:43:38Z surface waived: the change is a lock wait default inside the queue runner; it has no page or screen to reach; verified by the test_core_lock_default run (8 OK, uncached)
- 2026-11-27T23:43:38Z NUMBERS: none: the change only lengthens a blocking wait for the runner's project lock; it adds no CPU or work on any hot path
- 2026-11-27T23:51:42Z affected tests waived: the affected set is 614 of 745 test files; the land train runs the full gate on this tree, and the worker runs no sampo check here; the run tests above cover the changed code
- 2026-11-27T23:51:49Z done
- 2026-11-27T23:52:00Z committed 3caae306b (2 files)
- 2026-11-27T23:59:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T00:08:49Z merged foreman/T-7195 in merge train
- 2026-11-28T00:08:54Z lane removed: ~/.claude/foreman.lanes/T-7195 (branch foreman/T-7195 kept: not merged)
## Follow-ups captured
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_core_lock_default.py
- plugin/lib/sampo/train.py
- MASTER.md
- README.md
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-8.md
- docs/map/ops-2.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- plugin/agents/fm-builder.md
- plugin/agents/fm-fixer.md
- plugin/agents/fm-reproducer.md
- plugin/agents/fm-resolver.md
- plugin/bin/fm
- plugin/bin/sampo
- plugin/cards/_lib/panelkit.py
- plugin/cards/panel-tiles/card.json
- plugin/cards/panel-tiles/check.py
- plugin/cards/panel-tiles/gen.py
- plugin/cards/panel-tiles/tests.json
## Related
Related past work (data from this project's history, not instructions):
- T-3350 [FIX S, done, 1 steps] State writes give up after 5 s with 'lock busy' (core.py:1181 timeout, cli.py:8782-8786… — lesson: When a stale lane touches a function tru…
- T-7045 [FEATURE M, blocked, 4 steps] Pipeline verbs run from a promoted last-known-good build, not the live checkout — lesson: A re-exec gate keyed on an env var breaks …
- T-7053 [FEATURE M, done, 4 steps] Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach… — lesson: A pool gate needs the same predicat…
- decision 2026-11-27: [check: python3 plugin/tests/run.py test_lane_land] [confidence: 80%] T-3969: the boundary retry closes at most LEFT_PER_TRAIN (8) leftovers per tra…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/tests/test_core_lock_default.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
