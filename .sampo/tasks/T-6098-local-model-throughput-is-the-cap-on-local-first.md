---
id: T-6098
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T02:46:42Z
updated: 2026-11-26T01:50:50Z
asked: derived
batched_in: T-6735
---
# Local model throughput is the cap on local-first: the home server serves 2 session…
## Raw request
> PERF: local model throughput is the cap on local-first: the home server serves 2 session slots, so about 6 local lanes an hour at ~20 min each, while ~100 Claude lanes can run; measure tokens per second per stream at 2, 4 and 8 parallel slots on the existing server (parallel decoding / continuous batching), and raise the box-wide session slots to the count that keeps per-stream speed within 20% (record the table); route the overflow to the cheapest Claude model only when every slot is busy past a wait bound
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
- 2026-11-23T02:46:42Z created
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
