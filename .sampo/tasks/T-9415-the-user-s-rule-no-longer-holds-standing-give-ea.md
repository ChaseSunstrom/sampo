---
id: T-9415
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:15Z
updated: 2026-12-03T17:31:35Z
asked: derived
---
# The user's rule no longer holds: Standing: give each worker a batch of several tasks at once, built from all rea…
## Raw request
> [steer-check 92827722@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing: give each worker a batch of several tasks at once, built from all rea…` has the check `python3 plugin/tests/run.py test_lanes.BatchTasksPerWorker`, and at commit f25875b55e20 it fails: exit 1: run.py: no test matches test_lanes.BatchTasksPerWorker. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-01T11:08:15Z created
- 2026-12-03T17:31:35Z dropped: duplicate of T-8323: its batch adds test_lanes.BatchTasksPerWorker (T-6973); absent on trunk only until T-8323 lands
## Follow-ups captured
