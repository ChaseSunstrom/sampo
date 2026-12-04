---
id: T-4648
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T13:20:01Z
updated: 2026-11-14T18:11:33Z
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-14T13:31:40Z
plan0_scope: []
doors: [1]
builder_returned: 2026-11-14T14:19:30Z
lane_stop: merged 2026-11-14T17:33:48Z
verified: strong
unproven: [docs]
lane_verified: 404edf18ffa9627ba4f2d7260008741daef98273
---
# A CLEAN task built in a lane always ends in a hand close: the builder hook refuses the…
## Raw request
> A CLEAN task built in a lane always ends in a hand close: the builder hook refuses the behaviour-lock run (sampo check --evidence ID --step 1) inside the lane (T-4514), and the close then refuses for 'no behaviour lock' (T-4627, T-4635, T-4636 on 2026-11-14). Let the lane brief or lane start record the lock itself (the task's linked tests run on the start tree before the builder's first edit), or let the red-to-green proof's start-tree run count as the lock
## Interpretation
Reading 1 (chosen): a CLEAN (or other behaviour-preserving) task's close asks for a behaviour lock: its tests run green BEFORE the first edit ('sampo check --evidence ID --step 1'). A builder in a lane is refused that run by the builder hook (T-4514: builders do not run the full check), so every CLEAN task built in a lane ends in a refused close and a hand-written 'Behaviour lock: none: …' (T-4627, T-4635, T-4636 on 2026-11-14). Wanted: the lock is recorded without the builder running the full check: when a lane is briefed or started for a task whose type needs a lock, Sampo itself records the lock from a bounded run of the task's linked tests (the modules the brief's scope and criteria name, the same selection the close's affected step uses) on the lane's start tree, as evidence on the task; and where that did not happen, the red-to-green proof's start-tree run of the neighbouring tests counts only if it actually ran green tests that cover the changed files. The close then passes for a lane-built CLEAN task with no hand-written section, and still refuses when no such run exists. Reading 2 (ruled out): let builders run the full check; T-4514 forbids it for load. Reading 3 (ruled out): drop the lock for lane-built tasks; the lock is what shows a clean-up changed no behaviour.
## Assumptions (confidence)
## Acceptance criteria
- [x] a builder in a lane can record a behaviour lock with a bounded run of the task's linked tests before its first edit, the full check is still refused with a message naming that form, a lane-built CLEAN task with the record closes without a hand-written section, and one without it is refused as today — verify with `python3 plugin/tests/run.py test_lane_behaviour_lock`
## Non-goals
The full check stays refused for builders; the lock is not dropped or weakened for tasks built in the main checkout; no rules text added (the rules file is at its cap; the brief carries the instruction).
## Approach (options → choice → why)
1) use what exists: the close's behaviour-lock gate in cli.py, the affected-test selection (smap, cli._own_view after T-4635), the builder hook's refusal (T-4514) and its message, sampo task evidence, lanes' start snapshot. A new bounded sub-form the builder hook allows: 'sampo check --evidence ID --step 1 --lock' runs only the linked test modules (capped in count and time, through the load-gated runner) and records them as the lock; the builder brief for a lock-needing type tells the builder to run it before its first edit; the refusal message of the full form names it. Measure: tests in plugin/tests/test_lane_behaviour_lock.py: in a lane the bounded form is allowed and records the lock; the full form is still refused and its message names the bounded one; a close of a CLEAN task with that record passes the gate; with none it refuses as today; an edit before the lock run makes the record not count. Likely outcome: no hand close for lane-built CLEAN tasks; fails if: the linked-test selection is empty for a task with no scope (then the gate says so and the brief asks for scope first). 2) record the lock automatically inside 'sampo lane brief'. Likely outcome: nothing for the builder to remember; fails if: the brief is made in the main checkout long before the lane exists and the run adds minutes to every brief under load. 3) do less: accept the proof's start-tree run as the lock whenever it ran. Likely outcome: fewer hand closes; fails if: the proof ran only the new failing test, which locks nothing. Choice 1 (80%).
## Risks and rollback
Risk: a lock made of too few tests passes a clean-up that changed behaviour elsewhere; the train's full gate still runs before landing. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, MASTER.md, plugin/lib/sampo/lanes.py.
## Execution prompt
## Steps
1. [x] reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_behaviour_lock.py; the bounded lock form, the hook's allowance and message, the brief line; the close-gate and builder-hook tests green; map note in docs/map/files-lib-4.md. Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-4648-step1/. ~/.claude/foreman/.claude/worktrees/agent-a14d477aa5a52c21c/
## Resume here
<!-- auto -->
- 2026-11-14T13:34:34Z step 1/1: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_behaviour_lock.py; the bounded lock form, the hook's allowance and message, the brief line; the close-gate and builder-hook tests green; map note in docs/map/files-lib-4.md
- git: worktree-agent-a14d477aa5a52c21c; 2 uncommitted: plugin/lib/sampo/core.py, plugin/tests/test_lane_behaviour_lock.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/test_lane_behaviour_lock.py
## Docs impact
docs/map/ops-1.md (a bullet on the bounded lock).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_behaviour_lock -k bounded_form_runs` → ✗ exit 1 · Ran 1 tests in 6.5s (1 jobs, 8 at a time; slowest: LaneLock 1s; cpu 3.3 s) / FAILED (1 classes: test_lane_behaviour_lock.LaneLock) [ran] [tree 9207d5f718c5] [world c30dcdb9a4] (2026-11-14T13:35:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_behaviour_lock 2>&1 | tail -60` → ✗ exit 1 · Ran 13 tests in 22.4s (1 jobs, 8 at a time; slowest: LaneLock 10s; cpu 7.6 s) / FAILED (1 classes: test_lane_behaviour_lock.LaneLock) [ran] [tree 9dc5cdf2f41c] [world c30dcdb9a4] (2026-11-14T13:37:27Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_behaviour_lock 2>&1 | tail -40` → ✗ exit 1 · Ran 12 tests in 15.2s (12 jobs, 8 at a time; slowest: LaneLock.test_a_lock_run_after_the_first_edit_does_not_count 2s, LaneLock.test_a_failing_lock_run_is_no_lock 1s, LaneLock.test_the_run_is_capped_in_modules_and_says_how_many_were_left_out 1s; cpu 8.1 s; waited 10 s of 15 s wall for a slot (66%), 43 s summed over jobs) / FAILED (1 classes: test_lane_behaviour_lock.LaneLock.test_the_run_is_capped_in_modules_and_says_how_many_were_left_out) [ran] [tree 0871d60826c4] [world c30dcdb9a4] (2026-11-14T13:38:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_behaviour_lock 2>&1 | tail -30` → exit 0 · Ran 12 tests in 22.6s (12 jobs, 8 at a time; slowest: LaneLock.test_the_run_is_capped_in_modules_and_says_how_many_were_left_out 2s, LaneLock.test_a_lock_run_after_the_first_edit_does_not_count 2s, LaneLock.test_the_bounded_form_runs_the_linked_tests_once_and_records_them_as_the_lock 1s; cpu 12.3 s; waited 13 s of 23 s wall for a slot (57%), 62 s summed over jobs) / OK [ran] [tree 60ba3b99f9dd] [world c30dcdb9a4] (2026-11-14T13:38:47Z)
- `python3 plugin/tests/run.py test_lane_behaviour_lock` → ✗ exit 1 · Ran 12 tests in 27.1s (12 jobs, 8 at a time; slowest: LaneLock.test_a_lock_run_after_the_first_edit_does_not_count 1s, LaneLock.test_a_failing_lock_ru … modules_and_says_how_many_were_left_out, test_lane_behaviour_lock.LaneLock.test_a_lock_run_after_the_first_edit_does_not_count, test_lane_behaviour_lock.LaneLock.test_the_bounded_form_runs_the_linked_tests_once_and_records_them_as_the_lock, test_lane_behaviour_lock.LaneLock.test_a_lane_built_clean_close_with_the_record_passes_the_lock_gate_without_a_written_section, test_lane_behaviour_lock.LaneLock.test_a_failing_lock_run_is_no_lock, +6 more) (start tree + this task's tests) [ran] [tree 5c9bf3d0c5d7] [world c30dcdb9a4] (2026-11-14T13:43:26Z)
- `python3 plugin/tests/run.py test_lane_behaviour_lock` → exit 0 · Ran 12 tests in 14.4s (12 jobs, 8 at a time; slowest: LaneLock.test_the_bounded_form_runs_the_linked_tests_once_and_records_them_as_the_lock 2s, LaneLock.test_the_run_is_capped_in_modules_and_says_how_many_were_left_out 2s, LaneLock.test_a_lane_built_clean_close_with_the_record_passes_the_lock_gate_without_a_written_section 2s; cpu 12.9 s) / OK [ran] [tree 5c9bf3d0c5d7] [world c30dcdb9a4] (2026-11-14T13:43:26Z)
- (step 1) `python3 plugin/tests/run.py test_lane_behaviour_lock` → exit 0 · Ran 12 tests in 11.0s (12 jobs, 8 at a time; slowest: LaneLock.test_the_run_is_capped_in_modules_and_says_how_many_were_left_out 2s, LaneLock.test_a_lane_built_clean_close_with_the_record_passes_the_lock_gate_without_a_written_section 1s, LaneLock.test_the_bounded_form_runs_the_linked_tests_once_and_records_them_as_the_lock 1s; cpu 11.5 s) / OK [ran] [tree d30856ad4de4] [world c30dcdb9a4] (2026-11-14T13:43:53Z)
- `python3 plugin/tests/run.py test_lane_behaviour_lock` → ✗ exit 1 · Ran 12 tests in 28.2s (12 jobs, 8 at a time; slowest: LaneLock.test_a_lane_built_clean_close_with_the_record_passes_the_lock_gate_without_a_written_se … modules_and_says_how_many_were_left_out, test_lane_behaviour_lock.LaneLock.test_a_lane_built_clean_close_with_the_record_passes_the_lock_gate_without_a_written_section, test_lane_behaviour_lock.LaneLock.test_the_bounded_form_runs_the_linked_tests_once_and_records_them_as_the_lock, test_lane_behaviour_lock.LaneLock.test_a_failing_lock_run_is_no_lock, test_lane_behaviour_lock.LaneLock.test_a_lock_run_after_the_first_edit_does_not_count, +6 more) (start tree + this task's tests) [ran] [tree d30856ad4de4] [world c30dcdb9a4] (2026-11-14T14:53:23Z)
- `python3 plugin/tests/run.py test_lane_behaviour_lock` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 8 at a time; slowest: ; cpu 2.7 s); 12 more green in the cache / OK [ran] [tree d30856ad4de4] [world c30dcdb9a4] (2026-11-14T14:53:23Z)
- (audit self) `lane diff read from the main checkout: sampo check --evidence ID --step 1 --lock runs at most 12 linked modules for at most 600 s through the load-gated runner and records the lock; Brief.lock_at_start says whether it came before the first edit; the full check stays refused in a lane and its message names the bounded form` → pass: proved red to green; six shape modules rerun from main exit 0 [tree 6e84c416fbd3] (2026-11-14T15:10:11Z)
- (audit intent) `asked: a lane-built CLEAN task closes with a recorded lock and no hand-written section, the full check is still refused for builders, and a task with no lock is refused as today; all three have tests in test_lane_behaviour_lock` → pass [tree 6e84c416fbd3] (2026-11-14T15:10:11Z)
- (audit adversary) `the builder hook change read line by line: only the exact --lock form with --evidence and --step returns early, into the bounded path; --lock cannot widen to the full suite (module cap and deadline are constants in cli._check_lock), a lock recorded after an edit is labelled late and does not count, and no other check form is newly allowed` → pass: the allowance cannot be used to run the full check or to forge a lock after editing [tree 6e84c416fbd3] (2026-11-14T15:10:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_behaviour_lock` → exit 0 · Ran 12 tests in 13.1s (12 jobs, 8 at a time; slowest: LaneLock.test_the_run_is_capped_in_modules_and_says_how_many_were_left_out 2s, LaneLock.test_a_lane_built_clean_close_with_the_record_passes_the_lock_gate_without_a_written_section 1s, LaneLock.test_a_failing_lock_run_is_no_lock 1s; cpu 12.8 s) / OK [ran] [tree 1c97f0d41bfd] [world c30dcdb9a4] (2026-11-14T17:38:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7774962f6)` → as recorded before the merge, after lane tip 7774962f6 [tree 1c97f0d41bfd] (2026-11-14T17:38:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7774962f6)` → as recorded before the merge, after lane tip 7774962f6 [tree 1c97f0d41bfd] (2026-11-14T17:38:06Z)
## Log
- 2026-11-14T13:20:01Z created
- 2026-11-14T13:30:59Z planned: it has criteria and steps
- 2026-11-14T13:31:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4648.builder.md
- 2026-11-14T13:31:40Z focused
- 2026-11-14T13:31:40Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-14T13:35:11Z step 1 text: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_behaviour_lock.py; the bounded lock form, the hook's allowance and message, the brief line; the close-gate and builder-hook tests green; map note in docs/map/files-lib-4.md → reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_behaviour_lock.py; the bounded lock form, the hook's allowance and message, the brief line; the close-gate and builder-hook tests green; map note in docs/map/files-lib-4.md. Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-4648-step1/. ~/.claude/foreman/.claude/worktrees/agent-a14d477aa5a52c21c/
- 2026-11-14T13:35:13Z focused
- 2026-11-14T13:49:12Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T17:33:48Z merged worktree-agent-a14d477aa5a52c21c in merge train
- 2026-11-14T17:38:58Z done
- 2026-11-14T17:39:07Z committed 874cf785d (1 file)
- 2026-11-14T17:39:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a14d477aa5a52c21c
- 2026-11-14T18:11:33Z verified: the full suite is green on 35dda7d2e, which contains 404edf18f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-13: T-4547: the 30-runs-without-a-prompt clause of its criterion is dropped; the fallback with a seen stamp now compares whole seconds and counts the se…
## Close fields
CHANGELOG: A lane-built CLEAN task records its behaviour lock with `sampo check --evidence T-… --step 1 --lock`, a bounded run of the scope's linked tests that the builder hook allows and the close counts, so it no longer ends in a hand-written "none: …" section (T-4648).
TITLE: Bounded behaviour lock for lane-built CLEAN tasks (T-4648)
LESSON: When a guard refuses a role the one command a gate needs, give the gate a bounded form of that command rather than a written excuse, and have the run record the fact (start tree or not) itself, because a later comparison is overwritten at merge.
NUMBERS: none: a gate and refusal fix; no measured metric.
DOCS: docs/map/ops-1.md (a bullet on the bounded lock).
WHY-NOT-CAUGHT: none: the builder hook (T-4514) and the CLEAN close gate (T-1160) were each tested alone; no test ran a lane builder's CLEAN task through both, which test_lane_behaviour_lock now does.
## Measurements
none: a gate and refusal fix; no measured metric.
## Why not caught
none: the builder hook (T-4514) and the CLEAN close gate (T-1160) were each tested alone; no test ran a lane builder's CLEAN task through both, which test_lane_behaviour_lock now does.
## Lessons
- When a guard refuses a role the one command a gate needs, give the gate a bounded form of that command rather than a written excuse, and have the run record the fact (start tree or not) itself, because a later comparison is overwritten at merge.
## Plan gaps
- failed first: step 1 reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_be…
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_lane_behaviour_lock.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- docs/map/ops-1.md
