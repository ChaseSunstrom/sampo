---
id: T-4062
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_lane_land.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T09:53:56Z
updated: 2026-11-11T08:56:34Z
base: 3d8a90027efab2761d489ace33425dd4ae9e0015
base_tree: e3c397ae71ae08c7f2bd5ea389ddeac3458be02b
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-09T09:59:11Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_lane_land.py, CHANGELOG.md]
verified: strong
---
# FIX: T-3968 judges a merged lane on base..tip, but a lane that merged foreman/build (or…
## Raw request
> FIX: T-3968 judges a merged lane on base..tip, but a lane that merged foreman/build (or another lane) carries those commits too, so its close is still asked about build's files: T-3334 and T-3333 were left for a hand close for install.sh, cards, the security-audit skill and guard tests that came in with 'Merge branch foreman/build into foreman/T-3334'. The lane's own change is its first-parent non-merge commits (git log --first-parent --no-merges base..tip), plus conflict resolutions
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane merged into another lane, which was then merged into the build branch, is judged on what its own merge brought, not on the build branch's changes it caught up with — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_lane_land: lane1 catches up with main, is merged into lane2, lane2 merges into main; _task_files names only lane1's file
2. [x] fix: cli._lane_merge falls back to the merge that has tip as a later parent on any line when HEAD's first-parent line has none
## Resume here
## Docs impact
none: cli._lane_merge's docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 34 more green in the cache / OK [ran] [tree 760f929e3a01] [world 3c28630d6b] (2026-11-09T10:02:37Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 34 more green in the cache / OK [ran] [tree 760f929e3a01] [world 3c28630d6b] (2026-11-09T10:02:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 34 more green in the cache / OK [ran] [tree 760f929e3a01] [world 3c28630d6b] (2026-11-09T10:02:40Z)
- `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 34 tests in 32.0s (4 jobs, 16 at a time; slowest: Land 27s, Restart 5s, CloseFields 1s; cpu 37.7 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree 760f929e3a01] [world 3c28630d6b] (2026-11-09T10:04:55Z)
- `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 8 tests in 101.3s (3 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 5s, CloseFields 3s, Restart.test_changed_modules_with_lanes [ran] [tree 760f929e3a01] [world 3c28630d6b] (2026-11-09T10:04:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T10:04:55Z [ran] [tree 760f929e3a01] [world 3c28630d6b] (2026-11-09T10:04:59Z)
- (audit edge) `self: read the diff: when no merge on HEAD's first-parent line holds the lane tip (it came in through another lane), _lane_merge diffs from the newest first-parent commit the tip holds, unbounded by the recorded base; replayed on T-3334 (merged into T-3333): 6 files, its own commits, in 0.2 s` → a lane merged directly keeps T-4026's merge diff; a lane fast-forwarded in keeps base..tip (HEAD's line holds it, so the fallback never runs); a lane that never caught up is diffed from its fork point [tree 760f929e3a01] (2026-11-09T10:04:59Z)
- (audit self) `self: read the diff: when no merge on HEAD's first-parent line holds the lane tip (it came in through another lane), _lane_merge diffs from the newest first-parent commit the tip holds, unbounded by the recorded base; replayed on T-3334 (merged into T-3333): 6 files, its own commits, in 0.2 s` → no findings [tree 760f929e3a01] (2026-11-09T10:04:59Z)
## Log
- 2026-11-09T09:53:56Z created
- 2026-11-09T09:58:50Z lane: ~/.claude/foreman.lanes/T-4062 on foreman/T-4062
- 2026-11-09T09:58:57Z planned: it has criteria and steps
- 2026-11-09T09:58:58Z set tier=S, status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_lane_land.py', 'CHANGELOG.md']
- 2026-11-09T09:59:11Z focused
- 2026-11-09T09:59:11Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-09T10:12:28Z done
- 2026-11-09T10:12:32Z committed 28a32278d (1 file)
- 2026-11-11T08:56:34Z lane removed: ~/.claude/foreman.lanes/T-4062
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3968 [FIX M, active, 3 steps] FIX: a merged lane's task closed from the main checkout is judged on the whole main diff…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-4026 [FIX S, done, 1 steps] FIX: a merged lane's close counts the build branch's changes merged into the lane as its… — lesson: a branch that merges its target in carr…
- decision 2026-11-02: [costly] Release 1.2.51: its push step conflicted because fm ship cherry-picks left foreman/build and main with diverged histories (merge base 2026-…
- similar finished tasks took 1–5 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Close fields
CHANGELOG: a lane merged into another lane before landing is judged on its own work: its close no longer asks about the build branch's files it caught up with (T-4062)
TITLE: a lane landed through another lane is judged on its own work (T-4062)
LESSON: a lane's recorded base is not its fork point; the build commit it holds is
NUMBERS: T-3334 (merged into T-3333's lane): 492 files read as its change before, 6 after (its own commits)
DOCS: none: cli._lane_merge's docstring
## Measurements
T-3334 (merged into T-3333's lane): 492 files read as its change before, 6 after (its own commits)
## Why not caught
T-4026's tests merged each lane straight into main; none merged a lane into another lane
## Lessons
- a lane's recorded base is not its fork point; the build commit it holds is
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_lane_land.py
