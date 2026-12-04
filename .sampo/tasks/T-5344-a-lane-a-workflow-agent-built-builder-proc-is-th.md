---
id: T-5344
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-19T07:02:50Z
updated: 2026-11-22T04:38:44Z
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T07:03:22Z
plan0_scope: []
builder_returned: 2026-11-19T07:24:52Z
lane_stop: merged 2026-11-19T12:23:34Z
lane_verified: d203854a62d4572d0fd43b8d5b38e8c24adbd429
inferred_deps: [T-3105, T-4246, T-4349, T-5010, T-5023]
inferred_why: T-3105: named in its request; T-4246: named in its request; T-4349: named in its request; T-5010: named in its request; T-5023: named in its request
group: lane accept and check fixes
verified: strong
---
# A lane a workflow agent built (builder_proc is the launching session, alive for days; no builder_returned mark) never counts as finished: lane accept records the audits but says not queued, and a train skips it as still building (2026-11-19: T-5023, T-5040, T-4246, T-4349, T-5010, T-5034, T-3105 stuck); an accept at or after the lane's last commit finishes it whoever launched it (T-4365's rule)
## Raw request
> A lane a workflow agent built (builder_proc is the launching session, alive for days; no builder_returned mark) never counts as finished: lane accept records the audits but says not queued, and a train skips it as still building (2026-11-19: T-5023, T-5040, T-4246, T-4349, T-5010, T-5034, T-3105 stuck); an accept at or after the lane's last commit finishes it whoever launched it (T-4365's rule)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] core.finished_lanes and train's still-building refusal count a lane accepted at or after its last commit on a clean tree as finished even while its builder_proc is alive; a lane with no accept (or a commit after the accept) and a live builder_proc still waits — verify with `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check`
## Non-goals
## Approach (options → choice → why)
1) Read accepted_at in core.finished_lanes' lane filter (beside builder_returned) and in train's still-building refusal: the accept is the main thread saying the lane is done, T-4365's rule, now also for a live launching session. 2) Mark builder_returned from the workflow agent's stop: workflow agents fire no fm-builder SubagentStop with an agent-<id> worktree, and it would not cover a lane recovered by hand. 3) A lane verb to mark a lane returned: one more step for every workflow lane. Choice: 1; done() still demands the accept at or after the last commit, so a builder that committed after the accept still waits.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: a lane with commits, a clean tree, builder_proc alive and accepted_at after its last commit is in finished_lanes and not refused as still building; one committed after its accept is not
2. [x] core.finished_lanes' lane filter and train's still-building check read accepted_at
## Resume here
## Docs impact
none
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check` → exit 0 · Ran 143 tests in 122.8s (71 jobs, 8 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 9s, Land.test_ships_after_each_train 7s, Land.test_a_first_lane_parked_on_a_conflict_says_so_and_lands_once_its_tip_moves_past_it 7s; cpu 101.4 s; waited 115 s of 123 s wall for a slot (93%), 703 s summed over jobs) / OK [ran] [tree 75159c595d36] [world c30dcdb9a4] (2026-11-19T07:06:41Z)
- (step 1) `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check` → exit 0 · Ran 143 tests in 122.8s (71 jobs, 8 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 9s, Land.test_ships_after_each_train 7s, Land.test_a_first_lane_parked_on_a_conflict_says_so_and_lands_once_its_tip_moves_past_it 7s; cpu 101.4 s; waited 115 s of 123 s wall for a slot (93%), 703 s summed over jobs) / OK [ran] [tree 75159c595d36] [world c30dcdb9a4] (2026-11-19T07:06:41Z)
- (step 1) `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check` → exit 0 · Ran 7 tests in 7.9s (3 jobs, 8 at a time; slowest: ShipDirectCommits 2s, PushHold 0s, RerunHint 0s; cpu 6.0 s); 136 more green in the cache / OK [ran] [tree 75159c595d36] [world c30dcdb9a4] (2026-11-19T07:06:51Z)
- (step 2) `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check` → exit 0 · Ran 4 tests in 4.5s (2 jobs, 8 at a time; slowest: ShipDirectCommits 2s, PushHold 0s; cpu 3.7 s); 139 more green in the cache / OK [ran] [tree 75159c595d36] [world c30dcdb9a4] (2026-11-19T07:06:59Z)
- (audit intent) `finished_lanes filter plus held set (c4368c9f3), read in full` → met: a live-launcher lane with no builder_returned finishes only through accepted_at at or after its last commit; 143 tests green (test_finished_lanes_batch, test_lane_land, test_accept_check), 367 shape tests [tree 75159c595d36] (2026-11-19T07:27:34Z)
- (audit edge) `accept before the last commit; dirty tree; builder_returned set; launcher dead` → ok: returned() compares accepted_at to the last commit time, so a commit after the accept waits again; clean is still required; the old quiet rule still applies outside the held set [tree 75159c595d36] (2026-11-19T07:27:34Z)
- (audit adversary) `can anything but the main thread finish a held lane?` → ok: only lane accept writes accepted_at, a main-thread act; a builder cannot accept its own lane, and a later commit voids the accept [tree 75159c595d36] (2026-11-19T07:27:35Z)
- (audit maintainer) `train.py unchanged; --first path; the comment names T-3824 and T-5344` → ok: test_lane_land covers --first saying still building before the accept and not after [tree 75159c595d36] (2026-11-19T07:27:35Z)
- `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check` → ✗ exit 1 · not run (deadline): 1 / not run class: test_accept_check.Lenses (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:01:21Z)
- `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check` → ✗ exit 124 · not run class: test_lane_land.UncheckedLane.test_unchecked_lane_with_no_check_on_record_is_held_with_the_line_to_run_it / run.py: stopped at its deadline [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:01:21Z)
- `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land -k test_accepted_a_lane_whose_builder_proc_is_alive -k test_first_a_workflow_lane_accepted_after` → ✗ exit 1 · Ran 2 tests in 10.2s (2 jobs, 4 at a time; slowest: ParkLines 1s, FinishedLanesBatch 1s; cpu 5.6 s) / FAILED (2 classes: test_lane_land.ParkLines, test_finished_lanes_batch.FinishedLanesBatch) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:13:54Z)
- `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land -k test_accepted_a_lane_whose_builder_proc_is_alive -k test_first_a_workflow_lane_accepted_after` → exit 0 · Ran 2 tests in 4.5s (2 jobs, 4 at a time; slowest: ParkLines 2s, FinishedLanesBatch 1s; cpu 2.0 s) / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:13:54Z)
- (ac 1) `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check` → exit 0 · Ran 150 tests in 52.7s (98 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 11s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 8s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 8s; cpu 146.5 s; waited 37 s of 53 s wall for a slot (71%), 375 s summed over jobs) / OK [ran] [tree f415ef24408b] [world c30dcdb9a4] (2026-11-22T02:51:41Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree f415ef24408b] [world c30dcdb9a4] (2026-11-22T02:51:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4368c9f3)` → as recorded before the merge, after lane tip c4368c9f3 [tree f415ef24408b] (2026-11-22T02:51:41Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4368c9f3)` → as recorded before the merge, after lane tip c4368c9f3 [tree f415ef24408b] (2026-11-22T02:51:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4368c9f3)` → as recorded before the merge, after lane tip c4368c9f3 [tree f415ef24408b] (2026-11-22T02:51:41Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4368c9f3)` → as recorded before the merge, after lane tip c4368c9f3 [tree f415ef24408b] (2026-11-22T02:51:41Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c4368c9f3)` → as recorded before the merge, after lane tip c4368c9f3 [tree f415ef24408b] (2026-11-22T02:51:41Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:38:44Z)
- (audit self) `the lens audits already recorded on the task (fm-reviewer passes and main-thread reads, each named in its entry); merged by the lane train; no new review at this close` → no findings [tree e0d9dc26db2b] (2026-11-22T04:38:44Z)
## Log
- 2026-11-19T07:02:50Z created
- 2026-11-19T07:02:51Z set priority=urgent
- 2026-11-19T07:03:04Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_finished_lanes_batch test_lane_land test_accept_check`
- 2026-11-19T07:03:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5344.builder.md
- 2026-11-19T07:03:22Z focused
- 2026-11-19T07:03:22Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T07:24:52Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T07:27:35Z check started on c4368c9f3 (pid 2363112, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5344.log)
- 2026-11-19T07:32:07Z repo-shape modules green on c4368c9f3: the check runs the rest without the classes
- 2026-11-19T07:32:07Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T08:38:59Z batch check of 6 lanes was red on c4368c9f3: each lane is checked alone in turn
- 2026-11-19T12:23:34Z merged worktree-agent-a77cc3b80256a6e35 in merge train
- 2026-11-19T14:37:38Z land --merged: left active: a running train holds trunk: the close waits for it, and the next land retries it; its lane is kept
- 2026-11-19T16:29:25Z verified: the full suite is green on 787233b4a, which contains d203854a6
- 2026-11-19T17:40:57Z land: close refused: T-5344 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5344 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5344 --run "<test cmd>", both times), or say why there is none (sampo task set T-5344 --section "Regression test" --text "none: <why>"); its lane … @ d4f0a7fdb4f4 c4368c9f3 74b9c0b6ba61
- 2026-11-19T17:41:04Z land --merged: left active: T-5344 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5344 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5344 --run "<test cmd>", both times), or say w…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:20:02Z land: close refused: T-5344 not finished, nothing ran: 1 thing missing; T-5344: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 66141a08f184 c4368c9f3 4b96c957ba4d
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:15:25Z land: close refused: T-5344 not finished, nothing ran: 1 thing missing; T-5344: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ 66141a08f184 c4368c9f3 c17377dad809
- 2026-11-22T02:51:47Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:51:52Z done
- 2026-11-22T02:52:02Z committed a9d799144 (1 file)
- 2026-11-22T02:52:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a77cc3b80256a6e35
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-4365 [FIX S, done, 1 steps] FIX: a lane the main session made itself (sampo lane new, no builder) and accepted is… — lesson: A rule keyed on one actor's signal (the bu…
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- decision 2026-10-31: [reverses: a later Mission's lane waits only for earlier-Mission lanes launched before it] Mission-order merging, revised: lanes that are ready merg…
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: A lane a workflow agent built and the main session accepted at or after its last commit now counts as finished while its launching session is alive, so lane accept queues it and a train lands it instead of skipping it as still building (T-5344).
TITLE: An accept finishes a workflow-built lane whose launcher lives (T-5344)
LESSON: A 'still working' signal tied to a long-lived process (the launching session) must yield to the explicit 'done' mark the main thread writes (the accept), checked against the last commit.
NUMBERS: none: a finished-lane rule, nothing measured
DOCS: none
WHY-NOT-CAUGHT: finished_lanes' tests built lanes with an Agent-tool builder (builder_returned set) or a dead launcher; none built one the way a workflow agent does, with the launching session alive and no return mark
## Measurements
none: a finished-lane rule, nothing measured
## Why not caught
finished_lanes' tests built lanes with an Agent-tool builder (builder_returned set) or a dead launcher; none built one the way a workflow agent does, with the launching session alive and no return mark
## Lessons
- A 'still working' signal tied to a long-lived process (the launching session) must yield to the explicit 'done' mark the main thread writes (the accept), checked against the last commit.
## Files touched
- plugin/tests/test_finished_lanes_batch.py
- plugin/lib/sampo/core.py
- plugin/tests/test_lane_land.py
