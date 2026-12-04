---
id: T-4905
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T11:32:59Z
updated: 2026-11-26T01:50:26Z
inferred_deps: [T-2981]
inferred_why: T-2981: named in its request
batched_in: T-6687
---
# The breaker stamp is shared per project across all sessions, so one slow embed silences…
## Raw request
> the breaker stamp is shared per project across all sessions, so one slow embed silences the head for every parallel session. That may deserve its own task if the head goes live
> (noticed by an agent; research T-2981-recheck)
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
- 2026-11-17T11:32:59Z created
- 2026-11-26T01:50:26Z batched into T-6687
## Follow-ups captured
