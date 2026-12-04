---
id: T-4073
type: FIX
tier: S
status: done
priority: normal
scope: [CHANGELOG.md, MASTER.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/gatemap.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/release.py, plugin/lib/sampo/selfcheck.py, plugin/tests/speed_promises.py, plugin/tests/test_gatemap.py, plugin/tests/test_hooks.py, plugin/tests/test_lane_land.py, plugin/tests/test_planning.py, plugin/tests/test_run_cache.py, plugin/tests/test_selfcheck.py, plugin/tests/test_speed_promises.py, plugin/tests/test_tool_loop.py]
depends_on: []
source: user
created: 2026-11-09T14:42:45Z
updated: 2026-11-09T14:49:10Z
base: cc8939811437e184e16f7b56d7e3586074b2d467
base_tree: 2eb528b93bb9d2d6d7f438e1fd458fc7a8c7b43f
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-09T14:42:47Z
plan0_scope: []
verified: strong
unproven: [docs]
---
# FIX: after the 2026-11-09 reboot, 11 loose git objects are empty (among them T-4071's fix commit 5205a5b47), so every git command here fails 'loose object is corrupt' and the restarted land died
## Raw request
> FIX: after the 2026-11-09 reboot, 11 loose git objects are empty (among them T-4071's fix commit 5205a5b47), so every git command here fails 'loose object is corrupt' and the restarted land died
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] git status and git log work in the main checkout and the T-4071 lane, and fsck finds no corrupt object — verify with `git -C ~/.claude/foreman fsck --no-dangling --connectivity-only`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] move the empty objects aside, refetch or rebuild each one, re-commit lost lane commits from their worktrees
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `git -C ~/.claude/foreman fsck --no-dangling --connectivity-only` → exit 0 · (no output) [ran] [tree 0281af1177e3] [world 3c28630d6b] (2026-11-09T14:47:04Z)
- (ac 1) `git -C ~/.claude/foreman fsck --no-dangling --connectivity-only` → exit 0 · (no output) [ran] [tree 0281af1177e3] [world 3c28630d6b] (2026-11-09T14:47:05Z)
- (ac 1) `git -C ~/.claude/foreman fsck --no-dangling --connectivity-only` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T14:47:05Z [ran] [tree 0281af1177e3] [world 3c28630d6b] (2026-11-09T14:49:05Z)
- (audit edge) `self: fsck --connectivity-only exited 10 before (T-4071's ref, worktree HEAD and index, two missing blobs) and 0 after; the 11 empty objects are kept in ~/.cache/claude-ops/git-empty-20261109; build's lost tip cc8939811 came after train 1's surviving merges (628185056, T-4058); build now points at 0c9ebfa12, train 1's last merge (T-3482) redone from 628185056 + T-3482's tip with the train's own message (merge-tree: no conflict); the main checkout's 21 stale files were written from HEAD after saving their diff (t4073-main-wt-before.diff: only the pre-train text and an unclosed T-3333 changelog line, which its close writes again); T-4071 recommitted from its worktree (a6692e73c); core.fsync set on the repo` → the lost tip is named only by T-4073's own base; worktrees other than T-4071 passed fsck; state files written since 03:30 hold no NUL bytes [tree 0281af1177e3] (2026-11-09T14:49:05Z)
- (audit adversary) `self: fsck --connectivity-only exited 10 before (T-4071's ref, worktree HEAD and index, two missing blobs) and 0 after; the 11 empty objects are kept in ~/.cache/claude-ops/git-empty-20261109; build's lost tip cc8939811 came after train 1's surviving merges (628185056, T-4058); build now points at 0c9ebfa12, train 1's last merge (T-3482) redone from 628185056 + T-3482's tip with the train's own message (merge-tree: no conflict); the main checkout's 21 stale files were written from HEAD after saving their diff (t4073-main-wt-before.diff: only the pre-train text and an unclosed T-3333 changelog line, which its close writes again); T-4071 recommitted from its worktree (a6692e73c); core.fsync set on the repo` → no code changed (the checkout equals the rebuilt HEAD, git status clean); the one unknowable is the lost tip's own content (its tree 2eb528b9 was lost too, and differs from the rebuilt 0281af11), most likely a land close commit: the land re-closes merged open lanes at its start, so a lost close is redone, not dropped [tree 0281af1177e3] (2026-11-09T14:49:05Z)
- (audit self) `self: fsck --connectivity-only exited 10 before (T-4071's ref, worktree HEAD and index, two missing blobs) and 0 after; the 11 empty objects are kept in ~/.cache/claude-ops/git-empty-20261109; build's lost tip cc8939811 came after train 1's surviving merges (628185056, T-4058); build now points at 0c9ebfa12, train 1's last merge (T-3482) redone from 628185056 + T-3482's tip with the train's own message (merge-tree: no conflict); the main checkout's 21 stale files were written from HEAD after saving their diff (t4073-main-wt-before.diff: only the pre-train text and an unclosed T-3333 changelog line, which its close writes again); T-4071 recommitted from its worktree (a6692e73c); core.fsync set on the repo` → no findings [tree 0281af1177e3] (2026-11-09T14:49:05Z)
## Log
- 2026-11-09T14:42:45Z created
- 2026-11-09T14:42:47Z focused
- 2026-11-09T14:42:47Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-09T14:44:56Z set scope=['CHANGELOG.md', 'MASTER.md', 'docs/map/files-lib-3.md', 'docs/map/files-lib-4.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/gatemap.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/miss.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/speed_promises.py', 'plugin/tests/test_gatemap.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_planning.py', 'plugin/tests/test_run_cache.py', 'plugin/tests/test_selfcheck.py', 'plugin/tests/test_speed_promises.py', 'plugin/tests/test_tool_loop.py']
- 2026-11-09T14:49:10Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3727 [FIX M, active, 4 steps] Crash recovery. A reboot at 14:48 right after a merge train left 37 files the train had…
- T-3726 [FIX S, done, 1 steps] Restore the 37 files a reboot left empty in the main checkout (Sampo's cli.py, core.py, the live page, tests: everything the last train mer…
- research T-3926-rereview: Verdict: changes needed.** All of H1, H2, H3, M and M are really fixed in the code. I found one new MEDIUM (a stale record can remove the user'…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 1 steps
## Close fields
CHANGELOG: none: a repair of this checkout after a reboot, no code change
TITLE: repair the git objects and checkout the 2026-11-09 reboot lost (T-4073)
LESSON: a reboot loses unsynced loose objects, refs' targets and the checkout itself; recover must check the repo is whole before restarting a land (T-4074), and core.fsync must be on (T-3727)
NUMBERS: 11 empty loose objects; build pointed at the lost T-3482 train merge; 21 files and the index at the pre-train commit; T-4071's fix commit lost
DOCS: none
## Regression test
none: a one-off repair of this checkout's git objects after a reboot, no code changed; the regression checks belong to T-3727 (core.fsync, empty files healed) and T-4074 (recover checks the repo before restarting a land)
## Measurements
11 empty loose objects; build pointed at the lost T-3482 train merge; 21 files and the index at the pre-train commit; T-4071's fix commit lost
## Why not caught
T-3727 (core.fsync, healing empty files) was built but not landed when the machine rebooted, and sampo recover checks jobs and leases, never the repo itself (T-4074)
## Lessons
- a reboot loses unsynced loose objects, refs' targets and the checkout itself; recover must check the repo is whole before restarting a land (T-4074), and core.fsync must be on (T-3727)
## Files touched
- docs/map/files-lib-4.md
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-3.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/gatemap.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/miss.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/speed_promises.py
- plugin/tests/test_gatemap.py
- plugin/tests/test_hooks.py
- plugin/tests/test_lane_land.py
- plugin/tests/test_planning.py
- plugin/tests/test_run_cache.py
- plugin/tests/test_selfcheck.py
- plugin/tests/test_speed_promises.py
- plugin/tests/test_tool_loop.py
