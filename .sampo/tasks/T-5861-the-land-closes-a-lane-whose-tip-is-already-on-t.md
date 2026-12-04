---
id: T-5861
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T14:41:36Z
updated: 2026-11-29T09:58:39Z
asked: derived
builder_model: sonnet
base: 66ec37838a5e53f1e01ecef7140cf6d570317061
base_tree: 60bddebcedd3d821ee64ffead931f43203697a09
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T14:43:20Z
plan0_scope: []
builder_returned: 2026-11-22T14:51:26Z
pilot_for: 2026-11-22T14:51:26Z
reviewed_tip: 98ca53fa6fd68148d93c3f34348828a837f6b249
ptier: small
ptier_why: claimed S
accepted_at: 1795359116.8
lane_stop: merged 2026-11-22T15:22:41Z
verified: strong
changes_asked: afc0ce21caf3538ec
changes_asked_at: 2026-11-29T09:58:39Z
changes_asked_tree: 10c5d2fe8010
---
# The land closes a lane whose tip is already on trunk (merged inside a stacked lane) instead of calling it still building
## Raw request
> The land closes a lane whose tip is already on trunk (merged inside a stacked lane) instead of calling it still building
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose recorded tip is an ancestor of main with no commits past it is closed by sampo lane land through the normal close path, and --first names it merged — verify with `python3 plugin/tests/run.py test_lane_land -k tip_on_trunk`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: a brief with a lane whose tip is on main, land --first says merged and the close runs
2. [x] train._first_state and the land's leftover close detect tip-on-main
## Resume here
## Docs impact
none: an internal land rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_land -k tip_on_trunk` → ✗ exit 1 · Ran 3 tests in 12.9s (3 jobs, 16 at a time; slowest: ParkLines.test_tip_on_trunk_is_not_said_of_a_fresh_lane_or_one_with_a_commit_past_it 2s, ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it 1s, ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too 1s; cpu 3.2 s; waited 8 s of 13 s wall for a slot (63%), 22 s summed over jobs) / FAILED (2 classes: test_lane_land.ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it, test_lane_land.ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too) [ran] [tree 60dfd2db1bac] [world c30dcdb9a4] (2026-11-22T14:44:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k tip_on_trunk 2>&1 | tail -30` → exit 0 · Ran 3 tests in 6.9s (3 jobs, 16 at a time; slowest: ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it 3s, ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too 2s, ParkLines.test_tip_on_trunk_is_not_said_of_a_fresh_lane_or_one_with_a_commit_past_it 1s; cpu 5.1 s) / OK [ran] [tree f0cb554b92a0] [world c30dcdb9a4] (2026-11-22T14:44:53Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k tip_on_trunk` → exit 0 · Ran 3 tests in 8.4s (3 jobs, 16 at a time; slowest: ParkLines.test_tip_on_trunk_is_not_said_of_a_fresh_lane_or_one_with_a_commit_past_it 1s, ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too 1s, ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it 1s; cpu 4.3 s) / OK [ran] [tree f0cb554b92a0] [world c30dcdb9a4] (2026-11-22T14:48:39Z)
- `python3 plugin/tests/run.py test_lane_land -k tip_on_trunk` → ✗ exit 1 · Ran 3 tests in 12.4s (3 jobs, 16 at a time; slowest: ParkLines.test_tip_on_trunk_is_not_said_of_a_fresh_lane_or_one_with_a_commit_past_it 3s, ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it 1s, ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too 1s; cpu 7.4 s) / FAILED (2 classes: test_lane_land.ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too, test_lane_land.ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it) (start tree + this task's tests) [ran] [tree f0cb554b92a0] [world c30dcdb9a4] (2026-11-22T14:49:07Z)
- `python3 plugin/tests/run.py test_lane_land -k tip_on_trunk` → exit 0 · Ran 3 tests in 9.5s (3 jobs, 16 at a time; slowest: ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too 3s, ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it 3s, ParkLines.test_tip_on_trunk_is_not_said_of_a_fresh_lane_or_one_with_a_commit_past_it 2s; cpu 5.0 s; waited 5 s of 9 s wall for a slot (53%), 8 s summed over jobs) / OK [ran] [tree f0cb554b92a0] [world c30dcdb9a4] (2026-11-22T14:49:07Z)
- (audit intent) `test_lane_land -k tip_on_trunk 3 OK (2 red before); task prove red then green; test_lane_land -k first -k merged 18 OK; test_left_out test_docs, test_run -k EnvClassified OK` → pass: a lane whose reviewed tip is on trunk with no commit past it (carried in a stacked lane's merge, as T-5715, T-5497 and T-3360 are) counts as merged: --first says so and the land's normal leftover close runs [tree f0cb554b92a0] (2026-11-22T14:51:55Z)
- (audit adversary) `checked a fresh lane (tip = base, on trunk) and a commit past the reviewed tip` → pass: reviewed_tip must equal the lane branch tip, so a fresh lane or a later commit is not called merged [tree f0cb554b92a0] (2026-11-22T14:51:55Z)
- (audit edge) `checked a zero-commit reviewed lane and a dirty tree` → pass: the close still checks audits, proof and close fields and refuses what is missing; the close path checks the lane folder; untested zero-commit case noted [tree f0cb554b92a0] (2026-11-22T14:51:55Z)
- (audit operator) `multiplied the git calls` → pass: one rev-parse and one merge-base per open lane per land [tree f0cb554b92a0] (2026-11-22T14:51:55Z)
- (audit maintainer) `read merged() in _land_trains` → pass: one predicate feeding both the leftover list and --first; no new verb [tree f0cb554b92a0] (2026-11-22T14:51:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k tip_on_trunk` → exit 0 · Ran 3 tests in 3.7s (3 jobs, 16 at a time; slowest: ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it 2s, ParkLines.test_tip_on_trunk_is_closed_by_a_plain_land_too 2s, ParkLines.test_tip_on_trunk_is_not_said_of_a_fresh_lane_or_one_with_a_commit_past_it 2s; cpu 4.8 s) / OK [ran] [tree 41d53b355d33] [world c30dcdb9a4] (2026-11-22T19:55:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 98ca53fa6)` → as recorded before the merge, after lane tip 98ca53fa6 [tree 41d53b355d33] (2026-11-22T19:55:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 98ca53fa6)` → as recorded before the merge, after lane tip 98ca53fa6 [tree 41d53b355d33] (2026-11-22T19:55:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 98ca53fa6)` → as recorded before the merge, after lane tip 98ca53fa6 [tree 41d53b355d33] (2026-11-22T19:55:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 98ca53fa6)` → as recorded before the merge, after lane tip 98ca53fa6 [tree 41d53b355d33] (2026-11-22T19:55:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 98ca53fa6)` → as recorded before the merge, after lane tip 98ca53fa6 [tree 41d53b355d33] (2026-11-22T19:55:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 98ca53fa6)` → as recorded before the merge, after lane tip 98ca53fa6 [tree 41d53b355d33] (2026-11-22T19:55:53Z)
## Log
- 2026-11-22T14:41:36Z created
- 2026-11-22T14:42:53Z set priority=urgent
- 2026-11-22T14:42:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5861.builder.md
- 2026-11-22T14:43:20Z focused
- 2026-11-22T14:43:20Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T14:51:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T15:22:41Z merged worktree-agent-abde557455fdf664f in merge train
- 2026-11-22T19:55:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:56:02Z done
- 2026-11-22T19:56:02Z land: close commit pending
- 2026-11-22T20:30:54Z committed db9be5f10 (1 file)
- 2026-11-22T20:30:55Z land: close committed
- 2026-11-22T20:30:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abde557455fdf664f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4603 [FIX M, done, 1 steps] Sampo lane land --merged treats a lane with no commit of its own (tip is an ancestor of… — lesson: A test that asks only whether a commit i…
- T-4540 [FIX M, done, 2 steps] FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile… — lesson: A lock that guards one writer is not a guard i…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
## Close fields
CHANGELOG: sampo lane land treats a lane whose reviewed tip is already on trunk (merged inside a stacked lane, no commit past it) as merged: --first says so and the normal close runs (T-5861).
TITLE: The land closes a lane whose tip is already on trunk (T-5861)
LESSON: merged is a fact about the commit graph, not only about a lane_stop the merge wrote; a lane carried in another lane's merge has no stop of its own.
NUMBERS: none: a state test in the land, no metric
DOCS: none: an internal land rule
WHY-NOT-CAUGHT: none: the stacked-merge shape had no land test; the new tip_on_trunk tests cover it
LENSES: cost: one git rev-parse plus one merge-base per open lane with a lane, once per land x ~100 agents, negligible; error: fails closed, a missing tip or reviewed_tip leaves the lane as before and the close refuses what lacks audits; races: a commit after the review changes the tip so it no longer equals reviewed_tip; test: test_lane_land ParkLines.test_first_tip_on_trunk_names_the_lane_merged_and_the_land_closes_it; input: reviewed_tip from the brief is only compared to a rev-parse result, never run
## Measurements
none: a state test in the land, no metric
## Why not caught
none: the stacked-merge shape had no land test; the new tip_on_trunk tests cover it
## Lessons
- merged is a fact about the commit graph, not only about a lane_stop the merge wrote; a lane carried in another lane's merge has no stop of its own.
## Plan gaps
- failed first: step 1 red test: a brief with a lane whose tip is on main, land --first says merged and the close runs
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/train.py
