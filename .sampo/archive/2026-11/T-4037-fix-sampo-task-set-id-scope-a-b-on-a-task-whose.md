---
id: T-4037
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_diff_gates.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T05:34:59Z
updated: 2026-11-09T08:34:14Z
base: 49075ce319d41b5d809f9bb274f76f8394cb4f88
base_tree: 757df67373e4d9d83dd62c448c7e82c3bbbf6a66
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-09T06:50:26Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_diff_gates.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T08:26:11Z
lane_verified: ca5c29698d7acf60c98bbff007919ef3d2a6ed09
---
# FIX: sampo task set ID scope+=A,B on a task whose scope is empty (unscoped: every edit…
## Raw request
> FIX: sampo task set ID scope+=A,B on a task whose scope is empty (unscoped: every edit counts) turns it into a scope of only A and B, so the next finish refuses every file the task had already edited (T-3281's close); += on an empty scope should add A and B to the files the task's diff already touches
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] scope+= on an unscoped task keeps the files it already edited and adds the new ones — verify with `python3 plugin/tests/run.py test_diff_gates test_cli`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red then green in test_diff_gates; seed the scope from _task_files in task set's apply
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_diff_gates` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 17 more green in the cache / OK [ran] [tree fd56382fb02c] [world 3c28630d6b] (2026-11-09T06:52:46Z)
- (ac 1) `python3 plugin/tests/run.py test_diff_gates test_cli` → exit 0 · Ran 174 tests in 291.7s (44 jobs, 16 at a time; slowest: TaskLifecycle 12s, Checks 11s, CaptureAndIntake 7s; cpu 54.3 s); 44 more green in the cache / OK [ran] [tree fd56382fb02c] [world 3c28630d6b] (2026-11-09T06:57:39Z)
- `python3 plugin/tests/run.py test_diff_gates` → ✗ exit 1 · Ran 17 tests in 24.6s (2 jobs, 16 at a time; slowest: DiffGates 7s, LiveVerify 0s; cpu 10.7 s) / FAILED (1 classes: test_diff_gates.DiffGates) (start tree + this task's tests) [ran] [tree fd56382fb02c] [world 3c28630d6b] (2026-11-09T06:58:06Z)
- `python3 plugin/tests/run.py test_diff_gates` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 17 more green in the cache / OK [ran] [tree fd56382fb02c] [world 3c28630d6b] (2026-11-09T06:58:06Z)
- (ac 1) `python3 plugin/tests/run.py test_diff_gates test_cli` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:57:39Z [ran] [tree fd56382fb02c] [world 3c28630d6b] (2026-11-09T06:58:10Z)
- (audit edge) `self: read the cli.py change in task set's apply(): only when the field is scope, the saved scope is empty and the call's first list op is +=, the list starts from the files the task's diff already touched (_task_files, the same set finish judges scope against), then the ops apply in order; = and -= are unchanged, and a captured task with no edits still gets exactly what was added (test_cli's no-scope case passes)` → no edits yet (unchanged behaviour), scope=[] then += in one call (= first, so nothing is seeded), -= on an empty scope (no-op), four concurrent += under the lock (all kept), a task whose lane already merged (judged on its own commits) [tree fd56382fb02c] (2026-11-09T06:58:10Z)
- (audit self) `self: read the cli.py change in task set's apply(): only when the field is scope, the saved scope is empty and the call's first list op is +=, the list starts from the files the task's diff already touched (_task_files, the same set finish judges scope against), then the ops apply in order; = and -= are unchanged, and a captured task with no edits still gets exactly what was added (test_cli's no-scope case passes)` → no findings [tree fd56382fb02c] (2026-11-09T06:58:10Z)
## Log
- 2026-11-09T05:34:59Z created
- 2026-11-09T06:44:10Z planned: it has criteria and steps
- 2026-11-09T06:44:11Z set status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_diff_gates.py', 'CHANGELOG.md']
- 2026-11-09T06:45:20Z lane: ~/.claude/foreman.lanes/T-4037 on foreman/T-4037
- 2026-11-09T06:50:26Z focused
- 2026-11-09T06:50:26Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-09T07:23:33Z done
- 2026-11-09T08:26:11Z merged foreman/T-4037 in merge train
- 2026-11-09T08:26:13Z lane removed: ~/.claude/foreman.lanes/T-4037
- 2026-11-09T08:34:14Z verified: the full suite is green on fdcaa3bf1, which contains ca5c29698
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3550 [FIX S, done, 2 steps] Finish checks scope before the gates: an out-of-scope edit refusal comes from done()… — lesson: A close's refusal belongs in the checks tha…
- T-2784 [FIX M, done, 3 steps] fm task finish answers only for the task's own changes when other lanes merge while it is focused: files a merge commit of another task's l…
- T-3968 [FIX M, active, 3 steps] FIX: a merged lane's task closed from the main checkout is judged on the whole main diff…
- decision 2026-11-05: T-3082 merges with night wired and drive left for a follow-up
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Why not caught
test_cli covered += on an unscoped task with no edits only; nothing checked += after edits had been made
## Lessons
- widening a list that means everything when empty must start from what everything currently is
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_diff_gates.py
## Close fields
CHANGELOG: `sampo task set ID scope+=…` on a task with no scope keeps the files it already edited, so widening no longer turns every earlier edit out of scope (T-4037)
TITLE: scope+= on an unscoped task starts from what it already edited (T-4037)
LESSON: widening a list that means everything when empty must start from what everything currently is
NUMBERS: none: a scope fix, no metric
DOCS: none: behaviour matches what scope+= already promised
