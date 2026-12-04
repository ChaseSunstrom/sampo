---
id: T-5934
type: PERFORMANCE
tier: L
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/core.py, plugin/tests/test_train.py]
depends_on: [T-5935]
source: discovered
created: 2026-11-22T19:00:13Z
updated: 2026-11-30T19:23:16Z
asked: derived
planned_by: run-plan
rival_at: 2026-11-29T20:39:19Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness, ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: 699b4a344a8000833a7c054660c011c0119dcd73
base_tree: 55df1c98714de051a31857855ca8dc9e15c1eb7f
plan0_at: 2026-11-29T22:24:52Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/core.py]
builder_model: haiku
review_tree: afc187c8c11e
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T23:11:56Z
changes_asked_tree: afc187c8c11e
ptier: risky
ptier_why: claimed L; sensitive: verify=False
verified: strong
unproven: [perf-typed]
builder_returned: 2026-11-29T23:03:23Z
returned_tip: 88ad6bf740c83af1151bc70ba05c36509570d1df
pilot_tip: 6c4444989a94c51917552b51f3e4b96282af1ee7
pilot_inputs: 2940ce55c5d2b7506dbca966db78b7de61a5d0f86076d13e3ea47acf378ff952
pilot_code: 726a5b58a5c8
pilot_ok: [intent:6c4444989a94c51917552b51f3e4b96282af1ee7, maintainer:6c4444989a94c51917552b51f3e4b96282af1ee7]
pilot_reason: 
pilot_for: 2026-11-29T23:03:23Z
pilot_done_at: 2026-11-30T04:28:16Z
pilot_exc_tip: 6c4444989a94c51917552b51f3e4b96282af1ee7
pilot_exc_tries: 1
pilot_exc_code: 726a5b58a5c8
pilot_exc_at: 2026-11-30T04:28:16Z
pilot_started: 1796000144
resolves: [changes_asked@2026-11-30T00:55:45Z, changes_asked@2026-11-30T00:56:04Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
run_kept: ~/.claude/foreman.lanes/T-5934
resume_why: the lane pilot gave up resolving its park; open findings: (adversary): MEDIUM plugin/lib/sampo/train.py:2417 A stacked train gates with no train/running.json: the record is written only at `_Stack.land` (line 2483), and the gating / (adversary): LOW plugin/lib/sampo/train.py:2440 `_publish_stack` writes `stack.json.tmp` with a plain `open(..., 'w')`, which follows a symlink, unlike the lock file that co / +24 more findings (sampo task show T-5934)
recoveries: [run_unfinished@2026-11-30T04:19:27Z]
pilot_done_for: 2026-11-29T23:03:23Z
pilot_done_tip: 6c4444989a94c51917552b51f3e4b96282af1ee7
pilot_outcome: accepted
deferred_to: T-8581
deferred_tree: afc187c8c11e
reviewed_tip: 6c4444989a94c51917552b51f3e4b96282af1ee7
accepted_tip: 6c4444989a94c51917552b51f3e4b96282af1ee7
accepted_at: 1796013620.1
lane_stop: merged 2026-11-30T06:16:40Z
---
# Stacked live trains: train N+1 merges on train N's merged tree and runs its front gate while N's gate runs; N red reruns N+1 on the new base, so trains overlap instead of queueing behind the train lock
## Raw request
> Stacked live trains: train N+1 merges on train N's merged tree and runs its front gate while N's gate runs; N red reruns N+1 on the new base, so trains overlap instead of queueing behind the train lock
## Interpretation
user 2026-11-22 12:58: why can't stuff be merged in parallel? why is it one at a time? Today one train held trunk 4-11 min (gate_s 234/420/666) and nothing else could merge meanwhile. Reading 1: the user wants merges to overlap, so a second ready train runs its gate while the first is still gating. Reading 2: the user wants the single long train to finish faster, because the wait comes from the train's own per-lane holds rather than from queueing. Reading 1 holds for this task's scope, since the brief asks for overlap. The T-5935 replan's measured phase split limits its payoff: T-5900 merged 65 s after its train started, and the 16-lane train's 12.5 min went to 16 per-lane holds (4 at a time) under CPU contention. So overlap alone does not cut the common wait, and Reading 2 is the one the data supports for the hold cost.
## Assumptions (confidence)
## Acceptance criteria
- [x] two ready batches overlap: the second train's gate starts before the first's ends, and a red first train re-gates the second on the corrected base — verify with `python3 plugin/tests/run.py test_train -k Stacked`
## Non-goals
## Approach (options → choice → why)
1. Stacked trains (the brief): train N+1 merges onto N's merged tree and runs its front gate while N's gate runs. Fails if: N goes red often enough that the rerun cost exceeds the queue wait it removes, or a rerun misses a lane so N+1 lands a stale merge. 2. Precompute land holds (T-5935): compute each lane's land_holds at accept, cached by tip sha, so a train only merges and runs the batch gate. Likely outcome: removes the 16 per-lane holds from the train path, but the cache goes stale whenever trunk moves, so holds must be recomputed on base change. 3. use what exists: keep the single train lock and raise the existing 4-at-a-time per-lane hold limit, reusing the shared cargo target (T-4764) for the bench. Likely outcome: cuts the 12.5 min only as far as CPU contention allows, and T-4764 covers Rust only. 4. do less: implement overlap and a red first train that re-gates the second from scratch on the corrected base, with no lane-level reuse or pre-warming. Likely outcome: passes the Stacked criterion and costs extra gate time on red, leaving caching to T-5935. Choice 4 (60%): the measured phase split says the gate is not the long pole, so stacking buys little on today's trains. Option 4 meets the criterion with the least risk to trunk, and option 2 is the larger win to pursue next.
## Risks and rollback
If the stacked merge is wrong, trunk can receive a merge built on a base that a red train N later reverts. The rerun-from-scratch on red is the guard; if that guard misses a lane, N+1 lands stale code. Undo: revert the overlap commit to restore the single train lock, which is the only serialization point, so reverting restores prior behavior exactly. Any train that already landed on a stale base needs a fresh gate on trunk.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lane_train.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] test-first: a fake gate with timings shows train 2 starting during train 1, and train 1 red makes train 2 rerun on the base without train 1's lanes
## Resume here
<!-- auto -->
- 2026-11-29T22:51:50Z steps 1/1 done
- git: foreman/T-5934; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_train.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k Stacked 2>&1 | tail -60` → ✗ exit 1 · Ran 2 tests in 5.7s (1 jobs, 16 at a time; slowest: Stacked 1s; cpu 5.5 s) / FAILED (1 classes: test_train.Stacked) [ran] [tree b554fcd84c30] [world c30dcdb9a4] (2026-11-29T22:28:28Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k Stacked 2>&1 | tail -60` → ✗ exit 1 · Ran 2 tests in 12.2s (1 jobs, 16 at a time; slowest: Stacked 11s; cpu 2.9 s) / FAILED (1 classes: test_train.Stacked) [ran] [tree 6509559529f6] [world c30dcdb9a4] (2026-11-29T22:28:45Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_train -k Stacked 2>&1 | tail -40` → exit 0 · Ran 2 tests in 18.4s (1 jobs, 16 at a time; slowest: Stacked 17s; cpu 4.6 s) / OK [ran] [tree e7e9e100edfb] [world c30dcdb9a4] (2026-11-29T22:32:57Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_train -k Stacked 2>&1 | tail -40` → exit 0 · Ran 2 tests in 18.4s (1 jobs, 16 at a time; slowest: Stacked 17s; cpu 4.6 s) / OK [ran] [tree e7e9e100edfb] [world c30dcdb9a4] (2026-11-29T22:32:57Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_train -k Stacked 2>&1 | tail -15` → exit 0 · Ran 2 tests in 18.2s (1 jobs, 16 at a time; slowest: Stacked 17s; cpu 4.3 s) / OK [ran] [tree e7e9e100edfb] [world c30dcdb9a4] (2026-11-29T22:44:10Z)
- (step 1) `python3 plugin/tests/run.py test_train -k Stacked` → exit 0 · Ran 2 tests in 12.5s (2 jobs, 16 at a time; slowest: Stacked.test_a_red_first_train_makes_the_second_rerun_on_the_new_base 11s, Stacked.test_second_train_gates_while_the_first_gates 6s; cpu 4.7 s) / OK [ran] [tree e7e9e100edfb] [world c30dcdb9a4] (2026-11-29T22:46:21Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_train -k Stacked 2>&1 | tail -15` → exit 0 · Ran 2 tests in 24.1s (2 jobs, 16 at a time; slowest: Stacked.test_a_red_first_train_makes_the_second_rerun_on_the_new_base 11s, Stacked.test_second_train_gates_while_the_first_gates 6s; cpu 5.0 s; waited 11 s of 24 s wall for a slot (46%), 16 s summed over jobs) / OK [ran] [tree 4fa51b0d62d1] [world c30dcdb9a4] (2026-11-29T22:51:14Z)
- (step 1) `python3 plugin/tests/run.py test_train -k Stacked` → exit 0 · Ran 2 tests in 19.5s (2 jobs, 16 at a time; slowest: Stacked.test_a_red_first_train_makes_the_second_rerun_on_the_new_base 11s, Stacked.test_second_train_gates_while_the_first_gates 6s; cpu 4.8 s; waited 7 s of 20 s wall for a slot (36%), 7 s summed over jobs) / OK [ran] [tree 4fa51b0d62d1] [world c30dcdb9a4] (2026-11-29T22:51:40Z)
- (audit intent) `fm-reviewer pass on the diff vs the brief` → LOW: no wall-time before/after; overlap proven by Stacked (2nd gate starts before 1st ends); NUMBERS none: serial path unchanged [tree 4fa51b0d62d1] (2026-11-29T22:51:47Z)
- (audit adversary) `fm-reviewer pass: sinks, pid reuse, TOCTOU` → LOW: a reused pid reads as live, costs a restack not correctness (accepted); no destructive sink added [tree 4fa51b0d62d1] (2026-11-29T22:51:48Z)
- (audit edge) `fm-reviewer pass: lock wait, _mark_green order, restack paths` → MEDIUM: stacked lock wait ends in LockTimeout after 900s = same lock-busy outcome as a serial train (accepted); LOW _mark_green fixed (skipped for stacked runs) [tree 4fa51b0d62d1] (2026-11-29T22:51:48Z)
- (audit operator) `fm-reviewer pass: CPU and always-on cost` → a stacked train runs its gate beside the next: gate CPU doubles for that span; not measured (noted) [tree 4fa51b0d62d1] (2026-11-29T22:51:49Z)
- (audit maintainer) `fm-reviewer pass: test strength` → MEDIUM fixed: test 2 asserts a CLEAN (no BREAK) gate run after the first train's first gate ended [tree 4fa51b0d62d1] (2026-11-29T22:51:49Z)
- (step 1) `python3 plugin/tests/run.py test_train -k Stacked` → exit 0 · Ran 2 tests in 20.8s (2 jobs, 16 at a time; slowest: Stacked.test_a_red_first_train_makes_the_second_rerun_on_the_new_base 12s, Stacked.test_second_train_gates_while_the_first_gates 6s; cpu 4.8 s; waited 13 s of 21 s wall for a slot (62%), 14 s summed over jobs) / OK [ran] [tree 4fa51b0d62d1] [world c30dcdb9a4] (2026-11-29T22:53:03Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k Stacked` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:53:03Z [ran] [tree 4fa51b0d62d1] [world c30dcdb9a4] (2026-11-29T22:57:45Z)
- (audit intent) `fm-reviewer pass per lens (intent, adversary, edge, operator, maintainer) on the final diff; _mark_green ordering and the test-2 CLEAN assertion fixed from review; wider run test_train+test_lane_train+test_train_base_recheck+test_train_trunk_moved: 587 tests, 4 failing (test_lane_train Covered.test_a_green_owner_probe…, Train.test_map_union_follow_up, Train.test_live_land_shape_base_red…, Train.test_map_rewrite_on_both_sides…), each re-run on clean HEAD 6f55c5dc8d and failing there too` → stacked trains gate on the prior train's merged tree; criterion 1 met by Stacked test 1 (second gate starts before first ends) [tree 4fa51b0d62d1] (2026-11-29T22:57:45Z)
- (audit adversary) `fm-reviewer pass per lens (intent, adversary, edge, operator, maintainer) on the final diff; _mark_green ordering and the test-2 CLEAN assertion fixed from review; wider run test_train+test_lane_train+test_train_base_recheck+test_train_trunk_moved: 587 tests, 4 failing (test_lane_train Covered.test_a_green_owner_probe…, Train.test_map_union_follow_up, Train.test_live_land_shape_base_red…, Train.test_map_rewrite_on_both_sides…), each re-run on clean HEAD 6f55c5dc8d and failing there too` → pid reuse reads as live and costs a restack, not correctness (accepted); no destructive sink added [tree 4fa51b0d62d1] (2026-11-29T22:57:45Z)
- (audit edge) `fm-reviewer pass per lens (intent, adversary, edge, operator, maintainer) on the final diff; _mark_green ordering and the test-2 CLEAN assertion fixed from review; wider run test_train+test_lane_train+test_train_base_recheck+test_train_trunk_moved: 587 tests, 4 failing (test_lane_train Covered.test_a_green_owner_probe…, Train.test_map_union_follow_up, Train.test_live_land_shape_base_red…, Train.test_map_rewrite_on_both_sides…), each re-run on clean HEAD 6f55c5dc8d and failing there too` → lock wait ends at 900 s LockTimeout, same busy outcome as serial; red first train restacks the second on the clean base (Stacked test 2) [tree 4fa51b0d62d1] (2026-11-29T22:57:45Z)
- (audit operator) `fm-reviewer pass per lens (intent, adversary, edge, operator, maintainer) on the final diff; _mark_green ordering and the test-2 CLEAN assertion fixed from review; wider run test_train+test_lane_train+test_train_base_recheck+test_train_trunk_moved: 587 tests, 4 failing (test_lane_train Covered.test_a_green_owner_probe…, Train.test_map_union_follow_up, Train.test_live_land_shape_base_red…, Train.test_map_rewrite_on_both_sides…), each re-run on clean HEAD 6f55c5dc8d and failing there too` → gate CPU doubles only during the overlap span; not measured [tree 4fa51b0d62d1] (2026-11-29T22:57:45Z)
- (audit maintainer) `fm-reviewer pass per lens (intent, adversary, edge, operator, maintainer) on the final diff; _mark_green ordering and the test-2 CLEAN assertion fixed from review; wider run test_train+test_lane_train+test_train_base_recheck+test_train_trunk_moved: 587 tests, 4 failing (test_lane_train Covered.test_a_green_owner_probe…, Train.test_map_union_follow_up, Train.test_live_land_shape_base_red…, Train.test_map_rewrite_on_both_sides…), each re-run on clean HEAD 6f55c5dc8d and failing there too` → test 2 asserts a CLEAN gate run after the first train's first gate ended [tree 4fa51b0d62d1] (2026-11-29T22:57:45Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k Stacked` → exit 0 · Ran 2 tests in 12.7s (2 jobs, 16 at a time; slowest: Stacked.test_a_red_first_train_makes_the_second_rerun_on_the_new_base 11s, Stacked.test_second_train_gates_while_the_first_gates 6s; cpu 4.9 s) / OK [ran] [tree 299e8939a84721ba122ad3cb1c26ae571ab0fe61] [world c30dcdb9a4] (2026-11-29T23:03:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 299e8939a847] (2026-11-29T23:10:17Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree afc187c8c11e] (2026-11-29T23:18:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree afc187c8c11e] (2026-11-29T23:18:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k Stacked` → exit 0 · Ran 2 tests in 14.3s (2 jobs, 16 at a time; slowest: Stacked.test_a_red_first_train_makes_the_second_rerun_on_the_new_base 12s, Stacked.test_second_train_gates_while_the_first_gates 7s; cpu 5.0 s) / OK [ran] [tree afc187c8c11e04ea26d11b22f2b8030ed1a3101a] [world c30dcdb9a4] (2026-11-30T04:31:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree afc187c8c11e] (2026-11-30T04:40:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree afc187c8c11e] (2026-11-30T04:40:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree afc187c8c11e] (2026-11-30T04:40:15Z)
- (audit operator) `fm audit run (findings deferred to T-8581)` → ok [tree afc187c8c11e] (2026-11-30T04:40:16Z)
- (audit maintainer) `fm audit run (findings deferred to T-8581)` → ok [tree afc187c8c11e] (2026-11-30T04:40:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 1476a7641020] (2026-11-30T06:16:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 1476a7641020] (2026-11-30T06:16:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 1476a7641020] (2026-11-30T06:16:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 1476a7641020] (2026-11-30T06:16:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 1476a7641020] (2026-11-30T06:16:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 7b16c702f0d4] (2026-11-30T09:02:52Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 7b16c702f0d4] (2026-11-30T09:02:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 7b16c702f0d4] (2026-11-30T09:02:52Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 7b16c702f0d4] (2026-11-30T09:02:52Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 7b16c702f0d4] (2026-11-30T09:02:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree f4ad622ef489] (2026-11-30T09:27:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree f4ad622ef489] (2026-11-30T09:27:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree f4ad622ef489] (2026-11-30T09:27:54Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree f4ad622ef489] (2026-11-30T09:27:54Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree f4ad622ef489] (2026-11-30T09:27:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b52618e87b0e] (2026-11-30T09:41:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b52618e87b0e] (2026-11-30T09:41:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b52618e87b0e] (2026-11-30T09:41:32Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b52618e87b0e] (2026-11-30T09:41:32Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b52618e87b0e] (2026-11-30T09:41:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree a6fe2bbe2aca] (2026-11-30T10:04:19Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree a6fe2bbe2aca] (2026-11-30T10:04:19Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree a6fe2bbe2aca] (2026-11-30T10:04:19Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree a6fe2bbe2aca] (2026-11-30T10:04:19Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree a6fe2bbe2aca] (2026-11-30T10:04:19Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b1b152c35d85] (2026-11-30T12:32:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b1b152c35d85] (2026-11-30T12:32:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b1b152c35d85] (2026-11-30T12:32:32Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b1b152c35d85] (2026-11-30T12:32:32Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree b1b152c35d85] (2026-11-30T12:32:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 21ff04e2f54c] (2026-11-30T12:59:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 21ff04e2f54c] (2026-11-30T12:59:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 21ff04e2f54c] (2026-11-30T12:59:30Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 21ff04e2f54c] (2026-11-30T12:59:30Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree 21ff04e2f54c] (2026-11-30T12:59:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree c8313dcc42e3] (2026-11-30T15:00:02Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree c8313dcc42e3] (2026-11-30T15:00:02Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree c8313dcc42e3] (2026-11-30T15:00:02Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree c8313dcc42e3] (2026-11-30T15:00:02Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c4444989a)` → as recorded before the merge, after lane tip 6c4444989a [tree c8313dcc42e3] (2026-11-30T15:00:02Z)
## Log
- 2026-11-22T19:00:13Z created
- 2026-11-22T19:00:31Z set priority=urgent
- 2026-11-22T19:15:43Z set depends_on=['T-5935']
- 2026-11-22T19:15:43Z replan after T-5935's phase times: measured today the gate is not the long pole (T-5900 merged 65 s after its train started); the 16-lane train's 12.5 min went to 16 per-lane holds (4 at a time) and the bench under CPU contention. Likelier win than stacked trains: compute each lane's land_holds ahead at accept, cached by tip sha, so a train only merges and runs the batch gate. Decide with the measured phase split.
- 2026-11-22T22:26:51Z brainstorm: catalogue brainstorm-catalogue-20261122 cluster P1 (value 5, the one L, partial). Gate overlap is this task; the unclaimed half is pre-warming the next train's dependency build and test cache while N's gate runs, and a warm builder slot pool (shared cargo target T-4764 covers only Rust). Consider as a second step once overlap lands.
- 2026-11-29T20:38:09Z planning pass: wrote interpretation, approach, risks from one model call
- 2026-11-29T21:08:49Z planning pass: wrote dissent from one model call
- 2026-11-29T21:08:55Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/core.py
- 2026-11-29T22:24:51Z lane: ~/.claude/foreman.lanes/T-5934 on foreman/T-5934
- 2026-11-29T22:24:52Z focused
- 2026-11-29T22:28:53Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/livegate.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_train.py']
- 2026-11-29T22:28:55Z scope widened to plugin/tests/test_train.py: the Stacked class is the step's test-first red (two trains; the second is refused on lock busy)
- 2026-11-29T22:57:29Z scope: plugin/tests/test_train.py holds the Stacked tests (the train test home for this change)
- 2026-11-29T22:57:52Z done
- 2026-11-29T22:57:57Z committed 38c2536dfd (3 files)
- 2026-11-29T23:03:23Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T00:17:06Z lane pilot: reviewed at 6c4444989a94, changes needed: waiting for the builder's next commit
- 2026-11-30T00:56:21Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-30T01:20:16Z lane pilot: reviewed at 6c4444989a94, changes needed: waiting for the builder's next commit
- 2026-11-30T02:33:52Z lane pilot: reviewed at 6c4444989a94, changes needed: waiting for the builder's next commit
- 2026-11-30T03:37:56Z lane pilot: reviewed at 6c4444989a94, changes needed: waiting for the builder's next commit
- 2026-11-30T04:28:16Z lane pilot: reviewed at 6c4444989a94, changes needed: waiting for the builder's next commit
- 2026-11-30T06:16:40Z merged foreman/T-5934 in merge train
- 2026-11-30T06:16:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T06:17:02Z done
- 2026-11-30T06:17:02Z land: close commit pending
- 2026-11-30T06:17:14Z land: close committed
- 2026-11-30T09:03:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T09:03:43Z done
- 2026-11-30T09:03:43Z land: close commit pending
- 2026-11-30T09:28:10Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T09:28:22Z done
- 2026-11-30T09:28:22Z land: close commit pending
- 2026-11-30T09:41:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T09:42:09Z done
- 2026-11-30T09:42:09Z land: close commit pending
- 2026-11-30T10:04:42Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T10:04:54Z done
- 2026-11-30T10:04:54Z land: close commit pending
- 2026-11-30T10:43:58Z land: close committed
- 2026-11-30T12:33:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T12:33:09Z done
- 2026-11-30T12:33:09Z land: close commit pending
- 2026-11-30T12:59:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T13:00:11Z done
- 2026-11-30T13:00:11Z land: close commit pending
- 2026-11-30T13:35:22Z land: close committed
- 2026-11-30T15:00:18Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T15:00:31Z done
- 2026-11-30T15:00:31Z land: close commit pending
- 2026-11-30T15:23:54Z land: close committed
- 2026-11-30T19:23:16Z lane removed: ~/.claude/foreman.lanes/T-5934
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Stacked train scheduler in `plugin/lib/sampo/train.py`: replace train-lock serialization so train `N+1` starts from train `N`'s merged tree and runs a `front_gate` while `N`'s gate is still running; `N` red forces `N+1` to rerun on the new base.
- Gate/lane split in `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/core.py`: “front gate” is an independent gate/lane state that can run on `N.merged_tree` while `N`'s full gate lane is active, so the train lock no longer blocks `N+1`'s front gate.
- Red-base invalidation behaviour in `plugin/lib/sampo/hooks.py`: when `N` goes red or its base changes, a hook must invalidate and restart `N+1`'s `front_gate` on `N`'s new merged tree, not merely move `N+1` in a queue.
- UI/state-model interpretation in `mods/sampo-ui/tests/foreman-ui.test.tsx` or `plugin/templates/web/index.html`: the request is to render and accept overlapping train rows, with `N+1` live beside `N`, instead of one serialized train queue.
Approaches:
- In `plugin/lib/sampo/train.py`, replace the single train lock with per-train base references: `N` publishes `merged_tree`, `N+1` starts from that reference and owns a `front_gate`, so `N.gate` and `N+1.front_gate` can both be active.
- In `plugin/lib/sampo/lanes.py`, model `front_gate` as a separate lane from the full gate lane: `N+1`'s front-gate lane reads `N.merged_tree` while `N`'s full-gate lane runs; the train lock protects lane transitions, not gate execution.
- In `plugin/lib/sampo/hooks.py`, attach a `red`/`base_changed` callback to `N`'s gate: when `N` goes red, the hook resets `N+1`'s base to `N`'s new tree and restarts `N+1`'s `front_gate` rather than letting it continue on the old stack.
- In `plugin/lib/fmguard.py`, convert the train lock from a global mutex into per-base leases: `N+1` acquires a lease on `N.merged_tree`, and `N` red invalidates that lease, forcing `N+1` to rerun on the new base.
Failure modes:
- Leaving the existing train lock in `plugin/lib/fmguard.py` or `plugin/lib/sampo/train.py` around gate start still serializes `N+1`; `N+1.front_gate` may exist but never overlaps `N.gate`.
- `N+1`'s `front_gate` caches `N`'s original `base_commit` or worktree instead of `N.merged_tree`, so when `N` red updates the base, `N+1` still gates the old tree.
- `N` red only restarts `N`'s own gate and does not fire `N+1` invalidation in `plugin/lib/sampo/hooks.py`, so `N+1` keeps running on a stale stacked base while `N` moves forward.
- Concurrent `front_gate`/full-gate runners share mutable branch or worktree state in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/lanes.py`, letting `N`'s gate mutate `N+1`'s base and making overlap race-prone.
## Dissent
- [x] rival reading: Stacked train scheduler in `plugin/lib/sampo/train.py`: replace train-lock serialization so train `N+1` starts from train `N`'s merged tree and runs a `front_gate` while `N`'s gate is still running; `N` red forces `N+1` to rerun on the new base. — answered: rejected: rival reading: Stacked train scheduler in `plugin/lib/sampo/train.py`: replace train-lock serialization so train N+1 starts from train N's merged tree and runs a front_gate while N's gate i…
- [x] rival reading: Gate/lane split in `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/core.py`: “front gate” is an independent gate/lane state that can run on `N.merged_tree` while `N`'s full gate lane is active, so the train lock no longer blocks `N+1`'s front gate. — answered: rejected: rival reading: Gate/lane split in `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/core.py`: front gate as an independent gate/lane state that can run on N.merged_tree while N's full gate …
- [x] rival reading: Red-base invalidation behaviour in `plugin/lib/sampo/hooks.py`: when `N` goes red or its base changes, a hook must invalidate and restart `N+1`'s `front_gate` on `N`'s new merged tree, not merely move `N+1` in a queue. — answered: adopted: rival reading: Red-base invalidation in `plugin/lib/sampo/hooks.py`: when N goes red or its base changes, a hook must invalidate and restart N+1's front_gate on N's new merged tree, not mere…
- [x] rival reading: UI/state-model interpretation in `mods/sampo-ui/tests/foreman-ui.test.tsx` or `plugin/templates/web/index.html`: the request is to render and accept overlapping train rows, with `N+1` live beside `N`, instead of one serialized train queue. — answered: rejected: rival reading: UI/state-model interpretation in `mods/sampo-ui/tests/foreman-ui.test.tsx` or `plugin/templates/web/index.html`: render and accept overlapping train rows, with N+1 live besid…
- [x] rival approach: In `plugin/lib/sampo/train.py`, replace the single train lock with per-train base references: `N` publishes `merged_tree`, `N+1` starts from that reference and owns a `front_gate`, so `N.gate` and `N+1.front_gate` can both be active. — answered: adopted: rival approach: In `plugin/lib/sampo/train.py`, replace the single train lock with per-train base references: N publishes merged_tree, N+1 starts from that reference and owns a front_gate, s…
- [x] rival approach: In `plugin/lib/sampo/lanes.py`, model `front_gate` as a separate lane from the full gate lane: `N+1`'s front-gate lane reads `N.merged_tree` while `N`'s full-gate lane runs; the train lock protects lane transitions, not gate execution. — answered: rejected: rival approach: In `plugin/lib/sampo/lanes.py`, model front_gate as a separate lane from the full gate lane, with N+1's front-gate lane reading N.merged_tree while N's full-gate lane runs. …
- [x] rival approach: In `plugin/lib/sampo/hooks.py`, attach a `red`/`base_changed` callback to `N`'s gate: when `N` goes red, the hook resets `N+1`'s base to `N`'s new tree and restarts `N+1`'s `front_gate` rather than letting it continue on the old stack. — answered: adopted: rival approach: In `plugin/lib/sampo/hooks.py`, attach a red/base_changed callback to N's gate: when N goes red, the hook resets N+1's base to N's new tree and restarts N+1's front_gate rath…
- [x] rival approach: In `plugin/lib/fmguard.py`, convert the train lock from a global mutex into per-base leases: `N+1` acquires a lease on `N.merged_tree`, and `N` red invalidates that lease, forcing `N+1` to rerun on the new base. — answered: rejected: rival approach: In `plugin/lib/fmguard.py`, convert the train lock from a global mutex into per-base leases, with N+1 holding a lease on N.merged_tree and N red invalidating that lease. Rej…
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, done, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where… — lesson: A cost number worth fixing against n…
- T-5444 [FIX M, blocked, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind …
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A stacked train publishes its record before its gate and restacks under the lock on any pre-landing failure; read a background suite's log, not its wrapper exit code
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_train.py
