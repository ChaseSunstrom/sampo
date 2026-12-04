---
id: T-8497
type: CLEAN
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T01:56:50Z
updated: 2026-12-03T06:24:23Z
asked: derived
---
# Big plan's _weak lint keeps only can't-fail findings: a verify that reaches a live…
## Raw request
> CLEAN: big plan's _weak lint keeps only can't-fail findings: a verify that reaches a live service or reads Sampo state passes the plan gate (T-4221 review findings 4, 8, 10)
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
- 2026-11-30T01:56:50Z created
- 2026-12-03T06:24:23Z dropped: done on trunk: plugin/lib/sampo/big.py:323 _BLOCKING keeps can't-fail, reaches-a-live-service and reads-Sampo's-state findings (T-4299/T-6741)
## Follow-ups captured
