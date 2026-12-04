---
id: T-6376
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T10:36:15Z
updated: 2026-11-25T10:43:54Z
asked: derived
reviewed_tip: ea919d6b367907a6a1f56b1122a359d5f83e89e3
accepted_tip: ea919d6b367907a6a1f56b1122a359d5f83e89e3
accepted_at: 1795603007.1
base: 7266cb1062cca01230d1981b8f4d3e11c93514b3
base_tree: 4084b7b40667986034ef1192cfea0b9b67013b73
lane_stop: merged 2026-11-25T10:43:22Z
ptier: small
ptier_why: claimed S
verified: strong
---
# T-6313 landed with the commit-subject check its own criterion refuses (test_audit OwnFilesOnly red on trunk): drop the check, trust a lane_landed record by git alone
## Raw request
> T-6313 landed with the commit-subject check its own criterion refuses (test_audit OwnFilesOnly red on trunk): drop the check, trust a lane_landed record by git alone
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_audit OwnFilesOnly green — verify with `python3 plugin/tests/run.py test_audit -k OwnFilesOnly`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] apply a8e742ccd (the reviewed fix on T-6313's branch, which the land skips as 'merged already') in a lane and land it
## Resume here
## Docs impact
none: internal audit prep behavior
## Verification evidence
- (audit intent) `read ea919d6b3 against T-6313's approach (trust a lane_landed record by git alone) and ran test_audit -k OwnFilesOnly in the lane` → ok: the subject check is gone; 15 OwnFilesOnly tests green [tree 0eca91df3404] (2026-11-25T10:36:44Z)
- (audit adversary) `a forged record still needs a first-parent merge whose first parent is its base; another task's landing that touches this task's files stays in` → ok: only a text heuristic is removed; the git checks stay [tree 0eca91df3404] (2026-11-25T10:36:45Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → ✗ exit 1 · Ran 15 tests in 10.1s (15 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_file_a_recorded_landing_brought_in_stays_when_this_task_touched_it 1s, OwnFilesOnly.test_a_task_commit_on_a_file_a_landing_brought_in_keeps_it 1s, OwnFilesOnly.test_no_landing_since_the_focus_shows_the_whole_diff_and_says_why 1s; cpu 11.7 s; waited 8 s of 10 s wall for a slot (78%), 52 s summed over jobs) / FAILED (1 classes: test_audit.OwnFilesOnly.test_a_landing_recorded_for_this_task_is_its_own_change) [ran] [tree 4084b7b40667] [world c30dcdb9a4] (2026-11-25T10:37:08Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · Ran 15 tests in 11.2s (15 jobs, 16 at a time; slowest: OwnFilesOnly.test_a_commit_naming_a_task_whose_landing_holds_other_files_keeps_its_own_file 1s, OwnFilesOnly.test_a_landing_recorded_for_this_task_is_its_own_change 1s, OwnFilesOnly.test_a_record_whose_base_is_not_the_merges_first_parent_is_ignored 1s; cpu 12.0 s; waited 9 s of 11 s wall for a slot (80%), 65 s summed over jobs) / OK [ran] [tree 0eca91df3404] [world c30dcdb9a4] (2026-11-25T10:37:20Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T10:37:20Z [ran] [tree 0eca91df3404] [world c30dcdb9a4] (2026-11-25T10:43:33Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k OwnFilesOnly` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T10:37:20Z [ran] [tree 0eca91df3404] [world c30dcdb9a4] (2026-11-25T10:43:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea919d6b3)` → as recorded before the merge, after lane tip ea919d6b3 [tree 0eca91df3404] (2026-11-25T10:43:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea919d6b3)` → as recorded before the merge, after lane tip ea919d6b3 [tree 0eca91df3404] (2026-11-25T10:43:33Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea919d6b3)` → as recorded before the merge, after lane tip ea919d6b3 [tree 0eca91df3404] (2026-11-25T10:43:33Z)
## Log
- 2026-11-25T10:36:15Z created
- 2026-11-25T10:36:22Z lane: ~/.claude/foreman.lanes/T-6376 on foreman/T-6376
- 2026-11-25T10:37:08Z start point recorded late (no focus had kept one): its diff starts at 7266cb1
- 2026-11-25T10:43:22Z merged foreman/T-6376 in merge train
- 2026-11-25T10:43:41Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T10:43:44Z done
- 2026-11-25T10:43:44Z land: close commit pending
- 2026-11-25T10:43:53Z committed 23d923028 (1 file)
- 2026-11-25T10:43:54Z land: close committed
- 2026-11-25T10:43:54Z lane removed: ~/.claude/foreman.lanes/T-6376
## Follow-ups captured
## Measurements
none: a correctness fix
## Why not caught
the pilot accepted T-6313 after a no-shell fix round without running its criterion at the new tip (T-6369).
## Lessons
- a fix round that cannot run tests leaves an unverified edit; the accept must run the criteria at the tip it accepts.
## Files touched
- plugin/lib/sampo/cli.py
