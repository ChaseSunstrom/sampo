---
id: T-7361
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/tests/run.py, plugin/tests/helpers.py, plugin/tests/killguard.py, plugin/tests/test_helpers_cleanup.py, plugin/tests/test_killguard.py, plugin/tests/test_helpers_env.py, plugin/tests/test_run_sigterm.py, plugin/tests/test_run_coredump.py]
depends_on: []
source: discovered
created: 2026-11-27T13:49:02Z
updated: 2026-11-28T11:38:34Z
asked: derived
plan_verify: [python -I -m pytest plugin/tests/test_killguard.py -q, python -I -m pytest plugin/tests/test_helpers_cleanup.py -q, python -I -m pytest plugin/tests/test_helpers_env.py -q]
base: 6262ac45fbeece4423d726310eec3b3ef4211563
base_tree: 18f0cc3c5ac84797d9f5d3e09d4e2c7da2083e6a
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-28T10:22:50Z
plan0_scope: [plugin/tests/run.py, plugin/tests/helpers.py, plugin/tests/killguard.py, plugin/tests/test_helpers_cleanup.py, plugin/tests/test_killguard.py, plugin/tests/test_helpers_env.py]
builder_model: haiku
ptier: trivial
ptier_why: tests only
verified: ok
unproven: [perf-typed]
builder_returned: 2026-11-28T10:34:42Z
returned_tip: 9fb46405798ff220af5f3e5c110cd99d5d231f88
pilot_for: 2026-11-28T10:34:42Z
review_tree: 52c402095f8d
pilot_outcome: exception
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
pilot_done_for: 2026-11-28T10:34:42Z
pilot_done_tip: 9fb46405798ff220af5f3e5c110cd99d5d231f88
pilot_done_at: 2026-11-28T11:14:44Z
pilot_exc_tip: 9fb46405798ff220af5f3e5c110cd99d5d231f88
pilot_exc_tries: 1
lane_stop: merged 2026-11-28T11:29:24Z
---
# Test workers killed with SIGABRT start a systemd-coredump helper each (2012 in 6 h on 2026-11-27): dump stacks with faulthandler on SIGUSR2, then SIGKILL
## Raw request
> Test workers killed with SIGABRT start a systemd-coredump helper each (2012 in 6 h on 2026-11-27): dump stacks with faulthandler on SIGUSR2, then SIGKILL
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a timed-out or run-end worker leaves its faulthandler stacks and starts no coredump helper — verify with `python3 plugin/tests/run.py test_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test: a worker killed at timeout writes its stacks and coredumpctl shows no new record for it
2. [x] run.py BOOT registers faulthandler on SIGUSR2; the timeout and run-end paths (run.py ~2800, ~3261) send SIGUSR2, wait briefly, then SIGKILL the group (follow-up to T-3503: RLIMIT_CORE=1 does not stop systemd-coredump on this kernel)
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_coredump` → exit 0 · Ran 2 tests in 17.0s (1 jobs, 16 at a time; slowest: StacksNotAbort 10s; cpu 7.1 s) / OK [ran] [tree 299ace0da0f8] [world c30dcdb9a4] (2026-11-28T10:25:45Z)
- (step 2) `python3 plugin/tests/run.py test_run test_run_sigterm test_killguard test_helpers_cleanup test_helpers_env` → ✗ exit 1 · Ran 569 tests in 124.1s (275 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 31s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 18s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 16s; cpu 509.4 s; waited 91 s of 124 s wall for a slot (73%), 982 s summed over jobs; left free slots to others: a priority run 1 s of 124 s wall); 2 more green in the cache / FAILED (1 classes: test_killguard.TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper) [ran] [tree 299ace0da0f8] [world c30dcdb9a4] (2026-11-28T10:28:11Z)
- (step 2) `python3 plugin/tests/run.py test_run_coredump` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 2 more green in the cache / OK [ran] [tree 299ace0da0f8] [world c30dcdb9a4] (2026-11-28T10:28:34Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_coredump` → exit 0 · Ran 2 tests in 9.6s (2 jobs, 16 at a time; slowest: StacksNotAbort.test_a_timed_out_class_gets_its_stacks_by_usr2_and_no_abort 8s, StacksNotAbort.test_a_run_ended_from_outside_gets_its_stacks_by_usr2_and_no_abort 2s; cpu 1.7 s) / OK [ran] [tree 299ace0da0f8] [world c30dcdb9a4] (2026-11-28T10:28:51Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run` → exit 0 · Ran 540 tests in 64.9s (233 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 29s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 16s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 15s; cpu 415.2 s; waited 49 s of 65 s wall for a slot (76%), 343 s summed over jobs) / OK [ran] [tree 299ace0da0f8] [world c30dcdb9a4] (2026-11-28T10:30:03Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run` → exit 0 · Ran 540 tests in 56.1s (280 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 30s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 22s, Recorder 15s; cpu 438.9 s; waited 52 s of 56 s wall for a slot (93%), 364 s summed over jobs; left free slots to others: a priority run 1 s of 56 s wall) / OK [ran] [tree d92d06e6e10e] [world c30dcdb9a4] (2026-11-28T10:31:23Z)
- (ac 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 540 tests in 85.7s (227 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 37s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 21s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 16s; cpu 499.6 s; waited 59 s of 86 s wall for a slot (69%), 411 s summed over jobs) / OK [ran] [tree d92d06e6e10e] [world c30dcdb9a4] (2026-11-28T10:33:09Z)
- (audit self) `run.py test_run: 540 green uncached; coredump test red on HEAD run.py, green on fix; 0 coredump records during the 540-test run (before: each timed-out worker's SIGABRT made one); pre-existing test_killguard red split to T-7664` → no findings [tree d92d06e6e10e] (2026-11-28T10:33:09Z)
- (audit self) `run.py test_run: 540 green uncached (criterion); coredump test red on HEAD run.py, green on fix; no coredump record during the 540-test run; pre-existing test_killguard red split to T-7664` → no findings [tree d92d06e6e10e] (2026-11-28T10:33:46Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_coredump` → exit 0 · Ran 2 tests in 9.5s (2 jobs, 16 at a time; slowest: StacksNotAbort.test_a_timed_out_class_gets_its_stacks_by_usr2_and_no_abort 8s, StacksNotAbort.test_a_run_ended_from_outside_gets_its_stacks_by_usr2_and_no_abort 2s; cpu 1.7 s) / OK [ran] [tree 52c402095f8d] [world c30dcdb9a4] (2026-11-28T10:34:23Z)
- (ac 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 244 tests in 76.2s (150 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 29s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 13s, Recorder 9s; cpu 444.7 s; waited 23 s of 76 s wall for a slot (30%), 162 s summed over jobs); 296 more green in the cache / OK [ran] [tree 52c402095f8da4335025dd1f33315f41b6013e74] [world c30dcdb9a4] (2026-11-28T10:36:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 52c402095f8d] (2026-11-28T11:14:41Z)
## Log
- 2026-11-27T13:49:02Z created
- 2026-11-27T13:51:31Z planning pass: scope plugin/tests/run.py, plugin/tests/helpers.py, plugin/tests/killguard.py, plugin/tests/test_helpers_cleanup.py, plugin/tests/test_killguard.py, plugin/tests/test_helpers_env.py
- 2026-11-28T10:22:48Z lane: ~/.claude/foreman.lanes/T-7361 on foreman/T-7361
- 2026-11-28T10:22:50Z focused
- 2026-11-28T10:22:50Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-28T10:25:01Z scope widened: plugin/tests/test_run_sigterm.py (its STUBBORN class ignored SIGABRT; now SIGUSR2) and the new plugin/tests/test_run_coredump.py (the test for step 1)
- 2026-11-28T10:25:01Z set scope=['plugin/tests/run.py', 'plugin/tests/helpers.py', 'plugin/tests/killguard.py', 'plugin/tests/test_helpers_cleanup.py', 'plugin/tests/test_killguard.py', 'plugin/tests/test_helpers_env.py', 'plugin/tests/test_run_sigterm.py', 'plugin/tests/test_run_coredump.py']
- 2026-11-28T10:26:09Z hypothesis: SIGABRT's default action makes the core (systemd-coredump helper) even with RLIMIT_CORE=1 — reproduced (coredumpctl SIGABRT records from a 3-line python run); fix: SIGUSR2 stacks via faulthandler.register in BOOT, then SIGKILL (STACK_WAIT_S=1). Ruled out: RLIMIT_CORE alone (kept as belt and braces).
- 2026-11-28T10:31:36Z follow-ups settled: f-d85785b9 dropped
- 2026-11-28T10:33:54Z affected tests waived: affected set is 82 test files (~3100 s on 2 workers, over the 1500 s close limit): the land train's full gate runs it; the criterion's test_run ran green uncached above
- 2026-11-28T10:33:58Z done
- 2026-11-28T10:34:06Z committed 53274219b (4 files)
- 2026-11-28T10:34:42Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T11:14:44Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T11:29:24Z merged foreman/T-7361 in merge train
- 2026-11-28T11:38:34Z lane removed: ~/.claude/foreman.lanes/T-7361
## Follow-ups captured
- [dropped: filed as T-7664 (the killguard red on trunk)] FIX: FIX: test_killguard TheShape fails on trunk: lib/sampo/drill.py:468 and lib/sampo/shadow.py:462 call os.killpg with a non-constant signal (T-5900 rule); found while checking T-7361 (f-d85785b9 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5793 [FIX M, done, 4 steps] A land wedged for an hour after its restart: train 1 (T-5724) began at 02:22:27 and never ended; the main thread sat in a futex wait, two c…
- T-7592 [FIX M, done, 3 steps] FIX: stopping or restarting sampo run orphans its live sessions: their lanes with work are never resumed — lesson: A signal's default actio…
- research T-1405-review: Verdict:** approve with nits. I found no CRITICAL or HIGH defect. I read the code and tests in the worktree and ran nothing, because the tools I …
- decision 2026-11-01: [revisited: long-horizon tier is the deciding end-of-run score] [cites: user steer 2026-10-30: standing rules for the rest of the genesis run] [chec…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train_flaky.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/tests/helpers.py, plugin/tests/run.py; re-ground the plan against them before editing
## Measurements
systemd-coredump records per timed-out test worker: 1+ (SIGABRT, reproduced with a 3-line script on RLIMIT_CORE=1) → 0 (540-test test_run uncached, none in its window); cost: +1 s wall per killed class (STACK_WAIT_S)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 2 run.py BOOT registers faulthandler on SIGUSR2; the timeout and run-end paths (run.py ~2800, ~3261) …
## Files touched
- plugin/tests/run.py
- plugin/tests/test_run_sigterm.py
- plugin/tests/test_run_coredump.py
