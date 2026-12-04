---
id: T-6496
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_parallel.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-25T18:47:56Z
updated: 2026-11-25T19:01:01Z
asked: derived
base: 39f7aa73c5a2af9b6fb34cab0b6c785bae81ef0d
base_tree: c2158bd21c9fbe23ba629ca7e16785a0fae44e7f
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T18:47:59Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_parallel.py, CHANGELOG.md]
ptier: small
ptier_why: claimed S
verified: strong
---
# sampo run's pilot hand-off still refused: the gate reads finished_lanes' 60 s cache, written before the run stamped builder_returned, so the lane reads 'not awaiting a merge'
## Raw request
> sampo run's pilot hand-off still refused: the gate reads finished_lanes' 60 s cache, written before the run stamped builder_returned, so the lane reads 'not awaiting a merge'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a run lane whose finished state was cached before its return stamp passes the gate — verify with `python3 plugin/tests/run.py test_parallel`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] gate reads awaiting_merge fresh; test with a warm cache
## Resume here
<!-- auto -->
- 2026-11-25T19:00:03Z step 1/1: gate reads awaiting_merge fresh; test with a warm cache
- git: foreman/build; 3 uncommitted: CHANGELOG.md, plugin/lib/sampo/lanepilot.py, plugin/tests/test_parallel.py
- touched since last checkpoint: plugin/tests/test_parallel.py, plugin/lib/sampo/lanepilot.py, CHANGELOG.md
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_parallel::IntegrateThroughPilot` → exit 0 · Ran 5 tests in 22.2s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 18.8 s) / OK [ran] [tree 7b2d4bad9007] [world c30dcdb9a4] (2026-11-25T18:48:32Z)
- (step 1) `python3 plugin/tests/run.py test_parallel::IntegrateThroughPilot` → exit 0 · Ran 5 tests in 27.0s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 19.2 s) / OK [ran] [tree f92713cb2aad] [world c30dcdb9a4] (2026-11-25T18:49:25Z)
- (step 1) `python3 plugin/tests/run.py test_parallel::IntegrateThroughPilot` → ✗ exit 1 · Ran 5 tests in 17.2s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 13.0 s) / FAILED (1 classes: test_parallel.IntegrateThroughPilot) [ran] [tree 93c94d4ca7aa] [world c30dcdb9a4] (2026-11-25T18:50:02Z)
- (step 1) `python3 plugin/tests/run.py test_parallel::IntegrateThroughPilot` → exit 0 · Ran 5 tests in 23.2s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 19.4 s) / OK [ran] [tree c1161000c78c] [world c30dcdb9a4] (2026-11-25T18:50:29Z)
- (step 1) `python3 plugin/tests/run.py test_parallel::IntegrateThroughPilot` → ✗ exit 1 · Ran 5 tests in 19.1s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 13.5 s) / FAILED (1 classes: test_parallel.IntegrateThroughPilot) [ran] [tree d89b950ac589] [world c30dcdb9a4] (2026-11-25T18:51:13Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_lanepilot` → ✗ exit 1 · Ran 370 tests in 425.2s (277 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 10s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 10s; cpu 375.5 s; waited 391 s of 425 s wall for a slot (92%), 4177 s summed over jobs); 103 more green in the cache / FAILED (2 classes: test_lanepilot.PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs, test_lanepilot.PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run) [ran] [tree 6440e8134e77] [world c30dcdb9a4] (2026-11-25T18:58:33Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel` → exit 0 · Ran 4 tests in 16.1s (4 jobs, 16 at a time; slowest: Collisions 1s, CaptureAndIntake 1s, MineByProject 0s; cpu 14.7 s); 54 more green in the cache / OK [ran] [tree 6440e8134e77] [world c30dcdb9a4] (2026-11-25T18:59:42Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_lanepilot` → ✗ exit 1 · Ran 26 tests in 31.6s (26 jobs, 16 at a time; slowest: LowOnly 2s, PilotHaiku.test_the_result_names_the_model_and_the_model_that_answered_each_lens 2s, PilotHaiku.test_an_unparsed_haiku_reply_that_the_retry_answers_is_not_escalated 2s; cpu 45.2 s; left free slots to others: fair share 2 s of 32 s wall); 447 more green in the cache / FAILED (2 classes: test_lanepilot.PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run, test_lanepilot.PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs) [ran] [tree 6440e8134e77] [world c30dcdb9a4] (2026-11-25T18:59:42Z)
- (step 1) `python3 plugin/tests/run.py test_parallel` → exit 0 · Ran 15 tests in 28.4s (5 jobs, 16 at a time; slowest: IntegrateHolds 5s, Collisions 1s, CaptureAndIntake 1s; cpu 24.6 s); 43 more green in the cache / OK [ran] [tree 6440e8134e77] [world c30dcdb9a4] (2026-11-25T19:00:33Z)
- (audit edge) `self: red reproduced with the cache warmed before the commit (as the run's loop does), green with the gate reading fresh; T-5067 accepted by the real pilot once the cache aged out` → fresh costs one worktree list per pilot gate, once per lane, not a hot path [tree 6440e8134e77] (2026-11-25T19:00:44Z)
- (audit adversary) `self: red reproduced with the cache warmed before the commit (as the run's loop does), green with the gate reading fresh; T-5067 accepted by the real pilot once the cache aged out` → fresh only drops the cache; every other gate check unchanged [tree 6440e8134e77] (2026-11-25T19:00:44Z)
- (audit self) `self: red reproduced with the cache warmed before the commit (as the run's loop does), green with the gate reading fresh; T-5067 accepted by the real pilot once the cache aged out` → no findings [tree 6440e8134e77] (2026-11-25T19:00:44Z)
## Log
- 2026-11-25T18:47:56Z created
- 2026-11-25T18:47:59Z focused
- 2026-11-25T18:47:59Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T19:00:34Z test_lanepilot: only PilotHaiku busy-lock/busy-ledger red, the same two were red before this change (T-6480's affected run), tracked under T-6482
- 2026-11-25T19:00:49Z affected tests waived: over the 1500 s limit; test_parallel green, test_lanepilot red only in the pre-existing PilotHaiku pair (T-6482)
- 2026-11-25T19:00:53Z done
- 2026-11-25T19:01:01Z committed 50a0ae3ba (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6490 [FIX S, done, 1 steps] sampo run's lane-pilot hand-off is refused for every lane: the pilot's gate wants builder_returned, which only the SubagentStop hook stamps…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6226 [PERFORMANCE S, done, 2 steps] Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round… — lesson: A retry must spend itself before…
- decision 2026-11-25: T-6303 resume runs on Haiku, not the routed Sonnet
- similar finished tasks took 1–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Files touched
- plugin/tests/test_parallel.py
- plugin/lib/sampo/lanepilot.py
- CHANGELOG.md
