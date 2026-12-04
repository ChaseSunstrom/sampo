---
id: T-8834
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T13:43:33Z
updated: 2026-11-30T13:43:33Z
asked: derived
inferred_deps: [T-8697]
inferred_why: T-8697: named in its request
---
# turn_limit, api_error, killed and timeout stops get their own route (a verify-pass…
## Raw request
> FIX: turn_limit, api_error, killed and timeout stops get their own route (a verify-pass review, one resume for api_error/killed, a bigger turn budget for turn_limit); until then they take the uncommitted recovery (T-8697 decision)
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
- 2026-11-30T13:43:33Z created
## Follow-ups captured
