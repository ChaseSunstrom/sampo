---
id: T-10000
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-02T10:11:30Z
updated: 2026-12-02T12:57:48Z
asked: derived
base: 68afbf197d0ce51104027daf35bc0223a152ee3b
base_tree: 1c11b8a14e0f25ff70229cbe8d4cc219a9515de3
lane_born: 2026-12-02T10:14:16Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T10:14:19Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T11:14:31Z]
ptier: small
ptier_why: claimed S
verified: ok
unproven: [typed]
review_tree: d39c8e24964a
reviewed_tip: bb8229911497bac1792e54f8d2554838a390d3e9
accepted_tip: bb8229911497bac1792e54f8d2554838a390d3e9
accepted_at: 1796212175.3
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-12-02T11:58:14Z
returned_tip: bb8229911497bac1792e54f8d2554838a390d3e9
lane_stop: merged 2026-12-02T12:57:40Z
---
# A lease-parked lane is never offered to a train again (awaiting_merge drops it while HEAD is the park tip) and the runner spends a worker on the wait (resume_cause)
## Raw request
> Lead finding 2026-12-02: T-9691 (accepted, the runner's scoped-head hold fix) has sat parked since 2026-12-01 18:05 on a lease T-9685 held; that lease is gone but parked(b) stays true while HEAD == lane_stop_tip, and awaiting_merge drops every parked lane, so no train ever offers it again. Meanwhile resume_cause hands the lease park to a runner worker ('Fix that in this lane, commit…'), wasting a claude -p session on a wait (workers for T-5378 and T-8459 are doing this now).
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] A lane parked as refused/leased whose lease has since ended (no other task's builder holds a lease on its changed files) is listed by awaiting_merge(p, briefs, 0, fresh=True) — verify with `python3 plugin/tests/run.py test_lanes -k lease`
- [x] A lane parked as refused/leased whose lease is still held by another task's builder is not listed by awaiting_merge — verify with `python3 plugin/tests/run.py test_lanes -k lease`
- [x] resume_cause returns an empty string for a lease park (no runner worker is sent to wait on a lease), like a guard park (T-7835) — verify with `python3 plugin/tests/run.py test_lanes -k lease`
- [x] Conflict, red and guard parks keep their current behaviour (the T-3500 and T-7110 tests stay green) — verify with `python3 plugin/tests/run.py test_lanes -k Parked`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test first in plugin/tests/test_lanes.py next to test_a_lane_the_land_parked_on_another_lanes_lease_is_no_red_and_no_stop_cause (T-8705): one lease park with no live lease (offered), one with a live lease from another task's builder (not offered), resume_cause empty for both
2. [x] lanes.py: in awaiting_merge, keep a parked lane whose _stop is ('refused', ts, 'leased') when _lease_clashes on its branch diff (files changed and functions_changed against the trunk merge base, as train._lease_clashed computes them) is empty; in resume_cause, return '' for a lease park as the guard branch does
3. [x] Run test_lanes -k lease, -k Parked and -k awaiting; then the whole test_lanes module once
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k lease, run against HEAD lanes.py (the fix set aside)` → red: test_a_lease_parked_lane_is_offered_to_a_train_once_its_lease_ends_and_waits_while_it_is_held FAIL at resume_cause (returned the lease wait text, not ''); FAILED failures=1 [tree bf6a8ca8bb16] (2026-12-02T10:21:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · Ran 13 tests in 93.0s (9 jobs, 14 at a time; slowest: BuilderChores 3s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 8.9 s; waited 91 s of 93 s wall for a slot (97%), 237 s summed over jobs; left free slots to others: a priority run 5 s of 93 s wall) / OK [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:41:27Z)
- (step 3) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 18 tests in 68.1s (8 jobs, 14 at a time; slowest: LoadGates 3s, SelfCheck 1s, LaneList 1s; cpu 35.7 s; waited 20 s of 68 s wall for a slot (30%), 108 s summed over jobs); 991 more green in the cache; joined 1 class from a run beside this one (test_lanes.BuilderChores: 63 of this run's tests) / OK [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:43:17Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_lane_land test_lanepilot_fix test_finished_lanes_batch test_lanepilot` → exit 0 · Ran 82 tests in 168.3s (92 jobs, 14 at a time; slowest: BuilderChores 26s, ShipDirectCommits 3s, ClearTOCTOU 3s; cpu 56.3 s; waited 128 s of 168 s wall for a slot (76%), 1568 s summed over jobs; left free slots to others: a priority run 14 s of 168 s wall); 1623 more green in the cache; joined 7 classes from a run beside this one (test_board.Collect, test_lane_overlap.LaneList, test_lanepilot_trigger.BuildPlaybooksReached, +4 more: 103 of this run's tests) / OK [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:44:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k lease` → ✗ exit 1 · Ran 13 tests in 38.4s (9 jobs, 14 at a time; slowest: BuilderChores 3s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 13.8 s; waited 29 s of 38 s wall for a slot (74%), 105 s summed over jobs; left free slots to others: a priority run 7 s of 38 s wall) / FAILED (1 classes: test_lanes.LaneRecovery.test_a_lease_parked_lane_is_offered_to_a_train_once_its_lease_ends_and_waits_while_it_is_held) (start tree + this task's tests) [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:44:50Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · Ran 13 tests in 37.0s (9 jobs, 14 at a time; slowest: BuilderChores 3s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 8.5 s; waited 34 s of 37 s wall for a slot (92%), 181 s summed over jobs; left free slots to others: a priority run 4 s of 37 s wall) / OK [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:44:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T11:44:50Z [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:45:29Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T11:44:50Z [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:45:29Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T11:44:50Z [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:45:29Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k Parked` → exit 0 · Ran 1 tests in 6.3s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 1.8 s) / OK [ran] [tree bf6a8ca8bb16] [world c30dcdb9a4] (2026-12-02T11:45:29Z)
- (audit self) `self: diff reviewed; awaiting_merge keeps a lease park out only while _lease_held (mirrors train._lease_clashed, fails closed); resume_cause sends no worker for a lease park; guard, conflict, red parks unchanged; test_lanes + land/pilot/finished-lanes suites green (1247 tests); red->green proved on the lease test` → no findings [tree bf6a8ca8bb16] (2026-12-02T11:45:29Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d39c8e24964a] (2026-12-02T11:49:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d39c8e24964a] (2026-12-02T11:49:27Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · Ran 13 tests in 29.6s (9 jobs, 14 at a time; slowest: BuilderChores 3s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 8.5 s; waited 27 s of 30 s wall for a slot (92%), 71 s summed over jobs) / OK [ran] [tree d39c8e24964ae8bf4cf6b32fc2c4582d44b90688] [world c30dcdb9a4] (2026-12-02T11:59:37Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · Ran 13 tests in 30.9s (9 jobs, 14 at a time; slowest: BuilderChores 2s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 8.5 s; waited 27 s of 31 s wall for a slot (86%), 135 s summed over jobs; left free slots to others: a priority run 5 s of 31 s wall) / OK [ran] [tree d39c8e24964ae8bf4cf6b32fc2c4582d44b90688] [world c30dcdb9a4] (2026-12-02T11:59:37Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k lease` → exit 0 · Ran 13 tests in 14.6s (9 jobs, 14 at a time; slowest: BuilderChores 2s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 2s, LaneStart.test_start_takes_the_scope_leases_but_not_one_another_session_holds 1s; cpu 8.2 s; waited 11 s of 15 s wall for a slot (73%), 43 s summed over jobs; left free slots to others: a priority run 8 s of 15 s wall) / OK [ran] [tree d39c8e24964ae8bf4cf6b32fc2c4582d44b90688] [world c30dcdb9a4] (2026-12-02T11:59:37Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k Parked` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 1.8 s) / OK [ran] [tree d39c8e24964ae8bf4cf6b32fc2c4582d44b90688] [world c30dcdb9a4] (2026-12-02T11:59:37Z)
## Log
- 2026-12-02T10:11:30Z created
- 2026-12-02T10:14:16Z lane: ~/.claude/foreman.lanes/T-10000 on foreman/T-10000
- 2026-12-02T10:14:19Z focused
- 2026-12-02T10:14:19Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T10:14:41Z focused
- 2026-12-02T11:45:59Z done
- 2026-12-02T11:46:11Z committed bb82299114 (3 files)
- 2026-12-02T11:58:14Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T12:57:40Z merged foreman/T-10000 in merge train
- 2026-12-02T12:57:48Z lane removed: ~/.claude/foreman.lanes/T-10000
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6764 [FIX M, active, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-12-01: Lift the stale red_after_merge park by merging foreman/build into the lane (new tip), not by a code change
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
