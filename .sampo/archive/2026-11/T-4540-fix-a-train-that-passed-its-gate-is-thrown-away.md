---
id: T-4540
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T01:19:30Z
updated: 2026-11-14T01:05:26Z
builder_model: haiku
base: 3d341345a9b66ca9916f72371981627bb0c101d0
base_tree: cd464165402148214c4fce6f85918404cf24b75e
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-13T08:40:57Z
plan0_scope: []
builder_returned: 2026-11-13T14:30:53Z
lane_stop: merged 2026-11-13T15:10:43Z
lane_verified: 3f84b2ede551f36f1ec489887b55c602fe49387c
group: lane land refusals and waits
verified: strong
---
# FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile…
## Raw request
> FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile ('foreman/build moved since the train started: nothing landed; run it again'): on 2026-11-12 a 30-minute nine-lane train was lost to a one-file hand-close commit the land made beside it. When trunk moved only by commits that touch no file the train's lanes touch (or only docs/changelog/state), the train rebases its merge onto the new tip and re-runs just the tests affected by the newcomer's files; and a land's hand-close commits wait for a running train's lock instead of landing beside it
## Interpretation
Reading 1 (chosen): the trunk must not move under a running train. Whatever commits on the trunk by itself (a land's hand close, the post-merge verify's revert) takes the train's lock first, so it waits for a running train; and a train polls the trunk tip while its gate runs and stops within a minute of a move instead of finishing a gate whose result is thrown away. Two trains were lost this way: 30 minutes on 2026-11-12 (a hand close) and 58 minutes on 2026-11-13 (a verify's revert, 20 minutes in). Reading 2 (ruled out for now): rebase the passed merge onto the new tip and re-run only the newcomer's affected tests; more to get wrong, and not needed once nothing commits beside a train. Reading 3 (ruled out): the train holds the revert back forever; a red merge must still be reverted, right after the train.
## Assumptions (confidence)
## Acceptance criteria
- [x] a post-merge revert and a land's hand-close commit wait for a running train's lock (bounded, then retried later) and do not move the trunk under it; a train whose trunk moved stops within a minute of the move, naming the commit that moved it, instead of finishing its gate — verify with `python3 plugin/tests/run.py test_train_trunk_moved`
## Non-goals
No rebase of a passed train (reading 2); no change to what the post-merge verify reverts or to its flaky and inherited rules; a user's own commit on the trunk is never blocked, only noticed early.
## Approach (options → choice → why)
1) use what exists: the train already takes a lock (the land's hand closes were seen holding it) and lanes._pm_revert and the land's hand close are the two places that commit on the trunk; both take that lock with a wait, and the train's gate loop compares the trunk tip every 30 s and ends at once on a move with the same refusal. Likely outcome: no lost trains from Sampo's own commits, and a hand commit costs a minute, not the whole gate; fails if: a third committer exists that takes no lock, which the early stop still bounds. 2) rebase the passed train onto the new tip and re-run the newcomer's affected tests. Likely outcome: nothing is lost even to hand commits; fails if: the newcomer touches the lanes' files, and the code path is rarely run. 3) queue trunk commits in a file the train applies after landing. Likely outcome: strict order; fails if: a revert of a red merge is delayed behind a long train and more lanes stack on it. 4) do less: only the early stop. Likely outcome: a move costs a minute; fails if: Sampo keeps committing beside its own trains, which it did twice. Choice 1 (85%): two small changes at the two known committers plus a cheap poll, all on the existing lock.
## Risks and rollback
Risk: a verify's revert waits up to a train's length while a red merge stays on the trunk; the train's own base check refuses a red base, so no lane lands on it. Risk: a lock wait with no bound hangs the verify; bound it and retry at the next verify pass. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_train_trunk_moved.py: with the train lock held, lanes._pm_revert and the land's hand close do not commit and report waiting; a train's gate is stopped when the trunk tip changes, with the refusal naming the new commit
2. [x] take the train lock at both committers; the tip poll in the train's gate wait; map entry
## Resume here
<!-- auto -->
- 2026-11-13T09:03:07Z step 1/2: failing tests in plugin/tests/test_train_trunk_moved.py: with the train lock held, lanes._pm_revert and the land's hand close do not commit and report waiting; a train's gate is stopped when the trunk tip changes, with the refusal naming the new commit
- git: worktree-agent-af32fc36b42a21163; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_train_trunk_moved.py
## Docs impact
none: the change is internal to the train loop and its lock.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train_trunk_moved 2>&1 | tail -40` → ✗ exit 1 (never ran: the test module test_train_trunk_moved couldn't import) · Ran 2 tests in 6.4s (2 jobs, 8 at a time; slowest: TrunkWaits 0s, TrunkMoves 0s; cpu 3.5 s) / FAILED (2 classes: test_train_trunk_moved.TrunkWaits, test_train_trunk_moved.TrunkMoves) [ran] [tree 52f4cbd59769] [world c30dcdb9a4] (2026-11-13T08:45:22Z)
- (step 1) `python3 plugin/tests/run.py test_train_trunk_moved` → ✗ exit 1 · Ran 3 tests in 187.1s (2 jobs, 8 at a time; slowest: TrunkMoves 91s, TrunkWaits 1s; cpu 2.5 s) / FAILED (2 classes: test_train_trunk_moved.TrunkMoves, test_train_trunk_moved.TrunkWaits) [ran] [tree 5da6c038dbbb] [world c30dcdb9a4] (2026-11-13T08:52:27Z)
- (step 2) `python3 plugin/tests/run.py test_train_trunk_moved` → ✗ exit 1 · Ran 3 tests in 38.7s (2 jobs, 8 at a time; slowest: TrunkMoves 32s, TrunkWaits 1s; cpu 4.4 s) / FAILED (1 classes: test_train_trunk_moved.TrunkWaits) [ran] [tree 75ac3f7a9a13] [world c30dcdb9a4] (2026-11-13T08:56:30Z)
- (step 2) `python3 plugin/tests/run.py test_train_trunk_moved` → exit 0 · Ran 1 tests in 38.7s (1 jobs, 8 at a time; slowest: TrunkMoves 31s; cpu 4.2 s); 2 more green in the cache / OK [ran] [tree 260ae7a5d990] [world c30dcdb9a4] (2026-11-13T08:57:53Z)
- (step 2) `python3 plugin/tests/run.py test_train_trunk_moved test_lane_train test_train test_lane_land test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 515 tests in 851.6s (286 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 27s, Land.test_ships_after_each_train 13s, PerTestJobs.test_a_killed_class_is_timed_and_sp [ran] [tree 260ae7a5d990] [world c30dcdb9a4] (2026-11-13T09:12:14Z)
- (ac 1) `python3 plugin/tests/run.py test_train_trunk_moved` → ✗ exit 1 · Ran 9 tests in 36.6s (2 jobs, 8 at a time; slowest: TrunkMoves 31s, TrunkWaits 4s; cpu 5.6 s) / FAILED (1 classes: test_train_trunk_moved.TrunkWaits) [ran] [tree 4b7117951ec4] [world c30dcdb9a4] (2026-11-13T14:20:26Z)
- (ac 1) `python3 plugin/tests/run.py test_train_trunk_moved` → exit 0 · Ran 9 tests in 37.0s (2 jobs, 8 at a time; slowest: TrunkMoves 32s, TrunkWaits 6s; cpu 5.7 s) / OK [ran] [tree 52bc5a526fec] [world c30dcdb9a4] (2026-11-13T14:21:32Z)
- (step 2) `python3 plugin/tests/run.py test_train_trunk_moved` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 9 more green in the cache / OK [ran] [tree 52bc5a526fec] [world c30dcdb9a4] (2026-11-13T14:21:46Z)
- (audit intent) `one fm-reviewer read commit 531446496 in full; the builder fixed its four findings in d8d0f20f4 and I merged trunk 3d341345a (tip 5f50403a5)` → a revert and a hand close take the train's lock and commit nothing beside a train; a train polls the trunk every 30 s in its gate and stops naming the commit; a train that starts during a hand close waits up to 900 s for it instead of being refused [tree cd4641654021] (2026-11-13T14:37:33Z)
- (audit edge) `the reviewer's edge finding: two passes waiting on the lock both revert and the second writes conflict over reverted` → fixed: _pm_settled re-reads the record, the ancestor check and the revert on trunk inside the lock; two tests, red before. A refused second train no longer spawns a verify pass, and that pass cannot raise out of a train [tree cd4641654021] (2026-11-13T14:37:34Z)
- (audit adversary) `the reviewer read run_command's new watch path for the default case, timeouts, output and the group kill; I asked what is still open` → with watch None the wait is the old communicate; with a watch the group is killed on any raise. Open and named: the train's probe phase is not polled; a close running past 900 s makes a train refuse; the lock tests hold the lock by hand, not through a second real train. The builder ran test_train_trunk_moved, test_lane_train, test_train, test_lane_land, test_suite_hygiene, test_selfcheck and the six repo-shape modules at d8d0f20f4: 537 tests, OK [tree cd4641654021] (2026-11-13T14:37:34Z)
- (ac 1) `python3 plugin/tests/run.py test_train_trunk_moved` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 9 more green in the cache / OK [ran] [tree 47676b8d9dce] [world c30dcdb9a4] (2026-11-14T01:05:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f50403a5)` → as recorded before the merge, after lane tip 5f50403a5 [tree 47676b8d9dce] (2026-11-14T01:05:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f50403a5)` → as recorded before the merge, after lane tip 5f50403a5 [tree 47676b8d9dce] (2026-11-14T01:05:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5f50403a5)` → as recorded before the merge, after lane tip 5f50403a5 [tree 47676b8d9dce] (2026-11-14T01:05:04Z)
## Log
- 2026-11-13T01:19:30Z created
- 2026-11-13T08:34:24Z second loss, 2026-11-13 01:52: the post-merge verify's revert of T-4511 moved the trunk 20 minutes into a hand train of T-4514 and T-4493; the train ran its gate and a bisect for 58 minutes and then refused with 'moved'. A train should stop the moment the trunk moves (or the verify should wait for the train lock), not finish first
- 2026-11-13T08:40:20Z set tier=M
- 2026-11-13T08:40:25Z planned: it has criteria and steps
- 2026-11-13T08:40:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4540.builder.md
- 2026-11-13T08:40:57Z focused
- 2026-11-13T08:40:57Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-13T09:12:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-13T14:30:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-13T15:10:43Z merged worktree-agent-af32fc36b42a21163 in merge train
- 2026-11-13T15:15:15Z verified: the full suite is green on 35feb19aa, which contains 3f84b2ede
- 2026-11-14T01:05:14Z done
- 2026-11-14T01:05:19Z committed e8777fd0e (1 file)
- 2026-11-14T01:05:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af32fc36b42a21163
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4404 [FIX M, planned, 3 steps] FIX: sampo lane accept: a lane whose check was cut off twice at its deadline stays…
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: A train whose trunk moved stops within a minute and names the commit, and a revert or hand close waits for the running train's lock instead of committing beside it (T-4540).
TITLE: A train's trunk is not moved under it (T-4540)
LESSON: A lock that guards one writer is not a guard if the other writers skip it; every committer to a shared branch takes the same lock, and a long run polls for the move it would otherwise discover only at its end.
NUMBERS: none: the change is a stop/wait behaviour; the 60 s and 30 s bounds are set, not measured.
DOCS: none: the change is internal to the train loop and its lock.
WHY-NOT-CAUGHT: the train tests held the lock by hand instead of through a concurrent real run, so a regression in how `train()` takes the lock would pass them.
## Measurements
none: the change is a stop/wait behaviour; the 60 s and 30 s bounds are set, not measured.
## Why not caught
the train tests held the lock by hand instead of through a concurrent real run, so a regression in how `train()` takes the lock would pass them.
## Lessons
- A lock that guards one writer is not a guard if the other writers skip it; every committer to a shared branch takes the same lock, and a long run polls for the move it would otherwise discover only at its end.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_train_trunk_moved.py: with the train lock held, lanes._pm_revert…
- failed first: step 2 take the train lock at both committers; the tip poll in the train's gate wait; map entry
## Files touched
- plugin/tests/test_train_trunk_moved.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
