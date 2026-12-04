---
id: T-3991
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T19:09:34Z
updated: 2026-11-26T01:50:19Z
batched_in: T-6675
---
# FIX: the coordinator can't make a one-line fix or merge in a finished lane without…
## Raw request
> FIX: the coordinator can't make a one-line fix or merge in a finished lane without resuming its builder: main can't focus a lane-held task, and sampo focus inside the lane doesn't satisfy the edit guard for the main session, so small lane fixes cost a subagent (2026-11-08: T-3963's doc line and two merges); give the coordinator a lane-scoped edit path (e.g. sampo lane fix ID) that the guard honours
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
- 2026-11-08T19:09:34Z created
- 2026-11-26T01:50:19Z batched into T-6675
## Follow-ups captured
