---
id: T-4670
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T18:18:24Z
updated: 2026-11-18T21:40:41Z
builder_model: haiku
base: d6b251ac8f137d8eda2c751cf6a1392251acfa90
base_tree: 1a4e46321ae8a52f81d07e1d15610eb0ba3e57b2
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-14T21:27:17Z
plan0_scope: []
builder_returned: 2026-11-14T23:04:08Z
lane_stop: merged 2026-11-15T01:15:05Z
lane_verified: c686913b78c66531e5e9e148eed4344b5ca3c695
group: drive idle and wait timers
verified: strong
unproven: [docs]
---
# FIX: the drive's 'waits for background work' stop lets a session sit idle although its…
## Raw request
> FIX: the drive's 'waits for background work' stop lets a session sit idle although its own reply names the next queued task (JARVIS 2026-11-14: 'read the T-1341 log when its script ends, then build T-1347', idle until told): when background work is running and the queue has a workable task not depending on it, the continuation must name that task instead of waiting
## Interpretation
Reading 1 (chosen): on 2026-11-14 another machine's session ended a turn with 'read the T-1341 log when its script ends, then build T-1347' and sat idle on 'the drive waits for background work' until a person typed a line, although T-1347 was queued and did not depend on the running close script. T-4611 and T-4644 (both landed; read hooks.py near 'T-4611' and 'T-4644' in the drive's running branch, and _side_work) already offer an independent queued task while only non-agent jobs run. So the fault is in what that offer skips. Suspects, each to be proved or ruled out by a failing test before any fix: (a) each task is offered once per session (the 'offered' and 'made' lists): the session answered the first offer with 'after the log' and was never pushed again while the same wait lasted; (b) the close script was started detached (nohup or setsid inside a foreground command) so the hook saw no running job and took another branch; (c) the queued task was 'planned' or 'captured' and _side_work(startable=True) does not count it. Wanted: while background work runs and a workable queued task does not depend on it, a Stop that names no start of that task is continued with that task named, again at each Stop of that wait until the task is focused, blocked or deferred (bounded by the drive's own count limit). Folded in from T-4646 (same branch, same lane; log on T-4646 and close it with this one): (d) the wait timer's 'may be stuck, inspect or stop it' line fires at 20 minutes on a legitimate close queued behind CI: a job that is a queued close or a CI watch gets the deadline its own kind is known to take, said as 'still running after N min (typical M)'; (e) in full autonomy the 'nothing else is queued: check the product end to end' push is not held while a close job runs: hold it as T-4644 holds side work; (f) a close script detached with nohup or setsid inside a foreground command is invisible to the hook: the hook reads Sampo's own record of queued closes (the close queue's state), not only Claude Code's background list. Reading 2 (ruled out): push the queued task regardless of dependencies; a task that depends on the running close would start on a stale tree. Reading 3 (ruled out): leave (a) because the user can type continue; the user's standing direction is never to sit idle.
## Assumptions (confidence)
## Acceptance criteria
- [x] during a background wait a workable queued task that does not depend on the running job is named again at each Stop until it is focused, blocked or deferred, and a close started detached is seen through the close queue — verify with `python3 plugin/tests/run.py test_drive_wait_requeue`
- [x] a queued close or CI watch is not called stuck before its kind's typical time, and the end-to-end push is held while a close job runs — verify with `python3 plugin/tests/run.py test_drive_wait_requeue test_hooks`
## Non-goals
No new model call in the Stop hook; no change for a paused project or a headless run; a task that depends on the running job is never offered; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: hooks.py's drive branch (running, offered, made, _side_work, closing from T-4644), the wait-timer hook (T-4525) and its deadline table, the close queue's own state reader, tests test_drive_wait*.py and the module T-4644 added. Measure: one failing test per suspect that reproduces it (a session that declined an offer once is offered the same task at the next Stop of the same wait; a detached close is seen through the close queue; a planned task is startable), each run red on the start tree; a suspect that cannot be made red is reported as ruled out with the test kept as a pin. Then the drive and hook modules green and the hook's cost unchanged (no new process per Stop: one file read at most). Likely outcome: the repeat-offer rule plus the close-queue read, under 80 lines; fails if: re-offering each Stop loops a session that truly cannot start the task (bounded by DRIVE_MAX and by 'sampo task block' in the line, which the test must show ends it). 2) only the repeat offer (a). Likely outcome: the observed idle fixed; fails if: the cause was (b) and the hook never saw the job. 3) do less: a longer wait line that names the queued task without continuing. Likely outcome: no behaviour change; fails if: the session still idles. Choice 1 (80%).
## Risks and rollback
Risk: a repeated offer costs turns when the session has a good reason to wait (bounded by the drive count limit and ended by block or defer). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] a failing test per suspect; the fixes for those that are red; pins for those ruled out; drive and hook modules green; map note
## Resume here
<!-- auto -->
- 2026-11-14T22:49:19Z steps 1/1 done
- git: worktree-agent-ad477931b2f33f9dc; 1 uncommitted: plugin/tests/test_drive_wait_requeue.py
- touched since last checkpoint: plugin/hooks/hooks.json, plugin/hooks/wait-timer, docs/map/ops-2.md, docs/map/files-1.md, docs/map/files-lib-4.md, plugin/tests/test_drive_queued_finish.py, plugin/lib/sampo/hooks.py, plugin/tests/test_drive_wait_requeue.py
## Docs impact
docs/map/ops-2.md, docs/map/files-lib-4.md, docs/map/files-1.md
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_drive_wait_requeue test_hooks` → exit 0 · run.py: skipped 3 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 75ff43f8c028] [world c30dcdb9a4] (2026-11-14T21:36:52Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait_requeue test_hooks` → exit 0 · run.py: skipped 3 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 75ff43f8c028] [world c30dcdb9a4] (2026-11-14T21:36:52Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait_requeue test_wait_deadline` → exit 0 · Ran 1 tests in 4.6s (1 jobs, 8 at a time; slowest: DriveWrites 0s; cpu 4.1 s); 40 more green in the cache / OK [ran] [tree c0ee3dfd787b] [world c30dcdb9a4] (2026-11-14T22:26:03Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait_requeue test_wait_deadline` → exit 0 · Ran 17 tests in 210.4s (11 jobs, 8 at a time; slowest: DetachedClose 4s, Timer.test_a_job_that_ended_in_time_wakes_nothing 3s, Startable 3s; cpu 8.9 s; waited 205 s of 210 s wall for a slot (97%), 366 s summed over jobs); 28 more green in the cache / OK [ran] [tree 9e9adf25a140] [world c30dcdb9a4] (2026-11-14T23:03:51Z)
- (audit self) `hooks.py diff of both commits read from the main checkout: the repeat offer (offer_again past the said-once dedupe), _live_close on Sampo's own closing marker with a pid check, job_kind by the command's own ci-watch verb (shlex, command position, bounded), the timer's per-kind limit and its hook timeout 7500 s` → pass: test_drive_wait_requeue and the five other wait modules plus test_hooks and test_migrate green in the lane (387 tests); four of six shape modules not rerun after a one-line docs shortening (the train gate runs them) [tree 08d91c93fffd] (2026-11-14T23:04:22Z)
- (audit intent) `asked: a queued independent task named at each Stop of a wait until focused, blocked or deferred; a detached close seen; a close or CI watch not called stuck early; the end-to-end push held during a close; each suspect proved or ruled out` → pass: (a)(b)(d)(e)(f) red then fixed, (c) ruled out and pinned; the first version's word-list job kind was sent back and replaced by the command's structure [tree 08d91c93fffd] (2026-11-14T23:04:23Z)
- (audit edge) `a recycled pid on a stale closing marker; a session that cannot start the offered task; headless runs; a CI watch named only in a description; unbalanced quotes or a 4000+ char command` → pass with limits: repeats bounded by DRIVE_MAX and ended by task block; stale marker bounded by the 2 h demotion; the 7500 s hook timeout is pinned by number only, never run for 2 h; a CI watch past 20 min still drops to 'service' in the drive (captured) [tree 08d91c93fffd] (2026-11-14T23:04:24Z)
- `python3 plugin/tests/run.py test_drive_wait_requeue` → ✗ exit 1 · Ran 28 tests in 15.7s (6 jobs, 8 at a time; slowest: RepeatOffer 4s, DetachedClose 3s, Startable 2s; cpu 10.6 s) / FAILED (6 classes: test_drive_wait_requeue.RepeatOffer, test_drive_wait_requeue.DetachedClose, test_drive_wait_requeue.Startable, test_drive_wait_requeue.StuckLine, test_drive_wait_requeue.EndToEndPush, +1 more) (start tree + this task's tests) [ran] [tree 1b312a1b2d22] [world c30dcdb9a4] (2026-11-15T02:12:52Z)
- `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 28 more green in the cache / OK [ran] [tree 1b312a1b2d22] [world c30dcdb9a4] (2026-11-15T02:12:52Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 4 tests in 7.5s (1 jobs, 8 at a time; slowest: JobKind 0s; cpu 4.6 s); 24 more green in the cache / OK [ran] [tree 431d2a7fc4c7] [world c30dcdb9a4] (2026-11-15T02:49:19Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_wait_requeue test_hooks` → exit 0 · Ran 35 tests in 207.1s (142 jobs, 8 at a time; slowest: RepeatOffer 5s, Reload 4s, NoTaskGateQueue.test_a_bench_replay_never_asks_for_a_push_notification 2s; cpu 20.5 s; waited 199 s of 207 s wall for a slot (96%), 1429 s summed over jobs); 201 more green in the cache; joined 4 (127 tests green in a run beside this one) / OK [ran] [tree 431d2a7fc4c7] [world c30dcdb9a4] (2026-11-15T02:49:19Z)
- (audit intent) `merged in train o; both commits' hooks.py diff read before the train; red then green by sampo task prove` → a queued independent task is named at each Stop of a wait until focused, blocked or deferred; a detached close is seen; a close or CI watch is not called stuck early; the end-to-end push is held during a close [tree 431d2a7fc4c7] (2026-11-15T02:49:19Z)
- (audit edge) `merged in train o; both commits' hooks.py diff read before the train; red then green by sampo task prove` → repeats bounded by DRIVE_MAX and ended by task block; a stale closing marker bounded by the 2 h demotion; the 7500 s hook timeout is pinned by number only [tree 431d2a7fc4c7] (2026-11-15T02:49:19Z)
- (audit adversary) `merged in train o; both commits' hooks.py diff read before the train; red then green by sampo task prove` → hooks.json changes one number (the wait timer's timeout, 1500 to 7500 s) and adds no hook or command; a job's text cannot make itself a CI watch (only the command's own ci-watch verb at a command position counts, parsed with shlex, bounded at 4000 chars and one bash -c level); the closing marker is Sampo's own state with a pid check, so a job description cannot fake a close [tree 431d2a7fc4c7] (2026-11-15T02:49:19Z)
- (audit self) `merged in train o; both commits' hooks.py diff read before the train; red then green by sampo task prove` → no findings [tree 431d2a7fc4c7] (2026-11-15T02:49:19Z)
- (step 1) `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 29 tests in 17.7s (6 jobs, 8 at a time; slowest: RepeatOffer 4s, DetachedClose 2s, Startable 2s; cpu 13.5 s; waited 9 s of 18 s wall for a slot (49%), 29 s summed over jobs) / OK [ran] [tree 681e9e42c4b9] [world c30dcdb9a4] (2026-11-18T21:40:04Z)
- (audit adversary) `Traced _runs_ci_watch through shlex for quoting, pipes, env prefixes, wrappers, bash -c, descriptions, gh run watch, comments, heredocs; then fixed the comment gap (commenters off) and recorded the kind at PostToolUse.` → Only the ci-watch verb of sampo or fm at a command position counts; echo/grep/cat/quoted/gh run watch rejected. Leading and trailing # comments now handled with tests. Remaining gaps (wrapper flag values, then/do) only fall back to the old 20 min limit. [tree 681e9e42c4b9] (2026-11-18T21:40:36Z)
- (audit intent) `Read hooks.py repeat offer, _live_close, close-ID pseudo-job, job_limit/drive_waits_on, wait_wake, wait_timer and tests; re-checked after 044f2f44f.` → Met: queued task named at each Stop until focused/blocked/deferred, bounded by DRIVE_MAX; CI kind now recorded at PostToolUse so it no longer depends on payload command. [tree 681e9e42c4b9] (2026-11-18T21:40:38Z)
- (audit edge) `Read wait_timer, _live_close, state(), kinds handling for no TTY, resume, missing/corrupt state.` → Robust: timer exits 0 on missing data; headless unchanged. Low gaps (pid 0/-1 marker, corrupt kinds value) only bound by 2h or silent no-wake. [tree 681e9e42c4b9] (2026-11-18T21:40:39Z)
- (audit operator) `Read hooks.json Stop entries, timer deadline math (timeout 7500 > 7200+6), docs/map.` → One background python per session, no model call; repeat offer bounded by DRIVE_MAX; test pins the timeout. [tree 681e9e42c4b9] (2026-11-18T21:40:40Z)
- (audit maintainer) `Read test_drive_wait_requeue.py fully; 29 tests pass, new ones fail without the change.` → Tests would fail pre-change; added comment and PostToolUse-to-Stop cases. [tree 681e9e42c4b9] (2026-11-18T21:40:41Z)
## Log
- 2026-11-14T18:18:24Z created
- 2026-11-14T18:42:16Z check first whether T-4644 (in train l) already covers this: it starts an independent queued task while a background job holds a task's close
- 2026-11-14T20:38:02Z planned: it has criteria and steps
- 2026-11-14T21:26:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4670.builder.md
- 2026-11-14T21:27:17Z focused
- 2026-11-14T21:27:17Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-14T22:26:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T23:04:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T01:15:05Z merged worktree-agent-ad477931b2f33f9dc in merge train
- 2026-11-15T01:32:17Z verified: the full suite is green on 64b873121, which contains c686913b7
- 2026-11-15T02:53:54Z done
- 2026-11-15T08:47:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad477931b2f33f9dc
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4525 [FIX M, done, 3 steps] FIX: the drive lets a session sit idle on a background wait that never ends: JARVIS… — lesson: a rule that is only read at a Stop cannot he…
- T-4644 [FIX M, done, 1 steps] Drive's stop hook keeps telling a session to run 'sampo task finish ID' while a… — lesson: A time-based demotion of long jobs must not appl…
- decision 2026-11-05: standing (T-3054 miss): the merge queue puts the lanes the user is waiting to see first (the live page before internals), and while a merge waits fo…
## Close fields
CHANGELOG: A queued independent task is named at every Stop of a background wait until it is focused, blocked or deferred, a detached close is seen through Sampo's own close record, the wait timer calls a close or CI watch stuck only at twice its typical time, and the end-to-end push is held while a close runs (T-4670)
TITLE: Drive keeps naming queued work during a wait and sees detached closes (T-4670)
LESSON: A once-per-session offer plus a said-once dedupe silently turns a nudge into idling, so a nudge must repeat until its way out is taken, and a timer's hook timeout must outlast its longest deadline.
NUMBERS: none: behaviour fix, no metric measured
DOCS: docs/map/ops-2.md, docs/map/files-lib-4.md, docs/map/files-1.md
WHY-NOT-CAUGHT: the T-4611 and T-4644 tests asserted the once-only offer as the intended behaviour, and no test ran a session that answers an offer with "after the log"
## Measurements
none: behaviour fix, no metric measured
## Why not caught
the T-4611 and T-4644 tests asserted the once-only offer as intended, and no test ran a session that answers an offer with 'after the log'
## Lessons
- A once-per-session offer plus a said-once dedupe turns a nudge into idling: a nudge repeats until its way out is taken; and a job's kind is read from its command's structure, never from words.
## Files touched
- plugin/tests/test_drive_wait_requeue.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_drive_wait_queue.py
- plugin/hooks/hooks.json
- plugin/hooks/wait-timer
- docs/map/ops-2.md
- docs/map/files-1.md
- docs/map/files-lib-4.md
- plugin/tests/test_drive_queued_finish.py
