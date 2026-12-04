---
id: T-7455
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T20:04:16Z
updated: 2026-11-29T23:25:18Z
asked: derived
inferred_deps: [T-7047]
inferred_why: T-7047: named in its request
batched_in: T-8289
---
# T-7047 step 3 claimed breaker.check in the smoke retry and train retry loops; neither…
## Raw request
> T-7047 step 3 claimed breaker.check in the smoke retry and train retry loops; neither calls it (only lanes.recover calls breaker.guard). Wire the breaker to those repeat loops, or confirm they are bounded by a counter and say so in the brief.
> (a follow-up captured on T-7047)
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
- 2026-11-27T20:04:16Z created
- 2026-11-29T23:25:18Z batched into T-8289
## Follow-ups captured
