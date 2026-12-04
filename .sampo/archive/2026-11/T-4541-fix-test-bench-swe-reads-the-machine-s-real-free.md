---
id: T-4541
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-13T02:09:24Z
updated: 2026-11-13T02:13:55Z
base: 4a8a157a8ae3368c284f0dc8864d9171bd317917
base_tree: dd078d618e6be7c5ba0bb013bc44cdc639446a6b
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T02:09:25Z
plan0_scope: []
verified: strong
---
# FIX: test_bench_swe reads the machine's real free disk, so trunk goes red (and every train refuses 'the base is red') whenever the disk is under the 40 GB floor
## Raw request
> FIX: test_bench_swe reads the machine's real free disk, so trunk goes red (and every train refuses 'the base is red') whenever the disk is under the 40 GB floor
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the SweBench tests pass whatever the machine's free disk is; the low-disk test still stops before a pull — verify with `python3 plugin/tests/run.py test_bench_swe`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] setUp patches dockershim.free_gb to a fixed roomy value; the low-disk test keeps its own 12 GB patch
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bench_swe` → exit 0 · Ran 12 tests in 12.3s (1 jobs, 8 at a time; slowest: SweBench 8s; cpu 7.5 s) / OK [ran] [tree 5a3d36af89d6] [world c30dcdb9a4] (2026-11-13T02:09:48Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_swe` → exit 0 · reused: the same command passed on this tree and world at 2026-11-13T02:09:48Z [ran] [tree 5a3d36af89d6] [world c30dcdb9a4] (2026-11-13T02:10:27Z)
- (audit edge) `read the diff: one patch in setUp; the low-disk test's own nested patch still wins inside its with block; reproduced red on trunk with 36 GB free before the change, 12 of 12 green after` → the low-disk test patches free_gb to 12 inside setUp's patch and still stops before a pull (ran green) [tree 5a3d36af89d6] (2026-11-13T02:10:27Z)
- (audit self) `read the diff: one patch in setUp; the low-disk test's own nested patch still wins inside its with block; reproduced red on trunk with 36 GB free before the change, 12 of 12 green after` → no findings [tree 5a3d36af89d6] (2026-11-13T02:10:27Z)
## Log
- 2026-11-13T02:09:24Z created
- 2026-11-13T02:09:25Z focused
- 2026-11-13T02:09:25Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T02:13:51Z done
- 2026-11-13T02:13:55Z committed dce73a46e (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4196 [FIX S, done, 1 steps] FIX: sampo doctor dies with 'refused: paused' when its daily model-pin probe is due on a paused machine, so every full gate run and lane tr…
- T-4137 [FIX S, active, 3 steps] FIX: CI flake: test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench…
- T-4404 [FIX M, planned, 3 steps] FIX: sampo lane accept: a lane whose check was cut off twice at its deadline stays…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
- the similar finished task took 1 steps
- start here (files T-4196 touched): plugin/tests/test_model_probe.py, plugin/lib/sampo/doctor.py
## Regression test
none: the fix is in the test file itself, so the start tree with this task's tests is already green; the red was reproduced on trunk 4a8a157a8 before the change (7 of 12 SweBench tests failing with 'disk budget: 36 GB free is under the 40 GB floor'), and the same command is green after
## Lessons
- a test that reads the machine's real resources (disk, load, cores) is a time bomb for every train: pin them in setUp
## Files touched
- plugin/tests/test_bench_swe.py
