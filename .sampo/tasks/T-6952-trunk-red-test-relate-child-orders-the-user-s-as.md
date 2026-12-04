---
id: T-6952
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-26T20:45:02Z
updated: 2026-11-26T20:51:26Z
asked: derived
base: bfe0926e0e62c2974e766ba69b8c6fd731734ce9
base_tree: 66ae2806b6252d2ca01a3c4a542fa49a00a6b5b9
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-26T20:45:03Z
plan0_scope: []
ptier: trivial
ptier_why: tests only
verified: strong
---
# Trunk red: test_relate.Child orders the user's asks by their capture second (flaky under load)
## Raw request
> Trunk red: test_relate.Child orders the user's asks by their capture second (flaky under load)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_relate passes 8 runs in a row — verify with `python3 plugin/tests/run.py test_relate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] capture the fixture's seven tasks as derived (--source discovered), so the type order the test asserts holds whatever second each capture lands in
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_relate` → exit 0 · Ran 1 tests in 14.6s (1 jobs, 16 at a time; slowest: Recall 1s; cpu 14.1 s); 18 more green in the cache / OK [ran] [tree a83a572d616b] [world c30dcdb9a4] (2026-11-26T20:48:52Z)
- `python3 plugin/tests/run.py test_relate -k Child` → exit 0 · Ran 3 tests in 5.2s (1 jobs, 16 at a time; slowest: Child 1s; cpu 4.9 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree a83a572d616b] [world c30dcdb9a4] (2026-11-26T20:49:01Z)
- `python3 plugin/tests/run.py test_relate -k Child` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: Child 2s; cpu 2.4 s) / OK [ran] [tree a83a572d616b] [world c30dcdb9a4] (2026-11-26T20:49:01Z)
- `python3 plugin/tests/run.py test_relate -k Child` → exit 0 · Ran 3 tests in 5.7s (1 jobs, 16 at a time; slowest: Child 2s; cpu 5.4 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree e3d8358dacd6] [world c30dcdb9a4] (2026-11-26T20:49:26Z)
- `python3 plugin/tests/run.py test_relate -k Child` → ✗ exit 1 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: Child 3s; cpu 3.2 s) / FAILED (1 classes: test_relate.Child) [ran] [tree e3d8358dacd6] [world c30dcdb9a4] (2026-11-26T20:49:26Z)
- `python3 plugin/tests/run.py test_relate -k Child` → ✗ exit 1 · Ran 3 tests in 5.6s (1 jobs, 16 at a time; slowest: Child 2s; cpu 5.3 s) / FAILED (1 classes: test_relate.Child) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 2199743833c0] [world c30dcdb9a4] (2026-11-26T20:50:09Z)
- `python3 plugin/tests/run.py test_relate -k Child` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 16 at a time; slowest: Child 3s; cpu 3.0 s) / OK [ran] [tree 2199743833c0] [world c30dcdb9a4] (2026-11-26T20:50:09Z)
- (step 1) `python3 plugin/tests/run.py test_relate` → exit 0 · Ran 20 tests in 20.9s (14 jobs, 16 at a time; slowest: Child 4s, Due 2s, Recall 1s; cpu 29.2 s) / OK [ran] [tree e2271ab69132] [world c30dcdb9a4] (2026-11-26T20:50:48Z)
- (ac 1) `python3 plugin/tests/run.py test_relate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T20:50:48Z [ran] [tree e2271ab69132] [world c30dcdb9a4] (2026-11-26T20:51:19Z)
- (audit edge) `self: read relate/_key/_ask_rank; the fixture's captures were the user's asks, ordered by a one-second created stamp; derived captures keep type order; a 1.1 s gap test pins it` → a capture gap of 1.1 s between T-0001 and T-0002 reproduced the reorder on the start tree (red) and holds on the fix (green); 8 of 8 full test_relate runs pass [tree e2271ab69132] (2026-11-26T20:51:19Z)
- (audit intent) `self: read relate/_key/_ask_rank; the fixture's captures were the user's asks, ordered by a one-second created stamp; derived captures keep type order; a 1.1 s gap test pins it` → the tests assert relate's reorder, not the ask-first order, so derived sources keep their meaning [tree e2271ab69132] (2026-11-26T20:51:19Z)
- (audit self) `self: read relate/_key/_ask_rank; the fixture's captures were the user's asks, ordered by a one-second created stamp; derived captures keep type order; a 1.1 s gap test pins it` → no findings [tree e2271ab69132] (2026-11-26T20:51:19Z)
## Log
- 2026-11-26T20:45:02Z created
- 2026-11-26T20:45:03Z focused
- 2026-11-26T20:45:03Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-26T20:51:22Z done
- 2026-11-26T20:51:26Z committed 51a775b58 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6231 [FIX M, active, 3 steps] Baseline red after T-6184: 11 classes still fail on trunk 542a38fa7 (ship refused 00:23)
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- T-4676 [PERFORMANCE M, done, 1 steps] PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate… — lesson: Before blaming a lane for a red cl…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- similar past tasks were M: consider --tier M
## Why not caught
none: the flake needs the seven captures to cross a second, which only a loaded machine does
## Files touched
- plugin/tests/test_relate.py
