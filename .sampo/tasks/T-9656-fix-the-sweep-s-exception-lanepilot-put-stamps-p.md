---
id: T-9656
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/lanepilot.py]
depends_on: []
source: discovered
created: 2026-12-01T19:48:19Z
updated: 2026-12-01T19:48:19Z
asked: derived
---
# FIX: the sweep's exception (lanepilot put) stamps pilot_exc_* but not pilot_done_at, so…
## Raw request
> FIX: the sweep's exception (lanepilot put) stamps pilot_exc_* but not pilot_done_at, so the land's 45 min cooldown cannot see a sweep exception and re-asks at once; the shared try count still caps it (T-6966 review)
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
- 2026-12-01T19:48:19Z created
## Follow-ups captured
