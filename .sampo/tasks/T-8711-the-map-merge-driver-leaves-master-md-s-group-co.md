---
id: T-8711
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/mapmerge.py, plugin/tests/test_mapmerge.py]
depends_on: []
source: discovered
created: 2026-11-30T08:19:23Z
updated: 2026-11-30T19:23:52Z
asked: derived
base: 8241f8d35dc6d2d4fa1eb3b392b426081adcb611
base_tree: 7b16c702f0d46357b7104bbc9aedae37afbac6fd
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T08:27:49Z
plan0_scope: [plugin/lib/sampo/mapmerge.py]
builder_model: haiku
review_tree: 87fc3765178b
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-30T08:35:31Z
returned_tip: 3ec60b94fcea24f9c8ac482feb8062ccea9f8dcb
reviewed_tip: 3ec60b94fcea24f9c8ac482feb8062ccea9f8dcb
accepted_tip: 3ec60b94fcea24f9c8ac482feb8062ccea9f8dcb
accepted_at: 1796027831.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T09:27:36Z
---
# The map merge driver leaves MASTER.md's group count one short when both sides add a note to one group, so the lane parks on test_docs.MasterShape
## Raw request
> The map merge driver leaves MASTER.md's group count one short when both sides add a note to one group, so the lane parks on test_docs.MasterShape
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] both sides add one note to a group whose map row says 11 and each bumps it to 12: the merged MASTER.md row says 13 and the group holds 13 notes — verify with `python3 plugin/tests/run.py test_mapmerge`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_mapmerge
2. [x] after merging MASTER.md, mapmerge recounts each section-9 map row from the bullets under its ### group
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_mapmerge` → ✗ exit 1 · Ran 18 tests in 3.0s (1 jobs, 16 at a time; slowest: Resolve 0s; cpu 2.6 s); 3 more green in the cache / FAILED (1 classes: test_mapmerge.Resolve) [ran] [tree 9c2f170e97dc] [world c30dcdb9a4] (2026-11-30T08:29:18Z)
- (ac 1) `python3 plugin/tests/run.py test_mapmerge test_docs 2>&1 | tail -15` → exit 0 · Ran 119 tests in 60.7s (56 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, Site 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 50.1 s; waited 37 s of 61 s wall for a slot (62%), 522 s summed over jobs; left free slots to others: a priority run 24 s of 61 s wall); 58 more green in the cache / OK [ran] [tree 3167a316123e] [world c30dcdb9a4] (2026-11-30T08:30:41Z)
- (step 2) `python3 plugin/tests/run.py test_mapmerge` → exit 0 · Ran 21 tests in 9.6s (2 jobs, 16 at a time; slowest: Driver 0s, Resolve 0s; cpu 9.0 s) / OK [ran] [tree eae484bb678a] [world c30dcdb9a4] (2026-11-30T08:30:57Z)
- `python3 plugin/tests/run.py test_mapmerge test_docs` → exit 0 · Ran 98 tests in 89.5s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, DocsImpactResolve 3s; cpu 46.4 s; waited 64 s of 90 s wall for a slot (72%), 638 s summed over jobs); 79 more green in the cache / OK [ran] [tree eae484bb678a] [world c30dcdb9a4] (2026-11-30T08:32:29Z)
- `python3 plugin/tests/run.py test_mapmerge` → ✗ exit 1 · Ran 18 tests in 9.5s (1 jobs, 16 at a time; slowest: Resolve 0s; cpu 8.2 s); 3 more green in the cache / FAILED (1 classes: test_mapmerge.Resolve) (start tree + this task's tests) [ran] [tree eae484bb678a] [world c30dcdb9a4] (2026-11-30T08:32:48Z)
- `python3 plugin/tests/run.py test_mapmerge` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 21 more green in the cache / OK [ran] [tree eae484bb678a] [world c30dcdb9a4] (2026-11-30T08:32:48Z)
- (step 2) `python3 plugin/tests/run.py test_mapmerge` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 22 more green in the cache / OK [ran] [tree 4db4a7bce9a6] [world c30dcdb9a4] (2026-11-30T08:33:29Z)
- (audit self) `self-read of the driver diff and the tests` → recount runs only when no conflict markers are in the text and only changes a row whose group heading is unique and whose count differs; anchors match test_docs.MasterShape; the real MASTER.md is a fixed point of a self-merge (new test); test_docs MasterShape green; no auth, crypto, secrets, exec or deserialization surface, so no adversary lens [tree 4db4a7bce9a6] (2026-11-30T08:33:32Z)
- (ac 1) `python3 plugin/tests/run.py test_mapmerge` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:33:29Z [ran] [tree 4db4a7bce9a6] [world c30dcdb9a4] (2026-11-30T08:33:48Z)
- (audit self) `self-read of the diff; red then green on test_mapmerge; MasterShape green; real MASTER.md fixed point of a self-merge` → no findings [tree 4db4a7bce9a6] (2026-11-30T08:33:48Z)
- (ac 1) `python3 plugin/tests/run.py test_mapmerge` → exit 0 · Ran 3 tests in 26.0s (1 jobs, 16 at a time; slowest: Driver 0s; cpu 8.8 s; waited 16 s of 26 s wall for a slot (62%), 16 s summed over jobs); 19 more green in the cache / OK [ran] [tree 87fc3765178b04804c7b09e8ed158f56f4945058] [world c30dcdb9a4] (2026-11-30T08:36:00Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 87fc3765178b] (2026-11-30T08:37:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 87fc3765178b] (2026-11-30T08:37:08Z)
## Log
- 2026-11-30T08:19:23Z created
- 2026-11-30T08:19:32Z set priority=urgent
- 2026-11-30T08:19:33Z cause: T-5889 merged with foreman/build gave Lanes and builders count 12 with 13 notes (both sides added one note and bumped 11 to 12; mapmerge keeps both notes and the identical count row); every lane adding a MASTER note to a group trunk also grew parks this way
- 2026-11-30T08:27:47Z lane: ~/.claude/foreman.lanes/T-8711 on foreman/T-8711
- 2026-11-30T08:27:49Z focused
- 2026-11-30T08:27:49Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T08:28:01Z focused
- 2026-11-30T08:29:24Z set scope=['plugin/lib/sampo/mapmerge.py', 'plugin/tests/test_mapmerge.py']
- 2026-11-30T08:29:24Z scope widened to plugin/tests/test_mapmerge.py: the red test for the step-1 criterion lives beside the driver's other mapmerge tests (T-8711)
- 2026-11-30T08:34:02Z done
- 2026-11-30T08:34:12Z committed b63594dee5 (3 files)
- 2026-11-30T08:35:31Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:27:36Z merged foreman/T-8711 in merge train
- 2026-11-30T19:23:52Z lane removed: ~/.claude/foreman.lanes/T-8711
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5859 [PERFORMANCE M, active, 3 steps] A land resolves small merge conflicts in the train with a local model instead of parking the lane
- research T-5472-review: Verdict:** changes needed (one silent duplicate, one silent drop, both from hand traces). [stale: plugin/lib/sampo/lanes.py, plugin/lib/sampo/map…
- T-5105 [FEATURE S, done, 1 steps] The 10% goal as data: per-surface shares and per-call allowances — lesson: every plugin/lib module needs its own MASTER.md bullet and a…
- decision 2026-11-27: [confidence: 80%] T-4484: no per-module fragment generator; the key-aware map driver (merge=sampo-map, keep_both) resolves concurrent adds beside a …
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_mapmerge.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 failing test in test_mapmerge
## Files touched
- plugin/tests/test_mapmerge.py
- plugin/lib/sampo/mapmerge.py
