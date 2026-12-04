---
id: T-4650
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T14:54:21Z
updated: 2026-11-14T19:42:42Z
builder_model: haiku
base: cf3688b60525bb00c4bed6f73ed894a3bdeaab18
base_tree: 1b85d8da7087d08b6ee23c1ca47361cc115fcc06
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-14T17:51:14Z
plan0_scope: []
builder_returned: 2026-11-14T18:08:33Z
lane_stop: merged 2026-11-14T19:37:37Z
verified: strong
unproven: [docs, meaning, perf-typed]
lane_verified: 0bc8b487fd6e450e7b96b3005e6032d739160c25
---
# Test slots: a small run (a builder's one module, a proof's start-tree run) waits 95 to…
## Raw request
> Test slots: a small run (a builder's one module, a proof's start-tree run) waits 95 to 99% of its wall clock behind gates (2026-11-14: 13 tests, under 1 s of work, 411 s wall; a 14-module run 41 minutes for 9 minutes of CPU). Reserve one or two of the shared slots for runs under a small size (by module count or the shared per-class times from T-4268), so a builder's red-green loop is seconds while gates keep the rest; measure a builder's module wall clock under two gates before and after (part of T-4266's step 4)
## Interpretation
Reading 1 (chosen): plugin/tests/run.py shares a fixed pool of test slots between every run on the machine. Measured 2026-11-14 under two or three gates: a builder's 13-test module with under 1 s of work took 411 s of wall clock (98% waiting for a slot); a 14-module run took 41 minutes for 9 minutes of CPU; a proof's start-tree run of 10 tests took 337 s. The builders' red-green loop, the thing that decides how fast a task is built, queues behind suites of thousands of tests whose own clock barely notices one slot. Wanted: a small run gets a slot quickly while gates keep the bulk: one or two slots of the pool are reserved for (or can be taken first by) runs under a small size, the size judged from what the runner already knows (module or class count of the selection, and the shared per-class times of T-4268 where known), with the total number of test processes at once unchanged (CPU cap respected). Measured before and after in one fixed scenario. Reading 2 (ruled out): raise the pool; the machine is already over its CPUs and the user capped this session's share. Reading 3 (ruled out): priority by niceness only; a niced gate still holds every slot.
## Assumptions (confidence)
## Acceptance criteria
- [x] the measured scenario (two pool-filling runs, then a one-class run) is recorded before any edit and after: the small run's wait falls to a few seconds, a large run never takes the reserved slot, the number of test processes at once never exceeds the pool, and the off switch restores today's behaviour — verify with `python3 plugin/tests/run.py test_run_small_slot`
## Non-goals
The pool's size and the CPU cap are unchanged; no test is skipped or reordered within a run; the load gate is untouched; gates' results are unchanged.
## Approach (options → choice → why)
1) use what exists: run.py's slot files and its priority marker, the per-class times record (T-4268), the 'waited N s of M s wall for a slot' line the runner already prints. A run whose selection is small (a threshold in classes and in known seconds, both constants with the measurement beside them) may take a reserved slot; large runs never take the reserved ones; when no small run wants them for a while they are not lent out (lending brings the wait back). Measure (the first step, before any edit): a scenario script in the test that starts two large fixture runs filling the pool and then a one-class run, and records the small run's wait; the same after. Tests in plugin/tests/test_run_small_slot.py: the small run starts within a bound while the pool is full of large runs; a large run cannot take the reserved slot; the count of test processes at once never exceeds the pool; with the switch off the behaviour is as before. Likely outcome: a builder's module waits seconds; gates lose at most the reserved share (1 or 2 of 16); fails if: many small runs at once queue on the reserved slots (then they also compete for the ordinary ones as today, never worse than before). 2) shortest-job-first for the whole pool by known times. Likely outcome: best mean wait; fails if: a long gate starves under a stream of small runs and the order needs fairness ageing. 3) do less: let a waiting small run pre-empt at the next free slot (front of the queue), no reservation. Likely outcome: shorter waits when slots turn over quickly; fails if: every slot holds a 100 s class. Choice 1 (80%).
## Risks and rollback
Risk: gates slow down by the reserved share; measured in the same scenario and reported; a switch (environment variable beside the runner's others) turns it off. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, plugin/tests/test_run_cache.py, docs/map/ops-1.md, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] the scenario measured on the untouched runner, numbers in the report
2. [x] failing tests in plugin/tests/test_run_small_slot.py; the reserved slot and the size judgement; test_run, test_run_cache, test_run_record and test_run_join green; the scenario measured again; map note in the map file that describes run.py
## Resume here
<!-- auto -->
- 2026-11-14T17:59:12Z step 2/2: failing tests in plugin/tests/test_run_small_slot.py; the reserved slot and the size judgement; test_run, test_run_cache, test_run_record and test_run_join green; the scenario measured again; map note in the map file that describes run.py
- git: worktree-agent-ae2ee927d4f832aa6; 2 uncommitted: plugin/tests/run.py, plugin/tests/test_run_small_slot.py
- touched since last checkpoint: .fm-scratch/recs.py, plugin/tests/test_run_small_slot.py, plugin/tests/run.py
## Docs impact
docs/map/ops-1.md (slot pool line, T-4650 note)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_small_slot -k one_class` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 8 at a time; slowest: Scenario 2s; cpu 1.1 s) / OK [ran] [tree 0a5439171c34] [world c30dcdb9a4] (2026-11-14T17:58:48Z)
- (ac 1) `python3 plugin/tests/run.py test_run_small_slot` → exit 0 · Ran 11 tests in 27.5s (5 jobs, 8 at a time; slowest: Scenario.test_the_off_switch_is_todays_runner 8s, Scenario.test_a_small_module_runs_at_most_as_many_tests_at_once_as_the_slots_it_may_take 5s, Scenario.test_measure_a_module_of_four_classes 2s; cpu 7.8 s; waited 19 s of 27 s wall for a slot (70%), 65 s summed over jobs) / OK [ran] [tree ef6cb0c593a2] [world c30dcdb9a4] (2026-11-14T18:00:48Z)
- (step 2) `python3 plugin/tests/run.py test_run_small_slot` → exit 0 · Ran 11 tests in 27.5s (5 jobs, 8 at a time; slowest: Scenario.test_the_off_switch_is_todays_runner 8s, Scenario.test_a_small_module_runs_at_most_as_many_tests_at_once_as_the_slots_it_may_take 5s, Scenario.test_measure_a_module_of_four_classes 2s; cpu 7.8 s; waited 19 s of 27 s wall for a slot (70%), 65 s summed over jobs) / OK [ran] [tree ef6cb0c593a2] [world c30dcdb9a4] (2026-11-14T18:00:48Z)
- (step 2) `python3 plugin/tests/run.py test_run_small_slot` → exit 0 · Ran 11 tests in 30.7s (5 jobs, 8 at a time; slowest: Scenario.test_the_off_switch_is_todays_runner 8s, Scenario.test_a_small_module_runs_at_most_as_many_tests_at_once_as_the_slots_it_may_take 5s, Scenario.test_measure_a_module_of_four_classes 2s; cpu 7.3 s; waited 20 s of 31 s wall for a slot (65%), 55 s summed over jobs) / OK [ran] [tree 337795ab12a8] [world c30dcdb9a4] (2026-11-14T18:02:07Z)
- (audit self) `run.py diff read from the main checkout: reserved(n) keeps min(2, n//4) top slots for small runs, lanes(n) splits the names, small_selection also counts up to 8 classes with at most 15 s of expected work (job_seconds, lifted out of plan), SAMPO_SLOT_RESERVE=0 restores the old express files and bound` → pass: test_run_small_slot 11 tests green, the older slot modules and test_run green in the lane; wait on the fixture from over 30 s to 0.2 s [tree cf6f41406b4d] (2026-11-14T18:09:45Z)
- (audit intent) `asked: a builder's small module must not queue minutes behind full gates, the processes at once stay within the pool, an off switch` → pass; cost accepted and to be measured in T-4266 step 4: gates lose 2 of 16 slots (12.5%) when no small run is waiting [tree cf6f41406b4d] (2026-11-14T18:09:45Z)
- (audit operator) `a pool under 4 slots keeps the old behaviour; a third small run still runs unslotted after 20 s as before; the switch is the operator's, not a test's` → pass with one open point logged: one-class runs that waited about 300 s today are not explained by this change [tree cf6f41406b4d] (2026-11-14T18:09:46Z)
- (ac 1) `python3 plugin/tests/run.py test_run_small_slot` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 11 more green in the cache / OK [ran] [tree f2bff77d0018] [world c30dcdb9a4] (2026-11-14T19:39:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 146a9ada0)` → as recorded before the merge, after lane tip 146a9ada0 [tree f2bff77d0018] (2026-11-14T19:39:41Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 146a9ada0)` → as recorded before the merge, after lane tip 146a9ada0 [tree f2bff77d0018] (2026-11-14T19:39:41Z)
## Log
- 2026-11-14T14:54:21Z created
- 2026-11-14T14:56:02Z planned: it has criteria and steps
- 2026-11-14T17:50:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4650.builder.md
- 2026-11-14T17:51:14Z focused
- 2026-11-14T17:51:14Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-14T18:08:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T19:37:37Z merged worktree-agent-ae2ee927d4f832aa6 in merge train
- 2026-11-14T19:40:10Z done
- 2026-11-14T19:40:17Z committed fe60dd4a4 (1 file)
- 2026-11-14T19:40:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae2ee927d4f832aa6
- 2026-11-14T19:42:42Z verified: the full suite is green on bae39d072, which contains 0bc8b487f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4247 [PERFORMANCE M, done, 3 steps] A small test run never waits behind a gate: one or two test classes take an express slot at once — lesson: A throttle that defers t…
- T-4266 [PERFORMANCE XL, planned, 4 steps] Tests cost what changed: one class runs once per input set, a red run leaves a record (programme 1, milestone 3)
- T-4269 [PERFORMANCE M, done, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once — lesson: A verdict tha…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
- similar finished tasks took 3–5 steps
## Close fields
CHANGELOG: A small run (up to 8 classes of little work) takes a reserved pool slot, so a builder's module no longer waits minutes behind full gates (T-4650).
TITLE: A small run takes a reserved pool slot instead of queuing behind gates (T-4650)
LESSON: A "small run" bound by class count alone misses the common builder module of 3 to 10 classes; judge size by expected work, and carve the express capacity out of the pool so the concurrency cap holds.
NUMBERS: small-run wait with the pool full: at least 30 s (killed at the limit) → 0.2 s (same 4-class, 12-test fixture, pool of 8, two large runs holding slots)
DOCS: docs/map/ops-1.md (slot pool line, T-4650 note)
WHY-NOT-CAUGHT: none: T-4247 and T-4536 tested only the one- and two-class case, and no test ran a 3-or-more-class module against a full pool.
## Measurements
small-run wait with the pool full: at least 30 s (killed at the limit) → 0.2 s (same 4-class, 12-test fixture, pool of 8, two large runs holding slots)
## Why not caught
none: T-4247 and T-4536 tested only the one- and two-class case, and no test ran a 3-or-more-class module against a full pool.
## Lessons
- A "small run" bound by class count alone misses the common builder module of 3 to 10 classes; judge size by expected work, and carve the express capacity out of the pool so the concurrency cap holds.
## Files touched
- .fm-scratch/recs.py
- plugin/tests/test_run_small_slot.py
- plugin/tests/run.py
- docs/map/ops-1.md
