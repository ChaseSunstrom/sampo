---
id: T-4069
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_prove_lane.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-09T10:16:58Z
updated: 2026-11-09T16:25:51Z
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-09T10:17:17Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_prove_lane.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:19:14Z
lane_verified: 19376b76eb589e2c61d4eec0a8f0139f1a437237
---
# FIX: a lane task whose focus kept no start point gets it recorded late at the lane's HEAD, so prove carries no test file onto the start tree (T-4056, T-4058 both had to hand-record red→green); record the lane's fork point from the main checkout instead
## Raw request
> FIX: a lane task whose focus kept no start point gets it recorded late at the lane's HEAD, so prove carries no test file onto the start tree (T-4056, T-4058 both had to hand-record red→green); record the lane's fork point from the main checkout instead

Also asked (T-3844, done here):
> sampo task prove in a lane made by sampo lane new reports 'start tree + 0 test file(s)' and passes on the start tree for a test that was red before the fix (T-3841, T-3842 on 2026-11-08), so every FIX from a main-session lane needs a hand-written Regression test section
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] evidence recorded in a lane for a task with no start point records the merge-base of the lane and the main checkout, so the task's own commits are its diff — verify with `python3 plugin/tests/run.py test_prove_lane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_prove_lane: a lane task with no base, two commits, then evidence: base is the fork point
2. [x] fix: cli task evidence's late base reads the fork point in a lane
## Resume here
## Docs impact
none: cli._late_base's docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 0 tests in 0.8s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 4 more green in the cache / OK [ran] [tree 18e38dd0f6b4] [world 3c28630d6b] (2026-11-09T10:18:14Z)
- (step 2) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 0 tests in 0.8s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 4 more green in the cache / OK [ran] [tree 18e38dd0f6b4] [world 3c28630d6b] (2026-11-09T10:18:15Z)
- (ac 1) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: ProveLane 1s; cpu 2.3 s) / OK [ran] [tree 18e38dd0f6b4] [world 3c28630d6b] (2026-11-09T10:18:18Z)
- `python3 plugin/tests/run.py test_prove_lane` → ✗ exit 1 · Ran 4 tests in 3.3s (1 jobs, 16 at a time; slowest: ProveLane 1s; cpu 3.0 s) / FAILED (1 classes: test_prove_lane.ProveLane) (start tree + this task's tests) [ran] [tree 18e38dd0f6b4] [world 3c28630d6b] (2026-11-09T10:18:23Z)
- `python3 plugin/tests/run.py test_prove_lane` → exit 0 · Ran 0 tests in 0.8s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 4 more green in the cache / OK [ran] [tree 18e38dd0f6b4] [world 3c28630d6b] (2026-11-09T10:18:23Z)
- (ac 1) `python3 plugin/tests/run.py test_prove_lane` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T10:18:23Z [ran] [tree 18e38dd0f6b4] [world 3c28630d6b] (2026-11-09T10:18:25Z)
- (audit edge) `self: read the diff: task evidence's late start point comes from _late_base: in a linked worktree, the merge-base of its HEAD with the main checkout's HEAD; outside a lane, or when git can't tell, HEAD as before (T-2334); a task with a start point, or closed, is untouched` → a lane whose branch is already merged into the main checkout: the merge-base is the lane HEAD, as before; a main checkout (no .git file) never takes the lane path; a git timeout reads empty and falls back to HEAD [tree 18e38dd0f6b4] (2026-11-09T10:18:25Z)
- (audit self) `self: read the diff: task evidence's late start point comes from _late_base: in a linked worktree, the merge-base of its HEAD with the main checkout's HEAD; outside a lane, or when git can't tell, HEAD as before (T-2334); a task with a start point, or closed, is untouched` → no findings [tree 18e38dd0f6b4] (2026-11-09T10:18:25Z)
## Log
- 2026-11-09T10:16:58Z created
- 2026-11-09T10:17:05Z set status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_prove_lane.py', 'CHANGELOG.md']
- 2026-11-09T10:17:06Z lane: ~/.claude/foreman.lanes/T-4069 on foreman/T-4069
- 2026-11-09T10:17:17Z focused
- 2026-11-09T10:17:17Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-09T10:24:20Z done
- 2026-11-09T10:24:28Z committed 3e057daf0 (1 file)
- 2026-11-09T16:01:31Z includes T-3844: sampo task prove in a lane made by sampo lane new reports 'start tree + 0 test file(s)' and passes on the start tree for a test that was red before the fix (T-3841, T-3842 on 2026-11-08), so every FIX from a main-session lane needs a hand-written Regression test section
- 2026-11-09T16:19:14Z merged foreman/T-4069 in merge train
- 2026-11-09T16:19:17Z lane removed: ~/.claude/foreman.lanes/T-4069
- 2026-11-09T16:25:51Z verified: the full suite is green on d94739fbc, which contains 19376b76e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3107 [FIX S, done, 2 steps] sampo task prove accepts a regression test that already existed: with no changed test file it runs the check on the start tree as it was an…
- T-3940 [FIX S, done, 3 steps] Sampo task prove ignores a task's lane: before the merge it runs on the main checkout… — lesson: a command that tests "the current tree" mu…
- T-3958 [FEATURE M, planned, 4 steps] sampo lane start ID and check --evidence --all-steps collapse the two top routines
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Close fields
CHANGELOG: a lane task whose focus kept no start point gets its lane's fork point when evidence records it late, not the lane's HEAD, so sampo task prove carries the task's tests onto the start tree (T-4069)
TITLE: a lane task's late start point is its fork (T-4069)
LESSON: a fallback start point must be where the work began, not where it is now; HEAD after the fix hides the fix
NUMBERS: T-4056 and T-4058 each proved '+ 0 test file(s)' and needed red→green recorded by hand
DOCS: none: cli._late_base's docstring
## Measurements
T-4056 and T-4058 each proved '+ 0 test file(s)' and needed red→green recorded by hand
## Why not caught
test_prove_lane always focused its task, so a start point recorded late was never proved in a lane; the new test drops it
## Lessons
- a fallback start point must be where the work began, not where it is now; HEAD after the fix hides the fix
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_prove_lane.py
