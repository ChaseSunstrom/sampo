---
id: T-4590
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T19:25:22Z
updated: 2026-11-14T02:50:17Z
builder_model: haiku
base: 02b15b3ca6bbade709a064cb5529a51aaa1cb948
base_tree: f5ed396018ca2846182132b6fda911cf702671bb
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-11-13T19:49:04Z
plan0_scope: []
builder_returned: 2026-11-13T23:24:52Z
lane_stop: merged 2026-11-14T00:03:38Z
lane_verified: 583bea4459137b9c289a920e4f902a072b0ff4c7
verified: strong
unproven: [docs]
---
# FIX: a Smith fix run says done on tests that never failed for the defect (cascade12l…
## Raw request
> FIX: a Smith fix run says done on tests that never failed for the defect (cascade12l conc-work-queue: said done, 5 of 10 hidden checks; by hand, the run's four new regression tests run against the unfixed source with the tree on the path: only 1 of 4 fails, the counter-drift and shutdown-hang tests pass on the broken code). The plan check only sees the verify fail before work for want of the test class. Wanted: for each criterion whose verify runs proof the run itself writes, the harness runs that verify on the kept before-work copy of the source with only the proof files laid over it (the plan names each criterion's proof files; no path word list): a verify that passes there proves nothing, the criterion is not met, and the worker is told its test passes on the unfixed code and must reproduce the defect first; checked when the test step ends and again at the close, and the end reply never says done on such a criterion
## Interpretation
Reading 1 (chosen): a criterion proven by a test the run writes is only proof if that test fails on the code as it was. Smith keeps a before-work copy of the tree (the keep baseline). The plan gains, per criterion, the list of proof files its verify needs that the run will write (asked of the planner as a field; empty for a verify that is a direct command, which the existing 'already passes before any work' check covers). The harness then runs the verify on a scratch copy of the before-work tree with only those proof files laid over it from the working tree: exit 0 there means the proof passes on the unfixed code. Checked when the step that writes the proof ends (the worker is told: your test passes on the unfixed code, it does not reproduce the defect; make it fail for the defect first) and again at the close (the criterion counts as not proven and the reply does not say done on it). Reading 2 (ruled out): decide which changed files are tests by path or name patterns; that is a word list and wrong for many layouts. Reading 3 (ruled out): ask the model whether its test is red; it said so in the observed run and was wrong.
## Assumptions (confidence)
## Acceptance criteria
- [x] a criterion whose plan names proof files is run on the before-work copy with only those files laid over it: a pass there is told to the worker at the step's end and makes the criterion not proven at the close, with the reply saying so and not done; a proof that fails there passes the check; a criterion with no proof files is untouched — verify with `python3 plugin/tests/run.py test_proof_red_on_unfixed`
## Non-goals
No path or name patterns deciding what a test is; no change for criteria with no proof files; no exam pack text in tests; the overlay never touches the working tree.
## Approach (options → choice → why)
1) use what exists: the before-work copy the keep check and the stop-restore use, the plan's field parsing and fit_plan checks, the verify runner (with its stored script for multi-line verifies), and the fix-round feedback path; add the proof files field, the overlay run in a scratch directory, the step-end message and the close-time verdict. Likely outcome: a test that never failed is caught within the run while there is clock to fix it; fails if: a proof file imports a helper the run also wrote, so the overlay run errors rather than passes, which reads as red and is the safe side, and the note says the overlay run's own last line so a reader can tell. 2) run every changed file's revert one by one (mutation of the fix). Likely outcome: no field needed; fails if: cost grows with files and a revert of half a fix breaks imports. 3) do less: the close-time check only. Likely outcome: no false done; fails if: the run learns too late to repair the test. Choice 1 (80%): the copy and the runner exist and the planner already names its test files in steps.
## Risks and rollback
Risk: a FEATURE criterion whose proof needs the new code to import fails on the old tree by error, which is the expected red and passes the check. Risk: time, one extra verify run per proven criterion; it runs under the verify's own timeout. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read where the before-work copy is kept, how verifies run and how a failed criterion feeds a fix round; failing tests in plugin/tests/test_proof_red_on_unfixed.py with a scripted model (a test that passes on the unfixed code is caught at step end and at close; one that fails there is accepted; no proof files is untouched)
2. [x] the plan field, the overlay run, the step-end message and the close verdict; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T22:57:33Z steps 2/2 done
- git: worktree-agent-aa1c3554d79f5d4de; 0 uncommitted
- touched since last checkpoint: docs/map/ops-3.md, plugin/lib/sampo/smith.py, plugin/tests/test_proof_red_on_unfixed.py
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree fa8676cc313c] [world c30dcdb9a4] (2026-11-13T20:07:52Z)
- (step 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree fa8676cc313c] [world c30dcdb9a4] (2026-11-13T20:07:52Z)
- (ac 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · (no output) [ran] [tree 03fc4bb59507] [world c30dcdb9a4] (2026-11-13T20:08:55Z)
- (step 2) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · (no output) [ran] [tree 03fc4bb59507] [world c30dcdb9a4] (2026-11-13T20:08:55Z)
- (ac 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · Ran 11 tests in 11.3s (11 jobs, 8 at a time; slowest: Resume 5s, Run.test_one_proof_unproven_beside_a_proven_criterion_closes_and_says_not_proven 5s, Run.test_a_proof_that_fails_on_the_unfixed_code_passes_the_check 5s; cpu 29.2 s); 5 more green in the cache / OK [ran] [tree 76222b6cd947] [world c30dcdb9a4] (2026-11-13T20:09:31Z)
- (step 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 16 more green in the cache / OK [ran] [tree 76222b6cd947] [world c30dcdb9a4] (2026-11-13T20:09:35Z)
- (step 2) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · Ran 10 tests in 24.4s (10 jobs, 8 at a time; slowest: Run.test_the_working_tree_is_never_touched_and_the_scratch_copy_is_removed 5s, Run.test_one_proof_unproven_beside_a_proven_criterion_closes_and_says_not_proven 5s, Run.test_the_overlay_names_only_the_declared_files 5s; cpu 26.5 s; waited 48 s for a slot); 6 more green in the cache / OK [ran] [tree 76222b6cd947] [world c30dcdb9a4] (2026-11-13T20:22:27Z)
- (ac 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · (no output) [ran] [tree 4fd65c11a4bd] [world c30dcdb9a4] (2026-11-13T21:03:54Z)
- (step 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · Ran 6 tests in 22.7s (6 jobs, 8 at a time; slowest: Review.test_an_executable_proof_script_keeps_its_mode_on_the_before_copy 6s, Review.test_an_executable_file_restored_from_git_keeps_its_mode 5s, Review.test_a_verify_that_cannot_run_on_the_before_copy_is_skipped_with_a_note 5s; cpu 17.4 s; waited 25 s for a slot); 21 more green in the cache / OK [ran] [tree 7fdfbb996ffc] [world c30dcdb9a4] (2026-11-13T23:24:42Z)
- (audit intent) `one reviewer pass on the lane's diff, its must-fix (the proof base lost on resume) and three follow-ups sent back and built; read against the work-queue run whose new tests passed on unfixed code` → pass: a proof verify also runs on the before-work copy; a pass there closes the criterion not proven [tree f5ed396018ca] (2026-11-13T23:30:52Z)
- (audit edge) `walked: resume with the base journalled, base over 128 KB, proof file never written, exit 126/127 on the copy, a verify naming the tree's absolute path, a criterion with no proof files` → pass: each is skipped with a note or closes not proven; no-proof criteria untouched [tree f5ed396018ca] (2026-11-13T23:30:53Z)
- (audit adversary) `merged trunk 02b15b3ca, ran test_proof_red_on_unfixed test_plan_clock test_smith_tool_detour test_perf_measure_first test_smith_focus_refusal test_core.LazyPatterns` → pass: OK, exit 0 [tree f5ed396018ca] (2026-11-13T23:30:53Z)
- `python3 plugin/tests/run.py test_proof_red_on_unfixed` → ✗ exit 1 · Ran 27 tests in 44.9s (23 jobs, 8 at a time; slowest: Review.test_an_executable_proof_script_keeps_its_mode_on_the_before_copy 5s, Review.test_a_verif … t_that_changed_it, test_proof_red_on_unfixed.Review.test_an_executable_proof_script_keeps_its_mode_on_the_before_copy, test_proof_red_on_unfixed.Review.test_an_executable_file_restored_from_git_keeps_its_mode, test_proof_red_on_unfixed.Review.test_a_verify_that_cannot_run_on_the_before_copy_is_skipped_with_a_note, test_proof_red_on_unfixed.Review.test_one_of_two_named_proof_files_never_written_is_not_proven_beside_a_proven_criterion, +14 more) (start tree + this task's tests) [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:11:31Z)
- `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · Ran 12 tests in 10.9s (12 jobs, 8 at a time; slowest: Review.test_an_executable_proof_script_keeps_its_mode_on_the_before_copy 6s, Resume.test_a_unproven_criterion_is_replayed_from_the_journal 5s, Review.test_a_verify_that_cannot_run_on_the_before_copy_is_skipped_with_a_note 5s; cpu 30.2 s); 15 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:11:31Z)
- (ac 1) `python3 plugin/tests/run.py test_proof_red_on_unfixed` → exit 0 · Ran 11 tests in 25.7s (7 jobs, 8 at a time; slowest: Review.test_an_executable_proof_script_keeps_its_mode_on_the_before_copy 7s, Review.test_an_executable_file_restored_from_git_keeps_its_mode 6s, Review.test_a_verify_that_cannot_run_on_the_before_copy_is_skipped_with_a_note 6s; cpu 20.0 s; waited 44 s for a slot); 16 more green in the cache / OK [ran] [tree eb592abc2b13] [world c30dcdb9a4] (2026-11-14T02:49:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1a9900ac4)` → as recorded before the merge, after lane tip 1a9900ac4 [tree eb592abc2b13] (2026-11-14T02:49:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1a9900ac4)` → as recorded before the merge, after lane tip 1a9900ac4 [tree eb592abc2b13] (2026-11-14T02:49:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1a9900ac4)` → as recorded before the merge, after lane tip 1a9900ac4 [tree eb592abc2b13] (2026-11-14T02:49:36Z)
## Log
- 2026-11-13T19:25:22Z created
- 2026-11-13T19:26:05Z planned: it has criteria and steps
- 2026-11-13T19:48:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4590.builder.md
- 2026-11-13T19:49:04Z focused
- 2026-11-13T19:49:04Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-11-13T19:52:46Z focused
- 2026-11-13T20:22:39Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T00:03:38Z merged worktree-agent-aa1c3554d79f5d4de in merge train
- 2026-11-14T00:54:33Z verified: the full suite is green on 40e93210c, which contains 583bea445
- 2026-11-14T01:08:57Z land: close refused: T-4590 not finished, nothing ran:; no red→green proof: sampo task prove T-4590 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4590 --run "<test cmd>", both times), or say why there is none (sampo task set T-4590 --section "Regression test" --text "none: <why>"); its lane is kept @ 73a00ea7be52 1a9900ac4 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4590 not finished, nothing ran:; no red→green proof: sampo task prove T-4590 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4590 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T02:50:05Z done
- 2026-11-14T02:50:12Z committed a55c10b85 (1 file)
- 2026-11-14T02:50:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa1c3554d79f5d4de
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-10-16: Foreman Code (T-1207) is built as fm code: Foreman's own loop where the harness runs the stations and models fill small JSON slots, over one stdlib …
## Close fields
CHANGELOG: A plan criterion may name proof files, and its verify then also runs on a before-work copy of the tree with only those files laid over it: a pass there is told back and closes the criterion not proven, and the base survives a resume (T-4590).
TITLE: Proof files: a criterion that passes without the fix is not proven (T-4590)
LESSON: State kept only in memory is lost on a resume, so journal it or say the check is off. A new Run method also needs guarding where tests drive the loop with a stub run.
NUMBERS: none: a behaviour change, not a measured metric
DOCS: docs/map/ops-3.md
WHY-NOT-CAUGHT: none: the first version had no test that killed and resumed a run, and the trunk's stub-run tests only showed up after the merge.
## Measurements
none: a behaviour change, not a measured metric
## Why not caught
none: the first version had no test that killed and resumed a run, and the trunk's stub-run tests only showed up after the merge.
## Lessons
- State kept only in memory is lost on a resume, so journal it or say the check is off. A new Run method also needs guarding where tests drive the loop with a stub run.
## Files touched
- plugin/tests/test_proof_red_on_unfixed.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
