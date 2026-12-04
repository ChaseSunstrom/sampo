---
id: T-6465
type: PERFORMANCE
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:32:32Z
updated: 2026-11-26T01:50:30Z
asked: derived
group: Haiku-to-Sonnet escalation handoff cost
batched_in: T-6695
---
# Haiku→Sonnet builder escalation costs 4.0M equiv tokens per lane (11 lanes in 3 days,…
## Raw request
> PERF: Haiku→Sonnet builder escalation costs 4.0M equiv tokens per lane (11 lanes in 3 days, 251 turns median, 6x a Haiku-only lane): hand Sonnet a fresh, short handoff (failing test + diff + what Haiku tried) instead of continuing the long context, or start M-tier builders on Sonnet when their class's Haiku pass rate is low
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
- 2026-11-25T17:32:32Z created
- 2026-11-25T17:36:23Z set priority=urgent
- 2026-11-26T01:50:30Z batched into T-6695
## Follow-ups captured
