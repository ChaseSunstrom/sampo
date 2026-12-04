---
id: T-6498
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T18:57:10Z
updated: 2026-11-26T01:50:50Z
asked: derived
group: steward label correctness and cost
batched_in: T-6735
---
# steward_labels rows re-reads the ledger and every brief on each call (_context); run…
## Raw request
> PERF: steward_labels rows re-reads the ledger and every brief on each call (_context); run with all five uses reads them five times: build the context once and pass it in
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
- 2026-11-25T18:57:10Z created
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
