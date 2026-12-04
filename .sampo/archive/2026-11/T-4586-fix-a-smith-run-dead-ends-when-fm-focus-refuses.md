---
id: T-4586
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T19:16:31Z
updated: 2026-11-14T02:47:38Z
builder_model: haiku
base: 177e752727f029d911474d47952ca0aef6326461
base_tree: b738d0eb0f994d8990ecab314ee31514cc9a1de4
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-13T19:17:43Z
plan0_scope: []
builder_returned: 2026-11-13T19:29:18Z
lane_stop: merged 2026-11-13T20:49:59Z
group: Smith task finish refusals
lane_verified: 1074e4f8da35a1f234f5a4ef66379cd31fc889f4
verified: strong
unproven: [docs]
---
# FIX: a Smith run dead-ends when fm focus refuses its own plan for a missing Undo line on…
## Raw request
> FIX: a Smith run dead-ends when fm focus refuses its own plan for a missing Undo line on a one-way step (cascade12l sec-team-files, 0 of 12, 19 min, error event 'fm focus refused the plan … missing an Undo: line on step 1'): the plan check must catch what focus will refuse before the plan is accepted, and a focus refusal goes back to the planner as feedback (or Smith supplies the Undo from the snapshot it already keeps), never an end of the run
## Interpretation
Reading 1 (chosen): Smith writes its plan into a task and calls focus; focus has its own readiness rules (here: a step judged one-way on untracked data needs an 'Undo:' line naming a snapshot that exists) that Smith's plan check does not know, so a plan that passed Smith's check was refused at focus and the run ended with an error event after 19 minutes and no edit. Two parts: (a) Smith already keeps a copy of the tree before it works (the 'keep' baseline the stats event names); when focus refuses for a missing Undo, Smith supplies the Undo line from that copy itself and focuses again; (b) any other focus refusal goes back to the planner once as feedback with the refusal text, as a failed plan check does, and only a second refusal ends the run, with the reason shown. Reading 2 (ruled out): skip the readiness rule for Smith runs; the rule guards real data. Reading 3 (ruled out): teach the plan prompt every focus rule in words; the rules change and the prompt would drift.
## Assumptions (confidence)
## Acceptance criteria
- [x] a Smith run whose plan focus refuses for a missing Undo line on a one-way step supplies the Undo from its own tree copy and starts; any other focus refusal is handed to the planner once as feedback and the run ends only on a second refusal, with the reason in the reply — verify with `python3 plugin/tests/run.py test_smith_focus_refusal`
## Non-goals
No weakening of focus's readiness rules; no word list deciding which steps are one-way (that verdict stays where it is made); no exam pack text in tests.
## Approach (options → choice → why)
1) use what exists: the plan check's feedback loop (fit_plan and the replan on a refused plan), the tree copy Smith takes before work, and focus's refusal text; catch the refusal where Smith calls focus, fill the Undo from the existing copy when that is what is missing, otherwise replan once with the refusal as the feedback. Likely outcome: the run goes on to edit; fails if: the copy does not exist at that point, in which case Smith takes one then. 2) run focus's readiness check as a dry run inside the plan check. Likely outcome: same catch earlier; fails if: no dry-run entry exists and adding one touches the task code widely. 3) do less: only the replan on refusal. Likely outcome: the planner may write an Undo naming a snapshot that does not exist and be refused again. Choice 1 (80%): the snapshot exists and the harness, not the model, knows its path.
## Risks and rollback
Risk: an Undo line pointing at a copy that is later removed; the line is written only when the copy exists and the copy lives as long as the run. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read where Smith calls focus and what copy of the tree it keeps; failing tests in plugin/tests/test_smith_focus_refusal.py with a scripted model (missing Undo is supplied and the run starts; another refusal replans once; a second refusal ends with the reason)
2. [x] the catch, the supplied Undo and the one replan; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T19:27:53Z steps 2/2 done
- git: worktree-agent-a534a2a063040b5bf; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_smith_focus_refusal.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py, plugin/tests/test_code_gate.py, docs/map/ops-3.md
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 4 tests in 16.2s (4 jobs, 8 at a time; slowest: FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 9s, FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 8s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 8s; cpu 13.0 s; waited 8 s for a slot) / OK [ran] [tree 7551dadbe96c] [world c30dcdb9a4] (2026-11-13T19:21:28Z)
- (step 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 4 tests in 16.2s (4 jobs, 8 at a time; slowest: FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 9s, FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 8s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 8s; cpu 13.0 s; waited 8 s for a slot) / OK [ran] [tree 7551dadbe96c] [world c30dcdb9a4] (2026-11-13T19:21:28Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 4 tests in 23.4s (4 jobs, 8 at a time; slowest: FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 9s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 8s, FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 7s; cpu 14.0 s; waited 14 s for a slot) / OK [ran] [tree 4b8f7942eb30] [world c30dcdb9a4] (2026-11-13T19:27:46Z)
- (step 2) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 4 tests in 23.4s (4 jobs, 8 at a time; slowest: FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 9s, FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts 8s, FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 7s; cpu 14.0 s; waited 14 s for a slot) / OK [ran] [tree 4b8f7942eb30] [world c30dcdb9a4] (2026-11-13T19:27:46Z)
- (audit intent) `read the diff: _own_undo takes one bounded hash-verified copy through doors._snapshot when focus refuses for the gate's own Undo line, writes the restore command on each named step, focuses again; else the replan path as before` → does what the criterion says; the non-Undo refusal path is the old replan, tested only via no-copy-fits [tree b738d0eb0f99] (2026-11-13T20:23:20Z)
- (audit edge) `names with dollar, tilde or newline, a tree over the door cap, a failed step edit, a timeout exit 124: each falls back to the planner` → no finding [tree b738d0eb0f99] (2026-11-13T20:23:20Z)
- (audit adversary) `the gate's rule is untouched and reads a source that exists; step numbers bounded to the plan; the pattern is the gate's own line, not model text; .git left out of the copy` → no finding; follow-up: the S-tier task new --focus path has no such answer [tree b738d0eb0f99] (2026-11-13T20:23:21Z)
- `python3 plugin/tests/run.py test_smith_focus_refusal` → ✗ exit 1 · Ran 4 tests in 7.0s (4 jobs, 8 at a time; slowest: FocusRefusal.test_no_copy_to_keep_sends_the_refusal_to_the_planner_once_and_the_new_plan_starts 2s, FocusRefusal.test_a_tree_with_a_name_the_copy_would_expand_is_not_copied_half 2s, FocusRefusal.test_a_second_refusal_ends_the_run_with_the_reason_in_the_reply 1s; cpu 9.4 s) / FAILED (1 classes: test_smith_focus_refusal.FocusRefusal.test_a_missing_undo_is_supplied_from_the_runs_own_tree_copy_and_the_task_starts) (start tree + this task's tests) [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:11:56Z)
- `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 8 at a time; slowest: ; cpu 1.0 s); 4 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:11:56Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_focus_refusal` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 6 more green in the cache / OK [ran] [tree 224e6be53fd4] [world c30dcdb9a4] (2026-11-14T02:46:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ce964d67)` → as recorded before the merge, after lane tip 3ce964d67 [tree 224e6be53fd4] (2026-11-14T02:46:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ce964d67)` → as recorded before the merge, after lane tip 3ce964d67 [tree 224e6be53fd4] (2026-11-14T02:46:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3ce964d67)` → as recorded before the merge, after lane tip 3ce964d67 [tree 224e6be53fd4] (2026-11-14T02:46:54Z)
## Log
- 2026-11-13T19:16:31Z created
- 2026-11-13T19:17:08Z planned: it has criteria and steps
- 2026-11-13T19:17:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4586.builder.md
- 2026-11-13T19:17:43Z focused
- 2026-11-13T19:17:43Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-13T19:29:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-13T20:49:59Z merged worktree-agent-a534a2a063040b5bf in merge train
- 2026-11-14T00:24:37Z verified: the full suite is green on 02b15b3ca, which contains 1074e4f8d
- 2026-11-14T01:08:51Z land: close refused: T-4586 not finished, nothing ran:; no red→green proof: sampo task prove T-4586 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4586 --run "<test cmd>", both times), or say why there is none (sampo task set T-4586 --section "Regression test" --text "none: <why>"); its lane is kept @ 750af28f5f9c 3ce964d67 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4586 not finished, nothing ran:; no red→green proof: sampo task prove T-4586 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4586 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T02:47:24Z done
- 2026-11-14T02:47:34Z committed 0751256fe (1 file)
- 2026-11-14T02:47:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a534a2a063040b5bf
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4507 [FIX M, active, 2 steps] sampo code answers the plan gate's Undo: line itself: cascade5f, the scheduler problem ended before step 1 with 'fm focus refused the pla…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: A Smith run whose plan focus refuses for a missing Undo line on a one-way step supplies the Undo from its own tree copy and starts, instead of ending with no edit (T-4586).
TITLE: A Smith run answers a focus refusal for a missing Undo line from its own tree copy instead of ending (T-4586)
LESSON: When a gate asks for a way back and the run can make one itself, make it instead of asking the planner to reword the plan; keep the planner for what only it can fix.
NUMBERS: none: a behaviour fix
DOCS: docs/map/ops-3.md
WHY-NOT-CAUGHT: T-4507 tested only the case where the planner narrows the step. No test ran a plan whose step names the repo itself with a copy that would fit.
## Measurements
none: a behaviour fix
## Why not caught
T-4507 tested only the case where the planner narrows the step. No test ran a plan whose step names the repo itself with a copy that would fit.
## Lessons
- When a gate asks for a way back and the run can make one itself, make it instead of asking the planner to reword the plan; keep the planner for what only it can fix.
## Files touched
- plugin/tests/test_smith_focus_refusal.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_smith_small.py
- plugin/tests/test_code_gate.py
- docs/map/ops-3.md
