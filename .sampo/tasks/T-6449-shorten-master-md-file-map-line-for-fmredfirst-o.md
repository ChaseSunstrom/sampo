---
id: T-6449
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T16:46:43Z
updated: 2026-11-25T16:48:26Z
asked: derived
base: 792be2ca6d31f9d0ba1d95191dcd49f775b4c6e3
base_tree: 8d19c3cc0a4cae39f64431a95b44847beead393c
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T16:46:45Z
plan0_scope: []
ptier: trivial
ptier_why: docs only
verified: strong
unproven: [docs]
---
# Shorten MASTER.md file-map line for fmredfirst over 160 chars (red MapRoom on trunk)
## Raw request
> Shorten MASTER.md file-map line for fmredfirst over 160 chars (red MapRoom on trunk)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] MapRoom green — verify with `python3 plugin/tests/run.py test_map_room.MapRoom`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] cut line to first words + shard link
## Resume here
## Docs impact
MASTER.md file-map line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_map_room.MapRoom` → exit 0 · Ran 7 tests in 18.9s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 17.5 s) / OK [ran] [tree 7c42f6fc0333] [world c30dcdb9a4] (2026-11-25T16:47:13Z)
- `python3 plugin/tests/run.py test_map_room.MapRoom` → ✗ exit 1 · Ran 7 tests in 19.0s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 16.5 s) / FAILED (1 classes: test_map_room.MapRoom) (start tree + this task's tests) [ran] [tree 7c42f6fc0333] [world c30dcdb9a4] (2026-11-25T16:48:01Z)
- `python3 plugin/tests/run.py test_map_room.MapRoom` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 7 more green in the cache / OK [ran] [tree 7c42f6fc0333] [world c30dcdb9a4] (2026-11-25T16:48:01Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room.MapRoom` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:48:01Z [ran] [tree 7c42f6fc0333] [world c30dcdb9a4] (2026-11-25T16:48:06Z)
- (audit intent) `self: one map index line shortened; shard files-lib-8 keeps the full entry` → MapRoom green on trunk, unblocks the land [tree 7c42f6fc0333] (2026-11-25T16:48:06Z)
- (audit edge) `self: one map index line shortened; shard files-lib-8 keeps the full entry` → only line over 160 in section 3, test checks all [tree 7c42f6fc0333] (2026-11-25T16:48:06Z)
- (audit self) `self: one map index line shortened; shard files-lib-8 keeps the full entry` → no findings [tree 7c42f6fc0333] (2026-11-25T16:48:06Z)
## Log
- 2026-11-25T16:46:43Z created
- 2026-11-25T16:46:45Z focused
- 2026-11-25T16:46:45Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T16:48:10Z affected tests waived: one doc line; MapRoom run is the evidence
- 2026-11-25T16:48:14Z done
- 2026-11-25T16:48:26Z committed d9ea18a01 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5339 [FIX S, done, 2 steps] MASTER.md has 0.6 KB of room past its 10 KB floor, so train 5's lanes (0.6 KB of file-map lines together) turned test_map_room.MapRoom red …
- T-5983 [FIX S, done, 1 steps] Trunk red: test_map_room: MASTER.md index lines over 160 characters — lesson: A file-map index line keeps its name, task id and shard link;…
- T-5845 [FIX S, done, 2 steps] Trunk MapRoom red: split ops-1 shard, cut the long file-map index lines
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- similar finished tasks took 1–2 steps
## Lessons
- A long map line landed via T-6155 and the land blamed T-5036; rerun red classes on trunk before trusting attribution
## Files touched
- MASTER.md
