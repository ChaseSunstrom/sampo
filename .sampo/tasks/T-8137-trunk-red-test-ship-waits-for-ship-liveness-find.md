---
id: T-8137
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/killsafe.py, plugin/tests/killguard.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_recover.py, plugin/tests/run.py]
depends_on: []
source: user
created: 2026-11-29T18:12:08Z
updated: 2026-11-29T20:51:00Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_ship_waits_for_ship, python3 plugin/tests/run.py test_recover test_killsafe, python3 plugin/tests/run.py test_killguard]
builder_model: haiku
base: 0c25c68626b0d788ec8a0546ba40a1aaed4f4f4f
base_tree: 434cf800bd164b5037cb4c0f4633b11f1b234310
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T18:15:24Z
plan0_scope: [plugin/lib/sampo/recover.py, plugin/lib/sampo/killsafe.py, plugin/tests/killguard.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_recover.py, plugin/tests/run.py]
builder_returned: 2026-11-29T19:25:27Z
returned_tip: 6c4805e01a97ea62d02fd08153d584a3afdeba7d
pilot_for: 2026-11-29T19:25:27Z
review_tree: ff79ea6bb463
reviewed_tip: 6c4805e01a97ea62d02fd08153d584a3afdeba7d
ptier: small
ptier_why: claimed S
accepted_tip: 6c4805e01a97ea62d02fd08153d584a3afdeba7d
accepted_at: 1795980670.6
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T19:25:27Z
pilot_done_tip: 6c4805e01a97ea62d02fd08153d584a3afdeba7d
pilot_done_at: 2026-11-29T19:31:11Z
pilot_started: 1795980264
resolves: [merge_conflict@2026-11-29T19:24:25Z]
lane_stop: merged 2026-11-29T20:49:07Z
verified: strong
---
# Trunk red: test_ship_waits_for_ship Liveness finds recover._alive, a pid-only os.kill check outside PID_ONLY
## Raw request
> Trunk red: test_ship_waits_for_ship Liveness finds recover._alive, a pid-only os.kill check outside PID_ONLY
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] recover's liveness check of a recorded job uses core.same_process when the entry has start ticks, or is listed in PID_ONLY with its reason, and Liveness is green — verify with `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness`
- [x] recover's own tests stay green — verify with `python3 plugin/tests/run.py test_recover`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] run Liveness red first; read recover.entries to see whether an entry records start ticks
2. [x] use core.same_process(pid, ticks) in recover._alive's caller when ticks are recorded (record them at entry write if cheap), else list (recover.py, _alive) in PID_ONLY with the reason: the boot id already rules out reuse across reboots
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → ✗ exit 1 · Ran 8 tests in 21.0s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 7s, Liveness.test_a_check_marker_whose_pid_was_reused_is_not_live 0s; cpu 19.9 s; waited 8 s of 21 s wall for a slot (37%), 13 s summed over jobs) / FAILED (1 classes: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones) [ran] [world c30dcdb9a4] (2026-11-29T18:13:19Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 6.1s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 5s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 5s, Liveness.test_an_ambient_run_file_with_pid_and_ticks_is_read_and_a_reused_pid_is_not_a_run 0s; cpu 11.7 s) / OK [ran] [tree f32f963893e0] [world c30dcdb9a4] (2026-11-29T18:16:03Z)
- (step 2) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 6.1s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 5s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 5s, Liveness.test_an_ambient_run_file_with_pid_and_ticks_is_read_and_a_reused_pid_is_not_a_run 0s; cpu 11.7 s) / OK [ran] [tree f32f963893e0] [world c30dcdb9a4] (2026-11-29T18:16:03Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 87 tests in 30.9s (26 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, Recover 2s, LaneRecovery 1s; cpu 41.2 s); 46 more green in the cache / OK [ran] [tree f32f963893e0] [world c30dcdb9a4] (2026-11-29T18:16:36Z)
- (step 1) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 87 tests in 30.9s (26 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, Recover 2s, LaneRecovery 1s; cpu 41.2 s); 46 more green in the cache / OK [ran] [tree f32f963893e0] [world c30dcdb9a4] (2026-11-29T18:16:36Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 7.0s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 6s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s, Liveness.test_a_verify_record_whose_pid_was_reused_is_dead_and_a_live_one_is_not 0s; cpu 13.1 s) / OK [ran] [tree f32f963893e07979ffb9fc4dad0b45eacefb5c8a] [world c30dcdb9a4] (2026-11-29T18:18:52Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 62 tests in 42.7s (11 jobs, 16 at a time; slowest: ParkedReturned 4s, Recover 2s, LaneRecovery 2s; cpu 35.6 s); 71 more green in the cache / OK [ran] [tree f32f963893e07979ffb9fc4dad0b45eacefb5c8a] [world c30dcdb9a4] (2026-11-29T18:18:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f32f963893e0] (2026-11-29T18:20:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f32f963893e0] (2026-11-29T18:20:37Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 72.8s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 36s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 34s, Liveness.test_a_verify_claim_records_the_claimers_start_ticks 6s; cpu 18.9 s; waited 20 s of 73 s wall for a slot (28%), 154 s summed over jobs) / OK [ran] [tree ff79ea6bb463d45d1130b90d511a9a98b373fbae] [world c30dcdb9a4] (2026-11-29T19:29:43Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 133 tests in 173.1s (42 jobs, 16 at a time; slowest: ParkedReturned 17s, RemoveTakesTheLockFirst 6s, StuckRevert 6s; cpu 76.1 s; waited 76 s of 173 s wall for a slot (44%), 910 s summed over jobs) / OK [ran] [tree ff79ea6bb463d45d1130b90d511a9a98b373fbae] [world c30dcdb9a4] (2026-11-29T19:29:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ff79ea6bb463] (2026-11-29T19:31:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ff79ea6bb463] (2026-11-29T19:31:07Z)
- (ac 1) `python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness` → exit 0 · Ran 8 tests in 9.0s (8 jobs, 16 at a time; slowest: Liveness.test_the_converted_waits_do_not_use_a_pid_alone 6s, Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 6s, Liveness.test_the_train_marker_of_a_reused_pid_is_not_a_running_ship 0s; cpu 14.7 s) / OK [ran] [tree 1fa88c3f23c5] [world c30dcdb9a4] (2026-11-29T20:50:26Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 133 tests in 50.5s (62 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 6s, Recover 3s, Cause.test_a_token_the_cap_cuts_in_two_and_a_key_that_runs_past_it_never_reach_the_report 2s; cpu 69.8 s; waited 12 s of 50 s wall for a slot (25%), 127 s summed over jobs; left free slots to others: fair share 2 s of 50 s wall) / OK [ran] [tree 1fa88c3f23c5] [world c30dcdb9a4] (2026-11-29T20:50:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4805e01a)` → as recorded before the merge, after lane tip 6c4805e01a [tree 1fa88c3f23c5] (2026-11-29T20:50:26Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4805e01a)` → as recorded before the merge, after lane tip 6c4805e01a [tree 1fa88c3f23c5] (2026-11-29T20:50:26Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4805e01a)` → as recorded before the merge, after lane tip 6c4805e01a [tree 1fa88c3f23c5] (2026-11-29T20:50:26Z)
## Log
- 2026-11-29T18:12:08Z created
- 2026-11-29T18:12:18Z set priority=urgent
- 2026-11-29T18:12:35Z planning pass: scope plugin/lib/sampo/recover.py, plugin/lib/sampo/killsafe.py, plugin/tests/killguard.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_recover.py, plugin/tests/run.py
- 2026-11-29T18:13:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8137.builder.md
- 2026-11-29T18:15:24Z focused
- 2026-11-29T18:15:24Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T18:15:33Z focused
- 2026-11-29T18:27:23Z follow-ups settled: f-12d3fd06 x
- 2026-11-29T19:24:24Z land: parked: conflicts with foreman/build: plugin/tests/test_ship_waits_for_ship.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T19:25:27Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-29T20:49:07Z merged worktree-agent-a7607059b1d0a53de in merge train
- 2026-11-29T20:50:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T20:50:43Z done
- 2026-11-29T20:50:43Z land: close commit pending
- 2026-11-29T20:50:58Z committed 0a8cac705e (1 file)
- 2026-11-29T20:50:59Z land: close committed
- 2026-11-29T20:51:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7607059b1d0a53de
## Follow-ups captured
- [x] FIX: recover._prune never prunes journal records from older boots (pid ticks from a previous boot never match), so the journal grows across reboots (T-8137 builder) (f-12d3fd06 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8110 [FIX S, active, 1 steps] FIX: trunk red test_ship_waits_for_ship.Liveness: recover._alive (T-7793/T-7999) is a pid-only check outside PID_ONLY
- T-6184 [FIX M, done, 3 steps] Baseline red: `python3 plugin/tests/run.py -j 6` fails… — lesson: A dead pid passed to a process-identity check must read as not alive, nev…
- T-7681 [FIX M, dropped, 0 steps] FIX: test_ship_waits_for_ship.Liveness.test_no_pid_only_check is red on trunk: serve.py…
- decision 2026-11-29: recover.py _alive (os.kill pid probe from T-7999, already in HEAD): added a PID_ONLY entry in test_ship_waits_for_ship so the Liveness check lists i…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_killsafe.py, plugin/tests/test_recover.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_recover.py
- plugin/lib/sampo/recover.py
- plugin/tests/test_ship_waits_for_ship.py
