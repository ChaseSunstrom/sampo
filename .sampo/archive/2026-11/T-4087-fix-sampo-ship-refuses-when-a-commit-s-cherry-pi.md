---
id: T-4087
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/release.py, plugin/tests/test_ship.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-09T15:44:50Z
updated: 2026-11-09T16:43:36Z
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-09T15:49:02Z
plan0_scope: [plugin/lib/sampo/release.py, plugin/tests/test_ship.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:41:19Z
lane_verified: 20fb09dc4fba63b2d8f128ada12a97904ce3e8ac
---
# FIX: sampo ship refuses when a commit's cherry-pick onto main comes out empty (main already has its change, or a merge changes nothing): the rebuilt T-3482 merge 0c9ebfa1 (its lane came in through T-4057 first) stopped every land's ship on 2026-11-09
## Raw request
> FIX: sampo ship refuses when a commit's cherry-pick onto main comes out empty (main already has its change, or a merge changes nothing): the rebuilt T-3482 merge 0c9ebfa1 (its lane came in through T-4057 first) stopped every land's ship on 2026-11-09
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a ship whose picks include a merge that changes nothing against its first parent skips it and pushes the rest — verify with `python3 plugin/tests/run.py test_ship -k changes_nothing`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_ship with an empty merge among the picks
2. [x] _pick skips a pick git finds empty, with no conflict
## Resume here
## Docs impact
none: the ship's docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ship -k changes_nothing` → ✗ exit 1 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Ship 0s; cpu 0.7 s) / FAILED (1 classes: test_ship.Ship) [ran] [tree 888d130cb619] [world 3c28630d6b] (2026-11-09T15:49:30Z)
- (step 1) `python3 plugin/tests/run.py test_ship -k changes_nothing` → exit 0 · Ran 1 tests in 143.5s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.6 s) / OK [ran] [tree d6b8e0a52379] [world 3c28630d6b] (2026-11-09T15:52:54Z)
- (step 2) `python3 plugin/tests/run.py test_ship` → exit 0 · Ran 73 tests in 63.3s (3 jobs, 16 at a time; slowest: Ship 57s, Land 9s, ShipNext 2s; cpu 47.8 s) / OK [ran] [tree d6b8e0a52379] [world 3c28630d6b] (2026-11-09T15:53:57Z)
- (ac 1) `python3 plugin/tests/run.py test_ship -k changes_nothing` → exit 0 · Ran 1 tests in 9.2s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.4 s) / OK [ran] [tree d6b8e0a52379] [world 3c28630d6b] (2026-11-09T15:54:07Z)
- `python3 plugin/tests/run.py test_ship -k changes_nothing` → ✗ exit 1 · Ran 1 tests in 12.2s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 3.8 s) / FAILED (1 classes: test_ship.Ship) (start tree + this task's tests) [ran] [tree d6b8e0a52379] [world 3c28630d6b] (2026-11-09T15:54:29Z)
- `python3 plugin/tests/run.py test_ship -k changes_nothing` → exit 0 · Ran 1 tests in 7.8s (1 jobs, 16 at a time; slowest: Ship 1s; cpu 1.4 s) / OK [ran] [tree d6b8e0a52379] [world 3c28630d6b] (2026-11-09T15:54:29Z)
- (ac 1) `python3 plugin/tests/run.py test_ship -k changes_nothing` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:54:29Z [ran] [tree d6b8e0a52379] [world 3c28630d6b] (2026-11-09T15:54:34Z)
- (audit edge) `self: read the diff: _pick skips only when the cherry-pick failed with no conflicted file and git said the pick is now empty (git cherry-pick --skip, its result returned), so a real conflict still aborts and refuses; the shipped-files compare and the private scan run on the tree as before; test_ship is green` → an empty pick that is the last one: HEAD stays at the previous pick and the files compare against picks[-1] still holds (the empty merge's tree is its first parent's); a tower-file conflict resolved to nothing commits --allow-empty as before; git's wording changing would bring back the refusal, not a wrong push [tree d6b8e0a52379] (2026-11-09T15:54:34Z)
- (audit adversary) `self: read the diff: _pick skips only when the cherry-pick failed with no conflicted file and git said the pick is now empty (git cherry-pick --skip, its result returned), so a real conflict still aborts and refuses; the shipped-files compare and the private scan run on the tree as before; test_ship is green` → nothing new reaches main: a skipped pick adds no commit, and the refusal for a conflict is unchanged [tree d6b8e0a52379] (2026-11-09T15:54:34Z)
- (audit self) `self: read the diff: _pick skips only when the cherry-pick failed with no conflicted file and git said the pick is now empty (git cherry-pick --skip, its result returned), so a real conflict still aborts and refuses; the shipped-files compare and the private scan run on the tree as before; test_ship is green` → no findings [tree d6b8e0a52379] (2026-11-09T15:54:34Z)
## Log
- 2026-11-09T15:44:50Z created
- 2026-11-09T15:48:32Z lane: ~/.claude/foreman.lanes/T-4087 on foreman/T-4087
- 2026-11-09T15:49:02Z focused
- 2026-11-09T15:49:02Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-09T16:06:40Z done
- 2026-11-09T16:06:50Z committed 4fe73b2fb (1 file)
- 2026-11-09T16:41:19Z merged foreman/T-4087 in merge train
- 2026-11-09T16:41:23Z lane removed: ~/.claude/foreman.lanes/T-4087
- 2026-11-09T16:43:36Z verified: the full suite is green on afc6581d4, which contains 20fb09dc4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2598 [FIX M, done, 4 steps] fm release's push lands on a main that fm ship fed by cherry-pick: a conflicting merge falls back to a merge commit of the release tree plu…
- T-1943 [FEATURE M, done, 2 steps] Fm ship lands finished commits on the remote's main: fetch, scratch worktree at the fetche — lesson: git cherry matches by patch, so co…
- T-2212 [FEATURE M, done, 1 steps] fm ship can't ship a lane merged after a conflict resolution: it cherry-picks the lane's… — lesson: Replay a merged branch by its first…
- decision 2026-11-02: [costly] Release 1.2.51: its push step conflicted because fm ship cherry-picks left foreman/build and main with diverged histories (merge base 2026-…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_release.py
## Close fields
CHANGELOG: sampo ship skips a commit whose cherry-pick onto main comes out empty (a merge that changed nothing against its first parent, or a change main already holds) instead of refusing the whole ship; the rebuilt T-3482 merge 0c9ebfa1 stopped every land's ship on 2026-11-09 (T-4087)
TITLE: ship skips an empty pick (T-4087)
LESSON: a replay of first-parent history meets merges whose whole change came from the branch it merged; an empty pick is the normal case there, not a conflict
NUMBERS: one empty merge held 42 landed commits off main for 7 h
DOCS: none: the ship's docstring
## Measurements
one empty merge held 42 landed commits off main for 7 h
## Why not caught
test_ship's histories had no merge whose change came wholly from its second parent
## Lessons
- a replay of first-parent history meets merges whose whole change came from the branch it merged; an empty pick is the normal case there, not a conflict
## Plan gaps
- failed first: step 1 red test in test_ship with an empty merge among the picks
## Files touched
- plugin/lib/sampo/release.py
- plugin/tests/test_ship.py
