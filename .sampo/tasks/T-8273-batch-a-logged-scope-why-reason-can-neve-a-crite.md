---
id: T-8273
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/workflowlint.py, plugin/templates/brief.md, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_builder.py, plugin/tests/test_close_gates.py, plugin/tests/test_core.py, plugin/tests/test_lane_brief.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:00Z
updated: 2026-12-03T05:16:58Z
asked: derived
batch: [T-3570, T-7342, T-7545]
planned_by: run-plan
rival_at: 2026-11-30T08:36:34Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_brief_cited_files, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: foreman/T-8273
base: 4a2e62349752af91154b680f69c7a7e80476e851
base_tree: b1b152c35d85f30356e89d1d04bd4381b047f0d8
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T12:44:25Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/workflowlint.py, plugin/templates/brief.md]
builder_model: haiku
review_tree: 8070580fe105
ptier: normal
ptier_why: claimed M; 7 files; 414 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py
verified: strong
unproven: [meaning]
pilot_for: tip:7aef75ecbcb0087b9566e70b7954800280125e12
pilot_inputs: 5df25f3b14561bad2051015cac6f5530b71350c3db80ea1611ddc06b944efa12
pilot_ok: [edge:7aef75ecbcb0087b9566e70b7954800280125e12]
pilot_reason: 
pilot_done_at: 2026-12-01T00:14:35Z
pilot_exc_tip: 7aef75ecbcb0087b9566e70b7954800280125e12
pilot_exc_tries: 4
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T21:43:52Z
run_kept: ~/.claude/foreman.lanes/T-8273
deferred_to: T-9146
deferred_tree: 8070580fe105
reviewed_tip: 7aef75ecbcb0087b9566e70b7954800280125e12
accepted_tip: 7aef75ecbcb0087b9566e70b7954800280125e12
accepted_at: 1796084073.8
pilot_outcome: accepted
pilot_done_for: tip:7aef75ecbcb0087b9566e70b7954800280125e12
pilot_done_tip: 7aef75ecbcb0087b9566e70b7954800280125e12
lane_stop_tip: 7aef75ecbcb0087b9566e70b7954800280125e12
resume_why: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it
parked_tip: 7aef75ecbcb0087b9566e70b7954800280125e12
parked_for: T-9772
builder: 2026-12-03T05:16:58Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: A logged 'scope: <why>' reason can neve…; A criterion whose verify names a path n…; Brief steps are ticked by th…
## Raw request
> T-3570: A logged 'scope: <why>' reason can never cover a deleted tracked file: _task_files (cli.py ~1995) gives a deleted file touches = c.now() at check time, so the reason is always 'before the edit' unless the log and the close fall in the same second (which also made T-3550's test flaky under load). Use the time the deletion was first seen (e.g. the newest of the file's last recorded touch, the task's last ledger event before the check) or accept a reason logged after the file was last present
> T-7342: A criterion whose verify names a path nothing writes can never close its task, and sampo task ac ID edit N --verify refuses the fix once the bad check has evidence, even when the replacement command already ran green under that criterion (T-6036: 'grep -q T-6036 .sampo/decisions.md', a stale sync copy last written 11-06; Decisions land in state/projects/<p>/decisions.md). Fix the class: plan-time lint of verify paths (refuse a verify reading a file that does not exist and is not produced by the task's steps), and let an edit swap in a check that already ran green under the criterion
> (a follow-up captured on T-2886)
> T-7545: Brief steps are ticked by the builder and only acceptance criteria are checked: T-6495 had 4 steps and 1 criterion, so its scoring step was ticked with that module untouched. Intake gives every change-making step its own criterion, and the task close refuses a ticked step whose named file has no diff
## Interpretation
Reading 1: do T-3570, T-7342, T-7545 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8273. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3570: A logged 'scope: <why>' reason can never cover a deleted tracked file: _task_files… works — verify with `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope`
- [x] T-7342: A criterion whose verify names a path nothing writes can never close its task, and sampo… works — verify with `python3 plugin/tests/run.py test_lanes -k VerifyPathLint`
- [x] T-7545: Brief steps are ticked by the builder and only acceptance criteria are checked: T-6495… works — verify with `python3 plugin/tests/run.py test_lanes -k StepDiffGate`
## Non-goals
## Approach (options → choice → why)
1. use what exists: take the deleted file's touch time from the ledger's last recorded touch or the task's last ledger event before the check (cli.py ~1995), and add the T-7342 lint and edit swap on the existing verify evidence store; fails if: a task has no ledger event before the check, so the fallback is again 'before the edit'. 2. do less: accept a reason logged after the file was last present and skip the verify-path lint; likely outcome: T-3570 closes, but the T-7342 class and the T-7545 gap stay open. 3. new stamp: write a deletion-first-seen stamp at the first check and lint each verify path against the task's steps; fails if: a deletion is only noticed at close, so no stamp exists and the reason is still wrong. Choice 1 (60%): the ledger already records the last touch, so option 1 needs no new state; the rare never-checked deletion is the only case option 3 would fix, and it is left as a follow-up. The new tests are written first, and each -k filter must match at least one test, so an empty match counts as red.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] T-3570: A logged 'scope: <why>' reason can never cover a deleted tracked file: _task_files…
2. [x] T-7342: A criterion whose verify names a path nothing writes can never close its task, and sampo…
3. [x] T-7545: Brief steps are ticked by the builder and only acceptance criteria are checked: T-6495…
## Resume here
<!-- auto -->
- 2026-11-30T21:40:59Z steps 3/3 done
- git: foreman/T-8273; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py
## Docs impact
none: no user-facing docs changed
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 6.3s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 0s; cpu 6.0 s) / FAILED (1 classes: test_lanes.DeletedTrackedScope) [ran] [tree 62f8578def46] [world c30dcdb9a4] (2026-11-30T12:46:07Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 4.1s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 2s; cpu 2.5 s) / FAILED (1 classes: test_lanes.DeletedTrackedScope) [ran] [tree c83b4f60f489] [world c30dcdb9a4] (2026-11-30T12:46:15Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 2s; cpu 2.2 s) / OK [ran] [tree 6ae326562dc5] [world c30dcdb9a4] (2026-11-30T12:47:15Z)
- (step 1) `python3 plugin/tests/run.py test_diff_gates test_scope_own_change` → exit 0 · Ran 0 tests in 13.2s (0 jobs, 16 at a time; slowest: ; cpu 12.7 s); 25 more green in the cache / OK [ran] [tree 6ae326562dc5] [world c30dcdb9a4] (2026-11-30T12:47:29Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: VerifyPathLint 1s; cpu 1.8 s) / OK [ran] [tree 3a6f6975f89e] [world c30dcdb9a4] (2026-11-30T12:50:18Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_lanes -k StepDiffGate 2>&1 | tail -30` → ✗ exit 1 · Ran 3 tests in 3.1s (1 jobs, 16 at a time; slowest: StepDiffGate 1s; cpu 2.6 s) / FAILED (1 classes: test_lanes.StepDiffGate) [ran] [tree 5832ea310293] [world c30dcdb9a4] (2026-11-30T12:52:03Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_lanes -k StepDiffGate 2>&1 | grep -v "^ \|^$" | tail -30` → ✗ exit 1 · Ran 3 tests in 3.5s (1 jobs, 16 at a time; slowest: StepDiffGate 2s; cpu 3.1 s) / FAILED (1 classes: test_lanes.StepDiffGate) [ran] [tree 6a17ac70d490] [world c30dcdb9a4] (2026-11-30T12:52:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 5 tests in 5.1s (1 jobs, 16 at a time; slowest: StepDiffGate 4s; cpu 4.1 s) / OK [ran] [tree 1731dccbea84] [world c30dcdb9a4] (2026-11-30T12:58:23Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 3 tests in 5.3s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 4s; cpu 2.6 s) / OK [ran] [tree ff868954e9f7] [world c30dcdb9a4] (2026-11-30T13:47:30Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 11 tests in 2.8s (1 jobs, 16 at a time; slowest: VerifyPathLint 1s; cpu 2.4 s) / OK [ran] [tree ff868954e9f7] [world c30dcdb9a4] (2026-11-30T13:47:34Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 5.3s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_step_that_only_reads_its_file_is_not_judged_by_the_diff 1s, StepDiffGate.test_a_ticked_change_step_whose_named_file_has_a_diff_is_not_refused 1s, StepDiffGate.test_a_ticked_change_step_whose_named_file_has_no_diff_is_refused 1s; cpu 7.0 s) / OK [ran] [tree ff868954e9f7] [world c30dcdb9a4] (2026-11-30T13:47:40Z)
- (audit intent) `sampo:fm-reviewer a45d29adc348b34a0` → approve with nits, 1 finding [tree 52cfabc7d7ea] (2026-11-30T14:02:40Z)
- (audit adversary) `sampo:fm-reviewer a45d29adc348b34a0` → approve with nits, 0 findings [tree 52cfabc7d7ea] (2026-11-30T14:02:40Z)
- (audit edge) `sampo:fm-reviewer a45d29adc348b34a0` → approve with nits, 0 findings [tree 52cfabc7d7ea] (2026-11-30T14:02:40Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 3 tests in 5.2s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 4s; cpu 2.6 s) / OK [ran] [tree f17105c85b5e] [world c30dcdb9a4] (2026-11-30T14:08:23Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 17 tests in 3.3s (1 jobs, 16 at a time; slowest: VerifyPathLint 2s; cpu 2.8 s) / OK [ran] [tree f17105c85b5e] [world c30dcdb9a4] (2026-11-30T14:08:28Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 5.0s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_change_step_whose_named_file_has_a_diff_is_not_refused 1s, StepDiffGate.test_a_ticked_change_step_whose_named_file_has_no_diff_is_refused 1s, StepDiffGate.test_intake_accepts_a_medium_plan_with_a_criterion_per_change_step 1s; cpu 7.1 s) / OK [ran] [tree f17105c85b5e] [world c30dcdb9a4] (2026-11-30T14:08:34Z)
- (audit adversary) `fm-reviewer pass (adversary) on the final diff: the swap needs the old check never green (the weaker-green swap is refused); lint counts only producing steps by equality; cd only as a command` → no open findings [tree f17105c85b5e] (2026-11-30T14:08:34Z)
- (audit edge) `fm-reviewer pass (edge): the deletion stamp and scope reason ordering is filed as T-8839; ./../ and cd .. judged outside the repo` → covered; the open edge is T-8839 [tree f17105c85b5e] (2026-11-30T14:08:35Z)
- (audit intent) `fm-reviewer re-pass on the final diff: the intake count gate and the deletion stamp are filed as T-8838/T-8839; ScopeCoversOwnTests verify is test_hooks.py (run.py is not in the fixture repo)` → fixes hold; open items filed [tree f17105c85b5e] (2026-11-30T14:08:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:08:23Z [ran] [tree f17105c85b5e] [world c30dcdb9a4] (2026-11-30T14:08:52Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:08:28Z [ran] [tree f17105c85b5e] [world c30dcdb9a4] (2026-11-30T14:08:52Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T14:08:34Z [ran] [tree f17105c85b5e] [world c30dcdb9a4] (2026-11-30T14:08:52Z)
- (audit edge) `fm-reviewer passes (intent, adversary, edge) on the diff; criteria rerun green: test_lanes DeletedTrackedScope, VerifyPathLint, StepDiffGate; affected modules (test_core, test_builder, test_close_gates, test_lane_brief, test_lanes, test_brief_cited_files) green except 2 known-red classes (LazyPatterns, test_lane_rm_ignores_tool_caches, red on trunk); lanepilot trigger 110 OK` → deletion stamp covered by a later reason filed as T-8839; ./../ and cd .. not judged [tree f17105c85b5e] (2026-11-30T14:08:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 3 tests in 5.2s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 4s; cpu 2.5 s) / OK [ran] [tree 12b148979176d6dd22676f0f169d23894d1e9675] [world c30dcdb9a4] (2026-11-30T14:28:34Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 17 tests in 3.3s (1 jobs, 16 at a time; slowest: VerifyPathLint 2s; cpu 2.8 s) / OK [ran] [tree 12b148979176d6dd22676f0f169d23894d1e9675] [world c30dcdb9a4] (2026-11-30T14:28:34Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 5.0s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_change_step_whose_named_file_has_no_diff_is_refused 1s, StepDiffGate.test_a_ticked_change_step_whose_named_file_has_a_diff_is_not_refused 1s, StepDiffGate.test_a_ticked_step_that_only_reads_its_file_is_not_judged_by_the_diff 1s; cpu 6.9 s) / OK [ran] [tree 12b148979176d6dd22676f0f169d23894d1e9675] [world c30dcdb9a4] (2026-11-30T14:28:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 12b148979176] (2026-11-30T14:30:37Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree e2532fc541b5] (2026-11-30T14:32:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 4 tests in 62.4s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 18s; cpu 13.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:27:30Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 19 tests in 33.1s (1 jobs, 16 at a time; slowest: VerifyPathLint 19s; cpu 13.6 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:27:30Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 26.9s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_change_step_whose_named_file_has_a_diff_is_not_refused 8s, StepDiffGate.test_a_ticked_change_step_whose_named_file_has_no_diff_is_refused 6s, StepDiffGate.test_intake_without_criteria_yet_is_taken_and_its_criteria_come_later 6s; cpu 27.9 s; waited 8 s of 27 s wall for a slot (29%), 36 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T16:27:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 4 tests in 138.8s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 67s; cpu 14.1 s; waited 20 s of 139 s wall for a slot (15%), 20 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T18:00:56Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 19 tests in 132.3s (1 jobs, 16 at a time; slowest: VerifyPathLint 45s; cpu 15.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T18:00:56Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 52.0s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_step_that_only_reads_its_file_is_not_judged_by_the_diff 9s, StepDiffGate.test_a_ticked_change_step_whose_named_file_has_no_diff_is_refused 7s, StepDiffGate.test_intake_without_criteria_yet_is_taken_and_its_criteria_come_later 7s; cpu 29.9 s; waited 20 s of 52 s wall for a slot (39%), 102 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T18:00:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 4 tests in 115.7s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 64s; cpu 13.7 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T19:06:43Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 19 tests in 113.0s (1 jobs, 16 at a time; slowest: VerifyPathLint 34s; cpu 15.0 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T19:06:43Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 66.9s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_change_step_whose_named_file_has_a_diff_is_not_refused 21s, StepDiffGate.test_a_ticked_step_that_only_reads_its_file_is_not_judged_by_the_diff 18s, StepDiffGate.test_a_slash_word_that_is_no_file_name_is_not_a_named_file 16s; cpu 29.5 s; waited 10 s of 67 s wall for a slot (14%), 24 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T19:06:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 4 tests in 17.5s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 7s; cpu 3.4 s; waited 7 s of 17 s wall for a slot (38%), 7 s summed over jobs) / OK [ran] [tree e2532fc541b5] [world c30dcdb9a4] (2026-11-30T21:33:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 19 tests in 24.3s (1 jobs, 16 at a time; slowest: VerifyPathLint 7s; cpu 3.8 s; waited 14 s of 24 s wall for a slot (57%), 14 s summed over jobs) / OK [ran] [tree e2532fc541b5] [world c30dcdb9a4] (2026-11-30T21:33:51Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 109.9s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_change_step_whose_named_file_has_a_diff_is_not_refused 66s, StepDiffGate.test_a_ticked_change_step_whose_named_file_has_no_diff_is_refused 66s, StepDiffGate.test_intake_refuses_a_medium_plan_whose_change_steps_outnumber_its_criteria 66s; cpu 20.2 s; waited 34 s of 110 s wall for a slot (31%), 238 s summed over jobs) / OK [ran] [tree e2532fc541b5] [world c30dcdb9a4] (2026-11-30T21:35:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DeletedTrackedScope` → exit 0 · Ran 5 tests in 35.1s (1 jobs, 16 at a time; slowest: DeletedTrackedScope 12s; cpu 4.3 s; waited 20 s of 35 s wall for a slot (57%), 20 s summed over jobs) / OK [ran] [tree 9b14fd177e7c] [world c30dcdb9a4] (2026-11-30T21:43:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e2532fc541b5] (2026-11-30T21:43:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e2532fc541b5] (2026-11-30T21:43:47Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k VerifyPathLint` → exit 0 · Ran 20 tests in 16.3s (1 jobs, 16 at a time; slowest: VerifyPathLint 4s; cpu 3.8 s; waited 9 s of 16 s wall for a slot (54%), 9 s summed over jobs) / OK [ran] [tree 9b14fd177e7c] [world c30dcdb9a4] (2026-11-30T21:44:04Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k StepDiffGate` → exit 0 · Ran 8 tests in 25.4s (8 jobs, 16 at a time; slowest: StepDiffGate.test_a_ticked_change_step_whose_named_file_has_a_diff_is_not_refused 2s, StepDiffGate.test_a_ticked_step_that_only_reads_its_file_is_not_judged_by_the_diff 2s, StepDiffGate.test_intake_accepts_a_medium_plan_with_a_criterion_per_change_step 2s; cpu 7.9 s; waited 20 s of 25 s wall for a slot (79%), 106 s summed over jobs) / OK [ran] [tree 9b14fd177e7c] [world c30dcdb9a4] (2026-11-30T21:44:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8070580fe105] (2026-12-01T00:14:19Z)
- (audit intent) `fm audit run (findings deferred to T-9146)` → ok [tree 8070580fe105] (2026-12-01T00:14:20Z)
- (audit adversary) `fm audit run (findings deferred to T-9146)` → ok [tree 8070580fe105] (2026-12-01T00:14:22Z)
## Log
- 2026-11-29T23:25:00Z created
- 2026-11-30T08:34:46Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T09:38:42Z planning pass: wrote dissent from one model call
- 2026-11-30T09:38:55Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/workflowlint.py, plugin/templates/brief.md
- 2026-11-30T12:44:23Z lane: ~/.claude/foreman.lanes/T-8273 on foreman/T-8273
- 2026-11-30T12:44:25Z focused
- 2026-11-30T12:44:25Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T12:44:38Z focused
- 2026-11-30T12:46:25Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/templates/brief.md', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T12:48:34Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/templates/brief.md', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T13:11:29Z hypothesis: the adversary (swap to a hollow check) and reviewer read/write findings are real; fixed by _hollow_cmd in swap_green and extension-only step_change_files; expect VerifyPathLint, StepDiffGate green and no other class change
- 2026-11-30T13:28:25Z hypothesis: the verify lint (T-7342) and the intake refusal (T-7545) are too strict for fixtures: a scoped file or shell text is judged as a missing path; fix in verify_path_misses (scope, whitespace, ..) and intake (only with --ac). Red first: new tests fail now.
- 2026-11-30T13:28:54Z hypothesis: verify_path_misses(scope=) and the space/../ skips fix the lint fixtures; the CLI scope pass-through is still missing. Checking VerifyPathLint now.
- 2026-11-30T13:29:42Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/templates/brief.md', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py']
- 2026-11-30T13:29:43Z scope: test_builder.py gated() takes a step: the Green fixture names the file its step writes, because the verify lint now reads that name (the fixture was the only one judged by it)
- 2026-11-30T13:30:35Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/templates/brief.md', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_close_gates.py']
- 2026-11-30T13:30:36Z scope: test_close_gates.py PostMergeProof creates other/run.py: the verify lint now judges a verify that names a missing file, and that case is about which command earns the proof
- 2026-11-30T13:35:52Z hypothesis: the 8 wide-run reds are my verify lint refusing fixtures whose verify reads a file the temp repo lacks and no step names; plus two lint bugs (pytest ids, -p/-k values). Fixed: lint strips ::id and skips pattern values; fixtures name their file in the step. lane rm refusal is lanes.py _ignored, untouched by the diff.
- 2026-11-30T13:35:53Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/templates/brief.md', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_close_gates.py', 'plugin/tests/test_core.py']
- 2026-11-30T13:35:53Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/templates/brief.md', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_close_gates.py', 'plugin/tests/test_core.py', 'plugin/tests/test_lane_brief.py']
- 2026-11-30T13:59:36Z follow-ups settled: f-5dd6c90d captured T-8838, f-29b4e0a5 captured T-8839, f-648d832a captured T-8840
- 2026-11-30T13:59:40Z decide: review fixes: swap needs a never-passed old check; lint is cd-as-command, equality on producing steps, ./../ outside; ScopeCoversOwnTests keeps test_hooks.py (run.py is not in the fixture repo, the lint refuses it)
- 2026-11-30T14:09:19Z done
- 2026-11-30T14:09:29Z committed 25e6d86679 (8 files)
- 2026-11-30T14:28:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T14:32:34Z lane pilot: changes needed: intent, adversary with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/cli.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T16:27:33Z lane pilot: reviewed at 7aef75ecbcb0, changes needed: waiting for the builder's next commit
- 2026-11-30T18:01:00Z lane pilot: reviewed at 7aef75ecbcb0, changes needed: waiting for the builder's next commit
- 2026-11-30T19:06:53Z lane pilot: reviewed at 7aef75ecbcb0, changes needed: waiting for the builder's next commit
- 2026-11-30T19:07:01Z steer (lead, full autonomy, andon answer): keep the refusal and the S-tier exemption (T-7545); generating per-step criteria in intake is a separate feature, not this task
- 2026-11-30T21:43:52Z lane pilot: tip moved during review (lane was at 7aef75ecbcb0, now 7aef75ecbcb0); nothing accepted, rerun the pilot
- 2026-11-30T22:15:50Z scope: plugin/tests/test_never_ran.py: its fixtures used verify paths no step names, which this task's T-7342 lint now refuses at task new; the steps now name the file
- 2026-12-01T03:17:39Z left out of a merge train: its merge turns the repo-shape classes red (test_bench.Bench, test_bookkeeping.StepEvidence)
- 2026-12-01T03:20:30Z land: parked: its merge turns the repo-shape classes red (test_bench.Bench, test_bookkeeping.StepEvidence)
- 2026-12-02T00:29:38Z blocked: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:13:55Z lane removed: ~/.claude/foreman.lanes/T-8273 (branch foreman/T-8273 kept: not merged)
- 2026-12-03T05:14:57Z unblocked
- 2026-12-03T05:16:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8273.builder.md
## Follow-ups captured
- [captured T-8838] FIX: A deleted tracked file is stamped with the newest task edit, so a scope reason logged after the last edit covers a later deletion: stamp deletions at first sight, or require the reason to name the file (T-8273 review) (f-5dd6c90d folded)
- [captured T-8839] FIX: The intake gate counts change steps against criteria (len(changes) > len(acs)) instead of giving each change step its own criterion; non-change criteria can satisfy the count (T-8273 review) (f-29b4e0a5 folded)
- [captured T-8840] FIX: A cp or mv source is judged as written by verify_path_misses; only the target is written (T-8273 review, LOW) (f-648d832a folded)
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest request is a batch fix of three Sampo defects: deleted-file scope timing in `_task_files` (`plugin/lib/sampo/cli.py` ~1995), uncloseable `--verify` paths in `sampo task ac edit --verify`, and per-step criteria/diff enforcement in task intake/close.
- It could mean only the T-3570 timestamp semantics change: `scope: <why>` validation must compare against first-seen deletion/last-present time, not `c.now()`, in `_task_files`.
- It could mean only the T-7342 acceptance-check lifecycle change: add a plan-time `workflowlint.py` rule for verify paths and let `task ac edit --verify` replace a failing check with a green-evidenced command.
- It could mean only the T-7545 intake/close change: brief intake creates one criterion per change-making step and `task close` refuses ticked steps whose named file lacks a diff.
Approaches:
- In `_task_files`, for absent tracked files compute `first_seen_deleted` as the newest file-specific ledger touch or the last task ledger event before the current check (excluding the check/scope event), then validate scope reasons against that time instead of `c.now()`.
- In `plugin/lib/sampo/workflowlint.py` and `cli.py` plan verification, extract static read paths from each `criterion.verify` command, resolve them against project root, and reject paths that are absent and not listed as produced by the task’s steps; for `task ac edit --verify`, permit the new check…
- In intake (`sampo task create`/brief parsing in `cli.py` or `lanes.py`), synthesize a criterion for every step that names a changed file, with `verify` targeting that file/path, and store a step-to-criterion link for close validation.
- In `task close`, for each ticked step with a named file, take its diff against the task baseline (task start/HEAD) and refuse close when there is no diff for that file unless the linked criterion already has passing evidence.
Failure modes:
- Using the last task ledger event before check as `first_seen_deleted` can pick an unrelated event or the check’s own write, so a reason logged after deletion appears valid only because of a later non-file event; the time must be file-specific or exclude scope/close/check events.
- A verify-path lint that treats every path token as a read can block valid commands that read pre-existing inputs, use shell expansion/globs, or write-then-read; it must limit to static, unresolved read paths and step-produced outputs.
- Letting `task ac edit --verify` reuse already-green evidence can accept a pass for a different verify command, criterion, or stale pre-fix state if evidence is keyed only by criterion ID; the green evidence must match the replacement command and criterion.
- Per-step criteria and the no-diff close gate can fail legitimate steps with no named file, renamed/generated/binary files, or untracked artifacts, or false-pass if the diff baseline is the wrong commit; the gate must map steps to files and baselines explicitly.
## Dissent
- [x] rival reading: The likeliest request is a batch fix of three Sampo defects: deleted-file scope timing in `_task_files` (`plugin/lib/sampo/cli.py` ~1995), uncloseable `--verify` paths in `sampo task ac edit --verify`, and per-step criteria/diff enforcement in task intake/close. — answered: adopted: this matches Reading 1, which batches the three defects with one plan read and one gate run. Rival reading: The likeliest request is a batch fix of three Sampo defects: deleted-file scope ti…
- [x] rival reading: It could mean only the T-7342 acceptance-check lifecycle change: add a plan-time `workflowlint.py` rule for verify paths and let `task ac edit --verify` replace a failing check with a green-evidenced command. — answered: rejected: the brief lists three members for one batch, and the other two keep their own criteria here. Rival reading: It could mean only the T-7342 acceptance-check lifecycle change: add a plan-time …
- [x] rival reading: It could mean only the T-7545 intake/close change: brief intake creates one criterion per change-making step and `task close` refuses ticked steps whose named file lacks a diff. — answered: rejected: the same reason as above; the T-7545 intake and close change stays in this batch with its own criterion. Rival reading: It could mean only the T-7545 intake/close change: brief intake creat…
- [x] rival approach: In `plugin/lib/sampo/workflowlint.py` and `cli.py` plan verification, extract static read paths from each `criterion.verify` command, resolve them against project root, and reject paths that are absent and not listed as produced by the task’s steps; for `task ac edit --verify`, permit the new check… — answered: adopted: this is the T-7342 fix. A plan-time lint rejects a verify path that is absent and not produced by the task's steps, and an edit may swap in a check that already ran green. Rival approach: In…
- [x] rival approach: In intake (`sampo task create`/brief parsing in `cli.py` or `lanes.py`), synthesize a criterion for every step that names a changed file, with `verify` targeting that file/path, and store a step-to-criterion link for close validation. — answered: adopted: this is the T-7545 fix. Intake gives each change-making step its own criterion and stores the step-to-criterion link that close checks. Rival approach: In intake (task create and brief parsi…
- [x] rival approach: In `task close`, for each ticked step with a named file, take its diff against the task baseline (task start/HEAD) and refuse close when there is no diff for that file unless the linked criterion already has passing evidence. — answered: adopted: the brief's refusal, with the exception the rival adds: a ticked step whose linked criterion already has passing evidence is not refused, so a green step is not blocked by an empty diff. Riv…
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench_family.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_code_tui.py, plugin/tests/…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Lessons
- A lint or swap rule judged by substring or by a command word fails open; match tokens by equality and judge a cd only as a command
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/tests/test_builder.py
- plugin/tests/test_close_gates.py
- plugin/tests/test_core.py
- plugin/tests/test_lane_brief.py
