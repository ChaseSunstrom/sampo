---
id: T-7787
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T00:27:45Z
updated: 2026-11-30T05:33:33Z
asked: derived
done_in: T-8319
---
# The pilot fix-session gate (hooks._drive_lane_brief) trusts only the environment pilot…
## Raw request
> SECURITY: the pilot fix-session gate (hooks._drive_lane_brief) trusts only the environment pilot marker (headless_pilot/headless_lane); any process that sets those variables may edit a lane. Replace with a token the pilot issues per fix session, or a fix window the pilot records in state and the gate checks (T-7309 residual).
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
- 2026-11-29T00:27:45Z created
- 2026-11-29T23:25:53Z batched into T-8319
- 2026-11-30T05:33:33Z done in T-8319 (batch)
## Follow-ups captured
