---
id: T-5587
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:05:05Z
updated: 2026-11-22T11:46:57Z
base_note: Calibration: this plan states Choice 70% where PERFORMANCE S closes (73) held on the first finish 100% of the time: 30 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: sonnet
base: 0295907bb66c7d122b93233823353882cdd87bcc
base_tree: ea84ef66ae8d91fb81c7790271008dc907d87fe3
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T06:08:36Z
plan0_scope: []
builder_returned: 2026-11-22T06:14:21Z
accepted_at: 1795328075.3
lane_stop: merged 2026-11-22T06:22:00Z
review_tree: 3d007651ece9
verified: strong
unproven: [meaning, perf-typed]
---
# CHANGELOG.md is a whole-file dependency of 87 test classes, so every lane's one-line CHANGELOG entry reruns them all (T-5570 lever B)
## Raw request
> the user 2026-11-22: tests in seconds. Measured in T-5017's lane: sampo check --affected --why lists 87 classes for CHANGELOG.md (the whole file); every lane adds a CHANGELOG line.
## Interpretation
Reading 1 (chosen): 87 classes record CHANGELOG.md because some shared path reads or copies it, not because they check it. Reading 2 (ruled out for most): 87 classes check changelog content - only a few docs tests should.
## Assumptions (confidence)
## Acceptance criteria
- [x] an appended CHANGELOG entry selects at most the classes that check CHANGELOG content (named in the test) — verify with `python3 plugin/tests/run.py test_affected_rules test_run`
## Non-goals
The whole 'tests in seconds' target is the epic T-5570's; this task is one measured cut of it, its number recorded in the evidence.
## Approach (options → choice → why)
1) find the read path and narrow the record to the content-checking tests - fails if: the read is in shared setup. 2) use what exists: the run cache's per-path digest; key CHANGELOG.md on everything but the newest entry for classes that never read the newest entry - fails if: a test reads the newest entry. 3) do less: exclude CHANGELOG.md from recording - fails if: a format test stops rerunning. Choice 1, falling back to 2 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] list the 87 classes and the read path that records CHANGELOG.md; failing test first
2. [x] narrow the read or the record; measure the count before and after with sampo check --affected --why
## Resume here
## Docs impact
none: selection internals, no user-facing doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_affected_changelog test_affected_subprocess` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 6 more green in the cache / OK [ran] [tree 3d007651ece9] [world c30dcdb9a4] (2026-11-22T06:13:57Z)
- (step 2) `python3 .fm-scratch/count.py` → exit 0 · after: test files 13 ['plugin/tests/test_board_hooks.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_fits.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_macros.py', 'plugin/tests/test_rename_scan.py', 'plugin/tests/test_round_f.py', 'plugin/tests/test_scout.py', 'plugin/tests/test_site.py', 'plugin/tests/test_tidy.py'] [ran] [tree 3d007651ece9] [world c30dcdb9a4] (2026-11-22T06:14:10Z)
- (audit intent) `fm-reviewer (Sonnet) read the merged diff (map.py _names_changelog, ran_tests) read-only, 2026-11-22` → approve: a CHANGELOG edit selects only classes whose own test file names CHANGELOG; a class reaching other changed files stays selected [tree 7770562c3f2a] (2026-11-22T09:08:28Z)
- (audit adversary) `fm-reviewer (Sonnet) read the merged diff (map.py _names_changelog, ran_tests) read-only, 2026-11-22` → approve with nit: textual case-sensitive match; no test reads the real CHANGELOG indirectly today; post-merge full verify backs any miss [tree 7770562c3f2a] (2026-11-22T09:08:29Z)
- (audit edge) `fm-reviewer (Sonnet) read the merged diff (map.py _names_changelog, ran_tests) read-only, 2026-11-22` → approve: unreadable/missing/empty file keeps the class; bounded 2 MB read; errors=replace [tree 7770562c3f2a] (2026-11-22T09:08:29Z)
- (audit operator) `fm-reviewer (Sonnet) read the merged diff (map.py _names_changelog, ran_tests) read-only, 2026-11-22` → approve: about 87 classes fewer per lane selection for one small file read each; per-module memo is a nit [tree 7770562c3f2a] (2026-11-22T09:08:30Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the merged diff (map.py _names_changelog, ran_tests) read-only, 2026-11-22` → approve with nits: reach name reused, docstring lacks the exemption sentence (cosmetic) [tree 7770562c3f2a] (2026-11-22T09:08:31Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_rules test_run` → ✗ exit 1 · Ran 331 tests in 157.5s (155 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 79s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 36s, State 21s; cpu 443.3 s; waited 103 s of 157 s wall for a slot (65%), 834 s summed over jobs; left free slots to others: fair share 40 s of 157 s wall); 217 more green in the cache / FAILED (1 classes: test_run.EnvClassified) [ran] [tree d9555b2bcaa1] [world c30dcdb9a4] (2026-11-22T09:30:33Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_rules test_run` → exit 0 · Ran 287 tests in 84.6s (167 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 57s, Join 23s, Recorder 18s; cpu 411.5 s; waited 42 s of 85 s wall for a slot (50%), 141 s summed over jobs; left free slots to others: fair share 10 s of 85 s wall); 218 more green in the cache / OK [ran] [tree b9822a211be4] [world c30dcdb9a4] (2026-11-22T11:46:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 85ed7fdb8)` → as recorded before the merge, after lane tip 85ed7fdb8 [tree b9822a211be4] (2026-11-22T11:46:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 85ed7fdb8)` → as recorded before the merge, after lane tip 85ed7fdb8 [tree b9822a211be4] (2026-11-22T11:46:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 85ed7fdb8)` → as recorded before the merge, after lane tip 85ed7fdb8 [tree b9822a211be4] (2026-11-22T11:46:36Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 85ed7fdb8)` → as recorded before the merge, after lane tip 85ed7fdb8 [tree b9822a211be4] (2026-11-22T11:46:36Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 85ed7fdb8)` → as recorded before the merge, after lane tip 85ed7fdb8 [tree b9822a211be4] (2026-11-22T11:46:36Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 85ed7fdb8)` → as recorded before the merge, after lane tip 85ed7fdb8 [tree b9822a211be4] (2026-11-22T11:46:36Z)
## Log
- 2026-11-22T06:05:05Z created
- 2026-11-22T06:07:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5587.builder.md
- 2026-11-22T06:08:36Z focused
- 2026-11-22T06:08:36Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T06:14:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:22:00Z merged worktree-agent-a90b33216fd223f8f in merge train
- 2026-11-22T09:30:34Z land: close refused: T-5587 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_affected_rules test_run → ✗ exit 1 · Ran 331 tests in 157.5s (155 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 79s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 36s, State 21s; cpu 443.3 s; waited 103 s of 157 s wall for a slot… @ 5c9e1c217610 85ed7fdb8 014323e4a23e
- 2026-11-22T11:46:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:46:49Z done
- 2026-11-22T11:46:49Z land: close commit pending
- 2026-11-22T11:46:56Z committed 6344e1e6a (1 file)
- 2026-11-22T11:46:57Z land: close committed
- 2026-11-22T11:46:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a90b33216fd223f8f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5586 [PERFORMANCE M, active, 3 steps] Affected selection: a function-body edit reruns only the test classes that reached that function, not every importer of the modul…
- T-4288 [PERFORMANCE M, done, 4 steps] PERF: 630 of 1,667 recorded test classes depend on every plugin/lib/sampo file as a… — lesson: A stat of a tracked file is a whole-…
- T-3602 [FEATURE M, done, 4 steps] PERFORMANCE merge blame without reruns (user 2026-11-06: why rerun tests to find which… — lesson: Narrow a rerun to the failing tests o…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Close fields
CHANGELOG: An appended CHANGELOG.md line now selects only the recorded test classes whose test file names CHANGELOG, not every class a shared path made stat or read it (T-5587).
TITLE: CHANGELOG edit selects only CHANGELOG-checking classes (T-5587)
LESSON: A file every lane edits must select tests by what a test checks of it, not by every stat a shared path leaves in the run record.
NUMBERS: classes selected by a CHANGELOG.md edit: 55 recorded classes in 38 test files → 13 test files (map.ran_tests on this machine's run cache)
DOCS: none: selection internals, no user-facing doc names it
## Measurements
classes selected by a CHANGELOG.md edit: 55 recorded classes in 38 test files → 13 test files (map.ran_tests on this machine's run cache)
## Lessons
- A file every lane edits must select tests by what a test checks of it, not by every stat a shared path leaves in the run record.
## Files touched
- .fm-scratch/who.py
- plugin/tests/test_affected_changelog.py
- plugin/lib/sampo/map.py
- .fm-scratch/count.py
