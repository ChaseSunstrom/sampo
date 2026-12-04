---
id: T-3813
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T03:27:20Z
updated: 2026-11-08T04:15:10Z
base: b69c1086fb634d0982f0ebb6a20c4364356188b2
base_tree: 2c45c4b1edf5f53976f6e37cf18bb92c89057481
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T03:27:35Z
plan0_scope: []
lane_stop: merged 2026-11-08T03:52:26Z
lane_verified: a676c0028831b54d228aec49d49785bc27f02ff2
verified: strong
---
# A verify command's lint warnings (run.py names no test, -k matches none) reach the command's last output line, so a caller reading tail -1 sees them
## Raw request
> A verify command's lint warnings (run.py names no test, -k matches none) reach the command's last output line, so a caller reading tail -1 sees them
## Interpretation
Reading 1 (taken): T-2027 already warns when a criterion's run.py names match no test, but on stderr above the command's last line; the main thread read only 'criterion added.' (2>&1 | tail -1) and two criteria naming missing tests reached merge trains (T-3757's test_forkcli, T-3800's -k Postmerge, 2026-11-08), each costing a train. The warning goes on the last line too. Reading 2 (ruled out): refuse such criteria: a test-first task names its test module before it exists.
## Assumptions (confidence)
## Acceptance criteria
- [x] task new --ac, ac add and ac edit with a run.py name that matches no test end their output with the warning, --focus too — verify with `nice -n 10 python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line`
## Non-goals
- New lint rules.
## Approach (options → choice → why)
1) _lint_verify returns its warnings; task ac add/edit add them to their one result line, task new prints them again last (after --focus's lines). Likely outcome: tail -1 shows the warning. Fails if: a caller reads only stdout and the warning is on stderr: the result line is stdout, so it carries it. 2) Use what exists: the stderr warning: missed twice in a day. 3) Do less: a louder prefix on the stderr line: still above the last line.

Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] lint warnings returned and put on the last line; test
## Resume here
## Docs impact
none: output wording
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line` → ✗ exit 1 · Ran 1 tests in 33.1s (1 jobs, 16 at a time; slowest: SetLists 0s) / FAILED (1 classes: test_cli.SetLists) [ran] [tree 548d56d511f1] [world 3c28630d6b] (2026-11-08T03:28:20Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line` → ✗ exit 1 · Ran 1 tests in 23.4s (1 jobs, 16 at a time; slowest: SetLists 0s) / FAILED (1 classes: test_cli.SetLists) [ran] [tree 6dcbf43ef19d] [world 3c28630d6b] (2026-11-08T03:31:47Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line` → exit 0 · Ran 1 tests in 66.6s (1 jobs, 16 at a time; slowest: SetLists 1s) / OK [ran] [tree bef8acf4df51] [world 3c28630d6b] (2026-11-08T03:33:22Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: SetLists 0s) / OK [ran] [tree bef8acf4df51] [world 3c28630d6b] (2026-11-08T03:34:15Z)
- `python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: SetLists 0s) / FAILED (1 classes: test_cli.SetLists) (start tree + this task's tests) [ran] [tree bef8acf4df51] [world 3c28630d6b] (2026-11-08T03:34:19Z)
- `python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: SetLists 0s) / OK [ran] [tree bef8acf4df51] [world 3c28630d6b] (2026-11-08T03:34:19Z)
- (audit self) `read the diff: _lint_verify returns its warnings, _warned formats one suffix; task new, ac add, ac edit carry it; test_cli, test_planning, test_task_ergonomics, test_task_bulk, test_cli_ergonomics green` → no issues [tree bef8acf4df51] (2026-11-08T03:34:31Z)
- (audit edge) `no warnings: lines unchanged (test asserts the exact 'criterion 1 edited.'); --json: the summary JSON unchanged, the focus repeat goes to stderr with focus's output; several warnings: the first plus a count` → no issues [tree bef8acf4df51] (2026-11-08T03:34:31Z)
- (audit intent) `the two misses of the day would have shown on the last line` → no issues [tree bef8acf4df51] (2026-11-08T03:34:32Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_cli -k verify_warning_reaches_the_last_line` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: SetLists 0s) / OK [ran] [tree 718760c99dff] [world 3c28630d6b] (2026-11-08T04:11:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 15b9f025e)` → as recorded before the merge, after lane tip 15b9f025e [tree 718760c99dff] (2026-11-08T04:11:45Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 15b9f025e)` → as recorded before the merge, after lane tip 15b9f025e [tree 718760c99dff] (2026-11-08T04:11:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 15b9f025e)` → as recorded before the merge, after lane tip 15b9f025e [tree 718760c99dff] (2026-11-08T04:11:45Z)
## Log
- 2026-11-08T03:27:20Z created
- 2026-11-08T03:27:29Z lane: ~/.claude/foreman.lanes/T-3813 on foreman/T-3813
- 2026-11-08T03:27:35Z focused
- 2026-11-08T03:27:35Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T03:52:26Z merged foreman/T-3813 in merge train
- 2026-11-08T04:02:49Z verified: the full suite is green on a676c0028, which contains a676c0028
- 2026-11-08T04:15:06Z done
- 2026-11-08T04:15:09Z committed 6d6084fff (1 file)
- 2026-11-08T04:15:10Z lane removed: ~/.claude/foreman.lanes/T-3813
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- T-2261 [FIX M, done, 3 steps] Guard (for the user's review, touches the guard): the interpreter-code rule blocks a… — lesson: widen a guard rule by naming the exact read…
- decision 2026-10-23: T-1538: leave out nudge keys on a live dev server, a gamut-cube picker, a nightly design residency and a weekly design PR
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: A criterion's verify warning (run.py names no test, -k matches none, a pipe hides the exit status) now ends the command's own result line too, from sampo task new --ac (after --focus as well), task ac add and task ac edit, so a caller reading only the last line sees it (T-3813)
TITLE: Verify warnings reach the command's last line (T-3813)
LESSON: A warning only helps if it lands where the reader looks: callers tail the last line, so repeat it there, not only on stderr above.
NUMBERS: none: no metric moves
DOCS: none: output wording
## Measurements
none: no metric moves
## Lessons
- A warning only helps if it lands where the reader looks: callers tail the last line, so repeat it there, not only on stderr above.
## Plan gaps
- failed first: step 1 lint warnings returned and put on the last line; test
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/tests/test_cli.py
