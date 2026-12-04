---
id: T-3629
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/lanes.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/train.py, plugin/tests/test_cli_speed.py, plugin/tests/test_fmshot.py, plugin/tests/test_lane_train.py, plugin/tests/test_run.py, plugin/tests/test_selfgate.py]
depends_on: []
source: discovered
created: 2026-11-07T06:25:08Z
updated: 2026-11-08T17:52:18Z
base: 2f4e59e173c89a76a4fa0d35bf4dfabe04e3cd72
base_tree: aa8f3f5af9fe3d450254c9d6a15429fd40308dbc
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T07:49:10Z
plan0_scope: []
builder_returned: 2026-11-07T08:08:13Z
lane_stop: merged 2026-11-07T08:39:45Z
lane_verified: 0a94b6efc4cd0de6e099bcae2511eda01c47cba6
verified: strong
---
# Timing tests go red under load and cost merge trains their lanes:…
## Raw request
> FIX: timing tests go red under load and cost merge trains their lanes: test_cli_speed.ForkServer (forked 156-276 ms vs a 0.6x-of-fresh limit), test_run.Load (a child got no CPU in a 0.3 s window), test_parallel pool test (5 s margin) all failed at load 50-70 and passed alone tonight; make each assert a ratio measured under the same load (interleaved A/B), or a CPU-time measure instead of wall time, or skip when load per CPU is over a bar
## Interpretation
Reading 1 (chosen): timing-based tests go red when the machine is loaded, and a merge train then leaves good lanes out (T-3577, T-3584 on 2026-11-07) - make the timing tests load-proof and give the train's acceptance re-run (_verify) the same single rerun its probes have. Reading 2 (ruled out): only raise timeouts - fails because the ratio checks (ForkServer 0.6x of fresh) don't depend on a timeout.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_cli_speed.ForkServer, test_run.Load, test_parallel's pool test, test_fmshot.Unruly and test_exam.LeanKind's self-change gate test pass at machine load 2x CPUs (run with a CPU burner) — verify with `nice -n 19 python3 plugin/tests/run.py test_cli_speed test_run test_parallel test_fmshot`
- [x] a lane whose acceptance re-run is red once and green on a rerun is not left out of a train; it gets a flaky note — verify with `nice -n 19 python3 plugin/tests/run.py test_lane_train`
## Non-goals
## Approach (options → choice → why)
1) Per test: measure under the same load (interleaved A/B ratios), CPU time not wall time where the claim is about cost; plus a single rerun in train._verify. Likely outcome: trains stop dropping lanes on load flakes. 2) Use what exists: _probe already reruns red classes once and notes flaky; reuse for _verify. Likely outcome: the train path is fixed; fails if the tests themselves still flake. 3) Do less: only the _verify rerun; fails if: the probe and gate still flake on the same tests. 4) Skip timing tests over a load bar; fails if: they never run on this machine, which is always loaded. Choice 1 with 2's rerun (80%).
## Risks and rollback
A real slowdown hidden by a looser test: keep each test's claim, change only how it measures. Rollback: revert the lane.
## Execution prompt
## Steps
1. [x] load-proof the five timing tests (measure each under load first)
2. [x] single rerun in train._verify, reusing _probe's flaky note
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 21 tests in 13.7s (21 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 11s, Train.test_a_middle_culprit_costs_one_regate_more 5s, Train.test_a_ [ran] [tree 39c7c2913bb0] [world 2f1906870a] (2026-11-07T07:58:00Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_cli_speed test_run test_fmshot test_parallel` → exit 0 · Ran 163 tests in 32.0s (142 jobs, 16 at a time; slowest: InABrowser.test_an_animated_page_gets_a_poster_and_frozen_holds_it_still 31s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 14s, [ran] [tree 39c7c2913bb0] [world 2f1906870a] (2026-11-07T07:58:41Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_lane_train.Train.test_a_criterion_red_once_and_green_on_a_rerun_does_not_leave_the_lane_out` → ✗ exit 1 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: Train 0s) / FAILED (1 classes: test_lane_train.Train) [ran] [tree 749990857f39] [world 2f1906870a] (2026-11-07T07:59:37Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_lane_train.Train.test_a_criterion_red_once_and_green_on_a_rerun_does_not_leave_the_lane_out` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Train 0s) / OK [ran] [tree 84c493b16bec] [world 2f1906870a] (2026-11-07T07:59:41Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 37 tests in 1.6s (8 jobs, 16 at a time; slowest: AaFixtures 0s, GateEndToEnd 0s, MedianCpu 0s) / OK [ran] [tree c794c696ea61] [world 2f1906870a] (2026-11-07T08:02:24Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_selfgate test_lane_train test_lanes` → exit 0 · Ran 273 tests in 13.3s (208 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_doe [ran] [tree 126ae271739d] [world 2f1906870a] (2026-11-07T08:07:24Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree e78b56d7255c] (2026-11-07T14:17:45Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_cli_speed test_run test_parallel test_fmshot` → exit 0 · Ran 217 tests in 9.9s (133 jobs, 16 at a time; slowest: SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 8s, Hang 5s, Parallel.test_a_usage_limit_stops_new_lanes 4s) / OK [ran] [tree e78b56d7255c] [world 2f1906870a] (2026-11-07T14:18:09Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 36 tests in 7.2s (34 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 7s, AffectedGate.test_two_independent_culprits_go_from_one_red_run 3s, Af [ran] [tree e78b56d7255c] [world 2f1906870a] (2026-11-07T14:18:09Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree e78b56d7255c] (2026-11-07T14:18:09Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree e78b56d7255c] (2026-11-07T14:18:09Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree e78b56d7255c] (2026-11-07T14:18:09Z)
## Log
- 2026-11-07T06:25:08Z created
- 2026-11-07T06:42:38Z also flaky under load: test_fmshot.Unruly (browser-start timeout on createTarget, seen twice 2026-11-07), test_ship.Ship.test_the_test_run_* (passed alone in 11 s)
- 2026-11-07T07:48:13Z 2026-11-07 01:45 train left out two good lanes on load flakes: T-3577 (test_exam LeanKind self-change gate test, 126 s, timing; passed on build at load 30) and T-3584 (lane criterion re-run, 621 tests, passed on rerun). The train's _verify (acceptance re-run in the lane) has no single rerun like _probe has: add one
- 2026-11-07T07:48:31Z planned: it has criteria and steps
- 2026-11-07T07:48:32Z set approved=True
- 2026-11-07T07:49:10Z focused
- 2026-11-07T07:49:10Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T08:39:45Z merged worktree-agent-aeddb40052db49b13 in merge train
- 2026-11-07T08:46:24Z verified: the full suite is green on 3762a3ac2, which contains 0a94b6efc
- 2026-11-07T14:17:44Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_cli_speed.py', 'plugin/tests/test_fmshot.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_run.py', 'plugin/tests/test_selfgate.py']
- 2026-11-07T14:17:45Z scope: widened at merge to the reviewed lane's own diff (0a94b6efc), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T14:18:27Z done
- 2026-11-07T14:18:29Z committed 62f72d4d6 (1 file)
- 2026-11-08T17:52:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aeddb40052db49b13
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-2797 [FIX M, done, 3 steps] Gates under machine load wait or stretch instead of failing: fm lane brief holds a new lane past 1.5 load per core, and fm task finish, fm …
- T-3436 [FIX M, dropped, 1 steps] test_check_paths.CheckSkip, test_close_gates.CloseGates, test_cli_speed.ForkServer and…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
- similar finished tasks took 3–4 steps
## Measurements
163 tests OK under 32 nice-19 CPU burners; 2 lanes left out by load flakes in the 01:08 train (T-3577, T-3584), both green on rerun
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- A planted slowdown for a ratio rule has to scale with what it is compared to, not the load average; compare arms interleaved, wait on events, and give every train check the probe's single rerun.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_cli_speed.py
- plugin/tests/test_run.py
- plugin/tests/test_fmshot.py
- .fm-scratch/burn.py
- plugin/lib/sampo/louhi.py
- plugin/tests/test_selfgate.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
