---
id: T-9646
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T19:30:51Z
updated: 2026-12-01T19:30:51Z
asked: derived
inferred_deps: [T-9204]
inferred_why: T-9204: named in its request
---
# fm lane recover's brief for a train-parked lane drops the park reason: T-9204, parked at…
## Raw request
> FIX: fm lane recover's brief for a train-parked lane drops the park reason: T-9204, parked at 13:23 because its merge turned test_serve.Run red, got a recover brief that named no red class (only 'no writer answered' lines), so the resumed builder would not know what to fix. The recover brief should carry the lane_train_red classes as a first criterion and step (merge foreman/build, run the red classes, fix).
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
- 2026-12-01T19:30:51Z created
## Follow-ups captured
