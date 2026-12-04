---
id: T-7005
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:29:13Z
updated: 2026-12-03T17:36:25Z
asked: derived
---
# concerns.py's deeper reproduce step (T-4160, DEEPER_STEP) is not a SURFACE_STEP, so a…
## Raw request
> FIX: concerns.py's deeper reproduce step (T-4160, DEEPER_STEP) is not a SURFACE_STEP, so a second complaint on a done surface step can close without a fresh surface run; decide whether the deeper step needs its own surface evidence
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
- 2026-11-26T23:29:13Z created
- 2026-12-03T17:36:25Z dropped: done on trunk: concerns.py:58 DEEPER_STEP is matched with SURFACE_STEP in surface_gaps (concerns.py:1329, 1717), so a second complaint needs its own surface run
## Follow-ups captured
