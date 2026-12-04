---
id: T-4990
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T17:38:01Z
updated: 2026-11-18T18:37:10Z
base: 37724fe812bfb4322641d98138695e29f408087d
base_tree: 5f7e2d8a0db7106352790f8f944ec247eb991096
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-18T17:38:04Z
plan0_scope: []
verified: strong
---
# ScriptScale's timing tests turn every red gate redder under load: compare interleaved pairs, not two best-of-3 runs taken apart
## Raw request
> ScriptScale's timing tests turn every red gate redder under load: compare interleaved pairs, not two best-of-3 runs taken apart
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_guard_script_scale passes repeatedly on a loaded machine — verify with `python3 plugin/tests/run.py test_guard_script_scale`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] pair the 900- and 1800-line reads (and the prefix reads) and assert on the median ratio; prove the old shape flakes
## Resume here
## Docs impact
none: test-only change
## Verification evidence
- `cd plugin/tests && for i in 1 2 3 4 5 6; do python3 -m unittest -q test_guard_script_scale 2>&1 | tail -3 || exit 1; done` → ✗ exit 1 · Ran 11 tests in 17.429s / FAILED (failures=1) (start tree + this task's tests) [ran] [tree bac72e8f1f1f] [world c30dcdb9a4] (2026-11-18T17:41:32Z)
- `cd plugin/tests && for i in 1 2 3 4 5 6; do python3 -m unittest -q test_guard_script_scale 2>&1 | tail -3 || exit 1; done` → exit 0 · Ran 11 tests in 12.389s / OK [ran] [tree bac72e8f1f1f] [world c30dcdb9a4] (2026-11-18T17:41:32Z)
- (step 1) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · ×3 runs: median 17.610s, spread ±3.701s (21%), min 2.819s, max 21.310s · Ran 11 tests in 16.6s (1 jobs, 8 at a time; slowest: ScriptScale 11s; cpu 13.7 s) / OK [ran] [tree bac72e8f1f1f] [world c30dcdb9a4] (2026-11-18T17:42:21Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 8 at a time; slowest: ; cpu 2.5 s); 11 more green in the cache / OK [ran] [tree bac72e8f1f1f] [world c30dcdb9a4] (2026-11-18T17:42:26Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_scale` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T17:42:26Z [ran] [tree bac72e8f1f1f] [world c30dcdb9a4] (2026-11-18T17:42:54Z)
- (audit edge) `self: the three timing tests now read their texts back to back per round (median of 5) or retry the long read up to five times; ran the class 4x at load 19-24 plus 3 repeats, all green, where the old shape failed 1 in 3; each assertion keeps its bound (ratio < 3, prefix slack 50 ms, 80% of the hard budget), so a real quadratic read or a budget breach still fails` → on an idle machine the long read passes on the first try (about 1 s), so the class costs no more there [tree bac72e8f1f1f] (2026-11-18T17:42:54Z)
- (audit adversary) `self: the three timing tests now read their texts back to back per round (median of 5) or retry the long read up to five times; ran the class 4x at load 19-24 plus 3 repeats, all green, where the old shape failed 1 in 3; each assertion keeps its bound (ratio < 3, prefix slack 50 ms, 80% of the hard budget), so a real quadratic read or a budget breach still fails` → the guard's code is unchanged; a regression that makes reads superlinear moves every pair's ratio, so the median still catches it (the retry only forgives load, each read must still find nothing on the clean script) [tree bac72e8f1f1f] (2026-11-18T17:42:54Z)
- (audit self) `self: the three timing tests now read their texts back to back per round (median of 5) or retry the long read up to five times; ran the class 4x at load 19-24 plus 3 repeats, all green, where the old shape failed 1 in 3; each assertion keeps its bound (ratio < 3, prefix slack 50 ms, 80% of the hard budget), so a real quadratic read or a budget breach still fails` → no findings [tree bac72e8f1f1f] (2026-11-18T17:42:54Z)
## Log
- 2026-11-18T17:38:01Z created
- 2026-11-18T17:38:04Z focused
- 2026-11-18T17:38:04Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-18T17:42:59Z done
- 2026-11-18T17:43:04Z committed aa5e6b39f (1 file)
- 2026-11-18T17:43:58Z guard authorization added: publish
- 2026-11-18T18:37:10Z publish grant used by fm ship
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3629 [FIX M, done, 2 steps] Timing tests go red under load and cost merge trains their lanes:… — lesson: A planted slowdown for a ratio rule has to scale with what it …
- T-4806 [FIX S, done, 1 steps] FIX: CI run 43833510598 on 1f30806 is red on a blocking Ubuntu job:… — lesson: a timing test should assert the property it is named for as …
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
## Measurements
ScriptScale under load: 1 of 3 runs red → 0 of 7 (load 17-24)
## Lessons
- A timing test compares reads taken back to back, never two best-ofs taken apart: a load swing between them reads as a superlinear cost
## Files touched
- plugin/tests/test_guard_script_scale.py
