---
id: T-8110
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/outside.py, plugin/tests/run.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_recover.py]
depends_on: []
source: user
created: 2026-11-29T17:27:54Z
updated: 2026-11-29T19:22:47Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_ship_waits_for_ship.Liveness, python3 plugin/tests/run.py test_recover]
builder_model: local
base: 20d40050e817db5b79f0e97340fb36315b61efd0
base_tree: 62e4df4974029bb2afa6be5671daef34e07ee5e4
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T17:31:21Z
plan0_scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/outside.py, plugin/tests/run.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_recover.py]
builder_returned: 2026-11-29T17:32:17Z
returned_tip: 1bf3733177fb893553911c14735e473788abc915
pilot_for: 2026-11-29T17:32:17Z
pilot_done_for: 2026-11-29T17:32:17Z
pilot_done_tip: c4b5f5d2d71b30b51c940853e7d693f7ff005d75
pilot_outcome: accepted
pilot_reason: 
pilot_done_at: 2026-11-29T17:32:33Z
pilot_exc_tip: c4b5f5d2d71b30b51c940853e7d693f7ff005d75
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T17:32:33Z
builder_local: jarvis
review_tree: 32d75ad1dbbc
reviewed_tip: 1bf3733177fb893553911c14735e473788abc915
ptier: trivial
ptier_why: tests only
accepted_tip: 1bf3733177fb893553911c14735e473788abc915
accepted_at: 1795975981.2
lane_stop: merged 2026-11-29T19:21:57Z
verified: strong
---
# FIX: trunk red test_ship_waits_for_ship.Liveness: recover._alive (T-7793/T-7999) is a pid-only check outside PID_ONLY
## Raw request
> FIX: trunk red test_ship_waits_for_ship.Liveness: recover._alive (T-7793/T-7999) is a pid-only check outside PID_ONLY
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] Liveness passes on trunk: recover._alive is listed in PID_ONLY with its reason (prunes this boot's dead job records, not a ship/verify/check wait) or uses core.same_process — verify with `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] list (recover.py, _alive) in PID_ONLY with the reason, or switch _alive to core.same_process when the record carries start ticks; run Liveness and test_recover
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → ✗ exit 1 · Ran 8 tests in 35.5s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 6s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s, Liveness.test_a_verify_claim_records_the_claimers_start_ticks 0s; cpu 20.4 s; waited 21 s of 35 s wall for a slot (59%), 86 s summed over jobs) / FAILED (1 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones) [ran] [world c30dcdb9a4] (2026-11-29T17:28:42Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → ✗ exit 1 · Ran 8 tests in 22.7s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 7s, Liveness.test_a_verify_record_whose_pid_was_reused_is_dead_and_a_live_one_is_not 0s; cpu 19.6 s; waited 8 s of 23 s wall for a slot (36%), 41 s summed over jobs; left free slots to others: a priority run 2 s of 23 s wall) / FAILED (1 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones) [ran] [world c30dcdb9a4] (2026-11-29T17:37:05Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → ✗ exit 1 · Ran 8 tests in 30.0s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s, Liveness.test_a_verify_record_whose_pid_was_reused_is_dead_and_a_live_one_is_not 0s; cpu 20.2 s; waited 15 s of 30 s wall for a slot (49%), 66 s summed over jobs) / FAILED (1 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones) [ran] [world c30dcdb9a4] (2026-11-29T17:38:00Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 22.6s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 7s, Liveness.test_the_train_marker_of_a_reused_pid_is_not_a_running_ship 0s; cpu 19.1 s; waited 16 s of 23 s wall for a slot (69%), 45 s summed over jobs) / OK [ran] [tree 32d75ad1dbbc] [world c30dcdb9a4] (2026-11-29T17:39:32Z)
- (step 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 22.6s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 7s, Liveness.test_the_train_marker_of_a_reused_pid_is_not_a_running_ship 0s; cpu 19.1 s; waited 16 s of 23 s wall for a slot (69%), 45 s summed over jobs) / OK [ran] [tree 32d75ad1dbbc] [world c30dcdb9a4] (2026-11-29T17:39:32Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 7.7s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 6s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s, Liveness.test_a_verify_claim_records_the_claimers_start_ticks 0s; cpu 14.3 s) / OK [ran] [tree 32d75ad1dbbc6be10706762b00e161d4505f8d59] [world c30dcdb9a4] (2026-11-29T18:12:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 32d75ad1dbbc] (2026-11-29T18:12:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 32d75ad1dbbc] (2026-11-29T18:12:57Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 9.3s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 7s, Liveness.test_a_verify_record_whose_pid_was_reused_is_dead_and_a_live_one_is_not 0s; cpu 14.3 s) / OK [ran] [tree aa9e2e8899e9] [world c30dcdb9a4] (2026-11-29T19:22:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1bf3733177)` → as recorded before the merge, after lane tip 1bf3733177 [tree aa9e2e8899e9] (2026-11-29T19:22:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1bf3733177)` → as recorded before the merge, after lane tip 1bf3733177 [tree aa9e2e8899e9] (2026-11-29T19:22:24Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1bf3733177)` → as recorded before the merge, after lane tip 1bf3733177 [tree aa9e2e8899e9] (2026-11-29T19:22:24Z)
## Log
- 2026-11-29T17:27:54Z created
- 2026-11-29T17:28:08Z planning pass: scope plugin/lib/sampo/recover.py, plugin/lib/sampo/outside.py, plugin/tests/run.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_recover.py
- 2026-11-29T17:28:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8110.builder.md
- 2026-11-29T17:31:21Z focused
- 2026-11-29T17:31:21Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T17:31:31Z focused
- 2026-11-29T17:32:33Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-29T17:36:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adf6df1d74c3c2dd6
- 2026-11-29T17:37:27Z set priority=urgent
- 2026-11-29T17:38:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8110.builder.md
- 2026-11-29T17:38:46Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a5d84577a2ed2af78: its start point is now this checkout's (was c4b5f5d2d); work done in the other is not in this diff
- 2026-11-29T17:38:46Z focused
- 2026-11-29T19:21:57Z merged worktree-agent-a5d84577a2ed2af78 in merge train
- 2026-11-29T19:22:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T19:22:30Z done
- 2026-11-29T19:22:30Z land: close commit pending
- 2026-11-29T19:22:45Z committed a72f96d68b (1 file)
- 2026-11-29T19:22:46Z land: close committed
- 2026-11-29T19:22:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5d84577a2ed2af78
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7681 [FIX M, dropped, 0 steps] FIX: test_ship_waits_for_ship.Liveness.test_no_pid_only_check is red on trunk: serve.py…
- decision 2026-11-29: recover.py _alive (os.kill pid probe from T-7999, already in HEAD): added a PID_ONLY entry in test_ship_waits_for_ship so the Liveness check lists i…
- T-6184 [FIX M, done, 3 steps] Baseline red: `python3 plugin/tests/run.py -j 6` fails… — lesson: A dead pid passed to a process-identity check must read as not alive, nev…
- T-5914 [FIX S, planned, 1 steps] Signal-0 liveness checks never read pid 0 or -1 as alive (int(x or 0) -> kill(0,0) succeeds): ten sites judge a missing pid a live holder
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_outside.py, plugin/tests/test_recover.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train_…
## Measurements
none: not measured by the builder
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_ship_waits_for_ship.py
