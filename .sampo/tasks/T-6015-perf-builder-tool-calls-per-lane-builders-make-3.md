---
id: T-6015
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T22:30:11Z
updated: 2026-11-26T01:51:30Z
asked: derived
inferred_deps: [T-4880]
inferred_why: T-4880: named in its request
batched_in: T-6810
---
# PERF: builder tool calls per lane — builders make 32-256 tool calls, each re-reading the…
## Raw request
> PERF: builder tool calls per lane — builders make 32-256 tool calls, each re-reading the whole growing context (T-5982's builder read 14.3M cached tokens, T-5985's 10.3M); meter tool calls and cache-read tokens per lane in the cost-per-lane baseline, then cut them: batched reads in one turn, symbol ranges from the brief, a tool-call budget in fm-builder.md that the lane's cost line reports against
> (a follow-up captured on T-4880)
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
- 2026-11-22T22:30:11Z created
- 2026-11-26T01:51:30Z batched into T-6810
## Follow-ups captured
