---
id: T-9129
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T23:26:43Z
updated: 2026-11-30T23:26:43Z
asked: derived
trigger: recurring-failure
trigger_key: 95110e983ef6850f
inferred_deps: [T-3538, T-8091, T-8359]
inferred_why: T-3538: named in its request; T-8091: named in its request; T-8359: named in its request
---
# Recurring failure across 3 tasks: stderr:sampo: refused: t-0: capacity is never a block…
## Raw request
> Recurring failure across 3 tasks: stderr:sampo: refused: t-0: capacity is never a block (a builder slot, the lane count, the merge queue): leave it plann…
> recurring-failure 214eb2df042b
> (hit in T-3538, T-8091, T-8359: find the cause and fix it once; fm recall and fm whyred help)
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
- 2026-11-30T23:26:43Z created
## Follow-ups captured
