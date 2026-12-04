---
id: T-6120
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:18:47Z
updated: 2026-11-26T01:50:50Z
asked: derived
batched_in: T-6735
---
# The pilot's local reviews run one lens at a time (up to 120 s each, five lenses = 10…
## Raw request
> PERF: the pilot's local reviews run one lens at a time (up to 120 s each, five lenses = 10 min) and are never cached: ask lenses in parallel up to the endpoint's free session slots, and cache local verdicts with T-6044's key (diff hash, lens, model, prompt version)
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
- 2026-11-23T03:18:47Z created
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
