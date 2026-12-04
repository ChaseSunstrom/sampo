---
id: T-4057
type: FIX
tier: S
status: done
priority: normal
scope: [CHANGELOG.md, MASTER.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/release.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_selfcheck.py]
depends_on: []
source: discovered
created: 2026-11-09T09:13:15Z
updated: 2026-11-11T08:56:33Z
base: 00e01c1a0fc0c65bbb31f7b4e6986ac3808cd9d5
base_tree: 022d5dce3900025e4b637eef83821a1df5a986cb
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-09T09:29:14Z
plan0_scope: [plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/tests/test_selfcheck.py, docs/map/files-lib-3.md, docs/map/files-lib-4.md, MASTER.md, CHANGELOG.md]
verified: strong
unproven: [docs]
---
# FIX: docs/map/files-lib-3.md sits at 89,990 of its 90,000-byte limit after T-3482…
## Raw request
> FIX: docs/map/files-lib-3.md sits at 89,990 of its 90,000-byte limit after T-3482 (T-3742 freed MASTER.md the same way, by moving a block): the next lib module mapped there turns test_docs red at its close. Split the shard (files-lib-4, by module name) and move the MASTER.md links with it, and have test_docs or doctor warn under 2 KB of headroom so a split happens before a close goes red (pairs with T-4034)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] files-lib-3.md is split by module name into files-lib-3 and files-lib-4 with MASTER.md's index links moved, and every map file has 2 KB or more of room — verify with `python3 plugin/tests/run.py test_docs test_selfcheck`
- [x] sampo next's self-checks name MASTER.md or any docs/map shard with under 2 KB left of its 90,000-byte cap, with the bytes left and the fix — verify with `python3 plugin/tests/run.py test_selfcheck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_selfcheck map_room (a temp MASTER.md near the cap is named, the real repo is not)
2. [x] fix: selfcheck.map_room on core.MAP_FILE_BYTES; split files-lib-3 at fmscene into files-lib-4; move MASTER links
## Resume here
## Docs impact
docs/map/files-lib-4.md (the fmselfcheck line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_selfcheck test_docs` → exit 0 · Ran 50 tests in 121.6s (10 jobs, 16 at a time; slowest: DocsProof 2s, Site 2s, TaskLifecycle 1s; cpu 12.4 s); 78 more green in the cache / OK [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:33:36Z)
- (step 2) `python3 plugin/tests/run.py test_selfcheck test_docs` → exit 0 · Ran 31 tests in 27.7s (9 jobs, 16 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, BoardClose 0s; cpu 10.0 s); 97 more green in the cache / OK [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:34:04Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck test_docs` → exit 0 · Ran 35 tests in 43.8s (9 jobs, 16 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, BoardClose 0s; cpu 9.9 s); 93 more green in the cache / OK [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:34:49Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck test_docs` → exit 0 · Ran 32 tests in 16.4s (9 jobs, 16 at a time; slowest: DocsProof 2s, TaskLifecycle 1s, BoardClose 0s; cpu 10.3 s); 96 more green in the cache / OK [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:35:06Z)
- `python3 plugin/tests/run.py test_selfcheck` → ✗ exit 1 · Ran 13 tests in 9.8s (2 jobs, 16 at a time; slowest: SelfCheck 1s, SelfCheckBehaviour 0s; cpu 6.7 s) / FAILED (2 classes: test_selfcheck.SelfCheck, test_selfcheck.SelfCheckBehaviour) (start tree + this task's tests) [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:35:20Z)
- `python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 13 more green in the cache / OK [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:35:20Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_selfcheck` → exit 0 · Ran 48 tests in 16.6s (11 jobs, 16 at a time; slowest: DocsProof 2s, Site 2s, TaskLifecycle 1s; cpu 12.4 s); 80 more green in the cache / OK [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:35:41Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T09:35:20Z [ran] [tree 6b5333fcd76d] [world 3c28630d6b] (2026-11-09T09:35:41Z)
- (audit intent) `self: read the diff: core.MAP_FILE_BYTES is the one cap (doctor aliases it); selfcheck.map_room stats MASTER.md and core.map_shards' files under p.root and names each under MAP_ROOM (2,000 bytes) from the cap with its bytes left and the fix; it is a cached check, one stat per file. files-lib-3.md was cut at the fmscene entry: lines before stay (fmmap to fmrollback), the rest moved whole to files-lib-4.md under the same header and details block; MASTER.md's index links were moved by module name (15 lines); fmmacros' index line links files-lib-3 but has no entry in any shard (as before; untouched)` → the next module mapped there no longer turns test_docs red, and the next shard to fill is named in sampo next 2 KB ahead [tree 6b5333fcd76d] (2026-11-09T09:35:41Z)
- (audit edge) `self: read the diff: core.MAP_FILE_BYTES is the one cap (doctor aliases it); selfcheck.map_room stats MASTER.md and core.map_shards' files under p.root and names each under MAP_ROOM (2,000 bytes) from the cap with its bytes left and the fix; it is a cached check, one stat per file. files-lib-3.md was cut at the fmscene entry: lines before stay (fmmap to fmrollback), the rest moved whole to files-lib-4.md under the same header and details block; MASTER.md's index links were moved by module name (15 lines); fmmacros' index line links files-lib-3 but has no entry in any shard (as before; untouched)` → a project with no MASTER.md says nothing (no file, skipped); a lane reads its own worktree; a MASTER index line whose text drifted from its entry is relinked by module name, not by prefix (prefix matching missed 19) [tree 6b5333fcd76d] (2026-11-09T09:35:41Z)
- (audit adversary) `self: read the diff: core.MAP_FILE_BYTES is the one cap (doctor aliases it); selfcheck.map_room stats MASTER.md and core.map_shards' files under p.root and names each under MAP_ROOM (2,000 bytes) from the cap with its bytes left and the fix; it is a cached check, one stat per file. files-lib-3.md was cut at the fmscene entry: lines before stay (fmmap to fmrollback), the rest moved whole to files-lib-4.md under the same header and details block; MASTER.md's index links were moved by module name (15 lines); fmmacros' index line links files-lib-3 but has no entry in any shard (as before; untouched)` → the check only stats paths built from the project root and docs/map listing, reads no content, runs nothing; the message carries paths and numbers, no file text [tree 6b5333fcd76d] (2026-11-09T09:35:41Z)
- (audit self) `self: read the diff: core.MAP_FILE_BYTES is the one cap (doctor aliases it); selfcheck.map_room stats MASTER.md and core.map_shards' files under p.root and names each under MAP_ROOM (2,000 bytes) from the cap with its bytes left and the fix; it is a cached check, one stat per file. files-lib-3.md was cut at the fmscene entry: lines before stay (fmmap to fmrollback), the rest moved whole to files-lib-4.md under the same header and details block; MASTER.md's index links were moved by module name (15 lines); fmmacros' index line links files-lib-3 but has no entry in any shard (as before; untouched)` → no findings [tree 6b5333fcd76d] (2026-11-09T09:35:41Z)
## Log
- 2026-11-09T09:13:15Z created
- 2026-11-09T09:28:12Z planned: it has criteria and steps
- 2026-11-09T09:28:12Z set status=planned, scope=['plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_selfcheck.py', 'docs/map/files-lib-3.md', 'docs/map/files-lib-4.md', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-09T09:28:55Z lane: ~/.claude/foreman.lanes/T-4057 on foreman/T-4057
- 2026-11-09T09:29:14Z focused
- 2026-11-09T09:29:14Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-09T09:31:34Z set scope=['CHANGELOG.md', 'MASTER.md', 'docs/map/files-lib-3.md', 'docs/map/files-lib-4.md', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/test_selfcheck.py']
- 2026-11-09T09:31:34Z scope: the lane merged T-3482's lane first (its fmselfcheck map line and selfcheck.py are the ones this task moves and extends), so its files are in the diff
- 2026-11-09T09:47:31Z done
- 2026-11-09T09:47:37Z committed 67a964dc9 (1 file)
- 2026-11-11T08:56:33Z lane removed: ~/.claude/foreman.lanes/T-4057
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-3274 [FEATURE M, done, 4 steps] Moon C-010030: sampo move OLD NEW renames a sampo module and rewrites every import and reference, then proves it by importing every mod…
- T-2748 [CLEAN M, done, 4 steps] Internals become Sampo (T-2742 step 4): plugin/lib/fmX.py moves to the package plugin/lib/sampo/ under the decided map, each old fmX.py s…
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ambient.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_bus.py, plugin/tests/test_code.py, plug…
## Close fields
CHANGELOG: `sampo next` names MASTER.md or a docs/map shard with under 2 KB left of its 90,000-byte read cap, so the split comes before a close goes red; docs/map/files-lib-3.md is split into files-lib-4 (T-4057)
TITLE: the map's files say when they are nearly full (T-4057)
LESSON: a hard cap needs a soft warning ahead of it, or the first one to learn of it is the close that crosses it
NUMBERS: files-lib-3.md 89,990 bytes before, 47,323 after; files-lib-4.md 43,136; MASTER.md unchanged in size
DOCS: docs/map/files-lib-4.md (the fmselfcheck line)
## Measurements
files-lib-3.md 89,990 bytes before, 47,323 after; files-lib-4.md 43,136; MASTER.md unchanged in size
## Lessons
- a hard cap needs a soft warning ahead of it, or the first one to learn of it is the close that crosses it
## Files touched
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_selfcheck.py
