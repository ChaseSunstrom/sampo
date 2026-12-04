---
id: T-6435
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T15:47:35Z
updated: 2026-11-26T01:49:48Z
asked: derived
inferred_deps: [T-5105, T-5501]
inferred_why: T-5105: named in its request; T-5501: named in its request
group: Haiku-to-Sonnet escalation handoff cost
batched_in: T-6629
---
# Haiku run workers exit 0 with the task still active (T-5105, T-5501): the lane is kept…
## Raw request
> FIX: Haiku run workers exit 0 with the task still active (T-5105, T-5501): the lane is kept for hand recovery. The runner should resume that worker once on Sonnet with the lane's own state, and file the stop reason (turn cap, context, gave up) on the task. Done when: an unfinished exit-0 lane is retried once on Sonnet automatically and its stop reason is logged.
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
- 2026-11-25T15:47:35Z created
- 2026-11-26T01:49:48Z batched into T-6629
## Follow-ups captured
