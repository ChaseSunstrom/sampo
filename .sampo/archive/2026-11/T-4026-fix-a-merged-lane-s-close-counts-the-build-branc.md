---
id: T-4026
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T03:27:45Z
updated: 2026-11-09T04:51:12Z
base: 980336296966bf312809873c05726cbf6c800dbe
inferred_deps: [T-3968]
inferred_why: T-3968: named in its request
verified: strong
base_tree: e133b6f89949ef844e47a8ef4d118929c846a57e
lane_stop: merged 2026-11-09T04:48:14Z
lane_verified: ce048ca6f3dfeb22ac2253c3def33cbac4e6c947
---
# FIX: a merged lane's close counts the build branch's changes merged into the lane as its…
## Raw request
> FIX: a merged lane's close counts the build branch's changes merged into the lane as its own (T-3968 diffs base..tip, and a lane that merged foreman/build in carries all of it), so 40+ hand closes cite install.sh, the guard evals and other tasks' files as security-sensitive or out of scope; judge it on what its train merge brought (diff M^1..M)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a merged lane that merged the build branch in is judged only on what its merge brought to the build branch — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then _task_files diffs the merge that brought the lane in (its first parent to it)
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_land.Land.test_a_lane_that_merged_the_build_branch_in_is_judged_on_what_its_merge_brought` → ✗ exit 1 · Ran 1 tests in 10.0s (1 jobs, 16 at a time; slowest: Land 1s; cpu 3.6 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree 7c4db6a6eeb5] [world 3c28630d6b] (2026-11-09T03:28:11Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_lane_train test_left_out test_close_gates test_execution` → exit 0 · Ran 112 tests in 77.5s (15 jobs, 16 at a time; slowest: Land 32s, AffectedGate 31s, Train 22s; cpu 89.4 s); 4 more green in the cache / OK [ran] [tree 5ec07bb4be5c] [world 3c28630d6b] (2026-11-09T03:30:22Z)
- `python3 plugin/tests/run.py test_lane_land.Land.test_a_lane_that_merged_the_build_branch_in_is_judged_on_what_its_merge_brought` → ✗ exit 1 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: Land 0s; cpu 2.8 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree 5ec07bb4be5c] [world 3c28630d6b] (2026-11-09T03:30:54Z)
- `python3 plugin/tests/run.py test_lane_land.Land.test_a_lane_that_merged_the_build_branch_in_is_judged_on_what_its_merge_brought` → exit 0 · Ran 0 tests in 1.1s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 22 more green in the cache / OK [ran] [tree 5ec07bb4be5c] [world 3c28630d6b] (2026-11-09T03:30:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 29 more green in the cache / OK [ran] [tree 5ec07bb4be5c] [world 3c28630d6b] (2026-11-09T03:31:09Z)
- (audit edge) `self: read the diff: _lane_merge finds the oldest first-parent descendant of the lane tip on HEAD, and when its first parent lacks the tip, that commit is the merge that brought the lane in; files and diff are then M^1..M; a fast-forwarded lane keeps base..tip; checked on three real hand-close tasks (29 to 6, 323 to 1, 397 to 9 files)` → a lane fast-forwarded in (no merge of its own) keeps base..tip, the T-3968 test; a train merging lanes one after another gives each its own merge; a lane merged twice is judged on the first merge [tree 5ec07bb4be5c] (2026-11-09T03:31:09Z)
- (audit adversary) `self: read the diff: _lane_merge finds the oldest first-parent descendant of the lane tip on HEAD, and when its first parent lacks the tip, that commit is the merge that brought the lane in; files and diff are then M^1..M; a fast-forwarded lane keeps base..tip; checked on three real hand-close tasks (29 to 6, 323 to 1, 397 to 9 files)` → a narrower diff could hide risky code: the range is exactly what the merge changed on the build branch, which holds every line the lane brought, conflict resolutions included [tree 5ec07bb4be5c] (2026-11-09T03:31:09Z)
- (audit self) `self: read the diff: _lane_merge finds the oldest first-parent descendant of the lane tip on HEAD, and when its first parent lacks the tip, that commit is the merge that brought the lane in; files and diff are then M^1..M; a fast-forwarded lane keeps base..tip; checked on three real hand-close tasks (29 to 6, 323 to 1, 397 to 9 files)` → no findings [tree 5ec07bb4be5c] (2026-11-09T03:31:09Z)
## Log
- 2026-11-09T03:27:45Z created
- 2026-11-09T03:27:49Z lane: ~/.claude/foreman.lanes/T-4026 on foreman/T-4026
- 2026-11-09T03:28:00Z planned: it has criteria and steps
- 2026-11-09T03:28:11Z start point recorded late (no focus had kept one): its diff starts at afbe9be
- 2026-11-09T03:30:54Z numbers: files a hand close judges, base..tip then the train merge: T-3275 29 to 6, T-3190 323 to 1, T-3333 397 to 9 (~/.cache/claude-ops/lane-range.sh on the build branch)
- 2026-11-09T03:40:43Z done
- 2026-11-09T03:40:47Z committed eba7db872 (3 files)
- 2026-11-09T04:48:14Z merged foreman/T-4026 in merge train
- 2026-11-09T04:48:17Z lane removed: ~/.claude/foreman.lanes/T-4026
- 2026-11-09T04:51:12Z verified: the full suite is green on ce048ca6f, which contains ce048ca6f
## Follow-ups captured
## Close fields
CHANGELOG: a merged lane's close is judged on what its train merge brought to the build branch, not on the build branch's changes the lane merged into itself, so hand closes stop citing other tasks' files as security-sensitive or out of scope (T-4026).
## Lessons
- a branch that merges its target in carries the target's history: its own change is what its merge into the target changed, not base..tip
## Plan gaps
- failed first: step 1 failing test, then _task_files diffs the merge that brought the lane in (its first parent to it)
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_lane_land.py
