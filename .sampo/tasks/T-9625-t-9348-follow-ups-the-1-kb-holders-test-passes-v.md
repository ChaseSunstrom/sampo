---
id: T-9625
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: [T-9348]
source: discovered
created: 2026-12-01T18:25:32Z
updated: 2026-12-02T22:16:41Z
asked: derived
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: ccf71c3514cf2c810fcd308ed11cda1b755f2307
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T03:58:56Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
pilot_for: tip:5b35d7028eac648d27da4d9f8a5a245679796ed7
review_tree: 7b0acef97acb
reviewed_tip: 01092e2b5d7a6e895a85b2b317c1b565661a7d2a
accepted_tip: 01092e2b5d7a6e895a85b2b317c1b565661a7d2a
accepted_at: 1796199225.2
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:5b35d7028eac648d27da4d9f8a5a245679796ed7
pilot_done_tip: 5b35d7028eac648d27da4d9f8a5a245679796ed7
pilot_done_at: 2026-12-02T04:39:22Z
lane_stop: merged 2026-12-02T14:59:49Z
lane_stop_tip: 01092e2b5d7a6e895a85b2b317c1b565661a7d2a
recoveries: [run_unfinished@2026-12-02T07:56:40Z]
builder_returned: 2026-12-02T08:10:25Z
returned_tip: 01092e2b5d7a6e895a85b2b317c1b565661a7d2a
run_kept: ~/.claude/foreman.lanes/T-9625
resume_why: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first)
---
# T-9348 follow-ups: the 1 KB holders test passes vacuously, SHARE_TIERS has no 63/64/255/256 KB boundary tests, stale 'at least SHARE_BYTES' text at serve.py:489 and test_serve.py:987
## Raw request
> T-9348 follow-ups: the 1 KB holders test passes vacuously, SHARE_TIERS has no 63/64/255/256 KB boundary tests, stale 'at least SHARE_BYTES' text at serve.py:489 and test_serve.py:987
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] boundary sizes and a non-vacuous 1 KB case are tested — verify with `python3 plugin/tests/run.py test_serve -k ShareTiers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Tests at 63, 64, 255, 256 KB and a 1 KB case asserting the task is batched at zero holders; fix the stale text
## Resume here
## Docs impact
none: test and comment changes only
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k ShareTiers 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)" | head -20` → ✗ exit 1 · Ran 7 tests in 40.5s (1 jobs, 14 at a time; slowest: ShareTiers 20s; cpu 12.7 s) / FAILED (1 classes: test_serve.ShareTiers) [ran] [tree 4016bf503b4b] [world c30dcdb9a4] (2026-12-02T04:01:59Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ShareTiers` → exit 0 · Ran 7 tests in 21.9s (7 jobs, 14 at a time; slowest: ShareTiers.test_a_256_kb_file_is_shared_by_16_lanes_and_the_seventeenth_task_on_it_waits 4s, ShareTiers.test_a_300_kb_file_is_still_shared_by_16_lanes 3s, ShareTiers.test_a_255_kb_file_is_still_shared_by_8_lanes 3s; cpu 15.7 s; waited 17 s of 22 s wall for a slot (77%), 52 s summed over jobs) / OK [ran] [tree 9c72d51b88a6] [world c30dcdb9a4] (2026-12-02T04:13:01Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ShareTiers` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T04:13:01Z [ran] [tree 9c72d51b88a6] [world c30dcdb9a4] (2026-12-02T04:13:17Z)
- (audit edge) `ShareTiers: 7 tests (63/64/255/256 KB boundaries, 100/300 KB, 1 KB), each with a zero-holder batching check first; an off-by-one mutation of the tier lookup fails the 64 and 256 KB cases; full test_serve 244 tests OK; stale SHARE_BYTES text fixed in serve.py and test_serve.py` → a 1 KB file whose task is never batched now fails at the zero-holder assertion [tree 9c72d51b88a6] (2026-12-02T04:13:17Z)
- (audit self) `ShareTiers: 7 tests (63/64/255/256 KB boundaries, 100/300 KB, 1 KB), each with a zero-holder batching check first; an off-by-one mutation of the tier lookup fails the 64 and 256 KB cases; full test_serve 244 tests OK; stale SHARE_BYTES text fixed in serve.py and test_serve.py` → no findings [tree 9c72d51b88a6] (2026-12-02T04:13:17Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9d7daa9bb6e7] (2026-12-02T04:38:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9d7daa9bb6e7] (2026-12-02T04:38:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9d7daa9bb6e7] (2026-12-02T04:38:45Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ShareTiers` → exit 0 · Ran 7 tests in 14.3s (7 jobs, 14 at a time; slowest: ShareTiers.test_a_300_kb_file_is_still_shared_by_16_lanes 5s, ShareTiers.test_a_256_kb_file_is_shared_by_16_lanes_and_the_seventeenth_task_on_it_waits 4s, ShareTiers.test_a_100_kb_file_is_shared_by_8_lanes 3s; cpu 15.7 s; waited 9 s of 14 s wall for a slot (60%), 28 s summed over jobs) / OK [ran] [tree 9d7daa9bb6e73c90593cf3265e9ecc8c313aa852] [world c30dcdb9a4] (2026-12-02T05:03:17Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ShareTiers` → exit 0 · Ran 7 tests in 22.6s (7 jobs, 14 at a time; slowest: ShareTiers.test_a_300_kb_file_is_still_shared_by_16_lanes 5s, ShareTiers.test_a_256_kb_file_is_shared_by_16_lanes_and_the_seventeenth_task_on_it_waits 5s, ShareTiers.test_a_255_kb_file_is_still_shared_by_8_lanes 4s; cpu 15.5 s; waited 17 s of 23 s wall for a slot (75%), 57 s summed over jobs) / OK [ran] [tree 7b0acef97acb] [world c30dcdb9a4] (2026-12-02T07:59:25Z)
- `python3 plugin/tests/run.py test_serve -k ShareTiers` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T07:59:25Z [ran] [tree 7b0acef97acb] [world c30dcdb9a4] (2026-12-02T08:06:45Z)
- (audit self) `self checklist: the ShareTiers class moved verbatim from the end of test_serve.py to after UnlandedShare, off the region the T-9628 lease holds; full test_serve 250 tests OK; ShareTiers 7 OK` → pass [tree 7b0acef97acb] (2026-12-02T08:06:45Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ShareTiers` → exit 0 · Ran 7 tests in 22.7s (7 jobs, 14 at a time; slowest: ShareTiers.test_a_256_kb_file_is_shared_by_16_lanes_and_the_seventeenth_task_on_it_waits 5s, ShareTiers.test_a_300_kb_file_is_still_shared_by_16_lanes 5s, ShareTiers.test_a_255_kb_file_is_still_shared_by_8_lanes 4s; cpu 15.7 s; waited 18 s of 23 s wall for a slot (81%), 56 s summed over jobs) / OK [ran] [tree 7b0acef97acb5f5bcfa7535e15ac7a2c28b4cec2] [world c30dcdb9a4] (2026-12-02T08:10:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7b0acef97acb] (2026-12-02T08:13:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7b0acef97acb] (2026-12-02T08:13:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7b0acef97acb] (2026-12-02T08:13:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 01092e2b5d)` → as recorded before the merge, after lane tip 01092e2b5d [tree 9c9d40b95df4] (2026-12-02T22:10:44Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 01092e2b5d)` → as recorded before the merge, after lane tip 01092e2b5d [tree 9c9d40b95df4] (2026-12-02T22:10:44Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 01092e2b5d)` → as recorded before the merge, after lane tip 01092e2b5d [tree 9c9d40b95df4] (2026-12-02T22:10:44Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 01092e2b5d)` → as recorded before the merge, after lane tip 01092e2b5d [tree 9c9d40b95df4] (2026-12-02T22:10:44Z)
## Log
- 2026-12-01T18:25:32Z created
- 2026-12-02T03:58:54Z lane: ~/.claude/foreman.lanes/T-9625 on foreman/T-9625
- 2026-12-02T03:58:56Z focused
- 2026-12-02T03:58:56Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T04:13:31Z done
- 2026-12-02T04:13:43Z committed 5b35d7028e (3 files)
- 2026-12-02T05:03:00Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:35:34Z land: parked: its change lands in plugin/tests/test_serve.py::test_cold_read_written_heads_and_cold_only_heads_share_one_pass_budget (task T-9628 (session af6ef81b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T08:06:39Z scope: CHANGELOG.md line for the share-tier tests, written by the previous session and committed in 5b35d7028e
- 2026-12-02T08:07:09Z done
- 2026-12-02T08:10:25Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T09:16:50Z land: parked: its change lands in plugin/tests/test_serve.py::dependency (task T-9350 (session 3f0a318b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T14:59:49Z merged foreman/T-9625 in merge train
- 2026-12-02T22:10:59Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T22:11:13Z done
- 2026-12-02T22:11:13Z land: close commit pending
- 2026-12-02T22:16:40Z land: close committed
- 2026-12-02T22:16:41Z lane removed: ~/.claude/foreman.lanes/T-9625
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-9348-review: Verdict:** approve with nits. No CRITICAL or HIGH findings. AC1 and AC2 were not run (no shell in this review); the code paths read as passing.
- T-6625 [SECURITY M, planned, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call node…
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- decision 2026-11-30: T-6827: the six review follow-ups (safe_root overflow-uid trust, ship-wait scan, lease-holder test, FORK_CLI perf, BOOT orphan, kill_other ownership…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Regression test
none: no behaviour changed; the tests add coverage for existing tier behaviour. Red check: an off-by-one (>= to >) in _big_file makes the 64 KB and 256 KB cases fail (2 of 7), restored after.
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
