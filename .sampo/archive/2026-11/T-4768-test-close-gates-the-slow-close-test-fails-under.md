---
id: T-4768
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-16T00:27:03Z
updated: 2026-11-16T00:28:13Z
base: 618eae94bf5f70956a4ba74eb6509f84677996a2
base_tree: 49e5de1ae7bfc2282c590614fc62796e0ab15a48
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-16T00:27:06Z
plan0_scope: []
verified: strong
---
# test_close_gates: the slow-close test fails under load (the linked tests outlast its 1 s sleep), which made train 1115k blame T-4283
## Raw request
> test_close_gates: the slow-close test fails under load (the linked tests outlast its 1 s sleep), which made train 1115k blame T-4283
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the slow-close test accepts whichever run was slowest, the sleep or the linked tests — verify with `python3 plugin/tests/run.py test_close_gates.CloseGates`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] accept either run as the slowest in the assertion
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_close_gates.CloseGates` → exit 0 · Ran 21 tests in 16.7s (21 jobs, 8 at a time; slowest: CloseGates.test_a_close_starts_a_full_run_when_the_last_one_is_old 4s, CloseGates.test_a_slow_close_names_its_slowest_run 3s, CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 3s; cpu 30.8 s; waited 8 s of 17 s wall for a slot (49%), 33 s summed over jobs) / OK [ran] [tree d5aa0cdc81f5] [world c30dcdb9a4] (2026-11-16T00:27:34Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates.CloseGates` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T00:27:34Z [ran] [tree d5aa0cdc81f5] [world c30dcdb9a4] (2026-11-16T00:27:58Z)
- (audit edge) `self: one assertion widened to the two runs the close times; the behaviour (the line names the slowest run with its seconds) is still pinned` → a third kind of slowest run (a gate) would fail the test and say so [tree d5aa0cdc81f5] (2026-11-16T00:27:58Z)
- (audit self) `self: one assertion widened to the two runs the close times; the behaviour (the line names the slowest run with its seconds) is still pinned` → no findings [tree d5aa0cdc81f5] (2026-11-16T00:27:58Z)
## Log
- 2026-11-16T00:27:03Z created
- 2026-11-16T00:27:06Z focused
- 2026-11-16T00:27:06Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-16T00:28:08Z done
- 2026-11-16T00:28:13Z committed b8afc9c45 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3436 [FIX M, dropped, 1 steps] test_check_paths.CheckSkip, test_close_gates.CloseGates, test_cli_speed.ForkServer and…
- T-3963 [PERFORMANCE M, done, 3 steps] Builder lanes go red in the merge train on checks their targeted runs never touch: train… — lesson: a freshness tripwire on a slow …
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- decision 2026-11-15: [outward] Renewed the publish grant on T-4581 for train o (T-4670 drive wait, T-4676 train blame and narrowed confirm); main pushes are pre-approved…
- similar past tasks were M: consider --tier M
## Regression test
none: the red needs load 28 (the linked tests outlasting a 1 s sleep); seen in train 1115k's log, not reproducible on demand
## Lessons
- a test that expects its own sleep to be the slowest thing fails when the machine is slow; assert the shape, not the winner
## Files touched
- plugin/tests/test_close_gates.py
