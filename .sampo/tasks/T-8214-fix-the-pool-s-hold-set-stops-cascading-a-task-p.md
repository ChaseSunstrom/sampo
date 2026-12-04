---
id: T-8214
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-29T20:47:22Z
updated: 2026-12-01T04:38:18Z
asked: derived
builder_model: haiku
base: bb7eb764be5532f62c3f7cb2996be7ca3e2a1914
base_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T20:52:34Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_returned: 2026-11-29T21:08:19Z
returned_tip: 344e0d7aca3133a95d334a3ed6023f0183813f1b
pilot_for: 2026-11-29T21:08:19Z
review_tree: 1e7f2fa2c682
reviewed_tip: 37eb680b387ef9800621505dd3b221e8fdab730f
ptier: small
ptier_why: M, 2 file(s), 39 changed lines, linked tests
accepted_tip: 37eb680b387ef9800621505dd3b221e8fdab730f
accepted_at: 1795986889.7
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T21:08:19Z
pilot_done_tip: 344e0d7aca3133a95d334a3ed6023f0183813f1b
pilot_done_at: 2026-11-29T21:14:50Z
lane_stop: merged 2026-11-29T21:50:23Z
verified: strong
---
# FIX: the pool's hold set stops cascading: a task passed over only because it waits behind another held task adds no files to the hold set, so one lane overlap no longer idles 113 queued tasks and free slots fill
## Raw request
> FIX: the pool's hold set stops cascading: a task passed over only because it waits behind another held task adds no files to the hold set, so one lane overlap no longer idles 113 queued tasks and free slots fill
## Interpretation
Reading 1 (holds): the pick loop in serve.py adds every passed-over task's scope to the hold set, including tasks passed only because they meet another passed task's files, so holds spread transitively: at 14:40 on 2026-11-29 one task overlapped a running lane and 113 waited 'behind the queue's head' while 3 of 6 slots sat empty. Reading 2 (ruled out): the 113 are direct overlaps with running lanes; the same tally shows only 1 'files overlap a lane', so the rest are second-hand holds.
## Assumptions (confidence)
## Acceptance criteria
- [x] a task whose files meet only a passed-over task's files (not a running lane's) waits but holds nothing: with lane L on x.py, head A on x.py+y.py, B on y.py+w.py, C on w.py, the pick takes C — verify with `python3 plugin/tests/run.py test_serve -k HoldCascade`
- [x] starvation stays bounded: a task passed over for a running lane's files, and the head, still hold their places (T-7190, T-7702, T-8108 tests green) — verify with `python3 plugin/tests/run.py test_serve`
- [x] the run slot tests stay green — verify with `python3 plugin/tests/run.py test_run_slots test_slots`
## Non-goals
## Approach (options → choice → why)
1) Second-hand waiters hold nothing: a task passed for _passed_hit(held, ...) is noted and tallied but its scope is not added to held; fails if: a long chain of tasks behind one direct conflict starves the passed one; likely outcome: free slots fill, while a task directly blocked by a running lane still holds (starvation bounded, T-7190 keeps). 2) Hold depth limit of 1 or 2 rings; fails if: a chain of one-ring holds still idles slots, and it adds depth bookkeeping; likely outcome: fewer holds than now but still some cascade. 3) Use what exists: T-7467's rule (an unlanded-lane wait holds nothing) applied to waits behind passed tasks; fails if: the T-7467 branch's note text differs and the tally counts it as unlanded-lane waits; likely outcome: same behaviour as option 1 with the existing note path. 4) Do less: hold only the head; fails if: a stream of tasks on a running lane's files starves a passed task (T-7190 test goes red); likely outcome: more slots fill but starvation returns. Choice 1 (80%): smallest change, mirrors T-7467, keeps T-7190's guarantee for direct conflicts.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_parallel.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] red test class HoldCascade in plugin/tests/test_serve.py beside FillStarve: the A/B/C/L case above, and a variant where B is later directly blocked by a running lane and then holds
2. [x] serve.py pick loop (about line 920): the branch noting 'waits behind the queue's head' appends to passed for the tally but does not _hold its scope; only 'files overlap a lane' and the head (_head_hold) add to held; group clashes unchanged
3. [x] run test_serve, test_run_slots, test_slots; NUMBERS line: the live run.log tally's 'waits behind the queue's head' count before (113 at 14:40 on 2026-11-29) and after the runner loads it
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k HoldCascade` → ✗ exit 1 · run.py: no test matches test_serve with -k HoldCascade [ran] [world c30dcdb9a4] (2026-11-29T20:51:19Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 197 tests in 93.7s (119 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 6s; cpu 154.5 s; waited 73 s of 94 s wall for a slot (78%), 928 s summed over jobs; left free slots to others: a priority run 7 s of 94 s wall); 6 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [world c30dcdb9a4] (2026-11-29T20:51:19Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HoldCascade` → ✗ exit 1 · Ran 2 tests in 10.9s (1 jobs, 16 at a time; slowest: HoldCascade 1s; cpu 6.5 s) / FAILED (1 classes: test_serve.HoldCascade) [ran] [tree 94e73c063222] [world c30dcdb9a4] (2026-11-29T20:53:05Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HoldCascade` → exit 0 · Ran 2 tests in 11.1s (1 jobs, 16 at a time; slowest: HoldCascade 1s; cpu 2.3 s; waited 8 s of 11 s wall for a slot (73%), 8 s summed over jobs) / OK [ran] [tree e64b98b433b3] [world c30dcdb9a4] (2026-11-29T20:53:25Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k HoldCascade` → exit 0 · Ran 2 tests in 11.1s (1 jobs, 16 at a time; slowest: HoldCascade 1s; cpu 2.3 s; waited 8 s of 11 s wall for a slot (73%), 8 s summed over jobs) / OK [ran] [tree e64b98b433b3] [world c30dcdb9a4] (2026-11-29T20:53:25Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 29 s [ran] [tree e64b98b433b3] [world c30dcdb9a4] (2026-11-29T20:56:26Z)
- (step 3) `python3 plugin/tests/run.py test_serve` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 29 s [ran] [tree e64b98b433b3] [world c30dcdb9a4] (2026-11-29T20:56:26Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 15 tests in 103.3s (15 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, P … PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 28.2 s; waited 85 s of 103 s wall for a slot (82%), 484 s summed over jobs; left free slots to others: a priority run 4 s of 103 s wall); 190 more green in the cache / FAILED (2 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap, test_serve.UnlandedShare.test_passed_holders_that_fill_share_lanes_still_hold_the_big_file) [ran] [tree e64b98b433b3] [world c30dcdb9a4] (2026-11-29T20:59:34Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 125 s [ran] [tree 312dbef6824b] [world c30dcdb9a4] (2026-11-29T21:02:48Z)
- (step 1) `python3 plugin/tests/run.py test_serve` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 125 s [ran] [tree 312dbef6824b] [world c30dcdb9a4] (2026-11-29T21:02:48Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 8 tests in 23.7s (8 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 2s; cpu 22.1 s; waited 8 s of 24 s wall for a slot (33%), 37 s summed over jobs); 197 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 312dbef6824b] [world c30dcdb9a4] (2026-11-29T21:04:46Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HoldCascade` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: HoldCascade 1s; cpu 2.2 s) / OK [ran] [tree 312dbef6824b] [world c30dcdb9a4] (2026-11-29T21:05:14Z)
- (ac 3) `python3 plugin/tests/run.py test_run_slots test_slots` → exit 0 · Ran 10 tests in 23.7s (2 jobs, 16 at a time; slowest: Callers 3s, Starve 1s; cpu 21.9 s); 33 more green in the cache / OK [ran] [tree 312dbef6824b] [world c30dcdb9a4] (2026-11-29T21:05:38Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 8 tests in 21.7s (8 jobs, 16 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 3s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 3s, PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap 1s; cpu 21.8 s; waited 6 s of 22 s wall for a slot (27%), 27 s summed over jobs); 197 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 312dbef6824b] [world c30dcdb9a4] (2026-11-29T21:06:02Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HoldCascade` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: HoldCascade 1s; cpu 2.3 s) / OK [ran] [tree 491de88e6c09] [world c30dcdb9a4] (2026-11-29T21:08:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 491de88e6c09] (2026-11-29T21:13:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 491de88e6c09] (2026-11-29T21:13:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1e7f2fa2c682] (2026-11-29T21:14:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1e7f2fa2c682] (2026-11-29T21:14:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1e7f2fa2c682] (2026-11-29T21:14:41Z)
- (audit intent) `traced _batch (serve.py:917-943) on scenarios with _pairs mocked, and mutated line 928 by hand against both HoldCascade tests.` → clean [tree 1e7f2fa2c682] (2026-11-29T21:14:58Z)
- (audit edge) `empty scope, hub-only footprints, big shared files, the unlanded-share path, the UnlandedShare tests (test_serve.py:916-1002).` → clean [tree 1e7f2fa2c682] (2026-11-29T21:14:58Z)
- (audit adversary) `whether two tasks on one non-big file can now start in one batch.` → clean [tree 1e7f2fa2c682] (2026-11-29T21:14:58Z)
- (audit intent) `traced _batch (serve.py:917-943) with _pairs mocked; mutated line 928 against both HoldCascade tests` → changes needed: MEDIUM serve.py:928 pair-companion widening still holds a second-hand task; MEDIUM test_serve.py:1320 direct-overlap guard untested (mutant passes); NIT _batch docstring [tree 1e7f2fa2c682] (2026-11-29T21:15:46Z)
- (audit intent) `fm-reviewer (Sonnet) traced _batch with _pairs mocked and mutated line 928` → → approved with follow-up: 2 MEDIUM (pair-companion widening at serve.py:928/933/957, untested direct-overlap guard) and a docstring NIT go to T-8234; the cascade fix itself is correct [tree 1e7f2fa2c682] (2026-11-29T21:29:14Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HoldCascade` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 16 at a time; slowest: HoldCascade 1s; cpu 2.1 s) / OK [ran] [tree 3b991c0e3a8a] [world c30dcdb9a4] (2026-11-29T21:52:18Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 110 tests in 34.6s (96 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, Run.test_stall_usd_resets_on_each_close 5s; cpu 119.6 s; waited 17 s of 35 s wall for a slot (50%), 135 s summed over jobs); 95 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 3b991c0e3a8a] [world c30dcdb9a4] (2026-11-29T21:52:18Z)
- (ac 3) `python3 plugin/tests/run.py test_run_slots test_slots` → exit 0 · Ran 3 tests in 14.6s (1 jobs, 16 at a time; slowest: Callers 2s; cpu 14.3 s); 40 more green in the cache / OK [ran] [tree 3b991c0e3a8a] [world c30dcdb9a4] (2026-11-29T21:52:18Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 211 tests in 119.9s (134 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 6s; cpu 172.8 s; waited 91 s of 120 s wall for a slot (76%), 1044 s summed over jobs); 6 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:12:30Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b8765664ac54] [world c30dcdb9a4] (2026-11-30T04:12:30Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 126 tests in 99.9s (102 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 17s, PlanAnswerNoKeyError 11s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 11s; cpu 147.6 s; waited 55 s of 100 s wall for a slot (55%), 489 s summed over jobs; left free slots to others: fair share 5 s of 100 s wall); 91 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:58:08Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:58:08Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 217 tests in 190.8s (131 jobs, 16 at a time; slowest: Run 36s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 10s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s; cpu 177.1 s; waited 166 s of 191 s wall for a slot (87%), 1832 s summed over jobs); 41 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:09:14Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7b16c702f0d4] [world c30dcdb9a4] (2026-11-30T09:09:14Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 122 tests in 181.7s (100 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 10s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, BoardRun 6s; cpu 144.2 s; waited 156 s of 182 s wall for a slot (86%), 1721 s summed over jobs); 96 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree b1b152c35d85] [world c30dcdb9a4] (2026-11-30T12:37:43Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b1b152c35d85] [world c30dcdb9a4] (2026-11-30T12:37:43Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 220 tests in 108.8s (117 jobs, 16 at a time; slowest: Run 31s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, RefusedStartBlocks 9s; cpu 167.8 s; waited 86 s of 109 s wall for a slot (79%), 863 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree c8313dcc42e3] [world c30dcdb9a4] (2026-11-30T15:03:41Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree c8313dcc42e3] [world c30dcdb9a4] (2026-11-30T15:03:41Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 208 tests in 307.3s (133 jobs, 16 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 27s, NightInstall 26s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 23s; cpu 195.3 s; waited 212 s of 307 s wall for a slot (69%), 2659 s summed over jobs); 52 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 10fcdd13f9da] [world c30dcdb9a4] (2026-11-30T17:14:33Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 10fcdd13f9da] [world c30dcdb9a4] (2026-11-30T17:14:33Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 211 tests in 184.4s (160 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 22s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 12s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 12s; cpu 181.6 s; waited 142 s of 184 s wall for a slot (77%), 1835 s summed over jobs); 9 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:25:21Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 95badec62d14] [world c30dcdb9a4] (2026-11-30T19:25:21Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 220 tests in 308.9s (164 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 11s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 10s, PlanAnswerNoKeyError 10s; cpu 186.0 s; waited 282 s of 309 s wall for a slot (91%), 2796 s summed over jobs) / OK [ran] [tree 9f811157ed2d] [world c30dcdb9a4] (2026-12-01T04:20:05Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 9f811157ed2d] [world c30dcdb9a4] (2026-12-01T04:20:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37eb680b38)` → as recorded before the merge, after lane tip 37eb680b38 [tree 9f811157ed2d] (2026-12-01T04:20:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37eb680b38)` → as recorded before the merge, after lane tip 37eb680b38 [tree 9f811157ed2d] (2026-12-01T04:20:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37eb680b38)` → as recorded before the merge, after lane tip 37eb680b38 [tree 9f811157ed2d] (2026-12-01T04:20:05Z)
## Log
- 2026-11-29T20:47:22Z created
- 2026-11-29T20:47:34Z set priority=urgent
- 2026-11-29T20:51:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8214.builder.md
- 2026-11-29T20:52:34Z focused
- 2026-11-29T20:52:34Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T20:52:46Z focused
- 2026-11-29T21:14:59Z review (fm-reviewer, changes needed): MEDIUM serve.py:928 hold test compares pair-widened fp to widened run, so a pair-companion-only passed task still holds (test own scope vs pairs-free running index; check :933, :957 _head_hold); MEDIUM test_serve.py:1320 direct-overlap guard untested (mutant 'if clash:' passes) — add the a/b/e test expecting [] and the pair-companion test expecting [T-0004]; NIT _batch docstring. Fix test-first.
- 2026-11-29T21:50:23Z merged worktree-agent-a3feb15a8c2c3b404 in merge train
- 2026-11-29T21:52:18Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 110 tests in 34.6s (96 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, Run.test_stall_usd_resets_on_each_close 5s; cpu 119.6 s; waited 17 s of 35 s wall for a … @ 8b94b7f46c6b 37eb680b38 118ab624bf95
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-11-30T04:12:30Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 211 tests in 119.9s (134 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 6s; cpu 17… @ 8bc67cbb3673 37eb680b38 fd809d640609
- 2026-11-30T04:58:09Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 126 tests in 99.9s (102 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 17s, PlanAnswerNoKeyError 11s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 11s; cpu 147.6 s; waited 55 s of 100 s wall for a slot (55%), 48… @ c46328ccacd8 37eb680b38 dbca4e7591f9
- 2026-11-30T09:09:14Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 217 tests in 190.8s (131 jobs, 16 at a time; slowest: Run 36s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 10s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s; cpu 177.1 s; waited 166 s of 191 s wall for a slot (87%), 1832 s summed over… @ 758c73d4f405 37eb680b38 dc9d5f23504d
- 2026-11-30T12:37:44Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 122 tests in 181.7s (100 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 10s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, BoardRun 6s; cpu 144.2 s; waited 156 s of 182 s wall for a slot (86%), 1721 s summed … @ 27e1c0b4887c 37eb680b38 7f951eb9579e
- 2026-11-30T15:03:42Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 220 tests in 108.8s (117 jobs, 16 at a time; slowest: Run 31s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, RefusedStartBlocks 9s; cpu 167.8 s; waited 86 s of 109 s wall for a slot (79%), 863 s summed over jobs) / FAILED (1 classes: test_serve.PlanGate.… @ 2a96e5ff6637 37eb680b38 1c1947eba9b3
- 2026-11-30T17:14:34Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 208 tests in 307.3s (133 jobs, 16 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 27s, NightInstall 26s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 23s; cpu 195.3 s; waited 212 s of 307 s wall for a… @ f32b67db073b 37eb680b38 e299e2b7edbc
- 2026-11-30T19:25:21Z land: close refused: T-8214 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_serve → ✗ exit 1 · Ran 211 tests in 184.4s (160 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 22s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 12s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse… @ 41ab70b4fade 37eb680b38 af6d45fbf09f
- 2026-12-01T04:20:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T04:20:22Z done
- 2026-12-01T04:20:22Z land: close commit pending
- 2026-12-01T04:38:14Z committed 1d7b9abe11 (1 file)
- 2026-12-01T04:38:17Z land: close committed
- 2026-12-01T04:38:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3feb15a8c2c3b404
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7702 [FIX M, done, 2 steps] Runner fills free slots past a file-blocked head or the scan cap; a lane close leaves a whole-suite affected set to the land's gate — lesso…
- T-8108 [FIX M, done, 4 steps] FIX: the runner's free slots fill: _batch's passed-task holds stop starving free tasks, the tally mirrors _batch, the backlog pass plans pa…
- T-6551 [FEATURE M, done, 2 steps] The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~2…
- decision 2026-11-25: fm run derives a scope for every queued scopeless planned S/M task (not only the head), once per run, before each pick, in the pool and in the main …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
