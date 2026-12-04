---
id: T-5873
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:49:50Z
updated: 2026-11-22T16:40:54Z
asked: derived
builder_model: sonnet
base: c364c771f27badc4143669b6f83408f9cc1fead5
base_tree: ba3dc8059e0bfe788df992d07a596d08a4c52a2d
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T15:51:24Z
plan0_scope: []
pilot_for: 2026-11-22T16:20:11Z
review_tree: 6c9fa818d9b0
lane_stop: merged 2026-11-22T16:38:11Z
builder_returned: 2026-11-22T16:20:11Z
reviewed_tip: a411d89a256342f6e927513e6e4ad04b64527ff5
ptier: small
ptier_why: claimed S
accepted_at: 1795364712.4
verified: strong
---
# Land restarts drop their queued closes: since 07:00 one close per train, 60 merged lanes left open (10 GB of worktrees)
## Raw request
> Land restarts drop their queued closes: since 07:00 one close per train, 60 merged lanes left open (10 GB of worktrees)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a land restarting on new code first runs its closer until idle or RESTART_CLOSE_S (proven closes waiting only for their commit first), then restarts; a new land queues every merged-and-open leftover on the closer before its first train, not only LEFT_PER_TRAIN after one — verify with `python3 plugin/tests/run.py test_lane_land -k RestartClose`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: a land whose train changed Sampo's code (restart) with 3 closes queued and 2 in later closes all 5 before it returns restart; today closer.stop() drops them (train.py:4087)
2. [x] _Closer.drain(budget): hold(False) is already done; wait until idle or budget, then stop; restart path calls it instead of stop()
3. [x] at land start (before the first train) to_close(every leftover); the closer runs beside the train, commits wait in later
4. [x] land.log line per restart: 'closed N before restart (M left for the next land)'
## Resume here
<!-- auto -->
- 2026-11-22T16:09:38Z steps 4/4 done
- git: worktree-agent-a24e22e725cfbbf44; 1 uncommitted: plugin/lib/sampo/train.py
- touched since last checkpoint: plugin/tests/test_lane_land.py, plugin/lib/sampo/train.py
## Docs impact
none: internal land behaviour; the new stderr line is the only user-visible text
## Verification evidence
- `python3 plugin/tests/run.py test_lane_land -k RestartClose --deadline 300` → ✗ exit 1 · Ran 5 tests in 100.3s (5 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_its_first_train 49s, Res … _before_its_first_train, test_lane_land.RestartClose.test_restart_close_a_restarting_land_closes_its_leftovers_and_says_how_many, test_lane_land.RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left, test_lane_land.RestartClose.test_restart_close_drain_puts_the_closes_waiting_only_for_their_commit_first, test_lane_land.RestartClose.test_restart_close_drain_runs_the_queued_closes_and_the_ones_waiting_for_their_commit) (start tree + this task's tests) [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:02:18Z)
- `python3 plugin/tests/run.py test_lane_land -k RestartClose --deadline 300` → exit 0 · Ran 5 tests in 43.0s (5 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_its_first_train 42s, RestartClose.test_restart_close_a_restarting_land_closes_its_leftovers_and_says_how_many 13s, RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left 1s; cpu 30.1 s) / OK [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:02:18Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k RestartClose --deadline 300` → exit 0 · Ran 5 tests in 52.1s (5 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_its_first_train 49s, RestartClose.test_restart_close_a_restarting_land_closes_its_leftovers_and_says_how_many 15s, RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left 1s; cpu 30.5 s; waited 20 s of 52 s wall for a slot (38%), 51 s summed over jobs) / OK [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:03:17Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k RestartClose_drain --deadline 300` → ✗ exit 1 · run.py: no test matches test_lane_land with -k RestartClose_drain; did you mean -k test_restart_close_drain_puts_the_closes_waiting_only_for_their_commit_first or -k test_restart_close_drain_runs_the_queued_closes_and_the_ones_waiting_for_their_commit or -k test_restart_close_drain_stops_at_its_budget_and_names_what_it_left? [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:03:19Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k restart_close_drain` → exit 0 · Ran 3 tests in 2.2s (3 jobs, 16 at a time; slowest: RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left 1s, RestartClose.test_restart_close_drain_runs_the_queued_closes_and_the_ones_waiting_for_their_commit 0s, RestartClose.test_restart_close_drain_puts_the_closes_waiting_only_for_their_commit_first 0s; cpu 1.7 s) / OK [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:03:26Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k new_land_queues_every` → exit 0 · Ran 1 tests in 39.1s (1 jobs, 16 at a time; slowest: RestartClose 37s; cpu 22.2 s) / OK [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:04:06Z)
- (step 4) `python3 plugin/tests/run.py test_lane_land -k says_how_many` → exit 0 · Ran 1 tests in 14.5s (1 jobs, 16 at a time; slowest: RestartClose 13s; cpu 8.9 s) / OK [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:04:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k RestartClose` → exit 0 · Ran 5 tests in 24.0s (5 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_its_first_train 22s, RestartClose.test_restart_close_a_restarting_land_closes_its_leftovers_and_says_how_many 10s, RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left 1s; cpu 23.5 s) / OK [ran] [tree 6c9fa818d9b0] [world c30dcdb9a4] (2026-11-22T16:04:47Z)
- `python3 plugin/tests/run.py test_lane_land -k RestartClose` → ✗ exit 1 · Ran 6 tests in 88.3s (6 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_its_first_train 28s, Rest … r_before_its_first_train, test_lane_land.RestartClose.test_restart_close_a_restarting_land_commits_the_closes_that_waited_for_the_train, test_lane_land.RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left, test_lane_land.RestartClose.test_restart_close_a_land_waits_only_for_a_commit_that_holds_the_lock, test_lane_land.RestartClose.test_restart_close_drain_puts_the_closes_waiting_only_for_their_commit_first, +1 more) (start tree + this task's tests) [ran] [tree a177891cebc2] [world c30dcdb9a4] (2026-11-22T16:19:55Z)
- `python3 plugin/tests/run.py test_lane_land -k RestartClose` → exit 0 · Ran 6 tests in 31.9s (6 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_its_first_train 30s, RestartClose.test_restart_close_a_restarting_land_commits_the_closes_that_waited_for_the_train 10s, RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left 1s; cpu 28.0 s; waited 20 s of 32 s wall for a slot (63%), 57 s summed over jobs) / OK [ran] [tree a177891cebc2] [world c30dcdb9a4] (2026-11-22T16:19:55Z)
- (audit intent) `builder ran test_lane_land -k RestartClose (6 OK), full test_lane_land (113, only the 3 known StaleCheckStart reds of T-5866), test_board test_train_trunk_moved test_lanes (502 OK); prove red then green` → pass: a restart drains only proven commit-only closes for 60 s at most and leaves the rest to the next land, which queues every merged-and-open lane [tree a177891cebc2] (2026-11-22T16:25:10Z)
- (audit adversary) `round-1 reviewer: drain scope, _own_closer counting a lock wait, wording, dead LEFT_PER_TRAIN slice` → pass: round 2 fixed all four; train_lock_closing enters mark only once the lock is held [tree a177891cebc2] (2026-11-22T16:25:10Z)
- (audit edge) `checked a commit that waits again during drain and the restart's own just-merged lane` → pass: a re-waiting commit re-adds its id; the train's own lane closes in the successor [tree a177891cebc2] (2026-11-22T16:25:10Z)
- (audit operator) `checked restart cost` → pass: drain budget 300 s to 60 s; successor queue costs one memo read per leftover [tree a177891cebc2] (2026-11-22T16:25:10Z)
- (audit maintainer) `read _Closer.drain and the restart branch` → pass: stale comments fixed; LEFT_PER_TRAIN removed; RestartClose tests pin the hand-off [tree a177891cebc2] (2026-11-22T16:25:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k RestartClose` → exit 0 · Ran 6 tests in 17.2s (6 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_before_its_first_train 17s, RestartClose.test_restart_close_a_restarting_land_commits_the_closes_that_waited_for_the_train 5s, RestartClose.test_restart_close_drain_stops_at_its_budget_and_names_what_it_left 0s; cpu 17.8 s) / OK [ran] [tree 952350230439] [world c30dcdb9a4] (2026-11-22T16:40:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a411d89a2)` → as recorded before the merge, after lane tip a411d89a2 [tree 952350230439] (2026-11-22T16:40:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a411d89a2)` → as recorded before the merge, after lane tip a411d89a2 [tree 952350230439] (2026-11-22T16:40:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a411d89a2)` → as recorded before the merge, after lane tip a411d89a2 [tree 952350230439] (2026-11-22T16:40:30Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a411d89a2)` → as recorded before the merge, after lane tip a411d89a2 [tree 952350230439] (2026-11-22T16:40:30Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a411d89a2)` → as recorded before the merge, after lane tip a411d89a2 [tree 952350230439] (2026-11-22T16:40:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a411d89a2)` → as recorded before the merge, after lane tip a411d89a2 [tree 952350230439] (2026-11-22T16:40:30Z)
## Log
- 2026-11-22T15:49:50Z created
- 2026-11-22T15:49:54Z set priority=urgent
- 2026-11-22T15:49:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5873.builder.md
- 2026-11-22T15:51:24Z focused
- 2026-11-22T15:51:24Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T16:05:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:13:52Z merged worktree-agent-a24e22e725cfbbf44 in merge train
- 2026-11-22T16:20:12Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T16:38:11Z merged worktree-agent-a24e22e725cfbbf44 in merge train
- 2026-11-22T16:40:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T16:40:38Z done
- 2026-11-22T16:40:38Z land: close commit pending
- 2026-11-22T16:40:52Z committed 904bec84c (1 file)
- 2026-11-22T16:40:54Z land: close committed
- 2026-11-22T16:40:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a24e22e725cfbbf44
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3969 [FIX S, active, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
- T-3884 [PERFORMANCE M, done, 5 steps] The land's close pass retries every merged-open task on every land: 2026-11-08 01:01, 37… — lesson: A cache of refusals needs an ex…
- T-5535 [PERFORMANCE M, done, 3 steps] A land's close settles the mechanical blockers of a merged, reviewed lane itself instead… — lesson: a close that repeats only check…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A land restarting on new code now runs its queued closes (up to 300 s) before it restarts, and a new land queues every merged-and-open leftover before its first train, so a restart no longer leaves merged lanes open (T-5873).
TITLE: Land restarts drain their queued closes; every leftover is queued at land start (T-5873)
LESSON: a stop that discards a work queue must be a drain with a budget wherever the process restarts again soon, or the queue is dropped every time and the backlog never shrinks.
NUMBERS: none: a land process closed at most one lane per restart before; the criterion is a behaviour, with no metric measured here
DOCS: none: internal land behaviour; the new stderr line is the only user-visible text
WHY-NOT-CAUGHT: none: no test covered a restart with closes queued; the existing Restart tests used one leftover and mocked `_sampo`, so `stop()` dropping the queue never showed.
## Measurements
none: a land process closed at most one lane per restart before; the criterion is a behaviour, with no metric measured here
## Why not caught
none: no test covered a restart with closes queued; the existing Restart tests used one leftover and mocked `_sampo`, so `stop()` dropping the queue never showed.
## Lessons
- a stop that discards a work queue must be a drain with a budget wherever the process restarts again soon, or the queue is dropped every time and the backlog never shrinks.
## Plan gaps
- failed first: step 2 _Closer.drain(budget): hold(False) is already done; wait until idle or budget, then stop; restart p…
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
