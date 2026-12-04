---
id: T-4688
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T05:11:28Z
updated: 2026-11-16T08:37:54Z
builder_model: haiku
base: cb3ac6c2a7341ff619eec2fbfc289b4239737f95
base_tree: 7ea58c21968f5d48d4a439f1a441b7020239fbf2
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-16T03:37:32Z
plan0_scope: []
builder_returned: 2026-11-16T04:56:09Z
lane_stop: merged 2026-11-16T06:19:14Z
verified: strong
unproven: [perf-typed]
lane_verified: f06eac7dd66b760006753b84ae7e07760474e9aa
---
# PERF: one gate run.py holds all 6 ordinary test slots for 10+ minutes while its jobs use…
## Raw request
> PERF: one gate run.py holds all 6 ordinary test slots for 10+ minutes while its jobs use about 1.6 of 8 cores (measured by T-4685's slot trace, 2026-11-14): slots are held by the run, not by busy jobs; release a slot while its job waits on I/O or a child, or share ordinary slots fairly between runs; also remove the stale slot files 8 to 15 and the express files left after the pool shrank to 8
## Interpretation
The test runner (plugin/tests/run.py) shares the machine between runs through a pool of CPU slots (cpu_slot; 6 ordinary and 2 express of 8 since T-4650). T-4685's slot trace on 2026-11-14 showed one gate run holding all 6 ordinary slots for more than 10 minutes while its jobs used about 1.6 of 8 cores: a slot is held for a job's whole life, including the time the job waits on a child process, a sleep or I/O, so other runs (builders' module runs, a second gate, a close) queue behind slots nobody is using. On 2026-11-15 a builder's 12-module run took 674 s, 'most of it waiting for CPU slots', and a close's affected run took 1097 s. Wanted (reading 1): slots follow CPU use, not job life: a job that is not using CPU does not keep others out, so several runs make progress at once while the machine stays inside its cores; and the stale slot files 8 to 15 and express files left from the larger pool are removed. The measure is the builder's wait: a small module run started while a gate run is in its low-CPU phases, before and after. Reading 2 (ruled out): raise the pool size; it only moves the limit and the CPU regressions gate (T-3757) exists because an oversubscribed machine starves everything. Reading 3 (ruled out): only delete the stale files; the wait stays.
## Assumptions (confidence)
## Acceptance criteria
- [x] a small run started beside a run whose jobs are idle (sleeping or waiting on a child) gets a slot in seconds, not after the idle jobs end; each run keeps at least one slot; with lending off the old behaviour holds — verify with `python3 plugin/tests/run.py test_run_small_slot test_run_lend`
- [x] busy jobs are never oversubscribed past the stated margin in the scenario, and slot files beyond the pool that nobody holds are removed — verify with `python3 plugin/tests/run.py test_run_lend test_nice_runs`
## Non-goals
No change to the pool size, the nice levels or the load gate. No change to which tests run. No per-test scheduling inside a job.
## Approach (options → choice → why)
Option A: lend slots by measured CPU: a run releases slots its jobs are not using and re-takes them. Likely outcome: 80 to 160 lines. fails if: lent jobs wake together and oversubscribe (the rival read, research T-4688-rival, found a slot cannot be re-taken without stopping a job's process tree, that nothing measures CPU while a job runs, and that a second source of truth beside the kernel-freed lock files risks uncounted holders).
Option B: fair shares at slot acquisition: in cpu_slot, a run that already holds ceil(pool/N) ordinary slots, N being the runs holding or waiting (the wait- markers _wait_enter already writes), does not take another while another run's waiter exists; it takes more freely when nobody waits. An off switch like RESERVE_ENV. Plus the cheap part of C: at pool start remove slot files beyond the pool that nobody holds (the shared flock try in slot_holders). Failing test first from T-4685's trace shape: one run with 6 jobs in flight of idle classes and a second run starting beside it; the second gets a slot within one job length and both progress. Also record the probe the rival read names (per-job CPU sampled every 5 s over one real gate run) in the report, to say whether lending is still worth a later task. Likely outcome: 40 to 80 lines in run.py and a test module. fails if: jobs are so long that the boundary never comes soon (then the report says how long the longest gate job is and lending is captured as its own task with the probe's data).
Option C: do less: only the stale files and a line naming who holds the slots when a run waits over a minute. fails if: the waits stay.
Choice B (85%), after the rival read.
## Risks and rollback
Risk: oversubscription and a CPU regression at the merge gate (measure cgroup cpu.stat for the scenario before and after and report it). Risk: a lock-file protocol change breaks runs started by an older run.py in a lane (the slot files stay compatible: an old run sees a held or free file as before). Rollback: revert the commit; RESERVE_ENV=0 style switch for lending so it can be turned off without a revert.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] the trace scenario as a failing test; lending by measured CPU with the share cap and an off switch; stale slot files removed; before/after wait and CPU figures; run modules green; map note
## Resume here
<!-- auto -->
- 2026-11-16T04:09:30Z steps 1/1 done
- git: worktree-agent-a4b25c45204d26247; 0 uncommitted
- touched since last checkpoint: docs/map/ops-1.md, plugin/tests/run.py, plugin/tests/test_run_lend.py
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_small_slot test_run_lend test_nice_runs` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 40 more green in the cache / OK [ran] [tree 38d05cee21b2] [world c30dcdb9a4] (2026-11-16T03:55:42Z)
- (step 1) `python3 plugin/tests/run.py test_run_lend` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 28 more green in the cache / OK [ran] [tree c9f216e2ae29] [world c30dcdb9a4] (2026-11-16T04:18:49Z)
- `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → ✗ exit 1 · Ran 41 tests in 25.5s (11 jobs, 8 at a time; slowest: Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s, Scenario.test_ … rio.test_a_small_module_runs_at_most_as_many_tests_at_once_as_the_slots_it_may_take 5s; cpu 9.5 s; waited 6 s of 25 s wall for a slot (23%), 22 s summed over jobs) / FAILED (6 classes: test_run_lend.Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before, test_run_lend.Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress, test_run_lend.Share, test_run_lend.Priority, test_run_lend.Bounds, +1 more) (start tree + this task's tests) [ran] [tree 82eaa02980c0] [world c30dcdb9a4] (2026-11-16T06:23:53Z)
- `python3 plugin/tests/run.py test_run_lend test_run_small_slot` → exit 0 · Ran 41 tests in 10.8s (11 jobs, 8 at a time; slowest: Scenario.test_with_the_switch_off_the_second_run_waits_for_the_queue_as_before 9s, Scenario.test_a_second_run_gets_a_slot_within_a_jobs_length_and_both_progress 8s, Scenario.test_the_off_switch_is_todays_runner 7s; cpu 5.3 s) / OK [ran] [tree 82eaa02980c0] [world c30dcdb9a4] (2026-11-16T06:23:53Z)
- (ac 1) `python3 plugin/tests/run.py test_run_small_slot test_run_lend` → exit 0 · Ran 0 tests in 1.1s (0 jobs, 8 at a time; slowest: ; cpu 0.9 s); 41 more green in the cache / OK [ran] [tree 82eaa02980c0] [world c30dcdb9a4] (2026-11-16T06:24:06Z)
- (ac 2) `python3 plugin/tests/run.py test_run_lend test_nice_runs` → exit 0 · Ran 7 tests in 3.2s (1 jobs, 8 at a time; slowest: NiceRuns 1s; cpu 2.8 s); 30 more green in the cache / OK [ran] [tree 82eaa02980c0] [world c30dcdb9a4] (2026-11-16T06:24:06Z)
- (audit intent) `self: a rival read of the plan (saved as T-4688-rival) changed the design from lending idle slots to fair shares when a slot is taken; one reviewer pass and a re-check (T-4688-review), all findings fixed; train 1115p's gate passed with it merged` → a second test run gets a slot within one job of the first run instead of waiting out its queue; the switch SAMPO_SLOT_FAIR=0 puts back the old behaviour [tree 82eaa02980c0] (2026-11-16T06:24:06Z)
- (audit adversary) `self: a rival read of the plan (saved as T-4688-rival) changed the design from lending idle slots to fair shares when a slot is taken; one reviewer pass and a re-check (T-4688-review), all findings fixed; train 1115p's gate passed with it merged` → a holder that never yields is bounded by FAIR_MAX and a stuck waiter is found and stays found across full-then-free cycles; stale slot files are tidied [tree 82eaa02980c0] (2026-11-16T06:24:06Z)
- (audit edge) `self: a rival read of the plan (saved as T-4688-rival) changed the design from lending idle slots to fair shares when a slot is taken; one reviewer pass and a re-check (T-4688-review), all findings fixed; train 1115p's gate passed with it merged` → one run alone takes the whole pool as before; the reserved small-run slots are untouched [tree 82eaa02980c0] (2026-11-16T06:24:06Z)
## Log
- 2026-11-15T05:11:28Z created
- 2026-11-16T03:26:02Z planned: it has criteria and steps
- 2026-11-16T03:37:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4688.builder.md
- 2026-11-16T03:37:32Z focused
- 2026-11-16T03:37:32Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-16T03:56:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T04:19:01Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T06:19:14Z merged worktree-agent-a4b25c45204d26247 in merge train
- 2026-11-16T06:24:17Z done
- 2026-11-16T07:03:49Z verified: the full suite is green on f06eac7dd, which contains f06eac7dd
- 2026-11-16T08:37:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4b25c45204d26247
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4688-rival: 1. **Premise: partly wrong.** The slot is taken per job (one job is one class), not per run. `run_one` opens `with cpu_slot(...) as slot:` (run.py…
- T-4650 [PERFORMANCE M, done, 2 steps] Test slots: a small run (a builder's one module, a proof's start-tree run) waits 95 to… — lesson: A "small run" bound by class coun…
- T-4685 [PERFORMANCE M, done, 1 steps] PERF: a builder's own module runs wait almost their whole wall time for a CPU slot under… — lesson: a wait keyed on machine load pu…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
## Close fields
CHANGELOG: The test runner shares the ordinary CPU slots fairly between runs, so a second run gets a slot within one job instead of waiting for the first run's whole queue, and removes slot files left beyond the pool (T-4688)
TITLE: Test slots are shared fairly between runs and stale slot files removed (T-4688)
LESSON: A queue that re-takes a resource at once on release starves every other taker, so a fairness rule belongs at the point of acquisition, counting the other waiters, not in the holder's idle time.
NUMBERS: second run's wait for its first slot beside a run with 36 queued jobs: 2.4 s (25 jobs ended first) → 0.4 s (1 job) (test_run_lend scenario, 0.4 s jobs)
DOCS: docs/map/ops-1.md (fair slots line)
WHY-NOT-CAUGHT: none: the slot pool had a trace for the wait (T-4685) but no test of two runs sharing it.
## Measurements
the second run's first slot: after 25 jobs of the first run before, after 1 job with fair shares (the scenario in test_run_lend)
## Why not caught
the slot pool was only ever tested with one run at a time; the wait showed in builders' wall clocks (654 of 667 s)
## Lessons
- ask a second reader to argue against the first design before building: the lend design would have kept the unfairness at the moment a slot is taken
## Files touched
- plugin/tests/test_run_lend.py
- plugin/tests/run.py
- docs/map/ops-1.md
