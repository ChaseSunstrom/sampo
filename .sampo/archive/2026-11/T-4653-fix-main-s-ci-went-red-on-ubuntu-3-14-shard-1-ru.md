---
id: T-4653
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T15:11:55Z
updated: 2026-11-15T08:47:23Z
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-14T15:28:15Z
plan0_scope: []
builder_returned: 2026-11-14T15:50:32Z
lane_stop: merged 2026-11-14T17:33:48Z
lane_verified: ea45236a10ecc53f113851ea66e91deccadffb8e
verified: strong
unproven: [meaning]
---
# FIX!: main's CI went red on Ubuntu 3.14 shard 1 (run for a51c69a5f, 2026-11-14):…
## Raw request
> FIX!: main's CI went red on Ubuntu 3.14 shard 1 (run for a51c69a5f, 2026-11-14): test_code.Review.test_a_deadline_stops_the_run_itself_with_a_resume_hint asserts 'Time left:' in the last request, but with --deadline 2 on a loaded runner (suite at 93% of its deadline) the two seconds ran out during the plan call, so the last request was the planner's. The test depends on the real clock: make the run's turns independent of machine speed (a clock the test controls, or a deadline that starts at the first actor turn in the test), keeping what it proves: the run stops itself, names --resume, each actor turn carries the time left. Same test is on T-4642's unverified macOS list
## Interpretation
Reading 1 (chosen): plugin/tests/test_code.py Review.test_a_deadline_stops_the_run_itself_with_a_resume_hint runs 'sampo code … --deadline 2' against a fake model whose eight actor turns each run 'sleep 1', and asserts (a) exit 1 with 'out of time' and '--resume', (b) under 8 s of wall clock, (c) fewer than 9 requests, (d) 'Time left:' in the last request. smith.py starts the deadline when the run object is made (line 1478), so on a slow runner the plan call alone can use the two seconds: the last request is then the planner's and (d) fails, as on main's CI on 2026-11-14 (Ubuntu 3.14 shard 1, suite at 93% of its own deadline); (b) can fail the same way. Wanted: the test proves the same four things without depending on how fast the machine is: the stop, the resume hint, that it stopped by itself well short of the scripted turns, and that every actor turn carried the time left. Reading 2 (ruled out): raise the numbers; any fixed real-clock margin fails on a slower runner. Reading 3 (ruled out): change when the product's deadline starts; the user's deadline is wall clock from the start, by design (T-4083).
## Assumptions (confidence)
## Acceptance criteria
- [x] the deadline test passes 20 of 20 under heavy load on this machine, with the before figure on the trunk recorded, and still fails when smith.py's time-left note is removed — verify with `python3 plugin/tests/run.py test_code -k deadline`
## Non-goals
No change to smith.py's deadline behaviour; no test deleted or skipped; the other Review tests untouched.
## Approach (options → choice → why)
1) use what exists: the fake server's record of requests (f.seen) and the journal. Keep the real run but make each assertion hold at any speed: the count bound (fewer requests than scripted) is the proof it stopped itself, replacing the wall-clock bound; 'Time left:' is asserted on every actor request that was made (all requests after the planner's), and that at least one actor turn ran is made certain by a deadline sized from the turns (a deadline longer than one turn's sleep by a wide margin, the turns' sleeps longer still, so the deadline can only run out inside the actor turns unless planning takes most of it; and when no actor turn ran at all the test says so and fails with that as its message, not a misleading one). Measure: the test passes 20 of 20 in a loop under 'nice -n 19' with 16 busy loops running beside it (the measured before: how many of 20 fail on the trunk under the same load), and fails when the time-left note is removed from smith.py (mutation, restored). Likely outcome: no CI flake from this test; fails if: planning on a runner takes longer than the whole deadline (then the message names it). 2) a clock the test controls through an environment variable read by smith. Likely outcome: fully deterministic; fails if: a test-only switch in the product is one more thing to keep (and core time is read in many places). 3) do less: rerun mark only (the runner's flaky list). Likely outcome: CI green; fails if: the flake hides a real regression of the deadline. Choice 1 (80%).
## Risks and rollback
Risk: a weaker test; the mutation run shows it still fails when the note is gone. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] measure the failure rate on the trunk under load (20 runs); rewrite the test's assertions to be speed-independent; 20 of 20 under the same load; mutation check; test_code green
## Resume here
## Docs impact
none: the change is test-only and the test's own comment states the new bound.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_code -k test_a_deadline_stops` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 8 at a time; slowest: Review 5s; cpu 2.0 s) / OK [ran] [tree 1a2aa065732e] [world c30dcdb9a4] (2026-11-14T15:40:02Z)
- (audit self) `lane diff read from the main checkout: only plugin/tests/test_code.py changed; the test drops its 8-second wall-clock bound, uses --deadline 4, and asserts the stop, the resume hint, fewer requests than scripted, at least one actor turn (else a message naming the plan as the cause) and 'Time left:' in every request after the planner's` → pass: 5 of 5 unloaded, the whole test_code module 223 OK, mutation (note removed from smith.py) fails the test and smith.py is restored unchanged [tree 6e84c416fbd3] (2026-11-14T16:12:57Z)
- (audit intent) `asked: the same four things proved without depending on machine speed; the 20-under-load run was cut short by me (its busy loops starved a merge train): before figure 1 of 1 failing under load, after figure not measured under load` → pass with that gap stated [tree 6e84c416fbd3] (2026-11-14T16:12:57Z)
- (audit edge) `a plan call that takes the whole four seconds still fails, with a message that names it; a second non-actor request before the actor turns would break the per-request check` → pass with those limits recorded [tree 6e84c416fbd3] (2026-11-14T16:12:57Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k deadline` → exit 0 · Ran 1 tests in 7.3s (1 jobs, 8 at a time; slowest: Review 6s; cpu 2.0 s) / OK [ran] [tree cf6f41406b4d] [world c30dcdb9a4] (2026-11-14T18:26:47Z)
- `python3 plugin/tests/run.py test_code -k Review` → exit 0 · Ran 29 tests in 30.2s (15 jobs, 8 at a time; slowest: Review.test_a_plan_focus_refuses_goes_back_to_the_planner_once 6s, Review.test_a_plan_refused_twice_starts_with_the_clause_set_aside 6s, Review.test_a_re_plan_that_cannot_stand_is_dropped_for_the_plan_in_hand_with_the_clause_set_aside 5s; cpu 24.6 s; waited 24 s of 30 s wall for a slot (80%), 122 s summed over jobs) / OK [ran] [tree cf6f41406b4d] [world c30dcdb9a4] (2026-11-14T18:26:47Z)
- (audit self) `test-only change read in the lane and again as merged (ea45236a1): the deadline test uses --deadline 4 with no wall-clock bound and checks 'Time left:' in every actor request; mutation proved in the lane; first CI run with it is 089b334c3` → no findings [tree cf6f41406b4d] (2026-11-14T18:26:47Z)
## Log
- 2026-11-14T15:11:55Z created
- 2026-11-14T15:12:24Z planned: it has criteria and steps
- 2026-11-14T15:27:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4653.builder.md
- 2026-11-14T15:28:15Z focused
- 2026-11-14T15:28:15Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-14T15:50:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T16:12:57Z steer: the criterion's 20-of-20 under load was replaced by 5 unloaded runs plus the mutation check: the load recipe (16 busy loops for an hour) starved a merge train and was stopped by the main session
- 2026-11-14T17:33:48Z merged worktree-agent-a22c40f3faea69e8a in merge train
- 2026-11-14T17:34:39Z land: close refused: T-4653 not finished, nothing ran:; no red→green proof: sampo task prove T-4653 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4653 --run "<test cmd>", both times), or say why there is none (sampo task set T-4653 --section "Regression test" --text "none: <why>"); its lane is kept @ a2c23e54c2bd 1266f40a3 41ff2fb99b80
- 2026-11-14T18:11:31Z verified: the full suite is green on 35dda7d2e, which contains ea45236a1
- 2026-11-14T18:27:00Z done
- 2026-11-15T08:47:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a22c40f3faea69e8a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4083 [FEATURE M, done, 2 steps] Smith: fm code --deadline S: each turn says the time left, the last tenth asks it to finish or block with what it has, and past the dea…
- T-2456 [FIX S, done, 4 steps] Batch: FIX: CI on main is red at 55f614b (test…; CI failed on this branch: run 412792682… — lesson: A timestamp compared at second resoluti…
- decision 2026-11-04: Filed gen-4's Missions 2-8 past rune step's 'build: Mission 1, focus T-2910' line instead of stopping there; the main thread builds the eight tasks …
## Close fields
CHANGELOG: The deadline test now holds at any machine speed, so a loaded runner no longer fails it on the wall clock. (T-4653)
TITLE: Deadline test holds at any speed: stops itself, time left on each actor turn (T-4653)
LESSON: A test that bounds wall-clock time or the last request inherits the machine's speed. Assert counts and per-request properties instead, and leave a margin the slowest planner can't use up.
NUMBERS: test wall time: ~2 s → ~6 s (unloaded, one run); loaded failures: 1 of 1 → not measured under load (stopped at the coordinator's instruction); 5 unloaded runs pass
DOCS: none: the change is test-only and the test's own comment states the new bound.
## Regression test
none: the change is to the test itself (test_code.Review deadline test): it failed on CI's Ubuntu 3.14 shard 1 by wall clock, and now uses --deadline 4 with no wall-clock bound; proved in the lane by mutation (removing the 'Time left:' line turns it red) and 5 of 5 plain runs green
## Measurements
test wall time: ~2 s → ~6 s (unloaded, one run); loaded failures: 1 of 1 → not measured under load (stopped at the coordinator's instruction); 5 unloaded runs pass
## Why not caught
none: the test passed locally and on CI until a slow runner put the suite at 93% of its deadline; no check runs tests under a slowed clock
## Lessons
- A test that asserts a wall-clock effect needs a bound that holds at any machine speed: assert the mechanism (the hint is in each request), not the elapsed time.
## Files touched
- .fm-scratch/measure.sh
- .fm-scratch/load.sh
- .fm-scratch/unload.sh
- plugin/tests/test_code.py
- .fm-scratch/plain.sh
- plugin/lib/sampo/smith.py
