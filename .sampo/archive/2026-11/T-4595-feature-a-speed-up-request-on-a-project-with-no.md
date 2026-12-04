---
id: T-4595
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-13T20:58:07Z
updated: 2026-11-14T06:27:38Z
inferred_deps: [T-4579]
inferred_why: T-4579: named in its request
builder_model: haiku
base: 402005ce194368678ebc7a1c0f2d49d5cf6aa52f
base_tree: 6ea1350f59cb3fac8a1fe91c0df3e3a859d36071
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-14T03:32:33Z
plan0_scope: []
builder_returned: 2026-11-14T04:10:36Z
lane_stop: merged 2026-11-14T06:23:13Z
verified: strong
unproven: [docs]
lane_verified: a873e92b42cc54dfebee0dd86bc9a9eda48e028e
---
# FEATURE: a speed-up request on a project with no documents is not measured before its…
## Raw request
> FEATURE: a speed-up request on a project with no documents is not measured before its plan (T-4579 measures only where the survey already asked the judge, to add no model call to every run); find a way to judge it at no extra call, such as carrying the speed_up field in the plan reply itself
## Interpretation
Reading 1 (chosen): Smith (plugin/lib/sampo/smith.py) measures a speed-up request before planning (run.speed_up, T-4579) only when the survey already asked the judge, which happens only on projects with documents; on a project with no documents a request to make something faster is planned without a before-measure. Wanted: the plan reply itself carries a speed_up field (true/false) the planner fills at no extra model call; when true and no measure exists yet, Smith takes the before-measure then, ahead of the first edit, exactly as T-4579's path does. Reading 2 (ruled out): ask the judge on every run; one more model call per run. Reading 3 (ruled out): recognise speed words in the request; meaning is never read by word lists.
## Assumptions (confidence)
## Acceptance criteria
- [x] on a project with no documents a plan reply with speed_up true makes Smith take the before-measure ahead of the first edit with no added model call, and a reply without the field behaves as before — verify with `python3 plugin/tests/run.py test_smith_speed_up_plan`
## Non-goals
No extra model call on any run; no word list; no change to runs where the survey already judged.
## Approach (options → choice → why)
1) use what exists: the plan reply's JSON schema and _field_gaps ladder (T-4594), run.speed_up and its measuring path (T-4579); add the field to the plan schema text, read it in the plan handler, start the same measure. Measure: a scripted-model test with a no-document fixture: before, no measure event; after, one before the first edit. Likely outcome: no-document speed-ups get measured; fails if: a small model omits the field (then treated as false, as today, and the field ladder asks once only if the ladder already runs). 2) fold it into the task-type field. Likely outcome: one field fewer; fails if: PERF type and 'wants a measure' differ. 3) do less: document the gap. Choice 1 (80%).
## Risks and rollback
Risk: the longer schema text costs tokens on every plan; keep the field to one short line. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read T-4579's speed_up path and the plan schema; failing tests in plugin/tests/test_smith_speed_up_plan.py with scripted replies; the field read from the plan reply; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/ops-3.md (a Measure-first-with-no-documents line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_speed_up_plan` → ✗ exit 1 · Ran 9 tests in 87.0s (2 jobs, 8 at a time; slowest: NoDocuments 41s, JudgedRuns 10s; cpu 27.2 s) / FAILED (1 classes: test_smith_speed_up_plan.NoDocuments) [ran] [tree 0379ca85e7ef] [world c30dcdb9a4] (2026-11-14T03:35:25Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_speed_up_plan` → exit 0 · Ran 9 tests in 29.7s (9 jobs, 8 at a time; slowest: NoDocuments.test_only_the_json_true_counts 16s, JudgedRuns.test_the_judge_said_a_speed_up_is_measured_once_before_the_plan_as_in_t_4579 5s, NoDocuments.test_the_planner_is_handed_the_facts_once_and_the_scenario_is_the_first_criterion 4s; cpu 27.3 s; waited 6 s of 30 s wall for a slot (21%), 31 s summed over jobs) / OK [ran] [tree d5f46afcfe80] [world c30dcdb9a4] (2026-11-14T03:36:26Z)
- (step 1) `python3 plugin/tests/run.py test_smith_speed_up_plan` → exit 0 · Ran 9 tests in 29.7s (9 jobs, 8 at a time; slowest: NoDocuments.test_only_the_json_true_counts 16s, JudgedRuns.test_the_judge_said_a_speed_up_is_measured_once_before_the_plan_as_in_t_4579 5s, NoDocuments.test_the_planner_is_handed_the_facts_once_and_the_scenario_is_the_first_criterion 4s; cpu 27.3 s; waited 6 s of 30 s wall for a slot (21%), 31 s summed over jobs) / OK [ran] [tree d5f46afcfe80] [world c30dcdb9a4] (2026-11-14T03:36:26Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_speed_up_plan` → exit 0 · Ran 12 tests in 30.9s (10 jobs, 8 at a time; slowest: NoDocuments.test_only_the_json_true_counts 20s, NoDocuments.test_the_planner_is_handed_the_facts_once_and_the_scenario_is_the_first_criterion 6s, NoDocuments.test_a_plan_reply_with_speed_up_true_is_measured_before_the_first_edit_with_no_judge_call 6s; cpu 29.0 s; waited 7 s of 31 s wall for a slot (23%), 31 s summed over jobs) / OK [ran] [tree 47e0f3e41199] [world c30dcdb9a4] (2026-11-14T03:37:08Z)
- (step 1) `python3 plugin/tests/run.py test_smith_speed_up_plan` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 8 at a time; slowest: ; cpu 2.5 s); 12 more green in the cache / OK [ran] [tree 0b64498bac29] [world c30dcdb9a4] (2026-11-14T03:37:21Z)
- (step 1) `python3 plugin/tests/run.py test_smith_speed_up_plan test_smith_small` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 8 at a time; slowest: ; cpu 4.2 s); 94 more green in the cache / OK [ran] [tree 3fd7e69a0b06] [world c30dcdb9a4] (2026-11-14T04:10:23Z)
- (audit intent) `read the report against the request: the plan reply carries speed_up; _plan_measure acts only on JSON true with no judge verdict and nothing measured; runs where the survey judged are untouched; one extra planner call only on runs whose plan says speed_up (the re-plan with the measured facts)` → matches; the re-plan call is on the speed-up path only and is what T-4579 does [tree c4b3b89e37a6] (2026-11-14T04:10:48Z)
- (audit edge) `field missing, 'true' as a string, 1, None (all no); measure finds nothing (first plan kept); re-plan invalid or an answer (first plan kept); --verify, --ask, --dry-plan skip` → held in test_smith_speed_up_plan, 12 tests; re-plan branches by mocks only [tree c4b3b89e37a6] (2026-11-14T04:10:48Z)
- (audit adversary) `could a model set the field to make every run measure: only costs MEASURE_TURNS-bounded turns once per run; no word list; no new path writes` → bounded [tree c4b3b89e37a6] (2026-11-14T04:10:49Z)
- (audit intent) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:57Z)
- (audit edge) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:58Z)
- (audit adversary) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:58Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_speed_up_plan` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 12 more green in the cache / OK [ran] [tree 4df1058a1500] [world c30dcdb9a4] (2026-11-14T06:23:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0484a3fa7)` → as recorded before the merge, after lane tip 0484a3fa7 [tree 4df1058a1500] (2026-11-14T06:23:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0484a3fa7)` → as recorded before the merge, after lane tip 0484a3fa7 [tree 4df1058a1500] (2026-11-14T06:23:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0484a3fa7)` → as recorded before the merge, after lane tip 0484a3fa7 [tree 4df1058a1500] (2026-11-14T06:23:21Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0484a3fa7)` → as recorded before the merge, after lane tip 0484a3fa7 [tree 4df1058a1500] (2026-11-14T06:23:21Z)
## Log
- 2026-11-13T20:58:07Z created
- 2026-11-14T03:24:58Z planned: it has criteria and steps
- 2026-11-14T03:31:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4595.builder.md
- 2026-11-14T03:32:33Z focused
- 2026-11-14T03:32:33Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-14T04:10:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T04:40:49Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 433 affected test module(s), failing test_map_room.MapRoom, test_selfcheck.SelfCheck; blamed: the failure output names docs/map/ops-3.md
        self.assertIsNone(selfcheck.map_room(types.SimpleNamespace(root=ROOT), [], time.time()))
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'docs/map/ops-3.md has 1373 bytes left of its 90000 → split it: move a block of entries to a new docs/map shard and their MASTER.md index links with it' is not None
    
    ----------------------------------------------------------------------
    Ran 6 tests in 0.505s
    
    FAILED (failures=1)
    
      failed class: test_selfcheck.SelfCheck
      failed class: test_map_room.MapRoom
    
    Ran 7790 tests in 1263.4s (3792 jobs, 8 at a time; slowest: Worker 149s, Rendered 126s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 95s; cpu 5274.8 s; waited 668 s of 1263 s wall for a slot (53%), 714 s summed over jobs); 1330 more green in the cache; joined 1 (6 tests green in a run beside this one)
    
    FAILED (2 classes: test_selfcheck.SelfCheck, test_map_room.MapRoom)
- 2026-11-14T06:23:13Z merged worktree-agent-ad985800cfa7b36e5 in merge train
- 2026-11-14T06:23:34Z done
- 2026-11-14T06:23:45Z committed 671658e70 (1 file)
- 2026-11-14T06:23:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad985800cfa7b36e5
- 2026-11-14T06:27:38Z verified: the full suite is green on 0ccab6699, which contains a873e92b4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4457 [FIX M, done, 4 steps] FIX: sampo code plans and builds from the survey's paraphrase of a specification, not… — lesson: A summary written by the model under test …
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4594 [FIX M, done, 2 steps] FIX: a Smith run ends at 10 min with 'no valid plan after 2 repairs, nor field by field'… — lesson: A fallback ladder's end should hand its…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: Smith measures a speed-up request on a project with no documents before its first edit, judged by a `speed_up` field the plan reply itself carries, at no extra judge call (T-4595)
TITLE: A speed-up on a project with no documents is measured first via the plan reply's speed_up field (T-4595)
LESSON: When a judgment is only asked where a precondition holds (here, documents), carry it as a field in a call the run already makes instead of adding a call, and keep the precondition's runs untouched; also, growing a shared prompt can trip a size-floor test far away, so run every module that builds a prompt.
NUMBERS: none: no metric; 12 new tests, extra model calls on runs whose plan lacks the field 0 → 0 (counted from the scripted fake model's requests)
DOCS: docs/map/ops-3.md (a Measure-first-with-no-documents line)
WHY-NOT-CAUGHT: T-4579 deliberately skipped the no-documents case to add no judge call to every run, and no test pinned that case as a gap to close, so only the filed follow-up task caught it.
## Measurements
none: no metric; 12 new tests, extra model calls on runs whose plan lacks the field 0 → 0 (counted from the scripted fake model's requests)
## Why not caught
T-4579 deliberately skipped the no-documents case to add no judge call to every run, and no test pinned that case as a gap to close, so only the filed follow-up task caught it.
## Lessons
- When a judgment is only asked where a precondition holds (here, documents), carry it as a field in a call the run already makes instead of adding a call, and keep the precondition's runs untouched; also, growing a shared prompt can trip a size-floor test far away, so run every module that builds a prompt.
## Files touched
- plugin/tests/test_smith_speed_up_plan.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
- docs/map/ops-2.md
