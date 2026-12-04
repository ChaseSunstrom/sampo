---
id: T-5792
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T09:22:14Z
updated: 2026-11-22T09:24:52Z
base: db50f6c964e8220cf656075759af0d6ee42c1e53
base_tree: f8ac730a45870b06a1e399badc8e33b87c8603b7
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T09:22:19Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# A close's criteria runs take test slots at priority from the main checkout: land closes waited up to 73% of their verify wall for a slot behind builders (T-5549's close: verify 369 s of 420 s)
## Raw request
> A close's criteria runs take test slots at priority from the main checkout: land closes waited up to 73% of their verify wall for a slot behind builders (T-5549's close: verify 369 s of 420 s)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task finish from the main checkout runs each criterion command with the slot-priority switch set, and from a lane without it — verify with `python3 plugin/tests/run.py test_finish_reuse -k priority`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: a criterion command that records the slot-priority env; finish from the main checkout sees 1
2. [x] Pass priority=not p.lane at the finish's criterion run
## Resume here
<!-- auto -->
- 2026-11-22T09:23:19Z step 1/2: Red test: a criterion command that records the slot-priority env; finish from the main checkout sees 1
- git: foreman/build; 2 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_finish_reuse.py
- touched since last checkpoint: plugin/tests/test_finish_reuse.py
## Docs impact
none: an internal run argument
## Verification evidence
- `python3 plugin/tests/run.py test_finish_reuse -k priority` → ✗ exit 1 · Ran 1 tests in 12.3s (1 jobs, 16 at a time; slowest: FinishPriority 2s; cpu 5.8 s) / FAILED (1 classes: test_finish_reuse.FinishPriority) (start tree + this task's tests) [ran] [tree 998d5a9353e4] [world c30dcdb9a4] (2026-11-22T09:23:19Z)
- `python3 plugin/tests/run.py test_finish_reuse -k priority` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 16 at a time; slowest: FinishPriority 1s; cpu 1.7 s) / OK [ran] [tree 998d5a9353e4] [world c30dcdb9a4] (2026-11-22T09:23:19Z)
- (step 1) `python3 plugin/tests/run.py test_finish_reuse` → exit 0 · Ran 4 tests in 22.1s (2 jobs, 16 at a time; slowest: FinishReuse 5s, FinishPriority 1s; cpu 14.0 s) / OK [ran] [tree 998d5a9353e4] [world c30dcdb9a4] (2026-11-22T09:23:54Z)
- (ac 1) `python3 plugin/tests/run.py test_finish_reuse -k priority` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T09:23:19Z [ran] [tree 998d5a9353e4] [world c30dcdb9a4] (2026-11-22T09:24:01Z)
- (step 2) `python3 plugin/tests/run.py test_finish_reuse -k priority` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T09:23:19Z [ran] [tree 998d5a9353e4] [world c30dcdb9a4] (2026-11-22T09:24:01Z)
- (audit intent) `lead self-review of a one-line change and its test` → a main-checkout close's criteria runs take slot priority; lane runs unchanged (priority=not p.lane) [tree 998d5a9353e4] (2026-11-22T09:24:01Z)
- (audit edge) `lead self-review of a one-line change and its test` → an explicit SAMPO_SLOT_PRIORITY=0 still opts out (run_command keeps it); the post-merge verify keeps low [tree 998d5a9353e4] (2026-11-22T09:24:01Z)
- (audit maintainer) `lead self-review of a one-line change and its test` → one argument at the one call site, with the measured why [tree 998d5a9353e4] (2026-11-22T09:24:01Z)
- (audit self) `lead self-review of a one-line change and its test` → no findings [tree 998d5a9353e4] (2026-11-22T09:24:01Z)
- (audit intent) `lead self-review of a one-line change and its test` → a main-checkout close's criteria runs take slot priority; lane runs unchanged (priority=not p.lane) [tree 9e85101ee164] (2026-11-22T09:24:31Z)
- (audit edge) `lead self-review of a one-line change and its test` → an explicit SAMPO_SLOT_PRIORITY=0 still opts out (run_command keeps it); the post-merge verify keeps low [tree 9e85101ee164] (2026-11-22T09:24:31Z)
- (audit maintainer) `lead self-review of a one-line change and its test` → one argument at the one call site, with the measured why [tree 9e85101ee164] (2026-11-22T09:24:31Z)
- (audit self) `lead self-review of a one-line change and its test` → no findings [tree 9e85101ee164] (2026-11-22T09:24:31Z)
## Log
- 2026-11-22T09:22:14Z created
- 2026-11-22T09:22:19Z focused
- 2026-11-22T09:22:19Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T09:24:41Z affected tests waived: a one-argument change at cli.py's close verify; cli.py links 246 test files, which the next train's full gate runs; its own test module ran green
- 2026-11-22T09:24:45Z done
- 2026-11-22T09:24:52Z committed 4ca159219 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5411 [PERFORMANCE M, done, 1 steps] PERFORMANCE: small tasks take hours from start to landed in kith (the user, 2026-11-20:… — lesson: A session follows the next step …
- T-3614 [PERFORMANCE M, done, 4 steps] PERFORMANCE (merge latency, user 2026-11-06: why is merging so slow): the merge train's… — lesson: A shared pool with no waiting or…
- T-5483 [PERFORMANCE S, done, 1 steps] Sampo lane land --merged never starts a whole suite of its own in a live project: it… — lesson: Inside a sampo process SAMPO_X is r…
- decision 2026-11-05: Hold main-checkout test runs and closes after T-3151's close until the queued merges (T-3087, T-3108, then T-3053's chain) land
- similar finished tasks took 1–4 steps
## Measurements
before: T-5549's land close spent 369 s of 420 s in verify, with runs waiting 65-73% of their wall for a slot; after: read from the next land's Close steps lines
## Files touched
- plugin/tests/test_finish_reuse.py
- plugin/lib/sampo/cli.py
