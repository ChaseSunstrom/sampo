---
id: T-8833
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-30T13:33:38Z
updated: 2026-11-30T19:23:55Z
asked: derived
base: 4aa66cab9962aed3c3e4fffe02092ebb77c1ef36
base_tree: 61a18fced8f95e25b7809761757ddf7c51a84cd5
reviewed_tip: a34ae5266cb99893ca1a69dbc67c61f1849d2b77
ptier: small
ptier_why: claimed S
accepted_tip: a34ae5266cb99893ca1a69dbc67c61f1849d2b77
accepted_at: 1796045957.5
lane_stop: merged 2026-11-30T14:17:32Z
verified: strong
---
# FIX: the queue runner takes back a lane the land holds: resume_cause's pilot causes ignore a later accept at the same tip
## Raw request
> FIX: the queue runner takes back a lane the land holds: resume_cause's pilot causes ignore a later accept at the same tip
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane accepted at the tip the pilot asked changes on, or left at its dead end, is not taken back; a land park after the accept still is — verify with `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: resume_cause returns '' for a lane whose accepted_tip equals its head and pilot_tip; still returns the park cause for a parked lane
2. [x] resume_cause: the pilot causes (dead end, changes asked, resolve cap) yield to an accept at the current head (the land owns the lane)
## Resume here
## Docs impact
## Verification evidence
- (audit edge) `ran the new test against: accept at head with a relay hand-back, a dead end and a resolve cap (all held); a land park on an accepted lane; an accept of an older tip; an accept with no accepted_at` → all held except the park, the moved tip and the voided accept, which still resume; the red before the fix was the hand-back resuming; test_serve -k Resume and -k Orphan green (31); the full test_serve's one red PlanGate is trunk's (red in the main checkout too, filed T-8541) [tree dfe56b15e2c4] (2026-11-30T13:39:14Z)
- (audit intent) `read resume_cause against the T-6650 incident (accepted_tip == pilot_tip == head, the runner took it back mid-train)` → the land-park branch still runs first, so a park after the accept resumes; every other cause yields to an accept at the current head, matching serve.py's off-path rule where an ask at the accepted tip is no fresh round [tree dfe56b15e2c4] (2026-11-30T13:39:15Z)
- `python3 plugin/tests/run.py test_serve -k accept_at_the_head` → ✗ exit 1 · Ran 1 tests in 10.2s (1 jobs, 16 at a time; slowest: ResumeCauseChanges 0s; cpu 6.6 s) / FAILED (1 classes: test_serve.ResumeCauseChanges) (start tree + this task's tests) [ran] [tree dfe56b15e2c4] [world c30dcdb9a4] (2026-11-30T13:39:34Z)
- `python3 plugin/tests/run.py test_serve -k accept_at_the_head` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ResumeCauseChanges 1s; cpu 1.7 s) / OK · ran in lane ../foreman.lanes/T-8833 [ran] [tree dfe56b15e2c4] [world c30dcdb9a4] (2026-11-30T13:39:34Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 16 at a time; slowest: ResumeCauseChanges 1s; cpu 2.1 s) / OK [ran] [tree d0e8e561bb31] [world c30dcdb9a4] (2026-11-30T14:17:46Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 16 at a time; slowest: ResumeCauseChanges 1s; cpu 2.1 s) / OK [ran] [tree d0e8e561bb31] [world c30dcdb9a4] (2026-11-30T14:17:46Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ResumeCauseChanges` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 16 at a time; slowest: ResumeCauseChanges 1s; cpu 2.1 s) / OK [ran] [tree d0e8e561bb31] [world c30dcdb9a4] (2026-11-30T14:17:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a34ae5266c)` → as recorded before the merge, after lane tip a34ae5266c [tree d0e8e561bb31] (2026-11-30T14:17:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a34ae5266c)` → as recorded before the merge, after lane tip a34ae5266c [tree d0e8e561bb31] (2026-11-30T14:17:46Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a34ae5266c)` → as recorded before the merge, after lane tip a34ae5266c [tree d0e8e561bb31] (2026-11-30T14:17:46Z)
## Log
- 2026-11-30T13:33:38Z created
- 2026-11-30T13:33:44Z lane: ~/.claude/foreman.lanes/T-8833 on foreman/T-8833
- 2026-11-30T13:37:28Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_serve.py']
- 2026-11-30T14:17:32Z merged foreman/T-8833 in merge train
- 2026-11-30T14:17:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T14:17:53Z done
- 2026-11-30T14:17:53Z land: close commit pending
- 2026-11-30T14:18:08Z committed 0d30c30218 (1 file)
- 2026-11-30T14:18:09Z land: close committed
- 2026-11-30T19:23:55Z lane removed: ~/.claude/foreman.lanes/T-8833
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_serve.py
