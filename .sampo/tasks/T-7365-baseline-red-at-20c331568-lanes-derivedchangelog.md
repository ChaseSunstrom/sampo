---
id: T-7365
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lane_overlap.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_land.py]
depends_on: []
source: discovered
created: 2026-11-27T13:51:56Z
updated: 2026-12-02T13:45:53Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_lanes.py, python3 -m unittest discover -s plugin/tests -p test_lane_land.py, python3 -m unittest discover -s plugin/tests -p test_lanepilot.py]
done_in: T-8412
---
# Baseline red at 20c331568, lanes: DerivedChangelog accepts a refused report and a None subject, Lanes worktree binding, RecoverAfterStop, empty-lane fast-forward, NameError lanes in AffectedGate and SideTrees
## Raw request
> Baseline red at 20c331568, lanes: DerivedChangelog accepts a refused report and a None subject, Lanes worktree binding, RecoverAfterStop, empty-lane fast-forward, NameError lanes in AffectedGate and SideTrees
## Interpretation
Reading 1: the lane regressions are code defects, such as a refused report accepted by DerivedChangelog, a None subject, a worktree binding bug, a RecoverAfterStop failure, an empty-lane fast-forward error, and NameError in AffectedGate and SideTrees. Each needs its culprit commit found and fixed in code. Reading 2: some of these are pins that the culprit commit changed on purpose, so the tests should be updated with the reason. Reading 1 holds for the NameError and None-subject items, since a NameError is never a deliberate rule, and the brief says to fix code first and pin only deliberate rule changes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the lane classes pass on trunk — verify with `python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run each class alone on trunk, bisect each red name to its culprit commit, and fix the code in that commit. Fails if: several names share one culprit, which means one fix covers several names and the per-culprit commits must be grouped. 2. do less: fix only the NameErrors and pin the rest. Likely outcome: the brief's per-culprit rule is broken and the refused-report acceptance stays unfixed. 3. do more: refactor the lane module around these paths. Fails if: it widens the diff beyond the reds and risks new regressions. Choice 1 (78%): bisect, fix each culprit's code, and pin only where a deliberate rule change is shown, since this matches the brief and keeps each fix traceable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] run the classes alone on trunk; for each red name the culprit commit and whether code or pin is wrong  <- CURRENT
2. [ ] fix each (code first; a pin only when the culprit deliberately changed the rule, with its reason), one commit per culprit
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T13:51:56Z created
- 2026-11-27T13:52:09Z set priority=urgent
- 2026-11-27T14:00:29Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:00:47Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lane_overlap.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_land.py
- 2026-11-29T23:27:46Z batched into T-8412
- 2026-12-02T13:45:53Z done in T-8412 (batch)
## Follow-ups captured
