---
id: T-4789
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-16T07:03:33Z
updated: 2026-11-17T08:43:10Z
base_note: Calibration: this plan states Choice 70% where PERFORMANCE M closes (92) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-16T07:09:22Z
rival_split: true
builder_model: haiku
base: 8ce2848a92fcb6443f0e2609c407f821e9a9d2d0
base_tree: 8f80f1164e78d2331139a52abef5793b127dc008
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-16T07:13:03Z
plan0_scope: []
builder_returned: 2026-11-16T10:14:37Z
lane_stop: merged 2026-11-16T16:37:40Z
verified: strong
unproven: [docs, meaning, perf-typed]
lane_verified: cd8313e161ab9198bf6af76f4c3809ed012a8fd8
---
# PERF: fair test slots (T-4688) cut the runs that gate everything to a crawl when several…
## Raw request
> PERF: fair test slots (T-4688) cut the runs that gate everything to a crawl when several runs wait. Measured 2026-11-16: the post-merge full suite (sampo lane verify, not priority, nice 10) held the six ordinary slot files for 45+ min at 2% CPU running 0 to 2 jobs at a time while builders' small runs cycled (fair_cap = 6 over the runs holding or waiting, so 1 with five others); sampo ship then waited behind it ('waiting for the full suite running in …', 40 min), and the ship before that, a priority run at a half share, ran 6429 affected tests in 879 s of an ~880 s deadline and pushed nothing. Before T-4688 a gate took all six. Wanted: a run others are queued behind (a full suite a ship waits for) and a deadline-bound priority run keep enough slots to finish in their usual time; fairness is for a second run's first slot, not an equal split against a gate; a waiter that only needs a reserved small slot is not counted in the divisor
## Interpretation
After fair test slots landed (T-4688, plugin/tests/run.py), two runs that gate everything were far slower than usual on 2026-11-16. Measured: the post-merge full suite (sampo lane verify: not a priority run, nice 10) took about 45 min against a usual 15 to 22, at about 2% CPU of one core over its life, with 0 to 2 class jobs alive in each of some twenty one-second samples while all six ordinary slot files named its pid; a ship's priority run of 6429 affected tests (3846 CPU-s) took 879 s of an 880 s deadline and pushed nothing (slowest classes 110 s, 80 s, 65 s that usually take a few seconds). In the same window builders' small runs were cycling and another project's cargo tests held the machine at load 11 to 20 on 16 cores. NOT known: where the idle run waits. One sample of the slot folder showed no wait- or prio- markers, so 'the fair divisor cut it to one slot' is unproven; other candidates are the yield paths (_yield_open, _yield_begin, FAIR_COOL 300 s) holding a slot unused after the waiter left, a holder counted from slot files a finished run left naming it, or plain load. Wanted: the cause found by reproduction, then fixed so a full suite or a deadline-bound priority run finishes in its usual time beside cycling small runs, while a second run still gets its first slot within one job. Reading two (ruled out): turn fair shares off by default; the 654-of-667-s builder waits that T-4688 fixed come back.
## Assumptions (confidence)
## Acceptance criteria
- [x] a long run beside a stream of short runs keeps running jobs: in the scenario its jobs-at-once never sits at zero while it has queued classes and a slot is free or its own, and a second run still gets its first slot within one job — verify with `python3 plugin/tests/run.py test_run_lend test_run_small_slot`
- [x] the run's closing line reports slot time lost to each fair-share reason, and the report says what the measurements showed with fair on and off — verify with `python3 plugin/tests/run.py test_run`
## Non-goals
No change to the reserve for small runs (T-4650) or to the pool size. No artificial CPU load in any test. No change to ship's deadline (T-4788).
## Approach (options → choice → why)
Option A: reproduce first, with the real run.py in a scratch repo as test_run_lend and test_run_small_slot do (idle tests, so no CPU is burnt): one long run of many classes beside a stream of short runs that start and end every second or two, for about a minute; record the long run's jobs-at-once over time, with SAMPO_SLOT_FAIR on and off. If the long run idles with slots free or held by itself, log which branch refused each take (a counter per reason in the run's closing line: over share, cooldown, yield open) and fix that branch: a yield ends when its waiter took a slot or left; a cooldown never leaves a slot unused while nobody waits; a waiter that can only use a reserved small slot is not counted against ordinary slots. If the scenario shows no idling, say so plainly with the numbers and report what else could explain the measurements (do not invent a fix). Likely outcome: a scenario test, a per-reason counter in the closing line, a fix of 10 to 40 lines. fails if: the cause is load only (then the result is the counter and the finding). Option B: give priority runs all ordinary slots again. Likely outcome: 3 lines. fails if: the non-priority verify still crawls and builders starve behind every gate again. Option C: use what exists: the closing line's 'waited N s of M s wall for a slot' figure, which counts any queued job and so read 97% for a run that was only busy: make that figure say slots idle while jobs queued. Likely outcome: 10 lines and a truer figure. fails if: used alone, the slowdown stays. Option D: do less: nothing, and set SAMPO_SLOT_FAIR=0 for gates by hand when they crawl. Likely outcome: no code. fails if: every ship and verify needs a person watching it. Choice A with C's figure (70%); a rival reading is not run for this because the first step is a measurement that decides it.
## Risks and rollback
Risk: a timing scenario that flakes under load (T-4758's builder saw test_run_lend's switch-off scenario fail three times in a broad run, at a first-run job count of 12 where it needs more than 12): give every bound a margin stated from a measured spread and fix that flake here too. Rollback: SAMPO_SLOT_FAIR=0, or revert.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] the scenario and its numbers with fair on and off; the per-reason counter; the fix the numbers point to (or the plain finding); the switch-off scenario's margin; run modules green; map note in files-lib-5
## Resume here
<!-- auto -->
- 2026-11-16T08:40:27Z steps 1/1 done
- git: worktree-agent-a50bc870be1167518; 4 uncommitted: plugin/tests/run.py, plugin/tests/test_run.py, plugin/tests/test_run_lend.py, plugin/tests/test_slots.py
- touched since last checkpoint: plugin/tests/run.py, plugin/tests/test_run.py, plugin/tests/test_slots.py, plugin/tests/test_run_lend.py
## Docs impact
docs/map/files-lib-5.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → ✗ exit 1 · Ran 56 tests in 31.8s (13 jobs, 8 at a time; slowest: Stream 27s, Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 9s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 8s; cpu 16.2 s) / FAILED (1 classes: test_run_lend.Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before) [ran] [tree df3dca394da8] [world c30dcdb9a4] (2026-11-16T07:59:14Z)
- (ac 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 45 tests in 31.9s (11 jobs, 8 at a time; slowest: Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 15s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 9s, Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s; cpu 13.2 s; waited 18 s of 32 s wall for a slot (56%), 72 s summed over jobs); 11 more green in the cache / OK [ran] [tree eab07dad5f78] [world c30dcdb9a4] (2026-11-16T08:01:25Z)
- (step 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 45 tests in 31.9s (11 jobs, 8 at a time; slowest: Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 15s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 9s, Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s; cpu 13.2 s; waited 18 s of 32 s wall for a slot (56%), 72 s summed over jobs); 11 more green in the cache / OK [ran] [tree eab07dad5f78] [world c30dcdb9a4] (2026-11-16T08:01:25Z)
- (step 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → ✗ exit 1 · Ran 5 tests in 27.2s (5 jobs, 8 at a time; slowest: Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 21s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 12s, Stream.test_an_ordinary_long_run_keeps_jobs_going_beside_streams_of_short_runs 7s; cpu 17.9 s; waited 17 s of 27 s wall for a slot (61%), 25 s summed over jobs); 51 more green in the cache / FAILED (1 classes: test_run_lend.Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs) [ran] [tree f1b02cb61e07] [world c30dcdb9a4] (2026-11-16T08:04:38Z)
- (step 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 23 tests in 32.8s (6 jobs, 8 at a time; slowest: Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 16s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 12s, Stream.test_an_ordinary_long_run_keeps_jobs_going_beside_streams_of_short_runs 7s; cpu 15.1 s; waited 21 s of 33 s wall for a slot (64%), 57 s summed over jobs); 33 more green in the cache / OK [ran] [tree eff0d3f5434f] [world c30dcdb9a4] (2026-11-16T08:06:10Z)
- (step 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 54 tests in 22.1s (12 jobs, 8 at a time; slowest: Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 19s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 12s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 9s; cpu 16.6 s); 4 more green in the cache / OK [ran] [tree b7c4b6271185] [world c30dcdb9a4] (2026-11-16T08:07:51Z)
- (step 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 338 tests in 26.6s (139 jobs, 8 at a time; slowest: SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 8s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 6s, Orphan 6s; cpu 97.9 s; waited 19 s of 27 s wall for a slot (71%), 19 s summed over jobs); 70 more green in the cache / OK [ran] [tree b7c4b6271185] [world c30dcdb9a4] (2026-11-16T08:08:18Z)
- (step 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 2 tests in 12.5s (2 jobs, 8 at a time; slowest: Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 9s, Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 9s; cpu 3.7 s); 63 more green in the cache / OK [ran] [tree d53eac86e3e0] [world c30dcdb9a4] (2026-11-16T08:41:39Z)
- (step 1) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 181 tests in 31.0s (101 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 7s, Looking 5s, Recorder 5s; cpu 94.2 s; waited 22 s of 31 s wall for a slot (71%), 56 s summed over jobs); 236 more green in the cache / OK [ran] [tree d53eac86e3e0] [world c30dcdb9a4] (2026-11-16T08:42:13Z)
- (step 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 5 tests in 5.2s (1 jobs, 8 at a time; slowest: Bounds 0s; cpu 3.8 s); 64 more green in the cache / OK [ran] [tree c0ccf1bec64c] [world c30dcdb9a4] (2026-11-16T08:45:46Z)
- (step 1) `python3 plugin/tests/run.py test_slot_priority test_run_lend test_run_small_slot` → exit 0 · Ran 69 tests in 41.0s (16 jobs, 8 at a time; slowest: Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 16s, Stream.test_a_priority_run_keeps_more_than_half_the_pool_beside_two_streams_of_short_runs 11s, Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 9s; cpu 17.6 s; waited 20 s of 41 s wall for a slot (49%), 91 s summed over jobs; left free slots to others: a priority run 11 s, fair share 1 s of 41 s wall); 14 more green in the cache / OK [ran] [tree fe8e6fbb9bfa] [world c30dcdb9a4] (2026-11-16T09:59:38Z)
- `python3 plugin/tests/run.py test_slot_priority test_run_small_slot` → ✗ exit 1 · Ran 19 tests in 18.8s (6 jobs, 8 at a time; slowest: Scenario.test_the_off_switch_is_todays_runner 7s, Scenario.test_a_small_module_runs_at_most_as_many_tests_at_once_as_the_slots_it_may_take 4s, Scenario.test_measure_a_module_of_four_classes 2s; cpu 9.0 s); 7 more green in the cache / FAILED (1 classes: test_slot_priority.LowYieldsToBuilders) (start tree + this task's tests) [ran] [tree 91651e21dbce] [world c30dcdb9a4] (2026-11-16T16:41:50Z)
- `python3 plugin/tests/run.py test_slot_priority test_run_small_slot` → exit 0 · Ran 11 tests in 10.7s (5 jobs, 8 at a time; slowest: Scenario.test_the_off_switch_is_todays_runner 7s, Scenario.test_a_small_module_runs_at_most_as_many_tests_at_once_as_the_slots_it_may_take 4s, Scenario.test_measure_a_module_of_four_classes 2s; cpu 6.4 s; waited 6 s of 11 s wall for a slot (57%), 13 s summed over jobs); 15 more green in the cache / OK [ran] [tree 91651e21dbce] [world c30dcdb9a4] (2026-11-16T16:41:50Z)
- (ac 1) `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 28 tests in 22.8s (6 jobs, 8 at a time; slowest: Share 0s, Priority 0s, Bounds 0s; cpu 3.3 s); 39 more green in the cache; joined 1 (2 tests green in a run beside this one) / OK [ran] [tree 91651e21dbce] [world c30dcdb9a4] (2026-11-16T16:44:53Z)
- (ac 2) `python3 plugin/tests/run.py test_run` → exit 0 · Ran 271 tests in 153.6s (118 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 22s, KnownRed 12s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 8s; cpu 181.1 s; waited 87 s of 154 s wall for a slot (57%), 510 s summed over jobs); 344 more green in the cache / OK [ran] [tree 91651e21dbce] [world c30dcdb9a4] (2026-11-16T16:44:53Z)
- (audit intent) `self: one reviewer over three rounds (round 3 after the train left it out: the red test was the builder's own defect, not contention; the reviewer traced that a low process never writes a wait marker, so it cannot yield to itself); two small additions (a test of the production clear of the deferral clock, the invariant in a comment); train 1116d's gate passed with it merged` → a gate keeps its slots beside streams of short runs and the post-merge verify no longer sits at zero jobs; each priority waiter gets its own bounded deferral [tree 91651e21dbce] (2026-11-16T16:44:53Z)
- (audit adversary) `self: one reviewer over three rounds (round 3 after the train left it out: the red test was the builder's own defect, not contention; the reviewer traced that a low process never writes a wait marker, so it cannot yield to itself); two small additions (a test of the production clear of the deferral clock, the invariant in a comment); train 1116d's gate passed with it merged` → a low run can no longer hold a slot for up to 600 s behind any wait marker; the fair-share switch off restores the old behaviour [tree 91651e21dbce] (2026-11-16T16:44:53Z)
- (audit edge) `self: one reviewer over three rounds (round 3 after the train left it out: the red test was the builder's own defect, not contention; the reviewer traced that a low process never writes a wait marker, so it cannot yield to itself); two small additions (a test of the production clear of the deferral clock, the invariant in a comment); train 1116d's gate passed with it merged` → the gate beside five streams gained nothing (26.4 to 29.0 s); _prio_waiting now runs every pass and was not measured [tree 91651e21dbce] (2026-11-16T16:44:53Z)
## Log
- 2026-11-16T07:03:33Z created
- 2026-11-16T07:04:15Z evidence note: when sampled, the slot folder held no wait- or prio- markers while the verify ran 0-2 jobs with all six slot files naming it, so the fair divisor is NOT proven as the cause; the builder must first reproduce (a full run beside cycling small runs, fair on and off) and find where the idle run waits
- 2026-11-16T07:08:44Z planned: it has criteria and steps
- 2026-11-16T07:11:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4789.builder.md
- 2026-11-16T07:13:03Z focused
- 2026-11-16T07:13:03Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-16T08:10:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T08:43:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T08:47:20Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T09:37:03Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 216 affected test module(s), failing test_slot_priority.LowYieldsToBuilders; blamed: its diff touches what test_slot_priority tests
      File "/tmp/sampo-train-0bn3ao41/plugin/tests/test_slot_priority.py", line 123, in test_a_waiting_priority_run_still_goes_before_a_builder_and_a_low_class
        self.assertGreaterEqual(time.monotonic() - start, 0.25, "a gate waiting leaves the slot to it first")
        ~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 0.00016751501243561506 not greater than or equal to 0.25 : a gate waiting leaves the slot to it first
    
    ----------------------------------------------------------------------
    Ran 9 tests in 1.013s
    
    FAILED (failures=3)
    
      failed class: test_slot_priority.LowYieldsToBuilders
    
    Ran 6649 tests in 866.6s (2451 jobs, 8 at a time; slowest: Compare 107s, Worker 87s, KeptArmPairs 80s; cpu 4265.5 s; waited 764 s of 867 s wall for a slot (88%), 1587 s summed over jobs; left free slots to others: fair share 57 s of 867 s wall)
    
    FAILED (1 classes: test_slot_priority.LowYieldsToBuilders)
- 2026-11-16T10:10:14Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T10:14:37Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:37:40Z merged worktree-agent-a50bc870be1167518 in merge train
- 2026-11-16T16:45:07Z done
- 2026-11-16T17:19:44Z verified: the full suite is green on cd8313e16, which contains cd8313e16
- 2026-11-17T08:43:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a50bc870be1167518
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Gate-aware slot allocation (likeliest):** change the fair-slot divisor (`fair_cap = 6 // runs`, likely in `plugin/lib/sampo/` near the train/verify/ship lane code, or `plugin/lib/fmcore.py`) so a run that others are queued behind (verify full suite with a ship waiting) and a deadline-bound priori…
- **Waiter accounting only:** the narrower fix is to stop counting waiters that only need a reserved small slot in the divisor. This alone would not help the 879 s/880 s ship, which was a priority run at a half share.
- **Revert/disable T-4688 for gate lanes:** gate lanes (`verify`, `ship`) bypass fair slots and take all six as before, with fairness applied only to ordinary builder runs. This is simpler but ignores "keep *enough* slots" and could starve builders' first slot.
- **Scheduler/deadline fix:** the real cause might be the ship's deadline or affected-test selection (6429 tests in ~880 s), not slots. Unlikely given the request's explicit wanted-behaviour list.
Approaches:
- **Role-weighted cap:** compute `fair_cap` per run from the slot-file holders and waiters. A gate (a run with `waiting_behind` dependents, or a priority run with a deadline) gets `6 - reserved_first_slots_for_other_runs`. Everyone else gets `max(1, ...)`. This needs a "has dependents" signal from th…
- **Two-tier divisor:** count only runs that hold no slot yet, or that need an ordinary slot, as competitors. Reserved-small-slot waiters are excluded. Gates are sized by `6 - (number of other runs with zero slots)`, so each newcomer gets exactly one slot and the rest stay with the gate.
- **Dynamic reclaim:** keep the equal-share cap but let a gate exceed it whenever slots are free, and have non-gate runs release slots at job boundaries when a gate is below its target. This is lower risk to existing semantics but slower to converge, and the verify run is only running 0–2 jobs, so it…
- **Lane flag:** mark lanes as `gate` in the lane definition (`sampo lane verify` / ship in `plugin/lib/sampo/cli.py`) and branch the cap on it. This is the simplest, but a verify with no ship waiting would still hog all six slots.
Failure modes:
- **Builder starvation:** if gates take all six and the "first slot for a second run" rule is not enforced in the slot-file claim path, builders' small runs never start. This could deadlock when a gate waits on a builder's output.
- **Stale dependents signal:** the "someone waits on me" flag is held in a slot or lock file, and if a ship dies or is cancelled it leaves the verify run holding six slots indefinitely. The flag needs a liveness check (pid or heartbeat).
- **Gate vs gate:** a priority ship and a non-priority verify both claim "gate" status, split six slots between them, and recreate the 879 s/880 s timeout. Priority and the deadline must order them, with the ship winning.
- **Divisor race and 2% CPU:** the cap is computed from a snapshot of holders and waiters. Concurrent recomputes can oversubscribe (more than six slots) or leave the cap at 1 even after the other runs finish. The slow 0–2 job concurrency may also come from the runner never raising its own parallelism…
## Dissent
- [x] rival reading: **Gate-aware slot allocation (likeliest):** change the fair-slot divisor (`fair_cap = 6 // runs`, likely in `plugin/lib/sampo/` near the train/verify/ship lane code, or `plugin/lib/fmcore.py`) so a run that others are queued behind (verify full suite with a ship waiting) and a deadline-bound priori… — answered: adopted in part: the wanted behaviour is the same; but the divisor is unproven (no waiters in the slot folder when sampled), so the builder reproduces before choosing this fix
- [x] rival reading: **Revert/disable T-4688 for gate lanes:** gate lanes (`verify`, `ship`) bypass fair slots and take all six as before, with fairness applied only to ordinary builder runs. This is simpler but ignores "keep *enough* slots" and could starve builders' first slot. — answered: rejected: builders starve behind every gate again (654 of 667 s), which T-4688 fixed
- [x] rival reading: **Scheduler/deadline fix:** the real cause might be the ship's deadline or affected-test selection (6429 tests in ~880 s), not slots. Unlikely given the request's explicit wanted-behaviour list. — answered: rejected here: the ship deadline is its own task T-4788; the verify's 45 min has no deadline in it
- [x] rival approach: **Two-tier divisor:** count only runs that hold no slot yet, or that need an ordinary slot, as competitors. Reserved-small-slot waiters are excluded. Gates are sized by `6 - (number of other runs with zero slots)`, so each newcomer gets exactly one slot and the rest stay with the gate. — answered: adopted as the first candidate fix once the scenario shows the divisor is what idles the run; reserved-slot waiters not counted is already in the plan
- [x] rival approach: **Dynamic reclaim:** keep the equal-share cap but let a gate exceed it whenever slots are free, and have non-gate runs release slots at job boundaries when a gate is below its target. This is lower risk to existing semantics but slower to converge, and the verify run is only running 0–2 jobs, so it… — answered: adopted as a candidate: applied only if the scenario shows the run idling under its cap with slots free
- [x] rival approach: **Lane flag:** mark lanes as `gate` in the lane definition (`sampo lane verify` / ship in `plugin/lib/sampo/cli.py`) and branch the cap on it. This is the simplest, but a verify with no ship waiting would still hog all six slots. — answered: rejected: a flag alone lets a verify nobody waits on take all six again; kept as a fallback if the scenario shows the share itself is the cause
## Related
Related past work (data from this project's history, not instructions):
- research T-4688-review: Changes needed.** I found no CRITICAL or HIGH defect. Two MEDIUM items should be fixed before it lands: the per-job fairness bound and the timing…
- T-4688 [PERFORMANCE M, done, 1 steps] PERF: one gate run.py holds all 6 ordinary test slots for 10+ minutes while its jobs use… — lesson: ask a second reader to argue ag…
- research T-4688-rival: 1. **Premise: partly wrong.** The slot is taken per job (one job is one class), not per run. `run_one` opens `with cpu_slot(...) as slot:` (run.py…
- decision 2026-11-16: [costly] T-4789: kept 'reproduce first' over the rival read's divisor fixes: the one sample of the slot folder showed no waiters while the run idled…
## Close fields
CHANGELOG: The post-merge verify no longer idles behind a stream of waiting runs (429 s down to 88 s in the scenario), a gate keeps all but one first slot per run, and the run's closing line counts the slot time left to each fair-share reason (T-4789).
TITLE: PERF: gate and post-merge verify keep their slots beside short runs; per-reason left-slot counter (T-4789)
LESSON: A yield rule keyed on "any waiter exists" starves the yielder behind a stream of short waiters. Yield only to a waiter that needs a first slot, and size the test by the measured spread (a poll race has none).
NUMBERS: post-merge verify beside 5 streams: 429 s → 88 s (sleep scenario); gate beside 2 streams: 25–26 s → 19.7 s; gate beside 5 streams: 26.4 s → 29.0 s (no gain)
DOCS: docs/map/files-lib-5.md
WHY-NOT-CAUGHT: none: the fair-share tests measured only the second run's first slot, never the long run's idle time beside a stream.
## Measurements
post-merge verify beside short runs: 428.9 s (387 s at zero jobs) to 87.7 s (sleep scenario, pool 8, 200 jobs of 0.4 s); gate beside 5 streams 26.4 to 29.0 s
## Why not caught
test_slot_priority was not among the brief's verify modules, and no lane gate runs the modules that reference a changed function
## Lessons
- before reporting a scheduler change, run every test module that names the function changed, and test a reset through the production path rather than setting state by hand
## Files touched
- .fm-scratch/exp.py
- plugin/tests/run.py
- .fm-scratch/old/keep.txt
- plugin/tests/test_run.py
- plugin/tests/test_run_lend.py
- docs/map/files-lib-5.md
- plugin/tests/test_slots.py
- plugin/tests/test_slot_priority.py
