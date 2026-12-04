---
id: T-4614
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T07:26:22Z
updated: 2026-11-14T09:01:49Z
builder_model: haiku
base: 37a52a9c4145c76643997957aa1ffb9607c27337
base_tree: a64419ff830ca118bc9bfc963ac4871054b9c027
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-14T07:34:11Z
plan0_scope: []
builder_returned: 2026-11-14T08:07:49Z
lane_stop: merged 2026-11-14T08:45:30Z
verified: strong
unproven: [docs]
lane_verified: 843f6b58cd9fac1e72bfbe48c58932acc9f8958c
---
# Smith stopping out of time (or on any refusal that ends the run) leaves half-made edits…
## Raw request
> FIX: Smith stopping out of time (or on any refusal that ends the run) leaves half-made edits in the tree, so checks that passed before the work are left broken (exam run all14-04f8, 2026-11-14: 4 of 14 runs ended 'out of time' and broke 5 kept checks; one had its keep check green before the work): keep a snapshot of the tree at each point the keep check was last green, and when a run ends without closing and the keep check is red where it was green, restore the newest green snapshot and say what was set aside (kept as a patch file the resume can reapply)
## Interpretation
Reading 1 (chosen): when a Smith run (sampo code) ends without a clean finish (the two 'stopped: out of time' CodeErrors in smith.py, and any other CodeError or refusal that ends the run mid-work), the tree is left as the last edit made it. Exam run all14-04f8 (2026-11-14): 4 of 14 runs ended out of time with edits mid-flight and left 5 kept checks broken that passed before the work. Wanted: at an abnormal end, when a keep check exists and it was green at the start or at some later point and is red now, the tree goes back to the newest state at which the keep check was green (the start tree when it never was green after an edit); the undone work is set aside as a patch under the run's journal dir with the existing set-aside helpers, and the final message says what was put back, where the patch is and how to apply it. A run whose keep check is still green at the end keeps its partial work as today. No keep check: unchanged. Reading 2 (ruled out): always restore the start tree on any abnormal end; partial work that keeps the checks green is worth keeping (exam points came from it). Reading 3 (ruled out): give the run more time; under load any bound is hit.
## Assumptions (confidence)
## Acceptance criteria
- [x] a Smith run that ends out of time (or on another run-ending error) with the keep check red puts the tree back at the newest state where the keep check was green and sets the undone work aside as a patch named in the final message, and a run ending with the keep check green, with no keep check, or with done is unchanged — verify with `python3 plugin/tests/run.py test_smith_time_restore`
## Non-goals
No extra keep-check run per edit; no change to a run that finishes with done; no tree copy (changed files only); PLAN_PROMPT and the other prompts are not lengthened; the exam packs are not touched or read.
## Approach (options → choice → why)
1) use what exists: smith.py's keep machinery (Run.keep_run, keep_own, keep_back, _keep_begin, _keep_end, keep_skip), _snapshot and _restore, _keep_aside, the journal dir, and the place the run's CodeError is caught and reported. Record a snapshot (the changed files' saved contents, not a tree copy) whenever the keep check runs green; at an abnormal end run the keep check once with its own short bound, and when red restore the newest green snapshot and set the difference aside. Measure: tests with a scripted model in plugin/tests/test_smith_time_restore.py: keep green at start then an edit breaks it and the run ends out of time gives the start tree back with a patch set aside and named; green after a first edit and broken by a second gives the tree after the first; keep still green at the end keeps the partial work; no keep check is unchanged; a normal done is unchanged. Likely outcome: out-of-time runs stop breaking kept checks; fails if: the keep check is too slow to run at the end (then restore the newest green snapshot when an edit was made after it, and say so). 2) run the keep check after every edit and refuse edits that break it. Likely outcome: never red; fails if: cost per edit, and multi-file changes pass through red states. 3) do less: only say in the final message that keeps may be broken. Likely outcome: visible; fails if: the tree is still broken. Choice 1 (85%).
## Risks and rollback
Risk: good partial work is thrown away; it is never deleted, only set aside as a patch whose path and apply command are printed, and only when the keep check is red at the end. Risk: the end-of-run check eats time after the deadline; it has its own short bound and on its timeout the rule falls back to the newest green snapshot. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read the keep machinery and where a run's CodeError ends it; failing tests a-e in plugin/tests/test_smith_time_restore.py with a scripted model; the green snapshots and the restore at an abnormal end; the final message; existing smith keep tests green; map note in a docs/map shard with room (not ops-3)
## Resume here
<!-- auto -->
- 2026-11-14T07:44:49Z step 1/1: read the keep machinery and where a run's CodeError ends it; failing tests a-e in plugin/tests/test_smith_time_restore.py with a scripted model; the green snapshots and the restore at an abnormal end; the final message; existing smith keep tests green; map note in a docs/map shard with room (not ops-3)
- git: worktree-agent-a7c81fe94b136cb3a; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_smith_time_restore.py
- touched since last checkpoint: plugin/tests/test_smith_time_restore.py, .fm-scratch/edits.json, .fm-scratch/edits2.json, plugin/lib/sampo/smith.py
## Docs impact
docs/map/ops-2.md (new T-4614 restore line), docs/map/ops-3.md (the T-4426 line no longer says nothing is restored after the steps)
## Verification evidence
- `python3 plugin/tests/run.py test_smith_time_restore` → ✗ exit 1 · Ran 13 tests in 89.4s (2 jobs, 8 at a time; slowest: Stopped 31s, OutOfTime 20s; cpu 10.5 s) / FAILED (2 classes: test_smith_time_restore.Stopped, test_smith_time_restore.OutOfTime) (start tree + this task's tests) [ran] [tree 6a34f5e5e099] [world c30dcdb9a4] (2026-11-14T07:39:03Z)
- `python3 plugin/tests/run.py test_smith_time_restore` → ✗ exit 1 · Ran 13 tests in 53.8s (13 jobs, 8 at a time; slowest: Stopped.test_a_check_that_cannot_finish_with_nothing_edited_since_the_last_green_restores_nothin … opped.test_a_check_that_cannot_finish_at_the_stop_puts_back_what_was_edited_after_the_last_green, test_smith_time_restore.Stopped.test_a_file_first_changed_after_the_last_green_goes_back_to_what_it_was_at_the_start, test_smith_time_restore.Stopped.test_a_stop_after_every_step_ended_is_restored_too_when_the_check_is_red, test_smith_time_restore.Stopped.test_green_after_a_first_edit_and_broken_by_a_second_gives_the_tree_after_the_first, +1 more) [ran] [tree 6a34f5e5e099] [world c30dcdb9a4] (2026-11-14T07:39:03Z)
- `python3 plugin/tests/run.py test_smith_time_restore` → ✗ exit 1 · Ran 13 tests in 48.2s (13 jobs, 8 at a time; slowest: Stopped.test_a_check_that_cannot_finish_with_nothing_edited_since_the_last_green_restores_nothin … en_after_a_first_edit_and_broken_by_a_second_gives_the_tree_after_the_first, test_smith_time_restore.Stopped.test_green_at_the_start_and_broken_by_the_work_puts_the_start_back_and_names_the_patch, test_smith_time_restore.Stopped.test_a_file_first_changed_after_the_last_green_goes_back_to_what_it_was_at_the_start, test_smith_time_restore.Stopped.test_a_check_that_cannot_finish_at_the_stop_puts_back_what_was_edited_after_the_last_green, +1 more) (start tree + this task's tests) [ran] [tree ba6af0c8e510] [world c30dcdb9a4] (2026-11-14T07:40:55Z)
- `python3 plugin/tests/run.py test_smith_time_restore` → exit 0 · Ran 13 tests in 11.1s (13 jobs, 8 at a time; slowest: OutOfTime.test_out_of_time_with_the_keep_check_red_puts_the_tree_back_and_names_the_patch 7s, OutOfTime.test_out_of_time_with_the_keep_check_green_keeps_the_partial_work 7s, OutOfTime.test_a_run_that_finishes_with_done_is_left_as_it_ends 2s; cpu 11.1 s) / OK [ran] [tree ba6af0c8e510] [world c30dcdb9a4] (2026-11-14T07:40:55Z)
- (step 1) `python3 plugin/tests/run.py test_smith_time_restore` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 14 more green in the cache / OK [ran] [tree 89e681b6bc1e] [world c30dcdb9a4] (2026-11-14T08:07:35Z)
- (audit intent) `read the report and the smith.py diff against the request after merging the trunk: a stop of an unfinished run with the keep check red (or unable to finish in its own bound with edits since the last pass) puts the changed files back to the newest keep-green state, else the start, and writes the dropped work as a patch named with its apply command; green keep, no keep check and a finished run are untouched; covers stops in the verify rounds` → held: 14 tests red on the start tree and green now, 542 related smith and code tests green; a finished guard stops the entry point's finally from restoring a completed run; limits: a resumed run restores to its own start, files changed by shell output are not held, the stop check can overshoot the deadline by up to 120 s, and only the project's keep check is restored on (an exam's hidden kept checks it does not cover stay unprotected) [tree 5836546f355f] (2026-11-14T08:08:19Z)
- (audit edge) `read the report and the smith.py diff against the request after merging the trunk: a stop of an unfinished run with the keep check red (or unable to finish in its own bound with edits since the last pass) puts the changed files back to the newest keep-green state, else the start, and writes the dropped work as a patch named with its apply command; green keep, no keep check and a finished run are untouched; covers stops in the verify rounds` → held: 14 tests red on the start tree and green now, 542 related smith and code tests green; a finished guard stops the entry point's finally from restoring a completed run; limits: a resumed run restores to its own start, files changed by shell output are not held, the stop check can overshoot the deadline by up to 120 s, and only the project's keep check is restored on (an exam's hidden kept checks it does not cover stay unprotected) [tree 5836546f355f] (2026-11-14T08:08:20Z)
- (audit adversary) `read the report and the smith.py diff against the request after merging the trunk: a stop of an unfinished run with the keep check red (or unable to finish in its own bound with edits since the last pass) puts the changed files back to the newest keep-green state, else the start, and writes the dropped work as a patch named with its apply command; green keep, no keep check and a finished run are untouched; covers stops in the verify rounds` → held: 14 tests red on the start tree and green now, 542 related smith and code tests green; a finished guard stops the entry point's finally from restoring a completed run; limits: a resumed run restores to its own start, files changed by shell output are not held, the stop check can overshoot the deadline by up to 120 s, and only the project's keep check is restored on (an exam's hidden kept checks it does not cover stay unprotected) [tree 5836546f355f] (2026-11-14T08:08:20Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_time_restore` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 14 more green in the cache / OK [ran] [tree f81ea7d2fb32] [world c30dcdb9a4] (2026-11-14T08:47:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 73364b9ba)` → as recorded before the merge, after lane tip 73364b9ba [tree f81ea7d2fb32] (2026-11-14T08:47:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 73364b9ba)` → as recorded before the merge, after lane tip 73364b9ba [tree f81ea7d2fb32] (2026-11-14T08:47:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 73364b9ba)` → as recorded before the merge, after lane tip 73364b9ba [tree f81ea7d2fb32] (2026-11-14T08:47:03Z)
## Log
- 2026-11-14T07:26:22Z created
- 2026-11-14T07:33:36Z planned: it has criteria and steps
- 2026-11-14T07:33:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4614.builder.md
- 2026-11-14T07:34:11Z focused
- 2026-11-14T07:34:11Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-14T08:07:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T08:45:30Z merged worktree-agent-a7c81fe94b136cb3a in merge train
- 2026-11-14T08:47:36Z done
- 2026-11-14T08:47:44Z committed e4dc04874 (1 file)
- 2026-11-14T08:47:48Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7c81fe94b136cb3a
- 2026-11-14T09:01:49Z verified: the full suite is green on 843f6b58c, which contains 843f6b58c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: A fm code run that stops unfinished (out of time, model error, block), in a step or in the verify rounds, with the keep check red now puts the files it changed back to the newest state the check passed on and sets the undone work aside as a patch that the message names (T-4614).
TITLE: Restore the tree to the newest keep-green state when a code run stops (T-4614)
LESSON: A new Run method name can silently shadow an existing one, so grep `def NAME` before adding a method to a large class. The "finally" of an entry point also runs on success, so any stop-time action needs an explicit "finished" guard.
NUMBERS: none: behaviour fix verified by tests; the exam's 4 of 14 out-of-time runs were not re-run here.
DOCS: docs/map/ops-2.md (new T-4614 restore line), docs/map/ops-3.md (the T-4426 line no longer says nothing is restored after the steps)
WHY-NOT-CAUGHT: none: T-4426/T-4445 tested the restore only for stops before the steps finished and for a "red" check, and no test had a deadline stop in the verify rounds or a keep-check timeout.
## Measurements
none: behaviour fix verified by tests; the exam's 4 of 14 out-of-time runs were not re-run here.
## Why not caught
none: T-4426/T-4445 tested the restore only for stops before the steps finished and for a "red" check, and no test had a deadline stop in the verify rounds or a keep-check timeout.
## Lessons
- A new Run method name can silently shadow an existing one, so grep `def NAME` before adding a method to a large class. The "finally" of an entry point also runs on success, so any stop-time action needs an explicit "finished" guard.
## Files touched
- plugin/tests/test_smith_time_restore.py
- .fm-scratch/edits.json
- plugin/lib/sampo/smith.py
- .fm-scratch/edits2.json
- docs/map/ops-2.md
- docs/map/ops-3.md
