---
id: T-8967
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T17:46:06Z
updated: 2026-12-03T17:30:37Z
asked: derived
---
# The runner leaves 20 of 32 slots idle while 103 queued tasks have no scope and 51 have a…
## Raw request
> PERF: the runner leaves 20 of 32 slots idle while 103 queued tasks have no scope and 51 have a plan gap; a cheap Haiku pass should write the scope and plan for the head of those so the slots fill (2026-11-30 heartbeat)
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
- 2026-11-30T17:46:06Z created
- 2026-12-03T17:30:37Z dropped: duplicate of T-9177: same 2026-11-30 idle-slot incident (31 of 32 slots idle, queued heads plan-gapped); the Haiku planning pass it asks for exists (serve._plan_backlog, T-7119) and T-9177 fixes why it leaves heads gapped
## Follow-ups captured
