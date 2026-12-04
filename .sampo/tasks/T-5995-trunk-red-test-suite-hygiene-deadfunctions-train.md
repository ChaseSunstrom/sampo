---
id: T-5995
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-22T21:31:02Z
updated: 2026-11-22T22:30:16Z
asked: derived
builder_model: haiku
base: 2efb5e256327a2e36a80dc1a2b737fad867b03c8
base_tree: d323fd74723bd90eeb3aaf94075cb269a15a12b4
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-22T21:31:21Z
plan0_scope: [plugin/lib/sampo/train.py]
builder_returned: 2026-11-22T21:36:48Z
pilot_for: 2026-11-22T21:36:48Z
reviewed_tip: 7d0ab3b372ac539ef917dc6937f9fa9d3317e858
ptier: small
ptier_why: claimed S
accepted_at: 1795383438.2
review_tree: 2114b8c2bdba
pilot_tip: 7d0ab3b372ac539ef917dc6937f9fa9d3317e858
pilot_done_for: 2026-11-22T21:36:48Z
lane_stop: merged 2026-11-22T21:46:50Z
verified: strong
unproven: [docs]
---
# Trunk red: test_suite_hygiene.DeadFunctions: train._map_only left dead by T-5937
## Raw request
> Trunk red: test_suite_hygiene.DeadFunctions: train._map_only left dead by T-5937
## Interpretation
T-5937 (60c296898) replaced the map-only conflict path with a union of pure insertions in any .py file mixed with map files, removing _map_only's last caller; test_suite_hygiene.DeadFunctions is red on trunk. Reading 1 (chosen): confirm T-5937's new path covers map-only conflicts (test_lane_train MapOnly tests still pass), then delete _map_only. Reading 2: restore its caller; only if T-5937 dropped map-only handling by mistake.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_suite_hygiene passes and the map-only conflict tests still pass — verify with `python3 plugin/tests/run.py test_suite_hygiene test_lane_train -k DeadFunctions -k map_only`
## Non-goals
## Approach (options → choice → why)
1) Delete the dead function after confirming coverage. fails if: the map-only tests fail without it. 2) Restore the caller. fails if: it duplicates T-5937's union. 3) Allowlist it as dead. fails if: it hides a dead function. Choice 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] check T-5937's union covers map-only conflicts, delete _map_only, run the criterion
## Resume here
## Docs impact
docs/map/files-lib-6.md names train._unionable, not _map_only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene -k DeadFunctions` → ✗ exit 1 · Ran 1 tests in 6.5s (1 jobs, 16 at a time; slowest: DeadFunctions 6s; cpu 6.2 s) / FAILED (1 classes: test_suite_hygiene.DeadFunctions) [ran] [tree ae44133e94ac] [world c30dcdb9a4] (2026-11-22T21:32:21Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene test_lane_train -k DeadFunctions -k map_only` → exit 0 · Ran 3 tests in 3.8s (3 jobs, 16 at a time; slowest: DeadFunctions 3s, Train.test_map_only_conflict_keeps_both 1s, Train.test_map_only_conflict_with_the_base_keeps_both 1s; cpu 4.8 s) / OK [ran] [tree 2114b8c2bdba] [world c30dcdb9a4] (2026-11-22T21:32:44Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene test_lane_train -k DeadFunctions -k map_only` → exit 0 · Ran 3 tests in 3.8s (3 jobs, 16 at a time; slowest: DeadFunctions 3s, Train.test_map_only_conflict_keeps_both 1s, Train.test_map_only_conflict_with_the_base_keeps_both 1s; cpu 4.9 s) / OK [ran] [tree 2114b8c2bdba] [world c30dcdb9a4] (2026-11-22T21:32:50Z)
- (audit intent) `lead read the diff (7d0ab3b37): only _map_only deleted, two map bullets renamed; T-5937's _unionable covers map-only clashes; builder ran test_suite_hygiene, test_train 310, left_out, docs, EnvClassified` → met: DeadFunctions green, MapOnly tests green [tree 2114b8c2bdba] (2026-11-22T21:37:12Z)
- (audit edge) `lead checked _MAP_FILE still has other users after the deletion` → ok: pure deletion of an uncalled helper, no path changed [tree 2114b8c2bdba] (2026-11-22T21:37:13Z)
- `python3 plugin/tests/run.py test_suite_hygiene -k DeadFunctions` → ✗ exit 1 · Ran 1 tests in 13.1s (1 jobs, 16 at a time; slowest: DeadFunctions 4s; cpu 8.5 s) / FAILED (1 classes: test_suite_hygiene.DeadFunctions) (start tree + this task's tests) [ran] [tree 2114b8c2bdba] [world c30dcdb9a4] (2026-11-22T21:37:41Z)
- `python3 plugin/tests/run.py test_suite_hygiene -k DeadFunctions` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: DeadFunctions 3s; cpu 3.8 s) / OK [ran] [tree 2114b8c2bdba] [world c30dcdb9a4] (2026-11-22T21:37:41Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene test_lane_train -k DeadFunctions -k map_only` → exit 0 · Ran 3 tests in 13.9s (3 jobs, 16 at a time; slowest: DeadFunctions 9s, Train.test_map_only_conflict_keeps_both 2s, Train.test_map_only_conflict_with_the_base_keeps_both 2s; cpu 9.5 s; left free slots to others: fair share 1 s of 14 s wall) / OK [ran] [tree 0a0883804e0b] [world c30dcdb9a4] (2026-11-22T21:50:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0ab3b37)` → as recorded before the merge, after lane tip 7d0ab3b37 [tree 0a0883804e0b] (2026-11-22T21:50:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0ab3b37)` → as recorded before the merge, after lane tip 7d0ab3b37 [tree 0a0883804e0b] (2026-11-22T21:50:36Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0ab3b37)` → as recorded before the merge, after lane tip 7d0ab3b37 [tree 0a0883804e0b] (2026-11-22T21:50:36Z)
## Log
- 2026-11-22T21:31:02Z created
- 2026-11-22T21:31:07Z set scope=['plugin/lib/sampo/train.py']
- 2026-11-22T21:31:07Z set priority=urgent
- 2026-11-22T21:31:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5995.builder.md
- 2026-11-22T21:31:21Z focused
- 2026-11-22T21:31:21Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-22T21:36:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T21:38:43Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:46:50Z merged worktree-agent-a6cb76bf275386fc4 in merge train
- 2026-11-22T21:50:09Z scope: widened by the lane diff reviewed and merged at tip 7d0ab3b37 (land)
- 2026-11-22T21:50:41Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:50:49Z done
- 2026-11-22T21:50:49Z land: close commit pending
- 2026-11-22T22:30:14Z committed 1418a2c93 (1 file)
- 2026-11-22T22:30:15Z land: close committed
- 2026-11-22T22:30:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6cb76bf275386fc4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- T-5824 [PERFORMANCE M, active, 3 steps] A train resolves pure-insertion conflicts in test files itself (both sides only added lines at one spot): keep both, let the gate…
- research T-5472-review: Verdict:** changes needed (one silent duplicate, one silent drop, both from hand traces). [stale: plugin/lib/sampo/lanes.py, plugin/lib/sampo/map…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: The dead train helper _map_only is deleted: T-5937's union already merges map-only clashes, and the DeadFunctions hygiene test is green on trunk again (T-5995)
TITLE: Delete the dead train._map_only helper (T-5995)
LESSON: When a wider check replaces a helper's only caller, delete the helper in the same change.
NUMBERS: none: a dead private helper removed; DeadFunctions named entries go from 1 to 0
DOCS: docs/map/files-lib-6.md names train._unionable, not _map_only
LENSES: cost: none (deletion); error: no path changed, nothing to fail; races: none; test: test_suite_hygiene DeadFunctions fails without the change; input: no untrusted text read
## Measurements
none: a dead private helper removed; DeadFunctions named entries go from 1 to 0
## Lessons
- When a wider check replaces a helper's only caller, delete the helper in the same change.
## Plan gaps
- failed first: step 1 check T-5937's union covers map-only conflicts, delete _map_only, run the criterion
## Files touched
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
