---
id: T-6535
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T21:06:29Z
updated: 2026-11-26T01:50:42Z
asked: derived
group: headless session read and spawn scoping
batched_in: T-6719
---
# Headless read scope residuals after T-6533: review sessions (auditrun, fm-audit-*) carry…
## Raw request
> SECURITY: headless read scope residuals after T-6533: review sessions (auditrun, fm-audit-*) carry no headless marker so the guard can't scope their reads; MCP filesystem tools (_MCP_FILE_RX) are unscoped for headless sessions; Bash out-of-lane reads by headless resolver sessions unverified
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
- 2026-11-25T21:06:29Z created
- 2026-11-26T01:50:42Z batched into T-6719
## Follow-ups captured
