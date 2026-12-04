---
id: T-9715
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-12-01T22:24:02Z
updated: 2026-12-02T22:16:48Z
asked: derived
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: ccf71c3514cf2c810fcd308ed11cda1b755f2307
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T00:17:05Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 188 changed lines; no linked test for plugin/lib/sampo/cli.py
verified: strong
review_tree: a20f32a3a176
deferred_to: T-9744
deferred_tree: a20f32a3a176
reviewed_tip: 8924b539d02f34bf19d5d395df0b3c80835b64e5
accepted_tip: 8924b539d02f34bf19d5d395df0b3c80835b64e5
accepted_at: 1796171289.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T14:59:48Z
lane_stop_tip: 8924b539d02f34bf19d5d395df0b3c80835b64e5
recoveries: [run_unfinished@2026-12-02T03:19:21Z]
builder_returned: 2026-12-02T04:15:00Z
returned_tip: 8924b539d02f34bf19d5d395df0b3c80835b64e5
run_kept: ~/.claude/foreman.lanes/T-9715
resume_why: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first)
---
# A runner near its --max leaves its free slots empty while runnable work waits, and nothing can raise a live run's cap
## Raw request
> A runner near its --max leaves its free slots empty while runnable work waits, and nothing can raise a live run's cap
## Interpretation
Reading 1 (taken): a run started with a small --max (60) counts finished tasks across re-execs (the handoff carries finished, the re-exec keeps orig_argv), so near its cap width = min(parallel, pool cap, max - finished) falls to 1-2 while 30 slots idle and runnable work waits for hours; a second sampo run is refused by run.lock, so nothing can widen it short of killing it. The fix: a project-meta run cap the pool re-reads each tick (the larger of argv --max and the meta cap), set by sampo run --max N when a runner is live, plus one line when --max holds the room at 0. Reading 2 (ruled out): stop counting finished across re-execs; ruled out because --max is the person's bound on a night's tasks and a re-exec must not reset it.
## Assumptions (confidence)
## Acceptance criteria
- [x] A pool whose room is held to 0 by --max while runnable tasks wait prints one line naming it (--max N reached, K runnable wait, how to raise it), once per change, not per tick — verify with `python3 plugin/tests/run.py test_serve -k MaxCapRaise`
- [x] sampo run --max N on a project whose runner is live raises that runner's cap instead of starting a second runner: the live pool reads the new cap at its next tick, a re-exec keeps it, and the command exits 0 naming the old and new cap — verify with `python3 plugin/tests/run.py test_serve -k MaxCapRaise`
- [x] A cap below the live run's finished plus live count is refused with the numbers, never shrinking a live run — verify with `python3 plugin/tests/run.py test_serve -k MaxCapRaise`
## Non-goals
## Approach (options → choice → why)
1. Meta cap: sampo run --max N with run.lock held by a live runner writes meta run_cap={pid, max: N} under the project lock and exits 0 naming old and new cap (refused with the numbers when N < finished + live); the pool reads it each tick as cap = max(args.max, meta cap for this pid), so re-execs keep it (same pid after execv); the capped-room line prints once per (cap, runnable) change; likely outcome: a live runner widens within one tick. 2. A signal (SIGUSR2) asking the runner to re-read argv from a file; fails if: signals beside the T-0436 panic checks race the pool. 3. Do less: only the capped-room line; fails if: the person still has no way to raise it. 4. Use what exists: c.read_meta/c.write_meta and the run.lock pid already name the live runner; no new store; fails if: the meta write races the pool's own meta writes, so write under the project lock. Choice 1 built on 4 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Failing tests in test_serve class MaxCapRaise on a fixture project: a pool at finished=max-1 with 3 runnable tasks (the line, once); the raise path with a fake live runner holding run.lock (meta written, exit 0, the pool's next width uses it); the refused shrink
2. [x] serve.py: the meta run cap read each tick beside _pool_cap and kept across re-exec, the live-runner raise path where run.lock refuses today, the capped-room line
## Resume here
<!-- auto -->
- 2026-12-02T00:20:35Z step 2/2: serve.py: the meta run cap read each tick beside _pool_cap and kept across re-exec, the live-runner raise path where run.lock refuses today, the capped-room line
- git: foreman/T-9715; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k MaxCapRaise 2>&1 | tail -60` → ✗ exit 1 · Ran 6 tests in 9.4s (1 jobs, 14 at a time; slowest: MaxCapRaise 5s; cpu 6.6 s) / FAILED (1 classes: test_serve.MaxCapRaise) [ran] [tree 46dd6ab241df] [world c30dcdb9a4] (2026-12-02T00:19:50Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k MaxCapRaise 2>&1 | tail -60` → ✗ exit 1 · Ran 6 tests in 9.4s (1 jobs, 14 at a time; slowest: MaxCapRaise 5s; cpu 6.6 s) / FAILED (1 classes: test_serve.MaxCapRaise) [ran] [tree 46dd6ab241df] [world c30dcdb9a4] (2026-12-02T00:19:50Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_serve -k MaxCapRaise 2>&1 | tail -60` → ✗ exit 1 · Ran 6 tests in 9.4s (1 jobs, 14 at a time; slowest: MaxCapRaise 5s; cpu 6.6 s) / FAILED (1 classes: test_serve.MaxCapRaise) [ran] [tree 46dd6ab241df] [world c30dcdb9a4] (2026-12-02T00:19:50Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 6.3s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 5s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 3s, MaxCapRaise.test_a_run_without_an_explicit_max_keeps_the_refusal_it_had 0s; cpu 6.5 s) / OK [ran] [tree 255905be6b13] [world c30dcdb9a4] (2026-12-02T00:22:31Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 8 tests in 9.3s (8 jobs, 14 at a time; slowest: Served 1s, Collisions 1s, CaptureAndIntake 1s; cpu 10.8 s); 304 more green in the cache / OK [ran] [tree 255905be6b13] [world c30dcdb9a4] (2026-12-02T00:22:41Z)
- `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → ✗ exit 1 · Ran 6 tests in 7.5s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 3s, MaxCapRaise.test_a_ … ) / FAILED (6 classes: test_serve.MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick, test_serve.MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once, test_serve.MaxCapRaise.test_a_run_without_an_explicit_max_keeps_the_refusal_it_had, test_serve.MaxCapRaise.test_a_cap_below_the_live_finished_plus_live_is_refused_with_the_numbers, test_serve.MaxCapRaise.test_fm_run_max_raises_a_live_runs_cap_and_exits_zero, +1 more) (start tree + this task's tests) [ran] [tree 255905be6b13] [world c30dcdb9a4] (2026-12-02T00:23:09Z)
- `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 6.3s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 5s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 3s, MaxCapRaise.test_a_cap_below_the_live_finished_plus_live_is_refused_with_the_numbers 0s; cpu 6.6 s) / OK [ran] [tree 255905be6b13] [world c30dcdb9a4] (2026-12-02T00:23:09Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T00:23:09Z [ran] [tree 255905be6b13] [world c30dcdb9a4] (2026-12-02T00:23:16Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T00:23:09Z [ran] [tree 255905be6b13] [world c30dcdb9a4] (2026-12-02T00:23:16Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T00:23:09Z [ran] [tree 255905be6b13] [world c30dcdb9a4] (2026-12-02T00:23:16Z)
- (audit intent) `6 MaxCapRaise tests red before, green after; test_serve + test_parallel green (OK); cap raise refuses below finished+live with the numbers; cap read each tick and kept across re-exec` → a live run's --max is raised by sampo run --max N; a lower N is refused with the numbers [tree 255905be6b13] (2026-12-02T00:23:16Z)
- (audit adversary) `6 MaxCapRaise tests red before, green after; test_serve + test_parallel green (OK); cap raise refuses below finished+live with the numbers; cap read each tick and kept across re-exec` → a raise never shrinks a live run; the raise targets the live pid only [tree 255905be6b13] (2026-12-02T00:23:16Z)
- (audit edge) `6 MaxCapRaise tests red before, green after; test_serve + test_parallel green (OK); cap raise refuses below finished+live with the numbers; cap read each tick and kept across re-exec` → no live run still exits at its cap; a raise equal to the current cap reports no change [tree 255905be6b13] (2026-12-02T00:23:16Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 6.2s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 5s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 3s, MaxCapRaise.test_a_run_without_an_explicit_max_keeps_the_refusal_it_had 0s; cpu 6.5 s) / OK [ran] [tree 996c7d64d1195728e6803e4dc9f2829af1c6a5fd] [world c30dcdb9a4] (2026-12-02T00:24:39Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 6.5s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 6s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 3s, MaxCapRaise.test_a_cap_below_the_live_finished_plus_live_is_refused_with_the_numbers 0s; cpu 6.8 s) / OK [ran] [tree 996c7d64d1195728e6803e4dc9f2829af1c6a5fd] [world c30dcdb9a4] (2026-12-02T00:24:39Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 6.4s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 5s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 3s, MaxCapRaise.test_a_cap_below_the_live_finished_plus_live_is_refused_with_the_numbers 0s; cpu 6.5 s) / OK [ran] [tree 996c7d64d1195728e6803e4dc9f2829af1c6a5fd] [world c30dcdb9a4] (2026-12-02T00:24:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 996c7d64d119] (2026-12-02T00:25:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 996c7d64d119] (2026-12-02T00:25:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a20f32a3a176] (2026-12-02T00:28:03Z)
- (audit intent) `fm audit run (findings deferred to T-9744)` → ok [tree a20f32a3a176] (2026-12-02T00:28:04Z)
- (audit adversary) `fm audit run (findings deferred to T-9744)` → ok [tree a20f32a3a176] (2026-12-02T00:28:04Z)
- `python3 plugin/tests/run.py test_serve test_cli` → exit 0 · Ran 18 tests in 178.4s (16 jobs, 14 at a time; slowest: Journey 3s, Sample 2s, GenesisStep 1s; cpu 21.8 s; waited 159 s of 178 s wall for a slot (89%), 633 s summed over jobs; left free slots to others: a priority run 2 s of 178 s wall); 457 more green in the cache / OK [ran] [tree a20f32a3a176] [world c30dcdb9a4] (2026-12-02T03:52:39Z)
- (audit intent) `the three criteria map to MaxCapRaise tests; the lease park is the 8-name clash rule, re-landed after the lease cleared` → each criterion has a MaxCapRaise test, green [tree a20f32a3a176] (2026-12-02T03:52:39Z)
- (audit adversary) `the three criteria map to MaxCapRaise tests; the lease park is the 8-name clash rule, re-landed after the lease cleared` → a refused raise writes nothing; a stale pid-reused raise is ignored (tests green) [tree a20f32a3a176] (2026-12-02T03:52:39Z)
- (audit edge) `the three criteria map to MaxCapRaise tests; the lease park is the 8-name clash rule, re-landed after the lease cleared` → a pool held to zero names it once per change (test green) [tree a20f32a3a176] (2026-12-02T03:52:39Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 11.7s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 8s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 4s, MaxCapRaise.test_the_cap_a_run_holds_is_its_own_or_a_raise_for_its_own_pid 0s; cpu 8.9 s; waited 8 s of 12 s wall for a slot (66%), 12 s summed over jobs) / OK [ran] [tree a20f32a3a176b9aff1e10aa8135458c4df7a52e2] [world c30dcdb9a4] (2026-12-02T04:15:41Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 13.5s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 8s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 5s, MaxCapRaise.test_a_run_without_an_explicit_max_keeps_the_refusal_it_had 0s; cpu 8.9 s; waited 6 s of 14 s wall for a slot (44%), 25 s summed over jobs; left free slots to others: a priority run 2 s of 14 s wall) / OK [ran] [tree a20f32a3a176b9aff1e10aa8135458c4df7a52e2] [world c30dcdb9a4] (2026-12-02T04:15:41Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k MaxCapRaise` → exit 0 · Ran 6 tests in 10.7s (6 jobs, 14 at a time; slowest: MaxCapRaise.test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick 9s, MaxCapRaise.test_a_pool_held_to_zero_by_max_names_it_once 4s, MaxCapRaise.test_fm_run_max_raises_a_live_runs_cap_and_exits_zero 0s; cpu 8.8 s; waited 9 s of 11 s wall for a slot (81%), 16 s summed over jobs; left free slots to others: a priority run 2 s of 11 s wall) / OK [ran] [tree a20f32a3a176b9aff1e10aa8135458c4df7a52e2] [world c30dcdb9a4] (2026-12-02T04:15:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8924b539d0)` → as recorded before the merge, after lane tip 8924b539d0 [tree 9c9d40b95df4] (2026-12-02T22:11:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8924b539d0)` → as recorded before the merge, after lane tip 8924b539d0 [tree 9c9d40b95df4] (2026-12-02T22:11:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8924b539d0)` → as recorded before the merge, after lane tip 8924b539d0 [tree 9c9d40b95df4] (2026-12-02T22:11:33Z)
## Log
- 2026-12-01T22:24:02Z created
- 2026-12-01T22:24:09Z set priority=urgent
- 2026-12-02T00:17:03Z lane: ~/.claude/foreman.lanes/T-9715 on foreman/T-9715
- 2026-12-02T00:17:05Z focused
- 2026-12-02T00:17:05Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T00:22:24Z scope widened to plugin/lib/sampo/cli.py: run --max default None so an explicit --max can raise a live run (one help line changed)
- 2026-12-02T00:22:52Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/cli.py']
- 2026-12-02T00:22:53Z scope: cli.py widened: run --max default None so an explicit --max can raise a live run (one help line)
- 2026-12-02T00:23:28Z done
- 2026-12-02T00:23:34Z committed d1863f80b2 (4 files)
- 2026-12-02T00:24:17Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T00:28:45Z land: parked: its change lands in plugin/tests/test_serve.py::assert_returned (task T-9685 (session 7fb31ee3)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T03:22:44Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-12-02T03:22:45Z scope: CHANGELOG.md widened: its one Unreleased line for the --max raise (the close needs it)
- 2026-12-02T03:53:08Z done
- 2026-12-02T04:15:00Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T14:59:48Z merged foreman/T-9715 in merge train
- 2026-12-02T15:00:51Z land: close refused: T-9715 not finished, nothing ran: 1 thing missing; self docs: MASTER.md: `fm solving` isn't an fm command; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane is kept @ d73ab6da67e0 8924b539d0 6440b5d72339
- 2026-12-02T22:11:53Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T22:12:05Z done
- 2026-12-02T22:12:05Z land: close commit pending
- 2026-12-02T22:16:47Z land: close committed
- 2026-12-02T22:16:48Z lane removed: ~/.claude/foreman.lanes/T-9715
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8403 [FIX M, done, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock a…
- T-7060 [FEATURE M, active, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the …
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- decision 2026-11-27: T-7195: the queue runner waits up to 300 s on the project lock by raising the default LOCK_WAIT (not the explicit timeout= callers)
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Why not caught
none: the lease clash is a land-time rule, caught only by the land; the lesson records it
## Lessons
- a finish refused for a scope edit: widen scope with sampo task set scope= before finishing, not only a log line
- a lane whose diff names 8+ functions in one file parks on any lease there: check lease list before editing a shared test file
- none: not stated by the builder
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
