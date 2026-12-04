---
id: T-4611
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T06:45:51Z
updated: 2026-11-14T09:01:49Z
builder_model: haiku
base: 37a52a9c4145c76643997957aa1ffb9607c27337
base_tree: a64419ff830ca118bc9bfc963ac4871054b9c027
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-14T07:15:08Z
plan0_scope: []
builder_returned: 2026-11-14T07:19:07Z
lane_stop: merged 2026-11-14T08:45:30Z
verified: strong
unproven: [docs]
lane_verified: 43c93dca2d21b148f845ff650d45c718fe7b9343
---
# The drive lets a session end its turn to wait for one background job ('the drive waits…
## Raw request
> FIX: the drive lets a session end its turn to wait for one background job ('the drive waits for background work and continues when it finishes') while independent queued tasks exist (JARVIS 2026-11-14: waiting on a CI watcher with three queued tasks, idle 5+ minutes, three times in one evening); when the queue holds a task that does not depend on the waited job, the Stop hook should start it instead of waiting
## Interpretation
Reading 1 (chosen): the Stop hook's drive, when the session has a background job running, lets the turn end with 'Sampo: the drive waits for background work (ID) and continues when it finishes (type continue to go on now)'. It does so even when the queue holds open tasks that do not depend on the waited job, so the session sits idle for the job's whole length (a CI watcher: tens of minutes). Wanted: before choosing to wait, the drive looks at the queue; when there is a queued or inbox task that is not the focused task, is not blocked, and does not depend on it (depends_on, inferred_deps), the Stop hook blocks the stop with the usual 'Start T-X now' instruction plus one line saying the background job ID is still running and its notification will arrive; only when nothing independent is queued does it wait as today. The focused task waiting on the job is checkpointed, not dropped. Reading 2 (ruled out): never wait; a session with an empty queue would spin. Reading 3 (ruled out): poll the job; the harness already notifies.
## Assumptions (confidence)
## Acceptance criteria
- [x] with a background job running and an independent open task queued the Stop hook tells the session to start that task and names the still-running job, and with only dependent tasks or an empty queue it waits as before — verify with `python3 plugin/tests/run.py test_drive_wait_queue`
## Non-goals
No change when the drive is off, paused, or autonomy forbids starting work; no new background polling; the lane-backlog and load gates still apply to builders.
## Approach (options → choice → why)
1) use what exists: the drive branch in hooks.py that prints 'the drive waits for background work', the next-task picker the drive already uses for 'Start T-X now', depends_on and inferred_deps, the focus lock's checkpoint rule. Measure: hook tests on a fixture project with a focused task and a running background job: an independent queued task, only dependent tasks, an empty queue, drive off. Likely outcome: a session waiting on CI works its queue; fails if: the session loses the waiting task (the instruction says checkpoint it and that the job's notification returns to it). 2) a time bound: wait at most N minutes, then start the next. Likely outcome: bounded idle; fails if: N minutes idle every time. 3) do less: the wait message lists the queued tasks. Likely outcome: visible; fails if: the turn still ends. Choice 1 (80%).
## Risks and rollback
Risk: a loop where the drive starts task after task while many jobs wait; the existing focus lock (one active task) and the per-turn drive cap stay, and the new branch only replaces a wait. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read the drive's wait branch and its next-task picker; failing tests in plugin/tests/test_drive_wait_queue.py for cases a-d; the branch; the instruction text; existing drive tests kept green; map note in a docs/map shard with room (not ops-3)
## Resume here
## Docs impact
docs/map/ops-2.md (a note on the queued-work-beside-a-wait rule)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_drive_wait_queue` → exit 0 · Ran 8 tests in 4.8s (1 jobs, 8 at a time; slowest: DriveWaitQueue 2s; cpu 4.5 s) / OK [ran] [tree bdf92c7cec77] [world c30dcdb9a4] (2026-11-14T07:17:10Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait_queue` → exit 0 · Ran 8 tests in 4.8s (1 jobs, 8 at a time; slowest: DriveWaitQueue 2s; cpu 4.5 s) / OK [ran] [tree bdf92c7cec77] [world c30dcdb9a4] (2026-11-14T07:17:10Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait_queue` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 8 more green in the cache / OK [ran] [tree 30e7892f551a] [world c30dcdb9a4] (2026-11-14T07:17:25Z)
- `python3 plugin/tests/run.py test_drive_wait_queue` → ✗ exit 1 · Ran 8 tests in 8.7s (1 jobs, 8 at a time; slowest: DriveWaitQueue 2s; cpu 5.5 s) / FAILED (1 classes: test_drive_wait_queue.DriveWaitQueue) (start tree + this task's tests) [ran] [tree 30e7892f551a] [world c30dcdb9a4] (2026-11-14T07:19:22Z)
- `python3 plugin/tests/run.py test_drive_wait_queue` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 8 at a time; slowest: ; cpu 1.2 s); 8 more green in the cache / OK [ran] [tree 30e7892f551a] [world c30dcdb9a4] (2026-11-14T07:19:22Z)
- (audit intent) `read the report, the wait branch and tests against the request: with only non-agent jobs running and no lane-takable side work, a second pass picks an independent queued or inbox task and the Stop blocks with checkpoint-then-start, naming the job; dependent-only and empty queues wait; a running builder keeps the old behaviour; each task offered once per running set` → held: test_drive_wait_queue 8 tests red-first, the existing drive modules green; the JARVIS cause is inferred from code paths, to confirm live after sync [tree f4a73a22a829] (2026-11-14T07:19:46Z)
- (audit edge) `read the report, the wait branch and tests against the request: with only non-agent jobs running and no lane-takable side work, a second pass picks an independent queued or inbox task and the Stop blocks with checkpoint-then-start, naming the job; dependent-only and empty queues wait; a running builder keeps the old behaviour; each task offered once per running set` → held: test_drive_wait_queue 8 tests red-first, the existing drive modules green; the JARVIS cause is inferred from code paths, to confirm live after sync [tree f4a73a22a829] (2026-11-14T07:19:46Z)
- (audit adversary) `read the report, the wait branch and tests against the request: with only non-agent jobs running and no lane-takable side work, a second pass picks an independent queued or inbox task and the Stop blocks with checkpoint-then-start, naming the job; dependent-only and empty queues wait; a running builder keeps the old behaviour; each task offered once per running set` → held: test_drive_wait_queue 8 tests red-first, the existing drive modules green; the JARVIS cause is inferred from code paths, to confirm live after sync [tree f4a73a22a829] (2026-11-14T07:19:47Z)
- (audit intent) `re-read after merging the trunk (T-4606, T-4577): the wait branch's second pass picks an independent queued or inbox task and blocks the Stop with checkpoint-then-start naming the job; dependent-only and empty queues wait; a running builder keeps the old behaviour; each task offered once per running set` → held: merge clean, no overlap with the veto or lane-verb changes; test_drive_wait_queue 8 tests red-first; the JARVIS cause is inferred, to confirm live after sync [tree 5836546f355f] (2026-11-14T07:47:43Z)
- (audit edge) `re-read after merging the trunk (T-4606, T-4577): the wait branch's second pass picks an independent queued or inbox task and blocks the Stop with checkpoint-then-start naming the job; dependent-only and empty queues wait; a running builder keeps the old behaviour; each task offered once per running set` → held: merge clean, no overlap with the veto or lane-verb changes; test_drive_wait_queue 8 tests red-first; the JARVIS cause is inferred, to confirm live after sync [tree 5836546f355f] (2026-11-14T07:47:44Z)
- (audit adversary) `re-read after merging the trunk (T-4606, T-4577): the wait branch's second pass picks an independent queued or inbox task and blocks the Stop with checkpoint-then-start naming the job; dependent-only and empty queues wait; a running builder keeps the old behaviour; each task offered once per running set` → held: merge clean, no overlap with the veto or lane-verb changes; test_drive_wait_queue 8 tests red-first; the JARVIS cause is inferred, to confirm live after sync [tree 5836546f355f] (2026-11-14T07:47:45Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait_queue` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 8 more green in the cache / OK [ran] [tree 2422becf6133] [world c30dcdb9a4] (2026-11-14T08:45:44Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b3aeb43f)` → as recorded before the merge, after lane tip 0b3aeb43f [tree 2422becf6133] (2026-11-14T08:45:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b3aeb43f)` → as recorded before the merge, after lane tip 0b3aeb43f [tree 2422becf6133] (2026-11-14T08:45:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b3aeb43f)` → as recorded before the merge, after lane tip 0b3aeb43f [tree 2422becf6133] (2026-11-14T08:45:44Z)
## Log
- 2026-11-14T06:45:51Z created
- 2026-11-14T06:56:08Z planned: it has criteria and steps
- 2026-11-14T07:14:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4611.builder.md
- 2026-11-14T07:15:08Z focused
- 2026-11-14T07:15:08Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-14T07:19:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T08:45:30Z merged worktree-agent-afcb8bcee8d3c2e25 in merge train
- 2026-11-14T08:46:14Z done
- 2026-11-14T08:46:25Z committed 27efec43d (1 file)
- 2026-11-14T08:46:31Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afcb8bcee8d3c2e25
- 2026-11-14T09:01:49Z verified: the full suite is green on 843f6b58c, which contains 43c93dca2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4525 [FIX M, done, 3 steps] FIX: the drive lets a session sit idle on a background wait that never ends: JARVIS… — lesson: a rule that is only read at a Stop cannot he…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-2790 [FIX M, done, 2 steps] The Stop drive ignores a background Bash job or Monitor the main thread is waiting on (a… — lesson: Background work has three starts (run_i…
- decision 2026-11-04: Filed gen-4's Missions 2-8 past rune step's 'build: Mission 1, focus T-2910' line instead of stopping there; the main thread builds the eight tasks …
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: The Stop hook's drive no longer lets a session end its turn to wait on a background job while an independent task is queued: it tells the session to checkpoint and start that task, naming the running job (T-4611)
TITLE: The drive starts an independent queued task while a background job runs instead of waiting (T-4611)
LESSON: A fallback that exists for the common case (a lane-takable offer) leaves a silent gap when its filters empty out; every "nothing to offer, so wait" exit needs a second pass that asks whether the session itself could do the work.
NUMBERS: none: a behaviour fix to hook text, no measured rate (a queued independent task now yields a block in 2 of 2 JARVIS-shaped fixtures, before 0 of 2, via test_drive_wait_queue)
DOCS: docs/map/ops-2.md (a note on the queued-work-beside-a-wait rule)
WHY-NOT-CAUGHT: The wait-branch tests only covered a focused session with a lane-takable queued task, so the research/planned/no-lane and unfocused shapes never ran; no test asked "is any queued task left unstarted when the turn ends on a wait".
## Measurements
none: a behaviour fix to hook text, no measured rate (a queued independent task now yields a block in 2 of 2 JARVIS-shaped fixtures, before 0 of 2, via test_drive_wait_queue)
## Why not caught
The wait-branch tests only covered a focused session with a lane-takable queued task, so the research/planned/no-lane and unfocused shapes never ran; no test asked "is any queued task left unstarted when the turn ends on a wait".
## Lessons
- A fallback that exists for the common case (a lane-takable offer) leaves a silent gap when its filters empty out; every "nothing to offer, so wait" exit needs a second pass that asks whether the session itself could do the work.
## Files touched
- plugin/tests/test_drive_wait_queue.py
- plugin/lib/sampo/hooks.py
- docs/map/ops-2.md
