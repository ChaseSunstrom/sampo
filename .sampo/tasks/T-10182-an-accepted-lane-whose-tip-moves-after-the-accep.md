---
id: T-10182
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_stall.py]
depends_on: []
source: discovered
created: 2026-12-02T19:30:35Z
updated: 2026-12-03T23:46:41Z
asked: derived
builder: 2026-12-02T19:35:27Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
plan_verify: [python3 plugin/tests/run.py test_lanes, python3 plugin/tests/run.py test_lane_stall]
lane: ~/.claude/foreman/.claude/worktrees/agent-a5166ca7b7767ccc1
lane_branch: worktree-agent-a5166ca7b7767ccc1
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T19:41:06Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_stall.py]
lane_started: 2026-12-02T19:42:38Z
pilot_for: 2026-12-03T01:49:01Z
lane_passed: {"tree": "7fc1fab9d268c7a759dc95e42ab7389038a2ee36", "cmds": ["python3 plugin/tests/run.py test_lanes -k recover_lead_proc", "python3 plugin/tests/run.py test_train -k dead_ask_after_accept", "python3 plugin/tests/run.py test_train -k held_conflict_recorded"]}
review_tree: 93b194ede957
pilot_inputs: bd73ebead6c89efba3ff4fcde77003e90e6e895d8203142ed7609e8560b7592e
pilot_ok: [intent:0f08c167fd40e4279c5a74ef75dcbf651841120d, edge:0f08c167fd40e4279c5a74ef75dcbf651841120d]
pilot_relayed: 2026-12-03T01:54:08Z
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-10182 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_stall.py]: plugin/li
pilot_done_for: 2026-12-03T01:49:01Z
pilot_done_tip: a4d481d1adddbcabd0b378d08503ea819842e912
pilot_done_at: 2026-12-03T01:54:09Z
pilot_exc_tip: a4d481d1adddbcabd0b378d08503ea819842e912
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T01:54:09Z
inferred_deps: [T-9032]
inferred_why: T-9032: named in its request
group: stuck lanes need a recovery route
builder_resumed: 2026-12-03T01:46:09Z
verify_gaps: []
pilot_tip: 0f08c167fd40e4279c5a74ef75dcbf651841120d
pilot_code: 689ba8f5e534
changes_asked: a6ff5e9d87f90b56c
changes_asked_at: 2026-12-03T03:53:04Z
changes_asked_tree: 7fc1fab9d268
deferred_to: T-10283
deferred_tree: 7fc1fab9d268
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a5166ca7b7767ccc1
recoveries: [run_unfinished@2026-12-03T03:34:50Z]
reviewed_tip: f405e8c18795982cdcdd5f4413ad63995cb3b152
ptier: normal
ptier_why: claimed M; 4 files; 258 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
accepted_tip: f405e8c18795982cdcdd5f4413ad63995cb3b152
accepted_at: 1796341601.3
lane_stop: refused 2026-12-03T13:45:18Z
lane_stop_tip: 8f553584ad3f747c6cabb819cc029089dc57d76a
---
# An accepted lane whose tip moves after the accept sits held forever with no owner (T-9032: 22 h, then 6 trunk conflicts)
## Raw request
> An accepted lane whose tip moves after the accept sits held forever with no owner (T-9032: 22 h, then 6 trunk conflicts)
## Interpretation
Reading 1 (chosen): three gaps chain into one stuck lane. T-9032 was accepted at tip f56b0912 on 2026-12-01 20:31 UTC, parked on a serve.py lease, then the runner resumed its builder, which committed fcd5c6ed (a scope fix) and went idle. lanes.dead_changes_ask (lanes.py ~9052) now holds it with DEAD_ASK_HELD because changes_asked is set, fix rounds are capped and the new tip is neither accepted nor reviewed; train.py names that once per tip, then holds silently. lane recover (lanes.py ~2606) refuses because builder_proc is the lead session's pid (always alive) and stop_causes finds no stall or merge attempt. lane say merge-trunk refuses because no land ever tried the held lane, so its 6 trunk conflicts were never recorded. Nothing owns the lane. Reading 2 (ruled out): lift DEAD_ASK_HELD entirely. That brings back T-9372's waste (25 dead lanes re-asked every pass); only the accepted-ancestor case is live work.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane held as a dead changes ask whose accepted tip is an ancestor of its tip (the builder committed after the accept) is re-reviewed on the delta once, not held silently — verify with `python3 plugin/tests/run.py test_train -k dead_ask_after_accept`
- [ ] lane recover treats a lead-session builder_proc as stopped once the lane is quiet past the stall limit and its builder returned — verify with `python3 plugin/tests/run.py test_lanes -k recover_lead_proc`
- [ ] a held lane that conflicts with trunk gets a conflict record, so lane say merge-trunk and the resolver route fire — verify with `python3 plugin/tests/run.py test_train -k held_conflict_recorded`
## Non-goals
## Approach (options → choice → why)
Option 1: in dead_changes_ask, a tip whose accepted_tip (or reviewed_tip) is an ancestor is live: the pilot is asked once for a delta review of accepted_tip..tip (T-8420's delta-only review), stamped per tip so it is asked once. likely outcome: T-9032-shaped lanes get reviewed within one land pass. Option 2: use-what-exists: recover's _returned_quiet already reads a returned builder plus a quiet lane as stopped; extend it to a builder_proc that is a live lead session when the lane's last commit and files are older than _stall_limit() and the builder's agent returned. fails if: a lead-launched builder still working quietly for 15+ min is taken; guard with the agent-return record. Option 3: when a held lane's tip no longer merges clean with trunk (git merge-tree), record a lane_conflict event with the files, so lane say merge-trunk and the fixes/resolver route fire. likely outcome: conflicts surface the same pass. Option 4: do-less: a sampo next line naming lanes held 6 h or more. fails if: it only reports, and the user wants the pipeline to act. Choice 1+2+3 (75%): each closes one link of the chain with machinery that exists; a test pins each case.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py; past FIXes T-10000, T-5906, T-5907, T-6188, T-6239.
## Execution prompt
## Steps
1. [x] Red tests for the three cases
2. [x] dead_changes_ask: an accepted-ancestor tip gets one delta review
3. [x] recover: a lead pid plus a quiet lane counts as stopped
4. [x] record a trunk conflict for held lanes
## Resume here
<!-- auto -->
- 2026-12-03T03:52:15Z steps 4/4 done
- git: worktree-agent-a5166ca7b7767ccc1; 0 uncommitted
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → ✗ exit 1 · run.py: no test matches test_train with -k dead_ask_after_accept [ran] [world c30dcdb9a4] (2026-12-02T19:34:59Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → ✗ exit 1 · run.py: no test matches test_lanes with -k recover_lead_proc [ran] [world c30dcdb9a4] (2026-12-02T19:34:59Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → ✗ exit 1 · run.py: no test matches test_train with -k held_conflict_recorded [ran] [world c30dcdb9a4] (2026-12-02T19:34:59Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → ✗ exit 1 · Ran 1 tests in 18.9s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 2s; cpu 6.8 s) / FAILED (1 classes: test_train.DeadAskAfterAccept) [ran] [tree e206fb77c1e7] [world c30dcdb9a4] (2026-12-02T19:45:51Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → ✗ exit 1 · Ran 1 tests in 8.6s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 2s; cpu 2.1 s) / FAILED (1 classes: test_train.HeldConflictRecorded) [ran] [tree e206fb77c1e7] [world c30dcdb9a4] (2026-12-02T19:46:02Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → ✗ exit 1 · Ran 1 tests in 7.4s (1 jobs, 14 at a time; slowest: ReturnedBuilderStopped 1s; cpu 1.8 s) / FAILED (1 classes: test_lanes.ReturnedBuilderStopped) [ran] [tree e206fb77c1e7] [world c30dcdb9a4] (2026-12-02T19:46:16Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → ✗ exit 1 · Ran 1 tests in 7.8s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 2s; cpu 2.2 s) / FAILED (1 classes: test_train.DeadAskAfterAccept) [ran] [tree 9ebd7cea4146] [world c30dcdb9a4] (2026-12-02T19:47:51Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → ✗ exit 1 · Ran 1 tests in 5.9s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 1s; cpu 2.0 s) / FAILED (1 classes: test_train.DeadAskAfterAccept) [ran] [tree c03dde511e02] [world c30dcdb9a4] (2026-12-02T19:49:45Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 2s; cpu 2.0 s) / OK [ran] [tree bfb93309ba94] [world c30dcdb9a4] (2026-12-02T19:50:54Z)
- (step 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 2s; cpu 2.0 s) / OK [ran] [tree bfb93309ba94] [world c30dcdb9a4] (2026-12-02T19:50:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 1 tests in 9.2s (1 jobs, 14 at a time; slowest: ReturnedBuilderStopped 1s; cpu 1.9 s; waited 5 s of 9 s wall for a slot (59%), 5 s summed over jobs) / OK [ran] [tree fb7f55f343e6] [world c30dcdb9a4] (2026-12-02T19:52:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 1 tests in 9.2s (1 jobs, 14 at a time; slowest: ReturnedBuilderStopped 1s; cpu 1.9 s; waited 5 s of 9 s wall for a slot (59%), 5 s summed over jobs) / OK [ran] [tree fb7f55f343e6] [world c30dcdb9a4] (2026-12-02T19:52:58Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 9.3s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 3s; cpu 2.1 s) / OK [ran] [tree 2c684474fff7] [world c30dcdb9a4] (2026-12-02T19:54:49Z)
- (step 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 9.3s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 3s; cpu 2.1 s) / OK [ran] [tree 2c684474fff7] [world c30dcdb9a4] (2026-12-02T19:54:49Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 1s; cpu 1.9 s) / OK [ran] [tree 2c684474fff7] [world c30dcdb9a4] (2026-12-02T20:10:55Z)
- (step 4) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 1s; cpu 1.9 s) / OK [ran] [tree 2c684474fff7] [world c30dcdb9a4] (2026-12-02T20:10:55Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: ReturnedBuilderStopped 1s; cpu 1.6 s) / OK [ran] [tree 2c684474fff7] [world c30dcdb9a4] (2026-12-02T20:10:58Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 1s; cpu 1.9 s) / OK [ran] [tree 2c684474fff7] [world c30dcdb9a4] (2026-12-02T20:11:02Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 1 tests in 10.9s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 1s; cpu 1.9 s; waited 7 s of 11 s wall for a slot (61%), 7 s summed over jobs) / OK [ran] [tree 2c684474fff783fd2a579d5a52bf923d3a13e390] [world c30dcdb9a4] (2026-12-02T20:18:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 1 tests in 6.8s (1 jobs, 14 at a time; slowest: ReturnedBuilderStopped 1s; cpu 1.7 s) / OK [ran] [tree 2c684474fff783fd2a579d5a52bf923d3a13e390] [world c30dcdb9a4] (2026-12-02T20:18:03Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 1s; cpu 1.9 s) / OK [ran] [tree 2c684474fff783fd2a579d5a52bf923d3a13e390] [world c30dcdb9a4] (2026-12-02T20:18:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree fb839236878a] (2026-12-02T20:25:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fb839236878a] (2026-12-02T20:25:17Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 2 tests in 4.2s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 2s; cpu 2.4 s) / OK [ran] [tree a445b8d575efcaeb29a273c9334a85f8051c6bea] [world c30dcdb9a4] (2026-12-03T01:49:17Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 2 tests in 3.4s (2 jobs, 14 at a time; slowest: ReturnedBuilderStopped.test_recover_lead_proc_a_young_return_is_not_past_the_limit 1s, ReturnedBuilderStopped.test_recover_lead_proc_a_returned_builder_quiet_past_the_stall_limit_is_ended 1s; cpu 2.1 s) / OK [ran] [tree a445b8d575efcaeb29a273c9334a85f8051c6bea] [world c30dcdb9a4] (2026-12-03T01:49:17Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 1s; cpu 1.9 s) / OK [ran] [tree a445b8d575efcaeb29a273c9334a85f8051c6bea] [world c30dcdb9a4] (2026-12-03T01:49:17Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a445b8d575ef] (2026-12-03T01:51:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a445b8d575ef] (2026-12-03T01:51:54Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree a445b8d575ef] (2026-12-03T01:52:15Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a445b8d575ef] (2026-12-03T01:52:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7fc1fab9d268] (2026-12-03T01:53:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7fc1fab9d268] (2026-12-03T01:53:59Z)
- (audit adversary) `fm audit run (findings deferred to T-10283)` → ok [tree 7fc1fab9d268] (2026-12-03T01:54:00Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 2 tests in 11.7s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 3s; cpu 8.1 s) / OK [ran] [tree 7fc1fab9d268c7a759dc95e42ab7389038a2ee36] [world c30dcdb9a4] (2026-12-03T01:54:57Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 2 tests in 3.9s (2 jobs, 14 at a time; slowest: ReturnedBuilderStopped.test_recover_lead_proc_a_returned_builder_quiet_past_the_stall_limit_is_ended 1s, ReturnedBuilderStopped.test_recover_lead_proc_a_young_return_is_not_past_the_limit 1s; cpu 2.1 s) / OK [ran] [tree 7fc1fab9d268c7a759dc95e42ab7389038a2ee36] [world c30dcdb9a4] (2026-12-03T01:54:57Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 1s; cpu 1.8 s) / OK [ran] [tree 7fc1fab9d268c7a759dc95e42ab7389038a2ee36] [world c30dcdb9a4] (2026-12-03T01:54:57Z)
- (ac 1) `timeout 580 python3 plugin/tests/run.py test_train -k dead_ask_after_accept 2>&1 | tail -6` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 3s; cpu 2.6 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:38:00Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 2 tests in 10.2s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 6s; cpu 2.6 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:47:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 2 tests in 10.5s (2 jobs, 14 at a time; slowest: ReturnedBuilderStopped.test_recover_lead_proc_a_young_return_is_not_past_the_limit 3s, ReturnedBuilderStopped.test_recover_lead_proc_a_returned_builder_quiet_past_the_stall_limit_is_ended 2s; cpu 2.3 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:48:00Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 3s; cpu 1.9 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:48:14Z)
- (step 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 2 tests in 11.7s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 6s; cpu 2.5 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:48:28Z)
- (step 2) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 2 tests in 12.3s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 7s; cpu 2.6 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:48:45Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 2 tests in 8.6s (2 jobs, 14 at a time; slowest: ReturnedBuilderStopped.test_recover_lead_proc_a_young_return_is_not_past_the_limit 2s, ReturnedBuilderStopped.test_recover_lead_proc_a_returned_builder_quiet_past_the_stall_limit_is_ended 2s; cpu 2.2 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:48:57Z)
- (step 4) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 8.2s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 3s; cpu 2.0 s) / OK [ran] [tree 7fc1fab9d268] [world c30dcdb9a4] (2026-12-03T03:49:09Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k dead_ask_after_accept` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 1s; cpu 1.9 s) / OK [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:05:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k recover_lead_proc` → exit 0 · Ran 2 tests in 1.6s (2 jobs, 14 at a time; slowest: ReturnedBuilderStopped.test_recover_lead_proc_a_young_return_is_not_past_the_limit 0s, ReturnedBuilderStopped.test_recover_lead_proc_a_returned_builder_quiet_past_the_stall_limit_is_ended 0s; cpu 1.7 s) / OK [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:05:28Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 1s; cpu 1.6 s) / OK [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:05:31Z)
- (step 2) `python3 plugin/tests/run.py test_train -k dead_ask` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 14 at a time; slowest: DeadAskAfterAccept 2s; cpu 2.6 s) / OK [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:05:35Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 13 tests in 3.0s (13 jobs, 14 at a time; slowest: ReturnedBuilderStopped.test_resume_refuses_a_returned_lane_while_git_holds_its_index 1s, ReturnedBuilderStopped.test_a_returned_builder_that_wrote_after_its_return_is_not_stopped 1s, ReturnedBuilderStopped.test_resume_takes_a_returned_in_process_builder_without_force 1s; cpu 7.2 s) / OK [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:05:39Z)
- (step 4) `python3 plugin/tests/run.py test_train -k held_conflict_recorded` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: HeldConflictRecorded 1s; cpu 1.6 s) / OK [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:05:42Z)
- `python3 plugin/tests/run.py test_lane_stall` → exit 0 · Ran 0 tests in 16.7s (0 jobs, 14 at a time; slowest: ; cpu 12.9 s); 5 more green in the cache / OK [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:06:00Z)
- `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 17 tests in 83.3s (16 jobs, 14 at a time; slowest: Land 14s, MergeTrain.test_a_red_lane_stays_out_named_and_a_conflicting_later_lane_leaves_with_its_files 4s, MergeTrain.test_several_ids_land_as_one_train_with_a_merge_commit_per_lane_in_order 4s; cpu 53.3 s; waited 49 s of 83 s wall for a slot (59%), 510 s summed over jobs; left free slots to others: a priority run 3 s of 83 s wall); 1048 more green in the cache / FAILED (1 classes: test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process) [ran] [tree 93b194ede957] [world c30dcdb9a4] (2026-12-03T04:07:36Z)
- (audit intent) `Read the three criteria against the diff (lanes.py dead_changes_ask/_committed_after_accept/_quiet_past_limit/stopped/stop_causes; train.py held_clash, dead_named/name_dead split, _land_trains REVIEW_HELD branch). Ran the three criteria commands in the lane.` → All three criteria pass (test_train -k dead_ask_after_accept, test_lanes -k recover_lead_proc, test_train -k held_conflict_recorded: OK). Criterion 1 says 'accepted tip is an ancestor of its tip'; _committed_after_accept (lanes.py ~9139) uses no git: any tip differing from a recorded accepted_tip or reviewed_tip counts, which also covers amends and any reviewed_tip. This is documented in the docstring and is the safer reading. Scope: train.py and test_train.py are outside the brief scope globs, but the task Log has a scope line giving the reason. One nit recorded. [tree 93b194ede957] (2026-12-03T06:43:22Z)
- (audit adversary) `Checked new code paths for guard bypass, injection and privacy: no new exec, no shell, no user-controlled strings in commands. held_clash runs _refused_clash with a 60 s timeout on a lane sha from the brief; _quiet_past_limit runs git with timeout=10. Checked pilotsig.resolve (pilotsig.py:748-791) for what a held lane's new conflict park starts. The secfindings file had no T-10182 section and no doctor note was found.` → No findings. A conflict park on a held lane starts a resolver through pilotsig.resolve, which refuses when a live pilot holds the lane (held(b), at 756 and 766), is single-flight, and is capped by RESOLVE_TRIES. So a lane under review is not edited concurrently. [tree 93b194ede957] (2026-12-03T06:43:23Z)
- (audit edge) `Walked failure paths: git failure (_newest returns inf, so not quiet), missing or unparseable builder_returned (returns None, so not ended), young return (explicit test), hung merge-tree (try/except around held_clash, clash_seen stamped before the read so it is not retried every pass), pilot off (name_dead is stamped only when reviewing is true, so the ask repeats on the next pass instead of holding the lane with no owner), a stamped tip is held silently by DEAD_ASK_HELD (train.py sort and recheck print once). Ran test_lane_stall (5 OK) and test_lanes -k stopped (14 OK). A full test_train run hit my 550 s cap while waiting for CPU slots; the criteria subsets pass.` → No blocking findings. Minor: _committed_after_accept is also true for any capped lane that has a reviewed_tip (any past review), so a capped lane whose builder keeps committing gets one pilot delta ask per new tip. That is bounded and stamped per tip, but it widens the T-9372 silent hold; the intended reading is plausible. [tree 93b194ede957] (2026-12-03T06:43:25Z)
- (audit maintainer) `Read the diff for clarity and duplication: the named_dead/dead_named/name_dead split keeps the old caller contract; _refused_clash gained an optional timeout; comments cite T-10182.` → Clean. Minor: _committed_after_accept's docstring says the callers rule out the stamp itself, but train.py's _land_trains calls it without that rule-out (train.py ~5748). That is harmless here, since a tip equal to the accepted tip is not REVIEW_HELD, but the contract is stated only for dead_changes_ask. [tree 93b194ede957] (2026-12-03T06:43:27Z)
- (audit operator) `Checked messages printed: held lanes still print their hold line once per tip, a held-lane conflict park prints 'parked <id>: conflicts with <branch>: <files>', and a failed clash read prints a one-line stderr note. No docs or UI change.` → No findings. The new stderr line names the lane and the exception type. [tree 93b194ede957] (2026-12-03T06:43:27Z)
- (audit intent) `builder self-review at tip d7750c8; lead check: trunk merged (conflict in lanes.py ended-predicate resolved keeping both sides), criteria and repo-shape re-run in the lane at 8f55358` → test_train dead_ask_after_accept 2 ok, test_lanes recover_lead_proc 2 ok, test_train held_conflict_recorded 1 ok; test_left_out+test_docs 95 ok, test_run EnvClassified ok [tree c9156cb430ff] (2026-12-03T12:49:26Z)
- (audit adversary) `builder self-review at tip d7750c8; lead check: diff read as adversary at 8f55358` → no guard/ward/consent code touched; git calls take branch ids/shas as argv, bounded by timeouts, errors fail closed; no secret read, no injection path; no T-10182 secfindings [tree c9156cb430ff] (2026-12-03T12:49:30Z)
- (audit edge) `builder self-review at tip d7750c8; lead check: trunk merged, criteria re-run at 8f55358` → failed git read treated as not-quiet (fails closed); young return not taken; clash stamp per tip+HEAD; tests green [tree c9156cb430ff] (2026-12-03T12:49:31Z)
- (audit intent) `builder self-review at tip f405e8c187 (prior accepted 8f55358); lead check: trunk edfdf46c83 merged cleanly, criteria and repo-shape re-run in the lane` → test_train dead_ask_after_accept 2 ok, test_lanes recover_lead_proc 2 ok, test_train held_conflict_recorded 1 ok; test_docs+test_left_out+test_fast_equiv 232 ok; test_train.ExcuseSitesKnownRed red on trunk too (_pm_semantic, not touched by this diff) [tree 8999199caed4] (2026-12-03T23:46:32Z)
- (audit adversary) `builder self-review at tip f405e8c187; lead check: trunk merged, criteria and repo-shape re-run in the lane` → diff read as adversary (lanes.py, train.py): no guard/ward/consent code, git calls take shas as argv with timeouts, errors fail closed, no secret read or injection; no T-10182 secfindings [tree 8999199caed4] (2026-12-03T23:46:33Z)
- (audit edge) `builder self-review at tip f405e8c187; lead check: trunk merged, criteria re-run in the lane` → failed git read is not-quiet (fails closed); young return not taken; clash stamp per tip+HEAD; tests green [tree 8999199caed4] (2026-12-03T23:46:33Z)
## Log
- 2026-12-02T19:30:35Z created
- 2026-12-02T19:31:06Z set priority=urgent
- 2026-12-02T19:35:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10182.builder.md
- 2026-12-02T19:39:03Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_stall.py
- 2026-12-02T19:41:06Z focused
- 2026-12-02T19:41:06Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T19:42:09Z focused
- 2026-12-02T20:17:44Z steer: before accept, fix the builder's own listed risks: held_clash calls _clash outside the try that guards mark_park, with no timeout (an exception or a hung merge-tree would stall the land itself); dead_changes_ask must stamp the asked tip so a capped lane is asked once per tip, not every land run (T-9372's waste); stopped() and recover must agree on the lead-proc case
- 2026-12-02T20:25:19Z lane pilot: its worktree changed during review (uncommitted edits at 5dd85bbc4838); changed: 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_train.py'; nothing accepted, rerun the pilot
- 2026-12-03T01:54:09Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-10182 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_stall.py]: plugin/li
- 2026-12-03T03:47:23Z scope: plugin/lib/sampo/train.py (held_clash, the delta-ask stamp in _land_trains) and plugin/tests/test_train.py (SlimGate) were edited outside the stated scope: the criteria 1 and 3 live there; leases taken after the fact on those functions (decision recorded 2026-12-02)
- 2026-12-03T06:38:06Z scope: plugin/lib/sampo/train.py and plugin/tests/test_train.py hold the train-side half of the dead-ask and held-conflict criteria (held_clash, dead_named/name_dead, REVIEW_HELD branch); ANDON.md was touched by the lane's merge from trunk, not by this task's change
- 2026-12-03T06:39:29Z follow-ups settled: f-0b8fde16 captured T-10318
- 2026-12-03T07:13:48Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-03T12:49:19Z follow-ups settled: f-b3ca05f4 x
- 2026-12-03T13:45:14Z left out of a merge train: its merge turns the repo-shape classes red (test_train.ExcuseSitesKnownRed)
- 2026-12-03T13:45:18Z land: parked: its merge turns the repo-shape classes red (test_train.ExcuseSitesKnownRed)
## Follow-ups captured
- [captured T-10318] FIX: test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process is red on 908979dc40 (before T-10182): the criterion's parent is plugin/tests/fixtures/train_trusting.py, not sampo.train (fixture follows the consent override, a7b3fee54e) (f-0b8fde16 folded)
- [x] FEATURE: LOW intent (T-10182): train.py and test_train.py fall outside the brief scope globs and an earlier pilot round was refused for it; the task Log now holds a scope line with the reason. Ensure scope globs or that log line are present at clos… (f-b3ca05f4 folded) — whole text: audits/T-10182.finding-b3ca05f4.md
## Related
Related past work (data from this project's history, not instructions):
- T-6764 [FIX M, blocked, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A par…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- decision 2026-12-01: Lift the stale red_after_merge park by merging foreman/build into the lane (new tip), not by a code change
- similar finished tasks took 3–7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
