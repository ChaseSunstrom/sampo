---
id: T-5380
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_accept_shape.py, plugin/tests/test_accept_batch.py, docs/map/files-lib-4.md, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-19T17:20:07Z
updated: 2026-11-22T10:21:46Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-19T17:21:29Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_accept_shape.py, plugin/tests/test_accept_batch.py, docs/map/files-lib-4.md, CHANGELOG.md]
inferred_deps: [T-3137]
inferred_why: T-3137: named in its request
group: merge and test speed
lane_stop: merged 2026-11-21T21:02:58Z
review_tree: 6c49cc4b4599
verified: strong
unproven: [docs, perf-typed]
---
# PERF: a lane check's repo-shape stage runs once for the lanes waiting on it, on one merged scratch tree (slice of T-3137)
## Raw request
> T-3137 (user): invent new tech so merges happen very quickly, still making sure everything works. Slice: 2026-11-19 ~74 lanes sat 'shape queued' behind 3 shape slots, each running the same six repo-wide modules (test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv) in its own tree, ~15 min each under the 8-core cap: about 6 hours before any long check. T-4528 already batches the long check.
## Interpretation
Reading 1: batch the shape stage across the lanes waiting for it, one run on a merged tree, solo on red (as T-4528 does for the long check). Reading 2: skip the shape stage and let the batch long check hold the shape classes (ruled out: a shape red would cost a long batch run; T-4563 put shape first for that). Reading 1 chosen.
## Assumptions (confidence)
## Acceptance criteria
- [x] lanes queued for the shape stage are checked as one batch: one run of the repo-shape modules on a scratch tree with their branches merged marks every member green at its tip; a red or cut batch marks nothing and each lane runs its own stage; a lane that conflicts is left out of the batch — verify with `python3 plugin/tests/run.py test_accept_shape test_accept_batch`
- [x] a lane whose shape stage a batch already cleared at its tip runs no shape modules when it takes its slot, and a moved tip is judged by none of it — verify with `python3 plugin/tests/run.py test_accept_shape test_accept_check`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: reuse T-4528's batch machinery (_batch_peers-style pick, _merge_in, c.scratch_tree, _rebuilding, _mark_members) for the shape stage: the lane that takes a shape slot merges the shape-queued peers into one scratch tree, runs the shape modules once; green marks every member's check_shape at its tip, red/cut marks nothing (each runs solo) — fails if: a member's red is hidden by another's change (red falls back solo, and each member still has its own long check). 2) Do less: only raise SAMPO_SHAPE_RUNS — fails: CPU-bound under the 8-core cap, the same work in the same time. 3) Fold the shape modules into the long batch check and skip per-lane shape when batched — fails if: a shape red then costs a whole long batch run, the reason T-4563 put shape first. Choice 1 (80%): a known pattern with tests to copy; N lanes cost one shape run when green.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_lane_train.py, plugin/tests/test_lane_land.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py; past FIXes T-2895, T-2911, T-2933, T-2944, T-2949.
## Execution prompt
## Steps
1. [x] Failing tests in test_accept_shape: batch green marks all members, red falls back solo, conflict left out, cleared lane skips its stage, moved tip ignored
2. [x] Shape batch in train.py beside _batch_check (reuse _batch_peers-style peer pick, _merge_in, c.scratch_tree, _rebuilding), wired into _accept_check_child's shape stage; map bullet and CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-19T17:54:57Z steps 2/2 done
- git: worktree-agent-acb0e05380568ccbb; 1 uncommitted: plugin/tests/test_accept_shape.py
- touched since last checkpoint: plugin/lib/sampo/train.py, docs/map/files-lib-6.md, plugin/tests/test_accept_shape.py
## Docs impact
docs/map/files-lib-6.md (the `_shape_run` bullet)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_accept_shape test_accept_batch` → exit 0 · Ran 8 tests in 19.3s (8 jobs, 8 at a time; slowest: Grouping.test_the_batch_is_capped 5s, Grouping.test_the_waiting_lanes_skip_their_own_run_on_taking_the_turn 2s, Grouping.test_a_lane_whose_check_is_not_waiting_is_not_in_the_batch 2s; cpu 12.9 s; waited 9 s of 19 s wall for a slot (47%), 31 s summed over jobs); 36 more green in the cache / OK [ran] [tree eafd2aa7a4aa] [world c30dcdb9a4] (2026-11-19T17:28:07Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape test_accept_batch` → exit 0 · Ran 8 tests in 19.3s (8 jobs, 8 at a time; slowest: Grouping.test_the_batch_is_capped 5s, Grouping.test_the_waiting_lanes_skip_their_own_run_on_taking_the_turn 2s, Grouping.test_a_lane_whose_check_is_not_waiting_is_not_in_the_batch 2s; cpu 12.9 s; waited 9 s of 19 s wall for a slot (47%), 31 s summed over jobs); 36 more green in the cache / OK [ran] [tree eafd2aa7a4aa] [world c30dcdb9a4] (2026-11-19T17:28:07Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_accept_batch` → exit 0 · Ran 2 tests in 13.0s (1 jobs, 8 at a time; slowest: ShapeQueued 3s; cpu 7.0 s); 42 more green in the cache / OK [ran] [tree c69865931c34] [world c30dcdb9a4] (2026-11-19T17:40:51Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape test_accept_check` → exit 0 · Ran 9 tests in 16.4s (4 jobs, 8 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 3s, SizedDeadline 3s, Queued.test_with_two_slots_a_third_check_is_queued_behind_the_two_running 2s; cpu 10.4 s; waited 7 s of 16 s wall for a slot (40%), 14 s summed over jobs); 100 more green in the cache / OK [ran] [tree c69865931c34] [world c30dcdb9a4] (2026-11-19T17:41:11Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_accept_batch test_accept_check test_cargo_lanes test_scratch_root` → exit 0 · Ran 172 tests in 1974.4s (61 jobs, 4 at a time; slowest: Review 6s, ShapeBatch.test_the_batch_is_capped 4s, ShapeBatch.test_a_cleared_lane_leaves_the_shape_queue_at_once_and_goes_to_its_long_check 4s; cpu 79.9 s; waited 1958 s of 1974 s wall for a slot (99%), 7333 s summed over jobs); 20 more green in the cache / OK [ran] [tree 6c49cc4b4599] [world c30dcdb9a4] (2026-11-19T18:41:32Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape -k ShapeBatch -k CheckTurnUntil` → exit 0 · Ran 20 tests in 26.3s (18 jobs, 4 at a time; slowest: ShapeBatch.test_the_batch_is_capped 4s, ShapeBatch.test_a_cleared_lane_leaves_the_shape_queue_at_once_and_goes_to_its_long_check 3s, ShapeBatch.test_the_batch_run_gets_a_wall_of_its_own_and_a_lanes_own_stage_the_default 2s; cpu 14.1 s; waited 20 s of 26 s wall for a slot (77%), 60 s summed over jobs) / OK [ran] [tree 6c49cc4b4599] [world c30dcdb9a4] (2026-11-19T18:42:08Z)
- (audit intent) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve with nits: repo-shape stage runs once on a merged scratch; _mark_members guards the claim, tip and pid races; a red or cut run falls back to solo; LOW the batch scaffolding (train.py:4087-4295) duplicates _batch_once [tree 7f18b1f144a7] (2026-11-22T03:50:36Z)
- (audit adversary) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve with nits: repo-shape stage runs once on a merged scratch; _mark_members guards the claim, tip and pid races; a red or cut run falls back to solo; LOW the batch scaffolding (train.py:4087-4295) duplicates _batch_once [tree 7f18b1f144a7] (2026-11-22T03:50:37Z)
- (audit edge) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve with nits: repo-shape stage runs once on a merged scratch; _mark_members guards the claim, tip and pid races; a red or cut run falls back to solo; LOW the batch scaffolding (train.py:4087-4295) duplicates _batch_once [tree 7f18b1f144a7] (2026-11-22T03:50:37Z)
- (audit operator) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve with nits: repo-shape stage runs once on a merged scratch; _mark_members guards the claim, tip and pid races; a red or cut run falls back to solo; LOW the batch scaffolding (train.py:4087-4295) duplicates _batch_once [tree 7f18b1f144a7] (2026-11-22T03:50:38Z)
- (audit maintainer) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve with nits: repo-shape stage runs once on a merged scratch; _mark_members guards the claim, tip and pid races; a red or cut run falls back to solo; LOW the batch scaffolding (train.py:4087-4295) duplicates _batch_once [tree 7f18b1f144a7] (2026-11-22T03:50:38Z)
- (audit intent) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: the scratch-tree batch, the skip for a cleared lane and the moved-tip rule match both criteria [tree 8d6088ac117c] (2026-11-22T04:09:42Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: claims are taken under the brief lock; a dead or reused-pid leader's claim is ignored [tree 8d6088ac117c] (2026-11-22T04:09:43Z)
- (audit edge) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: LOW a lane claimed by a live leader can still take a freed slot and rerun its stage (waste, not a wrong mark) [tree 8d6088ac117c] (2026-11-22T04:09:43Z)
- (audit operator) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: MEDIUM the until check rescans the task directory every 0.5 s in each waiting process; captured as a follow-up; CHANGELOG has no line for the batching [tree 8d6088ac117c] (2026-11-22T04:09:44Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: LOW _shape_peers and _shape_batch_once copy the T-4528 batch code; one test sleeps 1.5 s [tree 8d6088ac117c] (2026-11-22T04:09:44Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_shape test_accept_batch` → exit 0 · Ran 52 tests in 212.3s (45 jobs, 16 at a time; slowest: ShapeBatch.test_the_batch_is_capped 5s, Grouping.test_the_batch_is_capped 4s, ShapeQueued 4s; cpu 50.8 s; waited 198 s of 212 s wall for a slot (93%), 2044 s summed over jobs) / OK [ran] [tree 31bcbeee97ac] [world c30dcdb9a4] (2026-11-22T05:52:20Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_shape test_accept_check` → exit 0 · Ran 76 tests in 39.2s (29 jobs, 16 at a time; slowest: Review 8s, Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, Queued.test_with_two_slots_a_third_check_is_queued_behind_the_two_running 3s; cpu 38.9 s; waited 26 s of 39 s wall for a slot (67%), 231 s summed over jobs); 42 more green in the cache / OK [ran] [tree 31bcbeee97ac] [world c30dcdb9a4] (2026-11-22T05:52:20Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 31bcbeee97ac] [world c30dcdb9a4] (2026-11-22T05:52:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7bc91329)` → as recorded before the merge, after lane tip c7bc91329 [tree 31bcbeee97ac] (2026-11-22T05:52:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7bc91329)` → as recorded before the merge, after lane tip c7bc91329 [tree 31bcbeee97ac] (2026-11-22T05:52:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7bc91329)` → as recorded before the merge, after lane tip c7bc91329 [tree 31bcbeee97ac] (2026-11-22T05:52:20Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7bc91329)` → as recorded before the merge, after lane tip c7bc91329 [tree 31bcbeee97ac] (2026-11-22T05:52:20Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c7bc91329)` → as recorded before the merge, after lane tip c7bc91329 [tree 31bcbeee97ac] (2026-11-22T05:52:20Z)
## Log
- 2026-11-19T17:20:07Z created
- 2026-11-19T17:20:20Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_accept_shape test_accept_batch`
- 2026-11-19T17:20:22Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_accept_shape test_accept_check`
- 2026-11-19T17:20:23Z set priority=urgent
- 2026-11-19T17:21:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5380.builder.md
- 2026-11-19T17:21:29Z focused
- 2026-11-19T17:21:29Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-19T17:42:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-21T21:02:58Z merged worktree-agent-acb0e05380568ccbb in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T03:27:38Z scope: plugin/lib/sampo/core.py (4 lines), plugin/tests/test_cargo_lanes.py, plugin/tests/test_scratch_root.py and docs/map/files-lib-6.md follow the merged-scratch change's shared helper and its map line; reviewed in merge bf0ff174a's audits
- 2026-11-22T05:52:31Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:52:39Z done
- 2026-11-22T05:52:47Z committed ce5f7a55e (1 file)
- 2026-11-22T05:52:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acb0e05380568ccbb
- 2026-11-22T10:21:46Z not reverted: test_guard.KnownVars, test_run.EnvClassified already fail on bf0ff174a's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3138 [PERFORMANCE L, blocked, 4 steps] Fast merges: seconds-to-minutes instead of an hour, still proven: a runtime map of what each hook loads, content-hashed test res…
- T-4528 [PERFORMANCE M, done, 3 steps] PERF: accepted lanes land at about two an hour: each lane's own affected check runs… — lesson: a serial queue of near-identical che…
- T-4947 [PERFORMANCE S, done, 2 steps] PERF: sampo lane accept's repo-shape stage (train._shape_stage, T-4563) runs before the… — lesson: Every stage a detached per-lane …
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests…
## Close fields
CHANGELOG: A lane check's repo-shape stage runs once for the lanes waiting on it, on one merged scratch tree, marking each member green at its tip; a red or cut batch runs each lane alone (T-5380).
TITLE: Shape stage batches waiting lanes into one merged-tree run (T-5380)
LESSON: A queue's stage needs the same batch-and-fall-back-solo shape as its long check, or the cheap stage becomes the bottleneck at N lanes.
NUMBERS: shape runs for N waiting lanes: N → 1 when green, N + 1 when red (test stubs); before: about 7 shape verdicts in 2 hours with ~70 lanes queued under the 8-core cap
DOCS: docs/map/files-lib-6.md (the `_shape_run` bullet)
WHY-NOT-CAUGHT: none: the long check was batched (T-4528) but the shape stage in front of it was not, which only showed once ~70 lanes queued at once
## Measurements
shape runs for N waiting lanes: N → 1 when green, N + 1 when red (test stubs); before: about 7 shape verdicts in 2 hours with ~70 lanes queued under the 8-core cap
## Why not caught
none: the long check was batched (T-4528) but the shape stage in front of it was not, which only showed once ~70 lanes queued at once
## Lessons
- A queue's stage needs the same batch-and-fall-back-solo shape as its long check, or the cheap stage becomes the bottleneck at N lanes.
## Files touched
- plugin/tests/test_accept_shape.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
- plugin/tests/test_cargo_lanes.py
- plugin/tests/test_scratch_root.py
- plugin/lib/sampo/core.py
