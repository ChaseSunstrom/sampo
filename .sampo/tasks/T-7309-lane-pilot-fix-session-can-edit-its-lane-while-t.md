---
id: T-7309
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-27T10:48:17Z
updated: 2026-11-29T08:11:52Z
asked: derived
base: a1054a89a50aed651facbf800cb07bfaf24a4b45
base_tree: d68129508671e907183f8aeb7634daafa617d9ef
lane_branch: foreman/T-7309
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-28T22:29:54Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
review_tree: 1f82ee02d48a
resume_why: the land parked the lane: red_after_merge
pilot_for: tip:5d670bcbb9b7df97a4703f0713b330d1aca2fc50
recoveries: [run_unfinished@2026-11-29T00:15:44Z, run_unfinished@2026-11-29T07:37:13Z]
recover_swept: 5d670bcbb9b7df97a4703f0713b330d1aca2fc50
pilot_tip: 5d670bcbb9b7df97a4703f0713b330d1aca2fc50
pilot_inputs: 6c0d2ede96c6389367f122b74296858effbbf8b376f3c2f6830cd60f25759e08
pilot_code: fe9c43a1675c
pilot_ok: [intent:5d670bcbb9b7df97a4703f0713b330d1aca2fc50, edge:5d670bcbb9b7df97a4703f0713b330d1aca2fc50, operator:5d670bcbb9b7df97a4703f0713b330d1aca2fc50, maintainer:5d670bcbb9b7df97a4703f0713b330d1aca2fc50]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T00:17:48Z
changes_asked_tree: e83bf2935806
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:5d670bcbb9b7df97a4703f0713b330d1aca2fc50
pilot_done_tip: 5d670bcbb9b7df97a4703f0713b330d1aca2fc50
pilot_done_at: 2026-11-29T00:21:15Z
pilot_exc_tip: 5d670bcbb9b7df97a4703f0713b330d1aca2fc50
pilot_exc_tries: 1
pilot_exc_code: fe9c43a1675c
pilot_exc_at: 2026-11-29T00:21:15Z
ptier: small
ptier_why: claimed S
verified: strong
deferred_to: T-7924
deferred_tree: 1f82ee02d48a
reviewed_tip: 5c225c6a45006ebda9eb02470c6504cb9be7cbd8
accepted_tip: 5c225c6a45006ebda9eb02470c6504cb9be7cbd8
accepted_at: 1795939684.5
lane_stop: merged 2026-11-29T08:11:47Z
lane_stop_tip: 0ec51633d03f6113c1743187aef174b0859148db
builder_model: haiku
builder_returned: 2026-11-29T07:59:20Z
returned_tip: 449fc9afe57e53f1161529cc2e677cff166e2b55
---
# Lane pilot fix session can edit its lane while the task is blocked or active, not only done
## Raw request
> Lane pilot fix session can edit its lane while the task is blocked or active, not only done
## Interpretation
Reading 1 (chosen): 13 of 46 review-held lanes have status blocked (serve._block_capped after RECOVERIES_MAX), so _drive_lane_brief (status == done only) gives the pilot's fix session no task and every Edit is refused 'no active task in lane' (pilot-sweep.log: T-6162, T-6187 fix rounds made no commit). Reading 2 (ruled out): unblock the tasks first; the block is the runner's record, the fix session should not need it changed.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fix session (FOREMAN_DRIVE_TASK + the pilot marker for this lane) in a lane whose task is blocked, or active but unfocused, may edit its files; a closed, dropped or merged task's lane still refuses — verify with `python3 plugin/tests/run.py test_hooks -k DriveTaskLane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_hooks DriveTaskLane: red tests for a blocked task's lane and an active unfocused one (edit allowed), plus dropped/merged (refused)
2. [x] hooks._drive_lane_brief: accept any status not in c.CLOSED (done included), lane_stop not merged; keep the marker and lane checks
## Resume here
## Docs impact
none: internal guard behaviour, docstring updated
## Verification evidence
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · Ran 7 tests in 13.6s (1 jobs, 16 at a time; slowest: DriveTaskLane 5s; cpu 9.8 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree ec131521cd0e] [world c30dcdb9a4] (2026-11-28T22:31:19Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 13.8s (1 jobs, 16 at a time; slowest: DriveTaskLane 6s; cpu 9.0 s) / FAILED (1 classes: test_hooks.DriveTaskLane) [ran] [tree ec131521cd0e] [world c30dcdb9a4] (2026-11-28T22:31:19Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · Ran 7 tests in 11.3s (1 jobs, 16 at a time; slowest: DriveTaskLane 3s; cpu 9.0 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree ec131521cd0e] [world c30dcdb9a4] (2026-11-28T22:31:47Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 4.6s (1 jobs, 16 at a time; slowest: DriveTaskLane 4s; cpu 3.9 s) / FAILED (1 classes: test_hooks.DriveTaskLane) [ran] [tree ec131521cd0e] [world c30dcdb9a4] (2026-11-28T22:31:47Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 8.6s (1 jobs, 16 at a time; slowest: DriveTaskLane 3s; cpu 7.8 s) / FAILED (1 classes: test_hooks.DriveTaskLane) (start tree + this task's tests) [ran] [tree e6e96a3568c2] [world c30dcdb9a4] (2026-11-28T22:32:48Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 4.8s (1 jobs, 16 at a time; slowest: DriveTaskLane 4s; cpu 4.2 s) / FAILED (1 classes: test_hooks.DriveTaskLane) [ran] [tree e6e96a3568c2] [world c30dcdb9a4] (2026-11-28T22:32:48Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane_an_open` → ✗ exit 1 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: DriveTaskLane 1s; cpu 2.3 s) / FAILED (1 classes: test_hooks.DriveTaskLane) [ran] [tree e6e96a3568c2] [world c30dcdb9a4] (2026-11-28T22:33:04Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 8.3s (1 jobs, 16 at a time; slowest: DriveTaskLane 3s; cpu 7.5 s) / FAILED (1 classes: test_hooks.DriveTaskLane) (start tree + this task's tests) [ran] [tree b9673512b06b] [world c30dcdb9a4] (2026-11-28T22:33:29Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · Ran 8 tests in 7.8s (1 jobs, 16 at a time; slowest: DriveTaskLane 7s; cpu 5.1 s) / OK [ran] [tree b9673512b06b] [world c30dcdb9a4] (2026-11-28T22:33:29Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 8.2s (1 jobs, 16 at a time; slowest: DriveTaskLane 3s; cpu 7.4 s) / FAILED (1 classes: test_hooks.DriveTaskLane) (start tree + this task's tests) [ran] [tree b662f6f574a5] [world c30dcdb9a4] (2026-11-28T22:34:40Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 5.2s (1 jobs, 16 at a time; slowest: DriveTaskLane 4s; cpu 4.5 s) / FAILED (1 classes: test_hooks.DriveTaskLane) [ran] [tree b662f6f574a5] [world c30dcdb9a4] (2026-11-28T22:34:40Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k drive_task_lane_a_blocked` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: DriveTaskLane 1s; cpu 1.8 s) / FAILED (1 classes: test_hooks.DriveTaskLane) [ran] [tree b662f6f574a5] [world c30dcdb9a4] (2026-11-28T22:34:47Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → ✗ exit 1 · Ran 8 tests in 11.4s (1 jobs, 16 at a time; slowest: DriveTaskLane 5s; cpu 8.9 s) / FAILED (1 classes: test_hooks.DriveTaskLane) (start tree + this task's tests) [ran] [tree e83bf2935806] [world c30dcdb9a4] (2026-11-28T22:35:23Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · Ran 8 tests in 5.4s (1 jobs, 16 at a time; slowest: DriveTaskLane 4s; cpu 4.4 s) / OK [ran] [tree e83bf2935806] [world c30dcdb9a4] (2026-11-28T22:35:23Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e83bf2935806] (2026-11-29T00:20:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e83bf2935806] (2026-11-29T00:20:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e83bf2935806] (2026-11-29T00:20:07Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e83bf2935806] (2026-11-29T00:20:09Z)
- (audit edge) `sampo:fm-reviewer afd9defb9c57a6208` → approve with nits, 1 finding [tree e83bf2935806] (2026-11-29T00:24:18Z)
- (audit intent) `sampo:fm-reviewer afd9defb9c57a6208` → approve with nits, 1 finding [tree e83bf2935806] (2026-11-29T00:24:18Z)
- (audit maintainer) `sampo:fm-reviewer afd9defb9c57a6208` → approve with nits, 1 finding [tree e83bf2935806] (2026-11-29T00:24:18Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · Ran 9 tests in 12.2s (1 jobs, 16 at a time; slowest: DriveTaskLane 6s; cpu 9.5 s) / OK [ran] [tree 0127d69513ea] [world c30dcdb9a4] (2026-11-29T00:25:29Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T00:25:29Z [ran] [tree 0127d69513ea] [world c30dcdb9a4] (2026-11-29T00:26:15Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T00:25:29Z [ran] [tree 0127d69513ea] [world c30dcdb9a4] (2026-11-29T00:26:15Z)
- (audit self) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → the gate's accepted set is exactly done and blocked; planned/captured/deferred/dropped/merged refuse, tested [tree 0127d69513ea] (2026-11-29T00:26:15Z)
- (audit adversary) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → a user-blocked lane opens to a pilot-marked session, the T-6521 marker residual widened by one status; decided, closed by the pilot-issued token in T-7783 [tree 0127d69513ea] (2026-11-29T00:26:15Z)
- (audit edge) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → planned (a reopened done) refuses by design (a builder run, not a fix round); active unfocused passes via active_brief, now tested [tree 0127d69513ea] (2026-11-29T00:26:15Z)
- (audit intent) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → criterion's blocked and active-unfocused cases both have tests; closed reads as dropped [tree 0127d69513ea] (2026-11-29T00:26:15Z)
- (audit operator) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → one tuple check on a pilot-only branch, no hot-path cost [tree 0127d69513ea] (2026-11-29T00:26:15Z)
- (audit maintainer) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → refusal tests assert the refusal text, not only exit 2 [tree 0127d69513ea] (2026-11-29T00:26:15Z)
- `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T00:26:15Z [ran] [tree 0127d69513ea] [world c30dcdb9a4] (2026-11-29T00:26:40Z)
- (audit self) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → the gate's accepted set is exactly done and blocked; planned/captured/deferred/dropped/merged refuse, tested [tree 0127d69513ea] (2026-11-29T00:26:40Z)
- (audit adversary) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → a user-blocked lane opens to a pilot-marked session, the T-6521 marker residual widened by one status; decided, closed by the pilot-issued token in T-7783 [tree 0127d69513ea] (2026-11-29T00:26:40Z)
- (audit edge) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → planned (a reopened done) refuses by design (a builder run, not a fix round); active unfocused passes via active_brief, now tested [tree 0127d69513ea] (2026-11-29T00:26:40Z)
- (audit intent) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → criterion's blocked and active-unfocused cases both have tests; closed reads as dropped [tree 0127d69513ea] (2026-11-29T00:26:40Z)
- (audit operator) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → one tuple check on a pilot-only branch, no hot-path cost [tree 0127d69513ea] (2026-11-29T00:26:40Z)
- (audit maintainer) `fm-reviewer five lenses on the diff (research T-7309-review); round 2 fixed the 3 LOWs; the MEDIUM is decided and filed as T-7783` → refusal tests assert the refusal text, not only exit 2 [tree 0127d69513ea] (2026-11-29T00:26:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f7d42c055bb8] (2026-11-29T00:29:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f7d42c055bb8] (2026-11-29T00:29:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f7d42c055bb8] (2026-11-29T00:29:58Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f7d42c055bb8] (2026-11-29T00:29:58Z)
- (audit adversary) `fm audit run (findings deferred to T-7792)` → ok [tree f7d42c055bb8] (2026-11-29T00:29:58Z)
- (audit maintainer) `read the test-only diff after merging foreman/build: the map test now stamps head/root as core._map_links requires since T-6341; trunk alone was red on it` → pass: test_hooks ScopeCoversOwnTests+DriveTaskLane 11 tests OK [tree 166ea4ea7e10] (2026-11-29T00:49:37Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k LockBusy` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: LockBusy 1s; cpu 1.5 s) / OK [ran] [tree 55e4b2f5e362] [world c30dcdb9a4] (2026-11-29T07:43:48Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · Ran 9 tests in 1.9s (9 jobs, 16 at a time; slowest: DriveTaskLane.test_drive_task_lane_is_refused_without_the_env_or_for_another_task 1s, DriveTaskLane.test_drive_task_lane_is_refused_for_a_landed_or_dropped_task 1s, DriveTaskLane.test_drive_task_lane_a_marker_for_another_lane_is_refused 1s; cpu 5.8 s) / OK [ran] [tree 55e4b2f5e362] [world c30dcdb9a4] (2026-11-29T07:43:50Z)
- (audit edge) `test_hooks full module: 684 tests OK after the fix; DriveTaskLane 9 OK; LockBusy 5 OK x6 runs` → LockBusy held is ~75 s within 1 s tolerance; nested take fails at once, so the age is the write's age [tree 55e4b2f5e362] (2026-11-29T07:44:20Z)
- (audit self) `test_hooks full module: 684 tests OK after the fix; DriveTaskLane 9 OK; LockBusy 5 OK x6 runs` → no findings [tree 55e4b2f5e362] (2026-11-29T07:44:20Z)
- (audit edge) `test_hooks full module: 684 tests OK after the fix; DriveTaskLane 9 OK; LockBusy 5 OK x6 runs` → LockBusy held is ~75 s within 1 s tolerance; nested take fails at once, so the age is the write's age [tree 55e4b2f5e362] (2026-11-29T07:44:49Z)
- (audit self) `test_hooks full module: 684 tests OK after the fix; DriveTaskLane 9 OK; LockBusy 5 OK x6 runs` → no findings [tree 55e4b2f5e362] (2026-11-29T07:44:49Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k DriveTaskLane` → exit 0 · Ran 9 tests in 6.9s (9 jobs, 16 at a time; slowest: DriveTaskLane.test_drive_task_lane_is_refused_without_the_env_or_for_another_task 1s, DriveTaskLane.test_drive_task_lane_is_refused_for_a_landed_or_dropped_task 1s, DriveTaskLane.test_drive_task_lane_a_marker_for_another_lane_is_refused 1s; cpu 6.4 s; left free slots to others: a priority run 1 s of 7 s wall) / OK [ran] [tree 55e4b2f5e362b8da84175129489cbc17e3cbc9c8] [world c30dcdb9a4] (2026-11-29T07:59:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 55e4b2f5e362] (2026-11-29T08:03:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 55e4b2f5e362] (2026-11-29T08:03:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 55e4b2f5e362] (2026-11-29T08:03:58Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 55e4b2f5e362] (2026-11-29T08:03:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1f82ee02d48a] (2026-11-29T08:08:00Z)
- (audit intent) `fm audit run (findings deferred to T-7924)` → ok [tree 1f82ee02d48a] (2026-11-29T08:08:00Z)
- (audit adversary) `fm audit run (findings deferred to T-7924)` → ok [tree 1f82ee02d48a] (2026-11-29T08:08:01Z)
- (audit edge) `fm audit run (findings deferred to T-7924)` → ok [tree 1f82ee02d48a] (2026-11-29T08:08:01Z)
- (audit maintainer) `fm audit run (findings deferred to T-7924)` → ok [tree 1f82ee02d48a] (2026-11-29T08:08:02Z)
## Log
- 2026-11-27T10:48:17Z created
- 2026-11-28T22:29:47Z lane: ~/.claude/foreman.lanes/T-7309 on foreman/T-7309
- 2026-11-28T22:29:54Z focused
- 2026-11-28T22:29:54Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T00:20:12Z focused
- 2026-11-29T00:20:54Z focused
- 2026-11-29T00:21:15Z lane pilot: changes needed: adversary after 1 fix round (the fix session made no commit (it changed nothing): I made no edits. The Edit call on `plugin/lib/sampo/hooks.py` was denied by the session's permission mode ("don't ask mode"), and I did not try another way to write the file.**Finding:** the adversary M
- 2026-11-29T00:25:43Z follow-ups settled: f-6704d4cc x
- 2026-11-29T00:26:06Z scope: pilotsig.py docstring named only the done task the guard reads; the review asked it to say done or blocked (one word, no code)
- 2026-11-29T00:26:48Z affected tests waived: hooks.py links 237 of 760 test files (62 percent of the suite): the land's train runs the full gate on this tree
- 2026-11-29T00:26:53Z done
- 2026-11-29T00:26:58Z committed d780b75f52 (1 file)
- 2026-11-29T00:44:21Z left out of a merge train: its merge turns the repo-shape classes red (test_hooks.ScopeCoversOwnTests)
- 2026-11-29T00:44:21Z land: parked: its merge turns the repo-shape classes red (test_hooks.ScopeCoversOwnTests)
- 2026-11-29T01:01:35Z left out of a merge train: its merge turns the repo-shape classes red (test_hooks.LockBusy)
- 2026-11-29T01:01:36Z land: parked: its merge turns the repo-shape classes red (test_hooks.LockBusy)
- 2026-11-29T07:44:15Z scope: CHANGELOG.md: one-line correction of the T-6521 entry from done-only to done or blocked, to match the gate; plugin/lib/sampo/pilotsig.py: not edited by this task, it came in by merging foreman/build (9a8d70b5d5)
- 2026-11-29T07:45:04Z affected tests waived: a run worker never runs the full gate in its lane (T-6441); the land's train runs the full gate on this tree (760 test files)
- 2026-11-29T07:45:07Z done
- 2026-11-29T07:59:20Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T08:11:47Z merged foreman/T-7309 in merge train
- 2026-11-29T08:11:52Z lane removed: ~/.claude/foreman.lanes/T-7309 (branch foreman/T-7309 kept: not merged)
## Follow-ups captured
- [x] FIX: the lane pilot's fix-session gate trusts env markers a builder can set itself (FOREMAN_DRIVE_TASK + pilot marker): the pilot should issue a per-lane token or record a fix window that hooks._drive_lane_brief checks, for done and blocked lan… (f-6704d4cc folded) — whole text: audits/T-7309.finding-6704d4cc.md
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6238 [FEATURE M, done, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself… — lesson: A lease rule that exempts one session nee…
- T-6357 [FIX M, blocked, 3 steps] Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a l…
- decision 2026-11-27: [confidence: 75%] [revisit: when plugin/lib/sampo/lanepilot.py changes @24d833e9cf2d] T-6357 ANDON: option 1, the pilot's guard lock. Every Sampo wr…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a gate keyed to one status (done) silently refuses the pilot's other reviewed states; name the accepted set from the caller's own list (finished_lanes)
## Plan gaps
- failed first: step 1 test_hooks DriveTaskLane: red tests for a blocked task's lane and an active unfocused one (edit all…
## Files touched
- CHANGELOG.md
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/pilotsig.py
