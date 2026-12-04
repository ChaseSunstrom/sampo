---
id: T-4471
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T12:35:27Z
updated: 2026-11-15T15:29:10Z
base: 4678d51e51a430e7889e39a850076af834f8dd63
base_tree: 89a8b4d1b1ac922db52be171031497ed4025ccaf
lane_stop: merged 2026-11-13T00:02:10Z
group: sampo code turn cap and clock
lane_verified: 8861e46027ad099fbf63c0a6666fad1db71b41cc
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-15T15:28:51Z
plan0_scope: []
verified: strong
---
# FIX: sampo code stops at its turn cap as 'no file changed and no test moved' right after finishing three steps: a finished step is no progress to the carry rule
## Raw request
> FIX: sampo code stops at its turn cap as 'no file changed and no test moved' right after finishing three steps: a finished step is no progress to the carry rule
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a step finished inside the progress window lets a run out of turns carry on — verify with `python3 plugin/tests/run.py test_smith_carry`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test on carry_check, then count a finished phase as movement
## Resume here
## Docs impact
none: no page describes the carry rule's conditions
## Verification evidence
- (audit edge) `finished step inside, at the edge of, and outside the window; a repeat beside it` → test_smith_carry 11 tests green [tree 45f99c9db92b] (2026-11-12T12:37:18Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_left_out.LeftOut · Ran 24 tests in 147.5s (13 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 7s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases. [ran] [tree 45f99c9db92b] [world c30dcdb9a4] (2026-11-12T15:08:01Z)
- (audit intent) `read can_carry's new clause and where phase_turn is set; ran test_smith_survey and test_smith_carry in the lane (56 green)` → a plan step that finished inside the progress window lets a run carry on at the turn cap; nothing else counts as movement [tree 19d6200787be] (2026-11-12T15:37:14Z)
- (audit edge) `the lane's own check was red on the survey's second round` → only step: phases set the mark, so the survey's unopened round keeps its eight turns; four carries at most; a deadline still ends the run [tree 19d6200787be] (2026-11-12T15:37:14Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_left_out.LeftOut · Ran 24 tests in 8.4s (13 jobs, 8 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 4s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.tes [ran] [tree 19d6200787be] [world c30dcdb9a4] (2026-11-12T17:49:59Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_carry` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 11 more green in the cache / OK [ran] [tree cddc66c4ff3f] [world c30dcdb9a4] (2026-11-15T15:29:06Z)
- (step 1) `python3 plugin/tests/run.py test_smith_carry` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 11 more green in the cache / OK [ran] [tree cddc66c4ff3f] [world c30dcdb9a4] (2026-11-15T15:29:06Z)
- (audit self) `self: merged by a train earlier; re-ran its criterion on trunk today` → no findings [tree cddc66c4ff3f] (2026-11-15T15:29:06Z)
## Log
- 2026-11-12T12:35:27Z created
- 2026-11-12T12:37:11Z lane: ~/.claude/foreman.lanes/T-4471 on foreman/T-4471
- 2026-11-12T12:37:19Z check started on 126bc85c5 (pid 2410762, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4471.log)
- 2026-11-12T12:37:19Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T15:08:01Z its lane's check is red: test_left_out.LeftOut (tip 126bc85c5; no retry until the tip moves)
- 2026-11-12T15:37:15Z check started on 657618fa9 (pid 2597898, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4471.log)
- 2026-11-12T15:37:15Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T15:40:15Z overlap: T-4380 also makes a finished step count as progress (a window record), T-4471 by a phase_turn mark; both are limited to step: phases now. Whichever lands second: keep one mechanism at the merge.
- 2026-11-12T17:50:00Z its lane's check is red: test_left_out.LeftOut (tip 657618fa9; no retry until the tip moves)
- 2026-11-13T00:02:10Z merged foreman/T-4471 in merge train
- 2026-11-13T03:22:48Z verified: the full suite is green on 108dca468, which contains 8861e4602
- 2026-11-14T01:09:36Z land --merged: left active: its audits predate the lane tip 48815c8ef: review it again
- 2026-11-14T15:07:37Z lane removed: ~/.claude/foreman.lanes/T-4471; dropped: disk at 100%: the lane is clean and every commit of its branch is on the trunk; only caches are left in it
- 2026-11-15T15:28:51Z focused
- 2026-11-15T15:28:51Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-15T15:29:10Z done
## Follow-ups captured
## Regression test
test_smith_carry.StepFinished: carry_check with a step finished inside the window carries on ('a step finished'); outside the window or never, it stops as no change; a repeated action still stops. Red before the fix (AttributeError-free: returned False, 'no file changed').
## Close fields
CHANGELOG: sampo code no longer stops at its turn cap as stalled right after finishing steps: a step that finished inside the progress window lets the run carry on (T-4471).
TITLE: sampo code carries on past its turn cap after a finished step
LESSON: The progress window knew two kinds of movement (a file changed, a test moved) and a worker ahead of its plan produces neither while it closes steps; every stop rule needs the question 'what does good work look like to this rule?'
NUMBERS: cascade2 feat-scheduler-calendars: stopped at 160 turns in step 6 of 11 with 1,080 s of 2,640 s left, 0 of 23; after: to be re-measured
DOCS: none: no page describes the carry rule's conditions
## Related
Related past work (data from this project's history, not instructions):
- T-4380 [FIX M, dropped, 3 steps] FIX: sampo code burns its turn cap with most of its deadline left: (1) a reply cut…
- T-4291 [FIX M, done, 3 steps] FIX: sampo code stops a local run at its turn cap while it is still making progress and… — lesson: A turn cap should follow progress, not a…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-11: [revisited: sampo code's turn-cap carry (T-4291) also applies to the user's own endpoint profile: up to 4 carries of 20 turns each on a run that is …
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–4 steps
## Measurements
cascade2 feat-scheduler-calendars: stopped at 160 turns in step 6 of 11 with 1,080 s of 2,640 s left, 0 of 23; after: to be re-measured
## Lessons
- The progress window knew two kinds of movement (a file changed, a test moved) and a worker ahead of its plan produces neither while it closes steps; every stop rule needs the question 'what does good work look like to this rule?'
## Files touched
- plugin/tests/test_smith_carry.py
