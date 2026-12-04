---
id: T-6910
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T08:45:00Z
updated: 2026-11-29T23:26:24Z
asked: derived
batched_in: T-8346
---
# The user's rule no longer holds: Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr…
## Raw request
> [steer-check 77462e27@ee46bf982bdb] fm genesis steer (T-2350): the user's rule `Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr…` has the check `python3 plugin/tests/run.py test_lanes`, and at commit ee46bf982bdb it fails: exit 1: FAILED (2 classes: test_lanes.SpeedStandingAccept, test_lanes.SpeedStanding). Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T08:45:00Z created
- 2026-11-29T23:26:24Z batched into T-8346
## Follow-ups captured
