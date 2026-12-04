---
id: T-4948
type: SECURITY
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-18T04:10:14Z
updated: 2026-12-03T06:28:05Z
---
# research.fetch has no size cap: a huge or endless page fills memory; cap the read like…
## Raw request
> research.fetch has no size cap: a huge or endless page fills memory; cap the read like the Claude Code changelog probe (2 MB) and say it was cut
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
- 2026-11-18T04:10:14Z created
- 2026-12-03T06:28:05Z dropped: done on trunk: plugin/lib/sampo/research.py:41,100 MAX_PAGE (3 MB) caps fetch's read loop (plus a deadline), so a huge or endless page no longer fills memory
## Follow-ups captured
