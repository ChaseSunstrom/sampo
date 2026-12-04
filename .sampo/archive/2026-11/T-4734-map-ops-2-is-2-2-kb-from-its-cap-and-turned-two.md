---
id: T-4734
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T17:24:46Z
updated: 2026-11-15T17:31:11Z
base: aa0af7675039bd9e4c008f766605df6d9be90e00
base_tree: 3631704eaad27dc4bc5937a74738dd68009f114d
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-15T17:24:48Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# Map: ops-2 is 2.2 KB from its cap and turned two train lanes red; move its Recall section to ops-3
## Raw request
> Map: ops-2 is 2.2 KB from its cap and turned two train lanes red; move its Recall section to ops-3
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] ops-2 has over 20 KB of room and every MASTER index line links the shard that holds its entry — verify with `python3 plugin/tests/run.py test_docs test_map_room test_selfcheck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] move the section with the existing split script, run the three modules
## Resume here
## Docs impact
docs/map/ops-2.md, docs/map/ops-3.md, MASTER.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_map_room test_selfcheck` → exit 0 · Ran 11 tests in 4.8s (5 jobs, 8 at a time; slowest: CardDates 0s, TaskDocsDrift 0s, PluginParity 0s; cpu 5.0 s); 191 more green in the cache / OK [ran] [tree f92c82f9a3b4] [world c30dcdb9a4] (2026-11-15T17:25:36Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_map_room test_selfcheck` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T17:25:36Z [ran] [tree f92c82f9a3b4] [world c30dcdb9a4] (2026-11-15T17:26:16Z)
- (audit intent) `self: moved the Recall section whole with the split script used for earlier shard moves; ops-2 87759 to 60328 bytes, ops-3 47186 to 74617, 24 MASTER index links repointed; test_docs, test_map_room and test_selfcheck green` → train 1115f left T-4718 and T-4692 out only because each adds a map line to ops-2, which had 2.2 KB of room; ops-2 now has 29 KB [tree f92c82f9a3b4] (2026-11-15T17:26:16Z)
- (audit edge) `self: moved the Recall section whole with the split script used for earlier shard moves; ops-2 87759 to 60328 bytes, ops-3 47186 to 74617, 24 MASTER index links repointed; test_docs, test_map_room and test_selfcheck green` → ops-3 is left with 15 KB of room; the Guard section, where most new lines land, stays in ops-2 [tree f92c82f9a3b4] (2026-11-15T17:26:16Z)
- (audit self) `self: moved the Recall section whole with the split script used for earlier shard moves; ops-2 87759 to 60328 bytes, ops-3 47186 to 74617, 24 MASTER index links repointed; test_docs, test_map_room and test_selfcheck green` → no findings [tree f92c82f9a3b4] (2026-11-15T17:26:16Z)
## Log
- 2026-11-15T17:24:46Z created
- 2026-11-15T17:24:48Z focused
- 2026-11-15T17:24:48Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-15T17:26:11Z focused
- 2026-11-15T17:31:08Z done
- 2026-11-15T17:31:11Z committed efe3bb200 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4702 [CLEAN S, done, 1 steps] Split docs/map/ops-3.md: move its Sampo Code section to a new shard ops-4.md with its MASTER.md index links (ops-3 had 2010 bytes left, T…
- T-4562 [CLEAN S, done, 1 steps] CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an… — lesson: Move prose out of a capped index into a…
- T-4408 [CLEAN S, done, 1 steps] CLEAN: docs/map/files-lib-1.md is 3 KB from its read cap and four waiting lanes add 5 KB: move fmcore..fmevolve to a new shard files-lib-…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
## Behaviour lock
none: map text moved between two docs shards with their index links; no code changed, test_docs holds every link
## Measurements
ops-2 room: 2241 → 29672 bytes (wc -c)
## Lessons
- the self-check names a shard short of room on trunk; split it before a train, not after two lanes go red on it
## Files touched
- MASTER.md
- docs/map/ops-2.md
- docs/map/ops-3.md
