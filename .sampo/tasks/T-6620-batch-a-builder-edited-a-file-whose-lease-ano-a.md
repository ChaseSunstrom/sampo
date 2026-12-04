---
id: T-6620
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-6238]
source: discovered
created: 2026-11-26T01:49:41Z
updated: 2026-12-02T03:14:06Z
asked: derived
batch: [T-3178, T-3905, T-3941, T-4001, T-5307, T-6339, T-6500, T-6555]
builder_model: haiku
base: c4b5f5d2d71b30b51c940853e7d693f7ff005d75
base_tree: 1afc4ba2236236415eecdd3308aac16b85092ec3
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T23:19:50Z
plan0_scope: []
base_note: Calibration: this plan states Choice 60% where FIX M closes (407) held on the first finish 90% of the time: 30 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-29T17:06:52Z
review_tree: ea2b55a2a322
inferred_deps: [T-5287]
inferred_why: T-5287: named in its request
pilot_tip: db85d76ad18968d6101d8ff6078b756c33ec3ec8
pilot_code: 0f596f0c36cc
pilot_ok: [edge:db85d76ad18968d6101d8ff6078b756c33ec3ec8, operator:db85d76ad18968d6101d8ff6078b756c33ec3ec8]
changes_asked: lane-pilot
changes_asked_tree: 35f0f71c8ede
pilot_done_at: 2026-11-29T17:15:03Z
pilot_exc_tip: dd30bc3493b3a79ea5a2e6ab0197963f397c9b80
pilot_exc_tries: 1
deferred_to: T-8107
deferred_tree: ea2b55a2a322
pilot_reason: 
run_kept: ~/.claude/foreman/.claude/worktrees/agent-ae46abeec1ecbda35
resume_why: its builder stopped with nothing running in its lane for 28.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-27T18:46:59Z, run_unfinished@2026-11-27T22:47:54Z]
recover_swept: dd30bc3493b3a79ea5a2e6ab0197963f397c9b80
ptier: normal
ptier_why: claimed M; 15 files; 1237 changed lines; no linked test for plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, 4 left out
pilot_outcome: accepted
pilot_done_for: 2026-11-29T17:06:52Z
pilot_done_tip: acc0390b04633fd586ca6e0577f3d5e6c2ba855b
builder_returned: 2026-11-29T17:06:52Z
returned_tip: acc0390b04633fd586ca6e0577f3d5e6c2ba855b
reviewed_tip: ea90b9277b179b820d859c37f5d5201759006ea6
accepted_tip: ea90b9277b179b820d859c37f5d5201759006ea6
accepted_at: 1795972502.2
lane_stop: merged 2026-11-29T17:51:53Z
verified: strong
unproven: [meaning]
---
# Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
## Raw request
> T-3178: A builder edited a file whose lease another lane held (T-3174 on cli.py::cmd_check, held by T-3160) after lease take refused: the lane's commit should be refused or flagged at lane merge when it touches a symbol leased to another open lane
> T-3905: A lane's edits are credited to the session's active task, not the lane's: 2026-11-08 the main session (active T-3895) edited files in foreman.lanes/T-3897; sampo task finish T-3897 --commit then said 'nothing to commit (its files are as committed already)' and 'Landed: no file changes in git (+5 held for T-3895)', closed T-3897 with its 5 staged files uncommitted; credit an edit under a lane's worktree to that lane's task, and a --commit that finds its own staged files unclaimed must commit them (or refuse), never close with them left
> T-3941: A whole-file lease on cli.py (641 KB, every verb's registration) makes other lanes take it with --warn and an ANDON (T-3931 vs T-3921, 2026-11-08); lease the touched function or hunk range for hub files, so a 3-line add_argument next to another lane's change isn't a standoff
> T-4001: sampo task finish --commit in a lane committed 3 of 8 changed files (the ones edited after focus) and said nothing about the 5 left uncommitted; it should name uncommitted lane files outside the task's record, or take the lane's whole diff (T-3999)
> T-5307: A commit to trunk while a merge train's gate runs voids hours of gate: on 2026-11-18 a subagent committed 'Review fixes (T-4670)' onto foreman/build at 15:40 and train 4's 3 h 13 min gate (38 lanes) was thrown away (trunk moved). The guard should refuse (or hold) git commit/merge/cherry-pick on the trunk in the main checkout while the train lock is held, naming the train and how long its gate has run, with the train's own land exempt
> T-6339: bus.after_edit with no active brief claims leases under task None and skips the builder_returned guard, so a returned builder's later edits renew leases release(task) never drops; and bus._own_task loads every brief on each conflict call under a pilot env
> T-6500: FIX: sampo task finish --commit (and any trunk commit) waits for or queues behind a running land train instead of moving foreman/build under it; today the lead's T-6496 commit voided a 54-lane train (stopped: foreman/build moved). Alternative: the land rebases onto an unrelated trunk move instead of stopping
> T-6555: FIX: a lane task closed done with its work uncommitted counts as a met dependency: T-5285 (done 2026-11-25 18:00Z) still has 3 uncommitted files in its lane, none of it on foreman/build, yet T-5287 (depends_on T-5285) was focused at 23:49Z on a base without that code and had to block.
> CONTEXT: 17:57Z finish was refused close:commit (credential-looking line, test_false_refusals.py:90, since marked pragma: allow); task_done followed at 17:59Z with no commit; run_session ended 18:02Z. Related, not the same: T-5746, T-5827 (relaunch of uncommitted builder lanes), T-6105.
> CONTEXT: first recover T-5285 from the main checkout (sampo lane recover T-5285; refused from inside a lane), then unblock T-5287.
> DONE-WHEN: a lane task is not closed done (or not counted as a met dependency) while its work is uncommitted :: a new test in plugin/tests
## Interpretation
Reading 1: do T-3178, T-3905, T-3941, T-4001, T-5307, T-6339, T-6500, T-6555 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6620. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3178: a lane merge over a file whose lease another lane holds is flagged or refused, not silently merged (no lease check exists at lane merge on HEAD) — verify with `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge`
- [x] T-3905: an edit in a lane is credited to the lane's own task, via after_edit's path-to-lane mapping, not to the session's active task — verify with `python3 plugin/tests/run.py test_bus -k LaneEditCredit`
- [x] T-3941: auto_take, take_scope and preclaim apply the _big_whole cap to a whole-file target on a large file (cli.py, 641 KB), as the manual take already does, so other lanes keep their verbs — verify with `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake`
- [x] T-4001: sampo task finish --commit in a lane commits every changed file of the task, not 3 of 8 (the lane-worktree case is unpinned; EditedUnderAnotherTask covers the trunk case) — verify with `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles`
- [x] T-5307: a commit to trunk while a merge train's gate runs is refused, so the gate's run is not voided (already true on HEAD: fmguard TrainHold) — verify with `python3 plugin/tests/run.py test_guard -k TrainHold`
- [x] T-6339: an edit with no active brief takes no None-task lease; after_edit uses the lane's active brief, so a returned task's release does not miss the lease (_own_task, named in the brief, is gone at HEAD) — verify with `python3 plugin/tests/run.py test_bus -k NoneTaskLease`
- [x] T-6500: sampo task finish --commit and any trunk commit wait for a running train's lock (bounded by TRUNK_WAIT_S), and a commit made inside the closing train's own close does not wait on itself (CLOSE_MARK) — verify with `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain`
- [x] T-6555: stack_base does not stack a lane task onto a closed dep's lane tip while that lane has uncommitted files, so a dirty dep is not a met dependency — verify with `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked`
## Non-goals
## Approach (options → choice → why)
1) Red members get one small patch each, test-first in a new class per member: a lease check at lane merge that flags or refuses an overlap (T-3178, lanes.merge); after_edit resolving the lane's active brief from the edited path (T-3905 and T-6339 share this root cause, so one fix covers both lease halves); the _big_whole cap applied to whole-file targets in auto_take, take_scope and preclaim (T-3941); finish --commit staging every changed file of the lane task (T-4001); finish --commit waiting on the train lock with a bounded wait that skips itself under CLOSE_MARK so the parent close cannot deadlock (T-6500); and stack_base skipping a closed dep whose lane still has uncommitted files (T-6555). Fails if: the lane-merge lease check blocks a legitimate merge over a stale lease. Likely outcome: six small patches, six new classes. 2) Use what exists: T-5307 is fmguard's TrainHold (refuses trunk moves while a train holds), and its existing tests pass on HEAD; it gets an existing verify and no code. Fails if: a new red test is written for it, costing a red-first round for nothing. 3) Do less: drop the lease check at lane merge (T-3178) and only log the overlap. Fails if: a lane merges over a lease another lane holds and nobody sees it in the merge output. Choice 1 (60%): option 1 for the six red members and option 2 for T-5307; the whole-file and deadlock risks (T-3941, T-6500) are the reason for test-first classes, and the full suite runs once at close.
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-3178: LeasedAtMerge red first; lanes.merge checks the leases of the merged files and flags or refuses an overlap.
2. [x] T-3905: LaneEditCredit red first; after_edit maps the edited path to its lane's active brief.
3. [x] T-3941: WholeFileAutoTake red first; auto_take, take_scope and preclaim apply the _big_whole cap to whole-file targets.
4. [x] T-4001: LaneFinishAllFiles red first; the lane's finish --commit stages every changed file of the task.
5. [x] T-5307: already true (fmguard TrainHold passes); verify only, no code.
6. [x] T-6339: NoneTaskLease red first; after_edit takes the lease under the lane's active brief, never None; cache the brief read per mtime.
7. [x] T-6500: FinishCommitWaitsForTrain red first; _commit waits on the train lock with a bounded wait, and skips the wait under CLOSE_MARK.
8. [x] T-6555: DirtyDepNotStacked red first; stack_base skips a closed dep whose lane has uncommitted files, dropping the _reported shortcut for dirty lanes.
## Resume here
<!-- auto -->
- 2026-11-26T23:27:53Z step 6/8: T-6339: NoneTaskLease red first; after_edit takes the lease under the lane's active brief, never None; cache the brief read per mtime.
- git: worktree-agent-ae46abeec1ecbda35; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_bus.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/tests/test_lane_land.py, plugin/tests/test_lane_brief.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/cli.py
## Docs impact
none: the merged diff changes code and tests only, no doc file.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → ✗ exit 1 · Ran 3 tests in 14.2s (1 jobs, 16 at a time; slowest: LeasedAtMerge 4s; cpu 7.3 s) / FAILED (1 classes: test_lane_land.LeasedAtMerge) [ran] [tree 79c2bb66b22b] [world c30dcdb9a4] (2026-11-26T23:21:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → ✗ exit 1 · Ran 3 tests in 8.2s (1 jobs, 16 at a time; slowest: LeasedAtMerge 3s; cpu 3.1 s) / FAILED (1 classes: test_lane_land.LeasedAtMerge) [ran] [tree 8feb8b43b03f] [world c30dcdb9a4] (2026-11-26T23:21:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → exit 0 · Ran 3 tests in 4.1s (1 jobs, 16 at a time; slowest: LeasedAtMerge 3s; cpu 2.9 s) / OK [ran] [tree 5bdb858944ac] [world c30dcdb9a4] (2026-11-26T23:21:53Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → exit 0 · Ran 3 tests in 4.1s (1 jobs, 16 at a time; slowest: LeasedAtMerge 3s; cpu 2.9 s) / OK [ran] [tree 5bdb858944ac] [world c30dcdb9a4] (2026-11-26T23:21:53Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k LaneEditCredit` → ✗ exit 1 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: LaneEditCredit 1s; cpu 1.7 s) / FAILED (1 classes: test_bus.LaneEditCredit) [ran] [tree ab6d33b1a4a3] [world c30dcdb9a4] (2026-11-26T23:22:17Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k LaneEditCredit` → ✗ exit 1 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: LaneEditCredit 1s; cpu 1.7 s) / FAILED (1 classes: test_bus.LaneEditCredit) [ran] [tree e84ed62a9abb] [world c30dcdb9a4] (2026-11-26T23:22:25Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → ✗ exit 1 · Ran 1 tests in 6.4s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.2 s; left free slots to others: a priority run 1 s of 6 s wall) / FAILED (1 classes: test_lane_land.LaneFinishAllFiles) [ran] [tree e1e64b6cb3aa] [world c30dcdb9a4] (2026-11-26T23:23:49Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → ✗ exit 1 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.1 s) / FAILED (1 classes: test_lane_land.LaneFinishAllFiles) [ran] [tree ed401eab21d0] [world c30dcdb9a4] (2026-11-26T23:24:06Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → ✗ exit 1 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.3 s) / FAILED (1 classes: test_lane_land.LaneFinishAllFiles) [ran] [tree 9d2d1ccf5ddc] [world c30dcdb9a4] (2026-11-26T23:24:17Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → ✗ exit 1 · Ran 1 tests in 4.9s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.2 s) / FAILED (1 classes: test_lane_land.LaneFinishAllFiles) [ran] [tree 4411708aff5f] [world c30dcdb9a4] (2026-11-26T23:24:31Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.3 s) / OK [ran] [tree 85c5870769d7] [world c30dcdb9a4] (2026-11-26T23:24:41Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.3 s) / OK [ran] [tree 85c5870769d7] [world c30dcdb9a4] (2026-11-26T23:24:41Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → ✗ exit 1 · Ran 2 tests in 3.5s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 1s; cpu 2.0 s) / FAILED (1 classes: test_lane_brief.DirtyDepNotStacked) [ran] [tree 0d7addb51ce9] [world c30dcdb9a4] (2026-11-26T23:25:43Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 1s; cpu 1.9 s) / OK [ran] [tree ce6b94a6c28e] [world c30dcdb9a4] (2026-11-26T23:25:54Z)
- (step 3) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 1s; cpu 1.9 s) / OK [ran] [tree ce6b94a6c28e] [world c30dcdb9a4] (2026-11-26T23:25:54Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → ✗ exit 1 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 1s; cpu 1.6 s) / FAILED (1 classes: test_lane_brief.DirtyDepNotStacked) [ran] [tree d97e17e43df5] [world c30dcdb9a4] (2026-11-26T23:26:02Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → ✗ exit 1 · Ran 2 tests in 3.9s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 1s; cpu 2.0 s) / FAILED (1 classes: test_lane_brief.DirtyDepNotStacked) [ran] [tree 219a4bff5e47] [world c30dcdb9a4] (2026-11-26T23:26:12Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 1s; cpu 2.1 s) / OK [ran] [tree 8bf9f9d6da4c] [world c30dcdb9a4] (2026-11-26T23:26:23Z)
- (step 4) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 1s; cpu 2.1 s) / OK [ran] [tree 8bf9f9d6da4c] [world c30dcdb9a4] (2026-11-26T23:26:23Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain 0s; cpu 1.4 s) / FAILED (1 classes: test_lane_train.FinishCommitWaitsForTrain) [ran] [tree 6022078784a2] [world c30dcdb9a4] (2026-11-26T23:27:08Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → ✗ exit 1 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain 2s; cpu 2.0 s) / FAILED (1 classes: test_lane_train.FinishCommitWaitsForTrain) [ran] [tree dcc1d9bd5f04] [world c30dcdb9a4] (2026-11-26T23:27:19Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain 3s; cpu 2.1 s) / OK [ran] [tree ca59fffddac4] [world c30dcdb9a4] (2026-11-26T23:27:37Z)
- (step 5) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain 3s; cpu 2.1 s) / OK [ran] [tree ca59fffddac4] [world c30dcdb9a4] (2026-11-26T23:27:37Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k LaneEditCredit` → ✗ exit 1 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: LaneEditCredit 1s; cpu 1.7 s) / FAILED (1 classes: test_bus.LaneEditCredit) [ran] [tree ca59fffddac4] [world c30dcdb9a4] (2026-11-26T23:27:53Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → ✗ exit 1 · Ran 3 tests in 3.5s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 1s; cpu 1.9 s) / FAILED (1 classes: test_bus.WholeFileAutoTake) [ran] [tree 3642cd295f4f] [world c30dcdb9a4] (2026-11-26T23:29:05Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → ✗ exit 1 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 1s; cpu 2.1 s) / FAILED (1 classes: test_bus.WholeFileAutoTake) [ran] [tree 3a4c8b6655e8] [world c30dcdb9a4] (2026-11-26T23:29:15Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → ✗ exit 1 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 1s; cpu 2.0 s) / FAILED (1 classes: test_bus.WholeFileAutoTake) [ran] [tree 49c1669059e0] [world c30dcdb9a4] (2026-11-26T23:29:27Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → ✗ exit 1 · Ran 3 tests in 3.5s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 1s; cpu 1.9 s) / FAILED (1 classes: test_bus.WholeFileAutoTake) [ran] [tree f1e5a47cce98] [world c30dcdb9a4] (2026-11-26T23:29:42Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → ✗ exit 1 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 1s; cpu 1.8 s) / FAILED (1 classes: test_bus.WholeFileAutoTake) [ran] [tree a10844093d61] [world c30dcdb9a4] (2026-11-26T23:29:48Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 1s; cpu 2.2 s) / OK [ran] [tree cb1b5983dd3f] [world c30dcdb9a4] (2026-11-26T23:30:00Z)
- (step 6) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 1s; cpu 2.2 s) / OK [ran] [tree cb1b5983dd3f] [world c30dcdb9a4] (2026-11-26T23:30:00Z)
- (ac 5) `python3 plugin/tests/run.py test_guard -k TrainHold` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 16 at a time; slowest: TrainHold 0s; cpu 1.3 s) / OK [ran] [tree cb1b5983dd3f] [world c30dcdb9a4] (2026-11-26T23:30:13Z)
- (step 7) `python3 plugin/tests/run.py test_guard -k TrainHold` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 16 at a time; slowest: TrainHold 0s; cpu 1.3 s) / OK [ran] [tree cb1b5983dd3f] [world c30dcdb9a4] (2026-11-26T23:30:13Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain 3s; cpu 1.9 s) / OK [ran] [tree cb1b5983dd3f] [world c30dcdb9a4] (2026-11-26T23:30:23Z)
- (step 8) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain 3s; cpu 1.9 s) / OK [ran] [tree cb1b5983dd3f] [world c30dcdb9a4] (2026-11-26T23:30:23Z)
- (ac 6) `python3 plugin/tests/run.py test_bus -k NoneTaskLease` → ✗ exit 1 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: NoneTaskLease 1s; cpu 1.7 s) / FAILED (1 classes: test_bus.NoneTaskLease) [ran] [tree b7c5831ef53b] [world c30dcdb9a4] (2026-11-26T23:30:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 16 at a time; slowest: LeasedAtMerge 3s; cpu 3.0 s) / OK [ran] [tree b7c5831ef53b] [world c30dcdb9a4] (2026-11-26T23:30:59Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.2 s) / OK [ran] [tree b7c5831ef53b] [world c30dcdb9a4] (2026-11-26T23:31:03Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 2s; cpu 2.0 s) / OK [ran] [tree b7c5831ef53b] [world c30dcdb9a4] (2026-11-26T23:31:07Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b7c5831ef53b] (2026-11-26T23:38:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 53653d16c59b] (2026-11-27T00:07:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f82cee431e98] (2026-11-27T00:16:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 271c4048f6db] (2026-11-27T00:25:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 271c4048f6db] (2026-11-27T00:25:32Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 35f0f71c8ede] (2026-11-27T00:27:28Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 35f0f71c8ede] (2026-11-27T00:27:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T02:47:16Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T02:47:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T02:47:17Z)
- (audit intent) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T04:26:26Z)
- (audit adversary) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T04:26:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T08:45:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T08:45:51Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T08:45:51Z)
- (audit intent) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T10:52:40Z)
- (audit adversary) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T10:52:41Z)
- (audit intent) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T13:18:17Z)
- (audit adversary) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T13:18:18Z)
- (audit intent) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T14:22:53Z)
- (audit adversary) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T14:22:53Z)
- (audit intent) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T14:28:25Z)
- (audit adversary) `fm audit run (findings deferred to T-7125)` → ok [tree 35f0f71c8ede] (2026-11-27T14:28:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T16:29:10Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 35f0f71c8ede] (2026-11-27T16:29:11Z)
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain 2>&1 | grep -v '^$' | head -80` → ✗ exit 1 · Ran 3 tests in 16.5s (1 jobs, 8 at a time; slowest: FinishCommitWaitsForTrain 6s; cpu 3.3 s) / FAILED (1 classes: test_lane_train.FinishCommitWaitsForTrain) [ran] [tree 35f0f71c8ede] [world c30dcdb9a4] (2026-11-27T19:27:50Z)
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain 2>&1 | grep -v '^$' | tail -40` → exit 0 · Ran 3 tests in 10.9s (1 jobs, 8 at a time; slowest: FinishCommitWaitsForTrain 6s; cpu 3.1 s) / OK [ran] [tree a347ba605a1e] [world c30dcdb9a4] (2026-11-27T19:28:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 76ca681e3404] (2026-11-29T00:27:36Z)
- (audit intent) `fm audit run (findings deferred to T-7784)` → ok [tree 76ca681e3404] (2026-11-29T00:27:36Z)
- (audit adversary) `fm audit run (findings deferred to T-7784)` → ok [tree 76ca681e3404] (2026-11-29T00:27:37Z)
- (audit edge) `fm audit run (findings deferred to T-7784)` → ok [tree 76ca681e3404] (2026-11-29T00:27:37Z)
- (audit operator) `fm audit run (findings deferred to T-7784)` → ok [tree 76ca681e3404] (2026-11-29T00:27:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 76ca681e3404] (2026-11-29T00:27:52Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 76ca681e3404] (2026-11-29T00:27:52Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 76ca681e3404] (2026-11-29T00:27:53Z)
- (audit intent) `fm audit run (findings deferred to T-7784)` → ok [tree 76ca681e3404] (2026-11-29T00:27:54Z)
- (audit adversary) `fm audit run (findings deferred to T-7784)` → ok [tree 76ca681e3404] (2026-11-29T00:27:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → ✗ exit 1 · run.py: no test matches test_lane_land with -k LeasedAtMerge [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:01:54Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k LaneEditCredit` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: LaneEditCredit 1s; cpu 3.5 s) / OK [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:02:00Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → exit 0 · Ran 3 tests in 5.6s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 2s; cpu 4.0 s) / OK [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:02:07Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → ✗ exit 1 · run.py: no test matches test_lane_land with -k LaneFinishAllFiles [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:02:12Z)
- (ac 6) `python3 plugin/tests/run.py test_bus -k NoneTaskLease` → exit 0 · Ran 2 tests in 4.4s (1 jobs, 16 at a time; slowest: NoneTaskLease 1s; cpu 3.4 s) / OK [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:02:17Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → exit 0 · Ran 3 tests in 7.8s (3 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain.test_a_finish_commit_waits_for_a_held_train_lock_before_it_moves_trunk 3s, FinishCommitWaitsForTrain.test_a_finish_commit_refuses_a_staged_file_the_task_did_not_change 1s, FinishCommitWaitsForTrain.test_a_finish_commit_refuses_a_staged_file_another_task_touched 1s; cpu 5.1 s) / OK [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:02:26Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k DirtyDepNotStacked [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:02:32Z)
- (ac 5) `python3 plugin/tests/run.py test_guard -k TrainHold` → exit 0 · Ran 8 tests in 5.6s (1 jobs, 16 at a time; slowest: TrainHold 0s; cpu 3.0 s) / OK [ran] [tree 173d6a50d4a0] [world c30dcdb9a4] (2026-11-29T17:02:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → exit 0 · Ran 3 tests in 5.5s (3 jobs, 16 at a time; slowest: LeasedAtMerge.test_a_lease_on_another_symbol_of_the_file_does_not_refuse_the_merge 1s, LeasedAtMerge.test_the_lanes_own_task_lease_does_not_refuse_its_merge 1s, LeasedAtMerge.test_a_merge_over_a_symbol_another_lane_leases_is_refused_naming_the_holder 1s; cpu 3.6 s) / OK [ran] [tree 65c2a23e414c] [world c30dcdb9a4] (2026-11-29T17:03:37Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.3 s) / OK [ran] [tree 65c2a23e414c] [world c30dcdb9a4] (2026-11-29T17:03:42Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 3 tests in 3.8s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 2s; cpu 2.5 s) / OK [ran] [tree 65c2a23e414c] [world c30dcdb9a4] (2026-11-29T17:03:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → exit 0 · Ran 3 tests in 4.1s (3 jobs, 16 at a time; slowest: LeasedAtMerge.test_a_lease_on_another_symbol_of_the_file_does_not_refuse_the_merge 2s, LeasedAtMerge.test_the_lanes_own_task_lease_does_not_refuse_its_merge 1s, LeasedAtMerge.test_a_merge_over_a_symbol_another_lane_leases_is_refused_naming_the_holder 1s; cpu 3.5 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k LaneEditCredit` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: LaneEditCredit 1s; cpu 1.8 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: WholeFileAutoTake 2s; cpu 2.3 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: LaneFinishAllFiles 2s; cpu 2.3 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (ac 5) `python3 plugin/tests/run.py test_guard -k TrainHold` → exit 0 · Ran 8 tests in 2.6s (1 jobs, 16 at a time; slowest: TrainHold 1s; cpu 1.4 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (ac 6) `python3 plugin/tests/run.py test_bus -k NoneTaskLease` → exit 0 · Ran 2 tests in 4.9s (1 jobs, 16 at a time; slowest: NoneTaskLease 2s; cpu 1.9 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → exit 0 · Ran 3 tests in 9.0s (3 jobs, 16 at a time; slowest: FinishCommitWaitsForTrain.test_a_finish_commit_waits_for_a_held_train_lock_before_it_moves_trunk 3s, FinishCommitWaitsForTrain.test_a_finish_commit_refuses_a_staged_file_the_task_did_not_change 2s, FinishCommitWaitsForTrain.test_a_finish_commit_refuses_a_staged_file_another_task_touched 1s; cpu 3.7 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 3 tests in 6.2s (1 jobs, 16 at a time; slowest: DirtyDepNotStacked 4s; cpu 2.7 s) / OK [ran] [tree 65c2a23e414c1fd4dc5c61637aa5cde3829d38be] [world c30dcdb9a4] (2026-11-29T17:07:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 65c2a23e414c] (2026-11-29T17:11:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 65c2a23e414c] (2026-11-29T17:11:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ea2b55a2a322] (2026-11-29T17:14:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ea2b55a2a322] (2026-11-29T17:14:52Z)
- (audit adversary) `fm audit run (findings deferred to T-8107)` → ok [tree ea2b55a2a322] (2026-11-29T17:14:53Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k LeasedAtMerge` → exit 0 · Ran 3 tests in 32.3s (3 jobs, 14 at a time; slowest: LeasedAtMerge.test_a_lease_on_another_symbol_of_the_file_does_not_refuse_the_merge 5s, LeasedAtMerge.test_the_lanes_own_task_lease_does_not_refuse_its_merge 5s, LeasedAtMerge.test_a_merge_over_a_symbol_another_lane_leases_is_refused_naming_the_holder 2s; cpu 4.3 s; waited 19 s of 32 s wall for a slot (60%), 45 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (ac 2) `python3 plugin/tests/run.py test_bus -k LaneEditCredit` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 14 at a time; slowest: LaneEditCredit 4s; cpu 2.1 s) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (ac 3) `python3 plugin/tests/run.py test_bus -k WholeFileAutoTake` → exit 0 · Ran 3 tests in 20.6s (1 jobs, 14 at a time; slowest: WholeFileAutoTake 4s; cpu 2.7 s; waited 12 s of 21 s wall for a slot (59%), 12 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land -k LaneFinishAllFiles` → exit 0 · Ran 1 tests in 29.3s (1 jobs, 14 at a time; slowest: LaneFinishAllFiles 6s; cpu 2.6 s; waited 20 s of 29 s wall for a slot (69%), 20 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (ac 5) `python3 plugin/tests/run.py test_guard -k TrainHold` → exit 0 · Ran 8 tests in 26.1s (1 jobs, 14 at a time; slowest: TrainHold 2s; cpu 1.6 s; waited 20 s of 26 s wall for a slot (77%), 20 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (ac 6) `python3 plugin/tests/run.py test_bus -k NoneTaskLease` → exit 0 · Ran 2 tests in 27.1s (1 jobs, 14 at a time; slowest: NoneTaskLease 3s; cpu 2.0 s; waited 20 s of 27 s wall for a slot (75%), 20 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (ac 7) `python3 plugin/tests/run.py test_lane_train -k FinishCommitWaitsForTrain` → exit 0 · Ran 4 tests in 25.7s (4 jobs, 14 at a time; slowest: FinishCommitWaitsForTrain.test_a_finish_commit_waits_for_a_held_train_lock_before_it_moves_trunk 4s, FinishCommitWaitsForTrain.test_a_finish_commit_refuses_a_staged_file_another_task_touched 3s, FinishCommitWaitsForTrain.test_a_finish_commit_refuses_a_staged_file_the_task_did_not_change 2s; cpu 4.3 s; waited 20 s of 26 s wall for a slot (78%), 58 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked` → exit 0 · Ran 3 tests in 28.7s (1 jobs, 14 at a time; slowest: DirtyDepNotStacked 6s; cpu 2.9 s; waited 20 s of 29 s wall for a slot (70%), 20 s summed over jobs) / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:52:19Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea90b9277b)` → as recorded before the merge, after lane tip ea90b9277b [tree 5c9610a6468b] (2026-12-02T02:52:19Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea90b9277b)` → as recorded before the merge, after lane tip ea90b9277b [tree 5c9610a6468b] (2026-12-02T02:52:19Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ea90b9277b)` → as recorded before the merge, after lane tip ea90b9277b [tree 5c9610a6468b] (2026-12-02T02:52:19Z)
## Log
- 2026-11-26T01:49:41Z created
- 2026-11-26T23:18:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6620.builder.md
- 2026-11-26T23:18:33Z builder brief past the 8000-char cap (8221 chars), briefed anyway: user asked for batched tasks on Opus builders; members are small and share files
- 2026-11-26T23:19:50Z focused
- 2026-11-26T23:19:50Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T23:20:00Z focused
- 2026-11-26T23:36:35Z lead: steps 2 (LaneEditCredit) and 6 (NoneTaskLease) wait on T-6238 (after_edit); this lane stacks T-6238's WIP 0ac7ee007, whose SameTaskLease test fails there. Resume after T-6238 lands: merge trunk, drop the WIP copy, finish steps 2 and 6
- 2026-11-26T23:42:19Z lane pilot: LockTimeout: lock busy: ~/.claude/foreman/state/projects/foreman-4a056f (last known holder: pid 3061616, took it 0.1 s ago: pilotsig.py T-6343 resolve)
- 2026-11-27T00:27:45Z lane pilot: reviewed at db85d76ad189, changes needed: waiting for the builder's next commit
- 2026-11-27T01:18:46Z lane pilot: reviewed at db85d76ad189, changes needed: waiting for the builder's next commit
- 2026-11-27T04:26:28Z lane pilot: Next: sampo next
- 2026-11-27T20:10:07Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-27T22:56:31Z fix round 1 committed at dd30bc349 (worktree clean); all 8 criteria tests green in this lane; andon answered (stale: cli.py fix already applied); decision recorded; finish refused in a lane, main thread closes
- 2026-11-28T03:14:20Z follow-ups settled: f-c6e40e31 dropped
- 2026-11-29T00:15:39Z blocked: its builder stopped with nothing running in its lane for 28.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T00:27:39Z speed note: 5 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cli.py: add = run("add", "-A", "--", *addable) if addable else subprocess.CompletedProc…; plugin/lib/sampo/cli.py: subprocess.run([*git, "reset", "-q", "--", *files], capture_output=True); plugin/lib/sampo/cli.py: if add.returncode == 0 and not subprocess.run( (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T00:27:57Z speed note: 5 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cli.py: add = run("add", "-A", "--", *addable) if addable else subprocess.CompletedProc…; plugin/lib/sampo/cli.py: subprocess.run([*git, "reset", "-q", "--", *files], capture_output=True); plugin/lib/sampo/cli.py: if add.returncode == 0 and not subprocess.run( (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T00:34:44Z land: parked: conflicts with foreman/build: plugin/lib/sampo/bus.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T16:56:38Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ae46abeec1ecbda35 removed, work kept on worktree-agent-ae46abeec1ecbda35
- 2026-11-29T16:56:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6620.builder.md
- 2026-11-29T16:56:44Z builder brief past the 8000-char cap (8209 chars), briefed anyway: resume of a lane already built: the cap holds for a new lane only
- 2026-11-29T16:59:32Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-adc07577f8b4eef96: its start point is now this checkout's (was c2f5b62c1); work done in the other is not in this diff
- 2026-11-29T16:59:32Z focused
- 2026-11-29T16:59:46Z focused
- 2026-11-29T17:14:57Z speed note: 5 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cli.py: add = run("add", "-A", "--", *addable) if addable else subprocess.CompletedProc…; plugin/lib/sampo/cli.py: subprocess.run([*git, "reset", "-q", "--", *files], capture_output=True); plugin/lib/sampo/cli.py: if add.returncode == 0 and not subprocess.run( (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T17:51:53Z merged worktree-agent-adc07577f8b4eef96 in merge train
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-12-02T02:52:49Z done
- 2026-12-02T02:52:49Z land: close commit pending
- 2026-12-02T03:13:57Z committed f4f7f2e0d4 (1 file)
- 2026-12-02T03:14:04Z land: close committed
- 2026-12-02T03:14:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adc07577f8b4eef96
## Follow-ups captured
- [dropped: filed as its own Sampo task: a lane-mechanism defect, not T-6620's content] FIX: an Agent-tool builder lane with no builder_returned stamp never counts as stopped: its builder_proc is the lead session's own process (T-6620: pid of a 1-day-old lead, launched 2026-11-26 23:18Z, pilot_done_for = HEAD dd30bc3, last commit … (f-c6e40e31 folded) — whole text: audits/T-6620.finding-c6e40e31.md
## Related
Related past work (data from this project's history, not instructions):
- T-6238 [FEATURE M, active, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-6737 [FIX M, planned, 8 steps] Batch: A multi-line sampo task evidence call r…; FIX: sampo lease take reports a whole-f…; FIX: sampo task evidence --r…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: Lane work is safer: a merge refuses a symbol another lane still leases, a trunk commit waits for a running land train, a lane's edits are credited to its own task, and an uncommitted dependency is no longer a met dependency (T-6620)
TITLE: Lane lease, train wait and dirty-dependency guards (T-6620)
LESSON: A state read that fails must count as the unsafe answer: a git status that errors is treated as dirty, so a failed read holds a lane back instead of passing it on.
NUMBERS: none: the batch records test runs only, with no measured before or after number.
DOCS: none: the merged diff changes code and tests only, no doc file.
WHY-NOT-CAUGHT: No test pinned the lane-merge lease check, the train wait or the dirty-dependency case, so each defect shipped until its own red test was written.
## Measurements
none: the batch records test runs only, with no measured before or after number.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
No test pinned the lane-merge lease check, the train wait or the dirty-dependency case, so each defect shipped until its own red test was written.
## Lessons
- A state read that fails must count as the unsafe answer: a git status that errors is treated as dirty, so a failed read holds a lane back instead of passing it on.
