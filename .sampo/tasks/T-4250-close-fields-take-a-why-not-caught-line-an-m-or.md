---
id: T-4250
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:20:56Z
updated: 2026-11-30T06:40:59Z
batched_in: T-6722
---
# Close fields take a WHY-NOT-CAUGHT line: an M or L FIX lane's land close is refused for…
## Raw request
> Close fields take a WHY-NOT-CAUGHT line: an M or L FIX lane's land close is refused for it today unless the session sets the brief's 'Why not caught' section by hand; the builder contract asks for the line and close_fields reads it into that section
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
- 2026-11-11T11:20:56Z created
- 2026-11-26T01:50:43Z batched into T-6722
- 2026-11-30T06:40:59Z data: 307 WHY-NOT-CAUGHT lines, about 208 say no test covered the case; T-8667 (in T-8672) makes the builder report its edges and siblings (brainstorm T-8623)
## Follow-ups captured
