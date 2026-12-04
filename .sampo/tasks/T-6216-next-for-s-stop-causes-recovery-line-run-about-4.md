---
id: T-6216
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:06:21Z
updated: 2026-11-26T01:50:50Z
asked: derived
inferred_deps: [T-5789]
inferred_why: T-5789: named in its request
batched_in: T-6735
---
# next_for's stop_causes/recovery_line run about 49 git calls per fm ui build (2.0 s of…
## Raw request
> next_for's stop_causes/recovery_line run about 49 git calls per fm ui build (2.0 s of the 3.4 s before T-5789): cache them per lane keyed on its tip and lane_stop, so a ui build makes no git call for an unchanged lane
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
- 2026-11-23T06:06:21Z created
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
