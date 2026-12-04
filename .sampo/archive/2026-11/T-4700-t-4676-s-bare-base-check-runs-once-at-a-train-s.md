---
id: T-4700
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T08:34:35Z
updated: 2026-11-15T14:59:38Z
builder_model: haiku
base: 6925dbf53ec38ebd3c20c19e5e460a0f4d968476
base_tree: 1db5d10720eadd3b6c536914ae07a99ea5374cfb
predict_minutes: 74
predict_attempts: 1
plan0_at: 2026-11-15T10:59:44Z
plan0_scope: []
builder_returned: 2026-11-15T11:16:25Z
lane_stop: merged 2026-11-15T14:07:48Z
verified: strong
unproven: [docs]
lane_verified: 4402554ee63e382cd21f96d649abd901af41d8e1
---
# T-4676's bare-base check runs once at a train's start: a base test that turns red with…
## Raw request
> T-4676's bare-base check runs once at a train's start: a base test that turns red with time (outputs ageing, a date rolling over) during a 2-hour train still leaves lanes out as if they broke it; re-check a left-out lane's failing test on the bare base before blaming the lane
## Interpretation
Train 1115a (2026-11-15) left T-4664 and T-4673 out for test_train_machine_first.MachineLine, a test that was red on the bare trunk by then: it read the live machine's old outputs, which aged past a threshold during the two-hour train. T-4676's bare-base check runs once, at the train's start, so a base test that turns red with time (a date rolling over, files ageing, a cache expiring) is blamed on whichever lane the bisection reaches. Reading 1 (chosen): before a lane is left out for a failing test, the train runs just that failing test (the named class or method, seconds) on the bare base as it is now; red there means the base, not the lane: the train says so, names the test, and the lane is not left out for it (it stays in the batch for the other tests' verdict). Reading 2 (ruled out): re-run the whole base gate at each bisection step; an hour each. Reading 3 (ruled out): a retry of the failing test in the merged tree; a time-dependent red is not flaky, it stays red.
## Assumptions (confidence)
## Acceptance criteria
- [x] a test red on the bare base at the moment a lane would be left out for it is named as the base's, the lane is not left out for it, and a lane that breaks a base-green test is still left out — verify with `python3 plugin/tests/run.py test_train_base_recheck`
## Non-goals
No lane lands with a test red that is green on the base; no change to what the gate runs; no retry loops; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: the train's bisection and its left-out reason (plugin/lib/sampo/train.py: find where a lane is blamed and where T-4676's bare-base check runs), the failing test names the gate output already carries, and the test harness in plugin/tests/test_lane_train.py (TrainCase). Failing tests first: a base whose test turns red after the train's start check (a gate script that reads a file the test flips between calls) with two clean lanes: today both are left out; wanted: neither is, the train's output names the test as red on the base, and a FIX capture is filed once for the base red (use the capture path the train already uses for a red base, if any). A lane that really breaks a test green on the base is still left out. The probe runs only the named failing tests, bounded by a timeout, once per distinct test per train (memo). Likely outcome: under 80 lines; adds seconds per left-out verdict. fails if: the gate's output does not name failing tests for a non-test gate (then the probe applies only to gates whose red names tests, and the rest behave as today, said plainly). 2) re-run the full bare-base check when any lane is about to be left out. fails if: an hour per train. 3) do less: print a hint in the left-out line. fails if: lanes are still left out wrongly. Choice 1 (80%).
## Risks and rollback
Risk: a lane that makes an already-red base test worse is not blamed for it (the base red is filed as its own FIX and blocks the landing as a red base does today). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_land.py, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md, docs/map/files-lib-4.md, plugin/lib/sampo/lanes.py; past FIXes T-3994, T-4007, T-4029, T-4455.
## Execution prompt
## Steps
1. [x] reproduce in the train harness; failing tests; the probe; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T11:03:23Z step 1/1: reproduce in the train harness; failing tests; the probe; modules green; map note
- git: worktree-agent-a57f652c2ecb8317b; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_train_base_recheck.py
- touched since last checkpoint: plugin/tests/test_train_base_recheck.py, plugin/lib/sampo/train.py
## Docs impact
docs/map/files-lib-4.md (the train line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train_base_recheck` → ✗ exit 1 · Ran 4 tests in 14.6s (4 jobs, 8 at a time; slowest: Recheck.test_the_capture_is_filed_once_across_trains 5s, Recheck.test_a_lane_that_breaks_a_class_green_on_the_base_is_still_left_out_beside_a_base_red_one 4s, Recheck.test_a_class_red_only_with_a_lane_is_the_lanes_when_the_base_is_green 4s; cpu 10.0 s) / FAILED (1 classes: test_train_base_recheck.Recheck.test_a_base_class_that_turned_red_after_the_start_check_leaves_no_lane_out) [ran] [tree 36285551dd90] [world c30dcdb9a4] (2026-11-15T11:05:24Z)
- (ac 1) `python3 plugin/tests/run.py test_train_base_recheck` → exit 0 · Ran 4 tests in 20.0s (4 jobs, 8 at a time; slowest: Recheck.test_a_lane_that_breaks_a_class_green_on_the_base_is_still_left_out_beside_a_base_red_one 7s, Recheck.test_the_capture_is_filed_once_across_trains 6s, Recheck.test_a_class_red_only_with_a_lane_is_the_lanes_when_the_base_is_green 5s; cpu 12.8 s; waited 7 s of 20 s wall for a slot (34%), 13 s summed over jobs) / OK [ran] [tree 60ba8f4d9c75] [world c30dcdb9a4] (2026-11-15T11:05:58Z)
- (step 1) `python3 plugin/tests/run.py test_train_base_recheck` → exit 0 · Ran 4 tests in 20.0s (4 jobs, 8 at a time; slowest: Recheck.test_a_lane_that_breaks_a_class_green_on_the_base_is_still_left_out_beside_a_base_red_one 7s, Recheck.test_the_capture_is_filed_once_across_trains 6s, Recheck.test_a_class_red_only_with_a_lane_is_the_lanes_when_the_base_is_green 5s; cpu 12.8 s; waited 7 s of 20 s wall for a slot (34%), 13 s summed over jobs) / OK [ran] [tree 60ba8f4d9c75] [world c30dcdb9a4] (2026-11-15T11:05:58Z)
- (ac 1) `python3 plugin/tests/run.py test_train_base_recheck` → exit 0 · Ran 4 tests in 23.6s (4 jobs, 8 at a time; slowest: Recheck.test_a_lane_that_breaks_a_class_green_on_the_base_is_still_left_out_beside_a_base_red_one 4s, Recheck.test_a_class_red_only_with_a_lane_is_the_lanes_when_the_base_is_green 4s, Recheck.test_the_capture_is_filed_once_across_trains 4s; cpu 12.3 s; waited 13 s of 24 s wall for a slot (55%), 26 s summed over jobs) / OK [ran] [tree 0cb873d900fc] [world c30dcdb9a4] (2026-11-15T11:10:05Z)
- (step 1) `python3 plugin/tests/run.py test_train_base_recheck` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 4 more green in the cache / OK [ran] [tree 0cb873d900fc] [world c30dcdb9a4] (2026-11-15T11:10:15Z)
- (step 1) `python3 plugin/tests/run.py test_train_base_recheck test_lane_train.AffectedGate` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 8 at a time; slowest: ; cpu 2.8 s); 21 more green in the cache / OK [ran] [tree 9c38b954798d] [world c30dcdb9a4] (2026-11-15T11:16:10Z)
- (audit self) `builder's report` → the bare-base probe now runs before blame, once per class per train; a base-red class beside a lane-broken one no longer stops the train or leaves a lane out for it; one FIX capture is filed; new tests and the train neighbours exit 0 by its report, one neighbour test's expected probe order changed to base first; the four neighbour modules were not re-run after its last small edit (the train's gate runs them) [tree 3538d0738bd7] (2026-11-15T11:19:56Z)
- (audit intent) `the request against the diff` → train 1115a left lanes out on a test that was red on the base; the builder found the base check existed for the all-base-red case and built the missing mixed case and the capture [tree 3538d0738bd7] (2026-11-15T11:19:57Z)
- (audit edge) `builder's tests` → an inconclusive probe or a class that cannot be narrowed still stops with nothing dropped; a failed capture never changes the verdict [tree 3538d0738bd7] (2026-11-15T11:19:57Z)
- (audit adversary) `what could land wrongly` → a lane is judged on every class that is green on the base, so a lane that breaks a base-green test is still left out; a base-red class blocks nothing new that the base did not already have red [tree 3538d0738bd7] (2026-11-15T11:19:58Z)
- (ac 1) `python3 plugin/tests/run.py test_train_base_recheck` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 4 more green in the cache / OK [ran] [tree e2a68db45d68] [world c30dcdb9a4] (2026-11-15T14:08:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d20a24c)` → as recorded before the merge, after lane tip 88d20a24c [tree e2a68db45d68] (2026-11-15T14:08:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d20a24c)` → as recorded before the merge, after lane tip 88d20a24c [tree e2a68db45d68] (2026-11-15T14:08:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 88d20a24c)` → as recorded before the merge, after lane tip 88d20a24c [tree e2a68db45d68] (2026-11-15T14:08:20Z)
## Log
- 2026-11-15T08:34:35Z created
- 2026-11-15T10:59:21Z planned: it has criteria and steps
- 2026-11-15T10:59:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4700.builder.md
- 2026-11-15T10:59:44Z focused
- 2026-11-15T10:59:44Z predicted from its closes: 74 min, 1 attempt(s)
- 2026-11-15T11:16:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T14:07:48Z merged worktree-agent-a57f652c2ecb8317b in merge train
- 2026-11-15T14:08:40Z done
- 2026-11-15T14:08:50Z committed 67e753c47 (1 file)
- 2026-11-15T14:08:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a57f652c2ecb8317b
- 2026-11-15T14:59:38Z verified: the full suite is green on c2dd59a00, which contains 4402554ee
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- T-4269 [PERFORMANCE M, done, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once — lesson: A verdict tha…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
## Close fields
CHANGELOG: A test that turns red on the bare base while a merge train runs no longer leaves a lane out: the train probes the base before blaming, judges lanes on the other classes, and files one FIX capture (T-4700)
TITLE: Probe the base before blaming a lane, file one FIX for a base-red test (T-4700)
LESSON: Run the brief's claimed current behaviour before building on it; the check already existed and only the mixed case and the capture were missing.
NUMBERS: none: the added cost is one narrowed base run per red class per train, not measured on a real suite
DOCS: docs/map/files-lib-4.md (the train line)
WHY-NOT-CAUGHT: no test mixed a base-red class with a lane-broken one, and none asserted a capture for a base red; `test_train_base_recheck` now does.
## Measurements
none: the added cost is one narrowed base run per red class per train, not measured on a real suite
## Why not caught
no test mixed a base-red class with a lane-broken one, and none asserted a capture for a base red; `test_train_base_recheck` now does.
## Lessons
- Run the brief's claimed current behaviour before building on it; the check already existed and only the mixed case and the capture were missing.
## Files touched
- plugin/tests/test_train_base_recheck.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
- plugin/tests/test_lane_train.py
