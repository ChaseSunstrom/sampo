---
id: T-4460
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T10:27:14Z
updated: 2026-11-26T01:50:52Z
batched_in: T-6739
---
# PERF: stacked lanes (each branch built on the last, as T-4445 → T-4443 → T-4457 → T-4458…
## Raw request
> PERF: stacked lanes (each branch built on the last, as T-4445 → T-4443 → T-4457 → T-4458 → T-4459) each run their own full affected check: five checks queue for the same test slots for what the top lane's check already proves. Measured 2026-11-12: ten lane checks waiting 60 to 90 minutes each at load 30 to 45. A lane whose tip is an ancestor of another checking lane's tip could take that lane's green instead of running its own.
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
- 2026-11-12T10:27:14Z created
- 2026-11-26T01:50:52Z batched into T-6739
## Follow-ups captured
