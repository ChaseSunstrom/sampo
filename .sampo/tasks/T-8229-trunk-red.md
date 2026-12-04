---
id: T-8229
type: FIX
tier: M
status: blocked
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanes.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-29T21:10:43Z
updated: 2026-12-02T00:29:35Z
asked: derived
builder: 2026-11-29T21:32:59Z
builder_model: sonnet
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-afab9fb16312db6b2
lane_branch: worktree-agent-afab9fb16312db6b2
base: bb7eb764be5532f62c3f7cb2996be7ca3e2a1914
base_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T21:42:09Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanes.py, plugin/tests/test_serve.py]
lane_started: 2026-11-29T21:42:23Z
pilot_for: 2026-11-29T21:45:51Z
lane_passed: {"tree": "beaa1ebd79fa52e19f27ef3c82a75cec6260a03f", "cmds": ["python3 plugin/tests/run.py test_serve", "python3 plugin/tests/run.py test_serve -k PlanGate"]}
reviewed_tip: f1d4a0081a0db393e3b44cb578e1ae7ac46a3f92
ptier: trivial
ptier_why: tests only
accepted_tip: f1d4a0081a0db393e3b44cb578e1ae7ac46a3f92
accepted_at: 1795988770.1
review_tree: 07247395d4d7
pilot_tip: 17477b8e9976375148d0eebe34fd4b4b1954c1ae
pilot_inputs: 9c610c7f489281b3164ad6d86b05bd4ef7722709cc1e9224f4b1c08d65de4b21
pilot_code: f763ae50c11c
pilot_ok: [adversary:17477b8e9976375148d0eebe34fd4b4b1954c1ae, edge:17477b8e9976375148d0eebe34fd4b4b1954c1ae]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T21:48:42Z
changes_asked_tree: 07247395d4d7
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-11-29T21:45:51Z
pilot_done_tip: f1d4a0081a0db393e3b44cb578e1ae7ac46a3f92
pilot_done_at: 2026-11-29T21:49:28Z
pilot_exc_tip: f1d4a0081a0db393e3b44cb578e1ae7ac46a3f92
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T21:49:28Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-afab9fb16312db6b2
recoveries: [run_unfinished@2026-11-29T21:51:27Z, run_unfinished@2026-11-30T16:39:56Z, run_unfinished@2026-11-30T21:21:35Z]
parked_tip: dcfd3b01f72f8afd0da8f9ca7262a2538db3fa65
parked_for: T-9770
dead_ask_said: dcfd3b01f72f8afd0da8f9ca7262a2538db3fa65
---
# Trunk red:…
## Raw request
> FIX: trunk red: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap fails on foreman/build (fills() 1 != 2); find the merge that turned it red (fm bisect) and fix the cause, not the test
## Interpretation
Reading 1 (chosen): test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap is red on foreman/build (fills() 1 != 2, rerun 2026-11-29 15:30 still red): a landed merge changed how the pool counts fills or what the lane start refuses; find that merge and fix the code it broke. Reading 2 (ruled out unless the bisect shows it): the test's expectation is stale because a deliberate rule change landed; then update the test to the new rule, naming the merge and the rule in the commit.
## Assumptions (confidence)
## Acceptance criteria
- [ ] PlanGate passes on the fixed tree — verify with `python3 plugin/tests/run.py test_serve -k PlanGate`
- [ ] the rest of test_serve stays green — verify with `python3 plugin/tests/run.py test_serve`
## Non-goals
## Approach (options → choice → why)
1) Bisect, then fix the cause: fm bisect --run 'python3 plugin/tests/run.py test_serve -k PlanGate' --good <last green> names the first bad merge; read its diff against the test's scenario and fix the code. Fails if: the bisect lands on a merge with many changes. Likely outcome: one serve.py or lanes.py line restores two fills. 2) use what exists: run.py's known-red record and whyred ('sampo whyred') on the suspect merge to find the smallest hunk that turns it red. Fails if: the red needs two hunks together. Likely outcome: the same fix as option 1, faster. 3) do less: change the test's expected count to 1. Fails if: the pool really skips a startable task, the regression the test guards. Likely outcome: rejected unless reading 2 holds. Choice 1 (85%): bisect names the merge; whyred narrows it; the fix goes in the code with the test unchanged.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] Find the first bad merge (fm bisect or whyred) and say in the log what it changed
2. [ ] Fix the cause in the code, keeping the test's expectation unless the bisect shows a deliberate rule change  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → ✗ exit 1 · Ran 6 tests in 15.9s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 13.6 s; waited 5 s of 16 s wall for a slot (34%), 19 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [world c30dcdb9a4] (2026-11-29T21:32:49Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 197 tests in 94.6s (122 jobs, 16 at a time; slowest: RunRoute 13s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 7s, BoardRun 5s; cpu 149.7 s; waited 66 s of 95 s wall for a slot (69%), 832 s summed over jobs; left free slots to others: a priority run 1 s of 95 s wall); 6 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [world c30dcdb9a4] (2026-11-29T21:32:49Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 6 tests in 11.7s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 8.5 s; waited 10 s of 12 s wall for a slot (82%), 30 s summed over jobs) / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:42:37Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 6 tests in 11.7s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 8.5 s; waited 10 s of 12 s wall for a slot (82%), 30 s summed over jobs) / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:42:37Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 110 tests in 110.0s (94 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 5s; cpu 123.3 s; waited 87 s of 110 s wall for a slot (79%), 1027 s summed over jobs; left free slots to others: a priority run 2 s of 110 s wall); 93 more green in the cache / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:44:29Z)
- (step 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 110 tests in 110.0s (94 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 5s; cpu 123.3 s; waited 87 s of 110 s wall for a slot (79%), 1027 s summed over jobs; left free slots to others: a priority run 2 s of 110 s wall); 93 more green in the cache / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:44:29Z)
- (audit intent) `bisect culprit 5845db9c37 read: T-8108 review round 1 removed _fill_plans' retry for a missing entry on purpose (serve.py:1444) and rewrote PlanHeads to one fill; the branch changes only PlanGate's stale fills()==2 to 1 with a message naming the merge; test_serve 110 OK per builder` → clean [tree beaa1ebd79fa] (2026-11-29T21:46:06Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 6 tests in 10.1s (6 jobs, 16 at a time; slowest: PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 8.5 s; waited 8 s of 10 s wall for a slot (76%), 23 s summed over jobs) / OK [ran] [tree beaa1ebd79fa52e19f27ef3c82a75cec6260a03f] [world c30dcdb9a4] (2026-11-29T21:47:18Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 98 tests in 73.9s (93 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, BoardRun 6s; cpu 122.6 s; waited 52 s of 74 s wall for a slot (71%), 611 s summed over jobs; left free slots to others: a priority run 5 s of 74 s wall); 105 more green in the cache / OK [ran] [tree beaa1ebd79fa52e19f27ef3c82a75cec6260a03f] [world c30dcdb9a4] (2026-11-29T21:47:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree beaa1ebd79fa] (2026-11-29T21:48:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree beaa1ebd79fa] (2026-11-29T21:48:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 07247395d4d7] (2026-11-29T21:49:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 07247395d4d7] (2026-11-29T21:49:27Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k PlanGate 2>&1 | tail -8` → exit 0 · Ran 6 tests in 7.0s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 2s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 2s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 11.0 s) / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:52:11Z)
- (ac 2) `python3 plugin/tests/run.py test_serve 2>&1 | tail -6` → exit 0 · Ran 98 tests in 34.0s (95 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 5s; cpu 120.6 s; waited 14 s of 34 s wall for a slot (41%), 96 s summed over jobs); 105 more green in the cache / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:52:50Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k PlanGate` → exit 0 · Ran 6 tests in 10.3s (6 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 8.6 s; waited 8 s of 10 s wall for a slot (78%), 28 s summed over jobs) / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:53:16Z)
- (step 1) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 98 tests in 58.4s (93 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 6s; cpu 121.0 s; waited 28 s of 58 s wall for a slot (48%), 287 s summed over jobs); 105 more green in the cache / OK [ran] [tree beaa1ebd79fa] [world c30dcdb9a4] (2026-11-29T21:54:17Z)
- (step 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 124 · not run class: test_doctor.Checks / run.py: stopped at its deadline [ran] [tree f832fb6765af] [world c30dcdb9a4] (2026-11-30T22:21:40Z)
## Log
- 2026-11-29T21:10:43Z created
- 2026-11-29T21:30:30Z set scope=['plugin/lib/sampo/serve.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_serve.py']
- 2026-11-29T21:32:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8229.builder.md
- 2026-11-29T21:42:09Z focused
- 2026-11-29T21:42:09Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T21:42:19Z focused
- 2026-11-29T21:49:28Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T21:23:12Z steer (pilot intent finding): the cause is in the test, not serve.py. Bisect: 8e33a29bde (T-8108) added _fill_plans' retry for a missing entry and raised PlanGate's fills() from 1 to 2; its own review round 5845db9c37 removed the retry on purpose ('one fill call, no retry: the model path stays as it was', PlanHeads test rewritten to 1) but left PlanGate at 2. Restoring the retry would undo that review decision. Fix: PlanGate's line restored byte-for-byte to its pre-T-8108 form (git diff 8e33a29bde^ shows no change on it), completing the partial revert.
- 2026-12-01T22:35:07Z blocked: T-8229 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-29T21:51:27Z (?); attempt 2 at 2026-11-30T16:39:56Z (?); attempt 3 at 2026-11-30T21:21:35Z (?)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6869 [FIX M, active, 2 steps] Trunk red at a186b5b2e: ship refused 2026-11-25 20:37 (~24 classes) — lesson: a carve-out keyed on a substring is a loophole; anchor it t…
- T-5818 [FIX S, done, 3 steps] Trunk red: test_close_fields_trailer fails on f58a3d4c7: a lane whose last commit… — lesson: When a close is split into two calls, every in…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-27: test_serve PlanGate and DeadEndResume stay red, tracked on T-6355
- the similar finished task took 3 steps
- start here (files T-5818 touched): plugin/lib/sampo/train.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plu…
