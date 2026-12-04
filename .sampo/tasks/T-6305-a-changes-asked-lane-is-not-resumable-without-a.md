---
id: T-6305
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T07:36:12Z
updated: 2026-11-26T22:16:54Z
asked: derived
builder_model: haiku
base: e4a5936906e5f5d62f9bac1385de2f61f079a94a
base_tree: 1edc9dd67a7620954fc6b93b0cbe4a7bf05f4d57
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-25T09:45:05Z
plan0_scope: []
pilot_for: 2026-11-26T20:48:08Z
review_tree: 7e10fdb36aaa
pilot_tip: cb6bc5603109b1f734dabed9ea9f94d8aaf8e335
pilot_code: 59c37cd13d77
pilot_ok: [adversary:cb6bc5603109b1f734dabed9ea9f94d8aaf8e335, edge:cb6bc5603109b1f734dabed9ea9f94d8aaf8e335]
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T03:47:33Z
changes_asked_tree: 66b75316d64d
pilot_done_for: 2026-11-26T20:48:08Z
pilot_done_tip: 11b657a747f2e3c20ad1f30a2498e3bd74861d4f
pilot_outcome: accepted
deferred_to: T-6954
deferred_tree: 7e10fdb36aaa
ptier: normal
ptier_why: claimed M; 10 files; 546 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, 3 left out
lane_stop_tip: fc2ec986cbd928ec1660832084d554bf66d982ec
recoveries: [red_after_merge@2026-11-26T20:38:05Z]
builder_returned: 2026-11-26T20:48:08Z
reviewed_tip: 11b657a747f2e3c20ad1f30a2498e3bd74861d4f
accepted_tip: 11b657a747f2e3c20ad1f30a2498e3bd74861d4f
accepted_at: 1795729130.8
lane_stop: merged 2026-11-26T22:16:05Z
verified: strong
unproven: [meaning, red]
---
# A changes_asked lane is not resumable without a hand --force when the pilot's own…
## Raw request
> FIX: a changes_asked lane is not resumable without a hand --force when the pilot's own headless fix round committed after the builder returned (2026-11-25: resume says 'builder alive', recover says 'lane changed since'); and sampo lane fixes said 'no review findings after its builder's last return' for a lane whose 8 pilot lens findings sat in the ledger since 2026-11-23, so it sat undriven two days. A pilot fix commit counts as the pilot's, findings after the last builder return or pilot fix are listed, and a changes_asked lane older than an hour with no builder is resumed by the sweep. Also: capture folds a finding into the first task id its text names, even when that task is only the example.
## Interpretation
After a pilot ends a lane changes_asked, sampo lane resume refuses it ('isn't known to be stopped', lanes.py:2343) and recover refuses it ('has no stop cause: its builder returned, but the lane changed since', lanes.py:1922), because the pilot's own fix-round commit came after the builder's return. Every changes_asked lane then needs a hand --force (2026-11-25: T-6303, T-5716, T-6158). Reading: a changes_asked outcome whose pilot holds nothing in the lane (not _pilot_has) is itself a stop cause, and commits made by the pilot's ended fix sessions do not count as 'the lane changed since'. Ruled out: letting resume skip the check whenever a pilot ever ran (a resumed live builder would lose its worktree).
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose pilot ended changes_asked, with only the pilot's fix commits after the builder's return and no pilot running, is resumed and recovered without --force, and a lane with any other commit or file after the return is still refused — verify with `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop`
## Non-goals
## Approach (options → choice → why)
1) A stop cause 'changes_asked' in STOP_CAUSES: the lane's last pilot_done is changes_asked, the pilot holds nothing (_pilot_has false), and every commit after the builder's return is a pilot fix-round commit (recorded in the pilot's ledger events) with no file newer than the last of them. stopped() and recover() read it, so resume and recover need no --force. Likely outcome: no hand --force for a changes_asked lane; a live resumed builder still blocks. 2) Do less: the pilot records its fix commit time as the builder-return time. Fails if: the return stamp is read for other things (pilot_done ordering, the turn-waste ledger), which would now be wrong. 3) resume --force by default from sampo next's relay line. Fails if: it hides a real live builder, the risk the check exists for. 4) Use what exists: STOP_CAUSES and stop_causes (lanes.py), _builder_returned and _returned_quiet, _pilot_has, the pilot_done ledger event and its outcome. Likely outcome: one new cause and one commit filter, no new mechanism. Choice: 1 built on 4 (80%). Risks and rollback: a pilot commit misattributed lets resume remove a worktree a builder uses (guard: the fix-round commit shas come from the pilot's own ledger, not from commit messages); rollback: remove the cause, the old refusal returns.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ChangesAskedStop red on trunk (resume and recover both refuse the changes_asked lane)
2. [x] stop cause changes_asked in STOP_CAUSES, read by stopped() and recover(); fix-round commit shas from the pilot's ledger events filtered out of 'changed since'; docs/map line
## Resume here
<!-- auto -->
- 2026-11-26T20:46:17Z step 1/2: test-first: ChangesAskedStop red on trunk (resume and recover both refuse the changes_asked lane)
- git: worktree-agent-a64c61fec42f4ea5e; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/pilotsig.py, plugin/tests/test_builder_mark.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/triggers.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py
## Docs impact
none: the change is in lane recovery code and its stop-cause text; no doc describes the changes_asked resume path
## Verification evidence
- (step 1) `echo baseline` → exit 0 · baseline [ran] [tree 671816d2f270] [world c30dcdb9a4] (2026-11-25T09:45:30Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → ✗ exit 1 · Ran 4 tests in 8.0s (1 jobs, 16 at a time; slowest: ChangesAskedStop 1s; cpu 5.5 s) / FAILED (1 classes: test_lanes.ChangesAskedStop) [ran] [tree e9ba2eb841be] [world c30dcdb9a4] (2026-11-25T09:49:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → ✗ exit 1 · Ran 5 tests in 5.7s (1 jobs, 16 at a time; slowest: ChangesAskedStop 2s; cpu 2.5 s) / FAILED (1 classes: test_lanes.ChangesAskedStop) [ran] [tree e526fff9c350] [world c30dcdb9a4] (2026-11-25T09:52:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 5 tests in 5.1s (1 jobs, 16 at a time; slowest: ChangesAskedStop 3s; cpu 2.5 s) / OK [ran] [tree 3a14f683a167] [world c30dcdb9a4] (2026-11-25T09:52:36Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 5 tests in 3.2s (1 jobs, 16 at a time; slowest: ChangesAskedStop 2s; cpu 2.3 s) / OK [ran] [tree 3a14f683a167] [world c30dcdb9a4] (2026-11-25T09:58:42Z)
- `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → ✗ exit 1 · Ran 5 tests in 9.4s (1 jobs, 16 at a time; slowest: ChangesAskedStop 1s; cpu 6.8 s) / FAILED (1 classes: test_lanes.ChangesAskedStop) (start tree + this task's tests) [ran] [tree 3a14f683a167] [world c30dcdb9a4] (2026-11-25T09:59:27Z)
- `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 5 tests in 3.3s (1 jobs, 16 at a time; slowest: ChangesAskedStop 2s; cpu 2.5 s) / OK [ran] [tree 3a14f683a167] [world c30dcdb9a4] (2026-11-25T09:59:27Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → ✗ exit 1 · Ran 11 tests in 7.7s (1 jobs, 16 at a time; slowest: ChangesAskedStop 3s; cpu 7.0 s) / FAILED (1 classes: test_lanes.ChangesAskedStop) [ran] [tree e7687c0da034] [world c30dcdb9a4] (2026-11-25T10:37:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → ✗ exit 1 · Ran 11 tests in 4.1s (1 jobs, 16 at a time; slowest: ChangesAskedStop 3s; cpu 3.2 s) / FAILED (1 classes: test_lanes.ChangesAskedStop) [ran] [tree e7687c0da034] [world c30dcdb9a4] (2026-11-25T10:38:08Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 11 tests in 4.8s (1 jobs, 16 at a time; slowest: ChangesAskedStop 3s; cpu 3.8 s) / OK [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:40:34Z)
- (step 3) `python3 plugin/tests/run.py test_builder_mark -k returned_tip` → ✗ exit 1 · run.py: no test matches test_builder_mark with -k returned_tip [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:40:40Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot_fix -k pilot_commit_event_names` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: Hardened 2s; cpu 3.0 s) / OK [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:40:45Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k lane_fixes` → exit 0 · Ran 5 tests in 4.0s (5 jobs, 16 at a time; slowest: Lanes.test_lane_fixes_lists_only_the_findings_after_a_return_with_no_subagent_row 2s, Lanes.test_lane_fixes_without_a_builder_or_findings_says_so 1s, Lanes.test_lane_fixes_names_builder 0s; cpu 3.1 s) / OK [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:40:50Z)
- (step 3) `python3 plugin/tests/run.py test_builder_mark -k lane_tip` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BuilderMark 0s; cpu 1.3 s) / OK [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:40:57Z)
- (step 6) `python3 plugin/tests/run.py test_lanepilot_fix` → ✗ exit 1 · Ran 142 tests in 28.2s (120 jobs, 16 at a time; slowest: Hardened 5s, LoopExits 4s, Rereview 4s; cpu 148.0 s; waited 12 s of 28 s wall for a slot (42%), 50 s summed over jobs) / FAILED (1 classes: test_lanepilot_fix.Round6.test_a_signature_check_runs_no_program_in_a_lane_read) [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:41:30Z)
- (step 7) `python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 7 tests in 12.3s (1 jobs, 16 at a time; slowest: BuilderMark 3s; cpu 9.9 s) / OK [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:41:52Z)
- (step 8) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 688 tests in 47.9s (460 jobs, 16 at a time; slowest: BuilderChores 14s, RedFirst 10s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 358.5 s; waited 29 s of 48 s wall for a slot (61%), 30 s summed over jobs) / FAILED (2 classes: test_lanes.RedFirst, test_lanes.LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it) [ran] [tree 1b27c40903ca] [world c30dcdb9a4] (2026-11-25T10:42:42Z)
- (step 9) `python3 plugin/tests/run.py test_lanes -k every_stop_cause` → ✗ exit 1 · Ran 1 tests in 4.4s (1 jobs, 16 at a time; slowest: LaneRecovery 3s; cpu 2.1 s) / FAILED (1 classes: test_lanes.LaneRecovery) [ran] [tree 0c218f9ca6cd] [world c30dcdb9a4] (2026-11-25T10:43:23Z)
- (step 10) `python3 plugin/tests/run.py test_lanes -k every_stop_cause` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: LaneRecovery 3s; cpu 2.4 s) / OK [ran] [tree 72aacb59f8ea] [world c30dcdb9a4] (2026-11-25T10:43:37Z)
- (step 11) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 153 tests in 18.1s (46 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 2s; cpu 34.5 s) / OK [ran] [tree 72aacb59f8ea] [world c30dcdb9a4] (2026-11-25T10:43:58Z)
- (step 12) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.8 s) / OK [ran] [tree 72aacb59f8ea] [world c30dcdb9a4] (2026-11-25T10:44:01Z)
- `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → ✗ exit 1 · Ran 11 tests in 10.6s (1 jobs, 16 at a time; slowest: ChangesAskedStop 2s; cpu 7.4 s) / FAILED (1 classes: test_lanes.ChangesAskedStop) (start tree + this task's tests) [ran] [tree 72aacb59f8ea] [world c30dcdb9a4] (2026-11-25T10:44:36Z)
- `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 11 tests in 4.0s (1 jobs, 16 at a time; slowest: ChangesAskedStop 3s; cpu 3.3 s) / OK [ran] [tree 72aacb59f8ea] [world c30dcdb9a4] (2026-11-25T10:44:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 72aacb59f8ea] (2026-11-25T10:52:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 72aacb59f8ea] (2026-11-25T10:52:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 536b4c039636] (2026-11-25T11:00:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 536b4c039636] (2026-11-25T11:00:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 536b4c039636] (2026-11-25T11:00:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 536b4c039636] (2026-11-25T21:13:51Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a6073844a102] (2026-11-25T21:21:30Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree a6073844a102] (2026-11-25T22:09:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b2b1eac60cd5] (2026-11-25T22:18:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b2b1eac60cd5] (2026-11-26T03:45:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 66b75316d64d] (2026-11-26T03:52:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 66b75316d64d] (2026-11-26T03:52:57Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 66b75316d64d] (2026-11-26T04:25:34Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 66b75316d64d] (2026-11-26T04:25:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 741aa97b8e26] (2026-11-26T04:33:24Z)
- (audit intent) `fm audit run (findings deferred to T-6899)` → ok [tree 741aa97b8e26] (2026-11-26T04:33:24Z)
- (audit adversary) `fm audit run (findings deferred to T-6899)` → ok [tree 741aa97b8e26] (2026-11-26T04:33:25Z)
- (audit operator) `fm audit run (findings deferred to T-6899)` → ok [tree 741aa97b8e26] (2026-11-26T04:33:25Z)
- (audit maintainer) `fm audit run (findings deferred to T-6899)` → ok [tree 741aa97b8e26] (2026-11-26T04:33:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 17 tests in 9.3s (1 jobs, 16 at a time; slowest: ChangesAskedStop 4s; cpu 8.1 s) / OK [ran] [tree babbba584de9] [world c30dcdb9a4] (2026-11-26T20:39:12Z)
- `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → ✗ exit 1 · Ran 17 tests in 7.4s (1 jobs, 16 at a time; slowest: ChangesAskedStop 3s; cpu 6.9 s) / FAILED (1 classes: test_lanes.ChangesAskedStop) (start tree + this task's tests) [ran] [tree 54e2ce060d1c] [world c30dcdb9a4] (2026-11-26T20:46:02Z)
- `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 17 tests in 5.0s (1 jobs, 16 at a time; slowest: ChangesAskedStop 4s; cpu 4.2 s) / OK [ran] [tree 54e2ce060d1c] [world c30dcdb9a4] (2026-11-26T20:46:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 17 tests in 5.4s (1 jobs, 16 at a time; slowest: ChangesAskedStop 4s; cpu 4.4 s) / OK [ran] [tree 54e2ce060d1c] [world c30dcdb9a4] (2026-11-26T20:46:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 18 tests in 4.0s (1 jobs, 16 at a time; slowest: ChangesAskedStop 3s; cpu 3.5 s) / OK [ran] [tree e1b89255c8a2] [world c30dcdb9a4] (2026-11-26T20:47:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e1b89255c8a2] (2026-11-26T20:55:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7e10fdb36aaa] (2026-11-26T21:04:33Z)
- (audit intent) `fm audit run (findings deferred to T-6954)` → ok [tree 7e10fdb36aaa] (2026-11-26T21:04:34Z)
- (audit adversary) `fm audit run (findings deferred to T-6954)` → ok [tree 7e10fdb36aaa] (2026-11-26T21:04:34Z)
- (audit operator) `fm audit run (findings deferred to T-6954)` → ok [tree 7e10fdb36aaa] (2026-11-26T21:04:34Z)
- (audit maintainer) `fm audit run (findings deferred to T-6954)` → ok [tree 7e10fdb36aaa] (2026-11-26T21:04:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ChangesAskedStop` → exit 0 · Ran 21 tests in 7.0s (1 jobs, 16 at a time; slowest: ChangesAskedStop 6s; cpu 5.4 s) / OK [ran] [tree 1f1e5221b6cb] [world c30dcdb9a4] (2026-11-26T22:16:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11b657a74)` → as recorded before the merge, after lane tip 11b657a74 [tree 1f1e5221b6cb] (2026-11-26T22:16:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11b657a74)` → as recorded before the merge, after lane tip 11b657a74 [tree 1f1e5221b6cb] (2026-11-26T22:16:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11b657a74)` → as recorded before the merge, after lane tip 11b657a74 [tree 1f1e5221b6cb] (2026-11-26T22:16:24Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11b657a74)` → as recorded before the merge, after lane tip 11b657a74 [tree 1f1e5221b6cb] (2026-11-26T22:16:24Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11b657a74)` → as recorded before the merge, after lane tip 11b657a74 [tree 1f1e5221b6cb] (2026-11-26T22:16:24Z)
## Log
- 2026-11-25T07:36:12Z created
- 2026-11-25T07:56:20Z also: capture folds a finding into the first task id its text names even with --new (2026-11-25: twice into T-5716, once into T-5239)
- 2026-11-25T08:00:45Z capture folding: also folded by 'names a file in its scope' into an unrelated task (2026-11-25, T-4865); --new did not stop it
- 2026-11-25T08:13:34Z set tier=M
- 2026-11-25T09:43:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6305.builder.md
- 2026-11-25T09:45:05Z focused
- 2026-11-25T09:45:05Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-25T09:47:47Z focused
- 2026-11-25T10:00:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-25T10:06:16Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T10:29:39Z steer: round-3: judge the commits after the return by ancestry, not dates: record the lane tip at builder_returned (returned_tip) and treat every commit in returned_tip..HEAD that is not a recorded pilot_commit as builder or other work (no date skip, so a backdated commit still counts); record the pilot_commit sha from _commit_fix's own result, not a later tip read; add the hour-old changes_asked sweep (resume a lane with no builder whose findings are older than an hour) and make lane fixes list the findings after the last return or pilot fix. The capture fold for a single example task moves to T-6330 (out of scope here)
- 2026-11-25T10:31:14Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a20a14176a94c616d removed, work kept on worktree-agent-a20a14176a94c616d (forced: the pilot's review ended changes_asked after its fix round; the builder returned long ago (T-6305 class))
- 2026-11-25T10:31:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6305.builder.md
- 2026-11-25T10:31:30Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a96c5461954eb978c: its start point is now this checkout's (was 53eee3a7c); work done in the other is not in this diff
- 2026-11-25T10:31:30Z focused
- 2026-11-25T10:45:04Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-25T11:00:25Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T23:28:28Z lane pilot: reviewed at ce8c9d06f3d1, changes needed: waiting for the builder's next commit
- 2026-11-26T03:52:01Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T04:31:10Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T19:44:33Z land: parked: its union keeping both sides' added lines in plugin/lib/sampo/lanes.py fails the tests that file reaches: failing test_lanes.FoldFollowUp, test_pm_reopen.AncestorExitCodes
- 2026-11-26T20:38:05Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a96c5461954eb978c removed, work kept on worktree-agent-a96c5461954eb978c — recovery 1 of 2: red after merge
- 2026-11-26T20:38:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6305.builder.md
- 2026-11-26T20:38:31Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a64c61fec42f4ea5e: its start point is now this checkout's (was 15165cff5); work done in the other is not in this diff
- 2026-11-26T20:38:31Z focused
- 2026-11-26T20:38:37Z focused
- 2026-11-26T22:16:05Z merged worktree-agent-a64c61fec42f4ea5e in merge train
- 2026-11-26T22:16:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T22:16:41Z done
- 2026-11-26T22:16:41Z land: close commit pending
- 2026-11-26T22:16:52Z committed cd3811154 (1 file)
- 2026-11-26T22:16:53Z land: close committed
- 2026-11-26T22:16:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a64c61fec42f4ea5e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6104 [FIX M, done, 2 steps] Sampo lane recover counts a returned Claude builder as alive: record the agent's stop… — lesson: A process that stays alive after its agent…
- research T-2354-review: Verdict: changes needed.** I could not run anything (read-only), so these are from reading the code. [stale: plugin/lib/fmlanes.py, plugin/tests/…
- T-6226 [PERFORMANCE S, done, 2 steps] Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round… — lesson: A retry must spend itself before…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
## Close fields
CHANGELOG: A changes_asked lane resumes and recovers without --force when its only commits after the builder's return are the lane pilot's fix commits, and a pilot fix commit no longer restarts the finished-lane quiet clock (T-6305).
TITLE: Resume a changes_asked lane whose only later commits are the pilot's own fix commits (T-6305)
LESSON: A commit a machine made for the lane must be recorded as the machine's at the time it is made, so later reads can tell it apart from the builder's work.
NUMBERS: none: a correctness fix; no timing or count was measured
DOCS: none: the change is in lane recovery code and its stop-cause text; no doc describes the changes_asked resume path
WHY-NOT-CAUGHT: no test covered a pilot fix commit landing after builder_returned, so the lane stayed unresumable without --force until the next test run would have exposed it; ChangesAskedStop now covers it.
LENSES: cost: one ledger scan per finished_lanes walk group, plus one git status and one git log -n 200 per changes_asked lane per stop_causes call; error: any git failure returns False (fails closed); races: pilotsig.held is checked before resume without a lock, so a pilot starting in that gap is missed; test: test_a_changes_asked_lane_with_only_the_pilots_fix_commits_after_the_return_reads_changes_asked (red on the start tree); input: the pilot_commit sha comes from the ledger, and git output is read only as shas and timestamps.
## Measurements
none: a correctness fix; no timing or count was measured
## Why not caught
no test covered a pilot fix commit landing after builder_returned, so the lane stayed unresumable without --force until the next test run would have exposed it; ChangesAskedStop now covers it.
## Lessons
- A commit a machine made for the lane must be recorded as the machine's at the time it is made, so later reads can tell it apart from the builder's work.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/triggers.py
- plugin/tests/test_builder_mark.py
- plugin/tests/test_lanepilot_fix.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/pilotsig.py
- plugin/tests/test_lanepilot_trigger.py
