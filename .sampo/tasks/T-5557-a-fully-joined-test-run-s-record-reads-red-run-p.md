---
id: T-5557
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/run.py, plugin/tests/test_run_join.py]
depends_on: []
source: user
created: 2026-11-22T04:34:07Z
updated: 2026-11-22T11:44:49Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-22T04:34:33Z
plan0_scope: [plugin/tests/run.py, plugin/tests/test_run_join.py]
builder_returned: 2026-11-22T04:37:31Z
reviewed_tip: 4f024a4657cc8cd9d598795f93c7098af95695eb
accepted_at: 1795322274.8
lane_stop: merged 2026-11-22T08:00:20Z
verified: strong
---
# A fully joined test run's record reads red: run.py:3560 ok ignores joined (T-4268 close review MEDIUM)
## Raw request
> A fully joined test run's record reads red: run.py:3560 ok ignores joined (T-4268 close review MEDIUM)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a run whose every class was joined from a concurrent run records ok true and carries its joined count; sampo check --last reads it green — verify with `python3 plugin/tests/run.py test_run_join`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_run_join: a fully joined run's record has ok false
2. [x] ok counts joined (bool(total or skip or joined)) and the record carries joined; run test_run_join test_run_records
## Resume here
## Docs impact
none: no doc lists the run record's keys
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_join -k fully_joined` → ✗ exit 1 · Ran 1 tests in 8.8s (1 jobs, 16 at a time; slowest: Join 2s; cpu 5.5 s) / FAILED (1 classes: test_run_join.Join) [ran] [tree 7b798be35b07] [world c30dcdb9a4] (2026-11-22T04:35:51Z)
- (step 2) `python3 plugin/tests/run.py test_run_join -k fully_joined` → ✗ exit 1 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: Join 2s; cpu 1.8 s) / FAILED (1 classes: test_run_join.Join) [ran] [tree e43af6da1c07] [world c30dcdb9a4] (2026-11-22T04:36:13Z)
- (step 2) `python3 plugin/tests/run.py test_run_join -k fully_joined` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Join 1s; cpu 1.6 s) / OK [ran] [tree ae7a31592707] [world c30dcdb9a4] (2026-11-22T04:36:20Z)
- (step 2) `python3 plugin/tests/run.py test_run_join test_run_record` → exit 0 · Ran 75 tests in 15.9s (32 jobs, 16 at a time; slowest: RunId 4s, Last 4s, KnownRed.test_known_red_first_never_skips_a_class_and_the_switch_turns_it_off 3s; cpu 38.3 s) / OK [ran] [tree ae7a31592707] [world c30dcdb9a4] (2026-11-22T04:36:40Z)
- `python3 plugin/tests/run.py test_run_join -k fully_joined` → ✗ exit 1 · Ran 1 tests in 7.0s (1 jobs, 16 at a time; slowest: Join 1s; cpu 5.2 s) / FAILED (1 classes: test_run_join.Join) (start tree + this task's tests) [ran] [tree ae7a31592707] [world c30dcdb9a4] (2026-11-22T04:36:57Z)
- `python3 plugin/tests/run.py test_run_join -k fully_joined` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: Join 2s; cpu 1.8 s) / OK [ran] [tree ae7a31592707] [world c30dcdb9a4] (2026-11-22T04:36:57Z)
- (ac 1) `python3 plugin/tests/run.py test_run_join` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 30 more green in the cache / OK [ran] [tree ae7a31592707] [world c30dcdb9a4] (2026-11-22T04:37:06Z)
- (audit intent) `main thread read the branch diff (run.py record ok and record_lines, the new test) on 2026-11-22 against the T-4268 close-review finding` → approve: ok now counts joined classes the same way the exit code does; the new test is red on the start tree (proved) [tree ae7a31592707] (2026-11-22T04:37:53Z)
- (audit adversary) `main thread read the branch diff (run.py record ok and record_lines, the new test) on 2026-11-22 against the T-4268 close-review finding` → approve: no new input, IO or paths; only a count is added to the record [tree ae7a31592707] (2026-11-22T04:37:53Z)
- (audit edge) `main thread read the branch diff (run.py record ok and record_lines, the new test) on 2026-11-22 against the T-4268 close-review finding` → approve: old records without joined read through .get; failed, cpu_red and ENDED still make a run red [tree ae7a31592707] (2026-11-22T04:37:53Z)
- (audit operator) `main thread read the branch diff (run.py record ok and record_lines, the new test) on 2026-11-22 against the T-4268 close-review finding` → approve: no cost change [tree ae7a31592707] (2026-11-22T04:37:53Z)
- (audit maintainer) `main thread read the branch diff (run.py record ok and record_lines, the new test) on 2026-11-22 against the T-4268 close-review finding` → approve with nits: LOW record_lines uses a backslash continuation; classes reads 0 for a fully joined run [tree ae7a31592707] (2026-11-22T04:37:54Z)
- (ac 1) `python3 plugin/tests/run.py test_run_join` → exit 0 · Ran 7 tests in 5.2s (7 jobs, 16 at a time; slowest: Join.test_a_waiter_runs_the_class_itself_when_the_owner_is_killed_mid_class 1s, Join.test_a_fully_joined_run_records_ok_with_its_joined_count 1s, Join.test_a_class_two_runs_in_one_worktree_run_on_identical_inputs_runs_once 1s; cpu 8.4 s); 23 more green in the cache / OK [ran] [tree b14d396c8131] [world c30dcdb9a4] (2026-11-22T11:44:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f024a465)` → as recorded before the merge, after lane tip 4f024a465 [tree b14d396c8131] (2026-11-22T11:44:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f024a465)` → as recorded before the merge, after lane tip 4f024a465 [tree b14d396c8131] (2026-11-22T11:44:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f024a465)` → as recorded before the merge, after lane tip 4f024a465 [tree b14d396c8131] (2026-11-22T11:44:32Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f024a465)` → as recorded before the merge, after lane tip 4f024a465 [tree b14d396c8131] (2026-11-22T11:44:32Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f024a465)` → as recorded before the merge, after lane tip 4f024a465 [tree b14d396c8131] (2026-11-22T11:44:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4f024a465)` → as recorded before the merge, after lane tip 4f024a465 [tree b14d396c8131] (2026-11-22T11:44:32Z)
## Log
- 2026-11-22T04:34:07Z created
- 2026-11-22T04:34:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5557.builder.md
- 2026-11-22T04:34:33Z focused
- 2026-11-22T04:34:33Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-22T04:37:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:00:20Z merged worktree-agent-ac32611e4fb5533e4 in merge train
- 2026-11-22T11:44:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:44:40Z done
- 2026-11-22T11:44:40Z land: close commit pending
- 2026-11-22T11:44:47Z committed 3d04ae9cb (1 file)
- 2026-11-22T11:44:48Z land: close committed
- 2026-11-22T11:44:49Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac32611e4fb5533e4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4399-review: Verdict:** approve with nits. Nothing found can print green, exit 0, or record `ok: true` after a signal. One narrow path drops the cache after a…
- research T-4292-review: Changes needed. This is a read-only review, and I could not run any tests. [stale: docs/map/ops-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/c…
- research T-4767-review: Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run. [stale: docs/map/files-lib-4.md, plu…
- decision 2026-11-01: [cites: user steer 2026-11-01: standing rule, the tower advances itself: (2) a red sweep creates its own fix tasks and re-runs when they close; a cl…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_train_flaky.py
## Close fields
CHANGELOG: A run whose every class was joined from a concurrent run now records ok with its joined count, so sampo check --last reads it green (T-5557).
TITLE: run.py: a fully joined run records ok with its joined count (T-5557)
LESSON: A run's verdict must count every way a class can be vouched for (run, cache, join); a check that counts only ran or cached tests reads a passing run as red.
NUMBERS: none: a record-field fix; no timing or size was measured
DOCS: none: no doc lists the run record's keys
WHY-NOT-CAUGHT: none: the join tests covered joined-only runs' exit code and the joined text but not the record's ok field, which the close reads
## Measurements
none: a record-field fix; no timing or size was measured
## Why not caught
none: the join tests covered joined-only runs' exit code and the joined text but not the record's ok field, which the close reads
## Lessons
- A run's verdict must count every way a class can be vouched for (run, cache, join); a check that counts only ran or cached tests reads a passing run as red.
## Plan gaps
- failed first: step 1 red test in test_run_join: a fully joined run's record has ok false
- failed first: step 2 ok counts joined (bool(total or skip or joined)) and the record carries joined; run test_run_join t…
## Files touched
- plugin/tests/test_run_join.py
- plugin/tests/run.py
