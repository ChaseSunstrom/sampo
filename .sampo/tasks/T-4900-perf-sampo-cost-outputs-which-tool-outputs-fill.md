---
id: T-4900
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T11:32:58Z
updated: 2026-11-26T01:50:32Z
batched_in: T-6699
---
# PERF: sampo cost --outputs: which tool outputs fill the context, weighted by how many…
## Raw request
> PERF: sampo cost --outputs: which tool outputs fill the context, weighted by how many later calls re-read them (tool, Bash command word, main vs subagent), so token cuts aim at the largest re-read share (T-4825's measure: 7 days, tool outputs 19% of 3.16B cache-read tokens; subagent Read 5.7%, grep 2.7%, sed ranges 2.8%, tests 0.5%, git 0.5%); prints aggregates only, never transcript text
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
- 2026-11-17T11:32:58Z created
- 2026-11-26T01:50:32Z batched into T-6699
## Follow-ups captured
