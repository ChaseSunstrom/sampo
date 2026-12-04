---
id: T-5591
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T09:12:16Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:27:52Z
plan0_scope: []
review_tree: 3c95bbe9a436
builder_returned: 2026-11-22T07:02:12Z
reviewed_tip: 6dba85919ea5d219b25deb60c090e911a4091cd0
accepted_at: 1795330983.2
lane_stop: merged 2026-11-22T08:00:15Z
verified: strong
unproven: [meaning, perf-typed]
---
# Sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish…
## Raw request
> PERFORMANCE: sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish jobs and task-output tails; `sampo pulse --wait 170` returns on any change or job exit. lane land, train, verify, check and task finish register in the jobs registry. Replaces 457 lead poll turns (209 pgrep/ps turns, 256 KB) and the main sessions' for-loop polling (~3.6M a day across sessions)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): two parts. (a) Registration: every long verb records itself in the jobs registry for its run, at ONE place, recover.around (recover.py:104, called by cli.main at cli.py:12075), widened from recover._kind (recover.py:74, today only land/train without --bg, night, run, ship) to also lane verify, lane precheck, check, task finish; entries are jobsreg 'manual' records (jobsreg.add/end, jobsreg.py:88/123: a record, never a command, so recover never restarts them), ended with 'exit N'. (b) A new verb 'sampo pulse' joins what exists: jobsreg.rows(p) (running jobs, ended with result), the last line of each job's log (jobprog.last_line, jobprog.py:79), os.getloadavg, lanes.disk_usage (lanes.py:4798) free GB, lane counts from board.part_lanes (board.py:63: building/waiting/parked) and the train line from board.part_train (board.py:102); under 40 lines; '--wait N' (N capped at 170) polls every 2 s and returns when the snapshot digest changes or a job ends, printing the ended job's result and last 5 log lines.
Reading 2 (ruled out): register each verb inside lanes.py/train.py/cli.py separately (the lead's note lists lane land, train, verify, precheck, task finish, check, run). Ruled out: five edits in three big files, and a verb added later would be missed; recover.around already sees every command once.
Reading 3 (ruled out): read the process list (live.jobs, live.py:370) instead of registering. Ruled out: it only knows the JOBS regexes (live.py:50), has no result or exit code, and gives no 'job ended' signal for --wait.
## Assumptions (confidence)
## Acceptance criteria
- [x] a verify/check/task-finish/land run appears in jobsreg.rows while it runs and is 'ended' with its exit code after — verify with `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover`
- [x] sampo pulse prints jobs, load, free disk GB, lane counts and the train line in under 40 lines; --wait N returns early when a job ends and by N seconds otherwise (N capped at 170) — verify with `python3 plugin/tests/run.py test_pulse`
## Non-goals
OVERLAP with T-5593 (sampo wait, another planner's batch): T-5593's verb waits on one job id, pid or file condition for up to 570 s; pulse --wait waits on ANY change in the whole board for at most 170 s (the foreground limit). Pulse does not take an id, pid or file condition, and does not raise task wait's default. If T-5593 lands first, pulse --wait reuses its poll-until-digest helper; if pulse lands first, T-5593 reuses pulse's digest loop. Whichever builds second greps for the other's helper before writing its own. Also not here: the Stop-drive block and 'sampo next' one-line form (separate capture), killing or restarting jobs, any change to sampo jobs add/end behaviour, the Board's jobs panel.
## Approach (options → choice → why)
Options:
A. Widen recover._kind/around (recover.py:74,104) to register manual jobsreg entries for land, train, verify, precheck, check, task finish and run; new cmd_pulse in plugin/lib/sampo/jobsreg.py (next to cmd_jobs, jobsreg.py:177) wired with lazy() like 'jobs' at cli.py:9773; --wait loops on a digest of the pulse dict. Fails if: around fires for the --bg parent that returns at once (recover._kind skips bg for that reason; keep skipping it) or a verb run inside a lane test registers entries that make test_jobsreg's counts drift.
B. Register inside each verb (lanes.py cmd_lane at :733 for land/train/verify/precheck, cli.py task_finish :1702, cmd_check :6585). Fails if: a verb added later is missed, and three big files take edits for one idea.
C. use what exists: only 'sampo jobs add' by hand in the lead's loop. Fails if: nothing registers itself, which is today's gap (jobs shows nothing for a train).
D. do less: pulse prints snapshot only, no --wait and no registration (reads live.jobs, live.py:370). Fails if: it cannot say a job ended or what it returned, so the lead still polls; the 170 s wait is the saving.
Choice A (82%): one hook point, every existing collector reused, only cmd_pulse and the wait loop are new code. Tests: plugin/tests/test_pulse.py (new, style of test_jobsreg.py), plus test_jobsreg.py and test_recover.py still green.
## Risks and rollback
Risk: registering on every sampo check call writes a file per call: only the full-gate 'check' (not --affected/--lock) and keep the entry removal/aging in jobsreg._prune; a crash leaves state 'gone', which pulse hides after KEEP_S. Risk: --wait must exit when the producer is gone (memory: watch must exit on report): it ends by its own deadline, no pipe. Rollback: revert; the entries are inert records.
Blast radius (sampo graph blast): co-changes plugin/tests/test_jobsreg.py, MASTER.md, docs/map/files-lib-2.md, plugin/lib/fmjobsreg.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] TEST first plugin/tests/test_pulse.py: a fake job registered through jobsreg.add then ended flips the pulse digest and ends --wait 5 early; no change returns at the cap; recover.around registers and ends an entry for kind 'verify' (fixture style of test_jobsreg.py).
2. [x] recover._kind (recover.py:74) names verify, precheck, check (full gate only), task finish; around (recover.py:104) also jobsreg.add/end around the body with 'exit N', log = the verb's own log when it has one (train.py:3309 land.log); a failure to write never stops the job.
3. [x] jobsreg.pulse(p) -> dict and text(); cmd_pulse(args) with --wait N (cap 170, 2 s poll, digest compare); parser next to jobs at cli.py:9773 with a help tier; test_help/doc-map lines as the suite asks.
## Resume here
<!-- auto -->
- 2026-11-22T06:59:35Z step 1/3: TEST first plugin/tests/test_pulse.py: a fake job registered through jobsreg.add then ended flips the pulse digest and ends --wait 5 early; no change returns at the cap; recover.around registers and ends an entry for kind 'verify' (fixture style of test_jobsreg.py).
- git: worktree-agent-ae8ca75b033509a94; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/jobsreg.py, plugin/lib/sampo/pulse.py, plugin/lib/sampo/recover.py, plugin/tests/test_pulse.py
- touched since last checkpoint: plugin/tests/test_pulse.py, plugin/lib/sampo/jobsreg.py, plugin/lib/sampo/pulse.py, plugin/lib/sampo/recover.py, plugin/lib/sampo/cli.py
## Docs impact
none: the verb's help line carries its usage; the docs map is not updated in this lane
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_pulse` → ✗ exit 1 · Ran 9 tests in 13.8s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 7.7 s) / FAILED (1 classes: test_pulse.Pulse) [ran] [tree a9c74853bfc1] [world c30dcdb9a4] (2026-11-22T06:31:22Z)
- (step 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 5 tests in 20.8s (3 jobs, 16 at a time; slowest: LaneRecovery 1s, Recover 0s, Jobsreg 0s; cpu 8.0 s; waited 11 s of 21 s wall for a slot (52%), 23 s summed over jobs); 14 more green in the cache / OK [ran] [tree f7ff08c43484] [world c30dcdb9a4] (2026-11-22T06:34:52Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse` → ✗ exit 1 · Ran 9 tests in 9.0s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 5.1 s) / FAILED (1 classes: test_pulse.Pulse) [ran] [tree ba482569ac96] [world c30dcdb9a4] (2026-11-22T06:36:54Z)
- (ac 1) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → ✗ exit 1 · Ran 41 tests in 23.4s (5 jobs, 16 at a time; slowest: Recover 2s, LaneRecovery 2s, Jobsreg 1s; cpu 15.0 s; waited 6 s of 23 s wall for a slot (27%), 15 s summed over jobs) / FAILED (1 classes: test_pulse.Pulse) [ran] [tree ba482569ac96] [world c30dcdb9a4] (2026-11-22T06:37:27Z)
- (step 3) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → ✗ exit 1 · Ran 27 tests in 38.6s (4 jobs, 16 at a time; slowest: Recover 2s, LaneRecovery 1s, Pulse 1s; cpu 14.0 s; waited 20 s of 39 s wall for a slot (51%), 28 s summed over jobs); 14 more green in the cache / FAILED (1 classes: test_pulse.Pulse) [ran] [tree 87645f874694] [world c30dcdb9a4] (2026-11-22T06:38:16Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse` → ✗ exit 1 · Ran 10 tests in 48.9s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 5.5 s; waited 40 s of 49 s wall for a slot (82%), 40 s summed over jobs) / FAILED (1 classes: test_pulse.Pulse) [ran] [tree 1888e52fd33a] [world c30dcdb9a4] (2026-11-22T06:40:48Z)
- (ac 1) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → exit 0 · Ran 42 tests in 42.8s (7 jobs, 16 at a time; slowest: Recover 3s, Jobsreg 3s, Pulse 2s; cpu 15.6 s; waited 20 s of 43 s wall for a slot (47%), 70 s summed over jobs) / OK [ran] [tree 4f30def0537e] [world c30dcdb9a4] (2026-11-22T06:41:40Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → exit 0 · Ran 42 tests in 42.8s (7 jobs, 16 at a time; slowest: Recover 3s, Jobsreg 3s, Pulse 2s; cpu 15.6 s; waited 20 s of 43 s wall for a slot (47%), 70 s summed over jobs) / OK [ran] [tree 4f30def0537e] [world c30dcdb9a4] (2026-11-22T06:41:40Z)
- (step 3) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → exit 0 · Ran 4 tests in 11.6s (4 jobs, 16 at a time; slowest: LaneRecovery.test_recover_never_resumes_over_a_live_builder_that_is_not_stalled 1s, LaneRecovery.test_recover_frees_the_lane_keeps_the_work_logs_the_attempt_and_prints_the_agent_line 1s, LaneRecovery.test_recover_leaves_a_lane_it_cannot_tell_about_alone_and_says_why 1s; cpu 8.3 s); 38 more green in the cache / OK [ran] [tree 4f30def0537e] [world c30dcdb9a4] (2026-11-22T06:44:58Z)
- (step 4) `python3 plugin/tests/run.py test_pulse` → ✗ exit 1 · Ran 15 tests in 9.4s (1 jobs, 16 at a time; slowest: Pulse 1s; cpu 5.4 s) / FAILED (1 classes: test_pulse.Pulse) [ran] [tree 4de17364dab3] [world c30dcdb9a4] (2026-11-22T06:57:26Z)
- (step 5) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → ✗ exit 1 · Ran 47 tests in 31.6s (5 jobs, 16 at a time; slowest: Recover 2s, Pulse 2s, LaneRecovery 1s; cpu 15.3 s) / FAILED (1 classes: test_jobsreg.Jobsreg) [ran] [tree 98323d1660d2] [world c30dcdb9a4] (2026-11-22T06:59:23Z)
- (ac 1) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → exit 0 · Ran 32 tests in 34.8s (4 jobs, 16 at a time; slowest: Recover 2s, Jobsreg 2s, LaneRecovery 1s; cpu 14.0 s; waited 20 s of 35 s wall for a slot (58%), 60 s summed over jobs); 15 more green in the cache / OK [ran] [tree 2a8927986e17] [world c30dcdb9a4] (2026-11-22T07:00:53Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → exit 0 · Ran 32 tests in 34.8s (4 jobs, 16 at a time; slowest: Recover 2s, Jobsreg 2s, LaneRecovery 1s; cpu 14.0 s; waited 20 s of 35 s wall for a slot (58%), 60 s summed over jobs); 15 more green in the cache / OK [ran] [tree 2a8927986e17] [world c30dcdb9a4] (2026-11-22T07:00:53Z)
- (step 5) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → exit 0 · Ran 4 tests in 30.0s (2 jobs, 16 at a time; slowest: LaneRecovery 2s, Recover 1s; cpu 7.9 s; waited 20 s of 30 s wall for a slot (67%), 40 s summed over jobs); 43 more green in the cache / OK [ran] [tree 2a8927986e17] [world c30dcdb9a4] (2026-11-22T07:01:25Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → pulse one-screen board and early-returning wait [tree 2a8927986e17] (2026-11-22T07:03:01Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → log path bound to state/cache/tmp roots; credential check at write and read [tree 2a8927986e17] (2026-11-22T07:03:01Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → vanished job named by id; no-project verb registers nothing [tree 2a8927986e17] (2026-11-22T07:03:02Z)
- (audit operator) `read the output and refusals a user sees` → board read every 10 s, registry every 2 s, docstring says so [tree 2a8927986e17] (2026-11-22T07:03:02Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → stray cli edit reverted; end-to-end exit-code test [tree 2a8927986e17] (2026-11-22T07:03:02Z)
- (ac 1) `python3 plugin/tests/run.py test_pulse test_jobsreg test_recover` → exit 0 · Ran 33 tests in 56.9s (4 jobs, 16 at a time; slowest: Recover 6s, LaneRecovery 4s, Pulse 3s; cpu 29.1 s; waited 10 s of 57 s wall for a slot (18%), 19 s summed over jobs); 16 more green in the cache / OK [ran] [tree 14d1d081e12b] [world c30dcdb9a4] (2026-11-22T09:11:14Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse` → exit 0 · Ran 0 tests in 9.6s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 15 more green in the cache / OK [ran] [tree 14d1d081e12b] [world c30dcdb9a4] (2026-11-22T09:11:14Z)
- (step 1) `python3 plugin/tests/run.py test_pulse` → exit 0 · Ran 0 tests in 9.6s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 15 more green in the cache / OK [ran] [tree 14d1d081e12b] [world c30dcdb9a4] (2026-11-22T09:11:14Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6dba85919)` → as recorded before the merge, after lane tip 6dba85919 [tree 14d1d081e12b] (2026-11-22T09:11:14Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6dba85919)` → as recorded before the merge, after lane tip 6dba85919 [tree 14d1d081e12b] (2026-11-22T09:11:14Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6dba85919)` → as recorded before the merge, after lane tip 6dba85919 [tree 14d1d081e12b] (2026-11-22T09:11:14Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6dba85919)` → as recorded before the merge, after lane tip 6dba85919 [tree 14d1d081e12b] (2026-11-22T09:11:14Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6dba85919)` → as recorded before the merge, after lane tip 6dba85919 [tree 14d1d081e12b] (2026-11-22T09:11:14Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:14:06Z planned: it has criteria and steps
- 2026-11-22T06:14:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5591.builder.md
- 2026-11-22T06:27:52Z focused
- 2026-11-22T06:27:52Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:38:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:46:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T07:02:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:15Z merged worktree-agent-ae8ca75b033509a94 in merge train
- 2026-11-22T08:13:43Z land: close refused: T-5591 not finished, nothing ran: 1 thing missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; its lane is kept @ 6075b9edc6c5 6dba85919 eb8fbd5683e8
- 2026-11-22T09:11:26Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:11:43Z done
- 2026-11-22T09:11:43Z land: close commit pending
- 2026-11-22T09:12:12Z committed 2281be64e (1 file)
- 2026-11-22T09:12:15Z land: close committed
- 2026-11-22T09:12:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae8ca75b033509a94
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5593 [PERFORMANCE M, active, 4 steps] One-call waits: a `sampo wait` verb (job id, pid or file condition, up to 570 s, returns…
- T-5599 [PERFORMANCE M, active, 3 steps] Multi-id verbs: `sampo task show IDS --section X` and `sampo task ls IDS` take several…
- T-5592 [PERFORMANCE M, active, 4 steps] Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: sampo pulse shows the load, the disk, the lanes, the train and the long jobs with their logs' last lines, and --wait N returns early when a job ends or the board changes (T-5591)
TITLE: Sampo pulse: one screen for the board, a wait that returns on a change, and the long verbs in the jobs registry (T-5591)
LESSON: A long verb that registers itself is one wrapper at the one call site, with the exit code taken from the verb's own return, not from a copy of its logic in each verb
NUMBERS: none: no timing was measured; the wait's poll reads the board every 2 s, bounded by a 170 s cap
DOCS: none: the verb's help line carries its usage; the docs map is not updated in this lane
## Measurements
none: no timing was measured; the wait's poll reads the board every 2 s, bounded by a 170 s cap
## Lessons
- A long verb that registers itself is one wrapper at the one call site, with the exit code taken from the verb's own return, not from a copy of its logic in each verb
## Plan gaps
- failed first: step 1 TEST first plugin/tests/test_pulse.py: a fake job registered through jobsreg.add then ended flips t…
- failed first: step 3 jobsreg.pulse(p) -> dict and text(); cmd_pulse(args) with --wait N (cap 170, 2 s poll, digest compa…
## Files touched
- plugin/tests/test_pulse.py
- plugin/lib/sampo/recover.py
- plugin/lib/sampo/pulse.py
- ANDON.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/jobsreg.py
- plugin/tests/test_jobsreg.py
