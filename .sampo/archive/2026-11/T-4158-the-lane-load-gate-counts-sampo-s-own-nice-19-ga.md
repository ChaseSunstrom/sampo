---
id: T-4158
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T05:04:09Z
updated: 2026-11-11T07:32:12Z
done_in: T-4175
---
# The lane load gate counts Sampo's own nice-19 gate runs (a land train plus a close ran…
## Raw request
> FIX: the lane load gate counts Sampo's own nice-19 gate runs (a land train plus a close ran together at load 28-40 on 16 CPUs for 20+ min on 2026-11-10) so no builder brief is issued while a land runs: measure strain without niced work (CPU pressure or load of nice<10 tasks), or let briefs through when the load is Sampo's own gates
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
- 2026-11-11T05:04:09Z created
- 2026-11-11T05:27:49Z batched into T-4175
- 2026-11-11T07:32:12Z done in T-4175 (batch)
## Follow-ups captured
