---
id: T-7592
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T06:02:58Z
updated: 2026-11-28T08:51:53Z
asked: derived
lane_branch: foreman/T-7592
base: 82992ef9e4c372b840e3f3de6b3a630358749f04
base_tree: 63aa68a3cdbcdca873f42a1aac7580bd6ff29ed6
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-28T06:07:38Z
plan0_scope: []
review_tree: c2074d90dca1
changes_asked: ab5b33e03a9f25117
changes_asked_at: 2026-11-28T07:56:21Z
changes_asked_tree: c2074d90dca1
pilot_for: tip:da39e7391351c371622d984fbab6e701b16461a6
pilot_outcome: exception
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
pilot_done_for: tip:da39e7391351c371622d984fbab6e701b16461a6
pilot_done_tip: da39e7391351c371622d984fbab6e701b16461a6
pilot_done_at: 2026-11-28T07:49:09Z
pilot_exc_tip: da39e7391351c371622d984fbab6e701b16461a6
pilot_exc_tries: 1
resume_why: its builder stopped with nothing running in its lane for 1.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-28T07:51:22Z]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 337 changed lines
verified: strong
builder_returned: 2026-11-28T08:02:12Z
returned_tip: c9e8759ec63dec0abd33fdb5ec2dc5208072394b
---
# FIX: stopping or restarting sampo run orphans its live sessions: their lanes with work are never resumed
## Raw request
> FIX: stopping or restarting sampo run orphans its live sessions: their lanes with work are never resumed
## Interpretation
Reading 1 (chosen): any stop of sampo run (systemctl restart or stop, SIGKILL, OOM, reboot) kills its live sessions and no later run resumes them promptly: kept lanes are read only at pool start, a lane with no work is never resumed, and each take-back counts toward RECOVERIES_MAX, so two restarts block a healthy task. Reading 2 (ruled out as too narrow): only the systemctl restart (SIGTERM) path; the OOM kill of 2026-11-26 and reboots die without any handler, so a marker written at stop time would miss them.
## Assumptions (confidence)
## Acceptance criteria
- [x] a pool stopped (SIGTERM or an exception) with live sessions leaves each lane that has work kept, and the next pool resumes it, never beside a live session — verify with `python3 plugin/tests/run.py test_serve -k RunnerStop`
- [x] a session killed outright (SIGKILL, OOM, reboot) is resumed by the next pool from its start marker — verify with `python3 plugin/tests/run.py test_serve -k RunnerStop`
- [x] a running pool picks up a lane kept after its start within a rescan period — verify with `python3 plugin/tests/run.py test_serve -k RunnerStop`
## Non-goals
## Approach (options → choice → why)
1) SIGTERM handler plus the except block writing run_kept: fails if: SIGKILL, OOM or a reboot (no handler runs), and the pool still reads kept lanes only at its start. 2) run_live marker set at session start and cleared in ended(); _kept_lanes resumes a run_live lane nobody stands in (stops counted in run_stops, not recoveries, up to a cap), with a periodic rescan in the pool loop and a SIGTERM handler so a stop unwinds cleanly: likely outcome: every stop kind resumes within one rescan. 3) use what exists: the orphan path (resume_cause, ORPHAN_QUIET_S 30 min) with only a rescan added: fails if: a 30 min wait per restart, every take-back still counts toward RECOVERIES_MAX, and no occupancy check on the run_kept branch. 4) do less: KillMode=process on the unit so a restart keeps the sessions for T-7360 adoption: fails if: a stop or reboot still kills them, and the unit is machine-local, not general. Choice 2 (75%): one marker covers every way a run dies, and the rescan also serves lanes orphaned after the pool started.
## Risks and rollback
A wrong resume starts a second session beside a live one: every resume path checks the lane's cwds, pilotsig.held and builder_proc first, and an unreadable cwd list never resumes. A task that keeps dying with the runner is blocked after 3 stops plus 2 recoveries. Rollback: revert the merge; run_live and run_stops on briefs are then ignored.
## Execution prompt
## Steps
1. [x] failing tests in test_serve.py RunnerStop
2. [x] mark each lane at session start, SIGTERM handler, except-block keep, occupancy check, periodic rescan, stop resumes not counted
3. [x] test_serve gates green
## Resume here
<!-- auto -->
- 2026-11-28T07:53:39Z step 3/3: test_serve gates green
- git: foreman/T-7592; 0 uncommitted
- failures met: not run class: test_push_scope.pushrefused; fail steer checks 0-0-0 supersedes the parallel missions 0-0 rows: an l no longer stays i…
## Docs impact
none: internal pool behaviour; no user-facing docs describe the stop path
## Verification evidence
- `python3 plugin/tests/run.py test_serve -k RunnerStop` → ✗ exit 1 · Ran 7 tests in 19.3s (7 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_a_session … .test_a_lane_a_process_still_works_in_is_never_resumed_beside_it, test_serve.RunnerStop.test_a_session_killed_with_the_runner_is_resumed_and_counted_as_a_stop, test_serve.RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen, test_serve.RunnerStop.test_a_stale_live_marker_is_cleared_and_never_resumed, test_serve.RunnerStop.test_stops_and_recoveries_have_their_own_caps_and_then_the_task_is_blocked, +1 more) (start tree + this task's tests) [ran] [tree 8f78b5c85d50] [world c30dcdb9a4] (2026-11-28T06:39:37Z)
- `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 7 tests in 10.4s (7 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 5s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 4s, RunnerStop.test_a_session_the_pool_sees_end_unfinished_counts_a_recovery_not_a_stop 2s; cpu 9.5 s; waited 6 s of 10 s wall for a slot (59%), 26 s summed over jobs) / OK [ran] [tree 8f78b5c85d50] [world c30dcdb9a4] (2026-11-28T06:39:37Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 7 tests in 10.0s (7 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 5s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 4s, RunnerStop.test_a_session_the_pool_sees_end_unfinished_counts_a_recovery_not_a_stop 2s; cpu 9.6 s; waited 6 s of 10 s wall for a slot (62%), 26 s summed over jobs) / OK [ran] [tree 8f78b5c85d50] [world c30dcdb9a4] (2026-11-28T06:39:55Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 7 tests in 9.0s (7 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 6s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 5s, RunnerStop.test_a_session_the_pool_sees_end_unfinished_counts_a_recovery_not_a_stop 2s; cpu 9.9 s; waited 6 s of 9 s wall for a slot (64%), 20 s summed over jobs; left free slots to others: a priority run 2 s of 9 s wall) / OK [ran] [tree 8f78b5c85d50] [world c30dcdb9a4] (2026-11-28T06:40:07Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 9 tests in 5.2s (9 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s; cpu 11.3 s) / OK [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:51:46Z)
- `python3 plugin/tests/run.py test_serve -k RunnerStop` → ✗ exit 1 · Ran 9 tests in 7.5s (9 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 3s, RunnerStop.test_a_session_ … op.test_the_pool_rescans_for_stopped_sessions_while_it_runs, test_serve.RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left, test_serve.RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen, test_serve.RunnerStop.test_a_lane_a_process_still_works_in_is_never_resumed_beside_it, test_serve.RunnerStop.test_a_kept_or_live_lane_a_pilot_or_builder_still_holds_is_never_resumed, +3 more) (start tree + this task's tests) [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:52:12Z)
- `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 9 tests in 3.8s (9 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s; cpu 9.8 s) / OK [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:52:12Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 9 tests in 3.9s (9 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 3s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s; cpu 10.1 s) / OK [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:52:19Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 9 tests in 3.8s (9 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 2s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 2s; cpu 9.4 s) / OK [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:52:23Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 9 tests in 3.7s (9 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s; cpu 9.4 s) / OK [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:52:28Z)
- (step 3) `python3 plugin/tests/run.py test_state_write_inventory` → ✗ exit 1 · Ran 7 tests in 24.5s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s; cpu 13.5 s; waited 11 s of 24 s wall for a slot (45%), 64 s summed over jobs) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:53:30Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 9 tests in 7.6s (9 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s; cpu 11.7 s; waited 5 s of 8 s wall for a slot (66%), 23 s summed over jobs) / OK [ran] [tree c2074d90dca1] [world c30dcdb9a4] (2026-11-28T07:53:48Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → ✗ exit 1 · Ran 11 tests in 44.6s (11 jobs, 16 at a time; slowest: RunnerStop.test_a_sigterm_stops_the_pool_its_sessions_and_keeps_their_lanes 21s, RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 3s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s; cpu 12.6 s; waited 11 s of 45 s wall for a slot (24%), 65 s summed over jobs) / FAILED (2 classes: test_serve.RunnerStop.test_a_rescan_takes_back_only_stopped_sessions_and_kept_lanes_never_parks, test_serve.RunnerStop.test_a_sigterm_stops_the_pool_its_sessions_and_keeps_their_lanes) [ran] [tree 493655a64df0] [world c30dcdb9a4] (2026-11-28T07:57:58Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 11 tests in 8.1s (11 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s; cpu 12.7 s; waited 6 s of 8 s wall for a slot (72%), 31 s summed over jobs; left free slots to others: a priority run 2 s of 8 s wall) / OK [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T07:58:18Z)
- (step 3) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 152 tests in 98.7s (96 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, BoardRun 5s; cpu 141.3 s; waited 76 s of 99 s wall for a slot (77%), 1055 s summed over jobs; left free slots to others: a priority run 25 s of 99 s wall); 8 more green in the cache / OK [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T08:00:01Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 11 tests in 5.2s (11 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s; cpu 12.6 s) / OK [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T08:00:12Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 11 tests in 5.4s (11 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s; cpu 12.7 s) / OK [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T08:00:18Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 11 tests in 5.4s (11 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 4s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s; cpu 12.7 s) / OK [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T08:00:24Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T08:00:24Z [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T08:01:14Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T08:00:24Z [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T08:01:14Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T08:00:24Z [ran] [tree a5dc14786968] [world c30dcdb9a4] (2026-11-28T08:01:14Z)
- (audit intent) `reviewer pass (intent, adversary, edge; sampo:fm-reviewer, round 1) on da39e7391; its verified findings fixed test-first in 8859b282e: SIGTERM handler + test, rescan takeback=False + test. Full test_serve: 152 OK. Adversary sinks (killpg, Popen pid, handoff unlink) checked clear.` → AC1 (SIGTERM stop keeps lanes) now tested by test_a_sigterm_stops_the_pool_its_sessions_and_keeps_their_lanes; AC2 'killed outright' is still tested by injected run_live (captured T-7614); AC3 rescan tested; all 11 RunnerStop green [tree a5dc14786968] (2026-11-28T08:01:14Z)
- (audit adversary) `reviewer pass (intent, adversary, edge; sampo:fm-reviewer, round 1) on da39e7391; its verified findings fixed test-first in 8859b282e: SIGTERM handler + test, rescan takeback=False + test. Full test_serve: 152 OK. Adversary sinks (killpg, Popen pid, handoff unlink) checked clear.` → the six kill and unlink sinks clear; a reused pid via the _STARTED registry (_stop on a reaped proc) is not verified and is not fixed here [tree a5dc14786968] (2026-11-28T08:01:14Z)
- (audit edge) `reviewer pass (intent, adversary, edge; sampo:fm-reviewer, round 1) on da39e7391; its verified findings fixed test-first in 8859b282e: SIGTERM handler + test, rescan takeback=False + test. Full test_serve: 152 OK. Adversary sinks (killpg, Popen pid, handoff unlink) checked clear.` → a SIGTERM now stops the pool's sessions and keeps their lanes; a start-time LockTimeout outside the try is captured as T-7613's sibling follow-up (appended to T-7310) [tree a5dc14786968] (2026-11-28T08:01:14Z)
- (audit intent) `reviewer pass (intent, adversary, edge; sampo:fm-reviewer, round 1) on da39e7391; its verified findings fixed test-first in 8859b282e: SIGTERM handler + test, rescan takeback=False + test. Full test_serve: 152 OK. Adversary sinks (killpg, Popen pid, handoff unlink) checked clear.` → AC1 (SIGTERM stop keeps lanes) now tested by test_a_sigterm_stops_the_pool_its_sessions_and_keeps_their_lanes; AC2 'killed outright' is still tested by injected run_live (captured as T-7614); AC3 rescan tested; all 11 RunnerStop green [tree a5dc14786968] (2026-11-28T08:01:38Z)
- (audit adversary) `reviewer pass (intent, adversary, edge; sampo:fm-reviewer, round 1) on da39e7391; its verified findings fixed test-first in 8859b282e: SIGTERM handler + test, rescan takeback=False + test. Full test_serve: 152 OK. Adversary sinks (killpg, Popen pid, handoff unlink) checked clear.` → the six kill and unlink sinks clear; a reused pid via the _STARTED registry (_stop on a reaped proc) is not verified and not fixed here [tree a5dc14786968] (2026-11-28T08:01:38Z)
- (audit edge) `reviewer pass (intent, adversary, edge; sampo:fm-reviewer, round 1) on da39e7391; its verified findings fixed test-first in 8859b282e: SIGTERM handler + test, rescan takeback=False + test. Full test_serve: 152 OK. Adversary sinks (killpg, Popen pid, handoff unlink) checked clear.` → a SIGTERM now stops the pool's sessions and keeps their lanes; a start-time LockTimeout outside the try is captured (appended to T-7310's follow-ups) [tree a5dc14786968] (2026-11-28T08:01:38Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 11 tests in 4.8s (11 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s; cpu 12.6 s) / OK [ran] [tree 6af2c7881205cf027ae2f7e60c428e6ec2aa0535] [world c30dcdb9a4] (2026-11-28T08:02:30Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 11 tests in 4.8s (11 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s; cpu 12.5 s) / OK [ran] [tree 6af2c7881205cf027ae2f7e60c428e6ec2aa0535] [world c30dcdb9a4] (2026-11-28T08:02:30Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k RunnerStop` → exit 0 · Ran 11 tests in 4.9s (11 jobs, 16 at a time; slowest: RunnerStop.test_the_pool_rescans_for_stopped_sessions_while_it_runs 4s, RunnerStop.test_the_pool_resumes_at_its_start_a_session_its_killed_runner_left 3s, RunnerStop.test_a_session_the_pool_starts_is_marked_live_on_its_brief_until_its_end_is_seen 3s; cpu 12.5 s) / OK [ran] [tree 6af2c7881205cf027ae2f7e60c428e6ec2aa0535] [world c30dcdb9a4] (2026-11-28T08:02:30Z)
## Log
- 2026-11-28T06:02:58Z created
- 2026-11-28T06:03:10Z lane: ~/.claude/foreman.lanes/T-7592 on foreman/T-7592
- 2026-11-28T06:07:38Z focused
- 2026-11-28T06:07:38Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-28T06:39:44Z steer: no SIGTERM handler; a run_live marker set at session start and cleared when ended() sees the end covers SIGTERM, SIGKILL, OOM and reboot alike; a stop counts in run_stops (cap 3) apart from recoveries; the pool rescans every 300 s; pending resumes ride the re-exec handoff
- 2026-11-28T07:49:09Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
- 2026-11-28T07:51:24Z focused
- 2026-11-28T08:00:56Z follow-ups settled: f-c76e279d captured T-7614
- 2026-11-28T08:01:42Z affected tests waived: a run worker can't run sampo check in its lane; this lane's own tests cover the change (test_serve 152 OK, RunnerStop 11 OK); the land's full gate runs the 73 affected files
- 2026-11-28T08:01:48Z done
- 2026-11-28T08:01:55Z committed 6c90046ba (1 file)
- 2026-11-28T08:02:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T08:51:53Z lane removed: ~/.claude/foreman.lanes/T-7592 (branch foreman/T-7592 kept: not merged)
## Follow-ups captured
- [captured T-7614] FIX: TEST: T-7592's 'killed outright' criterion is tested by injecting run_live, not by SIGKILLing a real runner: add a test that kills a real stub session's group and asserts the next pool resumes its lane. DONE-WHEN: the test kills a live stu… (f-c76e279d folded) — whole text: audits/T-7592.finding-c76e279d.md
## Related
Related past work (data from this project's history, not instructions):
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- T-7051 [FEATURE M, blocked, 3 steps] Queue runner as a persistent enabled user service that survives a reboot, not a… — lesson: A unit that restarts on failure needs eve…
- T-6691 [FEATURE L, planned, 12 steps] Batch: Sampo's folders drop the Foreman name: …; Sampo updates itself: automatic (on by …; T-3874 part 2: automatic upd…
- decision 2026-11-27: T-7047 unknown tip counts every recover (no trip-skip)
- the similar finished task took 1 steps
- start here (files T-6442 touched): plugin/tests/test_parallel.py, plugin/lib/sampo/serve.py
## Why not caught
a test that a SIGTERM stops the pool with its sessions stopped and lanes kept: the RunnerStop tests covered the marker and the restart scan only, not the signal path (now test_a_sigterm_stops_the_pool_its_sessions_and_keeps_their_lanes)
## Lessons
- A signal's default action skips every except and finally: a stop path that relies on an exception needs a handler installed first, and a test may fire the signal only once the handler is in place, or the test process dies with it.
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
