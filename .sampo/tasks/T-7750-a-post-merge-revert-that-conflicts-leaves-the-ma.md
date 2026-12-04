---
id: T-7750
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T20:17:45Z
updated: 2026-11-29T09:23:03Z
asked: derived
base: d22abdf4c409e4ca08b484d9814c04edea799e7d
base_tree: a5206b153fa00f816486e84e80d5785cdba714f7
review_tree: bdd3820f6fa1
pilot_for: 2026-11-29T08:32:04Z
pilot_tip: fd149e64716b32a8d011b66008e539265589f4ee
pilot_inputs: 67355b5cfe18f054f5b312b329d1a1f015f1c6468fd740b8e0a6fa2b26552314
pilot_code: 28eba4730e2a
pilot_ok: []
pilot_reason: 
pilot_done_at: 2026-11-29T08:35:47Z
pilot_exc_tip: d2300b1f98a864c98620bb517a2ec108165a6cbe
pilot_exc_tries: 1
pilot_exc_code: 0afbd83ae7fc
pilot_exc_at: 2026-11-29T08:35:47Z
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: reviewed at 0b92c77004cd, changes needed: waiting for the builder's next commit
recoveries: [run_unfinished@2026-11-29T00:15:47Z, run_unfinished@2026-11-29T07:37:14Z]
pilot_done_for: 2026-11-29T08:32:04Z
pilot_done_tip: d2300b1f98a864c98620bb517a2ec108165a6cbe
pilot_outcome: accepted
lane_branch: foreman/T-7750
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T06:10:19Z
plan0_scope: []
pilot_escalated: 1 fix round made no commit: intent, adversary, edge
deferred_to: T-7955
deferred_tree: bdd3820f6fa1
reviewed_tip: a3571415cd43c9114372ed0d8efb76df475156e7
ptier: normal
ptier_why: claimed M; 4 files; 400 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/recover.py
accepted_tip: a3571415cd43c9114372ed0d8efb76df475156e7
accepted_at: 1795941373.0
lane_stop: merged 2026-11-29T09:23:01Z
lane_stop_tip: fd149e64716b32a8d011b66008e539265589f4ee
builder_model: haiku
verified: strong
builder_returned: 2026-11-29T08:32:04Z
returned_tip: d2300b1f98a864c98620bb517a2ec108165a6cbe
---
# A post-merge revert that conflicts leaves the main checkout mid-revert: its revert --abort fails on a symlink-folder rename, every verb importing the conflicted code crashes
## Raw request
> A post-merge revert that conflicts leaves the main checkout mid-revert: its revert --abort fails on a symlink-folder rename, every verb importing the conflicted code crashes
## Interpretation
Reading 1: as the error states it, git revert --abort exits 128 on a revert that crosses the T-5059 symlink-folder rename, so main is left mid-revert with conflict markers in doctor.py. Reading 2: as the user needs it, a red merge must never break the main checkout; the post-merge pass undoes a merge without ever leaving main mid-operation, and Sampo repairs its own stuck operation unasked. Reading 2 chosen: a better abort alone still leaves a window where main holds markers and every verb crashes.
## Assumptions (confidence)
## Acceptance criteria
- [x] a red merge whose revert conflicts leaves main untouched (no REVERT_HEAD, no conflict markers), records state=conflict, and a clean revert still lands as a commit whose message says This reverts commit SHA — verify with `python3 plugin/tests/run.py test_postmerge -k revert`
- [x] sampo recover finds a Sampo-owned stuck revert in the main checkout and undoes only its paths, keeping unrelated unstaged edits and untracked files — verify with `python3 plugin/tests/run.py test_recover -k revert`
## Non-goals
## Approach (options → choice → why)
1) Off-tree revert: git merge-tree --write-tree --merge-base=SHA HEAD SHA^1 builds the revert tree with no worktree; exit 1 = conflict, main untouched; commit-tree with the standard revert message; merge --ff-only in main (atomic, refuses colliding local edits). likely outcome: main is never mid-operation; needs git 2.40, already required by lane_preview/lanepilot merge-tree use. 2) use what exists: keep revert in main, detect a failed --abort and fall back to the path-limited undo (reset paths, remove non-HEAD files, checkout HEAD paths, revert --quit). fails if: the process dies between revert and abort (OOM, reboot), which leaves main stuck again. 3) do less: run the revert in a scratch worktree like _pm_rebuild, then fast-forward main. fails if: a worktree add per red merge costs seconds and disk on a big repo, and still needs the ff. 4) recover.py only: detect and undo a stuck Sampo revert at recover. fails if: nothing calls recover until a reboot. Choice 1+2+4 (85%): 1 removes the cause, 2 is the shared unstick helper for any stuck revert (old ones and other writers), 4 makes recover repair a stuck one unasked.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: temp repo whose merge turns a folder into a symlink; conflicting post-merge revert; stuck REVERT_HEAD recovery keeps an unrelated edit
2. [x] _pm_revert builds the revert off-tree (merge-tree --write-tree, commit-tree, merge --ff-only), never mid-operation in main
3. [x] unstick helper (abort, then path-limited undo, then revert --quit, verified) + recover.py scan/recover of a Sampo-owned REVERT_HEAD
4. [x] run it once on the main checkout, confirm doctor imports and the land restarts
## Resume here
## Docs impact
none: internal to the revert path; no user docs describe it
## Verification evidence
- `python3 plugin/tests/run.py test_postmerge test_recover -k revert` → ✗ exit 1 · run.py: no test matches test_recover with -k revert (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 6e9b085e01a6] [world c30dcdb9a4] (2026-11-28T20:36:07Z)
- `python3 plugin/tests/run.py test_postmerge test_recover -k revert` → ✗ exit 1 · Ran 10 tests in 6.9s (3 jobs, 5 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 0s, StuckRevert 0s; cpu 5.8 s) / FAILED (2 classes: test_postmerge.PmRevertOffTree, test_recover.StuckRevert) [ran] [tree 6e9b085e01a6] [world c30dcdb9a4] (2026-11-28T20:36:07Z)
- `python3 plugin/tests/run.py test_postmerge -k revert` → exit 0 · Ran 4 tests in 6.2s (1 jobs, 5 at a time; slowest: PmSemanticRed 1s; cpu 5.2 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 6e9b085e01a6] [world c30dcdb9a4] (2026-11-28T20:36:27Z)
- `python3 plugin/tests/run.py test_postmerge -k revert` → ✗ exit 1 · Ran 7 tests in 2.4s (2 jobs, 5 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 0s; cpu 2.1 s) / FAILED (1 classes: test_postmerge.PmRevertOffTree) [ran] [tree 6e9b085e01a6] [world c30dcdb9a4] (2026-11-28T20:36:27Z)
- `python3 plugin/tests/run.py test_postmerge -k revert` → exit 0 · Ran 4 tests in 18.4s (1 jobs, 5 at a time; slowest: PmSemanticRed 4s; cpu 6.8 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 6e9b085e01a6] [world c30dcdb9a4] (2026-11-28T20:37:04Z)
- `python3 plugin/tests/run.py test_postmerge -k revert` → ✗ exit 1 · Ran 7 tests in 8.0s (2 jobs, 5 at a time; slowest: PmSemanticRed 4s, PmRevertOffTree 1s; cpu 2.8 s) / FAILED (1 classes: test_postmerge.PmRevertOffTree) [ran] [tree 6e9b085e01a6] [world c30dcdb9a4] (2026-11-28T20:37:04Z)
- `python3 plugin/tests/run.py test_postmerge -k revert` → ✗ exit 1 · Ran 7 tests in 5.5s (2 jobs, 5 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 0s; cpu 5.5 s) / FAILED (1 classes: test_postmerge.PmRevertOffTree) (start tree + this task's tests) [ran] [tree e1fcc2f5e3b2] [world c30dcdb9a4] (2026-11-28T20:42:51Z)
- `python3 plugin/tests/run.py test_postmerge -k revert` → ✗ exit 1 · Ran 7 tests in 6.9s (2 jobs, 5 at a time; slowest: PmSemanticRed 3s, PmRevertOffTree 2s; cpu 2.7 s) / FAILED (1 classes: test_postmerge.PmRevertOffTree) [ran] [tree e1fcc2f5e3b2] [world c30dcdb9a4] (2026-11-28T20:42:51Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k PmRevertOffTree -v` → ✗ exit 2 · [names ...] / run.py: error: unrecognized arguments: -v [ran] [tree e1fcc2f5e3b2] [world c30dcdb9a4] (2026-11-28T20:42:56Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k PmRevertOffTree` → ✗ exit 1 · Ran 3 tests in 1.6s (1 jobs, 5 at a time; slowest: PmRevertOffTree 1s; cpu 1.3 s) / FAILED (1 classes: test_postmerge.PmRevertOffTree) [ran] [tree e1fcc2f5e3b2] [world c30dcdb9a4] (2026-11-28T20:43:02Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k PmRevertOffTree` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 5 at a time; slowest: PmRevertOffTree 1s; cpu 1.3 s) / OK [ran] [tree 3bf9f066a370] [world c30dcdb9a4] (2026-11-28T20:44:38Z)
- `python3 plugin/tests/run.py test_postmerge test_recover -k revert` → ✗ exit 1 · Ran 10 tests in 6.1s (3 jobs, 5 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 0s, StuckRevert 0s; cpu 5.9 s) / FAILED (2 classes: test_postmerge.PmRevertOffTree, test_recover.StuckRevert) (start tree + this task's tests) [ran] [tree 3bf9f066a370] [world c30dcdb9a4] (2026-11-28T20:44:52Z)
- `python3 plugin/tests/run.py test_postmerge test_recover -k revert` → exit 0 · Ran 10 tests in 3.0s (3 jobs, 5 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 1s, StuckRevert 1s; cpu 2.6 s) / OK [ran] [tree 3bf9f066a370] [world c30dcdb9a4] (2026-11-28T20:44:52Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge test_recover test_lanes` → ✗ exit 1 · Ran 1066 tests in 442.8s (460 jobs, 5 at a time; slowest: LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 61s, BuilderChores 14s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 346.0 s; waited 422 s of 443 s wall for a slot (95%), 1046 s summed over jobs) / FAILED (6 classes: test_recover.StuckRevert, test_lanes.DerivedChangelog, test_recover.Recover, test_lanes.RecoverAfterStop, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, +1 more) [ran] [tree 3bf9f066a370] [world c30dcdb9a4] (2026-11-28T20:52:20Z)
- (step 3) `python3 plugin/tests/run.py test_recover` → ✗ exit 1 · Ran 37 tests in 22.3s (5 jobs, 5 at a time; slowest: StuckRevert 2s, Recover 1s, LaneGrantRecover 0s; cpu 19.1 s); 139 more green in the cache / FAILED (2 classes: test_recover.StuckRevert, test_recover.Recover) [ran] [tree 3bf9f066a370] [world c30dcdb9a4] (2026-11-28T20:52:49Z)
- (step 3) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 62 tests in 29.0s (13 jobs, 5 at a time; slowest: ParkedReturned 3s, StuckRevert 2s, Recover 1s; cpu 28.7 s; waited 6 s of 29 s wall for a slot (21%), 19 s summed over jobs); 66 more green in the cache / OK [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T20:53:31Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DerivedChangelog -k RecoverAfterStop -k test_a_lane_without_edit_is_not_bound -k BuilderChores -k Unseen` → ✗ exit 1 · Ran 85 tests in 17.9s (59 jobs, 5 at a time; slowest: DerivedChangelogLand 4s, RecoverAfterStop 1s, BuilderChores.test_add_trailers_never_amends_an_accepted_or_reviewed_lane 1s; cpu 24.3 s; waited 12 s of 18 s wall for a slot (69%), 38 s summed over jobs) / FAILED (4 classes: test_lanes.Lanes, test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.BuilderChores.test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict) [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T20:54:01Z)
- `python3 plugin/tests/run.py test_lanes -k DerivedChangelog -k RecoverAfterStop -k test_a_lane_without_edit_is_not_bound -k BuilderChores -k Unseen` → ✗ exit 1 · Ran 85 tests in 197.4s (59 jobs, 5 at a time; slowest: DerivedChangelogLand 5s, RecoverAfterStop 1s, BuilderChores.test_a_refused_start_denies_the_call_but_leaves_the_merge_open_and_the_next_start_shows_its_notes 1s; cpu 28.2 s; waited 191 s of 197 s wall for a slot (97%), 575 s summed over jobs) / FAILED (4 classes: test_lanes.Lanes, test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.BuilderChores.test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict) (start tree + this task's tests) [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T20:59:17Z)
- `python3 plugin/tests/run.py test_lanes -k DerivedChangelog -k RecoverAfterStop -k test_a_lane_without_edit_is_not_bound -k BuilderChores -k Unseen` → ✗ exit 1 · Ran 85 tests in 111.0s (59 jobs, 5 at a time; slowest: DerivedChangelogLand 4s, BuilderChores.test_add_trailers_never_amends_an_accepted_or_reviewed_lane 1s, RecoverAfterStop 1s; cpu 24.8 s; waited 109 s of 111 s wall for a slot (98%), 312 s summed over jobs) / FAILED (4 classes: test_lanes.Lanes, test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.BuilderChores.test_a_multiedit_whose_later_old_text_is_not_in_the_file_is_a_conflict) [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T20:59:17Z)
- `python3 plugin/tests/run.py test_postmerge test_recover -k revert` → ✗ exit 1 · Ran 10 tests in 7.6s (3 jobs, 5 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 1s, StuckRevert 0s; cpu 6.1 s) / FAILED (2 classes: test_recover.StuckRevert, test_postmerge.PmRevertOffTree) (start tree + this task's tests) [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T20:59:38Z)
- `python3 plugin/tests/run.py test_postmerge test_recover -k revert` → exit 0 · Ran 10 tests in 3.3s (3 jobs, 5 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 1s, StuckRevert 0s; cpu 2.6 s) / OK [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T20:59:38Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge` → exit 0 · Ran 17 tests in 16.6s (2 jobs, 5 at a time; slowest: PmSemanticRed 3s, PmRevertOffTree 1s; cpu 14.8 s); 46 more green in the cache / OK [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T20:59:56Z)
- (step 4) `git -C ~/.claude/foreman diff --quiet HEAD` → exit 0 · (no output) [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T21:02:02Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k revert` → exit 0 · Ran 7 tests in 12.3s (2 jobs, 5 at a time; slowest: PmSemanticRed 5s, PmRevertOffTree 2s; cpu 3.0 s; waited 5 s of 12 s wall for a slot (45%), 5 s summed over jobs) / OK [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T21:03:02Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k revert` → exit 0 · Ran 3 tests in 3.8s (1 jobs, 5 at a time; slowest: StuckRevert 1s; cpu 1.5 s) / OK [ran] [tree b51cc68c7809] [world c30dcdb9a4] (2026-11-28T21:03:08Z)
- (audit intent) `fm audit run (findings deferred to T-7888)` → ok [tree c489d239f80b] (2026-11-29T06:39:47Z)
- (audit adversary) `fm audit run (findings deferred to T-7888)` → ok [tree c489d239f80b] (2026-11-29T06:39:49Z)
- (audit edge) `fm audit run (findings deferred to T-7888)` → ok [tree c489d239f80b] (2026-11-29T06:39:49Z)
- (step 3) `python3 plugin/tests/run.py test_postmerge test_recover` → exit 0 · Ran 12 tests in 33.1s (6 jobs, 16 at a time; slowest: LaneRecovery 2s, ChangesAskedStop 1s, RecoverPastBacklog 1s; cpu 31.0 s); 183 more green in the cache / OK [ran] [tree 78163fc6ca39] [world c30dcdb9a4] (2026-11-29T08:00:27Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k revert` → exit 0 · Ran 8 tests in 2.2s (5 jobs, 16 at a time; slowest: PmRevertOffTree 1s, PmSemanticRed.test_semantic_red_two_lanes_each_green_alone_file_one_express_fix_and_no_revert 1s, PmSemanticRed.test_semantic_red_a_lane_not_green_alone_is_reverted_as_before 1s; cpu 3.6 s) / OK [ran] [tree 78163fc6ca39] [world c30dcdb9a4] (2026-11-29T08:00:45Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k revert` → exit 0 · Ran 5 tests in 1.8s (1 jobs, 16 at a time; slowest: StuckRevert 1s; cpu 1.6 s) / OK [ran] [tree 78163fc6ca39] [world c30dcdb9a4] (2026-11-29T08:00:45Z)
- (audit intent) `criteria 1 and 2 run: test_postmerge -k revert 8/8, test_recover -k revert 5/5; full test_postmerge + test_recover 195/195 green; test_pm_reopen AncestorExitCodes and test_train EveryPathToTrunkIsReviewed are red on HEAD too (pre-existing: an --is-ancestor exit-code check in control.py/pilotsig.py, not this change)` → a red merge's revert never leaves main mid-revert; only Sampo's own stuck revert is undone [tree 78163fc6ca39] (2026-11-29T08:00:45Z)
- (audit edge) `criteria 1 and 2 run: test_postmerge -k revert 8/8, test_recover -k revert 5/5; full test_postmerge + test_recover 195/195 green; test_pm_reopen AncestorExitCodes and test_train EveryPathToTrunkIsReviewed are red on HEAD too (pre-existing: an --is-ancestor exit-code check in control.py/pilotsig.py, not this change)` → a person's revert, a staged new file beside the revert, and a commit-tree failure all leave main as they were [tree 78163fc6ca39] (2026-11-29T08:00:45Z)
- (audit intent) `criteria 1 and 2 run: test_postmerge -k revert 8/8, test_recover -k revert 5/5; full test_postmerge + test_recover 195/195 green; test_pm_reopen AncestorExitCodes and test_train EveryPathToTrunkIsReviewed are red on HEAD too (pre-existing: an --is-ancestor exit-code check in control.py/pilotsig.py, not this change)` → a red merge's revert never leaves main mid-revert; only Sampo's own stuck revert is undone [tree 78163fc6ca39] (2026-11-29T08:01:09Z)
- (audit edge) `criteria 1 and 2 run: test_postmerge -k revert 8/8, test_recover -k revert 5/5; full test_postmerge + test_recover 195/195 green; test_pm_reopen AncestorExitCodes and test_train EveryPathToTrunkIsReviewed are red on HEAD too (pre-existing: an --is-ancestor exit-code check in control.py/pilotsig.py, not this change)` → a person's revert, a staged new file beside the revert, and a commit-tree failure all leave main as they were [tree 78163fc6ca39] (2026-11-29T08:01:09Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k revert` → exit 0 · Ran 8 tests in 2.4s (2 jobs, 16 at a time; slowest: PmSemanticRed 1s, PmRevertOffTree 1s; cpu 2.7 s) / OK [ran] [tree 292a4ca79cb4d4e0204ef661514b1e19e97888a8] [world c30dcdb9a4] (2026-11-29T08:32:16Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k revert` → exit 0 · Ran 5 tests in 2.4s (1 jobs, 16 at a time; slowest: StuckRevert 1s; cpu 1.8 s) / OK [ran] [tree 292a4ca79cb4d4e0204ef661514b1e19e97888a8] [world c30dcdb9a4] (2026-11-29T08:32:16Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k revert` → exit 0 · Ran 8 tests in 4.8s (2 jobs, 16 at a time; slowest: PmSemanticRed 3s, PmRevertOffTree 2s; cpu 3.1 s) / OK [ran] [tree 292a4ca79cb4d4e0204ef661514b1e19e97888a8] [world c30dcdb9a4] (2026-11-29T08:32:24Z)
- (ac 2) `python3 plugin/tests/run.py test_recover -k revert` → exit 0 · Ran 5 tests in 4.9s (1 jobs, 16 at a time; slowest: StuckRevert 3s; cpu 1.9 s) / OK [ran] [tree 292a4ca79cb4d4e0204ef661514b1e19e97888a8] [world c30dcdb9a4] (2026-11-29T08:32:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 292a4ca79cb4] (2026-11-29T08:34:23Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 292a4ca79cb4] (2026-11-29T08:35:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 292a4ca79cb4] (2026-11-29T08:35:46Z)
- (audit intent) `fm audit run (findings deferred to T-7955)` → ok [tree bdd3820f6fa1] (2026-11-29T08:36:08Z)
- (audit adversary) `fm audit run (findings deferred to T-7955)` → ok [tree bdd3820f6fa1] (2026-11-29T08:36:09Z)
- (audit edge) `fm audit run (findings deferred to T-7955)` → ok [tree bdd3820f6fa1] (2026-11-29T08:36:10Z)
## Log
- 2026-11-28T20:17:45Z created
- 2026-11-28T20:18:16Z criterion 1 verify: `python3 plugin/tests/run.py test_lane_postmerge -k revert` → `python3 plugin/tests/run.py test_postmerge -k revert`
- 2026-11-28T20:18:23Z lane: ~/.claude/foreman.lanes/T-7750 on foreman/T-7750
- 2026-11-28T21:04:06Z baseline: test_lanes Lanes, RecoverAfterStop, DerivedChangelog, BuilderChores multiedit are red on the start tree too (prove run 2026-11-28 ~14:55, same 4 classes both trees); already filed as T-7643, T-7474, T-7475, T-7729. live main unstuck by sampo recover -p foreman-4a056f from this lane at ~14:58: REVERT_HEAD gone, 0 unmerged, status clean, doctor runs, the land restarted at 15:01. NUMBERS: _pm_pass gains stuck_revert, 12.4 us per call on a clean checkout (one stat; probe of 2000 calls)
- 2026-11-28T21:42:51Z lane pilot: changes needed: intent, adversary, edge with no fix round run (the lane holds uncommitted work before the fix session (plugin/tests/test_postmerge.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T22:35:12Z lane pilot: reviewed at 0b92c77004cd, changes needed: waiting for the builder's next commit
- 2026-11-29T00:15:42Z lane pilot: reviewed at 0b92c77004cd, changes needed: waiting for the builder's next commit
- 2026-11-29T03:18:17Z lane pilot: reviewed at 0b92c77004cd, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:19Z lane pilot: reviewed at 0b92c77004cd, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:25Z lane pilot: reviewed at 0b92c77004cd, changes needed: waiting for the builder's next commit
- 2026-11-29T05:55:13Z lane pilot: reviewed at 0b92c77004cd, changes needed: waiting for the builder's next commit
- 2026-11-29T06:10:19Z focused
- 2026-11-29T06:10:19Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T06:57:06Z left out of a merge train: its merge turns the repo-shape classes red (test_recover.StuckRevert, test_suite_hygiene.SuiteHygiene)
- 2026-11-29T06:57:06Z land: parked: its merge turns the repo-shape classes red (test_recover.StuckRevert, test_suite_hygiene.SuiteHygiene)
- 2026-11-29T08:01:19Z affected tests waived: run worker: sampo check is barred in a lane; the full gate runs when sampo run merges this lane (194 affected test files, 55%)
- 2026-11-29T08:01:23Z done
- 2026-11-29T08:01:35Z committed d2300b1f98 (3 files)
- 2026-11-29T08:32:04Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T08:35:47Z lane pilot: tip moved during review (lane was at d2300b1f98a8, now a3571415cd43); nothing accepted, rerun the pilot
- 2026-11-29T09:08:05Z lane removed: ~/.claude/foreman.lanes/T-7750 (branch foreman/T-7750 kept: not merged)
- 2026-11-29T09:23:01Z merged foreman/T-7750 in merge train
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-3857 [FEATURE M, done, 3 steps] Skills for the work Sampo did by hand on 2026-11-08: merge-train triage (a left-out lane: read its red classes, merge main, classify, f…
- decision 2026-11-05: [costly] T-3219: the standing core yes now passes self-change gate holds made only of footprint, verb-count or hook-speed rows, per the user's 'I sa…
- the similar finished task took 3 steps
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the WIP red tests existed and the implementation lagged; the wider suites caught the two pre-existing reds
## Lessons
- a -z split leaves an empty string: filter it before using a set as pathspecs (checkout HEAD -- '' resets the whole tree)
## Plan gaps
- failed first: step 1 red tests: temp repo whose merge turns a folder into a symlink; conflicting post-merge revert; stuc…
- failed first: step 2 _pm_revert builds the revert off-tree (merge-tree --write-tree, commit-tree, merge --ff-only), neve…
- failed first: step 3 unstick helper (abort, then path-limited undo, then revert --quit, verified) + recover.py scan/reco…
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_recover.py
- plugin/lib/sampo/recover.py
- plugin/tests/test_postmerge.py
