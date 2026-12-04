---
id: T-6361
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-25T09:40:47Z
updated: 2026-11-27T04:48:19Z
asked: derived
builder_model: haiku
base: fd724c1c5d5c5117d6fe864da9e6529dae84adf9
base_tree: eccb06e79415cbfcd937e561aaebacdaad3c1101
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T10:51:50Z
plan0_scope: [plugin/lib/sampo/lanes.py]
recoveries: [uncommitted@2026-11-25T12:26:05Z]
builder_returned: 2026-11-27T03:49:14Z
pilot_for: 2026-11-27T03:49:14Z
review_tree: 93f16f8ef50f
pilot_tip: cdb586c3e44136398b92e2be842c1d29da0012c3
pilot_code: 3667daf8bcc3
pilot_ok: []
pilot_done_for: 2026-11-27T03:49:14Z
pilot_done_tip: 1fb89e9dc6331c91694f31f4f43d601d07fa164b
pilot_outcome: accepted
inferred_deps: [T-6342]
inferred_why: T-6342: named in its request
deferred_to: T-7112
deferred_tree: 93f16f8ef50f
reviewed_tip: 3d6d9c1b028c423baec90c55ad6a8365f456daca
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, 1 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/register.tsx, plugin/lib/fmguard.py, plugin/tests/test_guard.py, 2 left out
accepted_tip: 3d6d9c1b028c423baec90c55ad6a8365f456daca
accepted_at: 1795751571.7
pilot_started: 1795750856
resolves: [changes_asked@2026-11-27T03:40:57Z]
returned_tip: 1fb89e9dc6331c91694f31f4f43d601d07fa164b
pilot_done_at: 2026-11-27T03:52:52Z
lane_stop: merged 2026-11-27T04:30:24Z
verified: strong
---
# Already-true close is fooled by a criterion that names an existing test: T-6342 (cut skill bodies to 2600 bytes) was closed done with no builder because its verify, -k LeadContextBudget, was T-6310's test that passes without the cut
## Raw request
> Already-true close is fooled by a criterion that names an existing test: T-6342 (cut skill bodies to 2600 bytes) was closed done with no builder because its verify, -k LeadContextBudget, was T-6310's test that passes without the cut
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a criterion whose verify selects only tests that existed before the task was created, or whose selected tests a dependency added, is never closed as already true without a model's check that those tests assert the criterion's own numbers or behaviour; T-6342's old criteria are refused as already true — verify with `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: AlreadyTrueNeedsOwnTest red on trunk (T-6342's shape closes)
2. [x] lanes.py ~5568-5649: before an already-true close, the selected test ids must be added after the task's creation or judged (local model, Haiku fallback) to assert the criterion text; otherwise brief a builder and tell it the criterion's test does not encode the change yet
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · run.py: no test matches test_lanes with -k AlreadyTrueNeedsOwnTest [ran] [world c30dcdb9a4] (2026-11-25T09:48:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · run.py: no test matches test_lanes with -k AlreadyTrueNeedsOwnTest [ran] [world c30dcdb9a4] (2026-11-25T10:51:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 21.5s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.1 s; waited 20 s of 21 s wall for a slot (94%), 20 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree f8bb5c0d01ca] [world c30dcdb9a4] (2026-11-25T10:57:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 42.1s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.5 s; waited 40 s of 42 s wall for a slot (95%), 40 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree f8bb5c0d01ca] [world c30dcdb9a4] (2026-11-25T11:07:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 21.6s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.2 s; waited 20 s of 22 s wall for a slot (93%), 20 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 9b3f679ad1ae] [world c30dcdb9a4] (2026-11-25T11:10:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 21.7s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.5 s; waited 20 s of 22 s wall for a slot (92%), 20 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 129008c68cc0] [world c30dcdb9a4] (2026-11-25T11:11:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest 2>&1 | tail -40` → ✗ exit 1 · Ran 1 tests in 22.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.6 s; waited 20 s of 22 s wall for a slot (91%), 20 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree bcfded77307b] [world c30dcdb9a4] (2026-11-25T11:16:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest 2>&1 | tail -50` → ✗ exit 1 · Ran 1 tests in 21.1s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s; waited 20 s of 21 s wall for a slot (95%), 20 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree bcfded77307b] [world c30dcdb9a4] (2026-11-25T11:19:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 7.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 5.4 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree dd5b1c73e136] [world c30dcdb9a4] (2026-11-25T12:33:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.7 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 147d309175c9] [world c30dcdb9a4] (2026-11-25T12:33:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.9 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree f51f714922cc] [world c30dcdb9a4] (2026-11-25T12:34:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.7 s) / OK [ran] [tree 26a9a7fecc45] [world c30dcdb9a4] (2026-11-25T12:34:09Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.7 s) / OK [ran] [tree 26a9a7fecc45] [world c30dcdb9a4] (2026-11-25T12:34:09Z)
- `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 9.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 6.7 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree 26a9a7fecc45] [world c30dcdb9a4] (2026-11-25T12:34:26Z)
- `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.6 s) / OK [ran] [tree 26a9a7fecc45] [world c30dcdb9a4] (2026-11-25T12:34:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.5 s) / OK [ran] [tree f3868ae6b8a6] [world c30dcdb9a4] (2026-11-25T12:38:04Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.5 s) / OK [ran] [tree f3868ae6b8a6] [world c30dcdb9a4] (2026-11-25T12:38:04Z)
- `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 1 tests in 7.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 6.1 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree f3868ae6b8a6] [world c30dcdb9a4] (2026-11-25T12:38:22Z)
- `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree f3868ae6b8a6] [world c30dcdb9a4] (2026-11-25T12:38:22Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b3777dbb129b] (2026-11-25T12:42:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 55f089097eef] (2026-11-25T14:36:31Z)
- (audit intent) `fm audit run (findings deferred to T-7000)` → ok [tree ac47bfc80c85] (2026-11-26T23:20:40Z)
- (audit adversary) `fm audit run (findings deferred to T-7000)` → ok [tree ac47bfc80c85] (2026-11-26T23:20:40Z)
- `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → ✗ exit 1 · Ran 13 tests in 117.8s (13 jobs, 16 at a time; slowest: Lanes.test_AlreadyTrueNeedsOwnTest_a_whole_file_run_counts_only_a_commit_that_adds_a_test 7s, … ill_read, test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_test_added_after_the_task_counts_only_if_selected, test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_whole_file_run_counts_only_a_commit_that_adds_a_test, test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_k_word_in_a_source_module_does_not_make_its_later_commit_a_test_change, test_lanes.Lanes.test_AlreadyTrueNeedsOwnTest_a_pre_existing_module_without_test_in_its_name_is_still_read, +8 more) (start tree + this task's tests) [ran] [tree e79b2bb0ad76] [world c30dcdb9a4] (2026-11-27T03:47:52Z)
- `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 13 tests in 36.0s (13 jobs, 16 at a time; slowest: Lanes.test_AlreadyTrueNeedsOwnTest_a_test_added_after_the_task_counts_only_if_selected 6s, Lanes.test_AlreadyTrueNeedsOwnTest_a_k_filter_attached_to_its_flag_is_still_read 6s, Lanes.test_AlreadyTrueNeedsOwnTest_a_trailing_comment_naming_the_test_is_not_a_test_change 6s; cpu 31.6 s; waited 20 s of 36 s wall for a slot (56%), 167 s summed over jobs) / OK [ran] [tree e79b2bb0ad76] [world c30dcdb9a4] (2026-11-27T03:47:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e79b2bb0ad76] (2026-11-27T03:50:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e79b2bb0ad76] (2026-11-27T03:50:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 93f16f8ef50f] (2026-11-27T03:52:46Z)
- (audit adversary) `fm audit run (findings deferred to T-7112)` → ok [tree 93f16f8ef50f] (2026-11-27T03:52:46Z)
- (audit edge) `fm audit run (findings deferred to T-7112)` → ok [tree 93f16f8ef50f] (2026-11-27T03:52:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k AlreadyTrueNeedsOwnTest` → exit 0 · Ran 14 tests in 4.0s (14 jobs, 16 at a time; slowest: Lanes.test_AlreadyTrueNeedsOwnTest_a_comment_naming_the_test_is_not_a_test_change 2s, Lanes.test_AlreadyTrueNeedsOwnTest_a_whole_file_run_counts_only_a_commit_that_adds_a_test 2s, Lanes.test_AlreadyTrueNeedsOwnTest_a_k_word_in_a_source_module_does_not_make_its_later_commit_a_test_change 2s; cpu 8.6 s) / OK [ran] [tree 6c96c74b796a] [world c30dcdb9a4] (2026-11-27T04:30:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3d6d9c1b0)` → as recorded before the merge, after lane tip 3d6d9c1b0 [tree 6c96c74b796a] (2026-11-27T04:30:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3d6d9c1b0)` → as recorded before the merge, after lane tip 3d6d9c1b0 [tree 6c96c74b796a] (2026-11-27T04:30:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3d6d9c1b0)` → as recorded before the merge, after lane tip 3d6d9c1b0 [tree 6c96c74b796a] (2026-11-27T04:30:42Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3d6d9c1b0)` → as recorded before the merge, after lane tip 3d6d9c1b0 [tree 6c96c74b796a] (2026-11-27T04:30:42Z)
## Log
- 2026-11-25T09:40:47Z created
- 2026-11-25T10:51:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6361.builder.md
- 2026-11-25T10:51:43Z lane: ~/.claude/foreman.lanes/T-6361 on foreman/T-6361
- 2026-11-25T10:51:44Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-6361
- 2026-11-25T10:51:50Z focused
- 2026-11-25T10:51:50Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T10:52:00Z focused
- 2026-11-25T12:26:05Z builder stopped: lane ~/.claude/foreman.lanes/T-6361 removed, work kept on foreman/T-6361 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-25T12:26:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6361.builder.md
- 2026-11-25T12:32:19Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a9cedd83254f9522e: its start point is now this checkout's (was 23d923028); work done in the other is not in this diff
- 2026-11-25T12:32:19Z focused
- 2026-11-25T12:32:24Z focused
- 2026-11-25T12:42:34Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T14:37:42Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T20:31:51Z lane pilot: reviewed at 139a556e3085, changes needed: waiting for the builder's next commit
- 2026-11-25T21:32:22Z lane pilot: reviewed at cdb586c3e441, changes needed: waiting for the builder's next commit
- 2026-11-27T00:52:53Z merged worktree-agent-a9cedd83254f9522e in merge train
- 2026-11-27T03:49:14Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T04:30:24Z merged worktree-agent-a9cedd83254f9522e in merge train
- 2026-11-27T04:30:51Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T04:30:56Z done
- 2026-11-27T04:30:56Z land: close commit pending
- 2026-11-27T04:48:18Z committed 1e68b17db (1 file)
- 2026-11-27T04:48:19Z land: close committed
- 2026-11-27T04:48:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9cedd83254f9522e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6342 [PERFORMANCE M, active, 3 steps] Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extra…
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-3292 [FEATURE M, done, 3 steps] Moon C-006005: a builder brief cites a recipe from the nearest closed task (files touched, each step with the command that passed it, i…
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
