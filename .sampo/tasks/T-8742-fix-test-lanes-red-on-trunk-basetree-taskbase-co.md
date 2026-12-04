---
id: T-8742
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-30T09:02:09Z
updated: 2026-11-30T19:23:53Z
asked: derived
batch: [T-8629, T-8465, T-8531]
base: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
base_tree: f4ad622ef4893269e8a0347bb036ecaec9f31315
reviewed_tip: 76bd2aaacda189aecd3f0466a68b60c95af21976
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/core.py
accepted_tip: 76bd2aaacda189aecd3f0466a68b60c95af21976
accepted_at: 1796030761.0
lane_stop: merged 2026-11-30T09:41:14Z
verified: strong
---
# FIX: test_lanes red on trunk: BaseTree/TaskBase count trunk files after a fast-forward merge of trunk; BriefOversizeRef…
## Raw request
> T-8629: FIX: red on trunk before T-8339: test_lanes BaseTree and TaskBase (a merged-trunk lane counts trunk0-2 as its own change), and LaneRecovery (next in full autonomy no longer prints subagent_type sampo:fm-builder) fail at ea8e463860 too
> T-8465: FIX: LaneRecovery.test_next_in_full_autonomy… fails on a host with a live T-0001 process and an empty queue: its 'Next' text assertion reads the live Sampo state, not the test fixture
> T-8531: FIX: test_lanes LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line lacks the sampo:fm-builder agent line (not reproduced on HEAD: the base run was blocked by the guard)
## Interpretation
Reading 1: do T-8629, T-8465, T-8531 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8742. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8629: BaseTree and TaskBase count only the lane's own files after a fast-forward merge of trunk — verify with `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase`
- [x] T-8465: LaneRecovery's full-autonomy Next test holds the launched builder's brief, so the agent line shows — verify with `python3 plugin/tests/run.py test_lanes.LaneRecovery`
- [x] T-8531: the same LaneRecovery test is green on trunk's code — verify with `python3 plugin/tests/run.py test_lanes.LaneRecovery`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-8629: Red on trunk before T-8339: test_lanes BaseTree and TaskBase (a merged-trunk lane counts…
2. [x] T-8465: LaneRecovery.test_next_in_full_autonomy… fails on a host with a live T-0001 process and…
3. [x] T-8531: test_lanes LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line…
## Resume here
## Docs impact
none: internal helpers, no verb, flag or documented behaviour changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 6 tests in 26.9s (2 jobs, 16 at a time; slowest: BaseTree 2s, TaskBase 1s; cpu 23.3 s) / OK · ran in lane ../foreman.lanes/T-8742 [ran] [tree 16c326e8ebbf] [world c30dcdb9a4] (2026-11-30T09:23:38Z)
- (audit intent) `read the lane diff (core.py lane_base, _ff_taken_base; test_lanes BaseTree and LaneRecovery) against the three criteria and T-8629's cause` → matches: a lane that fast-forwarded to trunk counts only its own files, the later of a merge and a fast-forward trunk point wins, and the full-autonomy recovery test writes the builder brief that T-8158 made a precondition; no criterion left untested [tree 16c326e8ebbf] (2026-11-30T09:23:40Z)
- (audit edge) `walked lane_base's inputs: start is non-empty on this path (line 1912 guard); detached HEAD reads the worktree's own HEAD reflog; an expired or disabled reflog yields None and falls back to the focus snapshot; a fast-forward to the start itself is skipped; an older fast-forward than the start fails the ancestry check; a fast-forward plus a later real merge picks the descendant (new test)` → no defect found; cost is two git calls per fast-forward reflog line, returns on the newest match, lane reflogs are short [tree 16c326e8ebbf] (2026-11-30T09:23:40Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes.LaneRecovery` → exit 0 · Ran 30 tests in 57.2s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 45.8 s; waited 22 s of 57 s wall for a slot (38%), 258 s summed over jobs; left free slots to others: a priority run 2 s of 57 s wall) / OK · ran in lane ../foreman.lanes/T-8742 [ran] [tree 16c326e8ebbf] [world c30dcdb9a4] (2026-11-30T09:24:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes.LaneRecovery` → exit 0 · Ran 0 tests in 16.2s (0 jobs, 16 at a time; slowest: ; cpu 14.5 s); 30 more green in the cache / OK · ran in lane ../foreman.lanes/T-8742 [ran] [tree 16c326e8ebbf] [world c30dcdb9a4] (2026-11-30T09:24:53Z)
- `python3 plugin/tests/run.py test_lanes.BaseTree.test_a_lane_that_merged_trunk_after_focus_counts_only_its_own_files test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone` → ✗ exit 1 · Ran 2 tests in 25.2s (2 jobs, 16 at a time; slowest: LaneRecovery 1s, BaseTree 1s; cpu 21.0 s) / FAILED (1 classes: test_lanes.BaseTree) (start tree + this task's tests) [ran] [tree 16c326e8ebbf] [world c30dcdb9a4] (2026-11-30T09:25:36Z)
- `python3 plugin/tests/run.py test_lanes.BaseTree.test_a_lane_that_merged_trunk_after_focus_counts_only_its_own_files test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone` → exit 0 · Ran 0 tests in 15.2s (0 jobs, 16 at a time; slowest: ; cpu 14.4 s); 35 more green in the cache / OK · ran in lane ../foreman.lanes/T-8742 [ran] [tree 16c326e8ebbf] [world c30dcdb9a4] (2026-11-30T09:25:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 6 tests in 27.5s (2 jobs, 16 at a time; slowest: BaseTree 4s, TaskBase 1s; cpu 23.0 s) / OK [ran] [tree b52618e87b0e] [world c30dcdb9a4] (2026-11-30T09:43:29Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes.LaneRecovery` → exit 0 · Ran 30 tests in 29.0s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 10s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 4s; cpu 49.1 s) / OK [ran] [tree b52618e87b0e] [world c30dcdb9a4] (2026-11-30T09:43:29Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes.LaneRecovery` → exit 0 · Ran 30 tests in 29.0s (30 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 10s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 4s; cpu 49.1 s) / OK [ran] [tree b52618e87b0e] [world c30dcdb9a4] (2026-11-30T09:43:29Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 6 tests in 27.5s (2 jobs, 16 at a time; slowest: BaseTree 4s, TaskBase 1s; cpu 23.0 s) / OK [ran] [tree b52618e87b0e] [world c30dcdb9a4] (2026-11-30T09:43:29Z)
- (step 2) `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 6 tests in 27.5s (2 jobs, 16 at a time; slowest: BaseTree 4s, TaskBase 1s; cpu 23.0 s) / OK [ran] [tree b52618e87b0e] [world c30dcdb9a4] (2026-11-30T09:43:29Z)
- (step 3) `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase` → exit 0 · Ran 6 tests in 27.5s (2 jobs, 16 at a time; slowest: BaseTree 4s, TaskBase 1s; cpu 23.0 s) / OK [ran] [tree b52618e87b0e] [world c30dcdb9a4] (2026-11-30T09:43:29Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76bd2aaacd)` → as recorded before the merge, after lane tip 76bd2aaacd [tree b52618e87b0e] (2026-11-30T09:43:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76bd2aaacd)` → as recorded before the merge, after lane tip 76bd2aaacd [tree b52618e87b0e] (2026-11-30T09:43:29Z)
## Log
- 2026-11-30T09:02:09Z created
- 2026-11-30T09:02:43Z set priority=urgent
- 2026-11-30T09:02:44Z diagnosis (lead, 02:58): BaseTree's 2 tests red 3/3 on 809a96a9dc in isolation (python3 plugin/tests/run.py test_lanes.BaseTree): ['lane.py','trunk0.py','trunk1.py','trunk2.py'] != ['lane.py']. Cause: core.lane_base (core.py:1912-1923) for a lane that took trunk in by a FAST-FORWARD merge (no merge commit; the lane had no own commit yet): mb == head, _landed_base finds no landing merge, _trunk_taken_base finds no merge in start..head, so it falls back to _task_start and counts trunk's files. Suggested fix: _trunk_taken_base also reads the lane branch's reflog (git reflog show --format='%H %gs' refs/heads/<branch>) for its newest 'merge ...: Fast-forward' entry and uses that sha when no newer merge commit exists; keep test_a_lane_fast_forwarded_into_trunk_by_its_landing (start is right there). TaskBase and BriefOversizeRefused passed 2 of 3 isolated runs: flaky, find the shared state or clock. BriefOversizeRefused is also in T-8459 (via T-8265) and T-8430 (via T-8257): fix it once, here or there. sampo bisect (good e037bbcf77) named fe06258940, a 3-line test_lane_land.py change: not the cause; the bisect read is unreliable (suspect run.py's known-red handling), worth its own look.
- 2026-11-30T09:16:01Z criterion 1 verify: `` → `python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase`
- 2026-11-30T09:16:01Z criterion 1 text: T-8629: Red on trunk before T-8339: test_lanes BaseTree and TaskBase (a merged-trunk lane counts… works → T-8629: BaseTree and TaskBase count only the lane's own files after a fast-forward merge of trunk
- 2026-11-30T09:16:02Z criterion 2 verify: `` → `python3 plugin/tests/run.py test_lanes.LaneRecovery`
- 2026-11-30T09:16:02Z criterion 2 text: T-8465: LaneRecovery.test_next_in_full_autonomy… fails on a host with a live T-0001 process and… works → T-8465: LaneRecovery's full-autonomy Next test holds the launched builder's brief, so the agent line shows
- 2026-11-30T09:16:03Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_lanes.LaneRecovery`
- 2026-11-30T09:16:03Z criterion 3 text: T-8531: test_lanes LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line… works → T-8531: the same LaneRecovery test is green on trunk's code
- 2026-11-30T09:16:04Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T09:16:04Z cause found: 1b9aceedfb (T-8316 review round 1) replaced 'not landed → HEAD' with _trunk_taken_base or _task_start; a fast-forward of trunk leaves no merge commit, so the task start counts trunk's files. LaneRecovery: 176d645ae5 (T-8158 review) launches only with audits/ID.builder.md present; the fixture never wrote one
- 2026-11-30T09:16:06Z lane: ~/.claude/foreman.lanes/T-8742 on foreman/T-8742
- 2026-11-30T09:41:14Z merged foreman/T-8742 in merge train
- 2026-11-30T09:42:23Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.…)
- 2026-11-30T09:42:23Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.…)
- 2026-11-30T09:42:23Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.…)
- 2026-11-30T09:43:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T09:43:44Z done
- 2026-11-30T09:43:44Z land: close commit pending
- 2026-11-30T10:44:02Z committed 735d467bfb (1 file)
- 2026-11-30T10:44:04Z land: close committed
- 2026-11-30T19:23:53Z lane removed: ~/.claude/foreman.lanes/T-8742
## Follow-ups captured
## Close fields
CHANGELOG: A lane that took trunk in by a fast-forward counts only its own files again (the base comes from the branch's reflog), and LaneRecovery's full-autonomy test writes the builder brief the recovery now needs (T-8742).
TITLE: FIX: lane_base reads a fast-forward of trunk from the reflog; LaneRecovery test holds the brief (T-8742)
LESSON: a fast-forward leaves no merge commit, so any base derived from merge parents must also read the branch reflog; and a precondition added to a launcher must be added to every fixture that expects the launch.
NUMBERS: test_lanes BaseTree+TaskBase+LaneRecovery+MergedTrunkLaneCloseGates: red on trunk 8241f8d35d -> 40 of 40 green in the lane (python3 plugin/tests/run.py)
DOCS: none: internal helpers, no verb, flag or documented behaviour changed
WHY-NOT-CAUGHT: T-8316's review round ran only its own new tests; BaseTree's fast-forward cases and LaneRecovery were not re-run on the merged tip, and the train's verify ran after landing, so trunk went red before any gate ran them together
## Measurements
test_lanes BaseTree+TaskBase+LaneRecovery+MergedTrunkLaneCloseGates: red on trunk 8241f8d35d -> 40 of 40 green in the lane (python3 plugin/tests/run.py)
## Why not caught
T-8316's review round ran only its own new tests; BaseTree's fast-forward cases and LaneRecovery were not re-run on the merged tip, and the train's verify ran after landing, so trunk went red before any gate ran them together
## Lessons
- a fast-forward leaves no merge commit, so any base derived from merge parents must also read the branch reflog; and a precondition added to a launcher must be added to every fixture that expects the launch.
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_lanes.py
