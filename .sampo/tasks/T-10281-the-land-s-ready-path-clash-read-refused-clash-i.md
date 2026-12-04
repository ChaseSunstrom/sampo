---
id: T-10281
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-12-03T01:49:09Z
updated: 2026-12-03T12:52:53Z
asked: derived
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_train.py, python3 plugin/tests/run.py test_land_refused_active]
lane: ~/.claude/foreman.lanes/T-10281
lane_branch: foreman/T-10281
base: 25d6ead41316083cdc3501c889e0c91154f7fc60
base_tree: a9adcafdcb9269f1c3528fba94a2f5a97c98ce6d
lane_born: 2026-12-03T01:49:58Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-03T01:50:02Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
lane_started: 2026-12-03T01:50:09Z
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
lane_passed: {"tree": "5f610c3bc8d5d99f7908135988934d7510df71f8", "cmds": ["python3 plugin/tests/run.py test_train -k ready_clash_hung"]}
review_tree: 5f610c3bc8d5
deferred_to: T-10285
deferred_tree: 5f610c3bc8d5
reviewed_tip: 6e2ce02da0ed4d2b3857ce45120467eabe8b43e1
accepted_tip: 6e2ce02da0ed4d2b3857ce45120467eabe8b43e1
accepted_at: 1796302373.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-12-03T03:15:07Z
lane_stop_tip: d87f428dbbd818244bde7884d406203136e6b30c
recoveries: [run_unfinished@2026-12-03T03:34:52Z]
builder_returned: 2026-12-03T04:18:12Z
returned_tip: d87f428dbbd818244bde7884d406203136e6b30c
---
# The land's ready-path clash read (_refused_clash in train.py sort) runs git merge-tree with no timeout and no try: one hung or failing read stalls or crashes the whole land
## Raw request
> The land's ready-path clash read (_refused_clash in train.py sort) runs git merge-tree with no timeout and no try: one hung or failing read stalls or crashes the whole land
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a hung or failing merge-tree on the ready path skips that lane with one line and the land goes on — verify with `python3 plugin/tests/run.py test_train -k ready_clash_hung`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test with a stub that raises TimeoutExpired, then bound and guard the call as held_clash does (T-10182)
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train -k ready_clash_hung` → exit 0 · Ran 1 tests in 7.0s (1 jobs, 14 at a time; slowest: ReadyClashHung 5s; cpu 3.5 s) / OK [ran] [tree 619a73047c36] [world c30dcdb9a4] (2026-12-03T01:53:16Z)
- (step 1) `python3 plugin/tests/run.py test_train -k ready_clash_hung` → ✗ exit 1 · Ran 1 tests in 8.7s (1 jobs, 14 at a time; slowest: ReadyClashHung 1s; cpu 7.3 s) / FAILED (1 classes: test_train.ReadyClashHung) (start tree + this task's tests) [ran] [tree 619a73047c36] [world c30dcdb9a4] (2026-12-03T02:04:32Z)
- (step 1) `python3 plugin/tests/run.py test_train -k ready_clash_hung` → exit 0 · Ran 1 tests in 5.5s (1 jobs, 14 at a time; slowest: ReadyClashHung 4s; cpu 3.5 s) / OK [ran] [tree 619a73047c36] [world c30dcdb9a4] (2026-12-03T02:04:32Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ready_clash_hung` → exit 0 · reused: the same command passed on this tree and world at 2026-12-03T02:04:32Z [ran] [tree 619a73047c36] [world c30dcdb9a4] (2026-12-03T02:04:48Z)
- (audit self) `self: reread the diff; the clash read is bounded (CLASH_READ_S) and a TimeoutExpired/OSError holds that lane with one line; the land goes on; the tests run in process on the real land; test_train module 244 OK` → no findings [tree 619a73047c36] (2026-12-03T02:04:48Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ready_clash_hung` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 14 at a time; slowest: ReadyClashHung 4s; cpu 3.6 s) / OK [ran] [tree bdbaf20699e313da0d1e6af33fc838ba67b86db2] [world c30dcdb9a4] (2026-12-03T02:05:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bdbaf20699e3] (2026-12-03T02:08:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5f610c3bc8d5] (2026-12-03T02:09:36Z)
- (audit intent) `fm audit run (findings deferred to T-10285)` → ok [tree 5f610c3bc8d5] (2026-12-03T02:09:37Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 5f610c3bc8d5] (2026-12-03T02:10:01Z)
- (audit intent) `fm audit run (findings deferred to T-10285)` → ok [tree 5f610c3bc8d5] (2026-12-03T02:10:02Z)
- (step 1) `python3 plugin/tests/run.py test_train -k ready_clash_hung` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 14 at a time; slowest: ReadyClashHung 4s; cpu 3.6 s) / OK [ran] [tree 5f610c3bc8d5] [world c30dcdb9a4] (2026-12-03T04:02:10Z)
- (audit self) `reread the full diff since the last self audit: the clash read is bounded (CLASH_READ_S=60) through _clash/_refused_clash timeout; a TimeoutExpired, OSError or failing git call (rc 128 now a clash, rc 124/129 unchanged) holds that lane with one line and the land goes on; the second _refused_clash call moved under the same try; test_train 244 OK, test_land_refused_active 13 OK, ready_clash_hung OK; HeldStartWaits red on base too (T-10292)` → ok [tree 5f610c3bc8d5] (2026-12-03T04:02:17Z)
- (audit edge) `self reread after the last change; intent, adversary, edge audits on the final diff; test_train 244 OK; test_land_refused_active 13 OK; ready_clash_hung OK; HeldStartWaits fails on the base commit too (filed T-10292)` → a TimeoutExpired or failing git call holds that lane with one line; the land goes on [tree 5f610c3bc8d5] (2026-12-03T04:02:47Z)
- (audit self) `self reread after the last change; intent, adversary, edge audits on the final diff; test_train 244 OK; test_land_refused_active 13 OK; ready_clash_hung OK; HeldStartWaits fails on the base commit too (filed T-10292)` → no findings [tree 5f610c3bc8d5] (2026-12-03T04:02:47Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ready_clash_hung` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: ReadyClashHung 3s; cpu 3.4 s) / OK [ran] [tree 5f610c3bc8d5d99f7908135988934d7510df71f8] [world c30dcdb9a4] (2026-12-03T04:18:18Z)
- (audit intent) `builder self-review at tip 6e2ce02da0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → ran python3 plugin/tests/run.py test_train -k ready_clash_hung: 1 test OK; diff bounds the ready-path merge-tree read at 60s and holds the lane with one line on OSError/SubprocessError [tree 1126b5fefab3] (2026-12-03T12:52:46Z)
- (audit adversary) `builder self-review at tip 6e2ce02da0; lead check: trunk merged, criteria re-run in the lane` → read train.py diff: no guard/consent code; timeout bounds git subprocess, exit 128 treated as clash (unreadable never passes), exceptions hold the lane not crash; no injection or secret surface [tree 1126b5fefab3] (2026-12-03T12:52:46Z)
- (audit edge) `builder self-review at tip 6e2ce02da0; lead check: trunk merged, criteria re-run in the lane` → edge: hung read -> TimeoutExpired caught -> lane held and re-read next land (test ReadyClashHung OK); missing object rc128 -> clash; rc124/129 -> left to the train merge [tree 1126b5fefab3] (2026-12-03T12:52:47Z)
## Log
- 2026-12-03T01:49:09Z created
- 2026-12-03T01:49:54Z planning pass: scope plugin/lib/sampo/train.py, plugin/tests/test_train.py
- 2026-12-03T01:49:58Z lane: ~/.claude/foreman.lanes/T-10281 on foreman/T-10281
- 2026-12-03T01:50:02Z focused
- 2026-12-03T01:50:02Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-03T02:05:02Z done
- 2026-12-03T02:05:11Z committed d1248d3988 (3 files)
- 2026-12-03T02:05:35Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T03:15:04Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T03:15:07Z land: parked: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T04:02:39Z follow-ups settled: f-715e574b x
- 2026-12-03T04:02:39Z scope: CHANGELOG.md holds the task's own changelog line from the previous session's commit 84103395aa; the lane's code is train.py and test_train.py
- 2026-12-03T04:03:14Z done
- 2026-12-03T04:18:12Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
- [x] FIX: test_serve.HeldStartWaits fails on trunk: a fresh start whose lane a pilot round holds never starts once the hold is gone (0 != 1, T-9797 AC2); it turns repo-shape red on every land (T-10281 found it on the base commit too) (f-715e574b folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-6708 [FEATURE M, done, 5 steps] Batch: Catch it earlier: nothing watched the b…; Catch it earlier: no land test closed a…; Catch it earlier (T-3133): t… — lesson: A ca…
- decision 2026-11-30: No timeout stop cause
- similar past tasks were M: consider --tier M
- similar finished tasks took 2–5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
- CHANGELOG.md
