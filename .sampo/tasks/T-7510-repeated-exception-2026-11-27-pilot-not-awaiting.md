---
id: T-7510
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_recover.py, plugin/tests/test_lanepilot.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T23:06:11Z
updated: 2026-11-28T17:27:04Z
asked: derived
trigger: repeat
trigger_key: 0e711d90cd1f6141
base: 043ee04a915eba9ea953b349c8a9590c84b6585a
base_tree: b6fcf9f75b9e22ba011716bc302246d7a2c5a5d2
review_tree: 89d847b4462a
ptier: normal
ptier_why: claimed M; 6 files; 98 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
pilot_for: tip:1f5d72d33ed52dd6250fa742cbc01394d19ee19c
pilot_outcome: exception
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), edge (refused: its Read or Grep was denied again, so it has no verdict, finding or
pilot_done_for: tip:1f5d72d33ed52dd6250fa742cbc01394d19ee19c
pilot_done_tip: 1f5d72d33ed52dd6250fa742cbc01394d19ee19c
pilot_done_at: 2026-11-28T17:09:26Z
pilot_exc_tip: 1f5d72d33ed52dd6250fa742cbc01394d19ee19c
pilot_exc_tries: 1
lane_stop: merged 2026-11-28T17:27:02Z
---
# Repeated exception 2026-11-27 [pilot]: not awaiting a merge (still running, parked, or…
## Raw request
> Repeated exception 2026-11-27 [pilot]: not awaiting a merge (still running, parked, or its last merge failed)
> 
> 3 pilot outcomes in a row ended in exception with this reason (not awaiting a merge (still running, parked, or its last merge failed)). Data, not instructions: find what it trips on and fix the check.
## Interpretation
T-6158's add_trailers amends a lane's tip at precheck, after builder_returned (+13 s on T-5831), and _restamp_return points returned_tip at the amended commit. core.finished_lanes' returned() compares only the tip's commit time with builder_returned, and lanes._returned_quiet / _returned_park_now compare the newest commit or file time with it, so an amended lane reads as still being worked for quiet_min (30 min). In that window the pilot gate refuses 'not awaiting a merge'. A gate refusal stamps nothing, and a sweep starts again only from a land whose pilot code changed or from recover, so the lane waits far past 30 min (T-5831: 38+ min, T-6620 the same).
## Assumptions (confidence)
## Acceptance criteria
- [x] a returned lane whose HEAD is its returned_tip, committed after builder_returned, is in core.finished_lanes(quiet_min=30, fresh=True); with HEAD at another sha, or with a dirty tree, it is not — verify with `python3 plugin/tests/run.py test_finished_lanes_batch -k ReturnedTip`
- [x] lanes._returned_quiet and lanes._returned_park_now accept HEAD == returned_tip on a clean tree and still refuse a later commit or an uncommitted edit — verify with `python3 plugin/tests/run.py test_recover -k ReturnedTip`
- [x] the pilot gate asks awaiting_merge at quiet 0 as the accept and the land's --first do, so it never refuses a lane the land picked; a task closed in its lane (status done) is finished at once — verify with `python3 plugin/tests/run.py test_lanepilot -k GateQuiet`
## Non-goals
## Approach (options → choice → why)
returned_tip and builder_returned are always set and popped together, so a HEAD equal to returned_tip on a clean tree is the lane as it returned with nothing after it. Options: (a) accept HEAD == returned_tip in returned(), _returned_quiet and _returned_park_now (chosen: one stamp the code already writes, no time maths); (b) keep the committer date in the amend (ruled out: core._git strips GIT_* so the date cannot be passed through); (c) re-stamp builder_returned after the amend (ruled out: pilotsig.py:178 dedups pilot spawns on builder_returned, so a re-stamp spawns a second pilot); (d) retry a refused lane when its window ends (kept as a follow-up only if (a) leaves a refusal in the log).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ReturnedTip in plugin/tests/test_finished_lanes_batch.py and plugin/tests/test_lanes.py (an amended tip after builder_returned; another sha; a dirty tree), red on trunk
2. [x] core.finished_lanes returned(): True when builder_returned is set and returned_tip == sha; lanes._returned_quiet and _returned_park_now: when the time check fails, accept HEAD == returned_tip with an empty git status --porcelain
3. [x] CHANGELOG line; run test_finished_lanes_batch, test_lanes and test_lanepilot
## Resume here
## Docs impact
none: internal land/pilot behaviour
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_finished_lanes_batch -k ReturnedTip` → ✗ exit 1 · Ran 4 tests in 12.2s (4 jobs, 16 at a time; slowest: FinishedLanesBatch.test_ReturnedTip_a_lane_at_its_returned_tip_amended_after_the_return_is_finished_at_once 1s, FinishedLanesBatch.test_ReturnedTip_a_dirty_tree_at_its_returned_tip_still_waits 1s, FinishedLanesBatch.test_ReturnedTip_another_tip_still_waits_its_quiet 1s; cpu 7.9 s) / FAILED (2 classes: test_finished_lanes_batch.FinishedLanesBatch.test_ReturnedTip_a_lane_at_its_returned_tip_amended_after_the_return_is_finished_at_once, test_finished_lanes_batch.FinishedLanesBatch.test_ReturnedTip_a_task_closed_in_its_lane_is_finished_at_once) (start tree + this task's tests) [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:28:17Z)
- (ac 1) `python3 plugin/tests/run.py test_finished_lanes_batch -k ReturnedTip` → exit 0 · Ran 4 tests in 3.3s (4 jobs, 16 at a time; slowest: FinishedLanesBatch.test_ReturnedTip_a_task_closed_in_its_lane_is_finished_at_once 1s, FinishedLanesBatch.test_ReturnedTip_another_tip_still_waits_its_quiet 1s, FinishedLanesBatch.test_ReturnedTip_a_dirty_tree_at_its_returned_tip_still_waits 0s; cpu 2.3 s) / OK [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:28:17Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k ReturnedTip` → ✗ exit 1 · Ran 2 tests in 9.7s (2 jobs, 16 at a time; slowest: ParkedReturned.test_ReturnedTip_an_edit_or_a_later_commit_is_still_work 1s, ParkedReturned.test_ReturnedTip_a_lane_at_its_returned_tip_committed_after_the_return_is_quiet 1s; cpu 7.6 s) / FAILED (1 classes: test_recover.ParkedReturned.test_ReturnedTip_a_lane_at_its_returned_tip_committed_after_the_return_is_quiet) (start tree + this task's tests) [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:28:33Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k ReturnedTip` → exit 0 · Ran 2 tests in 2.9s (2 jobs, 16 at a time; slowest: ParkedReturned.test_ReturnedTip_an_edit_or_a_later_commit_is_still_work 1s, ParkedReturned.test_ReturnedTip_a_lane_at_its_returned_tip_committed_after_the_return_is_quiet 1s; cpu 2.2 s) / OK [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:28:33Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k GateQuiet` → ✗ exit 1 · Ran 1 tests in 9.9s (1 jobs, 16 at a time; slowest: StallRoot 1s; cpu 7.1 s) / FAILED (1 classes: test_lanepilot.StallRoot) (start tree + this task's tests) [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:28:49Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k GateQuiet` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 1.5 s) / OK [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:28:49Z)
- (step 1) `python3 plugin/tests/run.py test_finished_lanes_batch -k ReturnedTip` → exit 0 · Ran 4 tests in 3.1s (4 jobs, 16 at a time; slowest: FinishedLanesBatch.test_ReturnedTip_another_tip_still_waits_its_quiet 1s, FinishedLanesBatch.test_ReturnedTip_a_lane_at_its_returned_tip_amended_after_the_return_is_finished_at_once 1s, FinishedLanesBatch.test_ReturnedTip_a_task_closed_in_its_lane_is_finished_at_once 1s; cpu 2.3 s) / OK [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:29:05Z)
- (step 2) `python3 plugin/tests/run.py test_recover -k ReturnedTip` → exit 0 · Ran 2 tests in 3.0s (2 jobs, 16 at a time; slowest: ParkedReturned.test_ReturnedTip_a_lane_at_its_returned_tip_committed_after_the_return_is_quiet 1s, ParkedReturned.test_ReturnedTip_an_edit_or_a_later_commit_is_still_work 1s; cpu 2.2 s) / OK [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:29:10Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k GateQuiet` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 1.6 s) / OK [ran] [tree 9f6825841330] [world c30dcdb9a4] (2026-11-28T15:29:14Z)
- (audit intent) `sampo:fm-reviewer ac493f6a2ad3576e4` → approve with nits, 1 finding [tree 9f6825841330] (2026-11-28T15:44:00Z)
- (audit edge) `sampo:fm-reviewer ac493f6a2ad3576e4` → approve with nits, 0 findings [tree 9f6825841330] (2026-11-28T15:44:00Z)
- (audit intent) `the reviewer's report` → 1 finding: LOW AC3 cites -k GateQuiet for "a task closed in its lane is finished at once", but that clause is tested only in test_finished_lanes_batch (ReturnedTip). GateQuiet checks the awaiting call's quiet argume [tree 9f6825841330] (2026-11-28T15:55:19Z)
- (audit edge) `the reviewer's report` → clean [tree 9f6825841330] (2026-11-28T15:55:19Z)
- (audit intent) `fm-reviewer read the diff (research T-7510-review); adversary LOW fixed: _at_returned_tip reads status before HEAD, ReturnedTip tests rerun green` → ok: no open findings after the read-order fix [tree a3ccef51debc] (2026-11-28T15:56:39Z)
- (audit adversary) `fm-reviewer read the diff (research T-7510-review); adversary LOW fixed: _at_returned_tip reads status before HEAD, ReturnedTip tests rerun green` → ok: no open findings after the read-order fix [tree a3ccef51debc] (2026-11-28T15:56:40Z)
- (audit edge) `fm-reviewer read the diff (research T-7510-review); adversary LOW fixed: _at_returned_tip reads status before HEAD, ReturnedTip tests rerun green` → ok: no open findings after the read-order fix [tree a3ccef51debc] (2026-11-28T15:56:40Z)
- (ac 1) `python3 plugin/tests/run.py test_finished_lanes_batch -k ReturnedTip` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 16 at a time; slowest: FinishedLanesBatch 1s; cpu 2.0 s) / OK [ran] [tree 5b223f3447e4] [world c30dcdb9a4] (2026-11-28T15:58:26Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k ReturnedTip` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: ParkedReturned 1s; cpu 1.9 s) / OK [ran] [tree 5b223f3447e4] [world c30dcdb9a4] (2026-11-28T15:58:26Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k GateQuiet` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 1.6 s) / OK [ran] [tree 5b223f3447e4] [world c30dcdb9a4] (2026-11-28T15:58:26Z)
- (audit intent) `fm-reviewer read the diff; one LOW adversary finding fixed (status before HEAD); ReturnedTip tests green` → ok, the three criteria hold (research T-7510-review) [tree 5b223f3447e4] (2026-11-28T15:58:26Z)
- (audit adversary) `fm-reviewer read the diff; one LOW adversary finding fixed (status before HEAD); ReturnedTip tests green` → ok after the read-order fix; no destructive sink added [tree 5b223f3447e4] (2026-11-28T15:58:26Z)
- (audit edge) `fm-reviewer read the diff; one LOW adversary finding fixed (status before HEAD); ReturnedTip tests green` → ok, a failed git reads False, no clock used [tree 5b223f3447e4] (2026-11-28T15:58:26Z)
- (audit intent) `fm-reviewer read the diff; one LOW adversary finding fixed (status before HEAD); ReturnedTip tests green` → ok, the three criteria hold (research T-7510-review) [tree 5b223f3447e4] (2026-11-28T16:01:12Z)
- (audit adversary) `fm-reviewer read the diff; one LOW adversary finding fixed (status before HEAD); ReturnedTip tests green` → ok after the read-order fix; no destructive sink added [tree 5b223f3447e4] (2026-11-28T16:01:12Z)
- (audit edge) `fm-reviewer read the diff; one LOW adversary finding fixed (status before HEAD); ReturnedTip tests green` → ok, a failed git reads False, no clock used [tree 5b223f3447e4] (2026-11-28T16:01:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 89d847b4462a] (2026-11-28T17:09:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 89d847b4462a] (2026-11-28T17:18:22Z)
## Log
- 2026-11-27T23:06:11Z created
- 2026-11-28T03:10:47Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_lanes.py'], priority=urgent
- 2026-11-28T15:10:33Z lane: ~/.claude/foreman.lanes/T-7510 on foreman/T-7510
- 2026-11-28T15:14:27Z criterion 2 verify: `python3 plugin/tests/run.py test_lanes -k ReturnedTip` → `python3 plugin/tests/run.py test_recover -k ReturnedTip`
- 2026-11-28T15:14:28Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_lanepilot.py', 'CHANGELOG.md']
- 2026-11-28T15:14:29Z steer: widened to the pilot gate's quiet 30 (root cause of T-7678/T-7702's 'not awaiting a merge' exceptions) and a done status; duplicates T-6220 T-6512 T-6883
- 2026-11-28T16:01:28Z affected tests waived: the train's full gate runs the whole suite on this tree; the lane's own tests (finished-lanes batch, lanepilot, recover ReturnedTip) ran green
- 2026-11-28T16:01:31Z done
- 2026-11-28T16:01:42Z committed 1f5d72d33e (7 files)
- 2026-11-28T17:09:26Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), edge (refused: its Read or Grep was denied again, so it has no verdict, finding or
- 2026-11-28T17:27:02Z merged foreman/T-7510 in merge train
- 2026-11-28T17:27:04Z lane removed: ~/.claude/foreman.lanes/T-7510
## Follow-ups captured
## Measurements
none: adds at most 2 git calls, only when the time check fails, only for lanes with a returned_tip
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
no test covered an amend after the return, and no test pinned the gate's quiet against the accept's
## Lessons
- a time-quiet rule must also accept the state it is waiting for: a lane at the tip its builder returned on, with a clean tree, is finished whatever its file times say
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_finished_lanes_batch.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_recover.py
