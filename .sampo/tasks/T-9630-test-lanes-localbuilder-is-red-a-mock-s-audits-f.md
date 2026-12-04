---
id: T-9630
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T18:28:50Z
updated: 2026-12-02T04:25:18Z
asked: derived
builder_model: haiku
builder_local: jarvis
base: 905de0c0ab79c8ea6701088789c34e5966e4587d
base_tree: 3d9b8cd81d771898d717bd2a18e1541831abb069
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T04:21:25Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
---
# test_lanes.LocalBuilder is red: a Mock's audits_figure leaks into the trailer's numbers
## Raw request
> test_lanes.LocalBuilder is red: a Mock's audits_figure leaks into the trailer's numbers
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] LocalBuilder passes — verify with `python3 plugin/tests/run.py test_lanes -k LocalBuilder`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Reproduce red; give the test a real figure or make numbers skip non-numeric values
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → ✗ exit 1 · Ran 31 tests in 233.1s (31 jobs, 14 at a time; slowest: LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the … ut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 7s, LocalBuilderTimeRun.test_a_verify_naming_no_test_is_a_step_to_write_the_test_not_a_failed_fix_round 6s; cpu 37.2 s; waited 217 s of 233 s wall for a slot (93%), 2109 s summed over jobs; left free slots to others: a priority run 6 s of 233 s wall) / FAILED (1 classes: test_lanes.LocalBuilder.test_the_commit_names_the_docs_it_changed_and_never_claims_what_was_not_measured) [ran] [world c30dcdb9a4] (2026-12-01T18:34:36Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lanes -k LocalBuilder 2>&1 | tail -60` → exit 0 · Ran 31 tests in 55.0s (20 jobs, 14 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 6s, LocalBuilderTimeRun.test_a_verify_naming_no_test_is_a_step_to_write_the_test_not_a_failed_fix_round 5s; cpu 27.7 s; waited 41 s of 55 s wall for a slot (74%), 272 s summed over jobs; left free slots to others: a priority run 3 s of 55 s wall) / OK [ran] [tree 3d9b8cd81d77] [world c30dcdb9a4] (2026-12-02T04:22:43Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_lanes -k LocalBuilder 2>&1 | tail -60` → exit 0 · Ran 31 tests in 55.0s (20 jobs, 14 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 6s, LocalBuilderTimeRun.test_a_verify_naming_no_test_is_a_step_to_write_the_test_not_a_failed_fix_round 5s; cpu 27.7 s; waited 41 s of 55 s wall for a slot (74%), 272 s summed over jobs; left free slots to others: a priority run 3 s of 55 s wall) / OK [ran] [tree 3d9b8cd81d77] [world c30dcdb9a4] (2026-12-02T04:22:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 31 tests in 82.4s (20 jobs, 14 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 6s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s; cpu 23.1 s; waited 79 s of 82 s wall for a slot (96%), 575 s summed over jobs; left free slots to others: a priority run 2 s of 82 s wall) / OK [ran] [tree 3d9b8cd81d77] [world c30dcdb9a4] (2026-12-02T04:24:56Z)
## Log
- 2026-12-01T18:28:50Z created
- 2026-12-01T18:34:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9630.builder.md
- 2026-12-02T04:21:23Z lane: ~/.claude/foreman.lanes/T-9630 on foreman/T-9630
- 2026-12-02T04:21:25Z focused
- 2026-12-02T04:21:25Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T04:25:14Z lane removed: ~/.claude/foreman.lanes/T-9630
- 2026-12-02T04:25:18Z blocked: fm run: no progress in its lane (exit 0)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5906 [FIX S, done, 1 steps] Local lanes resume and recover as local runs, not Claude agents, and their trailers carry a real lesson and numbers — lesson: A Mock run st…
- T-6869 [FIX M, blocked, 2 steps] Trunk red at a186b5b2e: ship refused 2026-11-25 20:37 (~24 classes) — lesson: a carve-out keyed on a substring is a loophole; anchor it …
- T-9302 [FIX M, done, 5 steps] Trunk red: environment and load dependent tests (site_build.ModelBench, lane_cargo_target, speed_promises.SharedRunner) — lesson: a test's …
- decision 2026-11-29: test_close_fields_trailer: keep the trailer walk's gap constant local to its class
- similar finished tasks took 1–5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
