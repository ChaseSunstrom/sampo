---
id: T-7244
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_parallel.py]
depends_on: []
source: user
created: 2026-11-27T08:25:05Z
updated: 2026-11-27T09:55:39Z
asked: derived
lane_branch: foreman/T-7244
base: 81bedeeafb67c141d702f7b4eac5247ff9262d9d
base_tree: b458449c9f79db72de6acec0d3958168bf469b15
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T08:43:20Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
review_tree: 09923628b543
ptier: small
ptier_why: M, 1 file(s), 10 changed lines, linked tests
verified: strong
lane_stop: merged 2026-11-27T09:55:37Z
---
# Runner starts each lane itself before its session; a kept lane with work is never a miss
## Raw request
> Runner starts each lane itself before its session; a kept lane with work is never a miss
## Interpretation
Reading 1 (chosen): the runner itself causes the stops — its sessions' lane starts time out in the hook's 10 s budget under load, those sessions count as misses, and kept lanes with work count as misses unless resumed; fix the runner so a start problem is never a session miss. Reading 2 (ruled out): the host is simply too loaded and the runner should run fewer lanes — ruled out because 9 of 16 slots run and each miss is a lane-start timeout or a kept lane with commits, not a session that did nothing.
## Assumptions (confidence)
## Acceptance criteria
- [x] a kept lane with work that is not resumed never trips the breaker — verify with `python3 plugin/tests/run.py test_serve -k test_kept_lanes_with_work_that_are_not_resumed`
- [x] a refused lane start blocks the task with its reason and spawns no session — verify with `python3 plugin/tests/run.py test_serve -k RefusedStartBlocks`
- [x] a lane start that times out or meets a busy lock is asked again, held after 3, never blocks or spends a session — verify with `python3 plugin/tests/run.py test_serve test_parallel -k busy`
- [x] the runner's own lane start records lane_started, returns a gate refusal with its reason, and kills a hung start — verify with `python3 plugin/tests/run.py test_serve -k StartInLane`
## Non-goals
## Approach (options → choice → why)
1) Raise the hook's LANE_START_S from 10 s to 30 s only. Likely outcome: fewer timeouts, but each start still runs inside a paid session, a refusal under lock contention still goes unrecorded, and a miss still stops the pool; fails if: load stays at 50.
2) Use what exists: serve._fm() already runs fm verbs as children with a timeout, and lanes.start records start_refused; the runner calls 'fm lane start ID' itself (FOREMAN_SESSION_ID=lane-ID, SAMPO_LANE_CHILD=1, 120 s) before spawning the session: refused → block with the reason, no session; busy → defer the slot, uncounted; and ended() counts a kept lane with work as worked whether or not it is resumed. Likely outcome: no more breaker stops from start timeouts or kept lanes; fails if: the hook still tries a second start (it is a no-op once lane_started is stamped).
3) Drop the breaker. Likely outcome: the runner never stops; fails if: the session command is truly broken, it then burns every task in the queue.
Choice 2 (85%): the start happens once outside the session budget, its reason is always recorded, and the breaker still trips on sessions that do nothing.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_parallel.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/tests/test_train_hooksmoke.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] failing tests for the three cases in test_serve.py
2. [x] _start_in_lane helper and its call in start(); ended() counts a kept lane with work as worked
3. [x] run test_serve whole; prove red→green
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_serve -k RefusedStartBlocks` → ✗ exit 1 · Ran 3 tests in 7.6s (3 jobs, 16 at a time; slowest: RefusedStartBlocks.test_a_refused_lane_start_blocks_each_task_with_its_reason_before_any_session 3 … fusedStartBlocks.test_sessions_that_stop_unfinished_with_work_in_their_lanes_never_stop_the_run 1s; cpu 8.8 s) / FAILED (3 classes: test_serve.RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run, test_serve.RefusedStartBlocks.test_a_refused_lane_start_blocks_each_task_with_its_reason_before_any_session, test_serve.RefusedStartBlocks.test_sessions_that_stop_unfinished_with_work_in_their_lanes_never_stop_the_run) (start tree + this task's tests) [ran] [tree 09923628b543] [world c30dcdb9a4] (2026-11-27T08:43:42Z)
- `python3 plugin/tests/run.py test_serve -k RefusedStartBlocks` → exit 0 · Ran 3 tests in 3.1s (3 jobs, 16 at a time; slowest: RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run 2s, RefusedStartBlocks.test_a_refused_lane_start_blocks_each_task_with_its_reason_before_any_session 2s, RefusedStartBlocks.test_sessions_that_stop_unfinished_with_work_in_their_lanes_never_stop_the_run 1s; cpu 5.5 s) / OK [ran] [tree 09923628b543] [world c30dcdb9a4] (2026-11-27T08:43:42Z)
- (step 1) `python3 plugin/tests/run.py test_serve test_parallel -k busy` → exit 0 · Ran 3 tests in 8.3s (3 jobs, 16 at a time; slowest: Parallel.test_a_busy_lane_start_is_asked_again_and_the_task_runs 4s, Parallel.test_a_lane_start_that_stays_busy_is_held_this_run_never_blocked 2s, StartInLane 1s; cpu 4.7 s) / OK [ran] [tree 09923628b543] [world c30dcdb9a4] (2026-11-27T08:43:55Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k StartInLane` → exit 0 · Ran 3 tests in 3.8s (1 jobs, 16 at a time; slowest: StartInLane 2s; cpu 2.1 s) / OK [ran] [tree 09923628b543] [world c30dcdb9a4] (2026-11-27T08:44:00Z)
- (audit intent) `sampo:fm-reviewer a3e12c20b85f82749` → approve with nits, 1 finding [tree 09923628b543] (2026-11-27T08:59:33Z)
- (audit adversary) `sampo:fm-reviewer a3e12c20b85f82749` → approve with nits, 1 finding [tree 09923628b543] (2026-11-27T08:59:33Z)
- (audit edge) `sampo:fm-reviewer a3e12c20b85f82749` → approve with nits, 2 findings [tree 09923628b543] (2026-11-27T08:59:33Z)
- (step 3) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 113 tests in 162.7s (95 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 11s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 11s; cpu 168.5 s; waited 132 s of 163 s wall for a slot (81%), 1659 s summed over jobs; left free slots to others: a priority run 38 s of 163 s wall); 27 more green in the cache / OK [ran] [tree 1be8c1b38c48] [world c30dcdb9a4] (2026-11-27T09:11:28Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k test_kept_lanes_with_work_that_are_not_resumed` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 16 at a time; slowest: RefusedStartBlocks 3s; cpu 3.7 s) / OK [ran] [tree 1be8c1b38c48] [world c30dcdb9a4] (2026-11-27T09:45:03Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RefusedStartBlocks` → exit 0 · Ran 3 tests in 9.7s (1 jobs, 16 at a time; slowest: RefusedStartBlocks 8s; cpu 7.7 s) / OK [ran] [tree 1be8c1b38c48] [world c30dcdb9a4] (2026-11-27T09:45:03Z)
- (ac 3) `python3 plugin/tests/run.py test_serve test_parallel -k busy` → exit 0 · Ran 3 tests in 5.5s (3 jobs, 16 at a time; slowest: Parallel.test_a_busy_lane_start_is_asked_again_and_the_task_runs 4s, Parallel.test_a_lane_start_that_stays_busy_is_held_this_run_never_blocked 2s, StartInLane 1s; cpu 4.7 s) / OK [ran] [tree 1be8c1b38c48] [world c30dcdb9a4] (2026-11-27T09:45:03Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k StartInLane` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 16 at a time; slowest: StartInLane 2s; cpu 2.0 s) / OK [ran] [tree 1be8c1b38c48] [world c30dcdb9a4] (2026-11-27T09:45:03Z)
- `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:11:28Z [ran] [tree 1be8c1b38c48] [world c30dcdb9a4] (2026-11-27T09:45:03Z)
- (audit intent) `one sampo:fm-reviewer pass over 279fb5cdc..7a8aaadf4 (research T-7244-review): approve with nits, no HIGH; the refusal reason now goes through c.plain; the sync-start and lock-swallow nits captured into T-5213 and T-7190` → the pool starts the lane (sampo lane start) before the session, so the hook's 10 s start child never decides it; tests cover a started, a kept-with-work and a refused lane [tree 1be8c1b38c48] (2026-11-27T09:45:03Z)
- (audit adversary) `one sampo:fm-reviewer pass over 279fb5cdc..7a8aaadf4 (research T-7244-review): approve with nits, no HIGH; the refusal reason now goes through c.plain; the sync-start and lock-swallow nits captured into T-5213 and T-7190` → the refusal reason can carry git stderr; it is c.plain'd before stdout and the brief (fixed, 7a8aaadf4) [tree 1be8c1b38c48] (2026-11-27T09:45:03Z)
- (audit edge) `one sampo:fm-reviewer pass over 279fb5cdc..7a8aaadf4 (research T-7244-review): approve with nits, no HIGH; the refusal reason now goes through c.plain; the sync-start and lock-swallow nits captured into T-5213 and T-7190` → a refused start with no record is held, not blocked, bounded by the hold count; a resumed lane that crashes at once is bounded by RECOVERIES_MAX [tree 1be8c1b38c48] (2026-11-27T09:45:03Z)
- `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T09:45:03Z [ran] [tree 1be8c1b38c48] [world c30dcdb9a4] (2026-11-27T09:54:35Z)
- (audit intent) `one sampo:fm-reviewer pass over 279fb5cdc..7a8aaadf4 (research T-7244-review): approve with nits, no HIGH; the refusal reason now goes through c.plain; the sync-start and lock-swallow nits captured into T-5213 and T-7190` → the pool starts the lane (sampo lane start) before the session, so the hook's 10 s start child never decides it; tests cover a started, a kept-with-work and a refused lane [tree 1be8c1b38c48] (2026-11-27T09:54:35Z)
- (audit adversary) `one sampo:fm-reviewer pass over 279fb5cdc..7a8aaadf4 (research T-7244-review): approve with nits, no HIGH; the refusal reason now goes through c.plain; the sync-start and lock-swallow nits captured into T-5213 and T-7190` → the refusal reason can carry git stderr; it is c.plain'd before stdout and the brief (fixed, 7a8aaadf4) [tree 1be8c1b38c48] (2026-11-27T09:54:35Z)
- (audit edge) `one sampo:fm-reviewer pass over 279fb5cdc..7a8aaadf4 (research T-7244-review): approve with nits, no HIGH; the refusal reason now goes through c.plain; the sync-start and lock-swallow nits captured into T-5213 and T-7190` → a refused start with no record is held, not blocked, bounded by the hold count; a resumed lane that crashes at once is bounded by RECOVERIES_MAX [tree 1be8c1b38c48] (2026-11-27T09:54:35Z)
## Log
- 2026-11-27T08:25:05Z created
- 2026-11-27T08:25:09Z lane: ~/.claude/foreman.lanes/T-7244 on foreman/T-7244
- 2026-11-27T08:43:20Z focused
- 2026-11-27T08:43:20Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T08:43:30Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_parallel.py']
- 2026-11-27T08:43:30Z scope: test_parallel.py holds the pool-level busy-start tests (run_pool patches _start_in_lane)
- 2026-11-27T09:54:37Z affected tests waived: the 5 red classes are trunk reds on foreman/build 81bedeeaf, identical there: test_hooks Stop/SessionStart/StartRefusedPlanVerbs (T-7279), test_bench_hooks HotPathImports (ambient.py imports hashlib a
- 2026-11-27T09:54:41Z done
- 2026-11-27T09:54:49Z committed 1ba1769f1 (1 file)
- 2026-11-27T09:55:37Z merged foreman/T-7244 in merge train
- 2026-11-27T09:55:39Z lane removed: ~/.claude/foreman.lanes/T-7244 (branch foreman/T-7244 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- T-3249 [FEATURE M, blocked, 2 steps] Drive's Stop-hook continuation runs Kalevala rounds too (T-3082 criterion 3's drive…
- research local-builder-timing-2026-11-22: Three headless local builder runs (`sampo code --task ID --model <local profile> --lane --plain --restart --deadline 1800`) [st…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Why not caught
the hook's 10 s lane-start child under load had no runner-level test
## Lessons
- a step a hook does under a timeout belongs to the runner when the runner depends on it: under load the hook's child dies silently and the run reads it as a miss
## Files touched
- plugin/lib/sampo/serve.py
