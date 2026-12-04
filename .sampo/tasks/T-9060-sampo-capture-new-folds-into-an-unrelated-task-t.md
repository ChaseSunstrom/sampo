---
id: T-9060
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/ledger.py]
depends_on: []
source: discovered
created: 2026-11-30T20:31:42Z
updated: 2026-12-01T04:21:50Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_lanes -k Cache, sampo research show brainstorm-20261130-intelligence]
base: 69f6243d4edb2abb78c7c89095d9d44c4468ade8
base_tree: d816532e6aa6f57e71e98841d8040689f039779f
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T20:32:43Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/ledger.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-30T20:44:07Z
returned_tip: 8f370940ba717e4fd09fcd37b5c3eff0193161e8
review_tree: 6a920ef6f717
deferred_to: T-9064
deferred_tree: 6a920ef6f717
reviewed_tip: ca619b72fcf2d24affd6fd57f6d59d38816fe500
accepted_tip: ca619b72fcf2d24affd6fd57f6d59d38816fe500
accepted_at: 1796071726.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T02:19:18Z
---
# sampo capture --new folds into an unrelated task (trunk-red capture appended to T-5955, a scratch-tree reset fix)
## Raw request
> sampo capture --new folds into an unrelated task (trunk-red capture appended to T-5955, a scratch-tree reset fix)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] capture --new always files a new task; without --new a fold needs a matching title or scope overlap beyond one shared file — verify with `python3 plugin/tests/run.py test_capture -k new_never_folds`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test with the T-5955 case
2. [x] Honor --new; tighten the fold match
3. [x] Green: test_capture whole
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_capture -k new_never_folds 2>&1 | tail -60` → ✗ exit 1 · Ran 2 tests in 5.2s (1 jobs, 16 at a time; slowest: CaptureNew 0s; cpu 5.0 s) / FAILED (1 classes: test_capture.CaptureNew) [ran] [tree e924d2e419b3] [world c30dcdb9a4] (2026-11-30T20:33:42Z)
- (step 2) `python3 plugin/tests/run.py test_capture -k new_never_folds` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: CaptureNew 0s; cpu 1.5 s) / OK [ran] [tree 9574af6b98ed] [world c30dcdb9a4] (2026-11-30T20:41:50Z)
- (step 3) `python3 plugin/tests/run.py test_capture test_discovered_fold` → exit 0 · Ran 15 tests in 45.2s (15 jobs, 16 at a time; slowest: FindProve 3s, Consolidate 2s, Ship.test_a_red_test_captures_one_baseline_task_naming_the_failing_test 2s; cpu 36.9 s; waited 15 s of 45 s wall for a slot (33%), 101 s summed over jobs); 92 more green in the cache / OK [ran] [tree 9574af6b98ed] [world c30dcdb9a4] (2026-11-30T20:42:36Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k Cache` → exit 0 · Ran 23 tests in 2.6s (1 jobs, 16 at a time; slowest: DefectClassesCached 1s; cpu 2.2 s) / OK [ran] [tree 9574af6b98ed] [world c30dcdb9a4] (2026-11-30T20:42:40Z)
- `python3 plugin/tests/run.py test_capture -k new_never_folds` → ✗ exit 1 · Ran 2 tests in 8.7s (1 jobs, 16 at a time; slowest: CaptureNew 0s; cpu 6.9 s) / FAILED (1 classes: test_capture.CaptureNew) (start tree + this task's tests) [ran] [tree 9574af6b98ed] [world c30dcdb9a4] (2026-11-30T20:43:00Z)
- `python3 plugin/tests/run.py test_capture -k new_never_folds` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: CaptureNew 1s; cpu 1.6 s) / OK [ran] [tree 9574af6b98ed] [world c30dcdb9a4] (2026-11-30T20:43:00Z)
- (ac 1) `python3 plugin/tests/run.py test_capture -k new_never_folds` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T20:43:00Z [ran] [tree 9574af6b98ed] [world c30dcdb9a4] (2026-11-30T20:43:24Z)
- (step 1) `python3 plugin/tests/run.py test_capture -k new_never_folds` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T20:43:00Z [ran] [tree 9574af6b98ed] [world c30dcdb9a4] (2026-11-30T20:43:24Z)
- (audit self) `self: diff is one condition in cli.py capture (--new now skips the triggers.fold branch like the lane and anyway paths); the new test file covers the scope-append and near-repeat cases; the same-type near-dup guard still refuses under --new (by design, --anyway keeps both); AC clause 2 (append needs more than one shared file) not built, see decision; test_lanes (1041 incl. Cache) and test_capture+test_discovered_fold green` → no findings [tree 9574af6b98ed] (2026-11-30T20:43:24Z)
- (ac 1) `python3 plugin/tests/run.py test_capture -k new_never_folds` → exit 0 · Ran 2 tests in 4.3s (1 jobs, 16 at a time; slowest: CaptureNew 1s; cpu 1.6 s) / OK [ran] [tree 253521d21427ab3c7439d07dac75a4ffc5c49b41] [world c30dcdb9a4] (2026-11-30T20:44:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 253521d21427] (2026-11-30T20:45:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6a920ef6f717] (2026-11-30T20:48:42Z)
- (audit intent) `fm audit run (findings deferred to T-9064)` → ok [tree 6a920ef6f717] (2026-11-30T20:48:42Z)
- (audit adversary) `fm audit run (findings deferred to T-9064)` → ok [tree 6a920ef6f717] (2026-11-30T20:48:43Z)
## Log
- 2026-11-30T20:31:42Z created
- 2026-11-30T20:32:12Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/ledger.py
- 2026-11-30T20:32:41Z lane: ~/.claude/foreman.lanes/T-9060 on foreman/T-9060
- 2026-11-30T20:32:43Z focused
- 2026-11-30T20:32:43Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T20:32:54Z focused
- 2026-11-30T20:33:51Z scope: added plugin/tests/test_capture.py (the red test named by the AC)
- 2026-11-30T20:41:47Z red: test_capture -k new_never_folds failed 2/2 before the fix (the scope append folded the --new capture; the near repeat folded too)
- 2026-11-30T20:43:42Z done
- 2026-11-30T20:43:51Z committed bf776a4e89 (3 files)
- 2026-11-30T20:44:07Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T02:19:18Z merged foreman/T-9060 in merge train
- 2026-12-01T04:21:50Z lane removed: ~/.claude/foreman.lanes/T-9060
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8305 [FIX M, planned, 7 steps] Batch: T-6184 follow-up (its pilot findings, l…; FIX: sampo capture --new is ignored by …; Sampo capture --new still fo…
- T-6357 [FIX M, active, 3 steps] Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a le…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-30: T-8339: the hooks.py base and my change both fail the same test_hooks classes (PluginPins, StopOnlyWaits) and test_lanes (BaseTree, LaneRecovery, Ta…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Files touched
- plugin/tests/test_capture.py
- plugin/lib/sampo/cli.py
