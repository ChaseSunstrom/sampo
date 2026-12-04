---
id: T-7881
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T05:57:06Z
updated: 2026-11-30T04:57:50Z
asked: derived
done_in: T-8309
---
# A park for a red class that a later trunk commit fixed is never cleared (T-7801 parked…
## Raw request
> FIX: a park for a red class that a later trunk commit fixed is never cleared (T-7801 parked on test_guard_pipes.DataRead, fixed on trunk by T-7833), and lane land --first silently skips a parked lane. Re-check parks against the new trunk and name skipped --first ids.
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
- 2026-11-29T05:57:06Z created
- 2026-11-29T23:25:41Z batched into T-8309
- 2026-11-30T04:57:50Z done in T-8309 (batch)
## Follow-ups captured
