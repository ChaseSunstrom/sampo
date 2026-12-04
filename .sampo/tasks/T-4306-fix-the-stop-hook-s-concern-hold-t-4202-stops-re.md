---
id: T-4306
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T16:47:13Z
updated: 2026-11-11T16:47:13Z
---
# FIX: the Stop hook's concern hold (T-4202) stops reading the book after 40 rows in a row…
## Raw request
> FIX: the Stop hook's concern hold (T-4202) stops reading the book after 40 rows in a row older than the turn: a booking backlog of more than 40 stale rows written after a fresh one hides it (the concern is missed, never held twice), because a tick books a backlog newest first and the next tick books older rows. Read by a recorded offset of the book at turn start instead of a stale-run count; and HOLD_BENCH (the cost numbers) lives only in the test helper: make it a sampo perf probe.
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
- 2026-11-11T16:47:13Z created
## Follow-ups captured
