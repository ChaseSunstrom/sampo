---
id: T-8015
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py]
depends_on: [T-7964]
source: user
created: 2026-11-29T11:37:49Z
updated: 2026-11-29T13:18:36Z
asked: derived
base: 67789cd738ec0603a7908d0ee615c58ee4bdc54e
base_tree: 1339616d5064072d9ad9d39716926976c6a7abea
reviewed_tip: dd3ed01dc463ed5ab1b5f292d1fbd18579fc4629
ptier: small
ptier_why: claimed S
accepted_tip: dd3ed01dc463ed5ab1b5f292d1fbd18579fc4629
accepted_at: 1795953791.8
lane_stop: merged 2026-11-29T12:37:41Z
resume_why: its builder stopped with nothing running in its lane for 0.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-29T12:38:10Z]
lane_branch: foreman/T-8015
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T12:38:16Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py]
verified: strong
builder_model: haiku
review_tree: 6020e0826217
builder_returned: 2026-11-29T12:53:35Z
returned_tip: 798957c4b6eec2741a46abbcbd82e9fa8cb770ce
pilot_tip: 798957c4b6eec2741a46abbcbd82e9fa8cb770ce
pilot_inputs: 483238ac068e0ab7af64dad39afc405d3dd092456d89e617bfbd7ed65e19aede
pilot_code: 43e31465027e
pilot_ok: [adversary:798957c4b6eec2741a46abbcbd82e9fa8cb770ce]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made. I stopped here rather than invent a change, because the code this finding asks for already appears to be in the worktree.- **Finding (intent, MEDIUM, CHANGELOG.md:13):** the behaviour is alr
---
# Reopened lanes that already exist keep the old 'merged' lane_stop, so the fix-session gate still refuses them after T-7964: judge landed by the branch tip, not the stamp
## Raw request
> Reopened lanes that already exist keep the old 'merged' lane_stop, so the fix-session gate still refuses them after T-7964: judge landed by the branch tip, not the stamp
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a fix session in a lane whose lane_stop says merged but whose branch tip is not in trunk may edit; a lane whose tip is in trunk is still refused — verify with `python3 plugin/tests/run.py test_hooks -k DriveLane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] drop the lane_stop 'merged' literal from hooks._drive_lane_brief and lanepilot._repair_lane_meta; lanes.landed (tip on trunk) decides
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k StaleMergedDriveLane` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 1s; cpu 1.8 s) / OK [ran] [tree 5c473dc94e97] [world c30dcdb9a4] (2026-11-29T12:03:04Z)
- (audit adversary) `round 2 of 2: re-read lanes.landed and its three callers at dd3ed01dc4; the gate (hooks._drive_lane_brief) now passes unknown=True, train.merged and lanepilot._repair_lane_meta keep the default False` → approve: findings 1-2 (failed git read, merged stamp with branch gone) now fail closed in the gate only, pinned by StaleMergedDriveLane branch-gone and git-timeout tests; finding 3 (squash/rebase) is outside the flow, the train merges with --no-ff [tree 5c473dc94e97] (2026-11-29T12:03:10Z)
- `python3 plugin/tests/run.py test_hooks -k StaleMergedDriveLane` → ✗ exit 1 · Ran 4 tests in 5.7s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 1s; cpu 5.5 s) / FAILED (1 classes: test_hooks.StaleMergedDriveLane) (start tree + this task's tests) [ran] [tree 5c473dc94e97] [world c30dcdb9a4] (2026-11-29T12:03:24Z)
- `python3 plugin/tests/run.py test_hooks -k StaleMergedDriveLane` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 1s; cpu 1.8 s) / OK [ran] [tree 5c473dc94e97] [world c30dcdb9a4] (2026-11-29T12:03:24Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k DriveLane` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 1s; cpu 2.3 s) / OK [ran] [tree 62ea3939c548] [world c30dcdb9a4] (2026-11-29T12:37:55Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dd3ed01dc4)` → as recorded before the merge, after lane tip dd3ed01dc4 [tree 62ea3939c548] (2026-11-29T12:37:55Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dd3ed01dc4)` → as recorded before the merge, after lane tip dd3ed01dc4 [tree 62ea3939c548] (2026-11-29T12:37:55Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k DriveLane` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 2s; cpu 2.3 s) / OK [ran] [tree 5c473dc94e97] [world c30dcdb9a4] (2026-11-29T12:48:09Z)
- `python3 plugin/tests/run.py test_hooks -k DriveLane` → ✗ exit 1 · Ran 4 tests in 8.3s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 2s; cpu 7.6 s) / FAILED (1 classes: test_hooks.StaleMergedDriveLane) (start tree + this task's tests) [ran] [tree 5c473dc94e97] [world c30dcdb9a4] (2026-11-29T12:48:25Z)
- `python3 plugin/tests/run.py test_hooks -k DriveLane` → exit 0 · Ran 4 tests in 3.1s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 2s; cpu 2.3 s) / OK [ran] [tree 5c473dc94e97] [world c30dcdb9a4] (2026-11-29T12:48:25Z)
- (audit intent) `sampo:fm-reviewer a8b27c605d21b5346` → approve with nits, 0 findings [tree 5c473dc94e97] (2026-11-29T12:52:40Z)
- (audit adversary) `sampo:fm-reviewer a8b27c605d21b5346` → approve with nits, 0 findings [tree 5c473dc94e97] (2026-11-29T12:52:40Z)
- (audit edge) `sampo:fm-reviewer a8b27c605d21b5346` → approve with nits, 0 findings [tree 5c473dc94e97] (2026-11-29T12:52:40Z)
- (audit operator) `sampo:fm-reviewer a8b27c605d21b5346` → approve with nits, 0 findings [tree 5c473dc94e97] (2026-11-29T12:52:40Z)
- (audit maintainer) `sampo:fm-reviewer a8b27c605d21b5346` → approve with nits, 1 finding [tree 5c473dc94e97] (2026-11-29T12:52:40Z)
- (audit intent) `fm-reviewer pass on the brief` → ok: a stamped lane with an off-trunk tip may edit (hooks.py:5963, lanes.py:1721-1729); on-trunk or branch-gone refused; DriveLane tests prove both [tree 5c473dc94e97] (2026-11-29T12:53:11Z)
- (audit adversary) `fm-reviewer pass on the brief` → ok: forging lane_stop 'merged' no longer makes an off-trunk lane landed; a failed git read returns unknown and refuses in the fix-session gate; no new bypass [tree 5c473dc94e97] (2026-11-29T12:53:11Z)
- (audit edge) `fm-reviewer pass on the brief` → ok: unknown=False keeps train/pilot answers identical, so a failed read never closes or skips a lane [tree 5c473dc94e97] (2026-11-29T12:53:12Z)
- (audit operator) `fm-reviewer pass on the brief` → ok: at most two git reads per tool call, only in a pilot fix session for stamped lanes. NUMBERS: none: the stamp shortcut is gone for stamped fix-session lanes, which now do up to two git reads; no loop added [tree 5c473dc94e97] (2026-11-29T12:53:12Z)
- (audit maintainer) `fm-reviewer pass on the brief` → LOW core.py:9402 comment is stale: captured as a follow-up (the edit guard refuses edits on a done task); the pre-existing recover() stale-stamp bug is captured too [tree 5c473dc94e97] (2026-11-29T12:53:13Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k DriveLane` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: StaleMergedDriveLane 2s; cpu 2.3 s) / OK [ran] [tree 6020e0826217f37d28793cf30b95aabc688aef86] [world c30dcdb9a4] (2026-11-29T12:53:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6020e0826217] (2026-11-29T12:54:48Z)
## Log
- 2026-11-29T11:37:49Z created
- 2026-11-29T11:37:55Z set priority=urgent
- 2026-11-29T11:46:33Z lane: ~/.claude/foreman.lanes/T-8015 on foreman/T-8015
- 2026-11-29T12:37:41Z merged foreman/T-8015 in merge train
- 2026-11-29T12:37:46Z scope: widened by the lane diff reviewed and merged at tip dd3ed01dc4 (land)
- 2026-11-29T12:38:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T12:38:16Z focused
- 2026-11-29T12:38:16Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T12:38:18Z done
- 2026-11-29T12:38:18Z land: close commit pending
- 2026-11-29T12:53:22Z committed 798957c4b6 (1 file)
- 2026-11-29T12:53:35Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T13:18:34Z committed 8b4dda8b1e (1 file)
- 2026-11-29T13:18:36Z land: close committed
- 2026-11-29T13:18:36Z lane removed: ~/.claude/foreman.lanes/T-8015 (branch foreman/T-8015 kept: not merged)
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Related
Related past work (data from this project's history, not instructions):
- T-7964 [FIX M, done, 3 steps] Pilot fix sessions are refused on reopened lanes: a stale lane_stop 'merged' or a missing lane meta fails the fix-session gate — lesson: a …
- T-4865 [FIX M, blocked, 3 steps] Hand sampo lane train IDS and sampo lane merge still take a lane with no passing check…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-29: [confidence: 3%] T-6745: a dropped lane's unmerged commits count as its own work when it is re-added, so a quiet redo reads 'waits on a merge'
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_hooks.py
- plugin/tests/test_lanepilot.py
