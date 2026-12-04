---
id: T-5933
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T18:59:33Z
updated: 2026-11-22T20:00:53Z
asked: derived
builder_model: sonnet
base: 0fd41193262095e2e08b3171197f1dcc99a23c73
base_tree: a42f1fde24f3b033e656ebee6eef248fb2fc7386
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-22T19:01:10Z
plan0_scope: []
pilot_for: 2026-11-22T19:08:01Z
review_tree: e05b84b036f9
builder_returned: 2026-11-22T19:08:01Z
reviewed_tip: 6cf12621fe02b1fa78df34f3e45ca92597e009f4
ptier: small
ptier_why: claimed S
accepted_at: 1795375136.8
lane_stop: merged 2026-11-22T19:37:09Z
verified: strong
---
# Lane recover is refused by the land-backlog bar (21 finished lanes wait > 16), but…
## Raw request
> lane recover is refused by the land-backlog bar (21 finished lanes wait > 16), but recovering a parked lane is finishing work, not starting new: exempt recover/resume of a lane that already has a branch from the backlog hold (sampo do sweep-lanes refused T-5771 at 12:57)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane recover ID of a parked lane is not refused by the land-backlog bar or the unmerged cap; a brand-new lane still is — verify with `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: with 21 finished lanes waiting, recover of a parked lane briefs; a new brief is still refused; then exempt recovery in builder_brief's backlog and unmerged-cap checks
## Resume here
## Docs impact
none: the refusal text is unchanged and no doc names the recovery exemption
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 6.1s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 5.1 s) / FAILED (1 classes: test_lanes.RecoverPastBacklog) [ran] [tree a7dfbf984bda] [world c30dcdb9a4] (2026-11-22T19:01:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog 2>&1 | tail -15` → ✗ exit 1 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.7 s) / FAILED (1 classes: test_lanes.RecoverPastBacklog) [ran] [tree 0dfeb762ae24] [world c30dcdb9a4] (2026-11-22T19:02:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog 2>&1 | tail -6` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.7 s) / OK [ran] [tree e05b84b036f9] [world c30dcdb9a4] (2026-11-22T19:02:16Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog 2>&1 | tail -6` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.7 s) / OK [ran] [tree e05b84b036f9] [world c30dcdb9a4] (2026-11-22T19:02:16Z)
- `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog` → ✗ exit 1 · Ran 2 tests in 6.3s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 5.5 s) / FAILED (1 classes: test_lanes.RecoverPastBacklog) (start tree + this task's tests) [ran] [tree e05b84b036f9] [world c30dcdb9a4] (2026-11-22T19:02:31Z)
- `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.6 s) / OK [ran] [tree e05b84b036f9] [world c30dcdb9a4] (2026-11-22T19:02:31Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.6 s) / OK [ran] [tree e05b84b036f9] [world c30dcdb9a4] (2026-11-22T19:02:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.6 s) / OK [ran] [tree e05b84b036f9] [world c30dcdb9a4] (2026-11-22T19:02:38Z)
- (audit intent) `sampo:fm-reviewer a91cf8d510548f931` → approve with nits, 2 findings [tree e05b84b036f9] (2026-11-22T19:06:36Z)
- (audit adversary) `sampo:fm-reviewer a91cf8d510548f931` → approve with nits, 0 findings [tree e05b84b036f9] (2026-11-22T19:06:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.7 s) / OK [ran] [tree c7b1289a9a4c] [world c30dcdb9a4] (2026-11-22T19:07:50Z)
- (audit intent) `fm-reviewer haiku read of c10dd2c69 + delta 6cf12621f` → approve with nits; recover_all exempting every stopped lane and the UNMERGED_MAX exemption are deliberate (docstring says so) [tree c7b1289a9a4c] (2026-11-22T19:08:10Z)
- (audit adversary) `fm-reviewer haiku: resume --force on a merged lane's leftover branch` → fixed in 6cf12621f: exemption requires the branch not merged into HEAD; test added [tree c7b1289a9a4c] (2026-11-22T19:08:11Z)
- (audit self) `read the diff and both rounds' tests` → ok: fails closed for branchless and merged lanes; the no-assert test now asserts the brief [tree c7b1289a9a4c] (2026-11-22T19:08:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RecoverPastBacklog` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: RecoverPastBacklog 1s; cpu 1.7 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:40:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6cf12621f)` → as recorded before the merge, after lane tip 6cf12621f [tree 87ee164b5c68] (2026-11-22T19:40:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6cf12621f)` → as recorded before the merge, after lane tip 6cf12621f [tree 87ee164b5c68] (2026-11-22T19:40:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6cf12621f)` → as recorded before the merge, after lane tip 6cf12621f [tree 87ee164b5c68] (2026-11-22T19:40:00Z)
## Log
- 2026-11-22T18:59:33Z created
- 2026-11-22T19:00:30Z set priority=urgent
- 2026-11-22T19:00:39Z planned: it has criteria and steps
- 2026-11-22T19:00:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5933.builder.md
- 2026-11-22T19:01:10Z focused
- 2026-11-22T19:01:10Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-22T19:03:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:08:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:37:09Z merged worktree-agent-aab02562ae3db5f39 in merge train
- 2026-11-22T19:40:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:40:09Z done
- 2026-11-22T19:40:09Z land: close commit pending
- 2026-11-22T20:00:50Z committed 7e78e1d59 (1 file)
- 2026-11-22T20:00:52Z land: close committed
- 2026-11-22T20:00:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aab02562ae3db5f39
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5851 [FIX S, planned, 2 steps] sampo lane recover's re-brief passes the land backlog gates: a recovered lane is already counted, and today recover removes the worktree…
- T-5471 [FIX S, done, 2 steps] Lanes parked on a conflict no longer count toward the unmerged and land-backlog caps that refuse a new brief, so their own rebuilds and oth…
- T-5765 [FIX M, done, 2 steps] `sampo lane recover ID` refuses a lane the land parked for a merge conflict whose… — lesson: builder_proc names the launching session, whic…
- decision 2026-11-22: Session restart deferred to a natural lull; the night wave launched first
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: sampo lane recover and resume of a lane that already has its branch are no longer refused by the land-backlog bar or the unmerged cap, so 21 waiting lanes can't hold a recovery; a new lane is still held (T-5933).
TITLE: Recovering a lane is finishing work: it passes the land backlog and unmerged caps (T-5933)
LESSON: a gate meant to make finishing beat starting must not count a lane that is already started as a start.
NUMBERS: none: a refusal's exemption, no metric
DOCS: none: the refusal text is unchanged and no doc names the recovery exemption
LENSES: cost: two list checks per brief x few calls x ~100 agents, none; error: fails closed, a lane with no kept branch (resume_branch None) is still held; races: the waiting list is read once per brief, as before; test: RecoverPastBacklog.test_recover_of_a_parked_lane_is_not_held_by_the_backlog_but_a_new_lane_is; input: no new untrusted text or paths
## Measurements
none: a refusal's exemption, no metric
## Lessons
- a gate meant to make finishing beat starting must not count a lane that is already started as a start.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
