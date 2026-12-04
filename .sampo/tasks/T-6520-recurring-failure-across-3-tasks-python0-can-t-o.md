---
id: T-6520
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T19:49:44Z
updated: 2026-11-26T01:51:41Z
asked: derived
trigger: recurring-failure
trigger_key: a53f3c0ca65d2e83
inferred_deps: [T-4865, T-5121]
inferred_why: T-4865: named in its request; T-5121: named in its request
batched_in: T-6830
---
# Recurring failure across 3 tasks: python0: can't open file 'run.py': [errno 0] no such…
## Raw request
> Recurring failure across 3 tasks: python0: can't open file 'run.py': [errno 0] no such file or directory
> recurring-failure 88471bfb8106
> (hit in T-4865, T-5121, T-5197: find the cause and fix it once; fm recall and fm whyred help)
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
- 2026-11-25T19:49:44Z created
- 2026-11-26T01:51:41Z batched into T-6830
## Follow-ups captured
