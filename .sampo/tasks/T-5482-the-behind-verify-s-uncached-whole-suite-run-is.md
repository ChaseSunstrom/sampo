---
id: T-5482
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:29:22Z
updated: 2026-11-22T00:34:02Z
base: 1c8c6f3be0c004d18632a417e60c8e1b2a484496
base_tree: f2e5d05d0bcd82ab4f43de78f2ab5dbaa4eb83d7
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-22T00:29:45Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# The behind verify's uncached whole-suite run is due once a day (after 24 hours or 20…
## Raw request
> PERF!: the behind verify's uncached whole-suite run is due once a day (after 24 hours or 20 runs), not every 4 hours: cached runs cost 20 to 60 percent of an uncached one, and the 10 percent resample still runs each cached class now and then
> CONTEXT: the user, 2026-11-21: "tests are just constantly eating like 100% of the CPU, and they take forever, especially if I have multiple sessions going on like now, how can we fix this, immediately, and then continue making everything go faster" and "why are there even that many tests running, constantly, and taking forever?"
> CONTEXT: measured 2026-11-21 from run.py's run records (last 24 h): the behind verify ran the whole suite 7 times (918 wall-minutes, 61% of all test slot time); 4 of the 7 were uncached (about 13,000 tests, 2 to 4 hours each) because _pm_uncached_due makes a run uncached every 6 runs or after 4 hours, and a run takes 2 to 4 hours; the hourly tick's sampo lane land --merged starts its own full sampo check when no gate pass is on record for the trunk, queued behind the verify on the same code.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an uncached verify is due first, then after 20 runs or 24 hours, not 6 runs or 4 hours — verify with `python3 plugin/tests/run.py test_lanes -k uncached`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] UNCACHED_EVERY, UNCACHED_S = 20, 24 h in lanes.py; the cadence test says so
## Resume here
## Docs impact
CHANGELOG.md
## Verification evidence
- `python3 plugin/tests/run.py test_lanes -k uncached` → ✗ exit 1 · Ran 2 tests in 3.5s (2 jobs, 16 at a time; slowest: PostMergeVerify.test_a_clean_uncached_verify_records_a_full_pass 0s, PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day 0s; cpu 3.4 s) / FAILED (1 classes: test_lanes.PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day) (start tree + this task's tests) [ran] [tree 4e950e701356] [world c30dcdb9a4] (2026-11-22T00:30:15Z)
- `python3 plugin/tests/run.py test_lanes -k uncached` → ✗ exit 1 · Ran 2 tests in 1.5s (2 jobs, 16 at a time; slowest: PostMergeVerify.test_a_clean_uncached_verify_records_a_full_pass 0s, PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day 0s; cpu 1.1 s) / FAILED (1 classes: test_lanes.PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day) [ran] [tree 4e950e701356] [world c30dcdb9a4] (2026-11-22T00:30:15Z)
- `python3 plugin/tests/run.py test_lanes -k uncached` → ✗ exit 1 · Ran 2 tests in 7.7s (2 jobs, 16 at a time; slowest: PostMergeVerify.test_a_clean_uncached_verify_records_a_full_pass 1s, PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day 0s; cpu 5.3 s) / FAILED (1 classes: test_lanes.PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day) (start tree + this task's tests) [ran] [tree ee693b7f7baf] [world c30dcdb9a4] (2026-11-22T00:30:33Z)
- `python3 plugin/tests/run.py test_lanes -k uncached` → exit 0 · Ran 2 tests in 2.0s (2 jobs, 16 at a time; slowest: PostMergeVerify.test_a_clean_uncached_verify_records_a_full_pass 0s, PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day 0s; cpu 1.4 s) / OK [ran] [tree ee693b7f7baf] [world c30dcdb9a4] (2026-11-22T00:30:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k uncached` → exit 0 · Ran 2 tests in 1.7s (2 jobs, 16 at a time; slowest: PostMergeVerify.test_a_clean_uncached_verify_records_a_full_pass 0s, PostMergeVerify.test_an_uncached_verify_is_due_first_then_every_twentieth_or_a_day 0s; cpu 1.3 s) / OK [ran] [tree eeba2723111c] [world c30dcdb9a4] (2026-11-22T00:33:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.PostMergeVerify` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ; cpu 3.4 s); 39 more green in the cache / OK [ran] [tree eeba2723111c] [world c30dcdb9a4] (2026-11-22T00:33:43Z)
- (audit self) `self: the cadence counter and clock are unchanged, only the bounds; ship still records full passes from the daily uncached run and runs its own when none matches; the 10 percent resample keeps cached classes checked` → no findings [tree eeba2723111c] (2026-11-22T00:33:43Z)
## Log
- 2026-11-22T00:29:22Z created
- 2026-11-22T00:29:37Z set tier=S
- 2026-11-22T00:29:43Z planned: it has criteria and steps
- 2026-11-22T00:29:45Z focused
- 2026-11-22T00:29:45Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-22T00:33:51Z affected tests waived: two constants and their cadence test; PostMergeVerify (39 tests) ran green
- 2026-11-22T00:33:55Z done
- 2026-11-22T00:34:02Z committed 3b43bdb22 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4676 [PERFORMANCE M, done, 1 steps] PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate… — lesson: Before blaming a lane for a red cl…
- T-5368 [PERFORMANCE M, active, 3 steps] PERF: a land's closes take seconds, not up to 50 minutes each (T-3137, the user's ask…
- T-5411 [PERFORMANCE M, done, 1 steps] PERFORMANCE: small tasks take hours from start to landed in kith (the user, 2026-11-20:… — lesson: A session follows the next step …
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar past tasks were M: consider --tier M
## Measurements
uncached whole-suite verifies a day: 4 of 7 (2026-11-21, 13,000 tests and 2-4 h each) → at most 1 (after 24 h or 20 runs)
## Lessons
- A safety cadence set in hours must be read against how long the run itself takes: every 4 hours on a 2-4 hour run meant every other run
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
