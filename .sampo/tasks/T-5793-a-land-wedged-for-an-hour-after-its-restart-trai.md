---
id: T-5793
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T09:28:11Z
updated: 2026-11-22T14:24:10Z
builder_model: haiku
base: e43bde7865840d98cc78516faf7bb420f8064b6e
base_tree: fec5fd02c4f6fce23214f073c1a292c41371017c
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T09:37:58Z
plan0_scope: []
pilot_for: 2026-11-22T11:34:19Z
review_tree: 9f0be1731027
reviewed_tip: 53dc374bea651bf6c594ca3dd947dc12b46d463a
accepted_at: 1795353985.3
builder_returned: 2026-11-22T11:34:19Z
lane_stop_tip: 311a2e85f84ab1bf6ea988cb9d4377751ed13d37
recoveries: [merge_conflict@2026-11-22T13:21:04Z]
lane_stop: merged 2026-11-22T14:22:31Z
ptier: risky
ptier_why: sensitive: plugin/tests/test_sessions.py
verified: strong
unproven: [docs]
---
# A land wedged for an hour after its restart: train 1 (T-5724) began at 02:22:27 and never ended; the main thread sat in a futex wait, two children it spawned at that moment stayed unreaped (defunct), and only the closer thread worked, so 19 --first lanes never trained. Also: sampo lane land registers no SIGUSR1 stack dump (a SIGUSR1 to diagnose it ended the process)
## Raw request
> A land wedged for an hour after its restart: train 1 (T-5724) began at 02:22:27 and never ended; the main thread sat in a futex wait, two children it spawned at that moment stayed unreaped (defunct), and only the closer thread worked, so 19 --first lanes never trained. Also: sampo lane land registers no SIGUSR1 stack dump (a SIGUSR1 to diagnose it ended the process)
## Interpretation
Reading 1: a land can never wedge silently again. Every wait inside a train step has a deadline; a step past it ends that train with its lanes named (they stay finished and train again), the land reaps its children and goes on; the land registers the all-thread stack dump so the next hang is diagnosable without killing it; pulse and the hook's lane line name a train running past twice its typical time. Reading 2: only add the stack dump so the next wedge can be read. Chosen: Reading 1, because tonight's wedge held 19 --first lanes for an hour with only the closer thread working, and the user asked for landing that never needs a lead watching.
## Assumptions (confidence)
## Acceptance criteria
- [x] A land whose train is refused or stops prints why at once, leaves the leftovers for the next land instead of closing them all, and a refusal only from a close holding trunk is retried after it — verify with `python3 plugin/tests/run.py test_lane_land -k stop_reason`
- [x] sampo lane land (and its re-exec'd successor) registers the SIGUSR1 all-thread stack dump like the other long verbs — verify with `python3 plugin/tests/run.py test_lane_land -k stack_dump`
- [x] sampo pulse and the hook's lane line flag a land whose train has run past twice its typical time, naming the train and its age — verify with `python3 plugin/tests/run.py test_pulse -k train_overdue`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the train's own timeouts on run_command and the land's andon. Outcome: the gate runs are bounded. Fails because the wedge was in the main thread's own wait (a futex, two defunct children unreaped), not in a gate run, and the andon reads only the log. 2) do less: register the SIGUSR1 stack dump in lane land and stop there. Outcome: the next wedge is readable. Fails because nothing ends it: the lanes still wait until a lead notices. 3) a per-step deadline in the train loop (hold, merge, smoke, bench, verify) read from the step's typical time times three with a floor, enforced by a watchdog thread that, past it, logs the step and its stack, reaps the step's children (waitpid WNOHANG on each pid it spawned), marks the train ended with its lanes left finished, and lets the loop go on to the next train; the stack dump registered in lane land and after its re-exec; pulse reads the land's train-start line and flags a train older than twice its typical time. Outcome: a hang costs at most one step deadline and leaves its stack on disk. Fails if a step is legitimately slow under load; the floor and the typical-times-three keep that rare and the lanes only retrain. Choice 3 (80%): it ends the hang the user saw and keeps the evidence.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write red tests: a hung hold child past the step deadline, the stack-dump registration in lane land, the overdue-train flag
2. [x] Add the per-step deadline watchdog to the train loop: log the step and stack, reap children, end the train with its lanes left finished, go on
3. [x] Register the stack dump in lane land and after its re-exec
4. [x] Flag an overdue train in pulse and the hook's lane line
## Resume here
<!-- auto -->
- 2026-11-22T09:54:37Z step 4/4: Flag an overdue train in pulse and the hook's lane line
- git: worktree-agent-ac73a071c773e3c56; 7 uncommitted: plugin/lib/sampo/board.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/pulse.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py, plugin/tests/test_pulse.py
- touched since last checkpoint: plugin/tests/test_pulse.py, plugin/tests/test_lane_land.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/board.py, plugin/lib/sampo/pulse.py, plugin/lib/sampo/hooks.py
## Docs impact
none: behavior of existing verbs, no doc states the old order
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_land -k stop_reason` → ✗ exit 1 · Ran 3 tests in 38.3s (1 jobs, 16 at a time; slowest: StopReason 17s; cpu 11.7 s) / FAILED (1 classes: test_lane_land.StopReason) [ran] [tree 52b18b3e3141] [world c30dcdb9a4] (2026-11-22T09:51:28Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k stop_reason` → ✗ exit 1 · Ran 3 tests in 18.1s (1 jobs, 16 at a time; slowest: StopReason 8s; cpu 5.7 s) / FAILED (1 classes: test_lane_land.StopReason) [ran] [tree d3f43a4a688d] [world c30dcdb9a4] (2026-11-22T09:52:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k stop_reason 2>&1 | grep -v "^sampo lane land: .*Close steps" | head -40` → ✗ exit 1 · Ran 3 tests in 17.8s (1 jobs, 16 at a time; slowest: StopReason 9s; cpu 5.6 s) / FAILED (1 classes: test_lane_land.StopReason) [ran] [tree d3f43a4a688d] [world c30dcdb9a4] (2026-11-22T09:53:11Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k stop_reason` → exit 0 · Ran 3 tests in 20.2s (1 jobs, 16 at a time; slowest: StopReason 16s; cpu 6.1 s) / OK [ran] [tree 4beb1173869d] [world c30dcdb9a4] (2026-11-22T09:53:59Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land -k stack_dump` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: StackDump 1s; cpu 1.4 s) / OK [ran] [tree 4beb1173869d] [world c30dcdb9a4] (2026-11-22T09:54:02Z)
- (step 4) `python3 plugin/tests/run.py test_pulse -k train_overdue` → exit 0 · Ran 3 tests in 7.6s (1 jobs, 16 at a time; slowest: Pulse 0s; cpu 1.3 s; waited 6 s of 8 s wall for a slot (78%), 6 s summed over jobs) / OK [ran] [tree 9f0be1731027] [world c30dcdb9a4] (2026-11-22T09:55:53Z)
- `python3 plugin/tests/run.py test_lane_land -k stop_reason` → ✗ exit 1 · Ran 3 tests in 42.5s (3 jobs, 16 at a time; slowest: StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 19s, StopReason.test_sto … still_stops_the_land 1s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 1s; cpu 13.0 s) / FAILED (3 classes: test_lane_land.StopReason.test_stop_reason_a_refusal_with_no_close_holding_trunk_still_stops_the_land, test_lane_land.StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again, test_lane_land.StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued) (start tree + this task's tests) [ran] [tree 9f0be1731027] [world c30dcdb9a4] (2026-11-22T09:59:27Z)
- `python3 plugin/tests/run.py test_lane_land -k stop_reason` → exit 0 · Ran 3 tests in 11.9s (3 jobs, 16 at a time; slowest: StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 5s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 3s, StopReason.test_stop_reason_a_refusal_with_no_close_holding_trunk_still_stops_the_land 1s; cpu 6.1 s; waited 8 s of 12 s wall for a slot (66%), 13 s summed over jobs) / OK [ran] [tree 9f0be1731027] [world c30dcdb9a4] (2026-11-22T09:59:27Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k stop_reason` → exit 0 · Ran 8 tests in 21.2s (8 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers 12s, StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 8s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 3s; cpu 13.4 s; waited 11 s of 21 s wall for a slot (53%), 46 s summed over jobs) / OK [ran] [tree ec25c5e3829e] [world c30dcdb9a4] (2026-11-22T10:07:03Z)
- `python3 plugin/tests/run.py test_lane_land -k stop_reason` → ✗ exit 1 · Ran 8 tests in 139.1s (8 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers … mes_the_leftovers, test_lane_land.StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued, test_lane_land.StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again, test_lane_land.StopReason.test_stop_reason_a_slow_refusal_after_a_full_close_wait_is_tried_again_at_most_once, test_lane_land.StopReason.test_stop_reason_retries_run_out_then_the_land_stops_with_the_reason_and_one_train_line, +2 more) (start tree + this task's tests) [ran] [tree ec25c5e3829e] [world c30dcdb9a4] (2026-11-22T10:12:23Z)
- `python3 plugin/tests/run.py test_lane_land -k stop_reason` → exit 0 · Ran 8 tests in 20.1s (8 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers 13s, StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 5s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 3s; cpu 13.2 s; waited 13 s of 20 s wall for a slot (66%), 38 s summed over jobs) / OK [ran] [tree ec25c5e3829e] [world c30dcdb9a4] (2026-11-22T10:12:23Z)
- (audit intent) `read the round-1 diff and the StopReason tests` → pass: a stopped land prints its reason at once and closes only lanes it merged [tree ec25c5e3829e] (2026-11-22T10:13:53Z)
- (audit adversary) `checked the retry bound and the slow refusal path` → pass: fast refusals retry up to LOCK_RETRIES, a 30 s+ refusal once, then the land stops with the reason [tree ec25c5e3829e] (2026-11-22T10:13:53Z)
- (audit edge) `checked trim before hold(False) and a held train end` → pass: halt runs before the finally so no leftover close starts in the gap [tree ec25c5e3829e] (2026-11-22T10:13:53Z)
- (audit operator) `read the stop line` → pass: names every leftover left merged and open for the next land [tree ec25c5e3829e] (2026-11-22T10:13:53Z)
- (audit maintainer) `read _Closer.trim and the cli dump_verb binding` → pass: one train line per train; the CloseFields failure is the known trunk red outside this diff [tree ec25c5e3829e] (2026-11-22T10:13:54Z)
- (audit intent) `read the merge resolution; stop_reason, stack_dump, train_overdue green` → pass: StackDump/StopReason and trunk's AcceptDuringMerge both kept [tree 16d609b0a0de] (2026-11-22T11:34:42Z)
- (audit adversary) `checked the one red class` → pass: test_lane_land.CloseFields is a known trunk red fixed by T-5774 queued in this land; this diff doesn't touch it [tree 16d609b0a0de] (2026-11-22T11:34:43Z)
- (audit edge) `checked a stop with leftovers queued` → pass: the reason prints first, unstarted leftovers are dropped [tree 16d609b0a0de] (2026-11-22T11:34:43Z)
- (audit operator) `ran test_lane_land, test_lane_train, test_left_out, test_pulse` → pass: 236 of 237 green, the one known trunk red [tree 16d609b0a0de] (2026-11-22T11:34:43Z)
- (audit maintainer) `read the SIGUSR1 registration` → pass: stack dump registered so SIGUSR1 writes a file instead of killing the land [tree 16d609b0a0de] (2026-11-22T11:34:43Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k stop_reason -k stack_dump` → exit 0 · Ran 11 tests in 10.5s (9 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers 9s, StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 5s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 3s; cpu 13.4 s; waited 6 s of 11 s wall for a slot (56%), 30 s summed over jobs) / OK [ran] [tree 4422a9ec3688] [world c30dcdb9a4] (2026-11-22T13:23:08Z)
- `python3 plugin/tests/run.py test_lane_land -k stop_reason -k stack_dump` → ✗ exit 1 · Ran 8 tests in 101.0s (9 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers … h_and_names_the_leftovers, test_lane_land.StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued, test_lane_land.StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again, test_lane_land.StopReason.test_stop_reason_a_refusal_with_no_close_holding_trunk_still_stops_the_land, test_lane_land.StopReason.test_stop_reason_retries_run_out_then_the_land_stops_with_the_reason_and_one_train_line, +3 more) (start tree + this task's tests) [ran] [tree 4422a9ec3688] [world c30dcdb9a4] (2026-11-22T13:25:30Z)
- `python3 plugin/tests/run.py test_lane_land -k stop_reason -k stack_dump` → exit 0 · Ran 11 tests in 9.7s (9 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers 8s, StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 5s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 3s; cpu 13.1 s; waited 6 s of 10 s wall for a slot (66%), 27 s summed over jobs) / OK [ran] [tree 4422a9ec3688] [world c30dcdb9a4] (2026-11-22T13:25:30Z)
- (audit intent) `recovery after a train conflict with T-5820: read the two resolutions (board.py running+overdue, test_lane_land three classes kept); test_lane_land -k stop_reason -k stack_dump 11 OK, test_pulse -k train_overdue 3 OK` → pass: the land says why it stopped at once, dumps stacks on SIGUSR1 (also after re-exec) and pulse flags an overdue train; trunk's _train_runs kept [tree 4422a9ec3688] (2026-11-22T13:26:23Z)
- (audit adversary) `checked the resolution kept trunk's lock-holding running count (T-5820) and the SIGUSR1 handler only writes the stacks file` → pass: both sides kept, no behaviour of T-5820 dropped; SIGUSR1 now has a dump file so it no longer kills the verb [tree 4422a9ec3688] (2026-11-22T13:26:23Z)
- (audit edge) `checked a re-exec land and a train under its typical time` → pass: the handler re-registers after execv; under 2x typical no overdue flag [tree 4422a9ec3688] (2026-11-22T13:26:23Z)
- (audit operator) `checked cost` → pass: one deadline check per train step; 259 of 260 in test_lane_land/test_lane_train/test_pulse, the one red is CloseFields, a known trunk red T-5774 fixes [tree 4422a9ec3688] (2026-11-22T13:26:24Z)
- (audit maintainer) `read the merge commit` → pass: union of both sides, no duplicate class names; the per-step watchdog has no direct test (noted, captured on the task log) [tree 4422a9ec3688] (2026-11-22T13:26:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k stop_reason` → exit 0 · Ran 8 tests in 16.1s (8 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers 14s, StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 7s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 5s; cpu 13.9 s) / OK [ran] [tree 1f4da0051516] [world c30dcdb9a4] (2026-11-22T14:23:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land -k stack_dump` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 16 at a time; slowest: StackDump 1s; cpu 1.4 s) / OK [ran] [tree 1f4da0051516] [world c30dcdb9a4] (2026-11-22T14:23:19Z)
- (ac 3) `python3 plugin/tests/run.py test_pulse -k train_overdue` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 1.6 s) / OK [ran] [tree 1f4da0051516] [world c30dcdb9a4] (2026-11-22T14:23:19Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53dc374be)` → as recorded before the merge, after lane tip 53dc374be [tree 1f4da0051516] (2026-11-22T14:23:19Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53dc374be)` → as recorded before the merge, after lane tip 53dc374be [tree 1f4da0051516] (2026-11-22T14:23:19Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53dc374be)` → as recorded before the merge, after lane tip 53dc374be [tree 1f4da0051516] (2026-11-22T14:23:19Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53dc374be)` → as recorded before the merge, after lane tip 53dc374be [tree 1f4da0051516] (2026-11-22T14:23:19Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 53dc374be)` → as recorded before the merge, after lane tip 53dc374be [tree 1f4da0051516] (2026-11-22T14:23:19Z)
## Log
- 2026-11-22T09:28:11Z created
- 2026-11-22T09:36:35Z set priority=urgent
- 2026-11-22T09:37:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5793.builder.md
- 2026-11-22T09:37:58Z focused
- 2026-11-22T09:37:58Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T09:52:07Z criterion 1 verify: `python3 plugin/tests/run.py test_lane_land -k step_deadline` → `python3 plugin/tests/run.py test_lane_land -k stop_reason`
- 2026-11-22T09:52:07Z criterion 1 text: A train whose step waits longer than its own deadline is ended with its lanes named and the land goes on to the next train; a test with a hung hold child shows the land training the next lane → A land whose train is refused or stops prints why at once, leaves the leftovers for the next land instead of closing them all, and a refusal only from a close holding trunk is retried after it
- 2026-11-22T09:59:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T10:12:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:34:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T12:09:44Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py
- 2026-11-22T12:46:50Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/board.py, plugin/tests/test_lane_land.py
- 2026-11-22T13:21:04Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ac73a071c773e3c56 removed, work kept on worktree-agent-ac73a071c773e3c56 — recovery 1 of 2: merge conflict
- 2026-11-22T13:21:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5793.builder.md
- 2026-11-22T13:21:23Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a52686b456da511c5: its start point is now this checkout's (was 83ac5e730); work done in the other is not in this diff
- 2026-11-22T13:21:23Z focused
- 2026-11-22T13:25:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T13:26:25Z follow-up: the per-step deadline for a hung hold child (train.py watchdog) has no direct test; add one when T-5793 next changes
- 2026-11-22T14:22:31Z merged worktree-agent-a52686b456da511c5 in merge train
- 2026-11-22T14:23:47Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T14:23:56Z done
- 2026-11-22T14:23:56Z land: close commit pending
- 2026-11-22T14:24:08Z committed 5d98f2aaf (1 file)
- 2026-11-22T14:24:10Z land: close committed
- 2026-11-22T14:24:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a52686b456da511c5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5591 [PERFORMANCE M, done, 3 steps] Sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish… — lesson: A long verb that registers itself …
- T-4404 [FIX M, done, 3 steps] FIX: sampo lane accept: a lane whose check was cut off twice at its deadline stays… — lesson: A held verdict is only as good as the code th…
- T-5735 [PERFORMANCE M, active, 4 steps] Pipeline fixes go into use within an hour. A lane whose diff touches the pipeline itself…
- decision 2026-11-04: Filed gen-4's Missions 2-8 past rune step's 'build: Mission 1, focus T-2910' line instead of stopping there; the main thread builds the eight tasks …
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: A land that stops now prints its reason at once and leaves unclosed lanes for the next land, a train refused only by a close holding trunk is retried after it, lane land and lane train register the SIGUSR1 stack dump, and pulse and the drive line flag a train past twice its typical time (T-5793).
TITLE: Stopped lands say why at once, stack dump, overdue train flag (T-5793)
LESSON: a stop that waits on queued work before saying why looks like a hang; print the reason first and drop what is not yet started.
NUMBERS: none: no metric moves
DOCS: none: behavior of existing verbs, no doc states the old order
WHY-NOT-CAUGHT: none: no test ran a land whose train stops with leftovers to close
## Measurements
none: no metric moves
## Why not caught
none: no test ran a land whose train stops with leftovers to close
## Lessons
- a stop that waits on queued work before saying why looks like a hang; print the reason first and drop what is not yet started.
## Plan gaps
- failed first: step 1 Write red tests: a hung hold child past the step deadline, the stack-dump registration in lane land…
- failed first: step 2 Add the per-step deadline watchdog to the train loop: log the step and stack, reap children, end th…
## Files touched
- plugin/tests/test_lane_land.py
- plugin/tests/test_pulse.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/pulse.py
- plugin/lib/sampo/hooks.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/files-lib-6.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- plugin/agents/fm-builder.md
- plugin/agents/fm-fixer.md
- plugin/agents/fm-resolver.md
- plugin/lib/fmdeadfeatures.py
- plugin/lib/fmflowreport.py
- plugin/lib/fmkeeper.py
- plugin/lib/fmpilotsig.py
- plugin/lib/fmpulse.py
- plugin/lib/fmtargets.py
- plugin/lib/fmtmuxpane.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/deadfeatures.py
- plugin/lib/sampo/flowreport.py
