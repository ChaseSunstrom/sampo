---
id: T-4571
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T16:23:24Z
updated: 2026-11-14T02:46:30Z
builder_model: haiku
base: 1b1a103a69b4c9f9cd601c185c9b71a97108e2df
base_tree: 808beabd0d87142d2368867426c323f11eb808f2
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-13T16:30:01Z
plan0_scope: []
builder_returned: 2026-11-13T16:57:17Z
lane_stop: merged 2026-11-13T18:14:23Z
lane_verified: 4005c03c00bb7abb383d417a192be9aea27b0fbf
group: Smith plan parsing refusals
verified: strong
unproven: [docs, meaning]
---
# FIX: a whole Smith run ends with 'no valid plan' when one criterion's verify is a…
## Raw request
> FIX: a whole Smith run ends with 'no valid plan' when one criterion's verify is a multi-line command. Measured 2026-11-13 (exam cascade11l, conc-work-queue, 27B planning): the model wrote a full, sensible M plan three times (readings, options, steps, three criteria), each refused only by 'criterion 1: text and verify are one line each' because the verify was a python3 -c with line breaks inside the quotes; the field-by-field path asked again, got the same shape, and the run ended at 12.7 minutes with no edit, 0 of 10. A multi-line verify is a formatting matter Sampo can settle itself, and one unusable criterion must not discard the plan
## Interpretation
Reading 1 (chosen): a plan whose only flaw is a verify command with line breaks is kept: Sampo writes the multi-line command to a check script the run owns (outside the files the keep check and the diff count as the model's work) and the criterion's verify becomes one line that runs that script, so the check runs exactly as the model wrote it; and when a criterion still cannot be made valid after the repairs, that criterion alone is set aside with the existing set-aside note (as an unrunnable verify already is) while the rest of the plan starts, unless no criterion is left. Reading 2 (ruled out): join the lines with spaces or semicolons; a python3 -c body with indentation changes meaning when joined. Reading 3 (ruled out): only reword the refusal; the model wrote the same shape three times.
## Assumptions (confidence)
## Acceptance criteria
- [x] a plan whose criterion verify has line breaks is accepted with the verify stored as a run-owned script and called in one line, runs red before and green after as written, leaves the worked tree's diff clean, and is still refused when its text is a guarded or can't-fail command; a criterion still flawed after the repairs is set aside alone with a note while the plan starts; the 2026-11-13 plan shape passes — verify with `python3 plugin/tests/run.py test_plan_multiline_verify`
## Non-goals
The '::' rule for the text stays; the can't-fail and unrunnable checks apply to the stored script's content as before; no change to how Claude-written briefs are checked; no joining of lines.
## Approach (options → choice → why)
1) use what exists: smith's plan check (the criterion loop near 'text and verify are one line each'), the set-aside path ('set aside, to start without it', used for a verify that cannot run here) and the run's own folder for files it owns; before the check, a verify holding a newline is written to a script under the run's own folder and replaced by a one-line bash call of it; a criterion that is still flawed after the repairs goes to the set-aside list. Likely outcome: the three plans of 2026-11-13 are accepted as written and the check runs unchanged; fails if: the script path is inside the worked tree and shows up as the model's change or is wiped by a restore, so it lives where the run keeps its own files and a test checks the diff stays clean. 2) ask the model once more with the exact one-line form of its own command. Likely outcome: sometimes works; fails if: it did not, three times, measured. 3) do less: only set the flawed criterion aside. Likely outcome: the run starts; fails if: the criterion set aside was the main proof, so the run closes unproven work, which is why the script comes first. Choice 1 (85%): it keeps the model's check and its plan, and uses the set-aside that exists.
## Risks and rollback
Risk: a multi-line verify hides a can't-fail ending; the existing can't-fail check reads the script's text. Risk: the guard reads the one-line call and no longer sees a dangerous command inside the script; the guard check runs on the original text before it is stored, and a test pins that a refused command stays refused. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_plan_multiline_verify.py (the real plan shape with a multi-line python3 -c verify; guard and can't-fail still apply; diff clean; one bad criterion set aside, none left still refuses)
2. [x] the script store and the set-aside in smith's plan check; map note in a docs/map shard; run test_code_planner and the modules that cover the plan check
## Resume here
<!-- auto -->
- 2026-11-13T16:33:22Z step 1/2: failing tests in plugin/tests/test_plan_multiline_verify.py (the real plan shape with a multi-line python3 -c verify; guard and can't-fail still apply; diff clean; one bad criterion set aside, none left still refuses)
- git: worktree-agent-ab5efa9ce0b0b4e9e; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_plan_multiline_verify.py
- touched since last checkpoint: plugin/tests/test_plan_multiline_verify.py, plugin/lib/sampo/smith.py
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_multiline_verify` → ✗ exit 1 · Ran 16 tests in 16.2s (2 jobs, 8 at a time; slowest: Runs 4s, Plans 1s; cpu 3.8 s) / FAILED (2 classes: test_plan_multiline_verify.Plans, test_plan_multiline_verify.Runs) [ran] [tree 0f65acd2bc6d] [world c30dcdb9a4] (2026-11-13T16:34:59Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_multiline_verify` → ✗ exit 1 · Ran 16 tests in 21.9s (4 jobs, 8 at a time; slowest: Runs.test_the_2026_11_13_plan_shape_runs_to_a_closed_task_with_a_clean_tree 9s, Runs.test_one_criterion_with_a_flaw_no_script_mends_is_set_aside_while_the_plan_starts 6s, Runs.test_the_field_by_field_path_keeps_a_multi_line_verify_too 4s; cpu 12.3 s; waited 9 s for a slot) / FAILED (1 classes: test_plan_multiline_verify.Runs.test_the_field_by_field_path_keeps_a_multi_line_verify_too) [ran] [tree 8b4ee84451d5] [world c30dcdb9a4] (2026-11-13T16:36:48Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_multiline_verify` → exit 0 · Ran 16 tests in 19.1s (4 jobs, 8 at a time; slowest: Runs.test_the_2026_11_13_plan_shape_runs_to_a_closed_task_with_a_clean_tree 8s, Runs.test_the_field_by_field_path_keeps_a_multi_line_verify_too 6s, Runs.test_one_criterion_with_a_flaw_no_script_mends_is_set_aside_while_the_plan_starts 5s; cpu 12.6 s; waited 13 s for a slot) / OK [ran] [tree 0096b9aa447f] [world c30dcdb9a4] (2026-11-13T16:37:17Z)
- (step 1) `python3 plugin/tests/run.py test_plan_multiline_verify` → exit 0 · Ran 16 tests in 19.1s (4 jobs, 8 at a time; slowest: Runs.test_the_2026_11_13_plan_shape_runs_to_a_closed_task_with_a_clean_tree 8s, Runs.test_the_field_by_field_path_keeps_a_multi_line_verify_too 6s, Runs.test_one_criterion_with_a_flaw_no_script_mends_is_set_aside_while_the_plan_starts 5s; cpu 12.6 s; waited 13 s for a slot) / OK [ran] [tree 0096b9aa447f] [world c30dcdb9a4] (2026-11-13T16:37:17Z)
- (step 1) `python3 plugin/tests/run.py test_plan_multiline_verify` → exit 0 · Ran 3 tests in 23.3s (3 jobs, 8 at a time; slowest: Runs.test_the_2026_11_13_plan_shape_runs_to_a_closed_task_with_a_clean_tree 10s, Runs.test_the_field_by_field_path_keeps_a_multi_line_verify_too 7s, Runs.test_one_criterion_with_a_flaw_no_script_mends_is_set_aside_while_the_plan_starts 6s; cpu 12.6 s; waited 7 s for a slot); 13 more green in the cache / OK [ran] [tree 0096b9aa447f] [world c30dcdb9a4] (2026-11-13T16:37:44Z)
- (step 2) `python3 plugin/tests/run.py test_plan_multiline_verify` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 16 more green in the cache / OK [ran] [tree f51ece4ffee5] [world c30dcdb9a4] (2026-11-13T16:57:04Z)
- (audit intent) `read the builder's report for commit 446db327d against the run I read by hand (cascade11l conc-work-queue: three complete plans refused for one multi-line verify)` → a multi-line verify is written as written to a check script in the run's own folder and called in one line, on the whole-plan path and the field-by-field path; a criterion that still cannot be made valid is set aside alone and the plan starts; a run ends only when no criterion is left [tree 47a547e418b3] (2026-11-13T16:57:31Z)
- (audit edge) `asked about a planted or edited script, a user's own plan, an oversized script and resume` → the script is named by its text's hash and read back only if the content matches and it is a plain file; a user's plan is never rewritten; over 6000 characters or an unwritable folder leaves the old refusal; a resume with the folder wiped fails the verify [tree 47a547e418b3] (2026-11-13T16:57:31Z)
- (audit adversary) `asked whether the guard and can't-fail rules still see the command, and what was not proven` → both read the script's text (unit tests); the can't-fail rule on a script has no end-to-end run, and the red-first state was only seen through a pipe, which the builder says. The builder ran test_plan_multiline_verify, test_code, test_code_planner, five smith modules, test_core.LazyPatterns and the shape modules at the commit: 950 tests run, 379 more green in the cache, OK [tree 47a547e418b3] (2026-11-13T16:57:32Z)
- (audit intent) `the train left the lane out on a red in its own test; I merged trunk 1b1a103a6, found the cause and fixed the test at 2734a2caf` → the code is unchanged: a multi-line verify is stored as a run-owned script and called in one line, a criterion that cannot be made valid is set aside alone. The red was the test's fixture: a same-size rewrite of calc.py in the same second as the plan check's own run was served from a stale .pyc [tree 808beabd0d87] (2026-11-13T17:45:05Z)
- (audit edge) `asked whether the stale .pyc can happen in a real run` → only when a source file is rewritten with the same size within the same second as a check that imported it; a worker's edit comes seconds after a check, so not in practice; captured to make Smith's check runs write no bytecode [tree 808beabd0d87] (2026-11-13T17:45:06Z)
- (audit adversary) `asked how sure the flake is gone` → before the fix the module was red in 3 of 8 runs and 1 of 6; after it, 10 of 10 green uncached, run by me at the merged tree. The builder's wider run (950 tests, OK) was before the trunk merge [tree 808beabd0d87] (2026-11-13T17:45:06Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_multiline_verify` → exit 0 · Ran 13 tests in 10.7s (1 jobs, 8 at a time; slowest: Plans 1s; cpu 5.0 s); 3 more green in the cache / OK [ran] [tree aa769c904be9] [world c30dcdb9a4] (2026-11-14T02:45:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2734a2caf)` → as recorded before the merge, after lane tip 2734a2caf [tree aa769c904be9] (2026-11-14T02:45:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2734a2caf)` → as recorded before the merge, after lane tip 2734a2caf [tree aa769c904be9] (2026-11-14T02:45:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2734a2caf)` → as recorded before the merge, after lane tip 2734a2caf [tree aa769c904be9] (2026-11-14T02:45:35Z)
## Log
- 2026-11-13T16:23:24Z created
- 2026-11-13T16:23:48Z planned: it has criteria and steps
- 2026-11-13T16:29:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4571.builder.md
- 2026-11-13T16:30:01Z focused
- 2026-11-13T16:30:01Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-13T17:22:00Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 346 affected test module(s), failing test_plan_multiline_verify.Plans; blamed: the failure output names plugin/lib/sampo/smith.py
        assert calc.add(2, 3) == 5, calc.add(2, 3)
               ^^^^^^^^^^^^^^^^^^^
    AssertionError: -1
    
    
    ----------------------------------------------------------------------
    Ran 13 tests in 1.250s
    
    FAILED (failures=1)
    
      failed class: test_plan_multiline_verify.Plans
    
    Ran 5837 tests in 993.6s (3187 jobs, 8 at a time; slowest: Rendered 102s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 92s, ExamGen 67s; cpu 4376.2 s; waited 254 s for a slot); 2553 more green in the cache
    
    FAILED (1 classes: test_plan_multiline_verify.Plans)
- 2026-11-13T18:14:23Z merged worktree-agent-ab5efa9ce0b0b4e9e in merge train
- 2026-11-13T19:02:57Z verified: the full suite is green on 4b1d8d0e3, which contains 4005c03c0
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:46:17Z done
- 2026-11-14T02:46:25Z committed 46346d1eb (1 file)
- 2026-11-14T02:46:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab5efa9ce0b0b4e9e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- decision 2026-11-11: [costly] The hard exam's packs are written by Opus sessions (three at a time) and measured on Fable alone and with Sampo: a problem that is hard for…
## Close fields
CHANGELOG: A Smith plan whose only flaw is a multi-line verify is kept: the command is written as written to a check script in the run's own folder and called in one line, so a whole M plan no longer ends with no valid plan (T-4571).
TITLE: A multi-line verify is kept as a check script, not refused (T-4571)
LESSON: A refusal that discards a whole model answer for one repairable field costs more than repairing it; repair what can be mended without changing meaning, set aside only the criterion that cannot be, and end the run only when nothing is left.
NUMBERS: none: no metric measured; the exam cascade11l conc-work-queue case was not re-run here.
DOCS: docs/map/ops-3.md
WHY-NOT-CAUGHT: None of the plan-check tests used a verify with real line breaks; they all used one-line verifies, so the "one line each" refusal had no case that showed it ending a whole run.
## Measurements
none: no metric measured; the exam cascade11l conc-work-queue case was not re-run here.
## Why not caught
None of the plan-check tests used a verify with real line breaks; they all used one-line verifies, so the "one line each" refusal had no case that showed it ending a whole run.
## Lessons
- A refusal that discards a whole model answer for one repairable field costs more than repairing it; repair what can be mended without changing meaning, set aside only the criterion that cannot be, and end the run only when nothing is left.
## Files touched
- plugin/tests/test_plan_multiline_verify.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
