---
id: T-3987
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T19:01:22Z
updated: 2026-11-08T19:01:22Z
---
# FIX: core.ready_parents (T-3954) treats a part missing from load_briefs as not done, but…
## Raw request
> FIX: core.ready_parents (T-3954) treats a part missing from load_briefs as not done, but done briefs move to archive/ after a while, so an L parent whose early parts were archived is never offered as ready; look parts up in the closed index too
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
- 2026-11-08T19:01:22Z created
## Follow-ups captured
