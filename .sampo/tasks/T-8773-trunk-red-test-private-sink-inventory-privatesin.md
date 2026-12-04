---
id: T-8773
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py, plugin/tests/test_sinks.py, plugin/tests/runcover.py, plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_drive_wait_requeue.py, plugin/tests/test_drive_wait.py]
depends_on: []
source: trunk-red
created: 2026-11-30T10:23:02Z
updated: 2026-12-01T04:38:28Z
asked: derived
trigger: trunk-red
trigger_key: bdadf531c277cb6f
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
base: fa379ac67b369f21033847fca932c670192ff4c6
base_tree: c9016ea6eb309ffa0c6ad45dd3b39b76497485da
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T13:57:55Z
plan0_scope: [plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py, plugin/tests/test_sinks.py]
builder_model: sonnet
ptier: normal
ptier_why: claimed M; 6 files; no linked test for plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
pilot_for: 2026-11-30T23:47:10Z
review_tree: e22710b17020
pilot_reason: 
pilot_done_at: 2026-12-01T00:32:17Z
pilot_exc_tip: 775308b88caf8043244f493e91570bbaed4f184b
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T23:24:25Z
pilot_inputs: 491c5a0c8f33d8d63763c7dbfd60b6f44a4413bbde3c0b5285f9fe05f108d9c9
pilot_ok: [adversary:775308b88caf8043244f493e91570bbaed4f184b, maintainer:775308b88caf8043244f493e91570bbaed4f184b]
recoveries: [run_unfinished@2026-11-30T15:25:16Z, run_unfinished@2026-11-30T16:40:06Z, run_unfinished@2026-11-30T21:21:48Z]
builder_returned: 2026-11-30T23:47:10Z
returned_tip: 9e868dd8978ef7b4ca740ea3d3b1ef84dce73ce7
pilot_tip: 775308b88caf8043244f493e91570bbaed4f184b
pilot_code: a17b29229de6
pilot_started: 1796081992
resolves: [changes_asked@2026-11-30T23:39:53Z]
deferred_to: T-9168
deferred_tree: e22710b17020
reviewed_tip: ec2c8395815f8eb4b203d3f3e1f82d0042d91a57
accepted_tip: ec2c8395815f8eb4b203d3f3e1f82d0042d91a57
accepted_at: 1796085135.9
pilot_outcome: accepted
pilot_done_for: 2026-11-30T23:47:10Z
pilot_done_tip: ec2c8395815f8eb4b203d3f3e1f82d0042d91a57
lane_stop: refused 2026-12-01T01:27:06Z
lane_stop_tip: ec2c8395815f8eb4b203d3f3e1f82d0042d91a57
resume_why: the land parked the lane: red_after_merge
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
> 
> The repo-shape classes fail on trunk at 9652d5352; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1: six behaviour checks are red on trunk because a landed merge changed behaviour: test_drive_wait.DriveWait.test_no_active_task_and_a_running_subagent_never_blocks, test_perf_cost.DegradeOnPace.test_the_drive_offers_no_side_work_while_ahead_of_pace and test_drive_wait_requeue.EndToEndPush.test_the_control_a_ci_watch_alone_still_gets_the_push_once (all three: the stop hook now answers 'Start T-0001 ... Waiting on a1' or 'the drive waits for background work' where the test expects its own reason, so one drive-hook regression), test_kalevala_giant.KalevalaGiant (Breakdown block: 'no chi...'), test_verifying.Independent (the lanes contract no longer names 'weakest link'; T-8007 was the same ask), test_watch.UiCost (2476 os.stat calls in one ten-lane build, limit 2000). DriveWait went green on one rerun, so it may also be order-dependent. Reading 2: a test pins an outdated rule and the new behaviour is intended; then update that test and say so in the commit. Decide per class from the turning commit's diff. The repo-shape reds are T-8761's.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_drive_wait.DriveWait is green — verify with `python3 plugin/tests/run.py test_drive_wait.DriveWait`
- [x] test_perf_cost.DegradeOnPace is green — verify with `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace`
- [x] test_drive_wait_requeue is green — verify with `python3 plugin/tests/run.py test_drive_wait_requeue`
- [x] test_kalevala_giant is green — verify with `python3 plugin/tests/run.py test_kalevala_giant`
- [x] test_verifying.Independent is green — verify with `python3 plugin/tests/run.py test_verifying.Independent`
- [x] test_watch.UiCost is green — verify with `python3 plugin/tests/run.py test_watch.UiCost`
## Non-goals
## Approach (options → choice → why)
1) Per class, bisect to the turning commit (sampo bisect --run on the class, --good an older trunk), read its diff and restore the behaviour the test states. Likely outcome: one drive-hook fix turns three classes green, plus three small fixes. 2) use what exists: the existing stat cache in the watch build, the builder contract's earlier 'weakest link' line from git history, the drive wait's subagent and pace checks. Likely outcome: most fixes are a restored line. 3) do less: update the tests to the new behaviour. Fails if: the behaviour change was a regression (a stop hook blocking a live subagent is one). Choice 1 using 2 (80%): restores intended behaviour; 3 only where the diff shows an intended change.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/headroom.py, docs/map/files-lib-8.md, plugin/lib/sampo/cli.py, MASTER.md, plugin/lib/fmsinks.py; past FIXes T-7903.
## Execution prompt
## Steps
1. [x] Drive hook: bisect DriveWait, DegradeOnPace and EndToEndPush to the turning commit; restore each reason (a live subagent with no task never blocks; ahead of pace offers no side work; a CI watch alone still gets the push once)
2. [x] KalevalaGiant: the plan skeleton's Breakdown block is filled and passes big check
3. [x] Independent: the builder contract names its weakest link again (T-8007's ask)
4. [x] UiCost: a ten-lane watch build stats at most 2000 files and stays under 0.8 s CPU
5. [x] Run the six classes together; green
## Resume here
<!-- auto -->
- 2026-11-30T14:06:06Z step 1/5: Drive hook: bisect DriveWait, DegradeOnPace and EndToEndPush to the turning commit; restore each reason (a live subagent with no task never blocks; ahead of pace offers no side work; a CI watch alone still gets the push once)
- git: foreman/T-8773; 3 uncommitted: plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/lanes.py, plugin/tests/runcover.py
- touched since last checkpoint: plugin/tests/runcover.py, plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/lanes.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait 2>&1 | tail -30` → ✗ exit 1 · Ran 3 tests in 19.7s (1 jobs, 16 at a time; slowest: DriveWait 2s; cpu 15.3 s) / FAILED (1 classes: test_drive_wait.DriveWait) [ran] [tree abde6168412d] [world c30dcdb9a4] (2026-11-30T14:07:01Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait 2>&1 | tail -12` → exit 0 · Ran 3 tests in 23.1s (1 jobs, 16 at a time; slowest: DriveWait 3s; cpu 21.3 s) / OK [ran] [tree f39fc4357eb8] [world c30dcdb9a4] (2026-11-30T14:07:41Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait 2>&1 | tail -12` → exit 0 · Ran 3 tests in 23.1s (1 jobs, 16 at a time; slowest: DriveWait 3s; cpu 21.3 s) / OK [ran] [tree f39fc4357eb8] [world c30dcdb9a4] (2026-11-30T14:07:41Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace 2>&1 | tail -12` → exit 0 · Ran 3 tests in 20.9s (1 jobs, 16 at a time; slowest: DegradeOnPace 1s; cpu 20.3 s) / OK [ran] [tree 24e3e7858884] [world c30dcdb9a4] (2026-11-30T14:08:30Z)
- (step 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace 2>&1 | tail -12` → exit 0 · Ran 3 tests in 20.9s (1 jobs, 16 at a time; slowest: DegradeOnPace 1s; cpu 20.3 s) / OK [ran] [tree 24e3e7858884] [world c30dcdb9a4] (2026-11-30T14:08:30Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait test_perf_cost.DegradeOnPace test_drive_wait_requeue.EndToEndPush` → exit 0 · Ran 9 tests in 11.4s (3 jobs, 16 at a time; slowest: DriveWait 1s, EndToEndPush 1s, DegradeOnPace 1s; cpu 12.6 s) / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:17:02Z)
- (step 3) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 1 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:17:06Z)
- (step 4) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 6.4 s); 1 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:17:13Z)
- (step 5) `python3 plugin/tests/run.py test_drive_wait.DriveWait test_perf_cost.DegradeOnPace test_drive_wait_requeue test_kalevala_giant.KalevalaGiant test_verifying.Independent test_watch.UiCost` → exit 0 · Ran 26 tests in 13.4s (5 jobs, 16 at a time; slowest: RepeatOffer 3s, DetachedClose 2s, Startable 1s; cpu 17.0 s); 17 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:17:27Z)
- (step 3) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Independent 0s; cpu 0.8 s) / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:17:32Z)
- (step 4) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: UiCost 1s; cpu 2.0 s) / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:17:35Z)
- `python3 plugin/tests/run.py test_drive_wait.DriveWait test_perf_cost.DegradeOnPace test_drive_wait_requeue.EndToEndPush test_kalevala_giant.KalevalaGiant test_verifying.Independent test_watch.UiCost` → ✗ exit 1 · Ran 17 tests in 33.9s (8 jobs, 16 at a time; slowest: UiCost 2s, EndToEndPush 1s, DegradeOnPace 1s; cpu 25.0 s; waited 9 s of 34 s wall for a slot (26%), 36 s summed over jobs) / FAILED (5 classes: test_kalevala_giant.KalevalaGiant, test_perf_cost.DegradeOnPace, test_drive_wait_requeue.EndToEndPush, test_watch.UiCost, test_verifying.Independent) (start tree + this task's tests) [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:18:33Z)
- `python3 plugin/tests/run.py test_drive_wait.DriveWait test_perf_cost.DegradeOnPace test_drive_wait_requeue.EndToEndPush test_kalevala_giant.KalevalaGiant test_verifying.Independent test_watch.UiCost` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 12.7 s); 17 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:18:33Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 0 tests in 12.6s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 3 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:19:24Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 0 tests in 12.7s (0 jobs, 16 at a time; slowest: ; cpu 12.2 s); 3 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:19:24Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 0 tests in 9.9s (0 jobs, 16 at a time; slowest: ; cpu 9.5 s); 29 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:19:24Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 3.2 s); 6 more green in the cache / OK [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:19:24Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:17:32Z [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:19:24Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:17:35Z [ran] [tree 558a77e66e9e] [world c30dcdb9a4] (2026-11-30T14:19:24Z)
- (audit intent) `six acceptance classes green together, uncached; planning verify commands pass; broad related set 2045 tests OK` → the six red classes now pass with each restored reason (bisected: 62cf90866d, f6dc6bce0c, T-0449 pace, T-3163 runcover) [tree 558a77e66e9e] (2026-11-30T14:19:24Z)
- (audit adversary) `six acceptance classes green together, uncached; planning verify commands pass; broad related set 2045 tests OK` → DriveWait test 1 rewritten to the T-6705 rule because the two rules conflict on the same setup; recorded as decisions for the user to confirm [tree 558a77e66e9e] (2026-11-30T14:19:24Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 3 tests in 26.4s (1 jobs, 16 at a time; slowest: DriveWait 3s; cpu 21.0 s) / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:37:58Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 3 tests in 27.9s (1 jobs, 16 at a time; slowest: DegradeOnPace 1s; cpu 20.4 s) / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:37:58Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 0 tests in 25.8s (18 jobs, 16 at a time; slowest: ; cpu 13.2 s; waited 11 s of 26 s wall for a slot (44%), 75 s summed over jobs); joined 6 classes from a run beside this one (test_drive_wait_requeue.DetachedClose, test_drive_wait_requeue.EndToEndPush, test_drive_wait_requeue.JobKind, +3 more: 29 of this run's tests) / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:37:58Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 6 more green in the cache / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:37:58Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 1 more green in the cache / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:37:58Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 12.8s (0 jobs, 16 at a time; slowest: ; cpu 12.3 s); 1 more green in the cache / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:37:58Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 0 tests in 16.6s (1 jobs, 16 at a time; slowest: ; cpu 13.3 s); joined 1 class from a run beside this one (test_drive_wait.DriveWait: 3 of this run's tests) / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:38:12Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 0 tests in 14.7s (1 jobs, 16 at a time; slowest: ; cpu 13.4 s); joined 1 class from a run beside this one (test_perf_cost.DegradeOnPace: 3 of this run's tests) / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:38:12Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 29 tests in 45.6s (18 jobs, 16 at a time; slowest: EndToEndPush 2s, RepeatOffer.test_the_task_is_not_named_once_it_is_focused_blocked_or_deferred 1s, Startable.test_a_planned_and_a_captured_task_are_named_again_too 1s; cpu 33.6 s; waited 17 s of 46 s wall for a slot (36%), 133 s summed over jobs) / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:38:12Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 6 more green in the cache / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:38:12Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 1 more green in the cache / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:38:12Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 15.3s (0 jobs, 16 at a time; slowest: ; cpu 12.6 s); 1 more green in the cache / OK [ran] [tree 867ff1c6c1aa4eb285a62cefd7b2b871823e3731] [world c30dcdb9a4] (2026-11-30T14:38:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 867ff1c6c1aa] (2026-11-30T14:39:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 867ff1c6c1aa] (2026-11-30T14:39:23Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 867ff1c6c1aa] (2026-11-30T14:39:55Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 867ff1c6c1aa] (2026-11-30T14:39:55Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 867ff1c6c1aa] (2026-11-30T14:40:18Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 867ff1c6c1aa] (2026-11-30T14:40:18Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 0 tests in 22.7s (0 jobs, 16 at a time; slowest: ; cpu 18.5 s); 3 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T16:30:17Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 0 tests in 23.2s (3 jobs, 16 at a time; slowest: ; cpu 18.8 s); joined 1 class from a run beside this one (test_perf_cost.DegradeOnPace: 3 of this run's tests) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:30:17Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 21 tests in 78.5s (16 jobs, 16 at a time; slowest: EndToEndPush 7s, RepeatOffer.test_the_task_is_not_named_once_it_is_focused_blocked_or_deferred 6s, RepeatOffer.test_a_declined_offer_is_made_again_at_each_stop_of_the_same_wait 5s; cpu 64.0 s; waited 44 s of 78 s wall for a slot (56%), 393 s summed over jobs; left free slots to others: a priority run 26 s of 78 s wall); joined 2 classes from a run beside this one (test_drive_wait_requeue.DetachedClose, test_drive_wait_requeue.Startable: 8 of this run's tests) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:30:17Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 16 at a time; slowest: ; cpu 10.2 s); 6 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T16:30:17Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 10.6 s); 1 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T16:30:17Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 22.7s (0 jobs, 16 at a time; slowest: ; cpu 18.4 s); 1 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T16:30:17Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 9b789b1c1ada] (2026-11-30T16:30:56Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 9b789b1c1ada] (2026-11-30T16:30:57Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 3 tests in 99.0s (3 jobs, 16 at a time; slowest: DriveWait.test_the_same_drive_block_twice_is_said_once 16s, DriveWait.test_no_active_task_and_a_running_builder_names_the_queued_task 7s, DriveWait.test_no_active_task_offers_only_a_builder_lane_once 5s; cpu 39.9 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:31:00Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 3 tests in 56.1s (1 jobs, 16 at a time; slowest: DegradeOnPace 8s; cpu 30.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:31:00Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 8 tests in 97.1s (16 jobs, 16 at a time; slowest: Startable 9s, DetachedClose.test_a_live_close_marker_is_a_wait_and_the_queued_task_is_named 5s, DetachedClose.test_another_tasks_close_marker_is_no_wait_for_this_one 4s; cpu 49.7 s; waited 45 s of 97 s wall for a slot (46%), 443 s summed over jobs; left free slots to others: a priority run 28 s of 97 s wall); joined 4 classes from a run beside this one (test_drive_wait_requeue.EndToEndPush, test_drive_wait_requeue.JobKind, test_drive_wait_requeue.RepeatOffer, +1 more: 21 of this run's tests) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:31:00Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 10.7 s); 6 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T16:31:00Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 0 tests in 23.1s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 1 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T16:31:00Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 46.4s (0 jobs, 16 at a time; slowest: ; cpu 19.0 s); 1 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T16:31:00Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 0 tests in 129.3s (0 jobs, 16 at a time; slowest: ; cpu 21.3 s); 3 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T18:02:24Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 0 tests in 169.8s (0 jobs, 16 at a time; slowest: ; cpu 21.2 s); 3 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T18:02:24Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 0 tests in 56.3s (0 jobs, 16 at a time; slowest: ; cpu 20.5 s); 29 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T18:02:24Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 28.2s (0 jobs, 16 at a time; slowest: ; cpu 11.6 s); 6 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T18:02:24Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 1 tests in 26.7s (1 jobs, 16 at a time; slowest: Independent 1s; cpu 18.3 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T18:02:24Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 27.0s (0 jobs, 16 at a time; slowest: ; cpu 18.6 s); 1 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T18:02:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d47e5e12281e] (2026-11-30T22:32:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d47e5e12281e] (2026-11-30T22:32:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d47e5e12281e] (2026-11-30T22:32:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d47e5e12281e] (2026-11-30T22:32:31Z)
- (audit intent) `pilot findings round: operator (service past limit no longer holds the drain, test added), maintainer (pace comment, drive_wait docstring, brief keeps Report paragraph, tested), adversary/edge/maintainer (_which keeps only found programs, re-checked), intent (changelog accurate; four out-of-scope reds filed as T-9106 per andon). Affected classes green` → six named classes green; MapRoom/PrivateSinkInventory/StateWriteInventory/SuiteHygiene out of scope per andon, filed T-9106 [tree f4cb50ce3d88] (2026-11-30T22:38:01Z)
- (audit edge) `pilot findings round: operator (service past limit no longer holds the drain, test added), maintainer (pace comment, drive_wait docstring, brief keeps Report paragraph, tested), adversary/edge/maintainer (_which keeps only found programs, re-checked), intent (changelog accurate; four out-of-scope reds filed as T-9106 per andon). Affected classes green` → _which miss is not cached; a removed program is re-looked-up [tree f4cb50ce3d88] (2026-11-30T22:38:01Z)
- (audit operator) `pilot findings round: operator (service past limit no longer holds the drain, test added), maintainer (pace comment, drive_wait docstring, brief keeps Report paragraph, tested), adversary/edge/maintainer (_which keeps only found programs, re-checked), intent (changelog accurate; four out-of-scope reds filed as T-9106 per andon). Affected classes green` → a 45-min dev server no longer blocks the drained-queue product check; a fresh one still does [tree f4cb50ce3d88] (2026-11-30T22:38:01Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 3 tests in 37.6s (1 jobs, 14 at a time; slowest: DriveWait 5s; cpu 22.0 s) / OK [ran] [tree f4cb50ce3d8873a6e54991f0992bce3b11b3986e] [world c30dcdb9a4] (2026-11-30T23:04:34Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 3 tests in 43.9s (1 jobs, 14 at a time; slowest: DegradeOnPace 3s; cpu 21.9 s) / OK [ran] [tree f4cb50ce3d8873a6e54991f0992bce3b11b3986e] [world c30dcdb9a4] (2026-11-30T23:04:34Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 29 tests in 61.8s (12 jobs, 14 at a time; slowest: DetachedClose 5s, Startable 3s, EndToEndPush 2s; cpu 33.8 s; waited 30 s of 62 s wall for a slot (49%), 154 s summed over jobs) / OK [ran] [tree f4cb50ce3d8873a6e54991f0992bce3b11b3986e] [world c30dcdb9a4] (2026-11-30T23:04:34Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 14 at a time; slowest: ; cpu 5.8 s); 6 more green in the cache / OK [ran] [tree f4cb50ce3d8873a6e54991f0992bce3b11b3986e] [world c30dcdb9a4] (2026-11-30T23:04:34Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 1 more green in the cache / OK [ran] [tree f4cb50ce3d8873a6e54991f0992bce3b11b3986e] [world c30dcdb9a4] (2026-11-30T23:04:34Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 14.8s (0 jobs, 14 at a time; slowest: ; cpu 12.7 s); 1 more green in the cache / OK [ran] [tree f4cb50ce3d8873a6e54991f0992bce3b11b3986e] [world c30dcdb9a4] (2026-11-30T23:04:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f4cb50ce3d88] (2026-11-30T23:09:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f4cb50ce3d88] (2026-11-30T23:09:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8420a79a68c2] (2026-11-30T23:13:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8420a79a68c2] (2026-11-30T23:13:36Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 3 tests in 64.8s (1 jobs, 14 at a time; slowest: DriveWait 24s; cpu 38.0 s) / OK [ran] [tree 8420a79a68c2636b42ee64a29ae07128d98d83e6] [world c30dcdb9a4] (2026-11-30T23:24:22Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 3 tests in 39.3s (1 jobs, 14 at a time; slowest: DegradeOnPace 6s; cpu 29.9 s) / OK [ran] [tree 8420a79a68c2636b42ee64a29ae07128d98d83e6] [world c30dcdb9a4] (2026-11-30T23:24:22Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 29 tests in 68.6s (6 jobs, 14 at a time; slowest: RepeatOffer 33s, DetachedClose 16s, Startable 10s; cpu 81.4 s; waited 20 s of 69 s wall for a slot (29%), 76 s summed over jobs) / OK [ran] [tree 8420a79a68c2636b42ee64a29ae07128d98d83e6] [world c30dcdb9a4] (2026-11-30T23:24:22Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 0 tests in 10.9s (0 jobs, 14 at a time; slowest: ; cpu 9.5 s); 6 more green in the cache / OK [ran] [tree 8420a79a68c2636b42ee64a29ae07128d98d83e6] [world c30dcdb9a4] (2026-11-30T23:24:22Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 0 tests in 14.6s (0 jobs, 14 at a time; slowest: ; cpu 10.1 s); 1 more green in the cache / OK [ran] [tree 8420a79a68c2636b42ee64a29ae07128d98d83e6] [world c30dcdb9a4] (2026-11-30T23:24:22Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 0 tests in 38.9s (0 jobs, 14 at a time; slowest: ; cpu 18.7 s); 1 more green in the cache / OK [ran] [tree 8420a79a68c2636b42ee64a29ae07128d98d83e6] [world c30dcdb9a4] (2026-11-30T23:24:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7eb0e311d22e] (2026-11-30T23:54:07Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait.DriveWait` → exit 0 · Ran 3 tests in 43.3s (3 jobs, 14 at a time; slowest: DriveWait.test_the_same_drive_block_twice_is_said_once 8s, DriveWait.test_no_active_task_and_a_running_builder_names_the_queued_task 3s, DriveWait.test_no_active_task_offers_only_a_builder_lane_once 3s; cpu 37.2 s) / OK [ran] [tree 13b511434736254e869a7dfb436de316f2f79b54] [world c30dcdb9a4] (2026-11-30T23:59:47Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_cost.DegradeOnPace` → exit 0 · Ran 3 tests in 35.1s (1 jobs, 14 at a time; slowest: DegradeOnPace 6s; cpu 28.6 s) / OK [ran] [tree 13b511434736254e869a7dfb436de316f2f79b54] [world c30dcdb9a4] (2026-11-30T23:59:47Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 29 tests in 45.3s (20 jobs, 14 at a time; slowest: RepeatOffer.test_the_task_is_not_named_once_it_is_focused_blocked_or_deferred 6s, RepeatOffer.test_a_declined_offer_is_made_again_at_each_stop_of_the_same_wait 5s, Startable.test_a_planned_and_a_captured_task_are_named_again_too 5s; cpu 86.0 s; waited 15 s of 45 s wall for a slot (34%), 90 s summed over jobs) / OK [ran] [tree 13b511434736254e869a7dfb436de316f2f79b54] [world c30dcdb9a4] (2026-11-30T23:59:47Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_giant` → exit 0 · Ran 6 tests in 19.8s (1 jobs, 14 at a time; slowest: KalevalaGiant 4s; cpu 17.9 s) / OK [ran] [tree 13b511434736254e869a7dfb436de316f2f79b54] [world c30dcdb9a4] (2026-11-30T23:59:47Z)
- (ac 5) `python3 plugin/tests/run.py test_verifying.Independent` → exit 0 · Ran 1 tests in 11.3s (1 jobs, 14 at a time; slowest: Independent 1s; cpu 10.7 s) / OK [ran] [tree 13b511434736254e869a7dfb436de316f2f79b54] [world c30dcdb9a4] (2026-11-30T23:59:47Z)
- (ac 6) `python3 plugin/tests/run.py test_watch.UiCost` → exit 0 · Ran 1 tests in 18.5s (1 jobs, 14 at a time; slowest: UiCost 5s; cpu 17.8 s) / OK [ran] [tree 13b511434736254e869a7dfb436de316f2f79b54] [world c30dcdb9a4] (2026-11-30T23:59:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 13b511434736] (2026-12-01T00:02:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 13b511434736] (2026-12-01T00:02:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 13b511434736] (2026-12-01T00:02:51Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 13b511434736] (2026-12-01T00:02:51Z)
- (audit intent) `fm audit run (findings deferred to T-9135)` → ok [tree 13b511434736] (2026-12-01T00:02:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:32:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:32:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:32:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:32:09Z)
- (audit intent) `fm audit run (findings deferred to T-9168)` → ok [tree e22710b17020] (2026-12-01T00:32:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec2c839581)` → as recorded before the merge, after lane tip ec2c839581 [tree 9f811157ed2d] (2026-12-01T04:20:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec2c839581)` → as recorded before the merge, after lane tip ec2c839581 [tree 9f811157ed2d] (2026-12-01T04:20:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec2c839581)` → as recorded before the merge, after lane tip ec2c839581 [tree 9f811157ed2d] (2026-12-01T04:20:58Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec2c839581)` → as recorded before the merge, after lane tip ec2c839581 [tree 9f811157ed2d] (2026-12-01T04:20:58Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec2c839581)` → as recorded before the merge, after lane tip ec2c839581 [tree 9f811157ed2d] (2026-12-01T04:20:58Z)
## Log
- 2026-11-30T10:23:02Z created
- 2026-11-30T10:53:35Z planning pass: scope plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py, plugin/tests/test_sinks.py
- 2026-11-30T13:57:52Z lane: ~/.claude/foreman.lanes/T-8773 on foreman/T-8773
- 2026-11-30T13:57:55Z focused
- 2026-11-30T13:57:55Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T14:04:14Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_sinks.py', 'plugin/tests/runcover.py', 'plugin/lib/sampo/kalevala_giant.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-30T14:04:16Z scope widened: runcover.py (UiCost's os.stat count is the recorder's PATH lookups under run.py), kalevala_giant.py (Breakdown covers), lanes.py (contract keeps the report paragraph: weakest link)
- 2026-11-30T14:07:05Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_sinks.py', 'plugin/tests/runcover.py', 'plugin/lib/sampo/kalevala_giant.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-30T14:07:05Z scope widened to hooks.py: the T-7848 lone-subagent branch needs lane_only=not act (DriveWait turning commit 62cf90866d)
- 2026-11-30T14:10:20Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_sinks.py', 'plugin/tests/runcover.py', 'plugin/lib/sampo/kalevala_giant.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_drive_wait_requeue.py']
- 2026-11-30T14:10:21Z scope widened to plugin/tests/test_drive_wait_requeue.py: the EndToEndPush control asserted the T-6315-retired push at the wait; now it asserts the T-6311 hold and the drain line once
- 2026-11-30T14:14:31Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_sinks.py', 'plugin/tests/runcover.py', 'plugin/lib/sampo/kalevala_giant.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_drive_wait_requeue.py', 'plugin/tests/test_drive_wait.py']
- 2026-11-30T14:14:31Z scope widened to plugin/tests/test_drive_wait.py: DriveWait test 1 contradicts T-6705 (test_drive_wait_queue runs the same lone-builder setup and expects the focus push); the test now asserts the T-6705 rule
- 2026-11-30T14:19:37Z done
- 2026-11-30T14:19:45Z committed a7f21357b9 (7 files)
- 2026-11-30T14:36:07Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T14:39:24Z lane pilot: tip moved during review (lane was at a7f21357b906, now 6789028b1f43); nothing accepted, rerun the pilot
- 2026-11-30T16:31:01Z lane pilot: reviewed at 6789028b1f43, changes needed: waiting for the builder's next commit
- 2026-11-30T18:02:26Z lane pilot: reviewed at 6789028b1f43, changes needed: waiting for the builder's next commit
- 2026-11-30T19:15:07Z steer: andon answered (fix round 1): (1) keep T-6705, no change to _side_work; (2) the MapRoom/PrivateSinkInventory/StateWriteInventory/SuiteHygiene reds are out of scope here: no edit, note them as trunk-red in the close.
- 2026-11-30T22:30:18Z scope: CHANGELOG.md edited to correct the entry the intent lens called an overstatement
- 2026-11-30T22:30:35Z follow-ups settled: f-68402a10 x
- 2026-11-30T22:32:35Z lane pilot: tip moved during review (lane was at 6789028b1f43, now 6789028b1f43); nothing accepted, rerun the pilot
- 2026-11-30T22:37:51Z scope: CHANGELOG.md (intent lens: entry overstated) and plugin/tests/test_builder.py (maintainer lens: Report-paragraph test; dropped a broken duplicate) are the pilot findings' own files
- 2026-11-30T22:38:38Z done
- 2026-11-30T22:38:56Z committed 9387138216 (6 files)
- 2026-11-30T23:01:32Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T23:24:25Z lane pilot: reviewed at 775308b88caf, changes needed: waiting for the builder's next commit
- 2026-11-30T23:47:10Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T01:27:06Z land: parked: its change lands in plugin/lib/sampo/hooks.py::_drive_push (task T-9130 (session 263dddd8)), plugin/lib/sampo/hooks.py::_running (task T-9130 (session 263dddd8)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T01:50:21Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T04:21:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T04:21:22Z done
- 2026-12-01T04:21:22Z land: close commit pending
- 2026-12-01T04:38:27Z land: close committed
- 2026-12-01T04:38:28Z lane removed: ~/.claude/foreman.lanes/T-8773
## Follow-ups captured
- [x] FEATURE: Trunk red left from T-8773: test_map_room.MapRoom, test_private_sink_inventory.PrivateSinkInventory, StateWriteInventory, SuiteHygiene (andon: out of T-8773's scope; check T-6793/T-8392 overlap first) (f-68402a10 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8761 [FIX M, done, 7 steps] Trunk red: test_private_sink_inventory.PrivateSinkInventory,… — lesson: a liveness check keyed on pid alone is reused by another process; k…
- T-7666 [FIX M, planned, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-7366 [FIX M, done, 2 steps] Baseline red at 20c331568, misc: local_shadow rollup key case (S/feature vs S/FEATURE) breaks Record and site ProvingData, watchdog Ticks N…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_sinks.py
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/tests/test_private_sink_inventory.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the drive classes existed; the conflict only surfaced in the broad run
## Lessons
- a rule that conflicts with a later rule's regression test: check the later rule's tests before restoring an old expectation
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/kalevala_giant.py
- plugin/lib/sampo/lanes.py
- plugin/tests/runcover.py
- plugin/tests/test_drive_wait.py
- plugin/tests/test_drive_wait_requeue.py
## Measurements
none: not measured by the builder
