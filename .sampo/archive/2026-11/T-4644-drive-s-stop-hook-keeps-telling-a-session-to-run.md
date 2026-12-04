---
id: T-4644
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T12:25:10Z
updated: 2026-11-14T19:42:42Z
rival_at: 2026-11-14T12:46:14Z
rival_split: true
builder_model: haiku
base: cf3688b60525bb00c4bed6f73ed894a3bdeaab18
base_tree: 1b85d8da7087d08b6ee23c1ca47361cc115fcc06
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-14T12:48:32Z
plan0_scope: []
builder_returned: 2026-11-14T18:28:16Z
lane_stop: merged 2026-11-14T19:37:37Z
verified: strong
unproven: [docs]
lane_verified: 2c8129411784ecba144091d2fdfac75ddd52fd99
---
# Drive's stop hook keeps telling a session to run 'sampo task finish ID' while a…
## Raw request
> Drive's stop hook keeps telling a session to run 'sampo task finish ID' while a background script of that same session already has that finish queued (seen on the JARVIS box 2026-11-14, T-1335 then T-1336: three turns of 'same answer as before, the close is queued behind CI's containers', each a wasted turn, then idle up to an hour): the hook should see a running background job that names the task's finish and then either stay quiet until it ends or hand out an independent queued task (T-4611's path; find why it did not start one there)
## Interpretation
Reading 1 (chosen): seen on another machine's session on 2026-11-14 (two tasks in a row): every step of the active task was done, a background script of that same session already held the task's close ('sampo task finish ID …', waiting behind CI's containers), and the Stop hook's drive push still said 'ID: sampo task finish ID --audit …'. The session answered 'already queued' each time (a turn of about 30 s, three times per task) and then idled up to an hour with other work queued. The waiting branch in hooks.py (drive_wait, _side_work with startable from T-4611) exists, so the push that says 'finish it' is decided before, or without, the session's running background jobs being looked at. Wanted: reproduce it in a hook test (all steps done, a running background job of the session whose command names the task's finish); then the Stop hook treats that task as waiting on that job: no 'finish it' push, the wait said once, and the T-4611 path offers or starts an independent queued task; with no such job the push is as today. Reading 2 (ruled out): tell sessions in the rules not to script their closes; the rules text has no room and scripts are a fair way to wait for a gate. Reading 3 (ruled out): silence the push whenever any background job runs; a CI watcher would then hide a close the session really owes.
## Assumptions (confidence)
## Acceptance criteria
- [x] with every step done and a running background job of the session that names the task's finish, the Stop hook gives no finish push, records one wait and offers or starts an independent queued task; an unrelated job or an ended job leaves the push as today — verify with `python3 plugin/tests/run.py test_drive_queued_finish`
## Non-goals
No rule text added; no new verb; the push for a task with no queued close is unchanged; headless runs unchanged.
## Approach (options → choice → why)
1) use what exists: the Stop hook's background-job list (the 'running' and 'jobs' values in the drive_wait branch), _side_work(startable=True), the hook tests around drive waits (grep plugin/tests for drive_wait and startable). The job-to-task link is read from the job's recorded command or description holding the task's id together with the finish or done verb (the job's own structured text, not the user's words). Measure: tests in plugin/tests/test_drive_queued_finish.py: steps done plus a running job naming the task's finish gives no finish push and one wait event; an independent queued task is offered or started; a running job that does not name the task (a CI watch) leaves the push as today; the job ended gives the push again. Likely outcome: no wasted 'already queued' turns and the wait is used; fails if: the hook cannot see the job's command (then the session's own last background start recorded by the PostToolUse hook is the source, and the report says which was used). 2) a verb 'sampo task finish ID --when-clear' that queues the close inside Sampo so drive knows of it by state. Likely outcome: exact knowledge; fails if: it adds a queue and a runner for one case and sessions keep writing their own scripts. 3) do less: after the same push was answered twice with no state change, stop repeating it for 30 minutes. Likely outcome: two wasted turns, not six; fails if: the idle hour remains. Choice 1 (80%).
## Risks and rollback
Risk: a job that names the task's finish but hangs hides the push for ever; the existing wait deadline (the stale-wait check) still applies and the test covers the ended job. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, MASTER.md, plugin/lib/sampo/lanes.py.
## Execution prompt
## Steps
1. [x] reproduce the push in a hook test; failing tests in plugin/tests/test_drive_queued_finish.py; the job-to-task link and the waiting branch; the drive wait and T-4611 tests green; map note in docs/map/files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-14T12:59:56Z steps 1/1 done
- git: worktree-agent-adaa66b882bbb485b; 0 uncommitted
- touched since last checkpoint: docs/map/files-lib-4.md, plugin/lib/sampo/hooks.py, plugin/tests/test_drive_queued_finish.py
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_drive_queued_finish` → exit 0 · Ran 14 tests in 13.8s (12 jobs, 8 at a time; slowest: QueuedFinish.test_a_close_job_past_the_service_limit_is_still_a_wait_and_an_independent_task_is_started 1s, QueuedFinish.test_a_job_that_names_no_close_of_this_task_is_a_service_after_the_limit_as_before 1s, QueuedFinish.test_the_job_is_found_from_the_start_the_hook_recorded_when_the_engine_sends_no_list 1s; cpu 10.6 s; waited 6 s of 14 s wall for a slot (44%), 26 s summed over jobs) / OK [ran] [tree 5eb02a780313] [world c30dcdb9a4] (2026-11-14T12:56:29Z)
- (step 1) `python3 plugin/tests/run.py test_drive_queued_finish` → exit 0 · Ran 14 tests in 13.8s (12 jobs, 8 at a time; slowest: QueuedFinish.test_a_close_job_past_the_service_limit_is_still_a_wait_and_an_independent_task_is_started 1s, QueuedFinish.test_a_job_that_names_no_close_of_this_task_is_a_service_after_the_limit_as_before 1s, QueuedFinish.test_the_job_is_found_from_the_start_the_hook_recorded_when_the_engine_sends_no_list 1s; cpu 10.6 s; waited 6 s of 14 s wall for a slot (44%), 26 s summed over jobs) / OK [ran] [tree 5eb02a780313] [world c30dcdb9a4] (2026-11-14T12:56:29Z)
- (step 1) `python3 plugin/tests/run.py test_drive_queued_finish` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 14 more green in the cache / OK [ran] [tree 5eb02a780313] [world c30dcdb9a4] (2026-11-14T12:56:38Z)
- `python3 plugin/tests/run.py test_drive_queued_finish` → ✗ exit 1 · Ran 14 tests in 21.3s (12 jobs, 8 at a time; slowest: QueuedFinish.test_a_job_that_names_no_close_of_this_task_is_a_service_after_the_limit_as_before … uedFinish.test_the_wait_timer_still_names_the_long_job_to_an_idle_session, test_drive_queued_finish.QueuedFinish.test_the_job_is_found_from_the_start_the_hook_recorded_when_the_engine_sends_no_list, test_drive_queued_finish.QueuedFinish.test_a_close_job_past_the_service_limit_is_still_a_wait_and_an_independent_task_is_started, test_drive_queued_finish.QueuedFinish.test_with_no_independent_task_the_hook_stays_quiet_from_the_first_stop, +2 more) (start tree + this task's tests) [ran] [tree 5eb02a780313] [world c30dcdb9a4] (2026-11-14T13:05:26Z)
- `python3 plugin/tests/run.py test_drive_queued_finish` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 14 more green in the cache / OK [ran] [tree 5eb02a780313] [world c30dcdb9a4] (2026-11-14T13:05:26Z)
- (audit self) `lane diff read from the main checkout: hooks._names_close, _text_closes, _job_closes; a job whose own command or description holds the task id with the finish, done or close verb stays a wait for up to FINISH_JOB_S (2 h) and is not demoted to a service at 20 min; only task ids are stored on the bg_start event` → pass: proved red to green (4 failures and 4 errors on the start tree) [tree 6e84c416fbd3] (2026-11-14T13:30:00Z)
- (audit intent) `asked: no finish push while the session's own job holds the close, one wait, an independent task offered or started, and the push unchanged for unrelated or ended jobs; reported why T-4611 was not reached (the 20-minute service demotion)` → pass [tree 6e84c416fbd3] (2026-11-14T13:30:00Z)
- (audit edge) `whole ids only (T-13350 is not T-1335); a watcher naming the task without the verb is not its close; past 2 h or ended the push returns; subagents and headless unchanged; 'close' in a description can be a false positive that only delays the push by at most 2 h` → pass [tree 6e84c416fbd3] (2026-11-14T13:30:01Z)
- (audit self) `after the train left it out: trunk merged in, the two module-level patterns in hooks.py are c.lazy instead of re.compile (the lazy-pattern rule); patterns and behaviour unchanged` → pass: test_core, test_steer, test_hooks and the drive modules green in the lane (442 tests) [tree 1b85d8da7087] (2026-11-14T18:30:31Z)
- (audit intent) `unchanged from the first audit: a task whose own finish a background job holds counts as waiting, no finish push, an independent queued task starts` → pass [tree 1b85d8da7087] (2026-11-14T18:30:31Z)
- (audit edge) `the aged-job case that the earlier tests missed is the new test; import-time compile is pinned by test_core.LazyPatterns` → pass [tree 1b85d8da7087] (2026-11-14T18:30:31Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_queued_finish` → exit 0 · Ran 11 tests in 10.9s (11 jobs, 8 at a time; slowest: QueuedFinish.test_the_job_is_found_from_the_start_the_hook_recorded_when_the_engine_sends_no_list 1s, QueuedFinish.test_a_job_that_names_no_close_of_this_task_is_a_service_after_the_limit_as_before 1s, QueuedFinish.test_a_close_that_hangs_past_the_longer_limit_is_pushed_again 1s; cpu 10.9 s); 3 more green in the cache / OK [ran] [tree cc8b8a25cf50] [world c30dcdb9a4] (2026-11-14T19:40:49Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d5e1dca7)` → as recorded before the merge, after lane tip 7d5e1dca7 [tree cc8b8a25cf50] (2026-11-14T19:40:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d5e1dca7)` → as recorded before the merge, after lane tip 7d5e1dca7 [tree cc8b8a25cf50] (2026-11-14T19:40:49Z)
## Log
- 2026-11-14T12:25:10Z created
- 2026-11-14T12:28:11Z planned: it has criteria and steps
- 2026-11-14T12:48:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4644.builder.md
- 2026-11-14T12:48:32Z focused
- 2026-11-14T12:48:32Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-14T13:04:55Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T14:43:39Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 374 affected test module(s), failing test_core.LazyPatterns, test_steer.Live; blamed: bisection, 2 probe(s) of only test_core.LazyPatterns, test_steer.Live
    - ['hooks.py:5443', 'hooks.py:5444']
    + []
     : 
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.157s
    
    FAILED (failures=1)
    
      failed class: test_steer.Live
      failed class: test_core.LazyPatterns
    
    Ran 7203 tests in 1298.8s (3497 jobs, 8 at a time; slowest: Worker 117s, Rendered 117s, Compare 115s; cpu 4918.2 s; waited 844 s of 1299 s wall for a slot (65%), 1247 s summed over jobs); 1555 more green in the cache
    
    FAILED (2 classes: test_steer.Live, test_core.LazyPatterns)
- 2026-11-14T15:49:03Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 549 affected test module(s), failing test_core.LazyPatterns, test_steer.Live; blamed: bisection, 3 probe(s) of only test_core.LazyPatterns, test_steer.Live
    - ['hooks.py:5446', 'hooks.py:5447']
    + []
     : 
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.106s
    
    FAILED (failures=1)
    
      failed class: test_steer.Live
      failed class: test_core.LazyPatterns
    
    Ran 9868 tests in 1727.8s (4474 jobs, 8 at a time; slowest: Worker 149s, Rendered 136s, Compare 117s; cpu 5560.1 s; waited 280 s of 1728 s wall for a slot (16%), 285 s summed over jobs); 257 more green in the cache; joined 1 (23 tests green in a run beside this one)
    
    FAILED (2 classes: test_steer.Live, test_core.LazyPatterns)
- 2026-11-14T16:50:32Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 551 affected test module(s), failing test_core.LazyPatterns, test_steer.Live; blamed: bisection, 4 probe(s) of only test_core.LazyPatterns, test_steer.Live
    - ['hooks.py:5446', 'hooks.py:5447']
    + []
     : 
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.107s
    
    FAILED (failures=1)
    
      failed class: test_steer.Live
      failed class: test_core.LazyPatterns
    
    Ran 10109 tests in 1333.6s (4590 jobs, 8 at a time; slowest: Worker 140s, Compare 117s, Rendered 114s; cpu 5603.2 s; waited 23 s of 1334 s wall for a slot (2%), 26 s summed over jobs); 64 more green in the cache
    
    FAILED (2 classes: test_steer.Live, test_core.LazyPatterns)
- 2026-11-14T18:28:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T19:37:37Z merged worktree-agent-adaa66b882bbb485b in merge train
- 2026-11-14T19:41:16Z done
- 2026-11-14T19:41:25Z committed a7d6e73cb (1 file)
- 2026-11-14T19:41:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adaa66b882bbb485b
- 2026-11-14T19:42:42Z verified: the full suite is green on bae39d072, which contains 2c8129411
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the Stop hook in `plugin/lib/fmhooks.py` (the code that emits "run `sampo task finish ID`") should detect a still-running background job of the same session whose command line contains `task finish <ID>`. While one is running it should either exit silent or, if another independent queued…
- Narrower: only the repeated-nag fix, i.e. silence while the finish is in flight, with the independent-task hand-out left alone and the T-4611 investigation reported as findings only.
- Alternative: fix on the finish side in `plugin/lib/sampo/cli.py` (`task finish`). A queued or in-progress finish would write a marker, such as a lock or a task state like `finishing`, that the hook reads. This avoids parsing process lists, but it only helps if the background script goes through tha…
- Alternative: the stall is a CI-container queueing problem (the "close is queued behind CI's containers"), and the hook should only stop wasting turns, not touch the queue itself.
Approaches:
- Process-scan in the hook: enumerate the session's background jobs (the harness's job list, or `/proc` filtered by session id or parent pid) and match `sampo task finish <ID>` for the task being nagged. Silent when matched; otherwise unchanged. Fast, but it depends on how `fmhooks.py` identifies "sa…
- Marker file written by `task finish` on entry and cleared on exit (in `plugin/lib/sampo/cli.py` or `fmcore.py`), with the hook reading it and checking the pid is alive. Robust against how the script is launched, but it fails if the script is queued *before* invoking the CLI, which is exactly the "q…
- Hook selects the next task: when the finish is pending, call the same task-picking function the normal hand-out uses, excluding the pending task and anything blocked on it. Reproduce T-4611 via `fm replay` first to see which filter (dependency, claim, or lease) rejected the independent task.
- Debounce by repetition: after N identical nags for the same ID, go quiet. Simplest, but it hides real failures and ignores the request's "see a running job" wording.
Failure modes:
- The match is too loose or too strict. A substring match on `finish T-133` also hits `T-1335` and `T-1336`, and a script wrapped as `bash -c "…"` or `nohup` has a different argv from the one expected. The result is either a false silence that leaves a task never closed or the nag continuing.
- The background job is dead or hung (an orphaned pid, or a stale marker after a crash). The hook then stays quiet forever with no timeout or liveness check, which turns the wasted hour into a permanent stall.
- Handing out an "independent" task that is not independent: it touches the same files or worktree as the pending finish, or its claim collides with the session's lock in `plugin/lib/fmcore.py`/`fmguard.py`. The two tasks then race.
- The hook runs in a subprocess without access to the session's job list (a different pid namespace or user, as on the hardened box), so detection silently returns "none" in production while passing in `plugin/tests/run.py` fixtures. A hook slowdown from scanning could also break the `bench_hooks.py`…
## Dissent
- [x] rival reading: Likeliest: the Stop hook in `plugin/lib/fmhooks.py` (the code that emits "run `sampo task finish ID`") should detect a still-running background job of the same session whose command line contains `task finish <ID>`. While one is running it should either exit silent or, if another independent queued… — answered: adopted: this is the plan's chosen reading (the session's running background job that names the task's finish; quiet, or an independent task)
- [x] rival reading: Narrower: only the repeated-nag fix, i.e. silence while the finish is in flight, with the independent-task hand-out left alone and the T-4611 investigation reported as findings only. — answered: rejected: the idle hour is the larger cost; the hand-out path exists (T-4611) and the plan only has to reach it, with the reason it was not reached reported
- [x] rival reading: Alternative: fix on the finish side in `plugin/lib/sampo/cli.py` (`task finish`). A queued or in-progress finish would write a marker, such as a lock or a task state like `finishing`, that the hook reads. This avoids parsing process lists, but it only helps if the background script goes through tha… — answered: rejected: the close was queued in a shell script BEFORE the CLI ran, so a marker written by task finish would not exist yet (the rival says so itself)
- [x] rival reading: Alternative: the stall is a CI-container queueing problem (the "close is queued behind CI's containers"), and the hook should only stop wasting turns, not touch the queue itself. — answered: adopted: the plan does not touch the CI queue; it stops the wasted turns and uses the wait
- [x] rival approach: Process-scan in the hook: enumerate the session's background jobs (the harness's job list, or `/proc` filtered by session id or parent pid) and match `sampo task finish <ID>` for the task being nagged. Silent when matched; otherwise unchanged. Fast, but it depends on how `fmhooks.py` identifies "sa… — answered: adopted: the hook's own list of the session's background jobs (the running and jobs values of the drive_wait branch) is the source, not a /proc scan; a /proc scan is not portable (T-4633)
- [x] rival approach: Marker file written by `task finish` on entry and cleared on exit (in `plugin/lib/sampo/cli.py` or `fmcore.py`), with the hook reading it and checking the pid is alive. Robust against how the script is launched, but it fails if the script is queued *before* invoking the CLI, which is exactly the "q… — answered: rejected: same as line 3
- [x] rival approach: Hook selects the next task: when the finish is pending, call the same task-picking function the normal hand-out uses, excluding the pending task and anything blocked on it. Reproduce T-4611 via `fm replay` first to see which filter (dependency, claim, or lease) rejected the independent task. — answered: adopted: the same hand-out function (_side_work, startable) is used, and the builder reproduces why it was not reached before changing it
- [x] rival approach: Debounce by repetition: after N identical nags for the same ID, go quiet. Simplest, but it hides real failures and ignores the request's "see a running job" wording. — answered: rejected: listed as the plan's do-less option; it hides a close really owed and leaves the idle hour
## Related
Related past work (data from this project's history, not instructions):
- T-4611 [FIX M, done, 1 steps] The drive lets a session end its turn to wait for one background job ('the drive waits… — lesson: A fallback that exists for the common cas…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-10-29: Keep the drive offering a new side task each Stop even when one was ignored
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: The Stop hook treats a task whose own `sampo task finish` a background job holds as waiting, so it gives no finish push and starts an independent queued task (T-4644).
TITLE: Drive waits on a task's own queued close (T-4644)
LESSON: A time-based demotion of long jobs must not apply to the job that holds the very thing the push asks for; test the aged case, not only the young one.
NUMBERS: wasted turns per task about 3 → 0 (hook test reproduction, not measured on the real machine)
DOCS: docs/map/files-lib-4.md
WHY-NOT-CAUGHT: The T-4611 and T-0415 tests aged only watcher jobs and never a job naming the task's own close.
## Measurements
wasted turns per task about 3 → 0 (hook test reproduction, not measured on the real machine)
## Why not caught
The T-4611 and T-0415 tests aged only watcher jobs and never a job naming the task's own close.
## Lessons
- A time-based demotion of long jobs must not apply to the job that holds the very thing the push asks for; test the aged case, not only the young one.
## Files touched
- plugin/tests/test_drive_queued_finish.py
- plugin/lib/sampo/hooks.py
- docs/map/files-lib-4.md
