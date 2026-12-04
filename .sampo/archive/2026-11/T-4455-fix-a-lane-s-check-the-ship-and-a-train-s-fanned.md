---
id: T-4455
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T08:38:22Z
updated: 2026-11-12T08:55:36Z
base: fdad9257f7ca4bcd9b3278b956c6dd571d5e2c08
base_tree: ff3acf4efb3dea5f865f5f4ce93373cd36adfa12
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-12T08:38:24Z
plan0_scope: []
verified: ok
---
# FIX: a lane's check, the ship and a train's fanned checks run the tests with the trunk's lib on PYTHONPATH (the detached child's own import path leaks to what it runs): test_cli_speed.ForkServer and test_hooks.NoTaskGateKinds go red in every lane check that selects them
## Raw request
> FIX: a lane's check, the ship and a train's fanned checks run the tests with the trunk's lib on PYTHONPATH (the detached child's own import path leaks to what it runs): test_cli_speed.ForkServer and test_hooks.NoTaskGateKinds go red in every lane check that selects them
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a command the detached train child runs does not inherit the PYTHONPATH entry its parent added for the child's own import — verify with `python3 plugin/tests/run.py test_accept_check -k pythonpath`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_accept_check
2. [x] strip the entry at the child's entry (_main)
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_check -k pythonpath` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: ChildPath 0s; cpu 0.7 s) / OK [ran] [tree 9f7b98098afe] [world c30dcdb9a4] (2026-11-12T08:38:58Z)
- (step 2) `python3 plugin/tests/run.py test_accept_check test_lane_train` → exit 0 · Ran 96 tests in 51.1s (54 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, Review 5s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caugh [ran] [tree 9f7b98098afe] [world c30dcdb9a4] (2026-11-12T08:39:51Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k pythonpath` → exit 0 · reused: the same command passed on this tree and world at 2026-11-12T08:38:58Z [ran] [tree 9f7b98098afe] [world c30dcdb9a4] (2026-11-12T08:40:05Z)
- (audit self) `read each parent that adds the entry (_fan, the ship's start, _spawn_check) and the child's entry: the strip runs once after import, a caller's own entries are kept; reproduced the two red classes by hand with the entry set, green without` → no findings [tree 9f7b98098afe] (2026-11-12T08:40:05Z)
- `python3 plugin/tests/run.py test_accept_check -k pythonpath` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: ChildPath 0s; cpu 0.7 s) / OK [ran] [tree 831fbbebb267] [world c30dcdb9a4] (2026-11-12T08:50:08Z)
- (audit self) `read each parent that adds the entry (_fan, the ship's start, _spawn_check) and the child's entry: the strip runs once after import, a caller's own entries are kept; reproduced the two red classes by hand with the entry set, green without; the ship's reuse of a train's pass read in the test's ship log` → no findings [tree 831fbbebb267] (2026-11-12T08:50:08Z)
## Log
- 2026-11-12T08:38:22Z created
- 2026-11-12T08:38:24Z focused
- 2026-11-12T08:38:24Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-12T08:50:02Z found while closing: core.env_id hashes PYTHONPATH, so the detached ship's environment never matched its train's and no ship reused a train's gate pass: each re-ran the whole suite (test_land_ship.Behind had recorded that as 3+1 gate runs). With the entry stripped the ship reuses the pass; the test now expects 3.
- 2026-11-12T08:55:30Z done
- 2026-11-12T08:55:36Z committed bf2250e96 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- T-4416 [FIX M, done, 2 steps] FIX: accept checks of several lanes run all at once and starve each other: one at a time… — lesson: A background job started once per item …
- T-3629 [FIX M, done, 2 steps] Timing tests go red under load and cost merge trains their lanes:… — lesson: A planted slowdown for a ratio rule has to scale with what it …
- decision 2026-11-01: [revisited: testing cadence] [cites: user steer 2026-10-30: standing rules for the rest of the genesis run] [check: python3 plugin/tests/run.py test…
## Regression test
plugin/tests/test_accept_check.py ChildPath: seen red before the change (AttributeError on the helper; the spawned child printed the trunk's lib), green after
## Lessons
- A child process started with a variable for its own start-up passes it on to everything it runs; set such variables for the one exec and clear them at the child's entry. Two classes red in two lanes with the same names, green alone: compare the environments of the failing and the passing run before rerunning.
## Files touched
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/train.py
- plugin/tests/test_land_ship.py
