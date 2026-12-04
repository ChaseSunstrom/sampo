---
id: T-6487
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T18:17:44Z
updated: 2026-11-25T18:19:44Z
asked: derived
base: 63a21105da42b5aeee3608999db68b98c7b955ff
base_tree: c05027bf3cea6a916568d45e8195fbc9196a7b2e
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T18:17:46Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# sampo run says why slots sit empty: a one-line tally of what holds the queue back (no scope, deps open, unplanned, L, waits on you, file overlap)
## Raw request
> sampo run says why slots sit empty: a one-line tally of what holds the queue back (no scope, deps open, unplanned, L, waits on you, file overlap)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an idle pool slot prints the queue's hold-back tally once per change — verify with `python3 plugin/tests/run.py test_parallel`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tally helper + print in the pool loop, test
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_parallel::HeldBack test_parallel::IntegrateThroughPilot` → exit 0 · Ran 5 tests in 18.2s (2 jobs, 16 at a time; slowest: IntegrateThroughPilot 1s, HeldBack 1s; cpu 17.8 s) / OK [ran] [tree 9b8d8970b673] [world c30dcdb9a4] (2026-11-25T18:18:42Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel` → exit 0 · Ran 50 tests in 33.4s (37 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 15s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 9s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 9s; cpu 68.5 s; waited 6 s of 33 s wall for a slot (17%), 27 s summed over jobs; left free slots to others: fair share 1 s of 33 s wall); 7 more green in the cache / OK [ran] [tree f663e86eef5b] [world c30dcdb9a4] (2026-11-25T18:19:31Z)
- (audit edge) `self: read the tally against _batch's free() order; test covers no scope, L, overlap, held, free` → an empty queue prints 'empty'; a tally that raises prints unreadable and never stops the run [tree f663e86eef5b] (2026-11-25T18:19:31Z)
- (audit intent) `self: read the tally against _batch's free() order; test covers no scope, L, overlap, held, free` → the user asked to watch the runner and fix bottlenecks; this names what starves it [tree f663e86eef5b] (2026-11-25T18:19:31Z)
- (audit self) `self: read the tally against _batch's free() order; test covers no scope, L, overlap, held, free` → no findings [tree f663e86eef5b] (2026-11-25T18:19:31Z)
## Log
- 2026-11-25T18:17:44Z created
- 2026-11-25T18:17:46Z focused
- 2026-11-25T18:17:46Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T18:19:34Z affected tests waived: affected set over the 1500 s limit; HeldBack and IntegrateThroughPilot ran green, the full check runs at the train
- 2026-11-25T18:19:37Z done
- 2026-11-25T18:19:44Z committed 3806ec0d0 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6360 [PERFORMANCE S, planned, 2 steps] Land trains of one: _overlap_split cuts the batch at its first overlapping lane, so every lane after it waits a train even when …
- T-5479 [PERFORMANCE S, done, 3 steps] Builders that run at once never share a file: the launcher holds back a lane whose scope… — lesson: a launcher that checks overlap …
- T-4938 [FIX M, done, 4 steps] Why are there 60 things that need merged (user 2026-11-17): 49 lanes 5-12 days old hold… — lesson: A finished-but-unaccepted lane is invisi…
- decision 2026-11-05: [costly] T-3177: don't merge the pool at cpu_count slots (2-run bench 28.2 s pooled vs 21.4 s unpooled: test jobs wait on subprocesses, so 16 slots …
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_parallel.py
- CHANGELOG.md
