---
id: T-9372
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T10:06:25Z
updated: 2026-12-01T14:04:14Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
builder_model: haiku
base: dd47c9b4b51166d43a42f336dc571bee6ea2a5e5
base_tree: 723bc7f445c051edc982994fa3d7f1e2dedaa5fd
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T10:23:36Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py]
base_note: Calibration: this plan states Choice 70% where FIX M closes (468) held on the first finish 92% of the time: 22 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-12-01T10:51:36Z
returned_tip: 5ee9b445a7ee7213fef254fce590482cafe6b5e3
pilot_for: 2026-12-01T10:51:36Z
review_tree: d2bee047a25d
deferred_to: T-9399
deferred_tree: d2bee047a25d
reviewed_tip: 6df0973a081ee7cc89b86a96f00df8490c5e54a1
ptier: normal
ptier_why: claimed M; 7 files; 256 changed lines; no linked test for plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, 1 left out
accepted_tip: 6df0973a081ee7cc89b86a96f00df8490c5e54a1
accepted_at: 1796122584.9
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-01T10:51:36Z
pilot_done_tip: fda2fa61218e17e530a8aa403668a0595190d3fa
pilot_done_at: 2026-12-01T10:56:25Z
lane_stop: merged 2026-12-01T11:50:38Z
verified: strong
---
# Runner idles behind stuck lanes: a passed wide queue head holds its whole scope behind lanes looping in exception or changes_asked; close-gate refusals of the pilot's accept loop as exception; the land re-holds dead changes_asked lanes every pass
## Raw request
> Runner idles behind stuck lanes: a passed wide queue head holds its whole scope behind lanes looping in exception or changes_asked; close-gate refusals of the pilot's accept loop as exception; the land re-holds dead changes_asked lanes every pass
## Interpretation
Reading 1: three separate defects, one per symptom (serve._batch head hold, pilot close-refusal record, land re-hold), each fixed in its own module and covered by its own red test. Reading 2: one shared root cause, where lanes in exception or capped changes_asked are not treated as settled, so one stuck-state predicate should drive all three fixes. Reading 1 holds: the brief has three checkboxes with three different verify commands in three different modules, and it asks for each outcome separately. A shared predicate is an implementation choice that can come later, not a reason to merge the three tasks now.
## Assumptions (confidence)
## Acceptance criteria
- [x] a queue head passed for overlap with a lane whose pilot sits in an exception or capped changes_asked hold stops holding its scope, so tasks behind it start — verify with `python3 plugin/tests/run.py test_serve -k Head`
- [x] a pilot accept the close gate refuses (unsettled follow-up, scope, ANDON) is recorded once with its gate reason and not retried as an exception until the brief or tip changes — verify with `python3 plugin/tests/run.py test_lanepilot -k CloseRefused`
- [x] the land skips lanes whose changes_asked is capped, blocked or done without re-holding them each pass — verify with `python3 plugin/tests/run.py test_lanes -k DeadHold`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the lane states the pilot already writes (exception, changes_asked with its cap, blocked, done) and check them in serve._batch, in the pilot's accept record and in the land's skip; fails if: a capped changes_asked and a live one share a state value, so the check releases a lane that is still being worked. 2. do less: fix only the serve._batch head hold; likely outcome: the runner stops idling, but the pilot keeps logging close refusals as exceptions and the land keeps re-holding dead lanes, so the other two criteria stay red. 3. new shared stuck-lane predicate in its own module used by serve, the pilot and the land; likely outcome: one definition of stuck, but a new module and imports across three subsystems for what is a small check, a larger diff than the defects need. Choice 1 (70%): option 1 keeps each fix inside the three existing places, adds no module, and gives each defect its own red test as the steps require. The failure named in option 1 is checked by those tests rather than assumed; the 30% doubt is that the existing state values may not separate capped from live changes_asked, which only reading the code will settle.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_serve.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] Red first: model each of the three in a test on the start tree; sampo task prove
2. [x] Fix serve._batch head hold, the pilot's close-refusal record, the land's hold skip
## Resume here
<!-- auto -->
- 2026-12-01T10:47:21Z steps 2/2 done
- git: worktree-agent-aed152ebcad327721; 4 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py
- touched since last checkpoint: plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k CloseRefused [ran] [world c30dcdb9a4] (2026-12-01T10:20:41Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · run.py: no test matches test_lanes with -k DeadHold [ran] [world c30dcdb9a4] (2026-12-01T10:20:41Z)
- `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 41 tests in 22.3s (40 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, HeadYields 1s; cpu 28.0 s; waited 15 s of 22 s wall for a slot (67%), 147 s summed over jobs; left free slots to others: a priority run 2 s of 22 s wall) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:31:37Z)
- `python3 plugin/tests/run.py test_serve -k Head` → ✗ exit 1 · Ran 44 tests in 76.8s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, HeadStuckLane 2s; cpu 28.8 s; waited 72 s of 77 s wall for a slot (93%), 584 s summed over jobs; left free slots to others: a priority run 5 s of 77 s wall) / FAILED (1 classes: test_serve.HeadStuckLane) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:31:37Z)
- `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k CloseRefused (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:31:53Z)
- `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · Ran 4 tests in 5.1s (1 jobs, 14 at a time; slowest: CloseRefused 3s; cpu 2.5 s) / FAILED (1 classes: test_lanepilot.CloseRefused) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:31:53Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · run.py: no test matches test_lanes with -k DeadHold (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:32:09Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · Ran 1 tests in 3.5s (1 jobs, 14 at a time; slowest: DeadHold 2s; cpu 2.1 s) / FAILED (1 classes: test_lanes.DeadHold) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:32:09Z)
- `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 41 tests in 26.3s (40 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 5s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 4s, HeadYields 2s; cpu 29.6 s; waited 15 s of 26 s wall for a slot (58%), 162 s summed over jobs; left free slots to others: a priority run 2 s of 26 s wall) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:12Z)
- `python3 plugin/tests/run.py test_serve -k Head` → ✗ exit 1 · Ran 44 tests in 83.3s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, HeadStuckLane 2s; cpu 26.1 s; waited 81 s of 83 s wall for a slot (97%), 887 s summed over jobs; left free slots to others: a priority run 29 s of 83 s wall) / FAILED (1 classes: test_serve.HeadStuckLane) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:12Z)
- `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k CloseRefused (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:26Z)
- `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · Ran 4 tests in 3.0s (1 jobs, 14 at a time; slowest: CloseRefused 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot.CloseRefused) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:26Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · run.py: no test matches test_lanes with -k DeadHold (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:38Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 1.9 s) / FAILED (1 classes: test_lanes.DeadHold) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:38Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · Ran 4 tests in 3.1s (1 jobs, 14 at a time; slowest: CloseRefused 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot.CloseRefused) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:52Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 2.0 s) / FAILED (1 classes: test_lanes.DeadHold) [ran] [tree d4ee180083fe] [world c30dcdb9a4] (2026-12-01T10:34:56Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 44 tests in 8.1s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, HeadStuckLane 2s; cpu 25.0 s; waited 7 s of 8 s wall for a slot (84%), 40 s summed over jobs; left free slots to others: a priority run 3 s of 8 s wall) / OK [ran] [tree 312c2c6ec240] [world c30dcdb9a4] (2026-12-01T10:36:45Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 44 tests in 8.1s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, HeadStuckLane 2s; cpu 25.0 s; waited 7 s of 8 s wall for a slot (84%), 40 s summed over jobs; left free slots to others: a priority run 3 s of 8 s wall) / OK [ran] [tree 312c2c6ec240] [world c30dcdb9a4] (2026-12-01T10:36:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 14 at a time; slowest: CloseRefused 3s; cpu 2.5 s) / OK [ran] [tree 3eb559f5b5fb] [world c30dcdb9a4] (2026-12-01T10:38:56Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 14 at a time; slowest: CloseRefused 3s; cpu 2.5 s) / OK [ran] [tree 3eb559f5b5fb] [world c30dcdb9a4] (2026-12-01T10:38:56Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 1.9 s) / OK [ran] [tree ce2cf06e207d] [world c30dcdb9a4] (2026-12-01T10:39:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · Ran 5 tests in 8.9s (1 jobs, 14 at a time; slowest: CloseRefused 6s; cpu 3.0 s) / FAILED (1 classes: test_lanepilot.CloseRefused) [ran] [tree b3c1293627d9] [world c30dcdb9a4] (2026-12-01T10:48:46Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → exit 0 · Ran 5 tests in 10.0s (1 jobs, 14 at a time; slowest: CloseRefused 7s; cpu 2.9 s) / OK [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:49:04Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 44 tests in 19.6s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, HeadYields 3s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s; cpu 25.7 s; waited 15 s of 20 s wall for a slot (78%), 148 s summed over jobs) / OK [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:49:28Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 1.6 s) / OK [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:49:31Z)
- `python3 plugin/tests/run.py test_serve -k Head` → ✗ exit 1 · Ran 44 tests in 10.4s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, HeadStuckLane 2s; cpu 29.9 s) / FAILED (1 classes: test_serve.HeadStuckLane) (start tree + this task's tests) [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:50:46Z)
- `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 44 tests in 7.1s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 4s, HeadStuckLane 2s; cpu 26.0 s) / OK [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:50:46Z)
- `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → ✗ exit 1 · Ran 5 tests in 9.3s (1 jobs, 14 at a time; slowest: CloseRefused 2s; cpu 7.7 s) / FAILED (1 classes: test_lanepilot.CloseRefused) (start tree + this task's tests) [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:51:01Z)
- `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → exit 0 · Ran 5 tests in 3.4s (1 jobs, 14 at a time; slowest: CloseRefused 2s; cpu 2.6 s) / OK [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:51:01Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · Ran 1 tests in 7.2s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 6.4 s) / FAILED (1 classes: test_lanes.DeadHold) (start tree + this task's tests) [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:51:13Z)
- `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 1.7 s) / OK [ran] [tree 63d8a75c90ee] [world c30dcdb9a4] (2026-12-01T10:51:13Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 44 tests in 13.1s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 3s, HeadStuckLane 2s; cpu 25.7 s; waited 10 s of 13 s wall for a slot (73%), 99 s summed over jobs; left free slots to others: a priority run 5 s, fair share 3 s of 13 s wall) / OK [ran] [tree 63d8a75c90ee5b0e069cc9c82064afbea21f7671] [world c30dcdb9a4] (2026-12-01T10:51:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → exit 0 · Ran 5 tests in 3.2s (1 jobs, 14 at a time; slowest: CloseRefused 2s; cpu 2.5 s) / OK [ran] [tree 63d8a75c90ee5b0e069cc9c82064afbea21f7671] [world c30dcdb9a4] (2026-12-01T10:51:58Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: DeadHold 1s; cpu 1.9 s) / OK [ran] [tree 63d8a75c90ee5b0e069cc9c82064afbea21f7671] [world c30dcdb9a4] (2026-12-01T10:51:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 63d8a75c90ee] (2026-12-01T10:54:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d2bee047a25d] (2026-12-01T10:56:18Z)
- (audit intent) `fm audit run (findings deferred to T-9399)` → ok [tree d2bee047a25d] (2026-12-01T10:56:18Z)
- (audit edge) `fm audit run (findings deferred to T-9399)` → ok [tree d2bee047a25d] (2026-12-01T10:56:19Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k Head` → exit 0 · Ran 44 tests in 8.3s (41 jobs, 14 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 4s, HeadStuckLane 3s; cpu 28.6 s; waited 6 s of 8 s wall for a slot (70%), 42 s summed over jobs) / OK [ran] [tree aa8752d16f7d] [world c30dcdb9a4] (2026-12-01T11:51:21Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k CloseRefused` → exit 0 · Ran 6 tests in 4.7s (1 jobs, 14 at a time; slowest: CloseRefused 3s; cpu 3.3 s) / OK [ran] [tree aa8752d16f7d] [world c30dcdb9a4] (2026-12-01T11:51:21Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DeadHold` → ✗ exit 1 · Ran 2 tests in 6.3s (1 jobs, 14 at a time; slowest: DeadHold 4s; cpu 3.2 s) / FAILED (1 classes: test_lanes.DeadHold) [ran] [tree aa8752d16f7d] [world c30dcdb9a4] (2026-12-01T11:51:21Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k DeadHold` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 14 at a time; slowest: DeadHold 2s; cpu 2.9 s) / OK [ran] [tree 8b32f444761e] [world c30dcdb9a4] (2026-12-01T13:48:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6df0973a08)` → as recorded before the merge, after lane tip 6df0973a08 [tree 8b32f444761e] (2026-12-01T13:48:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6df0973a08)` → as recorded before the merge, after lane tip 6df0973a08 [tree 8b32f444761e] (2026-12-01T13:48:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6df0973a08)` → as recorded before the merge, after lane tip 6df0973a08 [tree 8b32f444761e] (2026-12-01T13:48:42Z)
## Log
- 2026-12-01T10:06:25Z created
- 2026-12-01T10:06:34Z set priority=urgent
- 2026-12-01T10:06:35Z evidence 2026-12-01 04:00-04:10 CST: fm run 12-13 slots free, none filled; 63 tasks wait behind head T-8408 (14-file batch scope, lanepilot.py) while running lanes T-9049/T-6817/T-6658/T-9177/T-6823 loop in exception or changes_asked; T-9049's accept refused only by unsettled follow-up f-8964bc5c (now T-9371); T-9032 refused by a scope false positive; T-6823 by an open ANDON; the land spends 20+ min per pass re-holding about 65 changes_asked lanes. Related: T-7123 (refused accept reads as review failure, in T-8389), T-6966. Code: serve.py _batch ~875-962 passed head _hold of its scope; _head_hold ~965.
- 2026-12-01T10:06:44Z planning pass: wrote interpretation, approach from one model call
- 2026-12-01T10:06:52Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py
- 2026-12-01T10:21:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9372.builder.md
- 2026-12-01T10:23:36Z focused
- 2026-12-01T10:23:36Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T10:23:55Z focused
- 2026-12-01T10:52:22Z scope: plugin/lib/sampo/train.py (_review_ask, _land_trains): the land's re-ask and dead-hold skip live there, criterion 3 and the gate-key re-ask the builder's self-review found
- 2026-12-01T10:52:23Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_serve.py']
- 2026-12-01T11:50:38Z merged worktree-agent-aed152ebcad327721 in merge train
- 2026-12-01T11:51:22Z land: close refused: T-9372 not finished; failing (recorded):; ac 3: python3 plugin/tests/run.py test_lanes -k DeadHold → ✗ exit 1 · Ran 2 tests in 6.3s (1 jobs, 14 at a time; slowest: DeadHold 4s; cpu 3.2 s) / FAILED (1 classes: test_lanes.DeadHold); test_lanes.DeadHold; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane is kept @ de9728784f7e 6df0973a08 8114a013f48d
- 2026-12-01T13:48:51Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T13:48:55Z done
- 2026-12-01T13:48:55Z land: close commit pending
- 2026-12-01T14:04:09Z committed ae8b81356a (1 file)
- 2026-12-01T14:04:12Z land: close committed
- 2026-12-01T14:04:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aed152ebcad327721
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, blocked, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesso…
- T-8419 [FIX M, active, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full t…
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/t…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_serve.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
