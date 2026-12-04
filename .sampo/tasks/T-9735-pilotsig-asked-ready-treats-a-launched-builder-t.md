---
id: T-9735
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T23:31:12Z
updated: 2026-12-03T17:43:01Z
asked: derived
---
# pilotsig._asked_ready treats a launched builder that died without returning as live, so…
## Raw request
> FIX: pilotsig._asked_ready treats a launched builder that died without returning as live, so a changes_asked lane deadlocks (T-7874 follow-up). builder_proc is the launching session, so this needs a per-builder liveness record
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
- 2026-12-01T23:31:12Z created
- 2026-12-03T17:43:01Z dropped: duplicate of T-9716: same T-7874 remainder, _asked_ready treats a launched builder that died as live (T-9716 already carries the builder liveness fix)
## Follow-ups captured
