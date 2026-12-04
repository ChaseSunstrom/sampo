---
id: T-7601
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T06:48:20Z
updated: 2026-11-29T23:27:17Z
asked: derived
batched_in: T-8388
---
# The RunnerStop criteria should drive the pool, not internal functions; the LOCK_WAIT…
## Raw request
> the RunnerStop criteria should drive the pool, not internal functions; the LOCK_WAIT restore nit in cmd_run is still open; the rescan's resume of orphan lanes needs its own acceptance criterion
> (noticed by an agent; research T-7592-review)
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
- 2026-11-28T06:48:20Z created
- 2026-11-29T23:27:17Z batched into T-8388
## Follow-ups captured
