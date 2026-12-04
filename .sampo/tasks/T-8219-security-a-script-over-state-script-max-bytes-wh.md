---
id: T-8219
type: SECURITY
tier: S
status: captured
priority: normal
scope: [plugin/lib/fmguard.py]
depends_on: []
source: discovered
created: 2026-11-29T20:56:29Z
updated: 2026-11-29T23:25:47Z
asked: derived
batched_in: T-8314
---
# SECURITY: a script over _STATE_SCRIPT_MAX bytes whose FOREMAN_STATE= line sits past the…
## Raw request
> SECURITY: a script over _STATE_SCRIPT_MAX bytes whose FOREMAN_STATE= line sits past the cap is read only to the cap; present before T-8155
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
- 2026-11-29T20:56:29Z created
- 2026-11-29T23:25:47Z batched into T-8314
## Follow-ups captured
