---
id: T-4525
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T22:22:10Z
updated: 2026-11-14T02:40:56Z
rival_at: 2026-11-12T22:45:01Z
rival_split: true
builder_model: haiku
base: 4932fd85da511f9615e02e43a9a4f236c14788a2
base_tree: efd8c2798f89bbdbf0583c94ce940eff70b690bb
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-12T22:54:18Z
plan0_scope: []
builder_returned: 2026-11-12T23:29:33Z
lane_stop: merged 2026-11-13T05:46:51Z
lane_verified: 27bc52ffc852b2d1e41c0556442c3730a42a0355
verified: strong
unproven: [docs]
---
# FIX: the drive lets a session sit idle on a background wait that never ends: JARVIS…
## Raw request
> FIX: the drive lets a session sit idle on a background wait that never ends: JARVIS 2026-11-12 idled 2.4 h with five planned tasks unstarted because its background script waited on a ps grep that matched its own launcher, and the Stop hook said 'the drive waits for background work and continues when it finishes'. With other planned or queued work that does not depend on the wait, the drive must go on to it; a wait older than its typical time is named as stale with the command to inspect it
## Interpretation
Reading 1 (taken): on 2026-11-12 the JARVIS session ended a turn with 'the drive waits for background work and continues when it finishes'; the background script waited on a process listing that matched its own launcher, so it never finished, and nothing woke the session for 2.4 h; five planned tasks sat unstarted and the user asked why it was not going. LONG_JOB_S (20 min) already says a job that long no longer holds the drive, but that rule is only read at a Stop, and an idle session has no Stop. So the missing part is a wake at the deadline. Reading 2 (ruled out): refuse to end the turn while a job runs: that burns turns polling, which the wait exists to avoid.
A complete version has: a wake at the deadline; the stale job named with its age; nothing sent when the job ended or the session moved on; once per job; works from the plugin's hooks.json; no model call and no busy loop; the same in any project.
## Assumptions (confidence)
## Acceptance criteria
- [x] when the Stop hook lets a turn end on a background wait, a timer hook is armed that wakes the idle session once the waited job has run past LONG_JOB_S, with one line naming the stale job, how long it has run and to inspect or stop it and go on with queued work; a job that ended in time wakes nothing — verify with `python3 plugin/tests/run.py test_wait_deadline`
- [x] the wake line is not sent when the session has taken a turn since the wait began, and at most once per waited job — verify with `python3 plugin/tests/run.py test_wait_deadline -k once`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: Claude Code's asyncRewake command hook on Stop as the timer, reading the drive state the Stop hook already writes. likely outcome: one small script, one hooks.json entry, one decision function; fails if: the Stop event does not honour asyncRewake in this build (then option 2 is the fallback, and the report says so).
2. Do less: the Stop hook's last line before a wait tells the session to start its own background deadline (a shell task that ends after 20 minutes wakes it). likely outcome: works where sessions follow it; fails if: the session skips it, as with every instruction-only rule, and it costs a tool call per wait.
3. An outside watcher (sampo watch) that types 'continue' into stalled sessions over tmux. likely outcome: works for tmux sessions only; fails if: the session is not in tmux or is on Remote Control alone.
Choice 1 (80%): the rival read found no approach that works with no Stop; the docs state an asyncRewake hook exiting 2 wakes an idle session; option 2's line is added only if the live check shows the Stop wake does not fire.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md; past FIXes T-2430, T-2439, T-2449, T-2474, T-2482.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_wait_deadline.py for the timer's decision function (given the drive state's since map, the waited ids, the session's last turn time and now: wake text or nothing) and for the hooks.json entry
2. [x] the timer: a Stop command hook entry with asyncRewake true and timeout above LONG_JOB_S + 120 in plugin/hooks/hooks.json (Claude Code docs, hooks, 'Run hooks in the background': an asyncRewake hook that exits 2 wakes Claude even when the session is idle, its stderr shown as a system reminder; default timeout 600 s so set it explicitly); it reads the drive state the Stop hook wrote (waiting_on, since), exits 0 at once when nothing is waited on, else waits in one blocking call until the deadline, re-reads the state, and exits 2 with the line only when the job still runs and no turn happened since; zero model calls, near-zero CPU while waiting
3. [x] try it for real once: a session-free harness test that runs the timer script against a fake state with a 2 s deadline and reads exit code and stderr; docs map line, MASTER.md hooks row; say in the report that the Stop-event wake itself must be confirmed in a live session
## Resume here
<!-- auto -->
- 2026-11-12T23:07:31Z step 1/3: failing tests in plugin/tests/test_wait_deadline.py for the timer's decision function (given the drive state's since map, the waited ids, the session's last turn time and now: wake text or nothing) and for the hooks.json entry
- git: worktree-agent-acec4624026ac73f3; 6 uncommitted: MASTER.md, docs/map/files-1.md, plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/hooks/wait-timer, plugin/tests/test_wait_deadline.py
- touched since last checkpoint: plugin/tests/test_wait_deadline.py, plugin/hooks/hooks.json, docs/map/files-1.md, MASTER.md, plugin/hooks/wait-timer, .fm-scratch/dbg.py, plugin/lib/sampo/hooks.py
## Docs impact
docs/map/files-1.md row and MASTER.md bullet for plugin/hooks/wait-timer
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · (no output) [ran] [tree 281e085f7e9e] [world c30dcdb9a4] (2026-11-12T23:11:37Z)
- (step 1) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · (no output) [ran] [tree 281e085f7e9e] [world c30dcdb9a4] (2026-11-12T23:11:37Z)
- (ac 2) `python3 plugin/tests/run.py test_wait_deadline -k once` → exit 0 · (no output) [ran] [tree d5eb934fb5f6] [world c30dcdb9a4] (2026-11-12T23:20:53Z)
- (step 2) `python3 plugin/tests/run.py test_wait_deadline -k once` → exit 0 · (no output) [ran] [tree d5eb934fb5f6] [world c30dcdb9a4] (2026-11-12T23:20:53Z)
- (ac 1) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · (no output) [ran] [tree d5eb934fb5f6] [world c30dcdb9a4] (2026-11-12T23:23:49Z)
- (step 3) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · (no output) [ran] [tree d5eb934fb5f6] [world c30dcdb9a4] (2026-11-12T23:23:49Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_wait_deadline.py` → exit 0 · Ran 17 tests in 7.683s / OK [ran] [tree d5eb934fb5f6] [world c30dcdb9a4] (2026-11-12T23:28:58Z)
- (step 2) `python3 -m unittest discover -s plugin/tests -p test_wait_deadline.py -k Entry -k Decision -k DriveWrites` → exit 0 · Ran 8 tests in 0.495s / OK [ran] [tree d5eb934fb5f6] [world c30dcdb9a4] (2026-11-12T23:29:02Z)
- (step 3) `python3 -m unittest discover -s plugin/tests -p test_wait_deadline.py -k Timer` → exit 0 · Ran 9 tests in 7.482s / OK [ran] [tree d5eb934fb5f6] [world c30dcdb9a4] (2026-11-12T23:29:10Z)
- (audit intent) `read the timer hook, hooks.json entry and decision function against the 2.4 h JARVIS idle` → a second Stop hook with asyncRewake sleeps to the oldest waited job's deadline and exits 2 with one line naming the job and its age; a job that ended or a turn since wakes nothing [tree d5eb934fb5f6] (2026-11-12T23:30:04Z)
- (audit edge) `read wait_timer for no project, no waited jobs, a newer Stop, a recycled pid and an unwritable folder` → each exits 0 at once or ends the older timer only after checking the pid is a wait-timer; an unwritable claim folder may wake twice, never zero times [tree d5eb934fb5f6] (2026-11-12T23:30:04Z)
- (audit adversary) `asked whether the timer can loop, burn CPU or fail a session` → one blocking sleep, at most three, no model call; every error exits 0; once per job by an exclusive claim file; the live wake itself is unconfirmed and captured [tree d5eb934fb5f6] (2026-11-12T23:30:04Z)
- (audit intent) `read the timer hook, hooks.json entry and decision function against the 2.4 h JARVIS idle, and the test_docs change at tip ad7f558d4` → a second Stop hook with asyncRewake wakes an idle session when a wait passes its limit; test_docs counts that one waker apart and still holds every event to its handler count; test_docs green in the lane [tree df84b596fe99] (2026-11-13T03:36:01Z)
- (audit edge) `read wait_timer for no project, no waited jobs, a newer Stop, a recycled pid and an unwritable folder` → each exits 0 at once or ends the older timer only after checking the pid is a wait-timer [tree df84b596fe99] (2026-11-13T03:36:01Z)
- (audit adversary) `asked whether the test change lets any extra hook in` → only Stop may have one asyncRewake entry and it must be the wait-timer command with no args; the live wake itself is unconfirmed and captured [tree df84b596fe99] (2026-11-13T03:36:01Z)
- (audit intent) `read the timer hook and the run.py change at the new tip (trunk merged in; WAIT_LIMIT_S and WAIT_SETTLE_S are operator switches)` → an operator's wait limits no longer reach a test; test_run, test_wait_deadline and test_docs are green in the lane [tree efd8c2798f89] (2026-11-13T04:49:24Z)
- (audit edge) `read wait_timer for no project, no waited jobs, a newer Stop, a recycled pid and an unwritable folder` → each exits 0 at once or ends the older timer only after checking the pid is a wait-timer [tree efd8c2798f89] (2026-11-13T04:49:24Z)
- (audit adversary) `asked whether the timer can loop, burn CPU or fail a session` → one blocking sleep, no model call; every error exits 0; once per job by an exclusive claim file; the live wake is unconfirmed and captured [tree efd8c2798f89] (2026-11-13T04:49:25Z)
- `python3 plugin/tests/run.py test_wait_deadline` → ✗ exit 1 · Ran 17 tests in 6.5s (12 jobs, 8 at a time; slowest: Timer.test_a_newer_timer_ends_the_older_one 2s, Timer.test_a_job_that_ended_in_time_wakes_nothing 1s, DriveWrites 1s; cpu 6.1 s) / FAILED (12 classes: test_wait_deadline.Timer.test_a_job_that_ended_in_time_wakes_nothing, test_wait_deadline.Timer.test_it_sleeps_until_the_deadline_in_one_call, test_wait_deadline.Timer.test_a_newer_timer_ends_the_older_one, test_wait_deadline.DriveWrites, test_wait_deadline.Timer.test_once_per_waited_job_a_second_timer_stays_quiet, +7 more) (start tree + this task's tests) [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:15:43Z)
- `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 17 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:15:43Z)
- (ac 1) `python3 plugin/tests/run.py test_wait_deadline` → exit 0 · Ran 5 tests in 3.6s (1 jobs, 8 at a time; slowest: Decision 0s; cpu 3.4 s); 12 more green in the cache / OK [ran] [tree bb9ae2d9b6da] [world c30dcdb9a4] (2026-11-14T02:40:30Z)
- (ac 2) `python3 plugin/tests/run.py test_wait_deadline -k once` → exit 0 · Ran 5 tests in 0.8s (4 jobs, 8 at a time; slowest: Timer.test_once_per_waited_job_a_second_timer_stays_quiet 0s, Timer.test_nothing_waited_on_exits_0_at_once 0s, Timer.test_once_a_turn_since_the_wait_began_wakes_nothing 0s; cpu 1.0 s) / OK [ran] [tree bb9ae2d9b6da] [world c30dcdb9a4] (2026-11-14T02:40:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc89210dc)` → as recorded before the merge, after lane tip fc89210dc [tree bb9ae2d9b6da] (2026-11-14T02:40:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc89210dc)` → as recorded before the merge, after lane tip fc89210dc [tree bb9ae2d9b6da] (2026-11-14T02:40:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fc89210dc)` → as recorded before the merge, after lane tip fc89210dc [tree bb9ae2d9b6da] (2026-11-14T02:40:30Z)
## Log
- 2026-11-12T22:22:10Z created
- 2026-11-12T22:34:10Z planned: it has criteria and steps
- 2026-11-12T22:34:13Z set status=planned
- 2026-11-12T22:45:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4525.builder.md
- 2026-11-12T22:54:18Z focused
- 2026-11-12T22:54:18Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-12T23:29:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-12T23:30:05Z check started on 37999b726 (pid 2560521, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4525.log)
- 2026-11-12T23:30:05Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T02:57:31Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 470 affected test module(s), failing test_docs.PluginFiles, test_run.EnvClassified; blamed: bisection, 2 probe(s) of only test_docs.PluginFiles, test_run.EnvClassified
        self.assertEqual(len(handlers), {"PreToolUse": 3, "PostToolUse": 2, "SubagentStart": 2}.get(event, 1), event)
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 2 != 1 : Stop
    
    ----------------------------------------------------------------------
    Ran 10 tests in 0.005s
    
    FAILED (failures=1)
    
      failed class: test_run.EnvClassified
      failed class: test_docs.PluginFiles
    
    Ran 6098 tests in 846.5s (3483 jobs, 8 at a time; slowest: Rendered 107s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 92s, LeanKindGateHookDelay 42s; cpu 4250.9 s; waited 8 s for a slot); 3112 more green in the cache
    
    FAILED (2 classes: test_run.EnvClassified, test_docs.PluginFiles)
- 2026-11-13T04:23:01Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 477 affected test module(s), failing test_run.EnvClassified; blamed: bisection, 2 probe(s) of only test_run.EnvClassified
    - ['WAIT_LIMIT_S', 'WAIT_SETTLE_S']
    + [] : 
      WAIT_LIMIT_S: add 'WAIT_LIMIT_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
      WAIT_SETTLE_S: add 'WAIT_SETTLE_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.108s
    
    FAILED (failures=1)
    
      failed class: test_run.EnvClassified
    
    Ran 6238 tests in 853.6s (3584 jobs, 8 at a time; slowest: Rendered 119s, LeanKindGateHookDelay 56s, LeanKindGateGuardAllow 43s; cpu 4141.8 s; waited 6 s for a slot); 3047 more green in the cache
    
    FAILED (1 classes: test_run.EnvClassified)
- 2026-11-13T05:46:51Z merged worktree-agent-acec4624026ac73f3 in merge train
- 2026-11-13T05:49:54Z verified: the full suite is green on 27bc52ffc, which contains 27bc52ffc
- 2026-11-14T01:02:23Z land: close refused: T-4525 not finished, nothing ran:; no red→green proof: sampo task prove T-4525 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4525 --run "<test cmd>", both times), or say why there is none (sampo task set T-4525 --section "Regression test" --text "none: <why>"); its lane is kept @ 64194485eb37 fc89210dc 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4525 not finished, nothing ran:; no red→green proof: sampo task prove T-4525 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4525 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T02:40:45Z done
- 2026-11-14T02:40:48Z committed 7fe209243 (1 file)
- 2026-11-14T02:40:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acec4624026ac73f3
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the Stop hook (likely in `plugin/lib/fmhooks.py`) treats any running background work as a reason to stop and says "the drive waits for background work and continues when it finishes". Change it so that when other planned or queued tasks exist that don't depend on the wait, the drive cont…
- Narrower: only the Stop-hook message and decision change. The stale-wait detection is just a warning string, with no new tracking of background jobs.
- Root-cause reading: also fix the specific trap, where a background script's `ps | grep` wait matches its own launcher and never ends. That would mean a guard or lint in `plugin/lib/fmguard.py` for self-matching waits, or a helper that excludes the own pid.
- Broader: the "typical time" is learned per task kind from history in `.sampo/tasks/`, not a fixed constant, and the drive's scheduler (`plugin/lib/fmcore.py`) gets a dependency notion ("depends on the wait") that it doesn't have today.
Approaches:
- Minimal hook change in `plugin/lib/fmhooks.py`: in the Stop handler, read the pending background records and the queue of planned tasks. If any unstarted task is not marked as depending on the wait, return a "continue" decision naming that next task instead of the wait message. Otherwise keep the w…
- Record background waits at launch (command, pid, start time, task id) in a small state file via `fmcore.py`. The hook then computes age against a per-kind typical duration, with a fixed fallback when there is no history. The stale message prints a concrete inspect command such as `ps -p <pid> -o et…
- Dependency by explicit field: task files in `.sampo/tasks/` get an optional `waits_on` or `blocked_by` key. A task is "independent" when it doesn't name the wait. Default is independent, since a missing field shouldn't recreate the 2.4 h idle.
- Add a launch-time check in `plugin/lib/fmguard.py` that flags a background command whose `ps ... | grep <pattern>` would match its own shell or launcher (no `[x]` bracket trick, no `pgrep -f` self exclusion), as an addition on top of the hook change.
Failure modes:
- "Typical time" has no data for new wait kinds, or the median is taken from runs that were themselves stale. The wait is then never flagged, or is flagged on every run. Fallback constant and outlier handling in the duration calculation decide this.
- The Stop hook continues to queued work while the wait is genuinely needed, so tasks that read its output run early. This happens if the dependency default is wrong or the `waits_on` field is missing from existing `.sampo/tasks/` files (2418 of them predate it).
- The hook returns "continue" every time while the queue is non-empty and the background job still runs, which could loop without progress or starve the wait result, since nothing marks a task as already attempted. `plugin/tests/test_hooks*` coverage and `bench_hooks.py --runs 20` latency would show …
- The stale check uses `ps` or pid liveness that itself matches the launcher, the exact original bug. A dead pid is reused, or the grep counts its own process, so "still running" is reported for something finished.
## Dissent
- [x] rival reading: Likeliest: the Stop hook (likely in `plugin/lib/fmhooks.py`) treats any running background work as a reason to stop and says "the drive waits for background work and continues when it finishes". Change it so that when other planned or queued tasks exist that don't depend on the wait, the drive cont… — answered: rejected: already built: the wait branch offers each queued task once per active task (T-0401, T-0364) and did so here; the session planned them and then ended its turn, after which no Stop runs, so …
- [x] rival reading: Narrower: only the Stop-hook message and decision change. The stale-wait detection is just a warning string, with no new tracking of background jobs. — answered: rejected: a warning string needs a Stop to be shown, and an idle session has none; that is the whole gap
- [x] rival reading: Root-cause reading: also fix the specific trap, where a background script's `ps | grep` wait matches its own launcher and never ends. That would mean a guard or lint in `plugin/lib/fmguard.py` for self-matching waits, or a helper that excludes the own pid. — answered: adopted: as its own task, captured just now (a self-matching process-list wait flagged by the guard); this task stays the wake, which covers every never-ending wait, not this one trap
- [x] rival reading: Broader: the "typical time" is learned per task kind from history in `.sampo/tasks/`, not a fixed constant, and the drive's scheduler (`plugin/lib/fmcore.py`) gets a dependency notion ("depends on the wait") that it doesn't have today. — answered: rejected: a learned typical time per task kind and a dependency notion are larger than the failure needs; LONG_JOB_S is the existing fixed deadline and the since map already tracks each job
- [x] rival approach: Minimal hook change in `plugin/lib/fmhooks.py`: in the Stop handler, read the pending background records and the queue of planned tasks. If any unstarted task is not marked as depending on the wait, return a "continue" decision naming that next task instead of the wait message. Otherwise keep the w… — answered: rejected: same as line 1: the continue-with-queued-work decision exists; it cannot fire with no Stop
- [x] rival approach: Record background waits at launch (command, pid, start time, task id) in a small state file via `fmcore.py`. The hook then computes age against a per-kind typical duration, with a fixed fallback when there is no history. The stale message prints a concrete inspect command such as `ps -p <pid> -o et… — answered: rejected: the drive state already records each running job's first-seen time (since); a second record at launch duplicates it
- [x] rival approach: Dependency by explicit field: task files in `.sampo/tasks/` get an optional `waits_on` or `blocked_by` key. A task is "independent" when it doesn't name the wait. Default is independent, since a missing field shouldn't recreate the 2.4 h idle. — answered: rejected: an explicit waits_on field is not needed for the wake; the wake line tells the session to go on with queued work, and it knows what depends on the job
- [x] rival approach: Add a launch-time check in `plugin/lib/fmguard.py` that flags a background command whose `ps ... | grep <pattern>` would match its own shell or launcher (no `[x]` bracket trick, no `pgrep -f` self exclusion), as an addition on top of the hook change. — answered: adopted: the same as line 3, captured as its own task
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-11: ponytail: already off for the foreman project (settings.local.json, since T-4130); turned off for the JARVIS project the same way (its 'simplest, sh…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: A session left idle on a background wait that never ends is woken at the long-job deadline by a second Stop hook (asyncRewake), naming the stale job and telling it to inspect or stop it and go on with queued work (T-4525)
TITLE: Wake an idle session at the long-job deadline of a stuck background wait (T-4525)
LESSON: a rule that is only read at a Stop cannot help a session that has stopped; a deadline needs its own timer.
NUMBERS: JARVIS, 2026-11-12: 2.4 h idle on a wait that matched its own launcher, five planned tasks unstarted.
DOCS: docs/map/files-1.md row and MASTER.md bullet for plugin/hooks/wait-timer
## Why not caught
none: every drive-wait test ended at the Stop that began the wait; none asked what happens when the waited job never ends and no further Stop comes
## Measurements
JARVIS, 2026-11-12: 2.4 h idle on a wait that matched its own launcher, five planned tasks unstarted.
## Lessons
- a rule that is only read at a Stop cannot help a session that has stopped; a deadline needs its own timer.
## Files touched
- plugin/tests/test_wait_deadline.py
- plugin/lib/sampo/hooks.py
- plugin/hooks/wait-timer
- plugin/hooks/hooks.json
- docs/map/files-1.md
- MASTER.md
- .fm-scratch/dbg.py
- plugin/tests/test_docs.py
- plugin/tests/run.py
