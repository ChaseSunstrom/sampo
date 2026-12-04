---
id: T-8305
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/killsafe.py, plugin/lib/sampo/triggers.py, plugin/lib/sampo/cli.py, plugin/tests/test_killsafe.py, plugin/tests/test_triggers.py, plugin/lib/sampo/prove.py, plugin/tests/test_cli.py, plugin/tests/test_prove.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:37Z
updated: 2026-12-01T05:03:26Z
asked: derived
batch: [T-6225, T-6991, T-7019, T-7444, T-7564, T-7672, T-7839]
inferred_deps: [T-6678]
inferred_why: T-6678: named in its request
base: fea3216f19b6256851ffbe8decf6cbcfd8cf65c7
base_tree: daecfa4756959396cdbdb2f32d9ce33ebb1c7dbc
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T03:35:11Z
plan0_scope: [plugin/lib/sampo/killsafe.py, plugin/lib/sampo/triggers.py, plugin/lib/sampo/cli.py, plugin/tests/test_killsafe.py, plugin/tests/test_triggers.py, plugin/lib/sampo/prove.py]
builder_model: haiku
review_tree: 4a0e478e1fae
changes_asked: a75fc942f01b5c3d5
changes_asked_at: 2026-12-01T04:01:49Z
changes_asked_tree: bdc1d40144bd
ptier: normal
ptier_why: claimed M; 6 files; 231 changed lines; no linked test for plugin/lib/sampo/killsafe.py, plugin/lib/sampo/triggers.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T04:16:17Z
returned_tip: 043c5aad1541d04645f1dc6a0c4b5bc49c7aad86
deferred_to: T-9238
deferred_tree: 4a0e478e1fae
reviewed_tip: adf54dc58cf4e8e8935514d950ab25c5c6faa4b7
accepted_tip: adf54dc58cf4e8e8935514d950ab25c5c6faa4b7
accepted_at: 1796098900.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T05:03:21Z
---
# Batch: T-6184 follow-up (its pilot findings, l…; FIX: sampo capture --new is ignored by …; Sampo capture --new still fo…
## Raw request
> T-6225: T-6184 follow-up (its pilot findings, landed open): killsafe.ours() and killpg_other() and kill_tree's refusal of a pid this process did not start have no direct test; killpg_other repeats kill_other's body; killsafe's module docstring still says 'Both helpers' and omits killpg_other
> T-6991: FIX: sampo capture --new is ignored by the scope fold: a discovered capture naming a file in an open task's scope is appended to that task's follow-ups even with --new (the T-5865 -z sweep and a FULL_GATE finding both landed in T-6355, an unrelated headless_run task). --new must file a task on every fold path; a fold by scope alone should also need a topic match.
> T-7019: FIX: sampo capture --new still folds the item into another task's follow-ups when it names a file in that task's scope (2026-11-26: a pilot-cap FIX went to T-4840, an unrelated captured task, after --new skipped the active-lane fold); --new must file a task of its own
> T-7444: FIX: test_pilotsig KillGroupPid is red on the lane and trunk: killsafe's started-guard refuses an int this process did not start; the pinned test (T-5899/T-6095/T-6183) declares no started child. Decide the test-or-guard question; do not edit the pinned test to pass
> T-7564: FIX: sampo capture --new still folds: the lane-fold refusal says '--new files a task instead', but a --new capture then goes through triggers.fold and is appended to another open task's follow-ups because it names a file in that task's scope (cli.py ~455; seen 2026-11-27: a --new capture landed on T-6678, a CI-red task). --new must skip both folds, or the message must name --anyway. DONE-WHEN: a --new discovered capture naming a file in an open task's scope files a task :: python3 plugin/tests/run.py test_capture -k NewSkipsFold
> T-7672: FIX: sampo capture appended a guard finding to T-7357 (review leftovers of T-2886) only because T-7357's scope lists .fm-scratch/**: a scope glob over Sampo's scratch tree should not pull unrelated captures; match a capture to a task's scope only on project files it names, never scratch or state globs
> T-7839: FIX: sampo task prove's start-tree view lists 0 test files, so a red-on-start proof of a new test file cannot run there
## Interpretation
Seven members in two clusters. Capture folding (T-6991, T-7019, T-7564, T-7672): a --new capture still joins another task through the scope fold in triggers._place, though the --new branch in cli.py (around line 525, T-9060) claims to skip every fold; and a scratch glob (.fm-scratch/**) in a task's scope pulls an unrelated capture. Kill safety and proof (T-6225, T-7444, T-7839): killsafe.ours, killpg_other and kill_tree's refusal have no direct test; KillGroupPid in test_pilotsig is red because killsafe's started-guard refuses an int this process did not start; prove's start-tree view lists 0 test files. Reading 2 (one lane for all seven) is ruled out: the two clusters share no code, so one lane would only add a merge. Member T-7444 asks a decision: the pinned test (T-5899, T-6095, T-6183) stays unedited, so the fix must be in the guard or in a declared started child inside the test's own setup only if the pin allows it; the builder records the choice.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6225: killsafe.ours and killpg_other and kill_tree's refusal of a pid this process did not start each have a direct test — verify with `python3 plugin/tests/run.py test_killsafe -k OursAndKillpgOther`
- [x] T-6991: sampo capture --new files a task on every fold path, including a file named in an open task's scope — verify with `python3 plugin/tests/run.py test_cli -k NewFilesOwnTask`
- [x] T-7019: sampo capture --new does not append to a planned task's follow-ups when the capture names a file in its scope — verify with `python3 plugin/tests/run.py test_cli -k NewSkipsScopeFold`
- [x] T-7564: sampo capture --new skips both the lane fold and the scope fold, or its refusal names --anyway — verify with `python3 plugin/tests/run.py test_cli -k NewSkipsLaneFoldAndScope`
- [x] T-7672: a scope glob over .fm-scratch or state paths does not match a capture that names only project files — verify with `python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch`
- [x] T-7444: KillGroupPid passes with the pinned test unedited, the guard refusing only a pid this process did not start — verify with `python3 plugin/tests/run.py test_pilotsig -k KillGroupPid`
- [x] T-7839: sampo task prove's start-tree view lists the task's new test files, so a red-on-start proof runs there — verify with `python3 plugin/tests/run.py test_prove -k StartTreeListsTests`
## Non-goals
## Approach (options → choice → why)
1. Two lanes: lane A takes the capture folds (triggers.py, cli.py; T-6991, T-7019, T-7564, T-7672), lane B takes killsafe and prove (killsafe.py, cli.py-free prove path; T-6225, T-7444, T-7839). Fails if: both lanes touch cli.py and the second merge needs a resolver pass. Choice 1 (60%). 2. One lane, one pass over seven members, failing test per member first. Fails if: the pass budget ends with the kill-safety members red and the fold members done, leaving a half-merged batch. 3. Do the capture folds only (four members). Does less: killsafe and the prove start-tree stay red, so the trunk gate keeps failing KillGroupPid. Likely outcome: T-7444 recurs at every land. 4. Reuse what exists: cli.py already has the --new branch (line 525) that skips the wake and the refusal; extend that branch to skip triggers.fold, rather than adding a flag. Likely outcome: a one-branch change for the fold members. 5. Do nothing: keep all seven planned. Likely outcome: --new keeps appending captures to unrelated tasks, as seen on T-6355 and T-6678. Choice 1 (60%): the two clusters merge separately and the trunk gate still sees KillGroupPid resolved first.
## Risks and rollback
triggers.fold and _place decide where every discovered capture goes: a stricter scope match can file real follow-ups as new tasks (noise), a looser one folds them back. killsafe is the kill path for every process a Sampo verb starts; a loosened started-guard can signal a pid this process did not start, so the guard must stay strict and any change to the pinned test is refused. prove's start-tree view feeds the red-on-start proof; a wrong view can accept a proof that never ran. Rollback: git revert of each lane's merge commit; no state is migrated.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [x] Lane A: failing tests for T-6991, T-7019, T-7564 in test_cli; then the --new branch in cli.py (line 525) skips triggers.fold and the lane fold, never only the scope fold
2. [x] Lane A: failing test for T-7672 in test_triggers; then triggers._in_scope or _scope_rank ignores scratch and state globs
3. [x] Lane B: failing test for T-6225 in test_killsafe; then the direct tests of ours, killpg_other and kill_tree (docstring of killsafe corrected to name killpg_other)
4. [x] Lane B: T-7444 decision recorded in the brief; then the started-guard in killsafe keeps refusing an unstarted pid and the test setup declares no change beyond the pin's allowance
5. [x] Lane B: failing test for T-7839 in test_prove; then the start-tree view in prove lists the new test files
6. [x] Full gate and one fm-reviewer pass per lane at close
## Resume here
<!-- auto -->
- 2026-12-01T04:00:43Z step 6/6: Full gate and one fm-reviewer pass per lane at close
- git: foreman/T-8305; 6 uncommitted: plugin/lib/sampo/killsafe.py, plugin/lib/sampo/triggers.py, plugin/tests/test_cli.py, plugin/tests/test_killsafe.py, plugin/tests/test_prove.py, plugin/tests/test_triggers.py
## Docs impact
none: internal capture and kill-safety behaviour, no user-facing doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cli -k NewFilesOwnTask -k NewSkipsScopeFold -k NewSkipsLaneFoldAndScope` → exit 0 · Ran 6 tests in 14.5s (3 jobs, 14 at a time; slowest: NewFilesOwnTask 3s, NewSkipsLaneFoldAndScope 3s, NewSkipsScopeFold 2s; cpu 3.3 s; waited 6 s of 14 s wall for a slot (45%), 10 s summed over jobs) / OK [ran] [tree bdc1d40144bd] [world c30dcdb9a4] (2026-12-01T03:47:13Z)
- (step 2) `python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch` → exit 0 · Ran 2 tests in 17.9s (1 jobs, 14 at a time; slowest: ScratchGlobNoMatch 1s; cpu 1.7 s; waited 10 s of 18 s wall for a slot (59%), 10 s summed over jobs) / OK [ran] [tree bdc1d40144bd] [world c30dcdb9a4] (2026-12-01T03:47:34Z)
- (step 3) `python3 plugin/tests/run.py test_killsafe -k OursAndKillpgOther` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 14 at a time; slowest: OursAndKillpgOther 1s; cpu 1.5 s) / OK [ran] [tree bdc1d40144bd] [world c30dcdb9a4] (2026-12-01T03:47:43Z)
- (step 4) `python3 plugin/tests/run.py test_pilotsig -k KillGroupPid` → exit 0 · Ran 2 tests in 5.6s (1 jobs, 14 at a time; slowest: KillGroupPid 1s; cpu 1.4 s) / OK [ran] [tree bdc1d40144bd] [world c30dcdb9a4] (2026-12-01T03:47:54Z)
- (step 5) `python3 plugin/tests/run.py test_prove -k StartTreeListsTests` → exit 0 · Ran 2 tests in 4.7s (1 jobs, 14 at a time; slowest: StartTreeListsTests 2s; cpu 2.0 s) / OK [ran] [tree bdc1d40144bd] [world c30dcdb9a4] (2026-12-01T03:48:01Z)
- (ac 5) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch 2>&1 | tail -15` → ✗ exit 1 · Ran 3 tests in 6.4s (1 jobs, 14 at a time; slowest: ScratchGlobNoMatch 1s; cpu 1.7 s) / FAILED (1 classes: test_triggers.ScratchGlobNoMatch) [ran] [tree 3aca9e99d76b] [world c30dcdb9a4] (2026-12-01T04:02:35Z)
- (audit intent) `fm-reviewer pass` → 2 important (topic match for scope-only folds: captured as T-9218 per decision; nested scratch path filter: fixed test-first), 1 nit (duplicated *_other bodies: fixed, shared _other) [tree 179d2f15b697] (2026-12-01T04:04:40Z)
- (audit adversary) `fm-reviewer pass` → kill_other/killpg_other reached our own pid and group: fixed (refused, red then green); nested scratch glob folded a capture: fixed (red then green) [tree 179d2f15b697] (2026-12-01T04:04:41Z)
- (audit edge) `fm-reviewer pass` → no verified finding; --new path cli.py re-read; the six --new and fold tests pass on the current code [tree 179d2f15b697] (2026-12-01T04:04:42Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k NewFilesOwnTask -k NewSkipsScopeFold -k NewSkipsLaneFoldAndScope` → exit 0 · Ran 6 tests in 7.6s (3 jobs, 14 at a time; slowest: NewFilesOwnTask 1s, NewSkipsLaneFoldAndScope 1s, NewSkipsScopeFold 1s; cpu 3.1 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:07:18Z)
- (step 2) `python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 14 at a time; slowest: ScratchGlobNoMatch 1s; cpu 1.6 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:07:25Z)
- (step 3) `python3 plugin/tests/run.py test_killsafe -k OursAndKillpgOther` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 14 at a time; slowest: OursAndKillpgOther 0s; cpu 1.4 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:07:28Z)
- (step 4) `python3 plugin/tests/run.py test_pilotsig -k KillGroupPid` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: KillGroupPid 0s; cpu 1.5 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:07:33Z)
- (step 5) `python3 plugin/tests/run.py test_prove -k StartTreeListsTests` → exit 0 · Ran 2 tests in 3.6s (1 jobs, 14 at a time; slowest: StartTreeListsTests 1s; cpu 2.0 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:07:41Z)
- `python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch` → ✗ exit 1 · Ran 3 tests in 9.9s (1 jobs, 14 at a time; slowest: ScratchGlobNoMatch 1s; cpu 7.0 s) / FAILED (1 classes: test_triggers.ScratchGlobNoMatch) (start tree + this task's tests) [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:08:12Z)
- `python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch` → exit 0 · Ran 3 tests in 2.6s (1 jobs, 14 at a time; slowest: ScratchGlobNoMatch 1s; cpu 1.6 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:08:12Z)
- (ac 1) `python3 plugin/tests/run.py test_killsafe -k OursAndKillpgOther` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T04:07:28Z [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k NewFilesOwnTask` → exit 0 · Ran 2 tests in 6.1s (1 jobs, 14 at a time; slowest: NewFilesOwnTask 2s; cpu 2.0 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (ac 3) `python3 plugin/tests/run.py test_cli -k NewSkipsScopeFold` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 14 at a time; slowest: NewSkipsScopeFold 1s; cpu 1.6 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k NewSkipsLaneFoldAndScope` → exit 0 · Ran 2 tests in 4.2s (1 jobs, 14 at a time; slowest: NewSkipsLaneFoldAndScope 1s; cpu 1.7 s) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (ac 5) `python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T04:08:12Z [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (ac 6) `python3 plugin/tests/run.py test_pilotsig -k KillGroupPid` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T04:07:33Z [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (ac 7) `python3 plugin/tests/run.py test_prove -k StartTreeListsTests` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T04:07:41Z [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (step 6) `python3 plugin/tests/run.py test_triggers test_killsafe test_killguard test_pilotsig test_capture test_cli test_prove test_lanes -k ScratchGlobNoMatch -k OursAndKillpgOther -k KillsafeChildOnly -k KillGroupPid -k FoldFollowUp -k CaptureNew -k CaptureAndIntake -k NewFilesOwnTask -k NewSkipsScopeFold -k NewSkipsLaneFoldAndScope -k StartTreeListsTests -k ProveLane -k guard -k kill` → exit 0 · Ran 136 tests in 239.3s (90 jobs, 14 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 11s, ProveLane 3s, Lanes 3s; cpu 51.9 s; waited 236 s of 239 s wall for a slot (99%), 2452 s summed over jobs; left free slots to others: a priority run 4 s of 239 s wall) / OK [ran] [tree 179d2f15b697] [world c30dcdb9a4] (2026-12-01T04:12:51Z)
- (audit edge) `red then green: ScratchGlobNoMatch (nested path, scope **/.fm-scratch/**) and OursAndKillpgOther (own pid and group refused) failed before the fix; the --new tests T-6991/T-7019/T-7564 already passed on the existing --new branch; T-7444 KillGroupPid and T-7839 StartTreeListsTests green unedited; 136 tests OK across the affected modules; one fm-reviewer pass: 2 important and 1 nit fixed or captured (topic match -> T-9218)` → no verified finding in the --new path [tree 179d2f15b697] (2026-12-01T04:12:51Z)
- (ac 1) `python3 plugin/tests/run.py test_killsafe -k OursAndKillpgOther` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 14 at a time; slowest: OursAndKillpgOther 0s; cpu 1.4 s) / OK [ran] [tree 9b365aa329399ecf0b3e6547e6c21c722f869e0c] [world c30dcdb9a4] (2026-12-01T04:16:49Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k NewFilesOwnTask` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 14 at a time; slowest: NewFilesOwnTask 1s; cpu 2.0 s) / OK [ran] [tree 9b365aa329399ecf0b3e6547e6c21c722f869e0c] [world c30dcdb9a4] (2026-12-01T04:16:49Z)
- (ac 3) `python3 plugin/tests/run.py test_cli -k NewSkipsScopeFold` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 14 at a time; slowest: NewSkipsScopeFold 1s; cpu 1.6 s) / OK [ran] [tree 9b365aa329399ecf0b3e6547e6c21c722f869e0c] [world c30dcdb9a4] (2026-12-01T04:16:49Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k NewSkipsLaneFoldAndScope` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 14 at a time; slowest: NewSkipsLaneFoldAndScope 1s; cpu 1.7 s) / OK [ran] [tree 9b365aa329399ecf0b3e6547e6c21c722f869e0c] [world c30dcdb9a4] (2026-12-01T04:16:49Z)
- (ac 5) `python3 plugin/tests/run.py test_triggers -k ScratchGlobNoMatch` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 14 at a time; slowest: ScratchGlobNoMatch 1s; cpu 1.7 s) / OK [ran] [tree 9b365aa329399ecf0b3e6547e6c21c722f869e0c] [world c30dcdb9a4] (2026-12-01T04:16:49Z)
- (ac 6) `python3 plugin/tests/run.py test_pilotsig -k KillGroupPid` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 14 at a time; slowest: KillGroupPid 0s; cpu 1.4 s) / OK [ran] [tree 9b365aa329399ecf0b3e6547e6c21c722f869e0c] [world c30dcdb9a4] (2026-12-01T04:16:49Z)
- (ac 7) `python3 plugin/tests/run.py test_prove -k StartTreeListsTests` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 14 at a time; slowest: StartTreeListsTests 1s; cpu 2.0 s) / OK [ran] [tree 9b365aa329399ecf0b3e6547e6c21c722f869e0c] [world c30dcdb9a4] (2026-12-01T04:16:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9b365aa32939] (2026-12-01T04:19:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4a0e478e1fae] (2026-12-01T04:21:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4a0e478e1fae] (2026-12-01T04:21:35Z)
- (audit intent) `fm audit run (findings deferred to T-9238)` → ok [tree 4a0e478e1fae] (2026-12-01T04:21:36Z)
## Log
- 2026-11-29T23:25:37Z created
- 2026-12-01T03:32:35Z set scope=['plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/triggers.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_killsafe.py', 'plugin/tests/test_pilotsig.py', 'plugin/tests/test_triggers.py']
- 2026-12-01T03:32:41Z set scope=['plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/triggers.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_killsafe.py', 'plugin/tests/test_triggers.py', 'plugin/lib/sampo/prove.py']
- 2026-12-01T03:33:13Z planning pass: fill refused: T-8305 changed since the planning pass read it: nothing written
- 2026-12-01T03:35:07Z lane: ~/.claude/foreman.lanes/T-8305 on foreman/T-8305
- 2026-12-01T03:35:11Z focused
- 2026-12-01T03:35:11Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T03:35:38Z focused
- 2026-12-01T03:46:47Z set scope=['plugin/lib/sampo/killsafe.py', 'plugin/lib/sampo/triggers.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_killsafe.py', 'plugin/tests/test_triggers.py', 'plugin/lib/sampo/prove.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_prove.py']
- 2026-12-01T03:46:51Z scope widened to the four test files its members' tests live in (test_cli: T-6991/T-7019/T-7564; test_killsafe: T-6225; test_prove: T-7839; test_triggers: T-7672)
- 2026-12-01T04:13:26Z done
- 2026-12-01T04:13:55Z committed e605bdb7c4 (7 files)
- 2026-12-01T04:16:17Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T05:03:21Z merged foreman/T-8305 in merge train
- 2026-12-01T05:03:26Z lane removed: ~/.claude/foreman.lanes/T-8305
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, active, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix …
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- decision 2026-11-30: [confidence: 4%] --new honoured on the discovered/followup fold path; the scope-append tightening (one shared file is not enough) not built
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/triggers.py; re-ground the plan against them before editing
## Why not caught
no test had our own pid or group for kill_other/killpg_other, and no test had a nested scratch path; both are now pinned by OursAndKillpgOther and ScratchGlobNoMatch
## Lessons
- a checked record can name our own pid or group, and a scope glob can sit at any depth: refuse both where the check is made, and test the nested form
## Files touched
- plugin/tests/test_prove.py
- plugin/tests/test_triggers.py
- plugin/lib/sampo/triggers.py
- plugin/tests/test_cli.py
- plugin/lib/sampo/killsafe.py
- plugin/tests/test_killsafe.py
