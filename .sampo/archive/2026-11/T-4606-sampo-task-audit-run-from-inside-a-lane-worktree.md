---
id: T-4606
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T04:20:51Z
updated: 2026-11-14T08:23:44Z
builder_model: haiku
base: ee1939a4cb36310267fe505db39fa5913e7d7bb0
base_tree: f4a73a22a829df50c5f49a3595c9a48ff13afdae
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-14T04:42:33Z
plan0_scope: []
builder_returned: 2026-11-14T05:31:17Z
lane_stop: merged 2026-11-14T07:43:52Z
verified: strong
unproven: [docs]
lane_verified: a6bfe08a6c4bfa99baf41d4b3f5e79b925e5fe08
---
# Sampo task audit run from inside a lane worktree printed only 'Next: sampo next' and…
## Raw request
> FIX: sampo task audit run from inside a lane worktree printed only 'Next: sampo next' and recorded nothing, with exit 0 (2026-11-13, T-4600 and T-4603: three audits each lost, found only because the task showed none); it should record against the main project as sampo task prove does from a lane, or refuse loudly
## Interpretation
Reading 1 (chosen): sampo task audit ID LENS HOW RESULT run with a lane worktree as the working directory printed only 'Next: sampo next', exit 0, and stored no audit (2026-11-13: three audits each for T-4600 and T-4603 lost; the same commands from the main checkout printed 'audit (intent) recorded'). sampo task prove and sampo task evidence do work from a lane. Wanted: first reproduce and find why (which project or task file the verb resolves from a lane, and where the write goes or is dropped); then the audit is recorded against the main project's task exactly as from the main checkout, stamped with the lane's tip, and prints the same 'recorded' line; if it truly cannot record, it exits non-zero and says why. And a sweep of the other task verbs for the same silent no-op from a lane (task log, task set, task ac, task step): each either works or refuses loudly; a test per verb. Reading 2 (ruled out): refuse audits from lanes; a reviewer reads the lane and records there. Reading 3 (ruled out): fix only audit; the cause is likely shared.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task audit run inside a lane worktree records the audit on the main project's task and prints the recorded line, and no task verb run inside a lane exits 0 having written nothing — verify with `python3 plugin/tests/run.py test_task_verbs_in_lane`
## Non-goals
No change to what an audit must contain; no change to prove or evidence.
## Approach (options → choice → why)
1) use what exists: cmd_task's audit branch, how prove/evidence resolve the main project from a lane (core.find_project, the lane-to-project mapping), the test helpers that make a lane worktree fixture. Measure: a test per verb run with cwd inside a fixture lane: before, audit stores nothing with exit 0; after, stored and printed. Likely outcome: audits recorded from lanes at the lane's tip, which is also where they are freshest; fails if: the lane has its own copy of the task files and the write lands there (then write through to the main project and say so). 2) make every task verb refuse inside a lane except prove/evidence. Likely outcome: no silent loss; fails if: builders rely on task log from lanes (they do). 3) do less: exit non-zero when nothing was written. Likely outcome: loud; fails if: still unusable. Choice 1 (85%).
## Risks and rollback
Risk: an audit recorded from a stale lane is stamped at a tip that is not what lands; the stamp is the lane's HEAD and the close already rejects audits older than the lane tip. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] reproduce in a fixture lane and find the cause; failing tests in plugin/tests/test_task_verbs_in_lane.py for audit, log, set, ac, step; the fix at the shared cause; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/files-lib-4.md: a note on task verbs run from a lane and the builder-task refusal
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_task_verbs_in_lane` → exit 0 · Ran 6 tests in 13.0s (1 jobs, 8 at a time; slowest: VerbsInLane 3s; cpu 7.3 s) / OK [ran] [tree 094301aebc0a] [world c30dcdb9a4] (2026-11-14T04:43:23Z)
- (step 1) `python3 plugin/tests/run.py test_task_verbs_in_lane` → exit 0 · Ran 6 tests in 13.0s (1 jobs, 8 at a time; slowest: VerbsInLane 3s; cpu 7.3 s) / OK [ran] [tree 094301aebc0a] [world c30dcdb9a4] (2026-11-14T04:43:23Z)
- (ac 1) `python3 plugin/tests/run.py test_task_verbs_in_lane` → exit 0 · Ran 15 tests in 12.8s (2 jobs, 8 at a time; slowest: VerbsInLane 6s, BuilderTaskInLane 6s; cpu 7.3 s) / OK [ran] [tree 48faadb75c4e] [world c30dcdb9a4] (2026-11-14T04:45:06Z)
- (step 1) `python3 plugin/tests/run.py test_task_verbs_in_lane` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 15 more green in the cache / OK [ran] [tree b35c89b9b665] [world c30dcdb9a4] (2026-11-14T04:45:21Z)
- `python3 plugin/tests/run.py test_task_verbs_in_lane` → ✗ exit 1 · Ran 15 tests in 18.4s (15 jobs, 8 at a time; slowest: VerbsInLane.test_done_finish_and_drop_from_the_lane 1s, VerbsInLane.test_audit_from_the_lane 1s, VerbsInLane.test_the_same_verbs_from_the_main_checkout_write 1s; cpu 11.4 s) / FAILED (3 classes: test_task_verbs_in_lane.BuilderTaskInLane.test_audit_from_the_lane, test_task_verbs_in_lane.BuilderTaskInLane.test_audit_refusal_names_the_main_checkout, test_task_verbs_in_lane.BuilderTaskInLane.test_done_finish_and_drop_from_the_lane) (start tree + this task's tests) [ran] [tree 8aa372cc59e0] [world c30dcdb9a4] (2026-11-14T05:32:47Z)
- `python3 plugin/tests/run.py test_task_verbs_in_lane` → exit 0 · Ran 15 tests in 12.8s (2 jobs, 8 at a time; slowest: BuilderTaskInLane 4s, VerbsInLane 3s; cpu 6.8 s) / OK [ran] [tree 8aa372cc59e0] [world c30dcdb9a4] (2026-11-14T05:32:47Z)
- (audit intent) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:56Z)
- (audit edge) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:57Z)
- (audit adversary) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:57Z)
- (audit intent) `re-read at the lane tip after merging the trunk (T-4595's plan_says kept beside the T-4583 step check in smith.py; T-4606 carries T-4583's commits because its worktree was cut from that lane)` → held: test_perf_scenario_step, test_smith_speed_up_plan, test_perf_measure_first, test_task_verbs_in_lane green on the merged tip [tree 9900f2731067] (2026-11-14T06:27:05Z)
- (audit edge) `re-read at the lane tip after merging the trunk (T-4595's plan_says kept beside the T-4583 step check in smith.py; T-4606 carries T-4583's commits because its worktree was cut from that lane)` → held: test_perf_scenario_step, test_smith_speed_up_plan, test_perf_measure_first, test_task_verbs_in_lane green on the merged tip [tree 9900f2731067] (2026-11-14T06:27:05Z)
- (audit adversary) `re-read at the lane tip after merging the trunk (T-4595's plan_says kept beside the T-4583 step check in smith.py; T-4606 carries T-4583's commits because its worktree was cut from that lane)` → held: test_perf_scenario_step, test_smith_speed_up_plan, test_perf_measure_first, test_task_verbs_in_lane green on the merged tip [tree 9900f2731067] (2026-11-14T06:27:06Z)
- (audit intent) `re-read at the lane tip after merging the trunk again (T-4606: the builder-task test class states why it reruns the verb checks; T-4577: judge in hooks.py, core model-free)` → held: its own module, test_suite_hygiene, test_models and test_map_room green on the merged tip [tree f4a73a22a829] (2026-11-14T07:14:39Z)
- (audit edge) `re-read at the lane tip after merging the trunk again (T-4606: the builder-task test class states why it reruns the verb checks; T-4577: judge in hooks.py, core model-free)` → held: its own module, test_suite_hygiene, test_models and test_map_room green on the merged tip [tree f4a73a22a829] (2026-11-14T07:14:40Z)
- (audit adversary) `re-read at the lane tip after merging the trunk again (T-4606: the builder-task test class states why it reruns the verb checks; T-4577: judge in hooks.py, core model-free)` → held: its own module, test_suite_hygiene, test_models and test_map_room green on the merged tip [tree f4a73a22a829] (2026-11-14T07:14:40Z)
- (ac 1) `python3 plugin/tests/run.py test_task_verbs_in_lane` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 15 more green in the cache / OK [ran] [tree 0220a2a87f03] [world c30dcdb9a4] (2026-11-14T07:44:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6f8d6df2d)` → as recorded before the merge, after lane tip 6f8d6df2d [tree 0220a2a87f03] (2026-11-14T07:44:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6f8d6df2d)` → as recorded before the merge, after lane tip 6f8d6df2d [tree 0220a2a87f03] (2026-11-14T07:44:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6f8d6df2d)` → as recorded before the merge, after lane tip 6f8d6df2d [tree 0220a2a87f03] (2026-11-14T07:44:12Z)
## Log
- 2026-11-14T04:20:51Z created
- 2026-11-14T04:42:11Z planned: it has criteria and steps
- 2026-11-14T04:42:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4606.builder.md
- 2026-11-14T04:42:33Z focused
- 2026-11-14T04:42:33Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-14T05:31:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T05:31:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T06:51:49Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 529 affected test module(s), failing test_suite_hygiene.SuiteHygiene; blamed: bisection, 2 probe(s) of only test_suite_hygiene.SuiteHygiene
    'test_task_verbs_in_lane.py:92 BuilderTaskInLane(VerbsInLane)'
    
    - ['test_task_verbs_in_lane.py:92 BuilderTaskInLane(VerbsInLane)']
    + []
    
    ----------------------------------------------------------------------
    Ran 1 test in 5.408s
    
    FAILED (failures=1)
    
      failed class: test_suite_hygiene.SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns
    
    Ran 9878 tests in 1144.7s (4487 jobs, 8 at a time; slowest: Compare 116s, Rendered 116s, KeptArmPairs 87s; cpu 5395.8 s; waited 7 s of 1145 s wall for a slot (1%), 8 s summed over jobs)
    
    FAILED (1 classes: test_suite_hygiene.SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns)
