---
id: T-4588
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T19:18:18Z
updated: 2026-11-14T02:48:52Z
builder_model: haiku
base: 65baa2a5dbea8eedc6769c7801ae47ff08fe9f32
base_tree: 76ff29754a0ced924871697b873a796b2d176d33
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-13T19:59:22Z
plan0_scope: []
builder_returned: 2026-11-13T20:23:58Z
lane_stop: merged 2026-11-13T21:50:33Z
inferred_deps: [T-4358]
inferred_why: T-4358: named in its request
lane_verified: e164c60ccf83d3df09445333bab17110e78d6586
verified: strong
unproven: [docs, perf-typed]
---
# PERF: a Smith run spent 54 of its 90 minutes planning (cascade12l…
## Raw request
> PERF: a Smith run spent 54 of its 90 minutes planning (cascade12l feat-scheduler-calendars, 7 of 23 against 20 the run before): the plan's calls exhausted their output on thinking three times in a row at about 4 min each (complete_retry keeps no lesson for decides calls, T-4358, so each one repeats the waste), two calls timed out at 600 s, and the rival re-plan took 20 min with half the clock gone; then the three fix rounds ran in 0.2 min each with no clock left and the run said 'still fails after 3 fix rounds'. Wanted: within one run, a decides call that exhausted its thinking once gets a bounded think budget on the next (thinking kept, text guaranteed); planning has a share of the run's clock after which the plan in hand is used and the re-plan is skipped; a fix round that has no clock says the clock ended, not that fixes failed; a step that names a new file and leaves none is not 'changed'
## Interpretation
Reading 1 (chosen): four time losses seen in one run, each fixed where it arises. (a) complete_retry keeps no lesson from a decides call (the plan's) that spent its whole output thinking (T-4358 keeps it from teaching the default calls), so in one run three plan calls in a row each lost about 4 min the same way; within one run, after a decides call exhausts its thinking once, the next decides calls of that size or larger go out with a bounded think budget (thinking kept, room for the text guaranteed), noted once. (b) Planning has no share of the clock: the rival re-plan took 20 min with half the run gone; when a run has a time limit, planning (survey, plan, re-plans) gets a stated share of it, and past that share the plan in hand is used and further re-plans are skipped, with a note. (c) Fix rounds that start with no clock left end in seconds and the run says the verify still fails after 3 fix rounds; a round that cannot run for want of clock is not counted and the stop says the clock ended. (d) A step that names a new file to write and ends with no such file is not reported as changed; the step's end names the missing file to the worker once. Reading 2 (ruled out): turn thinking off for all plan calls; the plan is where thinking pays. Reading 3 (ruled out): a longer clock; the exam's clock is the user's wait.
## Assumptions (confidence)
## Acceptance criteria
- [x] within a run a second decides call after one that exhausted its thinking goes out with a bounded think budget; with a time limit, a re-plan past the planning share is skipped with a note and the plan in hand is used; a fix round with no clock left is not counted and the stop names the clock; a step naming a new file that leaves none is not reported changed and the worker is told once — verify with `python3 plugin/tests/run.py test_plan_clock`
## Non-goals
No change to what a plan must contain; no thinking-off default for plans; no change for runs with no time limit except (a), (c) wording and (d); no word lists.
## Approach (options → choice → why)
1) use what exists: run.think_floor and the think_budget argument in complete_retry, the run's deadline (the time limit the run is given) and where re-plans are decided, the fix-round loop's stop reason, and the step-end 'changed' event; add a per-run decides floor, a planning share, the honest stop reason and the missing-file notice. Likely outcome: the observed run would have started work about 25 min sooner; fails if: a bounded think budget makes the plan worse, which the existing plan checks still catch and the note makes visible. 2) one global shorter timeout for plan calls. Likely outcome: less waiting per call; fails if: slow honest calls are cut and retried, costing more. 3) do less: only (a). Likely outcome: 12 min back; fails if: the re-plan still eats the clock. Choice 1 (80%): each loss has a mechanism already beside it.
## Risks and rollback
Risk: skipping a re-plan keeps a weaker plan; it happens only past the planning share and is noted in the reply. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read complete_retry, think_start, the run's deadline, the re-plan decisions, the fix-round loop and the step end; failing tests in plugin/tests/test_plan_clock.py with a scripted model and a fake clock
2. [x] the four changes; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T20:11:17Z step 2/2: the four changes; map note in a docs/map shard
- git: worktree-agent-a75996c0057b2ac75; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_plan_clock.py
- touched since last checkpoint: plugin/tests/test_plan_clock.py, plugin/lib/sampo/smith.py
## Docs impact
docs/map/files-lib-1.md (map note on the plan thinking bound, the planning share, the clock stop, and `creates`).
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree ff68d7c9787d] [world c30dcdb9a4] (2026-11-13T20:06:15Z)
- (step 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree ff68d7c9787d] [world c30dcdb9a4] (2026-11-13T20:06:15Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_clock` → ✗ exit 1 · Ran 26 tests in 62.2s (4 jobs, 8 at a time; slowest: Creates 0s, DecidesBudget 0s, PlanningShare 0s; cpu 5.0 s; waited 199 s for a slot) / FAILED (2 classes: test_plan_clock.Creates, test_plan_clock.DecidesBudget) [ran] [tree cb2917e61991] [world c30dcdb9a4] (2026-11-13T20:11:17Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree ad392bb78f19] [world c30dcdb9a4] (2026-11-13T20:15:33Z)
- (step 2) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree ad392bb78f19] [world c30dcdb9a4] (2026-11-13T20:15:33Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · (no output) [ran] [tree 671ddbd5d202] [world c30dcdb9a4] (2026-11-13T20:16:46Z)
- (step 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 26 more green in the cache / OK [ran] [tree 671ddbd5d202] [world c30dcdb9a4] (2026-11-13T20:17:01Z)
- (step 2) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · Ran 8 tests in 6.6s (1 jobs, 8 at a time; slowest: PlanningShare 0s; cpu 3.9 s); 18 more green in the cache / OK [ran] [tree 671ddbd5d202] [world c30dcdb9a4] (2026-11-13T20:17:11Z)
- (audit intent) `read the diff: a per-run floor bounds later plan calls' thinking after one exhausted it; a third of the deadline is planning's share, past it optional re-asks are skipped with a note; a fix round with under a tenth of the clock is not counted and the stop names the clock; a step's declared new file that is absent is asked for once and then said` → matches the four parts; the exam passes --deadline so the share applies there [tree 76ff29754a0c] (2026-11-13T20:58:06Z)
- (audit edge) `no deadline: nothing changes; a caller's own think or think_budget stands; creates paths bounded to the project; merged with T-4586's focus answer in order (waive, then own Undo)` → follow-up: turn_base not advanced when the missing-file ask raises [tree 76ff29754a0c] (2026-11-13T20:58:06Z)
- (audit adversary) `creates entries: absolute, parent and long paths dropped; nothing persisted past the run; an invalid plan still fails as before` → no finding [tree 76ff29754a0c] (2026-11-13T20:58:07Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_clock` → exit 0 · Ran 8 tests in 6.6s (1 jobs, 8 at a time; slowest: Creates 0s; cpu 4.3 s); 18 more green in the cache / OK [ran] [tree 55844e5552f5] [world c30dcdb9a4] (2026-11-14T02:48:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3430043d1)` → as recorded before the merge, after lane tip 3430043d1 [tree 55844e5552f5] (2026-11-14T02:48:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3430043d1)` → as recorded before the merge, after lane tip 3430043d1 [tree 55844e5552f5] (2026-11-14T02:48:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3430043d1)` → as recorded before the merge, after lane tip 3430043d1 [tree 55844e5552f5] (2026-11-14T02:48:07Z)
## Log
- 2026-11-13T19:18:18Z created
- 2026-11-13T19:26:12Z planned: it has criteria and steps
- 2026-11-13T19:58:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4588.builder.md
- 2026-11-13T19:59:22Z focused
- 2026-11-13T19:59:22Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-13T21:50:33Z merged worktree-agent-a75996c0057b2ac75 in merge train
- 2026-11-14T00:24:38Z verified: the full suite is green on 02b15b3ca, which contains e164c60cc
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:48:39Z done
- 2026-11-14T02:48:48Z committed abb6538da (1 file)
- 2026-11-14T02:48:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a75996c0057b2ac75
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4457 [FIX M, done, 4 steps] FIX: sampo code plans and builds from the survey's paraphrase of a specification, not… — lesson: A summary written by the model under test …
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
## Close fields
CHANGELOG: A Smith run's planning is bounded: after a plan call spends its output thinking, later plan calls think within a budget; planning has a third of the time limit before optional re-asks are skipped; a fix round the clock cannot run is not counted and the stop names the clock; and a step that ends without a file its plan says it creates is told once and then says so (T-4588).
TITLE: Bound Smith's planning time and name a missing new file (T-4588)
LESSON: A retry that fixes one call but teaches the run nothing makes every later call pay the same cost, so record what the failure showed in the run's own state; and when a limit exists, give each phase a stated share of it so an optional step is dropped before it can use the rest.
NUMBERS: none: the 54 of 90 minutes came from one live run, and no live run was made here; the tests use a fake clock.
DOCS: docs/map/files-lib-1.md (map note on the plan thinking bound, the planning share, the clock stop, and `creates`).
WHY-NOT-CAUGHT: none: no test ran a plan call that spent its thinking, or a deadline spent in planning, so the cost showed only in a live run.
## Measurements
none: the 54 of 90 minutes came from one live run, and no live run was made here; the tests use a fake clock.
## Why not caught
none: no test ran a plan call that spent its thinking, or a deadline spent in planning, so the cost showed only in a live run.
## Lessons
- A retry that fixes one call but teaches the run nothing makes every later call pay the same cost, so record what the failure showed in the run's own state; and when a limit exists, give each phase a stated share of it so an optional step is dropped before it can use the rest.
## Files touched
- plugin/tests/test_plan_clock.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-1.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/lanes.py
- plugin/tests/run.py
- plugin/tests/test_bench_tbench.py
- plugin/tests/test_code_gate.py
- plugin/tests/test_cpu_cap_count.py
- plugin/tests/test_judgment.py
- plugin/tests/test_long.py
- plugin/tests/test_pm_cover_once.py
- plugin/tests/test_run_cache.py
- plugin/tests/test_slot_priority.py
- plugin/tests/test_smith_focus_refusal.py
- plugin/tests/test_smith_small.py
