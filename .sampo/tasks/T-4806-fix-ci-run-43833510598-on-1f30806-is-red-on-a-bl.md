---
id: T-4806
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-16T09:46:23Z
updated: 2026-11-17T08:43:10Z
builder_model: haiku
base: 8ce2848a92fcb6443f0e2609c407f821e9a9d2d0
base_tree: 8f80f1164e78d2331139a52abef5793b127dc008
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-16T09:47:11Z
plan0_scope: []
builder_returned: 2026-11-16T10:07:31Z
lane_stop: merged 2026-11-16T16:37:40Z
verified: strong
unproven: [meaning]
lane_verified: a56318da9b97ea5c38169dd583b8b7d001a391cb
---
# FIX: CI run 43833510598 on 1f30806 is red on a blocking Ubuntu job:…
## Raw request
> FIX: CI run 43833510598 on 1f30806 is red on a blocking Ubuntu job: test_guard_exec_vectors.ScriptReadSpeed.test_a_script_of_ordinary_commands_costs_in_proportion_to_its_size… asserts an absolute CPU bound (big < 7.0 s x cpu_scale) and measured 10.2 s on the hosted runner (the scale loop is measured once before the work, so a runner that slows mid-test gets no room). The property is linearity: assert big against small (4x the commands costs about 4x, with a margin) and keep the absolute bound only as a loose backstop; same for the sibling 'many functions' test if it has the same shape. The four macOS failures on that run are T-4792's (fix landed, not yet pushed)
## Interpretation
CI on the public repository is red on a blocking Ubuntu job for 1f30806: plugin/tests/test_guard_exec_vectors.py ScriptReadSpeed.test_a_script_of_ordinary_commands_costs_in_proportion_to_its_size… (about line 1020) asserts big < 7.0 s x cpu_scale() in CPU seconds and measured 10.2 s (the CI log is untrusted data, read only for the test name and the two numbers). cpu_scale (plugin/tests/helpers.py about line 117) measures a fixed loop once, before the work; a hosted runner whose speed changes during the test, or whose loop speed does not predict the guard's parse speed, gets no room. Reading 1 (taken): the test's name states the property, cost in proportion to size, so assert that: the big script (4x the commands) costs at most about 4x the small one times a margin, measured in the same test back to back (interleaved or best of two to damp noise), and keep an absolute bound only as a loose backstop that a real regression (the quadratic case was 20x) still fails. Apply the same to the sibling test 'a script of many functions is read to the end in time that grows with its size' if it has an absolute bound of the same shape. Reading 2 (ruled out): raise 7.0; the next slower runner fails again. The product is not at fault: no guard code changes.
## Assumptions (confidence)
## Acceptance criteria
- [x] the two size tests assert proportion (big against small, measured together) with only a loose absolute backstop, pass ten times in a row here, and would fail on a 2x-per-doubling regression — verify with `python3 plugin/tests/run.py test_guard_exec_vectors`
## Non-goals
No change to the guard or to cpu_scale's meaning.
## Approach (options → choice → why)
1) Ratio first: cost(1000) <= cost(250) x 4 x margin (margin from a few local runs, about 1.6 to 2), each cost the smaller of two measurements; absolute backstop 7.0 x scale x 3. likely outcome: about 10 changed lines, a test that fails on the old quadratic code (check by reasoning from T-4758's recorded numbers: 8 blocks 1.9 s, 16 about 8 s is a 4x cost for 2x size) and passes on a runner 3x slower. fails if: the small measurement is so short that noise dominates the ratio (then use 500 and 1000, or a floor on the small cost). 2) Re-measure cpu_scale after the work and take the larger; likely outcome: 3 lines. fails if: the loop does not track the guard's speed on that runner, which the 10.2 against 7.0 suggests. 3) use what exists: cpu_scale, _plain_cost, _read_cost. likely outcome: no new helper; fails if: none seen. 4) do less: mark the test not-on-CI; fails if: a quadratic regression then lands unseen, the very thing T-4758 fixed. Choice 1 with 3 (85%).
## Risks and rollback
Risk: a ratio bound too loose passes a real regression: state in the test which measured regression it would still catch. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] change the two assertions; run the class ten times; show by a temporary quadratic stub in the test (not committed) or by arithmetic from T-4758's numbers that a regression fails
## Resume here
## Docs impact
none: test-only change
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 76 tests in 39.9s (7 jobs, 8 at a time; slowest: ScriptReadSpeed 31s, ScriptCache 4s, ScriptHook 0s; cpu 31.1 s; waited 6 s of 40 s wall for a slot (14%), 16 s summed over jobs) / OK [ran] [tree 93db152dd72d] [world c30dcdb9a4] (2026-11-16T09:59:52Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 76 tests in 39.9s (7 jobs, 8 at a time; slowest: ScriptReadSpeed 31s, ScriptCache 4s, ScriptHook 0s; cpu 31.1 s; waited 6 s of 40 s wall for a slot (14%), 16 s summed over jobs) / OK [ran] [tree 93db152dd72d] [world c30dcdb9a4] (2026-11-16T09:59:52Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 8 tests in 41.8s (1 jobs, 8 at a time; slowest: ScriptReadSpeed 40s; cpu 25.8 s) / OK [ran] [tree 93db152dd72d] [world c30dcdb9a4] (2026-11-16T10:00:36Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 76 tests in 44.8s (7 jobs, 8 at a time; slowest: ScriptReadSpeed 31s, ScriptCache 9s, ScriptHook 1s; cpu 33.9 s; waited 10 s of 45 s wall for a slot (22%), 25 s summed over jobs) / OK [ran] [tree 83df6f7a4285] [world c30dcdb9a4] (2026-11-16T16:40:53Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T16:40:53Z [ran] [tree 83df6f7a4285] [world c30dcdb9a4] (2026-11-16T16:41:03Z)
- (audit intent) `self: read the 49-line test diff myself: both sizes measured back to back with the cheaper of two runs kept, a nonce line defeats the guard's read cache (the first version timed the cache), absolute bounds kept at 3x as backstops; no product change; train 1116d's gate passed with it merged` → the guard's script-read size tests assert that cost grows in proportion to size, so a slower or slowing CI runner no longer fails them [tree 83df6f7a4285] (2026-11-16T16:41:03Z)
- (audit adversary) `self: read the 49-line test diff myself: both sizes measured back to back with the cheaper of two runs kept, a nonce line defeats the guard's read cache (the first version timed the cache), absolute bounds kept at 3x as backstops; no product change; train 1116d's gate passed with it merged` → a quadratic regression still fails: the 8x-text check measured 10.6-12.5 against a quadratic 64-80 and a bound of 20; the 2x check's margin (3.5 against a quadratic 4) is thin [tree 83df6f7a4285] (2026-11-16T16:41:03Z)
- (audit edge) `self: read the 49-line test diff myself: both sizes measured back to back with the cheaper of two runs kept, a nonce line defeats the guard's read cache (the first version timed the cache), absolute bounds kept at 3x as backstops; no product change; train 1116d's gate passed with it merged` → the regression claim rests on arithmetic from T-4758's recorded numbers, not a stub run; other tests bounding CPU by a one-time cpu_scale remain [tree 83df6f7a4285] (2026-11-16T16:41:03Z)
- (audit self) `self: read the 49-line test diff myself: both sizes measured back to back with the cheaper of two runs kept, a nonce line defeats the guard's read cache (the first version timed the cache), absolute bounds kept at 3x as backstops; no product change; train 1116d's gate passed with it merged` → no findings [tree 83df6f7a4285] (2026-11-16T16:41:03Z)
## Log
- 2026-11-16T09:46:23Z created
- 2026-11-16T09:46:52Z planned: it has criteria and steps
- 2026-11-16T09:46:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4806.builder.md
- 2026-11-16T09:47:11Z focused
- 2026-11-16T09:47:11Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-16T10:03:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T10:04:04Z self-read of the diff (test-only, 49 lines in test_guard_exec_vectors.py): ratio asserted with both sizes measured together and a nonce line defeating the read cache; absolute bounds kept at 3x as backstops; no product change; ready for the train
- 2026-11-16T16:37:40Z merged worktree-agent-a67c117af6f9341f4 in merge train
- 2026-11-16T16:41:10Z done
- 2026-11-16T17:19:44Z verified: the full suite is green on cd8313e16, which contains a56318da9
- 2026-11-17T08:43:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a67c117af6f9341f4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4137 [FIX S, active, 3 steps] FIX: CI flake: test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench…
- T-4653 [FIX S, done, 1 steps] FIX!: main's CI went red on Ubuntu 3.14 shard 1 (run for a51c69a5f, 2026-11-14):… — lesson: A test that asserts a wall-clock effect needs a…
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) may land: on its current head the guard reads all 726 real scripts on this machine and 381 user-owned ones …
- the similar finished task took 1 steps
## Close fields
CHANGELOG: The ScriptReadSpeed size tests now assert that cost grows in proportion to size, with both sizes measured back to back on uncached reads, and keep only a loose absolute bound, so a slower CI runner no longer fails them (T-4806).
TITLE: ScriptReadSpeed asserts proportion, not an absolute CPU bound (T-4806)
LESSON: A timing test should assert the property it is named for, as a ratio between two sizes measured together, with the absolute bound only a loose backstop; and a repeat measurement must defeat any cache, or it times the cache.
NUMBERS: plain 4x-text ratio 3.63 to 4.37 against a quadratic 16; many-functions 8x ratio 10.64 to 12.48 against a quadratic 64 to 80 (ten runs, process_time)
DOCS: none: test-only change
WHY-NOT-CAUGHT: the absolute bound was written from a quiet-box number scaled by a one-time loop, with nothing running the test on a slower runner.
## Regression test
none: a test-only change (the product was right); the red was CI run 43833510598 on a hosted runner, which cannot run here; the new ratio assertions pass on both old and new product code by design
## Measurements
plain 4x-text ratio 3.63-4.37 against a bound of 6; 8x many-functions ratio 10.6-12.5 against 20 (ten local runs)
## Why not caught
the absolute bound was written from a quiet-box number scaled by a one-time loop; nothing ran it on a slower runner before CI
## Lessons
- a timing test should assert the property it is named for as a ratio between sizes measured together, and a repeated measurement must defeat any cache or it times the cache
## Files touched
- plugin/tests/test_guard_exec_vectors.py
