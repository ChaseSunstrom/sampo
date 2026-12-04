---
id: T-6363
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-25T09:47:46Z
updated: 2026-11-26T01:51:30Z
asked: derived
batched_in: T-6810
---
# An idempotent sampo lane start sets lane_started even when its leases were not taken…
## Raw request
> an idempotent sampo lane start sets lane_started even when its leases were not taken (lock timeout) and never retries them; only the first edit takes them (T-6158 builder noticed). Retry the leases on the next start or edit when the start took none.
> (a follow-up captured on T-6158)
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
- 2026-11-25T09:47:46Z created
- 2026-11-26T01:51:30Z batched into T-6810
## Follow-ups captured
