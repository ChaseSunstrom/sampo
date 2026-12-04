---
id: T-7964
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cli.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: user
created: 2026-11-29T09:04:40Z
updated: 2026-11-29T12:13:09Z
asked: derived
builder_model: haiku
base: 30958bbfcb7d642c3990137be55048d6742c4035
base_tree: ab7b5b17fbb7baef16de251a82664bbf17a888a7
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T09:27:44Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cli.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py]
pilot_for: 2026-11-29T10:08:50Z
pilot_done_for: 2026-11-29T10:08:50Z
pilot_done_tip: 7759e66e9079d424e771c2c4b45118ebb238f153
pilot_outcome: accepted
pilot_reason: 
pilot_done_at: 2026-11-29T10:26:36Z
pilot_exc_tip: efb7f61284cae7ef3cba1b3e74794e8055641ff3
pilot_exc_tries: 1
pilot_exc_code: 0afbd83ae7fc
pilot_exc_at: 2026-11-29T10:01:09Z
builder_returned: 2026-11-29T10:08:50Z
returned_tip: 86cb8092dcc10215b4dabf1d45812f5c726ced06
reviewed_tip: 07e831d3d825bb4a1816059e3ea3ad787d38e8b4
ptier: normal
ptier_why: claimed M; 9 files; 208 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, 3 left out
accepted_tip: 07e831d3d825bb4a1816059e3ea3ad787d38e8b4
accepted_at: 1795947996.0
review_tree: 242b49bdeb49
deferred_to: T-7990
deferred_tree: 242b49bdeb49
lane_stop: merged 2026-11-29T11:44:50Z
verified: strong
---
# Pilot fix sessions are refused on reopened lanes: a stale lane_stop 'merged' or a missing lane meta fails the fix-session gate
## Raw request
> Pilot fix sessions are refused on reopened lanes: a stale lane_stop 'merged' or a missing lane meta fails the fix-session gate
## Interpretation
Reading 1 (chosen): the gate is right to refuse landed or foreign lanes, but the task state it reads is wrong for reopened lanes: lanes.give keeps lane_stop 'merged <old date>' from an earlier landing, and lane removal or a main-checkout focus drops meta lane while the pilot still reviews and fixes that lane; so the fix keeps the state true (clear landing meta on a new lane; the pilot, a trusted process, re-pins meta lane for the lane it made for that task before a fix session) and aligns the gate's statuses with the lanes the pilot reviews (T-7788). Reading 2 (ruled out): loosen the gate to accept any lane whose branch is foreman/<id> or ignore lane_stop; ruled out because it widens what a self-set env marker unlocks (the T-7783/T-7787 residual) instead of fixing the state.
## Assumptions (confidence)
## Acceptance criteria
- [x] a task reopened into a new lane carries no lane_stop/lane_stop_tip/postmerge_* from its earlier landing, and a pilot fix session in that lane may edit it — verify with `python3 plugin/tests/run.py test_hooks -k drive`
- [x] a fix session for a done task whose lane meta is missing (lane removed, then re-made for the same task on branch foreman/<id>) is admitted once the pilot repairs the meta, never by loosening the gate for other lanes — verify with `python3 plugin/tests/run.py test_lanepilot -k fix`
- [x] the gate's statuses match the lanes the pilot reviews (T-7788: planned/deferred/captured), one test per status — verify with `python3 plugin/tests/run.py test_hooks -k drive`
- [x] a landed lane (lane_stop merged after the current lane started, tip on trunk) is still refused — verify with `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1) do less: only pop lane_stop/lane_stop_tip/postmerge_* in lanes.give. Likely outcome: fixes the T-5817/T-5239 refusals; fails if: T-5088/T-5323/T-6358 (no meta lane) and T-7540 (planned) stay refused. 2) use what exists: (a) lanes.give and the focus relocation in cli.py clear landing meta when a task gets a new lane; (b) before a fix session lanepilot reconciles the brief: meta lane missing and the lane's branch is foreman/<id> (or the pilot's own record names that lane for the task) -> set it with a story line; lane_stop 'merged' whose tip is not on trunk and predates the lane -> clear it with a story line; (c) the gate's statuses follow finished_lanes, or finished_lanes stops reviewing statuses the gate refuses, one test per status. Likely outcome: all six refusals pass, landed lanes still refused. 3) the gate reads the lane's branch and git ancestry itself. Fails if: a subprocess on the PreToolUse hook path (speed standing) and a wider gate. Choice 2 (80%): fixes the state at its writers, keeps the hook cheap and strict.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot_fix.py, CHANGELOG.md, docs/map/ops-1.md; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] Write failing tests for each refusal seen in run.log (T-5817 stale lane_stop, T-5088/T-5323/T-6358 no lane meta, T-7540 planned)
2. [x] Clear landing meta when a task gets a new lane (lanes give, focus relocation); pilot reconciles lane meta before a fix session; align statuses
3. [x] Run test_hooks test_lanes test_lanepilot green
## Resume here
<!-- auto -->
- 2026-11-29T10:01:20Z steps 3/3 done
- git: worktree-agent-adfaf965efedc8b18; 6 uncommitted: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_hooks.py, plugin/tests/test_pm_reopen.py
- touched since last checkpoint: plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_hooks.py
## Docs impact
none: pilot and guard internals; docstrings of _drive_lane_brief, landed, _repair_lane_meta and the sweep updated in the diff
## Verification evidence
- (ac 4) `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot` → ✗ exit 124 · not run class: test_hooks.NoteKeyPossessive / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-11-29T09:11:37Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot` → ✗ exit 124 · not run class: test_hooks.PlainWordsBudget / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-11-29T09:24:47Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 106 s [ran] [tree d828b87ad0d7] [world c30dcdb9a4] (2026-11-29T09:31:59Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 106 s [ran] [tree d828b87ad0d7] [world c30dcdb9a4] (2026-11-29T09:31:59Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 106 s [ran] [tree d828b87ad0d7] [world c30dcdb9a4] (2026-11-29T09:31:59Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive` → ✗ exit 1 · Ran 42 tests in 82.5s (42 jobs, 16 at a time; slowest: Reload 1s, Stop.test_drive_offers_queued_work_while_background_runs 1s, Stop.test_drive_feedback_is_one_short_line_naming_the_next_action 1s; cpu 27.3 s; waited 80 s of 82 s wall for a slot (97%), 647 s summed over jobs; left free slots to others: a priority run 1 s of 82 s wall) / FAILED (2 classes: test_hooks.DriveTaskLane.test_drive_task_lane_a_planned_task_lets_the_pilots_fix_session_edit_its_lane, test_hooks.DriveTaskLane.test_drive_task_reopened_into_a_new_lane_carries_no_earlier_landing) [ran] [tree d828b87ad0d7] [world c30dcdb9a4] (2026-11-29T09:34:02Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k drive` → ✗ exit 1 · Ran 42 tests in 82.5s (42 jobs, 16 at a time; slowest: Reload 1s, Stop.test_drive_offers_queued_work_while_background_runs 1s, Stop.test_drive_feedback_is_one_short_line_naming_the_next_action 1s; cpu 27.3 s; waited 80 s of 82 s wall for a slot (97%), 647 s summed over jobs; left free slots to others: a priority run 1 s of 82 s wall) / FAILED (2 classes: test_hooks.DriveTaskLane.test_drive_task_lane_a_planned_task_lets_the_pilots_fix_session_edit_its_lane, test_hooks.DriveTaskLane.test_drive_task_reopened_into_a_new_lane_carries_no_earlier_landing) [ran] [tree d828b87ad0d7] [world c30dcdb9a4] (2026-11-29T09:34:02Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 42 s [ran] [tree c0d88b75ba82] [world c30dcdb9a4] (2026-11-29T09:37:17Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 42 s [ran] [tree c0d88b75ba82] [world c30dcdb9a4] (2026-11-29T09:37:17Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 42 s [ran] [tree c0d88b75ba82] [world c30dcdb9a4] (2026-11-29T09:37:17Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix` → exit 0 · Ran 186 tests in 176.7s (165 jobs, 16 at a time; slowest: SpendCap 4s, LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 3s, AsideStamp 3s; cpu 195.3 s; waited 175 s of 177 s wall for a slot (99%), 2349 s summed over jobs; left free slots to others: a priority run 5 s of 177 s wall) / OK [ran] [tree 138fb8438ac4] [world c30dcdb9a4] (2026-11-29T09:42:02Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k fix` → exit 0 · Ran 186 tests in 176.7s (165 jobs, 16 at a time; slowest: SpendCap 4s, LoopExits.test_a_tip_that_moved_during_the_re_review_after_a_fix_is_not_stamped 3s, AsideStamp 3s; cpu 195.3 s; waited 175 s of 177 s wall for a slot (99%), 2349 s summed over jobs; left free slots to others: a priority run 5 s of 177 s wall) / OK [ran] [tree 138fb8438ac4] [world c30dcdb9a4] (2026-11-29T09:42:02Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 138fb8438ac4] [world c30dcdb9a4] (2026-11-29T09:45:04Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 42 tests in 5.3s (42 jobs, 16 at a time; slowest: Reload 1s, Stop.test_drive_offers_queued_work_while_background_runs 1s, Stop.test_drive_feedback_is_one_short_line_naming_the_next_action 1s; cpu 25.5 s) / OK [ran] [tree 138fb8438ac430918695582c4feb203b9d92bc3f] [world c30dcdb9a4] (2026-11-29T10:01:07Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix` → exit 0 · Ran 186 tests in 32.4s (146 jobs, 16 at a time; slowest: Exhausted 5s, SafeRecords 5s, DeclinedAll 5s; cpu 183.8 s; waited 29 s of 32 s wall for a slot (89%), 256 s summed over jobs) / OK [ran] [tree 138fb8438ac430918695582c4feb203b9d92bc3f] [world c30dcdb9a4] (2026-11-29T10:01:07Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 42 tests in 15.6s (17 jobs, 16 at a time; slowest: Stop 14s, Reload 2s, SessionStart 2s; cpu 22.0 s) / OK [ran] [tree 138fb8438ac430918695582c4feb203b9d92bc3f] [world c30dcdb9a4] (2026-11-29T10:01:07Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot` → exit 0 · Ran 1334 tests in 328.5s (895 jobs, 16 at a time; slowest: Stop 59s, BuilderChores 19s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 997.5 s; waited 236 s of 329 s wall for a slot (72%), 2631 s summed over jobs; left free slots to others: a priority run 11 s of 329 s wall); 773 more green in the cache / OK [ran] [tree 138fb8438ac430918695582c4feb203b9d92bc3f] [world c30dcdb9a4] (2026-11-29T10:01:07Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 43 tests in 37.7s (43 jobs, 16 at a time; slowest: Reload 2s, Stop.test_drive_offers_queued_work_while_background_runs 1s, SessionStart 1s; cpu 26.9 s; waited 36 s of 38 s wall for a slot (95%), 318 s summed over jobs) / OK [ran] [tree a226298dccec] [world c30dcdb9a4] (2026-11-29T10:02:49Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 43 tests in 37.7s (43 jobs, 16 at a time; slowest: Reload 2s, Stop.test_drive_offers_queued_work_while_background_runs 1s, SessionStart 1s; cpu 26.9 s; waited 36 s of 38 s wall for a slot (95%), 318 s summed over jobs) / OK [ran] [tree a226298dccec] [world c30dcdb9a4] (2026-11-29T10:02:49Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 7 s [ran] [tree cb39e79b07a8] [world c30dcdb9a4] (2026-11-29T10:06:11Z)
- (audit adversary) `lead read round-2 diff efb7f61284..7759e66e90 (lanes.landed, hook _drive_lane_brief, lanepilot _same_repo/_repair_lane_meta, _pm_reopen clears); ran test_hooks -k drive (43 OK) and reopen/sweep/merged/stacked (19 OK) in the lane` → pass: a stacked-landed lane is refused (merge-base on the reviewed tip), the hook fails closed with no main, the repair pins only a same-repo lane on foreman/<id> that has not landed; residual: the pilot-marker self-set gap from T-6521 is unchanged and documented [tree cb39e79b07a8] (2026-11-29T10:09:38Z)
- (audit intent) `checked the round-1 findings 1-4 against the diff and their new tests` → pass: all four are addressed; _same_repo has no unit test of its own (only the repair test covers it), noted [tree cb39e79b07a8] (2026-11-29T10:09:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 43 tests in 5.2s (43 jobs, 16 at a time; slowest: Reload 2s, Stop.test_drive_offers_queued_work_while_background_runs 1s, SessionStart 1s; cpu 26.4 s) / OK [ran] [tree cb39e79b07a82ea74dd45a371c91783be87df779] [world c30dcdb9a4] (2026-11-29T10:12:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix` → exit 0 · Ran 186 tests in 32.9s (133 jobs, 16 at a time; slowest: FixInClaudeFolder 5s, SafeRecords 5s, Rereview 5s; cpu 178.5 s; waited 31 s of 33 s wall for a slot (95%), 265 s summed over jobs) / OK [ran] [tree cb39e79b07a82ea74dd45a371c91783be87df779] [world c30dcdb9a4] (2026-11-29T10:12:25Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 43 tests in 11.3s (43 jobs, 16 at a time; slowest: Reload 2s, SessionStart 1s, Stop.test_drive_offers_queued_work_while_background_runs 1s; cpu 26.1 s; waited 9 s of 11 s wall for a slot (82%), 102 s summed over jobs) / OK [ran] [tree cb39e79b07a82ea74dd45a371c91783be87df779] [world c30dcdb9a4] (2026-11-29T10:12:25Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot` → exit 0 · Ran 1336 tests in 161.9s (1009 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Stop.test_a_busy_project_lock_still_holds_a_claim_without_evidence 8s; cpu 1018.2 s; waited 137 s of 162 s wall for a slot (85%), 961 s summed over jobs); 773 more green in the cache / OK [ran] [tree cb39e79b07a82ea74dd45a371c91783be87df779] [world c30dcdb9a4] (2026-11-29T10:12:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cb39e79b07a8] (2026-11-29T10:18:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 242b49bdeb49] (2026-11-29T10:26:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 242b49bdeb49] (2026-11-29T10:26:33Z)
- (audit intent) `fm audit run (findings deferred to T-7990)` → ok [tree 242b49bdeb49] (2026-11-29T10:26:33Z)
- (audit adversary) `fm audit run (findings deferred to T-7990)` → ok [tree 242b49bdeb49] (2026-11-29T10:26:33Z)
- (audit maintainer) `fm audit run (findings deferred to T-7990)` → ok [tree 242b49bdeb49] (2026-11-29T10:26:34Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 43 tests in 8.2s (43 jobs, 16 at a time; slowest: Reload 2s, Stop.test_drive_offers_queued_work_while_background_runs 2s, Stop.test_drive_feedback_is_one_short_line_naming_the_next_action 2s; cpu 32.6 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:52:35Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix` → exit 0 · Ran 186 tests in 65.9s (158 jobs, 16 at a time; slowest: Exhausted 7s, DriverNames 7s, SpendCap 6s; cpu 223.6 s; waited 63 s of 66 s wall for a slot (96%), 647 s summed over jobs; left free slots to others: fair share 33 s of 66 s wall) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:52:35Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k drive` → exit 0 · Ran 43 tests in 8.2s (43 jobs, 16 at a time; slowest: Reload 2s, Stop.test_drive_offers_queued_work_while_background_runs 2s, Stop.test_drive_feedback_is_one_short_line_naming_the_next_action 2s; cpu 32.6 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:52:35Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks test_lanes test_lanepilot` → exit 0 · Ran 1894 tests in 375.7s (995 jobs, 16 at a time; slowest: Lanes 173s, LaneRecovery 45s, PreToolUse 42s; cpu 1297.5 s; waited 279 s of 376 s wall for a slot (74%), 2542 s summed over jobs; left free slots to others: fair share 16 s of 376 s wall); 254 more green in the cache / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:52:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 07e831d3d8)` → as recorded before the merge, after lane tip 07e831d3d8 [tree c7e278fcd0b8] (2026-11-29T11:52:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 07e831d3d8)` → as recorded before the merge, after lane tip 07e831d3d8 [tree c7e278fcd0b8] (2026-11-29T11:52:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 07e831d3d8)` → as recorded before the merge, after lane tip 07e831d3d8 [tree c7e278fcd0b8] (2026-11-29T11:52:35Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 07e831d3d8)` → as recorded before the merge, after lane tip 07e831d3d8 [tree c7e278fcd0b8] (2026-11-29T11:52:35Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 07e831d3d8)` → as recorded before the merge, after lane tip 07e831d3d8 [tree c7e278fcd0b8] (2026-11-29T11:52:35Z)
## Log
- 2026-11-29T09:04:40Z created
- 2026-11-29T09:04:48Z diagnosis: run.log shows six pilot fix sessions 'made no commit' (T-5088 T-5239 T-5323 T-6358 T-7540 T-5817), each refused 'the lane has no focused task'. hooks._drive_lane_brief (5935) returns None when: (B) lane_stop holds a stale 'merged <date>' from an earlier landing that lanes.give (~1127, pops base/base_tree/paused_tree/lane_started but not lane_stop/lane_stop_tip) keeps when the task is reopened into a new lane: T-5817 merged 2026-11-22, T-5239 merged 2026-11-26; (A) meta lane missing (lane rm pops it; cli.py ~5711 focus from the main checkout pops it): T-5088 T-5323 T-6358; (C) status planned: T-7540 (T-7788). Folds T-7788.
- 2026-11-29T09:25:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7964.builder.md
- 2026-11-29T09:27:44Z focused
- 2026-11-29T09:27:44Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T09:27:54Z focused
- 2026-11-29T10:01:09Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-29T10:10:02Z follow-ups settled: f-c1a241f1 x
- 2026-11-29T11:44:50Z merged worktree-agent-adfaf965efedc8b18 in merge train
- 2026-11-29T11:44:52Z scope: widened by the lane diff reviewed and merged at tip 07e831d3d8 (land)
- 2026-11-29T11:52:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T11:53:03Z done
- 2026-11-29T11:53:03Z land: close commit pending
- 2026-11-29T12:13:08Z committed 4152cc0d5b (1 file)
- 2026-11-29T12:13:08Z land: close committed
- 2026-11-29T12:13:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adfaf965efedc8b18
## Follow-ups captured
- [x] FEATURE: DRIVE_LANE_STATUSES (hooks.py) and core.finished_lanes list the pilot's statuses separately and can drift: derive one from the other or pin them with a test; plus a unit test for lanepilot._same_repo (a clone at the lane's folder name is r… (f-c1a241f1 folded) — whole text: audits/T-7964.finding-c1a241f1.md
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-3969 [FIX S, blocked, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta… — lesson: A ret…
- T-6357 [FIX M, blocked, 3 steps] Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a l…
- decision 2026-11-29: T-7309 review MEDIUM (a user-blocked lane opens to a pilot-marked session): accept for now; the gate trusts the pilot marker for blocked as for done…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Close fields
CHANGELOG: The lane pilot's fix sessions work again on lanes whose task meta was lost or whose landing came by a stacked merge: the pilot pins a removed-then-remade lane back, and the drive gate refuses a lane already on trunk (T-7964)
TITLE: Pilot fix sessions reach meta-less lanes; a stacked landing counts as landed (T-7964)
LESSON: a reopen must clear every mark the earlier landing wrote; a test that drives the revert itself asserts only what the revert means to leave behind
NUMBERS: held lanes the pilot could not fix: 8+ (T-3935 T-4845 T-5001 T-5831 T-5862 T-6681 T-7619 T-7678) -> pilotable once landed; hook cost: one git merge-base per drive-task check, pilot sessions only
DOCS: none: pilot and guard internals; docstrings of _drive_lane_brief, landed, _repair_lane_meta and the sweep updated in the diff
WHY-NOT-CAUGHT: no test drove a lane removed and remade for the same task, nor a lane landed by a stacked merge with no lane_stop of its own; the new DriveTaskLane and ReopenedLaneRepaired tests do
## Measurements
held lanes the pilot could not fix: 8+ (T-3935 T-4845 T-5001 T-5831 T-5862 T-6681 T-7619 T-7678) -> pilotable once landed; hook cost: one git merge-base per drive-task check, pilot sessions only
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
no test drove a lane removed and remade for the same task, nor a lane landed by a stacked merge with no lane_stop of its own; the new DriveTaskLane and ReopenedLaneRepaired tests do
## Lessons
- a reopen must clear every mark the earlier landing wrote; a test that drives the revert itself asserts only what the revert means to leave behind
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_hooks.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/train.py
- plugin/tests/test_pm_reopen.py
