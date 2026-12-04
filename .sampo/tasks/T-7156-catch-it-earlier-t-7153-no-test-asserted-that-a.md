---
id: T-7156
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T05:32:54Z
updated: 2026-11-29T23:24:53Z
asked: derived
inferred_deps: [T-7110]
inferred_why: T-7110: named in its request
batched_in: T-8267
---
# Catch it earlier (T-7153): no test asserted that a lane whose builder is gone ever…
## Raw request
> T-7153 (Orphaned lanes: a lane whose builder died shows 'building' forever and nothing takes it back (18 here, 5 h to 475 h): the queue runner resumes it, the board says stalled) wasn't caught before it shipped: no test asserted that a lane whose builder is gone ever leaves building: resume_cause (T-7110) covered land parks and pilot dead ends only, and the board's state chain fell through to building by default; no outcome check alarmed on a lane untouched for hours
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
- 2026-11-27T05:32:54Z created
- 2026-11-29T23:24:53Z batched into T-8267
## Follow-ups captured
