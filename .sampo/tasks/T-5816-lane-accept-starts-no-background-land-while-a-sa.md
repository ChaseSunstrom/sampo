---
id: T-5816
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T10:38:00Z
updated: 2026-11-22T11:27:46Z
builder_model: sonnet
base: 8898d9ed9391f0e0a55d71fb71ed34b842496af2
base_tree: 3660f7f0d5fd0e3204dfa72ae71f008772ccf0be
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T10:50:13Z
plan0_scope: []
builder_returned: 2026-11-22T10:53:21Z
pilot_for: 2026-11-22T10:53:21Z
reviewed_tip: 3ca182297b2036b81b91b2c0fbb43b1ff65a9b84
accepted_at: 1795344841.2
lane_stop: merged 2026-11-22T11:27:21Z
verified: strong
---
# lane accept starts no background land while a sampo lane merge runs
## Raw request
> lane accept starts no background land while a sampo lane merge runs
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an accept while a lane merge holds the train lock queues the lane and starts no land, saying the merge is running — verify with `python3 plugin/tests/run.py test_lane_land -k accept_during_merge`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: a running lane merge (train lock held by merge) and an accept that today starts a land
2. [x] In the accept's land auto-start: skip when a lane merge or train holds the train lock, print why
## Resume here
## Docs impact
none: no doc names the accept's land start beyond what the map already says
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → ✗ exit 1 · Ran 1 tests in 14.7s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 1s; cpu 5.0 s) / FAILED (1 classes: test_lane_land.AcceptDuringMerge) [ran] [tree 749523b53a2a] [world c30dcdb9a4] (2026-11-22T10:51:18Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → ✗ exit 1 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 1s; cpu 1.4 s) / FAILED (1 classes: test_lane_land.AcceptDuringMerge) [ran] [tree 3a73316ea118] [world c30dcdb9a4] (2026-11-22T10:51:33Z)
- `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → ✗ exit 1 · Ran 1 tests in 8.0s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 1s; cpu 5.5 s) / FAILED (1 classes: test_lane_land.AcceptDuringMerge) (start tree + this task's tests) [ran] [tree 3a73316ea118] [world c30dcdb9a4] (2026-11-22T10:51:46Z)
- `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → ✗ exit 1 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 1s; cpu 1.4 s) / FAILED (1 classes: test_lane_land.AcceptDuringMerge) [ran] [tree 3a73316ea118] [world c30dcdb9a4] (2026-11-22T10:51:46Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 1s; cpu 1.5 s) / OK [ran] [tree a61325a4bc9e] [world c30dcdb9a4] (2026-11-22T10:51:57Z)
- `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → ✗ exit 1 · Ran 1 tests in 8.3s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 1s; cpu 5.6 s) / FAILED (1 classes: test_lane_land.AcceptDuringMerge) (start tree + this task's tests) [ran] [tree a61325a4bc9e] [world c30dcdb9a4] (2026-11-22T10:52:10Z)
- `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 1s; cpu 1.5 s) / OK [ran] [tree a61325a4bc9e] [world c30dcdb9a4] (2026-11-22T10:52:10Z)
- (audit intent) `read _queue and accept; accept_during_merge green, prove red to green` → pass: an accept while a lane merge holds the train lock queues the lane and starts no land [tree a61325a4bc9e] (2026-11-22T10:53:59Z)
- (audit adversary) `checked a hand close holding the lock` → pass: train_live excludes it, so an accept during a close still starts the land [tree a61325a4bc9e] (2026-11-22T10:53:59Z)
- (audit edge) `checked the lock released` → pass: the same accept starts a land [tree a61325a4bc9e] (2026-11-22T10:53:59Z)
- (audit operator) `read the message` → pass: says a lane merge is running and the lane waits for the next land [tree a61325a4bc9e] (2026-11-22T10:54:00Z)
- (audit maintainer) `checked other _queue callers` → pass: they ignore the return; non-blocking probe adds no wait [tree a61325a4bc9e] (2026-11-22T10:54:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k accept_during_merge` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: AcceptDuringMerge 0s; cpu 1.3 s) / OK [ran] [tree 42671cc79cdb] [world c30dcdb9a4] (2026-11-22T11:27:31Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ca182297)` → as recorded before the merge, after lane tip 3ca182297 [tree 42671cc79cdb] (2026-11-22T11:27:31Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ca182297)` → as recorded before the merge, after lane tip 3ca182297 [tree 42671cc79cdb] (2026-11-22T11:27:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ca182297)` → as recorded before the merge, after lane tip 3ca182297 [tree 42671cc79cdb] (2026-11-22T11:27:31Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ca182297)` → as recorded before the merge, after lane tip 3ca182297 [tree 42671cc79cdb] (2026-11-22T11:27:31Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ca182297)` → as recorded before the merge, after lane tip 3ca182297 [tree 42671cc79cdb] (2026-11-22T11:27:31Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ca182297)` → as recorded before the merge, after lane tip 3ca182297 [tree 42671cc79cdb] (2026-11-22T11:27:31Z)
## Log
- 2026-11-22T10:38:00Z created
- 2026-11-22T10:38:02Z set priority=urgent
- 2026-11-22T10:49:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5816.builder.md
- 2026-11-22T10:50:13Z focused
- 2026-11-22T10:50:13Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T10:53:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T11:27:21Z merged worktree-agent-ad8fabd9547c7b092 in merge train
- 2026-11-22T11:27:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:27:38Z done
- 2026-11-22T11:27:38Z land: close commit pending
- 2026-11-22T11:27:45Z committed 9edb200c5 (1 file)
- 2026-11-22T11:27:46Z land: close committed
- 2026-11-22T11:27:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad8fabd9547c7b092
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5527 [FIX S, done, 3 steps] Sampo lane land runs at nice 0 (pid 2243961 on 2026-11-21), so each close's criteria… — lesson: Lower a long background verb's own niceness…
- T-5733 [FIX M, active, 2 steps] Only one land runs: every `sampo lane land` / `fm lane land` path, close sweep included,…
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- decision 2026-11-17: Lifted the hold on new builder lanes: load fell from 14-19 to about 7 and no builder was working, so T-4404 (lane accept restart) starts in a builde…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: sampo lane accept now queues the lane and starts no background land while a sampo lane merge holds the train lock, saying the merge is running, instead of a land that was refused at once (T-5816).
TITLE: Accept starts no land while a lane merge runs (T-5816)
LESSON: Before spawning a detached process that needs a lock, probe the lock: a spawn that will be refused only leaves a failed line in a log.
NUMBERS: none: a one-branch guard in train._queue
DOCS: none: no doc names the accept's land start beyond what the map already says
WHY-NOT-CAUGHT: none: the accept tests mocked the land start and never held the train lock
## Measurements
none: a one-branch guard in train._queue
## Why not caught
none: the accept tests mocked the land start and never held the train lock
## Lessons
- Before spawning a detached process that needs a lock, probe the lock: a spawn that will be refused only leaves a failed line in a log.
## Plan gaps
- failed first: step 1 Red test: a running lane merge (train lock held by merge) and an accept that today starts a land
- failed first: step 2 In the accept's land auto-start: skip when a lane merge or train holds the train lock, print why
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/train.py
