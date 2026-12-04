---
id: T-8020
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/tests/test_baseline_close.py]
depends_on: []
source: discovered
created: 2026-11-29T12:03:40Z
updated: 2026-11-29T13:18:43Z
asked: derived
base: 67789cd738ec0603a7908d0ee615c58ee4bdc54e
base_tree: 1339616d5064072d9ad9d39716926976c6a7abea
reviewed_tip: c5a912a97608d1aae48a0d1aabf26609208b02ee
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/setup.py, plugin/tests/test_guard.py, 1 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py
accepted_tip: c5a912a97608d1aae48a0d1aabf26609208b02ee
accepted_at: 1795956158.3
lane_stop: merged 2026-11-29T12:37:41Z
resume_why: its builder stopped with nothing running in its lane for 0.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-29T12:38:10Z]
lane_branch: foreman/T-8020
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T12:38:28Z
plan0_scope: [plugin/tests/test_baseline_close.py]
builder_model: haiku
verified: strong
review_tree: d0f8ebe4cf0d
builder_returned: 2026-11-29T12:41:07Z
returned_tip: b698c59dff79420ab4614fe613788287b67f6b39
pilot_outcome: accepted
pilot_reason: 
---
# Trunk red since T-7667: test_baseline_close.CloseThroughFinish focuses an unplanned M baseline brief
## Raw request
> Trunk red since T-7667: test_baseline_close.CloseThroughFinish focuses an unplanned M baseline brief
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] CloseThroughFinish passes on trunk — verify with `python3 plugin/tests/run.py test_baseline_close`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] plan the baseline brief (Interpretation, Approach from helpers.valid_m_plan, one step) before fm focus in CloseThroughFinish.setUp
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_baseline_close` → ✗ exit 1 · Ran 5 tests in 25.6s (3 jobs, 16 at a time; slowest: EscalatedNoCommitRound 2s, EscalationClears 1s, CloseThroughFinish 0s; cpu 27.0 s); 29 more green in the cache / FAILED (1 classes: test_baseline_close.CloseThroughFinish) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree d0f8ebe4cf0d] [world c30dcdb9a4] (2026-11-29T12:06:51Z)
- `python3 plugin/tests/run.py test_baseline_close` → exit 0 · Ran 5 tests in 13.5s (3 jobs, 16 at a time; slowest: EscalatedNoCommitRound 2s, CloseThroughFinish 1s, EscalationClears 1s; cpu 16.1 s); 29 more green in the cache / OK [ran] [tree d0f8ebe4cf0d] [world c30dcdb9a4] (2026-11-29T12:06:51Z)
- (step 1) `python3 plugin/tests/run.py test_baseline_close` → exit 0 · Ran 0 tests in 8.7s (0 jobs, 16 at a time; slowest: ; cpu 8.3 s); 34 more green in the cache / OK [ran] [tree d0f8ebe4cf0d] [world c30dcdb9a4] (2026-11-29T12:07:06Z)
- (audit adversary) `read the one-file test diff at 0a692b636a against cli._baseline, core.plan_gaps and the finish refusals` → approve: test-only; the setUp plans the M baseline brief as plan_gaps asks, close() gives every non-baseline close field, and the refuse case now asserts it refuses for the red filed class, not a missing field [tree d0f8ebe4cf0d] (2026-11-29T12:07:06Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_baseline_close` → exit 0 · Ran 34 tests in 7.7s (8 jobs, 16 at a time; slowest: CloseThroughFinish 3s, EscalatedNoCommitRound.test_an_earlier_relay_mark_does_not_survive_the_escalation 2s, EscalationClears 2s; cpu 8.9 s) / OK [ran] [tree d0f8ebe4cf0d] [world c30dcdb9a4] (2026-11-29T12:39:21Z)
- (ac 1) `python3 plugin/tests/run.py test_baseline_close` → exit 0 · Ran 5 tests in 29.4s (4 jobs, 16 at a time; slowest: CloseThroughFinish 4s, EscalatedNoCommitRound.test_a_fix_round_with_no_commit_is_not_left_changes_asked 3s, EscalatedNoCommitRound.test_an_earlier_relay_mark_does_not_survive_the_escalation 3s; cpu 27.5 s); 29 more green in the cache / OK [ran] [tree 62ea3939c548] [world c30dcdb9a4] (2026-11-29T12:39:26Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a692b636a)` → as recorded before the merge, after lane tip 0a692b636a [tree 62ea3939c548] (2026-11-29T12:39:26Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0a692b636a)` → as recorded before the merge, after lane tip 0a692b636a [tree 62ea3939c548] (2026-11-29T12:39:26Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_baseline_close.CloseThroughFinish` → exit 0 · Ran 2 tests in 9.2s (1 jobs, 16 at a time; slowest: CloseThroughFinish 2s; cpu 8.1 s) / OK (start tree + this task's tests) [ran] [tree d0f8ebe4cf0d] [world c30dcdb9a4] (2026-11-29T12:39:44Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_baseline_close.CloseThroughFinish` → exit 0 · Ran 2 tests in 3.6s (1 jobs, 16 at a time; slowest: CloseThroughFinish 2s; cpu 2.8 s) / OK [ran] [tree d0f8ebe4cf0d] [world c30dcdb9a4] (2026-11-29T12:39:44Z)
- (audit self) `self-review of the one-file test diff (plugin/tests/test_baseline_close.py, 10+/2-): intent, adversary, edge, operator, maintainer` → intent: exactly the T-8020 ask; adversary: test-only, no security surface; edge: valid_m_plan imported and uncached run OK (34 tests); operator: no runtime or default change; maintainer: pre-fix tree fails in setUp (red), fix passes. Note: sampo audit diff base 1339616d5064 is stale (8757 files); real change is one file. [tree d0f8ebe4cf0d] (2026-11-29T12:40:43Z)
- (ac 1) `python3 plugin/tests/run.py test_baseline_close` → exit 0 · Ran 5 tests in 25.4s (3 jobs, 16 at a time; slowest: EscalatedNoCommitRound 3s, CloseThroughFinish 2s, EscalationClears 2s; cpu 25.5 s); 29 more green in the cache / OK [ran] [tree ca3d74bd33ed2a5e1118c324e0b8e9cb71179291] [world c30dcdb9a4] (2026-11-29T12:41:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ca3d74bd33ed] (2026-11-29T12:41:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d0f8ebe4cf0d] (2026-11-29T12:42:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d0f8ebe4cf0d] (2026-11-29T12:42:35Z)
## Log
- 2026-11-29T12:03:40Z created
- 2026-11-29T12:03:44Z set priority=urgent
- 2026-11-29T12:03:46Z lane: ~/.claude/foreman.lanes/T-8020 on foreman/T-8020
- 2026-11-29T12:37:41Z merged foreman/T-8020 in merge train
- 2026-11-29T12:38:28Z focused
- 2026-11-29T12:38:28Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T12:39:33Z done
- 2026-11-29T12:39:33Z land: close commit pending
- 2026-11-29T12:40:49Z committed b698c59dff (1 file)
- 2026-11-29T12:41:07Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T13:18:42Z committed d91e5d72ec (1 file)
- 2026-11-29T13:18:43Z land: close committed
- 2026-11-29T13:18:43Z lane removed: ~/.claude/foreman.lanes/T-8020 (branch foreman/T-8020 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7502 [FIX M, blocked, 4 steps] Ship fail-fast on a red trunk: run the last red ship's classes first, refuse in minutes instead of a 55-min full suite
- T-7667 [FIX M, active, 4 steps] A baseline fix sat 5 days unclosed: its verify reran whole test modules that other merges kept red, and a no-commit pilot fix round left …
- T-6231 [FIX M, blocked, 3 steps] Baseline red after T-6184: 11 classes still fail on trunk 542a38fa7 (ship refused 00:23)
- decision 2026-11-27: [confidence: 70%] T-6196's wait for a landed fix is a follow-up: a ship reruns the recorded red classes alone (minutes) and refuses at once if still…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_baseline_close.py
## Regression test
none: the commit changes only the test itself. Checked by hand: the pre-fix test tree (git archive HEAD~1 plugin, run uncached) fails CloseThroughFinish in setUp with 'T-0001 isn't planned enough to start' (red); the current tree passes uncached (34 tests OK).
