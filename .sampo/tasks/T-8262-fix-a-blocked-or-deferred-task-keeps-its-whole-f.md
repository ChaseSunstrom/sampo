---
id: T-8262
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_review.py, plugin/tests/test_bus.py]
depends_on: []
source: discovered
created: 2026-11-29T23:18:00Z
updated: 2026-12-02T04:26:27Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: 905de0c0ab79c8ea6701088789c34e5966e4587d
base_tree: 3d9b8cd81d771898d717bd2a18e1541831abb069
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T02:17:57Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_review.py]
builder_model: haiku
ptier: trivial
ptier_why: tests only
verified: ok
pilot_for: tip:77e5bc5418f58a6bac856203b2a1e03378bb2501
review_tree: 400ba1bc01b8
deferred_to: T-9859
deferred_tree: 400ba1bc01b8
reviewed_tip: 56ec2a21c76bd68c8b6d1c7f83487516037c8037
accepted_tip: 56ec2a21c76bd68c8b6d1c7f83487516037c8037
accepted_at: 1796179331.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:77e5bc5418f58a6bac856203b2a1e03378bb2501
pilot_done_tip: 77e5bc5418f58a6bac856203b2a1e03378bb2501
pilot_done_at: 2026-12-02T02:42:15Z
builder_returned: 2026-12-02T03:11:16Z
returned_tip: 56ec2a21c76bd68c8b6d1c7f83487516037c8037
lane_stop: merged 2026-12-02T04:26:14Z
---
# FIX: a blocked or deferred task keeps its whole-file lease after its own drop: decide whether the T-2870 keep-open rule releases it (bus.py:1063)
## Raw request
> FIX: a blocked or deferred task keeps its whole-file lease after its own drop: decide whether the T-2870 keep-open rule releases it (bus.py:1063)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a decision is recorded for blocked and deferred tasks' leases — verify with `python3 plugin/tests/run.py test_leases`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] decide with sampo decide whether T-2870's keep-open rule covers blocked and deferred tasks, then align cmd_lease
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_leases` → exit 0 · Ran 4 tests in 55.4s (2 jobs, 14 at a time; slowest: ScratchLease 2s, Recover 0s; cpu 28.7 s; waited 20 s of 55 s wall for a slot (36%), 40 s summed over jobs) / OK [ran] [tree a3857670d527] [world c30dcdb9a4] (2026-12-02T02:21:05Z)
- (step 1) `python3 plugin/tests/run.py test_bus -k deferred_task_keeps` → exit 0 · Ran 1 tests in 12.0s (1 jobs, 14 at a time; slowest: Lease 1s; cpu 1.7 s; waited 9 s of 12 s wall for a slot (78%), 9 s summed over jobs) / OK [ran] [tree a3857670d527] [world c30dcdb9a4] (2026-12-02T02:25:57Z)
- `python3 plugin/tests/run.py test_bus -k deferred_task_keeps` → ✗ exit 1 · run.py: no test matches test_bus with -k deferred_task_keeps (start tree: baseline, a test-only repair of a trunk red) [ran] [tree a3857670d527] [world c30dcdb9a4] (2026-12-02T02:26:28Z)
- `python3 plugin/tests/run.py test_bus -k deferred_task_keeps` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: Lease 1s; cpu 1.6 s) / OK [ran] [tree a3857670d527] [world c30dcdb9a4] (2026-12-02T02:26:28Z)
- (ac 1) `python3 plugin/tests/run.py test_leases` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:21:05Z [ran] [tree a3857670d527] [world c30dcdb9a4] (2026-12-02T02:26:42Z)
- `python3 plugin/tests/run.py test_bus -k deferred_task_keeps` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:26:28Z [ran] [tree a3857670d527] [world c30dcdb9a4] (2026-12-02T02:26:42Z)
- (audit self) `self: the diff only adds a test (test_bus.py) pinning the T-2870 keep-open rule for deferred tasks, plus the recorded decision; no code path changed. Checked cli.py:175 (CLOSED only), bus.py mine() (T-2870), and the T-3432 block test. test_bus full module: 108 tests OK; test_leases: 4 OK; test_lane_train -k shape_run: 7 OK.` → no findings [tree a3857670d527] (2026-12-02T02:26:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5d61cb3b16ba] (2026-12-02T02:38:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 400ba1bc01b8] (2026-12-02T02:41:19Z)
- (audit intent) `fm audit run (findings deferred to T-9859)` → ok [tree 400ba1bc01b8] (2026-12-02T02:41:22Z)
- (ac 1) `python3 plugin/tests/run.py test_leases` → exit 0 · Ran 4 tests in 43.7s (2 jobs, 14 at a time; slowest: ScratchLease 2s, Recover 0s; cpu 34.8 s) / OK [ran] [tree 400ba1bc01b88070854f9325f11c5a720a185f42] [world c30dcdb9a4] (2026-12-02T03:12:02Z)
## Log
- 2026-11-29T23:18:00Z created
- 2026-11-30T02:48:54Z planning pass: scope plugin/lib/sampo/bus.py, plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_review.py
- 2026-12-02T02:17:55Z lane: ~/.claude/foreman.lanes/T-8262 on foreman/T-8262
- 2026-12-02T02:17:57Z focused
- 2026-12-02T02:17:57Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T02:20:02Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/blocked.py', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_bus.py']
- 2026-12-02T02:20:03Z scope widened to plugin/tests/test_bus.py: the new deferred-lease test sits beside the T-3432 block test (T-8262)
- 2026-12-02T02:26:13Z follow-ups settled: f-972dd1f8 captured T-9849
- 2026-12-02T02:29:48Z done
- 2026-12-02T02:30:01Z committed 77e5bc5418 (2 files)
- 2026-12-02T03:11:16Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T04:26:14Z merged foreman/T-8262 in merge train
- 2026-12-02T04:26:27Z lane removed: ~/.claude/foreman.lanes/T-8262
## Follow-ups captured
- [captured T-9849] FIX: union-file lease: bus.py explicit lease take still refuses a union file another task holds; apply the sserve._hub skip as the merge-time check does (T-9041 review) (f-972dd1f8 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-6725 [FIX M, done, 3 steps] Batch: FIX: sampo lease drop with no arguments…; Sampo lease drop with no arguments drop…; Sampo lease drop <paths> pri… — lesson: A drop's…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-7912 [FIX M, done, 2 steps] Lead's whole-file leases outlive its focus and block runner workers; a session's own lease drop needs --force — lesson: a lead's take under…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bus.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/blocked.py, plugin/lib/sampo/bus.py, plugin/tests/test_blocked_review.py; re-ground the plan against them before editing
## Regression test
none: the new test pins behaviour that already holds (decision, no code change), so it cannot be red on the start tree
## Files touched
- plugin/tests/test_bus.py
