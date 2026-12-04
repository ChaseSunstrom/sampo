---
id: T-4702
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T09:05:43Z
updated: 2026-11-15T09:19:18Z
base: 29c44b7585816a49069734b492dbfcf882cc0323
base_tree: 68d1cc49b3372cd3b3a58b84fe0f3d19baa1e41c
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-15T09:05:47Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# Split docs/map/ops-3.md: move its Sampo Code section to a new shard ops-4.md with its MASTER.md index links (ops-3 had 2010 bytes left, T-4673's entry left the train on it)
## Raw request
> Split docs/map/ops-3.md: move its Sampo Code section to a new shard ops-4.md with its MASTER.md index links (ops-3 had 2010 bytes left, T-4673's entry left the train on it)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] ops-3.md has over 40 KB of room, ops-4.md holds the moved section, MASTER.md's Sampo Code index lines link ops-4, and the docs and map-room tests pass — verify with `python3 plugin/tests/run.py test_docs test_map_room test_file_map_close`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] move the section, repoint the links, run the docs tests
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_map_room test_file_map_close` → exit 0 · Ran 54 tests in 92.6s (17 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 27s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, Site 2s; cpu 23.7 s; waited 81 s of 93 s wall for a slot (88%), 299 s summed over jobs); 130 more green in the cache / OK [ran] [tree 771026a2b052] [world c30dcdb9a4] (2026-11-15T09:07:57Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_map_room test_file_map_close` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T09:07:57Z [ran] [tree 771026a2b052] [world c30dcdb9a4] (2026-11-15T09:09:16Z)
- (audit edge) `self: the moved text is byte-for-byte the two sections (45079 and 17544 bytes), ops-4.md carries the shard header, 18 MASTER.md index links point at ops-4; test_docs, test_map_room and test_file_map_close exit 0 after the move; sampo doctor names no map line` → waiting lanes add to ops-3's Guard limits and change one line in ops-1's Dev loop section, neither moved, so their merges meet no moved text [tree 771026a2b052] (2026-11-15T09:09:16Z)
- (audit self) `self: the moved text is byte-for-byte the two sections (45079 and 17544 bytes), ops-4.md carries the shard header, 18 MASTER.md index links point at ops-4; test_docs, test_map_room and test_file_map_close exit 0 after the move; sampo doctor names no map line` → no findings [tree 771026a2b052] (2026-11-15T09:09:16Z)
## Log
- 2026-11-15T09:05:43Z created
- 2026-11-15T09:05:47Z focused
- 2026-11-15T09:05:47Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-15T09:06:04Z criterion 1 verify: `python3 plugin/tests/run.py test_docs test_map_room test_master_shards` → `python3 plugin/tests/run.py test_docs test_map_room test_file_map_close`
- 2026-11-15T09:19:10Z done
- 2026-11-15T09:19:18Z committed 5fe10c4b8 (4 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4562 [CLEAN S, done, 1 steps] CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an… — lesson: Move prose out of a capped index into a…
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-4057 [FIX S, done, 2 steps] FIX: docs/map/files-lib-3.md sits at 89,990 of its 90,000-byte limit after T-3482… — lesson: a hard cap needs a soft warning ahead of it, o…
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
## Behaviour lock
none: a move of documentation text between map files; no code changes, and the docs tests that read these files ran after the move (exit 0)
## Lessons
- three ops shards sat within 5 KB of the cap at once; the map-room note names a split only under 2 KB, too late for a train carrying several lanes
## Files touched
- MASTER.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- docs/map/ops-1.md
