---
id: T-6548
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T23:24:17Z
updated: 2026-11-25T23:26:34Z
asked: derived
base: 61cb7ebf6408e5b8a24ef32df2d7aa7ad5733c63
base_tree: 576afbd75c77e5d3d9ce1611c9f1195c7d8b1ee7
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T23:24:19Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# A returned lane that no process holds is ended: a dead pilot fix round's leftovers no longer block recover and review forever
## Raw request
> A returned lane that no process holds is ended: a dead pilot fix round's leftovers no longer block recover and review forever
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] stop_causes(fresh) reads a returned lane with work after the return as ended when no process holds a path in it — verify with `python3 plugin/tests/run.py test_lanes.ReturnedUnheld`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test, then the check in stop_causes
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_lanes.ReturnedUnheld` → ✗ exit 1 · run.py: no test matches test_lanes.ReturnedUnheld (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 97c58dbc29de] [world c30dcdb9a4] (2026-11-25T23:25:12Z)
- `python3 plugin/tests/run.py test_lanes.ReturnedUnheld` → ✗ exit 1 · Ran 5 tests in 14.6s (1 jobs, 16 at a time; slowest: ReturnedUnheld 2s; cpu 3.5 s) / FAILED (1 classes: test_lanes.ReturnedUnheld) [ran] [tree 97c58dbc29de] [world c30dcdb9a4] (2026-11-25T23:25:12Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.ReturnedUnheld test_lanes.RecoverAfterStop test_lanes.LaneRecovery` → exit 0 · Ran 0 tests in 10.7s (0 jobs, 16 at a time; slowest: ; cpu 10.1 s); 37 more green in the cache / OK [ran] [tree 30165232f9d2] [world c30dcdb9a4] (2026-11-25T23:26:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.ReturnedUnheld` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 5 more green in the cache / OK [ran] [tree 30165232f9d2] [world c30dcdb9a4] (2026-11-25T23:26:18Z)
- (audit adversary) `self: _returned_quiet also reads a return as ended when this return's pilot ran (pilot_done_for) and holds the lane no more; tests for dead/held/older pilots` → a SendMessage resume clears builder_returned so it is never quiet by this; a live fix session or a killed pilot whose claude runs on is held (pilotsig.held); a failed held read fails closed [tree 30165232f9d2] (2026-11-25T23:26:18Z)
- (audit edge) `self: _returned_quiet also reads a return as ended when this return's pilot ran (pilot_done_for) and holds the lane no more; tests for dead/held/older pilots` → an older return's pilot (pilot_done_for differs) keeps the old quiet rule [tree 30165232f9d2] (2026-11-25T23:26:18Z)
- (audit self) `self: _returned_quiet also reads a return as ended when this return's pilot ran (pilot_done_for) and holds the lane no more; tests for dead/held/older pilots` → no findings [tree 30165232f9d2] (2026-11-25T23:26:18Z)
## Log
- 2026-11-25T23:24:17Z created
- 2026-11-25T23:24:19Z focused
- 2026-11-25T23:24:19Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T23:26:25Z affected tests waived: the three recovery classes ran green above
- 2026-11-25T23:26:28Z done
- 2026-11-25T23:26:34Z committed f50c7b045 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6238 [FEATURE M, active, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6305 [FIX M, active, 2 steps] A changes_asked lane is not resumable without a hand --force when the pilot's own…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
