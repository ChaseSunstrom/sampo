---
id: T-7450
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T19:47:36Z
updated: 2026-11-29T23:26:41Z
asked: derived
trigger: recurring-failure
trigger_key: ad00e79d87bd7514
inferred_deps: [T-5121, T-5501]
inferred_why: T-5121: named in its request; T-5501: named in its request
batched_in: T-8361
---
# Recurring failure across 3 tasks: ls: cannot access 'andon.md': no such file or directory
## Raw request
> Recurring failure across 3 tasks: ls: cannot access 'andon.md': no such file or directory
> recurring-failure b887f4d9fd0e
> (hit in T-5121, T-5501, T-6855: find the cause and fix it once; fm recall and fm whyred help)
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
- 2026-11-27T19:47:36Z created
- 2026-11-29T23:26:41Z batched into T-8361
## Follow-ups captured
