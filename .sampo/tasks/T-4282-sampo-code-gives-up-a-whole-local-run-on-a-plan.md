---
id: T-4282
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T14:09:46Z
updated: 2026-11-22T05:04:30Z
base: 99a3e159ac5094b7e15531da89eda425d7eca6ab
base_tree: 0ade8caccc24e32d42bcc951ad8eea5aaca00dfe
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-11T15:41:10Z
plan0_scope: []
accepted_at: 1794416022.3
lane_stop: merged 2026-11-11T17:02:02Z
lane_verified: f9b4ea3e82026990b3bdfecc8b88113f1f7f366b
verified: strong
---
# Sampo code gives up a whole local run on a plan FORM rule: exam s8-041 goal-rust-ea4f63…
## Raw request
> sampo code gives up a whole local run on a plan FORM rule: exam s8-041 goal-rust-ea4f63 (27B, native thinking) spent 50,288 tokens and stopped with 'no valid plan after 2 repairs, nor field by field: Interpretation names 1 distinct reading'. When the only fault left after the repairs is a form rule (one reading, no ruled_out line), ask the model one targeted line for the ruled-out reading, and if that fails too go on with the plan and record the gap: the work is worth more than the field
## Interpretation
Reading 1 (taken): a plan that is a valid S plan in every field (type, title, criteria with a verify, steps) and fails only the M form rules (_m_gaps: readings, ruled_out, options, choice, or the plan gate's content check such as 'Interpretation names 1 distinct reading') must not end the run. After the JSON repairs and the field ladder, ask one targeted line for exactly the missing piece (for one distinct reading: the other reading and why it does not hold, stored as ruled_out with the first reading kept); if the form still fails, go on with the plan filed as tier S and record the gap as an event and a friction line.
Reading 2: relax the M form rules themselves for local models. Ruled out: the rules are the plan gate's and hold for every model; the fault is that failing them costs the whole run (50,288 tokens spent, nothing built), not that they exist.
## Assumptions (confidence)
## Acceptance criteria
- [x] a plan valid as S whose M form fails after the repairs gets one targeted ask naming the gap; a good reply is merged and the plan stays M; a second failure files it as tier S, emits the downgrade event with the gap and the run goes on; a plan failing an S rule still raises — verify with `python3 plugin/tests/run.py test_smith_small -k m_form`
- [x] a plan focus refuses twice for one named missing piece (an Undo line; a criterion for a request clause) gets one targeted ask built from the gate's sentence and starts when the reply fills it — verify with `python3 plugin/tests/run.py test_smith_small -k focus_refusal`
## Non-goals
No change to core's plan gate or to _m_gaps' rules. A plan that fails an S rule (no criteria, no verify, no steps) still ends as today.
## Approach (options → choice → why)
1) In smith.py where slot() ends the plan with CodeError('the model gave no valid plan ...'): before raising, when check_plan of the same reply with tier S passes (only _m_gaps fails), make one targeted ask built from the gap text, re-check, and on a second failure return the plan with tier S plus an event 'plan filed as S: its M form was not met: <gap>' and run_friction; fails if: an M task's plan gate is silently skipped for a model that could meet it (the targeted ask comes first, and the event makes every downgrade countable).
2) use what exists: the field ladder in slot() already asks field by field, add ruled_out and readings to the plan's ladder fields with the gap as the question; fails if: the content check ('1 distinct reading') is not a missing field, so the ladder never asks for it.
3) do less: catch the CodeError in _plan and set tier S with no targeted ask; fails if: models that would give a second reading on one plain question lose the M form for nothing.
Choice 1 (80%): one cheap question first, then the work goes on; never a dead run for a form field.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/smith.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py, plugin/tests/test_models.py, plugin/lib/sampo/py.py; past FIXes T-3974.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_smith_small.py with a fake model (names contain m_form): one distinct reading then a good ruled_out; a second failure downgrades with the event; an S-rule failure still raises
2. [x] the targeted ask and the downgrade in smith.py's plan slot path; the event and friction line
3. [x] one sentence in the docs/map entry for sampo code, on its own continuation line under 2000 characters; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
## Docs impact
docs/map/ops-3.md (the sampo code entry, the Plan form line)
## Verification evidence
- `python3 plugin/tests/run.py test_smith_small -k m_form -k focus_refusal` → ✗ exit 1 · Ran 8 tests in 7.8s (1 jobs, 16 at a time; slowest: PlanForm 4s; cpu 6.1 s) / FAILED (1 classes: test_smith_small.PlanForm) (start tree + this task's tests) [ran] [tree ba0550e3ebce] [world c30dcdb9a4] (2026-11-11T16:03:20Z)
- `python3 plugin/tests/run.py test_smith_small -k m_form -k focus_refusal` → exit 0 · Ran 8 tests in 8.8s (8 jobs, 16 at a time; slowest: PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 4s, PlanForm.test_focus_refusal_for_a_one_way_step_ask [ran] [tree ba0550e3ebce] [world c30dcdb9a4] (2026-11-11T16:03:20Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k m_form` → exit 0 · Ran 9 tests in 2.2s (8 jobs, 16 at a time; slowest: PlanForm.test_m_form_downgrade_of_a_plan_the_replan_replaced_is_not_reported 2s, PlanForm.test_m_form_one_reading_gets_one_targeted_question_and_the [ran] [tree bb093906f0c1] [world c30dcdb9a4] (2026-11-11T16:48:50Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_small -k focus_refusal` → exit 0 · Ran 4 tests in 3.0s (4 jobs, 16 at a time; slowest: PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 2s, PlanForm.test_focus_refusal_for_a_one_way_step_ask [ran] [tree bb093906f0c1] [world c30dcdb9a4] (2026-11-11T16:48:53Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k m_form` → exit 0 · Ran 9 tests in 2.1s (8 jobs, 16 at a time; slowest: PlanForm.test_m_form_one_reading_gets_one_targeted_question_and_the_plan_stays_m 2s, PlanForm.test_m_form_downgrade_of_a_plan_the_replan_replaced_is [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T16:52:34Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_small -k focus_refusal` → exit 0 · Ran 4 tests in 2.7s (4 jobs, 16 at a time; slowest: PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 2s, PlanForm.test_focus_refusal_for_a_one_way_step_ask [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T16:52:37Z)
- (audit intent) `one independent reviewer pass over the whole four-lane stack (12 findings), each finding checked in the code, the fixes made test-first in the owning lane, and the stack's 14 test modules run at the top lane's tip (613 tests green, 91 more from the cache); criteria run at this lane's tip (m_form, focus_refusal)` → met: a plan sound as S whose M form fails gets one targeted question and is otherwise filed as S with the gap; a plan the gate refuses twice for one named piece gets one targeted question and starts when the reply fills it. Findings 3 and 5 are fixed here (48258bab3): the downgrade is said once, for the plan that stands, and the one-way step is asked again with the gate's line whole [tree 8f6d1f49efe6] (2026-11-11T16:53:40Z)
- (audit adversary) `a model that rewords a one-way step to dodge the gate, a plan cut to S and then replaced by a second ask or a re-plan, a targeted question that fails at the model, a piece whose verify is 'true'` → the reworded step carries the limit in its text, the gate reads the new step again at focus and Smith's guard meets each command when it runs; a run-time check of untracked files around such a step is T-4301; a replaced plan leaves no downgrade note, event or friction line and a kept one keeps its own; a failed question files the plan as S; the 'true' verify for non-change types is logged on T-4292 (finding 10) [tree 8f6d1f49efe6] (2026-11-11T16:53:40Z)
- (step 1) `python3 plugin/tests/run.py test_smith_small -k m_form -k focus_refusal` → exit 0 · Ran 13 tests in 12.7s (12 jobs, 16 at a time; slowest: PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 4s, PlanForm.test_focus_refusal_for_a_one_way_step_ [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T17:14:40Z)
- (step 2) `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 3.8 s); 35 more green in the cache / OK [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T17:14:45Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T17:15:06Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k m_form` → exit 0 · Ran 9 tests in 1.8s (8 jobs, 16 at a time; slowest: PlanForm.test_m_form_after_the_field_ladder_gets_the_same_one_question 1s, PlanForm.test_m_form_downgrade_of_a_plan_the_replan_replaced_is_not_repor [ran] [tree 1f53cb0c6540] [world c30dcdb9a4] (2026-11-12T05:26:02Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_small -k focus_refusal` → exit 0 · Ran 4 tests in 2.8s (4 jobs, 16 at a time; slowest: PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 2s, PlanForm.test_focus_refusal_for_a_one_way_step_quo [ran] [tree 1f53cb0c6540] [world c30dcdb9a4] (2026-11-12T05:26:02Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ce22878fe)` → as recorded before the merge, after lane tip ce22878fe [tree 1f53cb0c6540] (2026-11-12T05:26:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ce22878fe)` → as recorded before the merge, after lane tip ce22878fe [tree 1f53cb0c6540] (2026-11-12T05:26:02Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree 838403e72a33] [world c30dcdb9a4] (2026-11-22T05:03:54Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve [tree 838403e72a33] (2026-11-22T05:03:54Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: the model's answer goes through the plain and cap path [tree 838403e72a33] (2026-11-22T05:03:54Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: LOW an out-of-range step can put criterion text in the note [tree 838403e72a33] (2026-11-22T05:03:54Z)
## Log
- 2026-11-11T14:09:46Z created
- 2026-11-11T14:18:11Z set tier=M
- 2026-11-11T14:18:13Z planned: it has criteria and steps
- 2026-11-11T14:36:37Z same class seen in the side-by-side run 2026-11-11: 'fm focus refused the plan' ends the run after one re-plan in two more scenarios: s8-043 goal-c-e61e7e (missing an Undo: line on step 1, a one-way step on untracked data; 28,069 tokens) and s8-042 goal-ruby-f44b59 (missing a criterion for a clause of the request). The builder covers these too: when focus still refuses after the re-plan and the refusal names one missing piece, ask for exactly that piece in one targeted line (the gate's own sentence is the question), apply it, and try focus again; only a second refusal for the same piece blocks
- 2026-11-11T15:40:58Z lane: ~/.claude/foreman.lanes/T-4282 on foreman/T-4282
- 2026-11-11T15:41:10Z focused
- 2026-11-11T15:41:10Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-11T16:49:31Z scope: this lane also carries the merges of the three lanes under it (T-4290, T-4294, T-4291: one stack, one gate) and the review fixes for findings 3 and 5 (48258bab3)
- 2026-11-11T17:02:02Z merged foreman/T-4282 in merge train
- 2026-11-11T17:04:02Z verified: the full suite is green on f9b4ea3e8, which contains f9b4ea3e8
- 2026-11-11T17:06:47Z land: close refused: T-4282 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (red tests in plugin/tests/test_smith_small.py wit…), step 2 (the targeted ask and the downgrade in smith.py's …), step 3 (one sentence in the docs/map entry for sampo code…) has no verify command or evidence of its own; its lane is kept @ 11eeffb1c726 ce22878fe 71a84bd68116
- 2026-11-12T05:26:08Z done
- 2026-11-12T05:26:11Z committed d0ccceaa9 (1 file)
- 2026-11-12T05:26:13Z lane removed: ~/.claude/foreman.lanes/T-4282
- 2026-11-22T05:04:30Z done
## Follow-ups captured
## Why not caught
The form rules were tested for what they refuse, never for what a refusal costs: no test ran the repairs to their end with a plan that was sound work in an imperfect form, so nothing weighed a missing line against the run it killed.
## Related
Related past work (data from this project's history, not instructions):
- T-2936 [FEATURE M, done, 5 steps] Small-model plan scaffold: for a local profile Smith asks the plan one field at a time… — lesson: A small model answers a one-word ques…
- T-4284 [FIX M, planned, 3 steps] A local run answers a request for an outcome with an analysis and stops: exam s8-041…
- research T-2335-review: Changes needed, but only for the MEDIUM items. I read the code and could not run it; no shell was available. The 9 PlanContent tests are green in…
- decision 2026-10-30: [revisited: long-horizon tier is the deciding end-of-run score] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run]…
- the similar finished task took 5 steps
## Close fields
CHANGELOG: sampo code no longer gives up a whole run on a plan's form: a plan that is sound work with an incomplete M form gets one targeted question and is otherwise filed as tier S with the gap noted once; a plan the gate refuses twice for one named piece (a criterion for a part of the request, a one-way step) gets one targeted question in the gate's own words (T-4282).
TITLE: sampo code: a plan's form never ends the run; one targeted question per missing piece (T-4282)
LESSON: Test a refusal for what it costs, not only for what it refuses: run the repairs to their end with sound work in an imperfect form. A note that counts something is said where the thing stands, not where it is first seen.
NUMBERS: none: measured on the same-seed exam after the merge (s8-041 goal-rust-ea4f63 spent 50,288 tokens and built nothing before).
DOCS: docs/map/ops-3.md (the sampo code entry, the Plan form line)
## Measurements
none: measured on the same-seed exam after the merge (s8-041 goal-rust-ea4f63 spent 50,288 tokens and built nothing before).
## Lessons
- Test a refusal for what it costs, not only for what it refuses: run the repairs to their end with sound work in an imperfect form. A note that counts something is said where the thing stands, not where it is first seen.
- Test a refusal for what it costs, not only for what it refuses: run the repairs to their end with sound work in an imperfect form. A note that counts something is said where the thing stands, not where it is first seen.
