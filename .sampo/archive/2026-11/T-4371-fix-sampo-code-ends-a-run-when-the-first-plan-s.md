---
id: T-4371
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T19:16:07Z
updated: 2026-11-11T20:05:54Z
base: 0af15742222a0ce8756a15aa2d2d8bec2e94e216
base_tree: 6be37fc0e5ec416833b42015298ffbf991d560ba
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-11T19:20:18Z
plan0_scope: []
accepted_at: 1794425057.8
lane_stop: merged 2026-11-11T19:53:04Z
verified: strong
lane_verified: 85a3a82a15f55cf82f4383eaa00c26e55e8921aa
---
# FIX: sampo code ends a run when the first plan's verify is refused by Smith's guard…
## Raw request
> FIX: sampo code ends a run when the first plan's verify is refused by Smith's guard before any task exists (s8-047 goal-c-e61e7e: verify 'rm -f test_app && sh ./test.sh' refused 'no active task in this project, so test_app can't be edited yet'): _plan_problem asks the guard with no task, so a verify that removes its own build product before rebuilding can never be planned, and the first plan's problem gets no repair round on that path. A verify that writes only an untracked, ignored or to-be-built file inside the repo is what the task is for; the guard should be asked as the task that is about to exist, or the refusal should go back to the planner once
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a plan whose verify writes inside the repo ('rm -f built.tmp && python3 test_calc.py') is not sent back as refused and the run closes its task; the verify is not run before the task exists — verify with `python3 plugin/tests/run.py test_code -k waits_for_its_task`
- [x] a verify the guard refuses for any other reason (rm -rf ~) still gets one re-plan and then ends the run before any task — verify with `python3 plugin/tests/run.py test_code -k refused_verify`
- [x] the code suites stay green — verify with `python3 plugin/tests/run.py test_code test_smith_small`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_code.py: waits_for_its_task (end to end, and _plan_problem alone with the guard's no-task words)
2. [x] fmguard names its no-task refusal (NO_TASK); smith._plan_problem defers a criterion refused only for that: not a problem, and not run until its task is focused
## Resume here
## Docs impact
none: no verb, flag or file added
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_code -k waits_for_its_task` → exit 0 · Ran 2 tests in 1.9s (2 jobs, 16 at a time; slowest: Review.test_a_verify_that_writes_inside_the_repo_waits_for_its_task_and_the_run_closes 1s, Review.test_a_verify_that_waits_for_its_task_is_not_run_b [ran] [tree 9c75d2e0b35c] [world c30dcdb9a4] (2026-11-11T19:21:08Z)
- (step 2) `python3 plugin/tests/run.py test_code -k waits_for_its_task -k refused_verify` → exit 0 · Ran 3 tests in 2.0s (3 jobs, 16 at a time; slowest: Review.test_a_verify_that_writes_inside_the_repo_waits_for_its_task_and_the_run_closes 1s, Review.test_a_refused_verify_gets_one_replan_then_stops_b [ran] [tree 9c75d2e0b35c] [world c30dcdb9a4] (2026-11-11T19:21:10Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k waits_for_its_task` → exit 0 · Ran 2 tests in 1.9s (2 jobs, 16 at a time; slowest: Review.test_a_verify_that_writes_inside_the_repo_waits_for_its_task_and_the_run_closes 1s, Review.test_a_verify_that_waits_for_its_task_is_not_run_b [ran] [tree 9c75d2e0b35c] [world c30dcdb9a4] (2026-11-11T19:21:13Z)
- (ac 2) `python3 plugin/tests/run.py test_code -k refused_verify` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Review 0s; cpu 0.7 s) / OK [ran] [tree 9c75d2e0b35c] [world c30dcdb9a4] (2026-11-11T19:21:14Z)
- (ac 3) `python3 plugin/tests/run.py test_code test_smith_small` → exit 0 · Ran 605 tests in 149.5s (285 jobs, 16 at a time; slowest: Worker 79s, State 22s, Fuzz.test_any_event_stream_draws_at_any_size 12s; cpu 472.0 s; waited 462 s for a slot); 13 more green in the cache / O [ran] [tree 9c75d2e0b35c] [world c30dcdb9a4] (2026-11-11T19:23:44Z)
- `python3 plugin/tests/run.py test_code -k waits_for_its_task` → ✗ exit 1 · Ran 2 tests in 3.2s (2 jobs, 16 at a time; slowest: Review.test_a_verify_that_writes_inside_the_repo_waits_for_its_task_and_the_run_closes 0s, Review.test_a_verify_that_waits_for_its_task_is_not_run_b (start tree + this task's tests) [ran] [tree 9c75d2e0b35c] [world c30dcdb9a4] (2026-11-11T19:23:50Z)
- `python3 plugin/tests/run.py test_code -k waits_for_its_task` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: Review.test_a_verify_that_writes_inside_the_repo_waits_for_its_task_and_the_run_closes 2s, Review.test_a_verify_that_waits_for_its_task_is_not_run_b [ran] [tree 9c75d2e0b35c] [world c30dcdb9a4] (2026-11-11T19:23:50Z)
- (audit intent) `the diff read against the exam's refusal (s8-047 goal-c-e61e7e); the end-to-end test runs the real guard hook, so the words _plan_problem matches are the guard's own; test_code and test_smith_small whole green` → met: the plan stands, the task is made and closed; sampo code --task ID (_start_task) takes the same path [tree 9c75d2e0b35c] (2026-11-11T19:24:17Z)
- (audit adversary) `can a verify now delete data before anything protects it? the waiting verify is not run at plan time at all (run_bounded is skipped for it, pinned by a mock); at focus the door gate classifies verify commands and snapshots untracked paths they change; at run time the guard is asked with the task; a refusal of any other category (rm -rf ~, a push) is named before the no-task one, since brief is the guard's last category, and still ends the run after one re-plan` → holds; left: the waiting criterion skips the already-passes probe, so a no-op verify that also writes in the repo is not sent back at plan time (captured) [tree 9c75d2e0b35c] (2026-11-11T19:24:17Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k waits_for_its_task` → exit 0 · Ran 2 tests in 3.1s (2 jobs, 16 at a time; slowest: Review.test_a_verify_that_writes_inside_the_repo_waits_for_its_task_and_the_run_closes 2s, Review.test_a_verify_that_waits_for_its_task_is_not_run_b [ran] [tree af7148b6fbd0] [world c30dcdb9a4] (2026-11-11T19:58:33Z)
- (ac 2) `python3 plugin/tests/run.py test_code -k refused_verify` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Review 0s; cpu 0.9 s) / OK [ran] [tree af7148b6fbd0] [world c30dcdb9a4] (2026-11-11T19:58:33Z)
- (ac 3) `python3 plugin/tests/run.py test_code test_smith_small` → exit 0 · Ran 65 tests in 74.0s (44 jobs, 16 at a time; slowest: Repairs.test_escalate_takes_over_after_three_failed_rounds 3s, Repairs.test_recheck_reruns_a_blocked_runs_checks_through_the_guard 3s, Repairs.te [ran] [tree af7148b6fbd0] [world c30dcdb9a4] (2026-11-11T19:58:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cfbd7c387)` → as recorded before the merge, after lane tip cfbd7c387 [tree af7148b6fbd0] (2026-11-11T19:58:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cfbd7c387)` → as recorded before the merge, after lane tip cfbd7c387 [tree af7148b6fbd0] (2026-11-11T19:58:33Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cfbd7c387)` → as recorded before the merge, after lane tip cfbd7c387 [tree af7148b6fbd0] (2026-11-11T19:58:33Z)
## Log
- 2026-11-11T19:16:07Z created
- 2026-11-11T19:19:36Z planned: it has criteria and steps
- 2026-11-11T19:19:38Z lane: ~/.claude/foreman.lanes/T-4371 on foreman/T-4371
- 2026-11-11T19:20:18Z focused
- 2026-11-11T19:20:18Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-11T19:53:04Z merged foreman/T-4371 in merge train
- 2026-11-11T19:58:40Z done
- 2026-11-11T19:58:46Z committed 3b1a99aed (1 file)
- 2026-11-11T19:58:48Z lane removed: ~/.claude/foreman.lanes/T-4371
- 2026-11-11T20:05:54Z verified: the full suite is green on 85a3a82a1, which contains 85a3a82a1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4363 [FIX M, active, 4 steps] FIX: sampo code: 'fm focus refused the plan: T-0001 isn't planned enough to start:…
- T-3016 [FIX S, done, 3 steps] Smith repairs a plan the plan gate refuses: when fm focus refuses the planner's plan (a… — lesson: A loop that ends on a gate's refusal sho…
- T-3688 [PERFORMANCE M, done, 5 steps] Local models, next round (T-2878): Smith routes 'Check…' find-and-fix requests as… — lesson: Small models plan better from what the…
- decision 2026-10-30: [revisited: long-horizon tier is the deciding end-of-run score] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run]…
- similar finished tasks took 3–5 steps
## Close fields
CHANGELOG: sampo code no longer ends a run at the plan when a verify writes inside the repo (rm -f of its own build product): the guard's refusal for want of a task is not a refusal of the verify, which waits for its task and is first run once the task is focused (T-4371)
TITLE: A plan verify refused only for want of a task waits for its task (T-4371)
LESSON: A check asked before its precondition can hold answers about the precondition, not the thing checked: read which refusal came back before sending it to the planner as the plan's fault.
NUMBERS: exam s8-047 (seed 8 goal, plan thinking): 1 of 12 runs ended on this refusal before any plan was filed
DOCS: none: no verb, flag or file added
## Why not caught
The one test of a refused verify used rm -rf ~, a refusal that holds with or without a task; no test planned a verify that writes inside the repo, which is what a C or Rust build check does. test_code now has that plan end to end through the real guard, and _plan_problem alone with the guard's no-task words.
## Measurements
exam s8-047 (seed 8 goal, plan thinking): 1 of 12 runs ended on this refusal before any plan was filed
## Lessons
- A check asked before its precondition can hold answers about the precondition, not the thing checked: read which refusal came back before sending it to the planner as the plan's fault.
