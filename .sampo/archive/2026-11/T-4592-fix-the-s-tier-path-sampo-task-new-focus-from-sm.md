---
id: T-4592
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T20:23:23Z
updated: 2026-11-14T01:56:04Z
builder_model: haiku
base: a5dcfc7d0611b64f795cee8e0c8e25b7ea1164d3
base_tree: 9053497bdd4c45af0ec2d990085616e78aa90989
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T23:31:44Z
plan0_scope: []
builder_returned: 2026-11-14T00:03:03Z
inferred_deps: [T-4586]
inferred_why: T-4586: named in its request
group: Smith task finish refusals
lane_stop: merged 2026-11-14T01:36:28Z
verified: strong
unproven: [meaning]
lane_verified: 586d3f48144c9fa29b54492acba0409628f26486
---
# FIX: the S-tier path (sampo task new --focus from Smith) still dead-ends when focus…
## Raw request
> FIX: the S-tier path (sampo task new --focus from Smith) still dead-ends when focus refuses for a missing Undo line; T-4586 answers it only for the planned-task path
## Interpretation
Reading 1 (chosen): smith._make_task has two paths. The M path makes the task, then focuses it, and answers a focus refusal with _rival, _waive_rival (T-4588) and _own_undo (T-4586: the Undo line the gate asked for, supplied from the run's own snapshot). The S path passes --focus to sampo task new in the same call, so a focus refusal there goes straight to _replan and none of those answers runs; a refused plan is re-planned at full cost or the run ends. Wanted: the S path gets the same answer for a missing Undo line: when task new made the task (the reply or the project holds its id) and the refusal is the focus gate's, _own_undo supplies the Undo and focus is tried once more before any re-plan. Reading 2 (ruled out): drop --focus from the S call and always focus separately; one more sampo call on every S run for a refusal that is rare. Reading 3 (ruled out): leave it; three exam runs ended on this gate on 2026-11-13.
## Assumptions (confidence)
## Acceptance criteria
- [x] an S-tier Smith run whose sampo task new --focus is refused for a missing Undo line supplies the Undo from its own snapshot, focuses the task and starts step 1 with no re-plan, and a refusal for another cause re-plans as before — verify with `python3 plugin/tests/run.py test_smith_focus_refusal`
## Non-goals
No change to what focus refuses; no Undo invented from words (the snapshot is the way back, as T-4586); the M path unchanged.
## Approach (options → choice → why)
1) use what exists: _own_undo and its test module test_smith_focus_refusal; in the S path, on a refusal, find the made task (task new --json's id when it printed one, else the newest task of the project with this title) and call _own_undo then sampo focus, before _replan. Measure: the new test red before. Likely outcome: an S run whose step is one-way starts; fails if: task new --focus refuses before creating the task, in which case nothing was made and _replan is right (the test pins which it is). 2) always focus in a separate call. Likely outcome: one code path; fails if: the cost of one extra call per S run is not worth it (it is ~0.3 s, acceptable as a fallback if 1 cannot find the id). 3) do less: a note only. Likely outcome: the dead end is named; fails if: the run still ends. Choice 1 (80%): the answer exists and only its caller is missing.
## Risks and rollback
Risk: the wrong task found by title; the id from the --json reply is used first and the title match must also be the newest task created by this run's call. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read _make_task, _own_undo and what sampo task new --focus prints on a focus refusal; failing tests added to plugin/tests/test_smith_focus_refusal.py; the S-path answer in smith.py
## Resume here
## Docs impact
none: no behaviour a doc names changed; the docstrings carry it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → ✗ exit 1 · Ran 6 tests in 24.9s (6 jobs, 8 at a time; slowest: FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 6s … ith_a_name_the_copy_would_expand_is_not_copied_half 6s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 6s; cpu 15.2 s; waited 32 s for a slot) / FAILED (2 classes: test_smith_focus_refusal.FocusRefusal.test_an_s_tier_refusal_the_run_cannot_answer_still_goes_to_the_planner, test_smith_focus_refusal.FocusRefusal.test_an_s_tier_task_made_then_refused_at_focus_for_a_missing_undo_is_supplied_and_starts) [ran] [tree e98245c71d70] [world c30dcdb9a4] (2026-11-13T23:32:44Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → ✗ exit 1 · Ran 6 tests in 21.5s (6 jobs, 8 at a time; slowest: FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 5s, FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 5s, FocusRefusal.test_an_s_tier_refusal_the_run_cannot_answer_still_goes_to_the_planner 5s; cpu 15.1 s; waited 31 s for a slot) / FAILED (1 classes: test_smith_focus_refusal.FocusRefusal.test_an_s_tier_task_made_then_refused_at_focus_for_a_missing_undo_is_supplied_and_starts) [ran] [tree c0c0337b6cad] [world c30dcdb9a4] (2026-11-13T23:33:34Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 6 tests in 20.0s (6 jobs, 8 at a time; slowest: FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 6s, FocusRefusal.test_an_s_tier_refusal_the_run_cannot_answer_still_goes_to_the_planner 5s, FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 5s; cpu 17.3 s; waited 31 s for a slot) / OK [ran] [tree 846a44e6a8ef] [world c30dcdb9a4] (2026-11-13T23:33:58Z)
- (step 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 6 tests in 20.0s (6 jobs, 8 at a time; slowest: FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 6s, FocusRefusal.test_an_s_tier_refusal_the_run_cannot_answer_still_goes_to_the_planner 5s, FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 5s; cpu 17.3 s; waited 31 s for a slot) / OK [ran] [tree 846a44e6a8ef] [world c30dcdb9a4] (2026-11-13T23:33:58Z)
- (step 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 6 more green in the cache / OK [ran] [tree 846a44e6a8ef] [world c30dcdb9a4] (2026-11-13T23:34:03Z)
- (audit intent) `read the builder's change to _make_task and _after_json against the S-path dead end` → pass: an S task refused at focus for the Undo line gets _own_undo and one more focus; the re-plan now sees the gate's words, not the JSON [tree 6b9bcd16144a] (2026-11-14T00:08:39Z)
- (audit edge) `walked: exit 124, no id in the reply, a refusal _own_undo cannot answer, JSON format change` → pass: each re-plans as before; the format fallback keeps the whole text [tree 6b9bcd16144a] (2026-11-14T00:08:40Z)
- (audit adversary) `merged trunk 40e93210c, ran test_smith_focus_refusal test_plan_field_fallback test_proof_red_on_unfixed test_smith_small test_core.LazyPatterns` → pass: OK, exit 0 [tree 6b9bcd16144a] (2026-11-14T00:08:40Z)
- (audit adversary) `merged the trunk again (29 close commits, clean); test_smith_focus_refusal test_plan_field_fallback test_proof_red_on_unfixed test_smith_small` → pass: OK, exit 0 [tree 9053497bdd4c] (2026-11-14T01:11:12Z)
- `python3 plugin/tests/run.py test_smith_focus_refusal` → ✗ exit 1 · Ran 6 tests in 6.6s (6 jobs, 8 at a time; slowest: FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 3s, FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 3s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 3s; cpu 12.7 s) / FAILED (2 classes: test_smith_focus_refusal.FocusRefusal.test_an_s_tier_refusal_the_run_cannot_answer_still_goes_to_the_planner, test_smith_focus_refusal.FocusRefusal.test_an_s_tier_task_made_then_refused_at_focus_for_a_missing_undo_is_supplied_and_starts) (start tree + this task's tests) [ran] [tree 333a87809398] [world c30dcdb9a4] (2026-11-14T01:12:35Z)
- `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 6 tests in 6.4s (6 jobs, 8 at a time; slowest: FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 3s, FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 3s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 3s; cpu 15.2 s) / OK [ran] [tree 333a87809398] [world c30dcdb9a4] (2026-11-14T01:12:35Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 6 tests in 24.2s (6 jobs, 8 at a time; slowest: FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 6s, FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 6s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 6s; cpu 17.7 s; waited 34 s for a slot) / OK [ran] [tree 54a07b7d5697] [world c30dcdb9a4] (2026-11-14T01:37:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42d5b6a1b)` → as recorded before the merge, after lane tip 42d5b6a1b [tree 54a07b7d5697] (2026-11-14T01:37:05Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 42d5b6a1b)` → as recorded before the merge, after lane tip 42d5b6a1b [tree 54a07b7d5697] (2026-11-14T01:37:05Z)
## Log
- 2026-11-13T20:23:23Z created
- 2026-11-13T23:31:22Z planned: it has criteria and steps
- 2026-11-13T23:31:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4592.builder.md
- 2026-11-13T23:31:44Z focused
- 2026-11-13T23:31:44Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-14T00:03:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T01:36:28Z merged worktree-agent-a5d6c84e49112f590 in merge train
- 2026-11-14T01:55:51Z done
- 2026-11-14T01:55:59Z committed c6afcab6a (1 file)
- 2026-11-14T01:56:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5d6c84e49112f590
- 2026-11-14T01:56:04Z verified: the full suite is green on 04f8bf347, which contains 586d3f481
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4586 [FIX M, active, 2 steps] FIX: a Smith run dead-ends when fm focus refuses its own plan for a missing Undo line on…
- T-4597 [FIX M, active, 2 steps] FIX: a Smith run with its work done and the keep check green ends blocked when fm task…
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A Smith run on an S-tier plan whose task new --focus is refused for a missing Undo line now supplies the Undo from its own tree copy and focuses again before any re-plan, and the re-plan sees the gate's own words instead of the task's JSON (T-4592).
TITLE: S-tier Smith runs answer a focus refusal for a missing Undo line (T-4592)
LESSON: When one path of a function gets an answer to a refusal, check each sibling path that calls the same gate. A path that truncates the output can hide the very words its error handling looks for.
NUMBERS: none: a dead-end fix with no measured metric; the S-path Undo test went from red to green
DOCS: none: no behaviour a doc names changed; the docstrings carry it
WHY-NOT-CAUGHT: T-4586 tested only the M path in test_smith_focus_refusal; a test per tier of the task-making function for each gate answer would have caught it.
## Measurements
none: a dead-end fix with no measured metric; the S-path Undo test went from red to green
## Why not caught
T-4586 tested only the M path in test_smith_focus_refusal; a test per tier of the task-making function for each gate answer would have caught it.
## Lessons
- When one path of a function gets an answer to a refusal, check each sibling path that calls the same gate. A path that truncates the output can hide the very words its error handling looks for.
## Files touched
- plugin/tests/test_smith_focus_refusal.py
- plugin/lib/sampo/smith.py
