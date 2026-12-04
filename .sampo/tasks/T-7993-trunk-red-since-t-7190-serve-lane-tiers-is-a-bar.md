---
id: T-7993
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py]
depends_on: []
source: discovered
created: 2026-11-29T10:30:17Z
updated: 2026-11-29T11:20:57Z
asked: derived
base: d1d82dfa90b293c7d0dfbb3a614e5efcf0ebca8b
base_tree: 6e2e22d5e887c7f067fa665e9045325e6668f784
reviewed_tip: 50b947a444d2051a4e207c0bddcdfebaf53d0841
ptier: small
ptier_why: claimed S
accepted_tip: 50b947a444d2051a4e207c0bddcdfebaf53d0841
accepted_at: 1795948365.3
lane_stop: merged 2026-11-29T11:19:57Z
verified: strong
---
# Trunk red since T-7190: serve.LANE_TIERS is a bare S/M/L literal (test_big_tiers.TiersUnchanged)
## Raw request
> Trunk red since T-7190: serve.LANE_TIERS is a bare S/M/L literal (test_big_tiers.TiersUnchanged)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] no bare tier literal outside core.py — verify with `python3 plugin/tests/run.py test_big_tiers test_serve`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] LANE_TIERS reads core.TIERS minus core.BIG_TIERS
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_big_tiers -k TiersUnchanged` → ✗ exit 1 · Ran 4 tests in 7.8s (1 jobs, 16 at a time; slowest: TiersUnchanged 1s; cpu 6.7 s) / FAILED (1 classes: test_big_tiers.TiersUnchanged) (start tree + this task's tests) [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:32:01Z)
- `python3 plugin/tests/run.py test_big_tiers -k TiersUnchanged` → ✗ exit 1 · Ran 4 tests in 2.8s (1 jobs, 16 at a time; slowest: TiersUnchanged 1s; cpu 1.7 s) / FAILED (1 classes: test_big_tiers.TiersUnchanged) [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:32:01Z)
- (step 1) `python3 ~/.claude/foreman.lanes/T-7993/plugin/tests/run.py test_big_tiers -k TiersUnchanged` → exit 0 · Ran 4 tests in 9.9s (1 jobs, 16 at a time; slowest: TiersUnchanged 1s; cpu 1.7 s; waited 8 s of 10 s wall for a slot (77%), 8 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:32:41Z)
- (audit edge) `ran test_big_tiers.TiersUnchanged on trunk (red: serve.py:816) and on the lane (green); LANE_TIERS evaluates to ('S','M','L') since BIG_TIERS = XL/HUGE/GIANT` → same tuple as before, no bare literal left; any tier added to core.TIERS that isn't big now reaches builders without a second edit [tree ef0982e64f32] (2026-11-29T10:32:43Z)
- (ac 1) `python3 plugin/tests/run.py test_big_tiers test_serve` → exit 0 · Ran 179 tests in 25.1s (98 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 7s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 6s, BoardRun 5s; cpu 124.5 s; waited 10 s of 25 s wall for a slot (38%), 25 s summed over jobs; left free slots to others: fair share 1 s of 25 s wall); 8 more green in the cache / OK [ran] [tree 34f5ba1b8827] [world c30dcdb9a4] (2026-11-29T11:20:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 50b947a444)` → as recorded before the merge, after lane tip 50b947a444 [tree 34f5ba1b8827] (2026-11-29T11:20:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 50b947a444)` → as recorded before the merge, after lane tip 50b947a444 [tree 34f5ba1b8827] (2026-11-29T11:20:38Z)
## Log
- 2026-11-29T10:30:17Z created
- 2026-11-29T10:30:22Z set priority=urgent
- 2026-11-29T10:30:23Z lane: ~/.claude/foreman.lanes/T-7993 on foreman/T-7993
- 2026-11-29T10:32:42Z set priority=urgent
- 2026-11-29T11:19:57Z merged foreman/T-7993 in merge train
- 2026-11-29T11:20:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T11:20:47Z done
- 2026-11-29T11:20:47Z land: close commit pending
- 2026-11-29T11:20:56Z committed e5e1d4eae8 (1 file)
- 2026-11-29T11:20:57Z land: close committed
- 2026-11-29T11:20:57Z lane removed: ~/.claude/foreman.lanes/T-7993
## Follow-ups captured
## Regression test
test_big_tiers.TiersUnchanged (existing): red on trunk 5512f1aacd (['serve.py:816'] != []; fm task prove's start-tree run), green on lane tip 50b947a444 (evidence step 1). prove's current-tree run reads the main checkout, not the lane, so it cannot show green here.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/serve.py
