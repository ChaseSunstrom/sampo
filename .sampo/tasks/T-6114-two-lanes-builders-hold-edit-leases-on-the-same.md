---
id: T-6114
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:08:11Z
updated: 2026-11-26T01:50:51Z
asked: derived
batched_in: T-6737
---
# Two lanes' builders hold edit leases on the same test file at once (a local run and a…
## Raw request
> FIX: two lanes' builders hold edit leases on the same test file at once (a local run and a Claude recover builder both on test_lanepilot_fix.py): the second builder's edit is refused and it stops unfinished; brief-time overlap should stack or queue the second lane, or the lease should name when it frees and the builder wait for it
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
- 2026-11-23T03:08:11Z created
- 2026-11-26T01:50:51Z batched into T-6737
## Follow-ups captured
