---
id: T-3972
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_audit.py]
depends_on: [T-3968]
source: discovered
created: 2026-11-08T18:24:00Z
updated: 2026-11-09T16:25:50Z
inferred_deps: [T-2878]
inferred_why: T-2878: named in its request
group: task close diffs judged against lane
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-11-09T15:05:12Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_audit.py]
verified: strong
lane_stop: merged 2026-11-09T16:19:13Z
lane_verified: 95d6a19147f6c03d3d7a6813daa9f1985608106d
---
# audit prep diffs a merged lane's base to tip, not an empty diff
## Raw request
> FIX: sampo audit prep writes an empty diff for a task whose lane is already merged (T-2878: audits/T-2878.diff is 0 lines while its merge 5660ad405 changed 10 files, 290 lines); judge it on the lane's base..tip like T-3968 does for the close, so the reviewer gets the real change
## Interpretation
S: in audit prep (cli.py ~6470) a lane branch already merged into HEAD makes merge-base HEAD branch equal the tip, so base..tip is empty. When cli._merged_lane_tip(p, b) (T-3968, branch worktree-agent-a60eebec232f874e3, not merged yet) returns a tip and no --base was given, diff task base to that tip and say so in 'upto'.
## Assumptions (confidence)
## Acceptance criteria
- [x] audit prep of a task whose lane branch is merged writes a diff holding the lane's change, naming the tip — verify with `python3 plugin/tests/run.py test_audit`
- [x] an unmerged lane and a task with no lane diff as before — verify with `python3 plugin/tests/run.py test_audit`
## Non-goals
No change to the close-time scope check (T-3968 owns _task_files) or to unmerged lanes.
## Approach (options → choice → why)
1) do less: tell the reviewer to pass --base by hand. fails if: nobody remembers, the diff stays empty. 2) use what exists: _merged_lane_tip from T-3968 reused as is. fails if: T-3968 is not merged when this is built, so this task waits on it. Choice 2 (90%): same rule the close already uses, one source of truth.
## Risks and rollback
## Execution prompt
Depends on T-3968 (cli._merged_lane_tip, returns the lane tip if already in HEAD and not HEAD itself, else None). Files: plugin/lib/sampo/cli.py audit prep around the lane_branch block (~6465), plugin/tests/test_audit.py. Test first, copying the prep fixture near line 76 and merging a lane branch before running it. Do not redefine the helper; if T-3968 is not on this branch, wait.
## Steps
1. [x] Red first in plugin/tests/test_audit.py: copy the fixture at line ~76 (audit prep --json); make a lane branch with one commit, merge it into HEAD, set lane_branch in the brief, run prep and assert the diff file has that commit's lines (empty before the fix)
2. [x] plugin/lib/sampo/cli.py audit prep (~6465 where branch and upto are set): before the merge-base case, tip = _merged_lane_tip(p, b); if tip and not args.base then tree, upto = tip, f'merged lane tip {tip[:12]}' with base kept as task_base; the skip of the working-tree pair stays (tree != branch)
## Resume here
## Docs impact
none: the comment in cmd_audit
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_audit.DesignLens.test_a_merged_lanes_prep_diffs_its_own_merge_not_an_empty_one` → ✗ exit 1 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: DesignLens 0s; cpu 1.2 s) / FAILED (1 classes: test_audit.DesignLens) [ran] [tree 15c4b0e3e0e3] [world 3c28630d6b] (2026-11-09T15:05:39Z)
- (step 1) `python3 plugin/tests/run.py test_audit.DesignLens.test_a_merged_lanes_prep_diffs_its_own_merge_not_an_empty_one` → exit 0 · Ran 0 tests in 1.1s (0 jobs, 16 at a time; slowest: ; cpu 1.0 s); 16 more green in the cache / OK [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:06:17Z)
- (step 2) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 17 tests in 4.0s (12 jobs, 16 at a time; slowest: ImportCards 1s, TaskLifecycle 1s, RoundFiveWorkflow 1s; cpu 7.6 s); 56 more green in the cache / OK [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:06:21Z)
- (ac 1) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 12 tests in 3.3s (10 jobs, 16 at a time; slowest: ImportCards 1s, TaskLifecycle 1s, RoundFiveWorkflow 1s; cpu 7.1 s); 64 more green in the cache / OK [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:06:25Z)
- (ac 2) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 28 tests in 7.6s (11 jobs, 16 at a time; slowest: DesignLens 4s, ImportCards 1s, TaskLifecycle 1s; cpu 12.6 s); 48 more green in the cache / OK [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:06:33Z)
- `python3 plugin/tests/run.py test_audit.DesignLens.test_a_merged_lanes_prep_diffs_its_own_merge_not_an_empty_one` → ✗ exit 1 · Ran 1 tests in 99.5s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 4.9 s) / FAILED (1 classes: test_audit.DesignLens) (start tree + this task's tests) [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:08:15Z)
- `python3 plugin/tests/run.py test_audit.DesignLens.test_a_merged_lanes_prep_diffs_its_own_merge_not_an_empty_one` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 16 more green in the cache / OK [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:08:15Z)
- (ac 1) `python3 plugin/tests/run.py test_audit` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:06:33Z [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:08:20Z)
- (ac 2) `python3 plugin/tests/run.py test_audit` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:06:33Z [ran] [tree 8a7ecd32ce98] [world 3c28630d6b] (2026-11-09T15:08:20Z)
- (audit edge) `self: read the diff: in cmd_audit, a lane branch that is part of HEAD (and not HEAD itself, _merged_lane_tip) is diffed with _lane_merge, the same pair the close judges (its merge against that merge's first parent, or its newest trunk commit when merged into another lane); 'upto' names the merged tip; an unmerged branch and --base keep the old paths; the full test_audit suite is green` → a lane fast-forwarded in (no merge of its own) diffs base..tip as the close does; a lane equal to HEAD (closed in its lane) is not 'merged' and keeps merge-base; an explicit --base still wins [tree 8a7ecd32ce98] (2026-11-09T15:08:20Z)
- (audit self) `self: read the diff: in cmd_audit, a lane branch that is part of HEAD (and not HEAD itself, _merged_lane_tip) is diffed with _lane_merge, the same pair the close judges (its merge against that merge's first parent, or its newest trunk commit when merged into another lane); 'upto' names the merged tip; an unmerged branch and --base keep the old paths; the full test_audit suite is green` → no findings [tree 8a7ecd32ce98] (2026-11-09T15:08:20Z)
## Log
- 2026-11-08T18:24:00Z created
- 2026-11-08T18:27:56Z planned from capture
- 2026-11-09T15:05:01Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_lane_land.py']
- 2026-11-09T15:05:04Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py']
- 2026-11-09T15:05:04Z lane: ~/.claude/foreman.lanes/T-3972 on foreman/T-3972
- 2026-11-09T15:05:12Z focused
- 2026-11-09T15:05:12Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-11-09T15:19:45Z done
- 2026-11-09T15:19:53Z committed 9057f0d02 (1 file)
- 2026-11-09T16:19:13Z merged foreman/T-3972 in merge train
- 2026-11-09T16:19:16Z lane removed: ~/.claude/foreman.lanes/T-3972
- 2026-11-09T16:25:50Z verified: the full suite is green on d94739fbc, which contains 95d6a1914
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3968 [FIX M, done, 3 steps] FIX: a merged lane's task closed from the main checkout is judged on the whole main diff… — lesson: A close that measures "since base" agai…
- T-3696 [PERFORMANCE S, done, 4 steps] Sampo check --affected in a lane diffs from the task's start commit (cli.affected:… — lesson: A test-selection base must follow whe…
- T-3647 [FIX M, done, 1 steps] The self-change gate (selfgate.gate) judges the lane's branch tip, not the lane merged… — lesson: Judge what lands, not the tip: a gate tha…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo audit prep of a task whose lane is already merged gives the reviewer that lane's own merge, as the close judges it, instead of an empty diff (T-3972)
TITLE: audit prep of a merged lane diffs its own merge (T-3972)
LESSON: every reader of a task's change needs the same notion of 'its change'; T-3968 fixed the close and left audit prep on merge-base, which collapses to the tip once merged
NUMBERS: T-2878's audit diff was 0 lines while its merge changed 10 files, 290 lines
DOCS: none: the comment in cmd_audit
## Measurements
T-2878's audit diff was 0 lines while its merge changed 10 files, 290 lines
## Why not caught
test_audit's prep cases never had a lane branch merged into HEAD; T-3968's tests covered the close's reading of a merged lane, not prep's
## Lessons
- every reader of a task's change needs the same notion of 'its change'; T-3968 fixed the close and left audit prep on merge-base, which collapses to the tip once merged
## Plan gaps
- failed first: step 1 Red first in plugin/tests/test_audit.py: copy the fixture at line ~76 (audit prep --json); make a l…
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_audit.py
