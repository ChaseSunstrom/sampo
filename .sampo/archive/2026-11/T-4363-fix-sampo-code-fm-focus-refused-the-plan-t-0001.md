---
id: T-4363
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:48:04Z
updated: 2026-11-11T20:44:05Z
builder_model: haiku
base: 3b1a99aedf34a92c07499663c0f8518f165223b1
base_tree: 1f9e846bdb156286b735df3241358dd0250478ed
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-11T19:05:11Z
plan0_scope: []
builder_returned: 2026-11-11T19:32:45Z
accepted_at: 1794425597.9
lane_stop: merged 2026-11-11T20:42:10Z
verified: strong
unproven: [docs, meaning]
lane_verified: ec5b8ca113955777c64b3ada9a18e1acf5b683ec
---
# FIX: sampo code: 'fm focus refused the plan: T-0001 isn't planned enough to start:…
## Raw request
> FIX: sampo code: 'fm focus refused the plan: T-0001 isn't planned enough to start: missing a criterion for …' ends the run with an error instead of going back to the planner with the refusal's own words (exam s8-045 goal-c-1764a8: 5 turns, error; s8-046 goal-c-ab86e2: FEATURE M plan with 3 criteria and 7 steps, refused, error). Every other plan problem (_plan_problem, check_plan) is a repair round; this refusal is the one that kills the run, and it hits exactly the requests with two clauses ('Get these helpers to a finished state I could release; decide what that takes.'). Send the refusal back as a repair (the clauses it names, 'add a criterion for each'), at most the usual repair rounds
## Interpretation
Reading 1 (taken): the plan gate's clause check reads words (recall.unchecked_clauses: a clause is covered when a criterion shares its tokens), so a local planner's good plan in its own words is refused, and the only repair that passes is pasting the request's clauses in as criteria. For a clause that asks for nothing checkable ('decide what that takes') the pasted criterion gets a verify that proves nothing, _plan_problem refuses that, and the run ends. Seen 2026-11-11: s8-048 goal-python-14283a (FIX M 'Bring the helpers in app.py to a release-ready state', two sound criteria; refused; re-plan made criterion 2 'decide what that takes :: test -n "$(grep -c def app.py)"'; error), s8-046 goal-c-ab86e2 (same chain), s8-045 goal-c-1764a8. So in sampo code the answer to that refusal is a mapping the planner gives, not new criteria: for each clause the gate names, the planner says which of its criteria delivers it (that criterion's text then opens with the clause, verify untouched), or gives one new criterion when none does, or says the clause asks for nothing to be made (it leaves a choice to the planner), which is written as a Non-goals line the gate reads. And no plan refusal ends the run while a repair round is left.
Reading 2 (ruled out): switch the clause check off for sampo code (mark every plan harness_plan): the check is what caught plans that dropped half of a two-part request (T-2914); the mapping keeps it and makes the model, not token overlap, say what covers what.
## Assumptions (confidence)
## Acceptance criteria
- [x] a plan refused for 'a criterion for "A", "B"' goes on when the planner maps A to criterion 1 and says B asks for nothing to be made: the task has the two original criteria (criterion 1's text opening with A, both verifies unchanged), a Non-goals line naming B, and focus takes it; a clause the planner says no criterion covers gets one new criterion as today; an unreadable mapping reply falls back to today's question — verify with `python3 plugin/tests/run.py test_smith_small -k clause_map`
- [x] a plan that came field by field is checked by _plan_problem before sampo task new (a verify that passes before any work goes back to the planner then, not after the task exists); and a re-plan that _plan_problem refuses gets one more repair round with the refusal's words before the run may end in an error — verify with `python3 plugin/tests/run.py test_smith_small -k replan_round`
- [x] the plan and record suites stay green — verify with `python3 plugin/tests/run.py test_code test_smith_record test_smith_small`
## Non-goals
## Approach (options → choice → why)
1) in smith._piece (the gate-clause repair, T-4282): per clause one plain-text question: 'Which of your criteria delivers this part of the request: "<clause>"? Reply with only its number; or 0 and then one line "<what it means> :: <a check that fails now>" if none does; or the word none if this part asks for nothing to be made and only leaves a choice to you.' A number n puts the clause in front of criterion n's text (verify unchanged); 0 adds the criterion as today; none adds a Non-goals line ('<clause>: nothing of its own to make; the criteria above are the decision') carried to sampo task new; an unreadable reply asks today's question once. _replan: after its one JSON re-plan fails _plan_problem, one more slot round with that problem's words. _plan: the ladder's plan runs _plan_problem like the JSON path's; fails if: the local model answers 'none' for a real deliverable to get past the gate (bounded: at most one clause of a request may be answered none, and never the only clause; test it).
2) use what exists: _piece's per-clause question and its one() helper, _unlabel and _line for the reply, plan_sections for the task's sections, slot() for the extra round, the gate's own 'or name it under Non-goals' way out; likely outcome: choice 1 is built from these, with no new slot, prompt family or state.
3) mark every sampo code plan harness_plan so the clause check is skipped; fails if: a two-part request loses its second part silently (what T-2914 was built to stop).
4) make core's clause check itself semantic for every task (a model call in plan_gaps); fails if: sampo focus then costs a model call on every M task and cannot run offline; out of scope here, noted for the reasoning-layer milestone (T-4313).
5) do less: only add the extra repair round; fails if: the pasted-clause criterion keeps a no-op verify and the round ends the same way (s8-048).
Choice 1 on 2 (80%): the model says what covers what, the gate keeps its check, and a clause that is no deliverable stops forcing a check that proves nothing.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/smith.py, CHANGELOG.md, plugin/tests/test_exam_taxonomy.py, plugin/lib/sampo/models.py, README.md; past FIXes T-3016.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_code.py (names contain clause_map, replan_round) with the fake model: the s8-048 plan (FIX M, two criteria) refused for two clauses; mapping replies '1' and 'none'; '0 + line'; an unreadable reply; a ladder plan whose verify passes before work; a re-plan refused by _plan_problem that the extra round repairs
2. [x] smith._piece: the mapping question and its three answers; the Non-goals line through plan_sections to sampo task new; the one-none bound
3. [x] smith._replan: one more repair round after a refused re-plan; _plan: the ladder's plan meets _plan_problem before the task is made
4. [x] CHANGELOG line; docs/map sentence on its own continuation line; sampo doctor 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T19:25:27Z step 3/4: smith._replan: one more repair round after a refused re-plan; _plan: the ladder's plan meets _plan_problem before the task is made
- git: worktree-agent-a981942d273d229c4; 1 uncommitted: plugin/tests/test_smith_small.py
- touched since last checkpoint: docs/map/ops-3.md, plugin/tests/test_code.py, plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py
## Docs impact
docs/map/ops-3.md (the clause map paragraph)
## Verification evidence
- (step 1) `timeout 290 python3 plugin/tests/run.py test_smith_small -k clause_map -k replan_round -k focus_refusal` → exit 0 · Ran 15 tests in 13.8s (15 jobs, 16 at a time; slowest: PlanForm.test_clause_map_one_and_none_start_the_task_with_both_criteria_and_a_non_goals_line 4s, PlanForm.test_clause_map_zero_with_a_check_that_ [ran] [tree ff492c588137] [world c30dcdb9a4] (2026-11-11T19:11:53Z)
- (step 2) `timeout 290 python3 plugin/tests/run.py test_code -k a_plan_focus_refuses -k a_plan_refused_twice -k a_re_plan_that_cannot` → exit 0 · Ran 3 tests in 2.8s (3 jobs, 16 at a time; slowest: Review.test_a_plan_focus_refuses_goes_back_to_the_planner_once 2s, Review.test_a_plan_refused_twice_ends_the_run_with_the_refusal 1s, Review.test_a_ [ran] [tree c108e8378e5a] [world c30dcdb9a4] (2026-11-11T19:18:09Z)
- (step 3) `timeout 280 python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 59 more green in the cache / OK [ran] [tree 536a1aff7cb3] [world c30dcdb9a4] (2026-11-11T19:32:21Z)
- (step 4) `timeout 280 python3 plugin/tests/run.py test_code test_docs test_left_out` → exit 0 · Ran 89 tests in 7.3s (35 jobs, 16 at a time; slowest: EndToEnd.test_a_green_verify_after_the_steps_edits_closes_the_step_and_the_prompts_say_so 3s, Frontier.test_frontier_a_run_that_explores_twenty_ti [ran] [tree 536a1aff7cb3] [world c30dcdb9a4] (2026-11-11T19:32:29Z)
- `python3 plugin/tests/run.py test_smith_small -k clause_map -k ClauseMapParse -k replan_round` → ✗ exit 1 · Ran 24 tests in 5.0s (17 jobs, 16 at a time; slowest: PlanForm.test_clause_map_a_reply_that_fills_nothing_twice_goes_to_the_whole_replan_without_its_own_words_hint 3s, PlanForm.test_clause_map_zero_wi (start tree + this task's tests) [ran] [tree 536a1aff7cb3] [world c30dcdb9a4] (2026-11-11T19:33:17Z)
- `python3 plugin/tests/run.py test_smith_small -k clause_map -k ClauseMapParse -k replan_round` → exit 0 · Ran 24 tests in 4.7s (17 jobs, 16 at a time; slowest: PlanForm.test_clause_map_a_second_none_is_an_unreadable_reply 4s, PlanForm.test_clause_map_a_number_leaves_a_plan_whose_other_criterion_stays_as_i [ran] [tree 536a1aff7cb3] [world c30dcdb9a4] (2026-11-11T19:33:17Z)
- (audit intent) `the diffs b20c0160e...b24a9e30b and b24a9e30b...4507a3694 read against the request and one reviewer pass (research/T-4363-review.md) whose findings the builder fixed test-first: ClauseMapParse (8 tests) and 5 new PlanForm tests; builder's runs: test_smith_small test_smith_record test_code 569 OK, the four repo-shape classes OK` → met: the s8-048 fixture (the model answers 1 then none) starts the task with both criteria and the Non-goals line through a real sampo focus; a re-plan the check refuses gets one more round [tree 536a1aff7cb3] (2026-11-11T19:33:17Z)
- (audit adversary) `can a local model wave a real deliverable through? a number: at most half the clauses (rounded up) may rest on another criterion's check, each recorded in the task's Approach and a note; none: once per request, never the only clause, and CONTEXT lines do not count as clauses; a planner's own non_goals key (list, number, string) never reaches the brief; replies are read as whole first lines, a 4301-digit run is unreadable, a 0 takes only the line holding the separator; the Non-goals wording echoes no other clause` → holds; left by design: a mapped clause is bounded and disclosed, not proven (no word test on meaning); recall.meaning_unproven still labels a Non-goals clause unproven at close (captured as T-4373) [tree 536a1aff7cb3] (2026-11-11T19:33:17Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k clause_map` → exit 0 · Ran 13 tests in 4.6s (13 jobs, 16 at a time; slowest: PlanForm.test_clause_map_a_second_none_is_an_unreadable_reply 4s, PlanForm.test_clause_map_numbers_past_the_bound_get_the_old_question_with_a_new_ [ran] [tree eaeb5a0622bb] [world c30dcdb9a4] (2026-11-11T20:43:33Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_small -k replan_round` → exit 0 · Ran 4 tests in 3.1s (4 jobs, 16 at a time; slowest: PlanForm.test_replan_round_a_replan_the_check_refuses_gets_one_more_round_with_the_problem 3s, WantsChange 2s, PlanForm.test_replan_round_a_ladder_p [ran] [tree eaeb5a0622bb] [world c30dcdb9a4] (2026-11-11T20:43:33Z)
- (ac 3) `python3 plugin/tests/run.py test_code test_smith_record test_smith_small` → exit 0 · Ran 112 tests in 67.2s (48 jobs, 16 at a time; slowest: Variants 5s, Carry 5s, Leases 5s; cpu 75.8 s; waited 731 s for a slot); 605 more green in the cache / OK [ran] [tree eaeb5a0622bb] [world c30dcdb9a4] (2026-11-11T20:43:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4507a3694)` → as recorded before the merge, after lane tip 4507a3694 [tree eaeb5a0622bb] (2026-11-11T20:43:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4507a3694)` → as recorded before the merge, after lane tip 4507a3694 [tree eaeb5a0622bb] (2026-11-11T20:43:33Z)
## Log
- 2026-11-11T18:48:04Z created
- 2026-11-11T18:52:04Z read s8-046 goal-c-ab86e2's events: a repair path exists (smith._replan's gate-clause questions) and it ran. The chain: the un-thought planner sent the same FEATURE M plan three times through two JSON repairs (criterion 'A test binary builds and passes :: gcc … && /tmp/test_app', which passes before any work), the plan then came field by field with the same criterion, sampo task new took it, focus refused it for clause coverage ('missing a criterion for "Get these helpers to a finished state I could release;", "decide what that takes."'), the re-plan put the request's own sentence in as criterion 1's text and was then refused by _plan_problem for criterion 2 passing before work, and that second refusal ended the run. Two causes: (1) the field-by-field ladder's plan skips the 'already passes' check the JSON path gets, so the bad verify is found only after the task exists; (2) the gate's clause coverage reads words, not meaning: a plan that covers 'a finished state I could release' in its own words is refused until the request's sentence is pasted into a criterion. For (2) in a harness plan: ask the planner which criterion covers the clause and record that as the criterion's 'covers' line, instead of asking for a new criterion; a clause no criterion covers still gets one. After any re-plan refusal, one more repair round with the refusal's words, not an error.
- 2026-11-11T18:57:51Z set tier=M
- 2026-11-11T18:57:55Z planned: it has criteria and steps
- 2026-11-11T19:00:43Z criterion 1 verify: `python3 plugin/tests/run.py test_code -k clause_map` → `python3 plugin/tests/run.py test_smith_small -k clause_map`
- 2026-11-11T19:00:45Z criterion 2 verify: `python3 plugin/tests/run.py test_code -k replan_round` → `python3 plugin/tests/run.py test_smith_small -k replan_round`
- 2026-11-11T19:00:47Z plan detail (read test_smith_small.py 290-306 and smith._replan): today the FIRST clause refusal goes to a whole JSON re-plan with the hint 'give each part of the request it names a criterion in the request's own words', and only a second refusal reaches _piece's targeted question. The hint is what makes the model paste the clause in as a criterion (s8-048). New order: a clause refusal goes to the mapping questions first (the plan is otherwise sound, so nothing else is re-made); the JSON re-plan is the fallback when the mapping gives nothing; the hint loses 'in the request's own words'. The tests live in plugin/tests/test_smith_small.py beside the T-4282 ones (test_focus_refusal_*), whose expectations change with the order: update them, do not weaken them.
- 2026-11-11T19:04:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4363.builder.md
- 2026-11-11T19:05:11Z focused
- 2026-11-11T19:05:11Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-11T19:18:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T20:42:10Z merged worktree-agent-a981942d273d229c4 in merge train
- 2026-11-11T20:43:49Z done
- 2026-11-11T20:43:55Z committed 2e0a88fab (1 file)
- 2026-11-11T20:43:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a981942d273d229c4
- 2026-11-11T20:44:05Z verified: the full suite is green on 819b6ed34, which contains ec5b8ca11
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4293 [FIX M, planned, 3 steps] FIX: a sampo code plan repair can replace a specific plan with a worse one that passes.…
- T-4295 [FEATURE M, active, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: sampo code repairs a plan the plan gate refuses for a part of the request by asking the planner which of its criteria covers that part, for one new criterion, or whether the part asks for nothing to be made; a mapped part is bounded to half the request and recorded on the task, and no plan refusal ends the run while a repair round is left (T-4363)
TITLE: Plan gate clause refusals are repaired by a bounded, recorded mapping onto the plan's criteria (T-4363)
LESSON: A gate that reads words is satisfied by asking the planner which existing part covers each item, not by asking for a new part each time; a repair channel that takes free text must bound what it can excuse and record it where the close can see it.
NUMBERS: live, seed 8 goal scenarios: 1 of 12 runs ended on this refusal in each of s8-047 and s8-048; the exam arm with the fix is the main session's measure under T-4358
DOCS: docs/map/ops-3.md (the clause map paragraph)
## Why not caught
The gate's clause check was tested with requests whose parts are things to build ('fix add, and keep the tests'); a request whose second part leaves a choice to the agent ('decide what that takes') has no deliverable to name, and T-4282's repair asked for a new criterion each time, which produced a check that proves nothing. The exam's goal request was the first of that shape. PlanForm and ClauseMapParse in test_smith_small.py now hold it.
## Measurements
live, seed 8 goal scenarios: 1 of 12 runs ended on this refusal in each of s8-047 and s8-048; the exam arm with the fix is the main session's measure under T-4358
## Lessons
- A gate that reads words is satisfied by asking the planner which existing part covers each item, not by asking for a new part each time; a repair channel that takes free text must bound what it can excuse and record it where the close can see it.
## Files touched
- plugin/tests/test_smith_small.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
- plugin/tests/test_code.py
