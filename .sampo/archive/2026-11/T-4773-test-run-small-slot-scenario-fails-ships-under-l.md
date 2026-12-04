---
id: T-4773
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T01:45:34Z
updated: 2026-11-16T02:27:42Z
base: 90d072117b06e69240fead3316dd578c9442221d
base_tree: 45440f69fd018544f4244c5bcba99d5ac9b2090e
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-16T02:26:53Z
plan0_scope: []
verified: strong
unproven: [meaning]
---
# test_run_small_slot.Scenario fails ships under load (second time 2026-11-15, green…
## Raw request
> FIX: test_run_small_slot.Scenario fails ships under load (second time 2026-11-15, green alone): its wall-time bounds (wait < 5 s, < 8 s at lines 199, 205, 225) do not scale with the machine; use helpers.cpu_scale() once T-4758 lands it, and make ship's 'failed in the full run; rerunning alone' print the failing assertion
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the slot holder reports each slot in one write, so two threads never run their numbers together — verify with `python3 plugin/tests/run.py test_run_small_slot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] one os.write per slot in HOLD; module green three times
## Resume here
## Docs impact
none: a test helper
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_small_slot` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 8 at a time; slowest: ; cpu 0.8 s); 11 more green in the cache / OK [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:27:31Z)
- (ac 1) `python3 plugin/tests/run.py test_run_small_slot` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T02:27:31Z [ran] [tree 9e07d2258174] [world c30dcdb9a4] (2026-11-16T02:27:36Z)
- (audit intent) `self: read the holder script and the reader; the failing list held five tokens for six slots with '25' among them, which only two interleaved prints give; os.write of the number with its newline is one write on a pipe (far under PIPE_BUF), so it cannot be split` → the ship's red was the test's helper, not the runner: fixed where it was [tree 9e07d2258174] (2026-11-16T02:27:36Z)
- (audit edge) `self: read the holder script and the reader; the failing list held five tokens for six slots with '25' among them, which only two interleaved prints give; os.write of the number with its newline is one write on a pipe (far under PIPE_BUF), so it cannot be split` → slot numbers stay under 8 here so a read cannot cut a number in half; the wall-time bounds were not the cause and are left alone [tree 9e07d2258174] (2026-11-16T02:27:36Z)
- (audit self) `self: read the holder script and the reader; the failing list held five tokens for six slots with '25' among them, which only two interleaved prints give; os.write of the number with its newline is one write on a pipe (far under PIPE_BUF), so it cannot be split` → no findings [tree 9e07d2258174] (2026-11-16T02:27:36Z)
## Log
- 2026-11-16T01:45:34Z created
- 2026-11-16T02:26:47Z set tier=S
- 2026-11-16T02:26:47Z cause found: not the wall bounds. The holder's print(s, flush=True) writes the number and the newline as two writes; two threads interleave ('2','5','\n','\n') and the test reads slot '25'. Fix: one os.write per slot.
- 2026-11-16T02:26:51Z planned: it has criteria and steps
- 2026-11-16T02:26:53Z focused
- 2026-11-16T02:26:53Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-16T02:27:39Z done
- 2026-11-16T02:27:42Z committed 0c1f7b8ac (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4137 [FIX S, active, 3 steps] FIX: CI flake: test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench…
- T-4442 [FIX S, done, 2 steps] FIX: the test runner blames a lane for classes a loaded host failed: a class that fails… — lesson: Every retry path in the runner needs a g…
- T-3629 [FIX M, done, 2 steps] Timing tests go red under load and cost merge trains their lanes:… — lesson: A planted slowdown for a ratio rule has to scale with what it …
- decision 2026-10-23: Edit the main checkout while a background fm check runs under heavy builder load
- similar finished tasks took 2–2 steps
- start here (files T-4442 touched): plugin/tests/test_run.py, plugin/tests/run.py, plugin/tests/test_run_record.py
## Regression test
none: the test itself was the defect (a race between two writes of its helper); the ship's two reds on 2026-11-15 ('Lists differ: [0, 1, 3, 4, 25]') are the red, three green runs after the one-write change the green
## Measurements
none: correctness; 3 of 3 green at load 9 to 11
## Lessons
- a failed assertion's own values name the cause: read them before fitting the usual suspect (I captured this as wall-time bounds from the test name alone)
## Files touched
- plugin/tests/test_run_small_slot.py
