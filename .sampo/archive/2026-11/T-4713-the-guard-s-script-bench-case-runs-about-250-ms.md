---
id: T-4713
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T13:04:42Z
updated: 2026-11-15T20:08:12Z
done_in: T-4736
---
# The guard's :script bench case runs about 250 ms CPU against its 150 ms budget on the…
## Raw request
> the guard's :script bench case runs about 250 ms CPU against its 150 ms budget on the trunk (T-4686 builder's bench, before its change): either the budget row is not judged for that case or it has been over since T-4673; find which, and bring the script scan back inside the budget or set the budget from a measurement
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
- 2026-11-15T13:04:42Z created
- 2026-11-15T17:37:22Z batched into T-4736
- 2026-11-15T20:08:12Z done in T-4736 (batch)
## Follow-ups captured
