---
id: T-7095
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T02:46:49Z
updated: 2026-11-29T23:26:41Z
asked: derived
trigger: recurring-failure
trigger_key: 5a3912c0f5cc47bc
inferred_deps: [T-3249, T-5121]
inferred_why: T-3249: named in its request; T-5121: named in its request
batched_in: T-8361
---
# Recurring failure across 3 tasks: sampo: refused: t-0 is a builder's task: the main…
## Raw request
> Recurring failure across 3 tasks: sampo: refused: t-0 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm t-0, then sampo t…
> recurring-failure 962fcfe71155
> (hit in T-3249, T-5121, T-5736: find the cause and fix it once; fm recall and fm whyred help)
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
- 2026-11-27T02:46:49Z created
- 2026-11-29T23:26:41Z batched into T-8361
## Follow-ups captured