- 2026-11-14T07:43:52Z merged worktree-agent-aecf883d185014d15 in merge train
- 2026-11-14T07:44:37Z done
- 2026-11-14T07:44:48Z committed d2ef8131f (1 file)
- 2026-11-14T07:44:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aecf883d185014d15
- 2026-11-14T08:23:44Z verified: the full suite is green on a7d107dc2, which contains a6bfe08a6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4391 [FIX S, done, 3 steps] FIX: sampo lane accept --audit takes LENS HOW RESULT, but given two values and a second… — lesson: a fixed-count argparse option can swallo…
- decision 2026-11-02: Recommendation: Mission 6 builds three gaps where Foreman drops part of a request's space silently (a grid lens, a count on every cut list, a canary…
## Close fields
CHANGELOG: A task verb refused inside a lane now says nothing was written and ends in the command to run from the main checkout, not the generic Next line (T-4606).
TITLE: A refused task verb in a lane ends in the command that works (T-4606)
LESSON: A refusal's last line is the one a pipe or a skimmer keeps, so it must name the command that works, not a generic next step.
NUMBERS: none: a message and exit-path fix, no metric moves
DOCS: docs/map/files-lib-4.md: a note on task verbs run from a lane and the builder-task refusal
WHY-NOT-CAUGHT: no test ran a task verb with a lane as cwd and read the refusal's last line; the refusal existed (T-0234) but only its first line was ever asserted.
## Measurements
none: a message and exit-path fix, no metric moves
## Why not caught
no test ran a task verb with a lane as cwd and read the refusal's last line; the refusal existed (T-0234) but only its first line was ever asserted.
## Lessons
- A refusal's last line is the one a pipe or a skimmer keeps, so it must name the command that works, not a generic next step.
## Files touched
- plugin/tests/test_task_verbs_in_lane.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- docs/map/files-lib-4.md
- ANDON.md
- CHANGELOG.md
- docs/map/ops-2.md
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/train.py
- plugin/tests/test_land_empty_lane.py
- plugin/tests/test_smith_speed_up_plan.py
