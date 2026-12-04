---
id: T-4049
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_execution.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T06:53:15Z
updated: 2026-11-09T16:43:37Z
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-09T08:39:17Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_execution.py, CHANGELOG.md]
verified: strong
unproven: [meaning]
lane_stop: merged 2026-11-09T16:41:20Z
lane_verified: 8b3c153f5de58822471e1eca13b8bae0701ad599
---
# FIX: sampo task finish inside a lane without --commit leaves the CHANGELOG line it wrote…
## Raw request
> FIX: sampo task finish inside a lane without --commit leaves the CHANGELOG line it wrote uncommitted ('Landed: not committed (1 file uncommitted)'), so the land merges the branch without it or the lane can't be removed; 2026-11-09 T-3963, T-3954, T-3929 and T-3930 each needed a hand commit. In a lane (a linked worktree with the task's branch), a clean close should commit the files it wrote itself
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task finish in the task's own lane (branch foreman/<id>) without --commit commits what the close wrote (the CHANGELOG line, the fix) as '<id>: close'; outside its lane nothing changes — verify with `python3 plugin/tests/run.py test_execution`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_execution, then default args.commit in _task_finish when HEAD is the task's lane branch
## Resume here
## Docs impact
none: no doc describes finish's commit default; the --commit help is unchanged and the lane case is in the CHANGELOG line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_execution` → exit 0 · Ran 7 tests in 3.3s (6 jobs, 16 at a time; slowest: Scaffold 1s, PlanCheck 0s, Preflight 0s; cpu 4.7 s); 15 more green in the cache / OK [ran] [tree 7a6b6bd08d54] [world 3c28630d6b] (2026-11-09T08:40:42Z)
- (ac 1) `python3 plugin/tests/run.py test_execution` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 22 more green in the cache / OK [ran] [tree 7a6b6bd08d54] [world 3c28630d6b] (2026-11-09T08:40:44Z)
- `python3 plugin/tests/run.py test_execution` → ✗ exit 1 · Ran 22 tests in 9.6s (7 jobs, 16 at a time; slowest: BoardClose 5s, Scaffold 1s, PlanCheck 1s; cpu 11.8 s) / FAILED (1 classes: test_execution.BoardClose) (start tree + this task's tests) [ran] [tree 7a6b6bd08d54] [world 3c28630d6b] (2026-11-09T08:40:56Z)
- `python3 plugin/tests/run.py test_execution` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 22 more green in the cache / OK [ran] [tree 7a6b6bd08d54] [world 3c28630d6b] (2026-11-09T08:40:56Z)
- (ac 1) `python3 plugin/tests/run.py test_execution` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T08:40:56Z [ran] [tree 7a6b6bd08d54] [world 3c28630d6b] (2026-11-09T08:40:59Z)
- (audit intent) `self: read the diff: _task_finish sets args.commit to '<id>: close' only when none was given and git's HEAD in the project root is the task's lane branch (lane_branch, else foreman/<id>); everything after is the existing --commit path (dry secret check before the close, _commit_task after a clean close, the done-task retry path); in the main checkout or any other branch nothing changes; the test closes T-0001 on foreman/T-0001 and sees x.py committed as 'T-0001: close', then closes T-0002 on the base branch and sees y.py left uncommitted` → lane closes without --commit stop leaving the CHANGELOG line (and the work) uncommitted for a hand commit [tree 7a6b6bd08d54] (2026-11-09T08:40:59Z)
- (audit edge) `self: read the diff: _task_finish sets args.commit to '<id>: close' only when none was given and git's HEAD in the project root is the task's lane branch (lane_branch, else foreman/<id>); everything after is the existing --commit path (dry secret check before the close, _commit_task after a clean close, the done-task retry path); in the main checkout or any other branch nothing changes; the test closes T-0001 on foreman/T-0001 and sees x.py committed as 'T-0001: close', then closes T-0002 on the base branch and sees y.py left uncommitted` → a detached HEAD or a git failure reads as no branch (no default), an explicit --commit message wins, a done task finished again in its lane commits its leftovers through the retry path, the land closes from the main checkout and is unaffected [tree 7a6b6bd08d54] (2026-11-09T08:40:59Z)
- (audit self) `self: read the diff: _task_finish sets args.commit to '<id>: close' only when none was given and git's HEAD in the project root is the task's lane branch (lane_branch, else foreman/<id>); everything after is the existing --commit path (dry secret check before the close, _commit_task after a clean close, the done-task retry path); in the main checkout or any other branch nothing changes; the test closes T-0001 on foreman/T-0001 and sees x.py committed as 'T-0001: close', then closes T-0002 on the base branch and sees y.py left uncommitted` → no findings [tree 7a6b6bd08d54] (2026-11-09T08:40:59Z)
## Log
- 2026-11-09T06:53:15Z created
- 2026-11-09T08:39:12Z planned: it has criteria and steps
- 2026-11-09T08:39:13Z set status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_execution.py', 'CHANGELOG.md']
- 2026-11-09T08:39:13Z lane: ~/.claude/foreman.lanes/T-4049 on foreman/T-4049
- 2026-11-09T08:39:17Z focused
- 2026-11-09T08:39:17Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-09T08:46:37Z done
- 2026-11-09T08:46:50Z committed 405f6c339 (1 file)
- 2026-11-09T16:41:20Z merged foreman/T-4049 in merge train
- 2026-11-09T16:41:24Z lane removed: ~/.claude/foreman.lanes/T-4049
- 2026-11-09T16:43:37Z verified: the full suite is green on afc6581d4, which contains 8b3c153f5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4007 [FIX M, done, 3 steps] FIX!: a merge train's work is thrown away when the main checkout is dirty at its… — lesson: A step that writes a file must hand it to the s…
- T-3940 [FIX S, active, 3 steps] Sampo task prove ignores a task's lane: before the merge it runs on the main checkout…
- T-2784 [FIX M, done, 3 steps] fm task finish answers only for the task's own changes when other lanes merge while it is focused: files a merge commit of another task's l…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Close fields
CHANGELOG: `sampo task finish` in a task's own lane commits what the close wrote (the CHANGELOG line, the work) as '<id>: close' when no --commit is given, so a lane never needs a hand commit before it lands (T-4049)
TITLE: a lane close commits what it wrote (T-4049)
LESSON: a step every caller in one context must remember is a default for that context, not a flag
NUMBERS: four hand commits on 2026-11-09 (T-3963, T-3954, T-3929, T-3930) become none
DOCS: none: no doc describes finish's commit default
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_execution.py
