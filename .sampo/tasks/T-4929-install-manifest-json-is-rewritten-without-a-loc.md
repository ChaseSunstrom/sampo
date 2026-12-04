---
id: T-4929
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: [T-4867]
source: followup
created: 2026-11-17T21:59:25Z
updated: 2026-11-18T01:49:15Z
---
# install-manifest.json is rewritten without a lock by setup.record_links (SessionStart)…
## Raw request
> install-manifest.json is rewritten without a lock by setup.record_links (SessionStart) and install-user, so an overlap can drop the other's undo keys; and links made before T-4867 are never recorded (a one-time backfill at SessionStart)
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
- 2026-11-17T21:59:25Z created
- 2026-11-18T01:49:15Z set depends_on=['T-4867']
## Follow-ups captured
