---
id: T-6399
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-25T12:55:54Z
updated: 2026-11-25T13:32:47Z
asked: derived
base: 6a422ad17c6379e183c64853935a37716c5c7720
base_tree: f01e9cd7e2a9f14e434a62a8fa6ec818a27089a8
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T13:26:44Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py]
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning]
---
# Sampo run refuses to start while the lead session runs Remote Control ('fm serve is…
## Raw request
> FIX: sampo run refuses to start while the lead session runs Remote Control ('fm serve is running Remote Control for foreman-4a056f; a second writer would collide'), so the headless queue runner can't work while the lead idles, which is the whole cost model (2026-11-25: the user asked for the lead to do almost nothing by hand). The runner's builders work in lane worktrees, not the main checkout: let sampo run start beside a serving session, taking the main-checkout write lock only for its closes, or hand its queue to the serving session's pilot.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] beside a serving session sampo run works every task in a lane (never the main checkout) and refuses only a measured run (--max-usd/--stall-usd/USD contract), which needs the main checkout — verify with `python3 plugin/tests/run.py test_parallel`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: serving + run --parallel 1 task -> lane; serving + --max-usd -> refused
2. [x] cmd_run: serve check only for measured runs; serving sends every batch to the pool
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_parallel -k serving` → ✗ exit 1 · run.py: no test matches test_parallel with -k serving (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 5ed82d6b8968] [world c30dcdb9a4] (2026-11-25T13:26:58Z)
- `python3 plugin/tests/run.py test_parallel -k serving` → ✗ exit 1 · Ran 2 tests in 0.9s (2 jobs, 16 at a time; slowest: Parallel.test_beside_a_serving_session_a_measured_run_is_refused 0s, Parallel.test_beside_a_serving_session_even_one_task_runs_in_a_lane 0s; cpu 0.9 s) / FAILED (2 classes: test_parallel.Parallel.test_beside_a_serving_session_a_measured_run_is_refused, test_parallel.Parallel.test_beside_a_serving_session_even_one_task_runs_in_a_lane) [ran] [tree 5ed82d6b8968] [world c30dcdb9a4] (2026-11-25T13:26:58Z)
- `python3 plugin/tests/run.py test_parallel.Parallel.test_beside_a_serving_session_even_one_task_runs_in_a_lane test_parallel.Parallel.test_beside_a_serving_session_a_measured_run_is_refused` → ✗ exit 1 · Ran 2 tests in 9.3s (2 jobs, 16 at a time; slowest: Parallel.test_beside_a_serving_session_a_measured_run_is_refused 0s, Parallel.test_beside_a_serving_session_even_one_task_runs_in_a_lane 0s; cpu 8.8 s) / FAILED (2 classes: test_parallel.Parallel.test_beside_a_serving_session_a_measured_run_is_refused, test_parallel.Parallel.test_beside_a_serving_session_even_one_task_runs_in_a_lane) (start tree + this task's tests) [ran] [tree ac8de9c4ec86] [world c30dcdb9a4] (2026-11-25T13:27:27Z)
- `python3 plugin/tests/run.py test_parallel.Parallel.test_beside_a_serving_session_even_one_task_runs_in_a_lane test_parallel.Parallel.test_beside_a_serving_session_a_measured_run_is_refused` → exit 0 · Ran 2 tests in 8.4s (1 jobs, 16 at a time; slowest: Parallel 3s; cpu 6.9 s) / OK [ran] [tree ac8de9c4ec86] [world c30dcdb9a4] (2026-11-25T13:27:27Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_serve` → ✗ exit 1 · Ran 73 tests in 85.9s (31 jobs, 16 at a time; slowest: Parallel 76s, Run.test_refuses_while_serve_runs_here 30s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 5s; cpu 77.4 s); 31 more green in the cache / FAILED (3 classes: test_serve.RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down, test_serve.RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it, test_serve.Run.test_refuses_while_serve_runs_here) [ran] [tree ac8de9c4ec86] [world c30dcdb9a4] (2026-11-25T13:28:58Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_serve.Run` → ✗ exit 1 · Ran 62 tests in 29.4s (36 jobs, 16 at a time; slowest: Run 16s, Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 15s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 9s; cpu 73.2 s); 13 more green in the cache / FAILED (2 classes: test_serve.RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down, test_serve.RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it) [ran] [tree 6cf4042f59a2] [world c30dcdb9a4] (2026-11-25T13:30:51Z)
- (step 2) `python3 plugin/tests/run.py test_parallel test_serve.Run` → ✗ exit 1 · Ran 7 tests in 10.5s (7 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 4s, RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it 2s, RunRoute.test_a_kept_choice_wins_over_the_route 2s; cpu 14.9 s); 68 more green in the cache / FAILED (2 classes: test_serve.RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down, test_serve.RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it) [ran] [tree 6cf4042f59a2] [world c30dcdb9a4] (2026-11-25T13:31:02Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel` → exit 0 · Ran 3 tests in 6.6s (3 jobs, 16 at a time; slowest: Collisions 0s, CaptureAndIntake 0s, TimesShared 0s; cpu 7.0 s); 51 more green in the cache / OK [ran] [tree 6cf4042f59a2] [world c30dcdb9a4] (2026-11-25T13:31:27Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_serve.Run` → ✗ exit 1 · Ran 20 tests in 13.8s (10 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 4s, IntegrateHolds 3s, RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it 2s; cpu 20.8 s); 44 more green in the cache / FAILED (2 classes: test_serve.RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down, test_serve.RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it) [ran] [tree 6cf4042f59a2] [world c30dcdb9a4] (2026-11-25T13:31:27Z)
- (step 2) `python3 plugin/tests/run.py test_parallel test_serve.Run` → ✗ exit 1 · Ran 20 tests in 13.8s (10 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 4s, IntegrateHolds 3s, RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it 2s; cpu 20.8 s); 44 more green in the cache / FAILED (2 classes: test_serve.RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down, test_serve.RunRoute.test_no_models_and_none_kept_routes_each_session_and_prints_it) [ran] [tree 6cf4042f59a2] [world c30dcdb9a4] (2026-11-25T13:31:27Z)
- (step 1) `python3 plugin/tests/run.py test_parallel test_serve` → exit 0 · Ran 81 tests in 24.4s (57 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 15s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 9s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 9s; cpu 85.5 s; waited 8 s of 24 s wall for a slot (32%), 8 s summed over jobs); 23 more green in the cache / OK [ran] [tree 4519b51a5ff3] [world c30dcdb9a4] (2026-11-25T13:32:11Z)
- (step 2) `python3 plugin/tests/run.py test_parallel test_serve` → exit 0 · Ran 21 tests in 12.1s (21 jobs, 16 at a time; slowest: Run.test_stall_usd_resets_on_each_close 3s, Run.test_all_projects_works_each_projects_queue_in_turn 2s, Run.test_a_usage_limit_is_waited_out_and_the_task_retried 2s; cpu 27.3 s); 83 more green in the cache / OK [ran] [tree 4519b51a5ff3] [world c30dcdb9a4] (2026-11-25T13:32:24Z)
- (audit edge) `self: read the diff against cmd_run's flow: serving is read before the lock; a measured run (cap, stall or USD contract) forces parallel 1 and is refused beside serve before any session; every other batch, even of one, goes to the lane pool whose merges take the same path as --parallel runs; the old refuse-always test now checks the measured refusal; RunRoute pins route mode (T-6101 made haiku the default)` → one queued task beside serve -> lane, merged (new test); --max-usd beside serve -> refused, no session (new test); serve off -> unchanged single-session path (len(batch)>1 or serving) [tree 4519b51a5ff3] (2026-11-25T13:32:26Z)
- (audit self) `self: read the diff against cmd_run's flow: serving is read before the lock; a measured run (cap, stall or USD contract) forces parallel 1 and is refused beside serve before any session; every other batch, even of one, goes to the lane pool whose merges take the same path as --parallel runs; the old refuse-always test now checks the measured refusal; RunRoute pins route mode (T-6101 made haiku the default)` → no findings [tree 4519b51a5ff3] (2026-11-25T13:32:26Z)
- (audit edge) `self: read the diff against cmd_run's flow: serving is read before the lock; a measured run (cap, stall or USD contract) forces parallel 1 and is refused beside serve before any session; every other batch, even of one, goes to the lane pool whose merges take the same path as --parallel runs; the old refuse-always test now checks the measured refusal; RunRoute pins route mode (T-6101 made haiku the default)` → one queued task beside serve -> lane, merged (new test); --max-usd beside serve -> refused, no session (new test); serve off -> unchanged single-session path (len(batch)>1 or serving) [tree 4519b51a5ff3] (2026-11-25T13:32:39Z)
- (audit self) `self: read the diff against cmd_run's flow: serving is read before the lock; a measured run (cap, stall or USD contract) forces parallel 1 and is refused beside serve before any session; every other batch, even of one, goes to the lane pool whose merges take the same path as --parallel runs; the old refuse-always test now checks the measured refusal; RunRoute pins route mode (T-6101 made haiku the default)` → no findings [tree 4519b51a5ff3] (2026-11-25T13:32:39Z)
## Log
- 2026-11-25T12:55:54Z created
- 2026-11-25T13:26:41Z set tier=S, scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_parallel.py']
- 2026-11-25T13:26:42Z planned: it has criteria and steps
- 2026-11-25T13:26:44Z focused
- 2026-11-25T13:26:44Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T13:30:14Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_parallel.py', 'plugin/tests/test_serve.py']
- 2026-11-25T13:30:14Z scope widened to test_serve.py: its test_refuses_while_serve_runs_here encoded the old refuse-always contract; now it checks the measured run's refusal
- 2026-11-25T13:31:45Z steer: folded T-6401 in: test_serve.RunRoute was red on trunk since T-6101 made haiku the default (the tests pin the history route); its setUp now sets sampo models default route
- 2026-11-25T13:32:42Z affected tests waived: the change is one branch in cmd_run; its callers' tests (test_parallel, test_serve, 81+21) are green in the evidence; serve.py's wide import fan-out makes 46% of the suite 'affected', and the user ask
- 2026-11-25T13:32:44Z done
- 2026-11-25T13:32:47Z committed 881f70279 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-5707 [FEATURE M, done, 4 steps] Lane pilot: headless fix round in the lane, at most 2 — lesson: A fix commit makes every earlier lens audit stale, so a re-review must …
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Plan gaps
- failed first: step 1 red test: serving + run --parallel 1 task -> lane; serving + --max-usd -> refused
- failed first: step 2 cmd_run: serve check only for measured runs; serving sends every batch to the pool
## Files touched
- plugin/tests/test_parallel.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
