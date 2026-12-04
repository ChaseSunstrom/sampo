---
id: T-7919
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-29T08:02:02Z
updated: 2026-11-29T13:18:27Z
asked: derived
builder_model: local
builder_local: jarvis
base: 5512f1aacd9893bfc6c568cca3fd18e8f61ff8a2
base_tree: b25f1d0add472a1cdd2e6bcabd7ed06454846704
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T10:21:42Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_returned: 2026-11-29T10:25:52Z
returned_tip: 90250baab51f755b1638293a48f98e64c4360969
pilot_for: 2026-11-29T10:25:52Z
review_tree: e302960c584f
reviewed_tip: 90250baab51f755b1638293a48f98e64c4360969
ptier: small
ptier_why: claimed S
accepted_tip: 90250baab51f755b1638293a48f98e64c4360969
accepted_at: 1795948216.7
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T10:25:52Z
pilot_done_tip: c60f36ec50d72fad83ea7c7ae9347a0e3e431ed8
pilot_done_at: 2026-11-29T10:26:42Z
lane_stop: merged 2026-11-29T10:52:25Z
verified: strong
unproven: [meaning]
---
# FIX: test_serve.StartInLane.test_a_gate_refusal_comes_back_as_refused_with_its_reason…
## Raw request
> FIX: test_serve.StartInLane.test_a_gate_refusal_comes_back_as_refused_with_its_reason fails on the base commit 1ae5ee9fa too: the lane start returns ('', '') where the Approach gate should refuse (kind '' != 'refused')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] 1. StartInLane passes — verify with `python3 plugin/tests/run.py test_serve -k StartInLane`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_serve -k StartInLane fails on trunk (kind '' != 'refused') and already at 3ea8e668a4; find the commit that turned it red
2. [x] fix the cause (code or a stale test), test-first
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k StartInLane` → ✗ exit 1 · Ran 3 tests in 8.5s (1 jobs, 16 at a time; slowest: StartInLane 2s; cpu 7.6 s) / FAILED (1 classes: test_serve.StartInLane) [ran] [world c30dcdb9a4] (2026-11-29T10:20:20Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k StartInLane` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: StartInLane 2s; cpu 2.1 s) / OK [ran] [tree e302960c584f] [world c30dcdb9a4] (2026-11-29T10:24:09Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k StartInLane` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: StartInLane 2s; cpu 2.1 s) / OK [ran] [tree e302960c584f] [world c30dcdb9a4] (2026-11-29T10:24:09Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k StartInLane` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: StartInLane 2s; cpu 2.1 s) / OK [ran] [tree e302960c584f8eef991e5e5aabd456e1b0b5029a] [world c30dcdb9a4] (2026-11-29T10:25:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e302960c584f] (2026-11-29T10:26:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e302960c584f] (2026-11-29T10:26:37Z)
- (audit edge) `read the diff (core._started ignores lane new's base stamp until plan0_at) and ran test_lanes test_plan_gate test_big test_focus on the lane: 1100 tests` → pass: only red is test_big_tiers.TiersUnchanged, red on trunk too (serve.py:816 from T-7190); StartInLane red->green; fails closed (unstarted means the plan gate runs) [tree e302960c584f] (2026-11-29T10:30:14Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k StartInLane` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: StartInLane 1s; cpu 2.0 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:57:50Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k StartInLane` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 16 at a time; slowest: StartInLane 1s; cpu 2.0 s) / OK [ran] [tree c7e278fcd0b8] [world c30dcdb9a4] (2026-11-29T11:57:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90250baab5)` → as recorded before the merge, after lane tip 90250baab5 [tree c7e278fcd0b8] (2026-11-29T11:57:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90250baab5)` → as recorded before the merge, after lane tip 90250baab5 [tree c7e278fcd0b8] (2026-11-29T11:57:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90250baab5)` → as recorded before the merge, after lane tip 90250baab5 [tree c7e278fcd0b8] (2026-11-29T11:57:50Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 90250baab5)` → as recorded before the merge, after lane tip 90250baab5 [tree c7e278fcd0b8] (2026-11-29T11:57:50Z)
## Log
- 2026-11-29T08:02:02Z created
- 2026-11-29T10:19:45Z set priority=urgent, status=planned
- 2026-11-29T10:19:54Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-11-29T10:20:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7919.builder.md
- 2026-11-29T10:21:42Z focused
- 2026-11-29T10:21:42Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T10:30:13Z set priority=urgent
- 2026-11-29T10:52:25Z merged worktree-agent-a4970dd68ee863fd4 in merge train
- 2026-11-29T11:57:40Z scope: widened by the lane diff reviewed and merged at tip 90250baab5 (land)
- 2026-11-29T11:58:02Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T11:58:14Z done
- 2026-11-29T11:58:14Z land: close commit pending
- 2026-11-29T13:18:25Z committed 8e04e9469a (1 file)
- 2026-11-29T13:18:26Z land: close committed
- 2026-11-29T13:18:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4970dd68ee863fd4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7053 [FEATURE M, done, 4 steps] Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach… — lesson: A pool gate needs the same predicat…
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-7390 [FIX S, done, 1 steps] sampo lane new records no base on the brief, so sampo task prove refuses with 'no start commit on record' (T-7386, 2026-11-27)
- decision 2026-11-29: T-7834: the five test_lanes reds (Lanes.test_a_lane_without_edit…, RecoverAfterStop…, DerivedChangelog ×2, BuilderChores multiedit) and LaneStart.te…
- similar finished tasks took 1–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- .fm-scratch/bisect_test.sh
- .fm-scratch/bisect.sh
- plugin/lib/sampo/core.py
