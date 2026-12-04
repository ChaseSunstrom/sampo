---
id: T-4293
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T15:18:49Z
updated: 2026-11-17T08:43:07Z
builder_model: haiku
base: 3f41aee008556b6df99a429d683714196828e8c3
base_tree: c603a9855a1d89a729688516a91c0e101f78bf06
predict_minutes: 69
predict_attempts: 1
plan0_at: 2026-11-16T06:20:22Z
plan0_scope: []
builder_returned: 2026-11-16T07:55:37Z
lane_stop: merged 2026-11-16T09:12:10Z
verified: strong
unproven: [docs, meaning]
lane_verified: 08fbbafdf38baa002b282b8f173cf7783e19f549
---
# FIX: a sampo code plan repair can replace a specific plan with a worse one that passes.…
## Raw request
> FIX: a sampo code plan repair can replace a specific plan with a worse one that passes. goal-c-0b1e05 (off arm, 2026-11-11): the first plan had a concrete title and criteria (a Makefile with C11 warnings as errors, test and docs-check targets); the repair call 170 s later returned a plan whose title and first criterion are the user's request verbatim ('Get these helpers to a finished state I could release; decide what that takes'), and that one was taken. Read _plan_problem and check_plan: find what the first plan was refused for, repair only that field where the refusal names one, and refuse a repaired plan whose criterion text is the request itself (a criterion must name something a command can show). Criteria: a replay of this run's two plans keeps the first plan's criteria with only the refused field changed; a plan whose criterion equals the request is refused with that reason.
## Interpretation
Reading 1 (taken): a plan repair changes only what the refusal named, and a plan whose criterion is the request's own words is refused. Reading 2 (ruled out): forbid repairs: a refused plan then ends the run, which T-4282 just removed. Evidence: exam goal-c-0b1e05 (off arm, 2026-11-11): a concrete first plan (a Makefile with C11 warnings as errors, test and docs-check targets) was replaced 170 s later by one whose title and first criterion are the request verbatim, and that one was taken.
A complete version has: the repair prompt carries the first plan and the refusal, and asks for the refused field only where the refusal names one (plugin/lib/sampo/smith.py: _plan_problem, check_plan, the repair call; T-4282's _piece and _form_rescue are the neighbours and must keep working); the merged plan is the first plan with that field replaced; a repaired or first plan whose criterion text equals the request (after case and whitespace folding, or is contained in it at 80% of its length or more) is refused with 'a criterion must name something a command can show'; a note says which field was repaired; when the refusal names no field the whole plan may be replaced as today, but a replacement that loses criteria the refusal did not name is refused once.
## Assumptions (confidence)
## Acceptance criteria
- [x] a replay of the run's two plans keeps the first plan's title and criteria with only the refused field changed, with a note naming the field — verify with `python3 plugin/tests/run.py test_smith_repair -k keeps_first`
- [x] a plan whose criterion is the request's own words is refused with that reason; a criterion that only quotes a few words of the request is not — verify with `python3 plugin/tests/run.py test_smith_repair -k request_words`
- [x] the plan suites stay green — verify with `python3 plugin/tests/run.py test_smith_small test_smith_repair`
## Non-goals
## Approach (options → choice → why)
1) Field-level repair: parse the refusal into (field, index) where it names one, ask for that field, merge into the first plan, re-check; plus the criterion-is-the-request rule in the plan check; fails if: a refusal's wording does not name a field, so that case keeps the whole-plan repair with the loss check.
2) Keep whole-plan repair and only add the criterion rule; fails if: a concrete plan is still thrown away for a vaguer one that passes.
3) use what exists: T-4282's _piece (one targeted question per missing piece) and _GATE_STEP parsing; likely outcome: choice 1 reuses _piece's shape.
4) do less: only log when a repair shrinks the plan; fails if: the run still executes the worse plan.
Choice: 1 on 3 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_smith_repair.py with a fake model (names contain keeps_first, request_words), on the fixtures of test_smith_small.PlanForm
2. [x] the field-level repair and the criterion rule in plugin/lib/sampo/smith.py
3. [x] one continuation line in the sampo code entry of docs/map/ops-3.md (under 2000 characters); python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-16T07:11:21Z steps 3/3 done
- git: worktree-agent-aa07fe3dd3cb963a4; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/smith.py, plugin/tests/test_smith_repair.py
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_smith_small test_smith_repair` → exit 0 · Ran 16 tests in 8.5s (3 jobs, 8 at a time; slowest: RequestWords 3s, VerifyShape 3s, ClauseMapParse 0s; cpu 9.6 s); 85 more green in the cache / OK [ran] [tree 769ddbc23ece] [world c30dcdb9a4] (2026-11-16T07:00:44Z)
- (step 2) `python3 plugin/tests/run.py test_smith_small test_smith_repair` → exit 0 · Ran 16 tests in 8.5s (3 jobs, 8 at a time; slowest: RequestWords 3s, VerifyShape 3s, ClauseMapParse 0s; cpu 9.6 s); 85 more green in the cache / OK [ran] [tree 769ddbc23ece] [world c30dcdb9a4] (2026-11-16T07:00:44Z)
- (step 1) `python3 plugin/tests/run.py test_smith_repair -k request_words` → exit 0 · Ran 6 tests in 2.6s (1 jobs, 8 at a time; slowest: RequestWords 2s; cpu 2.3 s) / OK [ran] [tree 769ddbc23ece] [world c30dcdb9a4] (2026-11-16T07:03:38Z)
- (step 2) `python3 plugin/tests/run.py test_smith_repair -k keeps_first` → exit 0 · Ran 5 tests in 4.9s (5 jobs, 8 at a time; slowest: RepairKeepsFirst.test_keeps_first_a_whole_replacement_that_loses_a_criterion_nobody_named_is_sent_back_once 3s, RepairKeepsFirst.test_keeps_first_question_asks_for_the_refused_field_only_and_quotes_the_plan_and_the_refusal 3s, RepairKeepsFirst.test_keeps_first_the_run_of_the_exam_never_takes_the_request_as_a_criterion 3s; cpu 11.9 s) / OK [ran] [tree 769ddbc23ece] [world c30dcdb9a4] (2026-11-16T07:03:43Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small test_smith_repair` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 8 at a time; slowest: ; cpu 3.5 s); 101 more green in the cache / OK [ran] [tree 769ddbc23ece] [world c30dcdb9a4] (2026-11-16T07:04:26Z)
- (step 1) `python3 plugin/tests/run.py test_smith_repair -k keeps_first` → exit 0 · Ran 13 tests in 6.1s (13 jobs, 8 at a time; slowest: RepairKeepsFirst.test_keeps_first_extra_keys_in_a_patch_change_nothing_and_the_exam_shape_keeps_the_plan 3s, RepairKeepsFirst.test_keeps_first_the_run_of_the_exam_never_takes_the_request_as_a_criterion 3s, RepairKeepsFirst.test_keeps_first_plan_with_only_the_refused_field_changed_and_a_note_naming_it 3s; cpu 28.5 s) / OK [ran] [tree 14424bb9eac8] [world c30dcdb9a4] (2026-11-16T07:38:44Z)
- (step 2) `python3 plugin/tests/run.py test_smith_repair -k request_words` → exit 0 · Ran 9 tests in 3.6s (1 jobs, 8 at a time; slowest: RequestWords 3s; cpu 3.3 s) / OK [ran] [tree 14424bb9eac8] [world c30dcdb9a4] (2026-11-16T07:38:48Z)
- `python3 plugin/tests/run.py test_smith_repair test_smith_small` → ✗ exit 1 · Ran 44 tests in 26.6s (28 jobs, 8 at a time; slowest: SmallMode.test_a_perf_plan_whose_check_already_passes_goes_back_once 4s, RepairKeepsFirst.test_k … rst.test_keeps_first_the_run_of_the_exam_never_takes_the_request_as_a_criterion, test_smith_repair.RepairKeepsFirst.test_keeps_first_a_model_failure_on_the_field_question_leaves_the_conversation_in_turn, test_smith_repair.RepairKeepsFirst.test_keeps_first_a_whole_replacement_that_answers_is_not_taken_as_the_plan, test_smith_repair.RepairKeepsFirst.test_keeps_first_a_patch_whose_verify_can_not_fail_is_refused_and_the_whole_plan_asked, +10 more) (start tree + this task's tests) [ran] [tree e2e2abfe647e] [world c30dcdb9a4] (2026-11-16T09:15:08Z)
- `python3 plugin/tests/run.py test_smith_repair test_smith_small` → exit 0 · Ran 29 tests in 20.3s (28 jobs, 8 at a time; slowest: PlanForm.test_clause_map_a_planner_non_goals_number_never_reaches_the_brief 4s, PlanForm.test_clause_map_a_second_none_is_an_unreadable_reply 4s, PlanForm.test_clause_map_a_planner_non_goals_string_never_reaches_the_brief 4s; cpu 78.4 s; waited 9 s of 20 s wall for a slot (44%), 17 s summed over jobs); 84 more green in the cache / OK [ran] [tree e2e2abfe647e] [world c30dcdb9a4] (2026-11-16T09:15:08Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_repair -k keeps_first` → exit 0 · Ran 14 tests in 8.0s (14 jobs, 8 at a time; slowest: RepairKeepsFirst.test_keeps_first_a_whole_replacement_that_loses_a_criterion_nobody_named_is_sent_back_once 3s, RepairKeepsFirst.test_keeps_first_a_model_failure_on_the_field_question_leaves_the_conversation_in_turn 3s, RepairKeepsFirst.test_keeps_first_question_asks_for_the_refused_field_only_and_quotes_the_plan_and_the_refusal 3s; cpu 29.7 s) / OK [ran] [tree e2e2abfe647e] [world c30dcdb9a4] (2026-11-16T09:15:36Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_repair -k request_words` → exit 0 · Ran 9 tests in 4.1s (1 jobs, 8 at a time; slowest: RequestWords 3s; cpu 3.8 s) / OK [ran] [tree e2e2abfe647e] [world c30dcdb9a4] (2026-11-16T09:15:36Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_small test_smith_repair` → exit 0 · Ran 4 tests in 6.6s (2 jobs, 8 at a time; slowest: PlanFormRecord 1s, AsksChange 0s; cpu 6.2 s); 109 more green in the cache / OK [ran] [tree e2e2abfe647e] [world c30dcdb9a4] (2026-11-16T09:15:36Z)
- (audit intent) `self: one reviewer over two rounds, saved as T-4293-review (set-aside criteria were lost silently after a one-field repair; a still-lossy second replacement was taken unmarked; a short honest request was refused as its own echo), fixed and approved; train 1116b's gate passed with it merged` → a plan repair changes only the field the refusal named and keeps every criterion nobody named, saying so when it cannot; a criterion that is the request's own words with only a bare program as its check is refused [tree e2e2abfe647e] (2026-11-16T09:15:36Z)
- (audit adversary) `self: one reviewer over two rounds, saved as T-4293-review (set-aside criteria were lost silently after a one-field repair; a still-lossy second replacement was taken unmarked; a short honest request was refused as its own echo), fixed and approved; train 1116b's gate passed with it merged` → the merged plan passes the same checks as a first plan; a patch that carries other fields is ignored; a patch whose check is 'true' is refused [tree e2e2abfe647e] (2026-11-16T09:15:36Z)
- (audit edge) `self: one reviewer over two rounds, saved as T-4293-review (set-aside criteria were lost silently after a one-field repair; a still-lossy second replacement was taken unmarked; a short honest request was refused as its own echo), fixed and approved; train 1116b's gate passed with it merged` → the echo rule is a narrow backstop, not proof that a criterion adds something; the exam's second plan is replayed with a fake model and its real check is assumed [tree e2e2abfe647e] (2026-11-16T09:15:36Z)
## Log
- 2026-11-11T15:18:49Z created
- 2026-11-11T17:30:38Z planned: it has criteria and steps
- 2026-11-15T22:27:22Z 2026-11-15: not launched: both builder lanes are busy (T-4758 CI red, T-4292); it also edits smith.py, which T-4283 and T-4292 hold: launch after they land
- 2026-11-16T06:20:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4293.builder.md
- 2026-11-16T06:20:22Z focused
- 2026-11-16T06:20:22Z predicted from its closes: 69 min, 1 attempt(s)
- 2026-11-16T07:04:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T07:39:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T09:12:10Z merged worktree-agent-aa07fe3dd3cb963a4 in merge train
- 2026-11-16T09:15:47Z done
- 2026-11-16T09:17:45Z verified: the full suite is green on d2b94aeb0, which contains 08fbbafdf
- 2026-11-17T08:43:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa07fe3dd3cb963a4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
## Close fields
CHANGELOG: A plan repair now changes only the field the refusal names and a criterion that is the request's own words is refused, so a concrete first plan is no longer replaced by the request verbatim (T-4293).
TITLE: Repair only the refused plan field; refuse a criterion that echoes the request (T-4293)
LESSON: A repair must be scoped to what the refusal named, and a new extra model call must be sized and sequenced like the call it replaces, or scripted flows and prompt-size guards break.
NUMBERS: none: behaviour fix; 458 neighbour tests green after 11 regressions fixed on the way.
DOCS: docs/map/files-lib-5.md (one smith plan repair bullet)
WHY-NOT-CAUGHT: none: no test replayed a refused concrete first plan followed by an echo replacement.
## Measurements
none: behaviour fix; whether it raises exam scores is not measured yet
## Why not caught
no test scripted a repair reply that lost criteria or restated the request; the exam replay was the first run where it happened
## Lessons
- a repair that regenerates a whole artifact can lose what was right: repair the named field alone and make every path that still loses something say so
## Files touched
- plugin/tests/test_smith_repair.py
- plugin/lib/sampo/smith.py
- .fm-scratch/edits1.json
- .fm-scratch/edits2.json
- .fm-scratch/edits3.json
- docs/map/files-lib-5.md
