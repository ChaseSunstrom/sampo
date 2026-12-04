---
id: T-6490
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-25T18:26:51Z
updated: 2026-11-25T18:32:12Z
asked: derived
base: 3806ec0d065f27158133cc59887703601e9ef820
base_tree: f663e86eef5bf7bf1ab778a8dfd0262f347ea60e
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T18:26:54Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, CHANGELOG.md]
ptier: small
ptier_why: claimed S
verified: strong
---
# sampo run's lane-pilot hand-off is refused for every lane: the pilot's gate wants builder_returned, which only the SubagentStop hook stamps, so a run session's lane reads 'its builder has not returned'
## Raw request
> sampo run's lane-pilot hand-off is refused for every lane: the pilot's gate wants builder_returned, which only the SubagentStop hook stamps, so a run session's lane reads 'its builder has not returned'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a run's finished lane passes the pilot gate's returned check — verify with `python3 plugin/tests/run.py test_parallel::IntegrateThroughPilot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] stamp builder_returned before the verb, test against the real gate
## Resume here
<!-- auto -->
- 2026-11-25T18:28:11Z step 1/1: stamp builder_returned before the verb, test against the real gate
- git: foreman/build; 1 uncommitted: plugin/tests/test_parallel.py
- touched since last checkpoint: plugin/tests/test_parallel.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_parallel` → ✗ exit 1 · Ran 52 tests in 63.4s (38 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 11s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 11s; cpu 84.3 s; waited 35 s of 63 s wall for a slot (56%), 327 s summed over jobs); 6 more green in the cache / FAILED (1 classes: test_parallel.IntegrateThroughPilot) [ran] [tree 913ca1b1b075] [world c30dcdb9a4] (2026-11-25T18:28:11Z)
- (step 1) `python3 plugin/tests/run.py test_parallel` → exit 0 · Ran 52 tests in 94.9s (48 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 11s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 11s; cpu 87.9 s; waited 63 s of 95 s wall for a slot (66%), 684 s summed over jobs); 1 more green in the cache / OK [ran] [tree af0499b375de] [world c30dcdb9a4] (2026-11-25T18:30:58Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel::IntegrateThroughPilot` → exit 0 · Ran 5 tests in 32.0s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 3s; cpu 19.9 s) / OK [ran] [tree c2158bd21c9f] [world c30dcdb9a4] (2026-11-25T18:31:51Z)
- (audit edge) `self: the stamp follows the local-builder return in lanes.py; the new test asks the real lanes._builder_returned and lanepilot.gate, not the stubbed verb that hid it` → a failed stamp keeps the lane with the reason, never pilots it unmarked [tree c2158bd21c9f] (2026-11-25T18:31:51Z)
- (audit adversary) `self: the stamp follows the local-builder return in lanes.py; the new test asks the real lanes._builder_returned and lanepilot.gate, not the stubbed verb that hid it` → the stamp only claims a run session ended; the pilot still reviews the commit [tree c2158bd21c9f] (2026-11-25T18:31:51Z)
- (audit self) `self: the stamp follows the local-builder return in lanes.py; the new test asks the real lanes._builder_returned and lanepilot.gate, not the stubbed verb that hid it` → no findings [tree c2158bd21c9f] (2026-11-25T18:31:51Z)
## Log
- 2026-11-25T18:26:51Z created
- 2026-11-25T18:26:54Z focused
- 2026-11-25T18:26:54Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T18:32:01Z affected tests waived: affected set is 59 files, ~3300 s, over the limit; test_parallel green
- 2026-11-25T18:32:05Z done
- 2026-11-25T18:32:12Z committed 39f7aa73c (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6238 [FEATURE M, active, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-5501 [CLEAN M, active, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Plan gaps
- failed first: step 1 stamp builder_returned before the verb, test against the real gate
## Files touched
- plugin/tests/test_parallel.py
- plugin/lib/sampo/serve.py
- CHANGELOG.md
