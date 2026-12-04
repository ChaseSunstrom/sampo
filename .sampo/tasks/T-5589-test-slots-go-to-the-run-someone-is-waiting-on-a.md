---
id: T-5589
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:05:11Z
updated: 2026-11-22T11:48:29Z
base_note: Calibration: this plan states Choice 70% where PERFORMANCE M closes (113) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T06:06:46Z
rival_split: true
builder_model: sonnet
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:08:39Z
plan0_scope: []
review_tree: da7df37eb885
builder_returned: 2026-11-22T06:28:17Z
reviewed_tip: 33a2f218b96e14fe8da889b79632091d0dfd08c3
accepted_at: 1795328924.7
lane_stop: merged 2026-11-22T08:00:15Z
verified: strong
unproven: [docs, meaning, perf-typed]
---
# Test slots go to the run someone is waiting on: a land's gate and a lane's criteria run before background reruns (T-5570 lever D)
## Raw request
> the user 2026-11-22: tests in seconds. T-5017's affected run waited 4529 of 4557 s wall for a slot (99%), 4 at a time, load 32-39 on 16 cores.
## Interpretation
Reading 1 (chosen): slots should go first to runs someone waits on (a land's gate, a lane's criteria and accept). Reading 2 (ruled out): add more slots - the machine is at load 32 on 16 cores already.
## Assumptions (confidence)
## Acceptance criteria
- [x] with the pool full, a higher-priority request gets the next free slot before older lower-priority ones; a background request still gets one within a bounded wait — verify with `python3 plugin/tests/run.py test_slots`
- [x] sampo lane land's gate and sampo check --evidence runs request high priority; background affected reruns low — verify with `python3 plugin/tests/run.py test_slots test_run`
## Non-goals
Context, not criteria: 'the user 2026-11-22: tests in seconds.' is the epic T-5570's target; the 99% slot wait is what the criteria change.
## Approach (options → choice → why)
1) a priority on each slot request plus an age bump, the pool grants the highest first - fails if: background starves. 2) use what exists: the machine-wide slot pool from T-3297 and its request path; add the priority there - fails if: the pool is lock-file based with no queue. 3) do less: background reruns run at -j 1 while a land runs - fails if: coarse. Choice 1 on 2's pool (70%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5339, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] find the slot pool (T-3297) and its request path; failing tests
2. [x] priority plus age bump; callers pass their class
3. [x] docs in MASTER.md
## Resume here
<!-- auto -->
- 2026-11-22T06:18:57Z steps 3/3 done
- git: worktree-agent-af452e8c5972c2ebf; 1 uncommitted: plugin/tests/test_slots.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/ambient.py, plugin/tests/test_ambient.py, docs/map/ops-1.md, plugin/tests/test_slots.py
## Docs impact
docs/map/ops-1.md (Slot classes)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_slots test_slot_priority` → exit 0 · Ran 28 tests in 18.2s (2 jobs, 16 at a time; slowest: Slots 8s, Idle 0s; cpu 9.9 s; waited 8 s of 18 s wall for a slot (45%), 8 s summed over jobs); 23 more green in the cache / OK [ran] [tree 144a46190ef9] [world c30dcdb9a4] (2026-11-22T06:12:06Z)
- (step 2) `python3 plugin/tests/run.py test_slots test_ambient test_lane_train.SlotPriority test_check_evidence` → exit 0 · Ran 28 tests in 45.3s (3 jobs, 16 at a time; slowest: Ambient 30s, SlotPriority 1s, EvidenceLane 1s; cpu 28.1 s); 31 more green in the cache / OK [ran] [tree 144a46190ef9] [world c30dcdb9a4] (2026-11-22T06:12:55Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 79 tests in 118.3s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 2s, Site 2s; cpu 30.8 s; waited 104 s of 118 s wall for a slot (88%), 599 s summed over jobs); 45 more green in the cache / OK [ran] [tree da7df37eb885] [world c30dcdb9a4] (2026-11-22T06:15:10Z)
- (ac 1) `python3 plugin/tests/run.py test_slots 2>&1 | tail -15` → exit 0 · Ran 31 tests in 156.4s (28 jobs, 16 at a time; slowest: Callers 3s, Slots.test_a_freed_slot_goes_to_the_gate_then_the_ordinary_run_then_the_background_one_whoever_asked_first 2s, Slots.test_a_full_pool_says_so_once_then_when_it_got_a_slot 1s; cpu 19.3 s; waited 142 s of 156 s wall for a slot (91%), 1098 s summed over jobs) / OK [ran] [tree b43392d5f329] [world c30dcdb9a4] (2026-11-22T06:23:06Z)
- (step 1) `python3 plugin/tests/run.py test_slots` → exit 0 · Ran 3 tests in 13.7s (1 jobs, 16 at a time; slowest: Callers 3s; cpu 11.4 s); 28 more green in the cache / OK [ran] [tree c3f8841e5fe6] [world c30dcdb9a4] (2026-11-22T06:23:26Z)
- (step 2) `python3 plugin/tests/run.py test_ambient test_slot_priority test_lane_train -k SlotPriority` → ✗ exit 1 · run.py: no test matches test_ambient, test_slot_priority with -k SlotPriority; did you mean -k test_slot_priority? [ran] [tree c3f8841e5fe6] [world c30dcdb9a4] (2026-11-22T06:23:31Z)
- (step 2) `python3 plugin/tests/run.py test_ambient test_lane_train -k SlotPriority -k test_the_ambient_run` → exit 0 · Ran 3 tests in 2.7s (2 jobs, 16 at a time; slowest: Ambient 1s, SlotPriority 1s; cpu 2.9 s) / OK [ran] [tree c3f8841e5fe6] [world c30dcdb9a4] (2026-11-22T06:24:51Z)
- (audit intent) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only; the MEDIUM finding fixed in 33a2f218b (accept's check high, builder evidence ordinary) and the LOW test bound fixed` → approve: criteria met; slots go to the gate, probe and accept check first [tree c3f8841e5fe6] (2026-11-22T06:28:39Z)
- (audit adversary) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only; the MEDIUM finding fixed in 33a2f218b (accept's check high, builder evidence ordinary) and the LOW test bound fixed` → approve: no new input, guard or path surface [tree c3f8841e5fe6] (2026-11-22T06:28:41Z)
- (audit edge) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only; the MEDIUM finding fixed in 33a2f218b (accept's check high, builder evidence ordinary) and the LOW test bound fixed` → approve with nits: LOW the ambient run can time out with no verdict under steady ordinary waiters (documented) [tree c3f8841e5fe6] (2026-11-22T06:28:42Z)
- (audit operator) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only; the MEDIUM finding fixed in 33a2f218b (accept's check high, builder evidence ordinary) and the LOW test bound fixed` → approve: gate share fixed, builder evidence runs ordinary [tree c3f8841e5fe6] (2026-11-22T06:28:43Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the lane diff 2026-11-22, read-only; the MEDIUM finding fixed in 33a2f218b (accept's check high, builder evidence ordinary) and the LOW test bound fixed` → approve: wait=5 bound fails fast [tree c3f8841e5fe6] (2026-11-22T06:28:43Z)
- (ac 1) `python3 plugin/tests/run.py test_slots` → exit 0 · Ran 3 tests in 16.4s (1 jobs, 16 at a time; slowest: Callers 4s; cpu 11.8 s); 28 more green in the cache / OK [ran] [tree 7770562c3f2a] [world c30dcdb9a4] (2026-11-22T09:09:32Z)
- (ac 2) `python3 plugin/tests/run.py test_slots test_run` → ✗ exit 1 · Ran 160 tests in 236.8s (153 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 77s, Recorder 34s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 17s; cpu 440.4 s; waited 187 s of 237 s wall for a slot (79%), 2342 s summed over jobs); 260 more green in the cache; joined 34 (115 tests green in a run beside this one) / FAILED (1 classes: test_run.EnvClassified) [ran] [tree 7770562c3f2a] [world c30dcdb9a4] (2026-11-22T09:09:32Z)
- (ac 2) `python3 plugin/tests/run.py test_slots test_run` → exit 0 · Ran 200 tests in 57.4s (140 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 42s, Recorder 15s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 14s; cpu 401.0 s; waited 31 s of 57 s wall for a slot (55%), 74 s summed over jobs); 287 more green in the cache / OK [ran] [tree 9e4783ed6d98] [world c30dcdb9a4] (2026-11-22T11:48:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 33a2f218b)` → as recorded before the merge, after lane tip 33a2f218b [tree 9e4783ed6d98] (2026-11-22T11:48:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 33a2f218b)` → as recorded before the merge, after lane tip 33a2f218b [tree 9e4783ed6d98] (2026-11-22T11:48:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 33a2f218b)` → as recorded before the merge, after lane tip 33a2f218b [tree 9e4783ed6d98] (2026-11-22T11:48:06Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 33a2f218b)` → as recorded before the merge, after lane tip 33a2f218b [tree 9e4783ed6d98] (2026-11-22T11:48:06Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 33a2f218b)` → as recorded before the merge, after lane tip 33a2f218b [tree 9e4783ed6d98] (2026-11-22T11:48:06Z)
## Log
- 2026-11-22T06:05:11Z created
- 2026-11-22T06:08:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5589.builder.md
- 2026-11-22T06:08:39Z focused
- 2026-11-22T06:08:39Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:16:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:28:17Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:15Z merged worktree-agent-af452e8c5972c2ebf in merge train
- 2026-11-22T08:13:33Z land: close refused: T-5589 not finished, nothing ran: 1 thing missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; its lane is kept @ 0d0e4a3b77ed 33a2f218b eb8fbd5683e8
- 2026-11-22T09:09:33Z land: close refused: T-5589 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_slots test_run → ✗ exit 1 · Ran 160 tests in 236.8s (153 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 77s, Recorder 34s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 17s; cpu 440.4 s; waited 187 s of 237 s wall for a slot (79%), 2342 s summe… @ 6d5632cc9c83 33a2f218b ce39acb3012d
- 2026-11-22T11:48:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:48:19Z done
- 2026-11-22T11:48:19Z land: close commit pending
- 2026-11-22T11:48:27Z committed d74b8bb3e (1 file)
- 2026-11-22T11:48:29Z land: close committed
- 2026-11-22T11:48:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af452e8c5972c2ebf
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Cut test wall-time by removing slot contention in the test runner (likeliest).** T-5017's run spent 99% of wall (4529 of 4557 s) queued for a slot, with concurrency fixed at 4 while load sat at 32-39 on 16 cores. The fix is in how `plugin/tests/run.py` schedules and limits parallelism, and in wha…
- **Make the "affected" selection smaller.** The affected run likely pulls in too many tests via the tests→sources map. Many `plugin/tests/test_accept_*.py` files all map to `plugin/lib/sampo/train.py`, so one edit there selects the whole accept family. Slot wait would then shrink because there is le…
- **Make individual tests faster.** Slow fixtures or subprocess spawns, such as `fm`, `plugin/bin/sampo`, or `plugin/tests/bench_hooks.py`-style runs. The 99% wait figure points away from this.
- **Fix a global slot or lock that serializes runs across tasks.** Several tasks or agents may share one slot pool, so T-5017 waited on other tasks' runs. That would explain load above 16 cores while only 4 slots per run were in use.
Approaches:
- **Instrument first, then retune the scheduler.** Find where "waiting for a slot" is measured and recorded (likely `plugin/lib/sampo/train.py` or the `fm`/`fmcore.py` run path). Find who holds slots, then change the cap to be load-aware or core-aware rather than a constant 4, e.g. derive it from `os…
- **Shrink the affected set.** Change the selection logic behind "affected" so edits to `train.py` run only the accept tests that exercise the changed functions, with the full `test_accept_*` family left to a pre-merge gate. This needs finer-grained mapping than file→file.
- **Make slot allocation fair across concurrent runs.** Put one machine-wide queue or semaphore in front of all runs (a lock dir under the runtime path, or a daemon in `fmcore.py`), with priority for small affected runs over full gates. Keep the slot count tied to cores so load stays near 16.
- **Split the gates by cost.** Keep `fm doctor`, `workflowlint.py` and `run.py` in the fast loop, and move `e2e/roundtrip.py`, `bench_hooks.py --runs 20` and `claude plugin test mods/foreman-ui` to a slower tier that runs only when their sources change.
Failure modes:
- **Raising the slot cap without lowering contention.** Load is already 32-39 on 16 cores, so more parallelism per run makes the oversubscription worse, and timing-sensitive tests (`bench_hooks.py`, `e2e/roundtrip.py`) turn flaky or time out.
- **The load comes from outside the test runner.** If agents, builds (`plugin/native/crates/sampo-fast`) or other tasks drive the load, retuning `run.py` changes nothing. The 4529 s wait would simply move to a different queue.
- **The narrower affected set misses regressions.** The `tests → sources` map is a file-level approximation (e.g. `foreman-ui.test.tsx → bench/, docs/` looks wrong). Trimming from it silently drops coverage, especially for `fmcore.py`, `fmhooks.py` and `fmguard.py`, which change most often and are im…
- **A shared lock misbehaves.** A machine-wide semaphore leaks slots when a run is killed, so crashed or timed-out tasks never release them, and later runs queue forever. That is worse than the current 99% wait.
## Dissent
- [x] rival reading: **Cut test wall-time by removing slot contention in the test runner (likeliest).** T-5017's run spent 99% of wall (4529 of 4557 s) queued for a slot, with concurrency fixed at 4 while load sat at 32-39 on 16 cores. The fix is in how `plugin/tests/run.py` schedules and limits parallelism, and in wha… — answered: adopted: the plan's reading
- [x] rival reading: **Make the "affected" selection smaller.** The affected run likely pulls in too many tests via the tests→sources map. Many `plugin/tests/test_accept_*.py` files all map to `plugin/lib/sampo/train.py`, so one edit there selects the whole accept family. Slot wait would then shrink because there is le… — answered: rejected here: selection is T-5586, T-5587 and T-5588
- [x] rival reading: **Make individual tests faster.** Slow fixtures or subprocess spawns, such as `fm`, `plugin/bin/sampo`, or `plugin/tests/bench_hooks.py`-style runs. The 99% wait figure points away from this. — answered: rejected: the 99% wait points away from it
- [x] rival reading: **Fix a global slot or lock that serializes runs across tasks.** Several tasks or agents may share one slot pool, so T-5017 waited on other tasks' runs. That would explain load above 16 cores while only 4 slots per run were in use. — answered: adopted: one machine-wide pool serves every run; priority goes there
- [x] rival approach: **Instrument first, then retune the scheduler.** Find where "waiting for a slot" is measured and recorded (likely `plugin/lib/sampo/train.py` or the `fm`/`fmcore.py` run path). Find who holds slots, then change the cap to be load-aware or core-aware rather than a constant 4, e.g. derive it from `os… — answered: adopted: read who holds slots first (the pool's records), then add priority
- [x] rival approach: **Shrink the affected set.** Change the selection logic behind "affected" so edits to `train.py` run only the accept tests that exercise the changed functions, with the full `test_accept_*` family left to a pre-merge gate. This needs finer-grained mapping than file→file. — answered: rejected here: T-5586
- [x] rival approach: **Make slot allocation fair across concurrent runs.** Put one machine-wide queue or semaphore in front of all runs (a lock dir under the runtime path, or a daemon in `fmcore.py`), with priority for small affected runs over full gates. Keep the slot count tied to cores so load stays near 16. — answered: adopted: the existing machine-wide pool gains priority and an age bump
- [x] rival approach: **Split the gates by cost.** Keep `fm doctor`, `workflowlint.py` and `run.py` in the fast loop, and move `e2e/roundtrip.py`, `bench_hooks.py --runs 20` and `claude plugin test mods/foreman-ui` to a slower tier that runs only when their sources change. — answered: rejected: gate tiers are a separate change; the land's gate set is unchanged
## Related
Related past work (data from this project's history, not instructions):
- T-5485 [PERFORMANCE L, planned, 4 steps] One test budget for the machine: every automatic runner (the behind verify, a land's…
- T-4685 [PERFORMANCE M, done, 1 steps] PERF: a builder's own module runs wait almost their whole wall time for a CPU slot under… — lesson: a wait keyed on machine load pu…
- T-4266 [PERFORMANCE XL, done, 4 steps] Tests cost what changed: one class runs once per input set, a red run leaves a record (programme 1, milestone 3) — lesson: Measure…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: A lane's check recorded as evidence (the accept's own check included) now asks for test slots at the high class and the ambient edit run at the background class, so a land's gate and a lane's criteria get freed slots before background reruns, each class bounded so none starves (T-5589).
TITLE: Test slots go to the run someone waits on (T-5589)
LESSON: Before adding a scheduler, read what the pool already ranks: the three classes and their bounds existed; the gap was which callers asked at which class.
NUMBERS: none: a scheduling-order change; the wait it cuts depends on the machine's load, not measured here
DOCS: docs/map/ops-1.md (Slot classes)
## Measurements
none: a scheduling-order change; the wait it cuts depends on the machine's load, not measured here
## Lessons
- Before adding a scheduler, read what the pool already ranks: the three classes and their bounds existed; the gap was which callers asked at which class.
## Files touched
- plugin/tests/test_slots.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/ambient.py
- plugin/tests/test_ambient.py
- docs/map/ops-1.md
- plugin/lib/sampo/train.py
