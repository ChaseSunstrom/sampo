---
id: T-5906
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/recover.py, plugin/tests/test_local_builder_resume.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-22T17:42:10Z
updated: 2026-12-03T05:13:41Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_localruns.py -q, python3 -m pytest plugin/tests/test_lanes.py -q, python3 -m pytest plugin/tests/test_recover.py -q]
base: c878a8926e3fdb7e4ae7511495564c1545b41161
base_tree: 1dc9486cbf3fff21d71847ddc4d75b2619142ac6
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-28T06:02:01Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/recover.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
pilot_for: tip:b93c2871e6388560597619bc5e9729ae836d4569
review_tree: 661687f104f6
pilot_tip: b93c2871e6388560597619bc5e9729ae836d4569
pilot_code: a7a5d43c8df2
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T07:06:01Z
changes_asked_tree: 4d797370eafe
pilot_reason: 
pilot_done_at: 2026-11-28T08:53:25Z
pilot_exc_tip: b93c2871e6388560597619bc5e9729ae836d4569
pilot_exc_tries: 3
run_kept: ~/.claude/foreman.lanes/T-5906
resume_why: the lane pilot asked for changes (intent, adversary, edge after 1 fix round) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: smith.py edits refused by a lease (T-5906 fix round 1) (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the c
recoveries: [run_unfinished@2026-11-28T07:51:21Z]
pilot_done_for: tip:b93c2871e6388560597619bc5e9729ae836d4569
pilot_done_tip: b93c2871e6388560597619bc5e9729ae836d4569
pilot_outcome: accepted
deferred_to: T-7651
deferred_tree: 427f6aec21ab
reviewed_tip: b93c2871e6388560597619bc5e9729ae836d4569
accepted_tip: b93c2871e6388560597619bc5e9729ae836d4569
accepted_at: 1795858873.7
lane_stop: merged 2026-11-28T09:51:52Z
---
# Local lanes resume and recover as local runs, not Claude agents, and their trailers carry a real lesson and numbers
## Raw request
> Local lanes resume and recover as local runs, not Claude agents, and their trailers carry a real lesson and numbers
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane resume and sampo recover on a lane briefed --model local relaunch sampo lane local, never an Agent line; builder_proc is cleared after a stopped run — verify with `python3 plugin/tests/run.py test_lanes -k LocalBuilder`
- [x] sampo code --lane writes LESSON and NUMBERS trailers from the run (or 'none: <why>'), not a bare none — verify with `python3 plugin/tests/run.py test_lanes -k LocalBuilder`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Teach resume/recover the local builder kind; clear builder_proc on stop; fill the trailers from the run's journal
## Resume here
<!-- auto -->
- 2026-11-28T06:04:49Z step 1/1: Teach resume/recover the local builder kind; clear builder_proc on stop; fill the trailers from the run's journal
- git: foreman/T-5906; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_local_builder_resume.py
- touched since last checkpoint: plugin/tests/test_local_builder_resume.py, plugin/lib/sampo/lanes.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k LocalBuilder` → exit 0 · Ran 34 tests in 6.4s (21 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 5s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 3s; cpu 19.2 s) / OK [ran] [tree 4bc170e6177e] [world c30dcdb9a4] (2026-11-28T06:06:07Z)
- (step 1) `python3 plugin/tests/run.py -k LocalBuilder` → exit 0 · Ran 34 tests in 7.5s (21 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 5s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 3s; cpu 20.1 s) / OK [ran] [tree c0d9dd4cee17] [world c30dcdb9a4] (2026-11-28T06:25:42Z)
- (step 1) `python3 plugin/tests/run.py -k LocalRunTrailers` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: LocalRunTrailers 0s; cpu 1.0 s) / OK [ran] [tree c0d9dd4cee17] [world c30dcdb9a4] (2026-11-28T06:25:45Z)
- `python3 plugin/tests/run.py -k LocalBuilderResume` → ✗ exit 1 · Ran 3 tests in 5.2s (1 jobs, 16 at a time; slowest: LocalBuilderResume 1s; cpu 5.0 s) / FAILED (1 classes: test_local_builder_resume.LocalBuilderResume) (start tree + this task's tests) [ran] [tree c0d9dd4cee17] [world c30dcdb9a4] (2026-11-28T06:26:03Z)
- `python3 plugin/tests/run.py -k LocalBuilderResume` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: LocalBuilderResume 1s; cpu 1.5 s) / OK [ran] [tree c0d9dd4cee17] [world c30dcdb9a4] (2026-11-28T06:26:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 31 tests in 6.5s (20 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 5s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 3s; cpu 19.0 s) / OK [ran] [tree c0d9dd4cee17] [world c30dcdb9a4] (2026-11-28T06:26:16Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 31 tests in 6.5s (20 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 5s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 3s; cpu 19.0 s) / OK [ran] [tree c0d9dd4cee17] [world c30dcdb9a4] (2026-11-28T06:26:16Z)
- (audit self) `prove: resume tests fail on start tree, pass now; LocalBuilder 34 OK; LocalRunTrailers 2 OK; test_recover 109 OK; test_localruns 80 OK; test_lanes: 6 failures (LaneStart lock timeout, RecoverAfterStop, DerivedChangelog x2, Lanes without-edit, BuilderChores multiedit) identical on clean HEAD, pre-existing` → no findings [tree c0d9dd4cee17] (2026-11-28T06:26:16Z)
- (audit self) `prove: resume tests fail on start tree, pass now; LocalBuilder 34 OK; LocalRunTrailers 2 OK; test_recover 109 OK; test_localruns 80 OK; test_lanes: 6 failures identical on clean HEAD, pre-existing` → no findings [tree c0d9dd4cee17] (2026-11-28T06:26:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 31 tests in 6.7s (20 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 5s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 4s; cpu 19.7 s) / OK [ran] [tree 661687f104f60bdfa7b6dee573c7c49d6447b53c] [world c30dcdb9a4] (2026-11-28T06:27:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 31 tests in 7.2s (20 jobs, 16 at a time; slowest: LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 5s, LocalBuilderTimeRun.test_a_run_that_is_not_a_lane_run_keeps_exit_1_on_a_deadline 5s, LocalBuilderTimeRun.test_a_test_that_is_still_not_written_after_the_rounds_for_it_falls_to_the_fix_rounds 3s; cpu 18.9 s) / OK [ran] [tree 661687f104f60bdfa7b6dee573c7c49d6447b53c] [world c30dcdb9a4] (2026-11-28T06:27:25Z)
- (audit intent) `fm audit run (findings deferred to T-7651)` → ok [tree 427f6aec21ab] (2026-11-28T09:41:08Z)
- (audit adversary) `fm audit run (findings deferred to T-7651)` → ok [tree 427f6aec21ab] (2026-11-28T09:41:09Z)
- (audit edge) `fm audit run (findings deferred to T-7651)` → ok [tree 427f6aec21ab] (2026-11-28T09:41:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b93c2871e)` → as recorded before the merge, after lane tip b93c2871e [tree aaa573d06fdd] (2026-11-28T09:52:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b93c2871e)` → as recorded before the merge, after lane tip b93c2871e [tree aaa573d06fdd] (2026-11-28T09:52:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b93c2871e)` → as recorded before the merge, after lane tip b93c2871e [tree aaa573d06fdd] (2026-11-28T09:52:12Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b93c2871e)` → as recorded before the merge, after lane tip b93c2871e [tree aaa573d06fdd] (2026-11-28T09:52:12Z)
## Log
- 2026-11-22T17:42:10Z created
- 2026-11-27T12:25:43Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/recover.py
- 2026-11-28T06:01:59Z lane: ~/.claude/foreman.lanes/T-5906 on foreman/T-5906
- 2026-11-28T06:02:01Z focused
- 2026-11-28T06:02:01Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-28T06:04:10Z scope widened: plugin/tests/test_local_builder_resume.py, a new test file (T-5906's own tests; test_lanes.py is leased by T-5807 now)
- 2026-11-28T06:09:43Z scope widened to plugin/lib/sampo/smith.py: the LESSON and NUMBERS trailers are filled in _finish_lane, which lives there (first_red init and note_fail record in Run)
- 2026-11-28T06:09:45Z set scope=['plugin/lib/sampo/smith.py']
- 2026-11-28T06:09:49Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/recover.py', 'plugin/tests/test_local_builder_resume.py', 'plugin/tests/test_lanes.py']
- 2026-11-28T06:26:39Z affected tests waived: sampo run worker: the full gate runs at the lane merge (sampo run), and a worker may not run sampo check; the affected suites ran here and are green for this change (LocalBuilder, LocalRunTrailers, te
- 2026-11-28T06:26:41Z done
- 2026-11-28T06:26:49Z committed 0f030edbe (5 files)
- 2026-11-28T06:27:10Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T07:08:37Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T07:52:30Z blocked: Tests not run: every run of plugin/tests/run.py (the only test path a run worker may use) is refused by the PreToolUse guard, which says it sets TMPDIR and moves Sampo's state folder, so the user decides. Uncommitted, untested: lanes.py (resumed local lane with no JARVIS profile raises PolicyError, never sonnet), smith.py (first_red redacted and journalled, ANDON findings 2 and 4 applied after the smith.py lease cleared), test_lanes.py (LocalBuilderResume, LocalBuilderRunTrailers, LocalBuilderFirstRed moved in), test_local_builder_resume.py deleted. Compiled OK, not run. Next: run python3 plugin/tests/run.py test_lanes -k LocalBuilder once the guard allows it, then commit and sampo task finish.
- 2026-11-28T08:02:55Z lane pilot: reviewed at b93c2871e638, changes needed: waiting for the builder's next commit
- 2026-11-28T08:53:25Z lane pilot: reviewed at b93c2871e638, changes needed: waiting for the builder's next commit
- 2026-11-28T09:51:52Z merged foreman/T-5906 in merge train
- 2026-11-28T09:52:23Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-28T09:52:28Z done
- 2026-11-28T09:52:28Z land: close commit pending
- 2026-11-28T10:22:26Z land: close committed
- 2026-12-03T05:13:41Z lane removed: ~/.claude/foreman.lanes/T-5906
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- T-3353 [CLEAN M, blocked, 2 steps] Tonight's lessons into the prompts every session loads: the operating rules, MASTER.md and its ops map, and the builder and reviewer a…
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- decision 2026-11-27: Recover's tip branch mirrors resume
- similar past tasks were M: consider --tier M
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/recover.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A Mock run stand-in must carry every field _finish_lane reads: getattr on a Mock returns a Mock, so a new run field fails mock-based tests with TypeError, not a clear miss
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_lanes.py
- plugin/tests/test_local_builder_resume.py
## Measurements
none: not measured by the builder
