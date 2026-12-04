---
id: T-5845
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T12:12:51Z
updated: 2026-11-22T12:15:48Z
asked: derived
base: 5b254a897aeb10f89dd09c7295b29f19fcccf681
base_tree: 4e785f06b8d814f04677ecac8f76feb8dc6a057c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T12:12:53Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# Trunk MapRoom red: split ops-1 shard, cut the long file-map index lines
## Raw request
> Trunk MapRoom red: split ops-1 shard, cut the long file-map index lines
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_map_room green on trunk (test_doctor.CodeTreeDocs is the known T-5822 red, out of scope) — verify with `python3 plugin/tests/run.py test_map_room test_docs test_docexamples`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] move the Evidence, gates and verification block of docs/map/ops-1.md to a new ops-5 shard with its MASTER.md index links
2. [x] move the full text of each file-map index line over 160 characters into files-lib-8 and leave a short line with its shard link
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_map_room` → ✗ exit 1 · Ran 7 tests in 5.9s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 5.2 s) / FAILED (1 classes: test_map_room.MapRoom) (start tree + this task's tests) [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:14:14Z)
- `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 7 more green in the cache / OK [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:14:14Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → exit 0 · Ran 35 tests in 10.6s (10 jobs, 16 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, BoardClose 0s; cpu 12.4 s); 99 more green in the cache / OK [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:14:26Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_doctor.CodeTreeDocs` → ✗ exit 1 · Ran 40 tests in 18.0s (17 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 22.5 s); 92 more green in the cache / FAILED (1 classes: test_doctor.CodeTreeDocs) [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:15:01Z)
- (step 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T12:14:26Z [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:15:01Z)
- (step 2) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T12:14:26Z [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:15:01Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T12:15:01Z [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:15:17Z)
- (audit self) `ran test_map_room red on trunk (ops-1 at 717 bytes left, five index lines over 160), split ops-1's evidence block to ops-5 with 19 index links repointed, moved three full file-map entries to files-lib-8, trimmed two linked lines; map, docs and docexamples green; CodeTreeDocs stays the known T-5822 red` → no findings [tree 61dcd1fdca77] (2026-11-22T12:15:17Z)
- `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T12:15:17Z [ran] [tree 61dcd1fdca77] [world c30dcdb9a4] (2026-11-22T12:15:38Z)
- (audit self) `ran test_map_room red on trunk (ops-1 at 717 bytes left, five index lines over 160), split ops-1's evidence block to ops-5 with 19 index links repointed, moved three full file-map entries to files-lib-8, trimmed two linked lines; map, docs and docexamples green; CodeTreeDocs stays the known T-5822 red` → no findings [tree 61dcd1fdca77] (2026-11-22T12:15:38Z)
## Log
- 2026-11-22T12:12:51Z created
- 2026-11-22T12:12:53Z focused
- 2026-11-22T12:12:53Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T12:15:40Z affected tests waived: docs-only change (MASTER.md and docs/map shards); the map, docs and docexamples tests that read them ran green; the next train's full gate covers the rest
- 2026-11-22T12:15:42Z done
- 2026-11-22T12:15:48Z committed 1ce75892a (4 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5339 [FIX S, done, 2 steps] MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom red …
- T-5346 [CLEAN S, done, 1 steps] CLEAN: docs/map/files-lib-2.md is at 86.4 KB of its 90 KB read limit; train 6b and 6c's… — lesson: Split a near-full map shard on the ent…
- T-4734 [CLEAN S, done, 1 steps] Map: ops-2 is 2.2 KB from its cap and turned two train lanes red; move its Recall section to ops-3 — lesson: the self-check names a shard…
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
## Why not caught
test_map_room caught it; the land's verify record named it, but no lane owned the shard room
## Files touched
- MASTER.md
- docs/map/files-lib-8.md
- docs/map/ops-1.md
- docs/map/ops-5.md
