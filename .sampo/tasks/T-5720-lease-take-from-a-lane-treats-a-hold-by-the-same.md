---
id: T-5720
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T06:49:03Z
updated: 2026-11-22T20:30:14Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-22T06:49:38Z
plan0_scope: []
builder_returned: 2026-11-22T07:00:15Z
review_tree: aac8fcc42c66
reviewed_tip: 5473d74979adb9ad035c2c0cefccdaccb9b90756
accepted_at: 1795331197.5
lane_stop: merged 2026-11-22T08:00:13Z
ptier: small
ptier_why: claimed S
verified: strong
unproven: [docs]
---
# Lease take from a lane treats a hold by the same parent session for another task as advisory, like lane pre-claims (T-3283): parallel builders share the lead's session id, so T-5591, T-5709 and T-5712 each stalled on sibling-lane holds
## Raw request
> Lease take from a lane treats a hold by the same parent session for another task as advisory, like lane pre-claims (T-3283): parallel builders share the lead's session id, so T-5591, T-5709 and T-5712 each stalled on sibling-lane holds
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a take from a lane over a sibling lane's hold (same session, other task) notes it and takes the lease; a hold by another session still refuses — verify with `python3 plugin/tests/run.py test_claims`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] in bus.py lease take (around :757), move hits where p.lane and v['session']==me and v.get('task') != act.id to the advisory list with a 'sibling lane' note; test both cases in test_claims
## Resume here
<!-- auto -->
- 2026-11-22T06:59:36Z steps 1/1 done
- git: worktree-agent-abacfbd425a853e30; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/bus.py, docs/map/ops-1.md
## Docs impact
docs/map/ops-1.md (the lease line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_claims -k sibling` → ✗ exit 1 · Ran 1 tests in 8.5s (1 jobs, 16 at a time; slowest: Claims 1s; cpu 5.0 s) / FAILED (1 classes: test_claims.Claims) [ran] [tree d73e8a66e2ae] [world c30dcdb9a4] (2026-11-22T06:51:39Z)
- (step 1) `python3 plugin/tests/run.py test_claims -k sibling` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: Claims 1s; cpu 1.6 s) / OK [ran] [tree beddc5868cf9] [world c30dcdb9a4] (2026-11-22T06:54:04Z)
- (ac 1) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 26 tests in 41.1s (17 jobs, 16 at a time; slowest: ClaimsReview 7s, Stop 3s, Claims.test_a_file_named_drop_keeps_another_tasks_leases_in_the_same_session 2s; cpu 23.3 s; waited 20 s of 41 s wall for a slot (49%), 150 s summed over jobs); 15 more green in the cache / OK [ran] [tree beddc5868cf9] [world c30dcdb9a4] (2026-11-22T06:54:50Z)
- (ac 1) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 26 tests in 116.9s (23 jobs, 16 at a time; slowest: Stop 3s, Claims.test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease 1s, Claims.test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases 1s; cpu 25.4 s; waited 101 s of 117 s wall for a slot (86%), 763 s summed over jobs); 15 more green in the cache / OK [ran] [tree 6e2fe66d5eb5] [world c30dcdb9a4] (2026-11-22T06:57:01Z)
- `python3 plugin/tests/run.py test_claims -k sibling` → ✗ exit 1 · Ran 1 tests in 16.2s (1 jobs, 16 at a time; slowest: Claims 1s; cpu 5.6 s) / FAILED (1 classes: test_claims.Claims) (start tree + this task's tests) [ran] [tree aac8fcc42c66] [world c30dcdb9a4] (2026-11-22T06:59:30Z)
- `python3 plugin/tests/run.py test_claims -k sibling` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: Claims 1s; cpu 1.6 s) / OK [ran] [tree aac8fcc42c66] [world c30dcdb9a4] (2026-11-22T06:59:30Z)
- (audit intent) `read the lease rule against the brief` → a lane take over a same-session hold of another task is noted and taken [tree aac8fcc42c66] (2026-11-22T07:06:35Z)
- (audit adversary) `checked cross-session override` → a different session still refuses; the taken lease stays non-advisory against other sessions [tree aac8fcc42c66] (2026-11-22T07:06:36Z)
- (audit edge) `checked main checkout` → main still refuses (p.lane falsy); residual: the test covers a main-checkout holder, add a lane-to-lane test [tree aac8fcc42c66] (2026-11-22T07:06:36Z)
- (audit operator) `read the stderr note` → names the sibling hold it overlaps [tree aac8fcc42c66] (2026-11-22T07:06:36Z)
- (audit maintainer) `read sibling()` → residuals: id-less callers share 'user', so require a real session id; partition computed twice [tree aac8fcc42c66] (2026-11-22T07:06:36Z)
- (ac 1) `python3 plugin/tests/run.py test_claims` → ✗ exit 1 · Ran 41 tests in 25.6s (21 jobs, 16 at a time; slowest: ClaimsReview 3s, Take 2s, Claims.test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases 1s; cpu 24.4 s; waited 8 s of 26 s wall for a slot (30%), 98 s summed over jobs) / FAILED (1 classes: test_claims.Claims.test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease) [ran] [tree fc782be8f86e] [world c30dcdb9a4] (2026-11-22T08:04:37Z)
- (ac 1) `python3 plugin/tests/run.py test_claims` → ✗ exit 1 · Ran 41 tests in 31.8s (21 jobs, 16 at a time; slowest: ClaimsReview 4s, Take 3s, Claims.test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease 3s; cpu 38.7 s) / FAILED (1 classes: test_claims.Claims.test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease) [ran] [tree 33efb5739965] [world c30dcdb9a4] (2026-11-22T12:05:59Z)
- (ac 1) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 41 tests in 30.1s (6 jobs, 16 at a time; slowest: Claims 8s, ClaimsReview 3s, Stop 2s; cpu 31.5 s) / OK [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:47:15Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5473d7497)` → as recorded before the merge, after lane tip 5473d7497 [tree 3f96dd53ea08] (2026-11-22T18:47:15Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5473d7497)` → as recorded before the merge, after lane tip 5473d7497 [tree 3f96dd53ea08] (2026-11-22T18:47:15Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5473d7497)` → as recorded before the merge, after lane tip 5473d7497 [tree 3f96dd53ea08] (2026-11-22T18:47:15Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5473d7497)` → as recorded before the merge, after lane tip 5473d7497 [tree 3f96dd53ea08] (2026-11-22T18:47:15Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5473d7497)` → as recorded before the merge, after lane tip 5473d7497 [tree 3f96dd53ea08] (2026-11-22T18:47:15Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5473d7497)` → as recorded before the merge, after lane tip 5473d7497 [tree 3f96dd53ea08] (2026-11-22T18:47:15Z)
## Log
- 2026-11-22T06:49:03Z created
- 2026-11-22T06:49:19Z set priority=urgent
- 2026-11-22T06:49:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5720.builder.md
- 2026-11-22T06:49:38Z focused
- 2026-11-22T06:49:38Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-22T07:00:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:13Z merged worktree-agent-abacfbd425a853e30 in merge train
- 2026-11-22T08:04:37Z land: close refused: T-5720 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_claims → ✗ exit 1 · Ran 41 tests in 25.6s (21 jobs, 16 at a time; slowest: ClaimsReview 3s, Take 2s, Claims.test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases 1s; cpu 24.4 s; waited 8 s of 26 s wall for a slot (30%), 98 s summed over jobs) / FAILED (1 classes: test_claims.Claims.test_a_lane_tak… @ e8ca8c3d9dbd 5473d7497 eb8fbd5683e8
- 2026-11-22T12:05:59Z land: close refused: T-5720 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_claims → ✗ exit 1 · Ran 41 tests in 31.8s (21 jobs, 16 at a time; slowest: ClaimsReview 4s, Take 3s, Claims.test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease 3s; cpu 38.7 s) / FAILED (1 classes: test_claims.Claims.test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease); test_cla… @ b5ede9fe051d 5473d7497 5af88468e98d
- 2026-11-22T18:47:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:47:44Z done
- 2026-11-22T18:47:44Z land: close commit pending
- 2026-11-22T20:30:12Z committed 246d64776 (1 file)
- 2026-11-22T20:30:14Z land: close committed
- 2026-11-22T20:30:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abacfbd425a853e30
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3283 [FIX S, done, 2 steps] A builder's lease take isn't refused by another lane's brief pre-claim (advisory since T-1138 for edits, still refusing in fm lease take) —…
- wrong turn 2026-11-05: "Merge T-3283: A builder's lease take isn't refused by another lane's brief pre-claim (advisory since T-1138 for edits, still refusing in fm lease…
- T-5519 [FIX S, active, 3 steps] FIX: a builder's whole-module lease (lanes.py::*, cli.py::*) blocks every other builder…
- decision 2026-11-17: Hold new builder lanes until the lane-check pile drains: 13 lanes wait on affected checks, 5 cut off at 1200 s, on this session's 8-CPU share with t…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: Lease take from a builder lane notes a sibling lane's hold of its session and takes the lease, as a lane pre-claim is taken (T-5720).
TITLE: Lease take from a builder lane takes a sibling lane's hold (T-5720)
LESSON: A builder lane shares its parent's session id, so a session-level refusal rule must treat another task's hold in a sibling lane as advisory, the way a pre-claim already is.
NUMBERS: none: the change alters one refusal path and has no performance metric.
DOCS: docs/map/ops-1.md (the lease line)
## Measurements
none: the change alters one refusal path and has no performance metric.
## Lessons
- A builder lane shares its parent's session id, so a session-level refusal rule must treat another task's hold in a sibling lane as advisory, the way a pre-claim already is.
## Plan gaps
- failed first: step 1 in bus.py lease take (around :757), move hits where p.lane and v['session']==me and v.get('task') !…
## Files touched
- plugin/tests/test_claims.py
- plugin/lib/sampo/bus.py
- docs/map/ops-1.md
