---
id: T-3773
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:53:00Z
updated: 2026-12-03T17:55:03Z
---
# Sampo shot takes a viewport height (and a tall preset), so UI QA can shoot tall layouts;…
## Raw request
> FEATURE: sampo shot takes a viewport height (and a tall preset), so UI QA can shoot tall layouts; the T-3730 Board builder couldn't check a tall viewport (2026-11-07)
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
- 2026-11-07T23:53:00Z created
- 2026-12-03T17:55:03Z dropped: done on trunk: plugin/lib/sampo/shot.py takes --height H (1 to 10000, MAX_HEIGHT) and --full (tall page shot up to 16384 css px)
## Follow-ups captured
