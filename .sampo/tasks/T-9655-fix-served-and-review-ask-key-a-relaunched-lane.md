---
id: T-9655
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/pilotsig.py]
depends_on: []
source: discovered
created: 2026-12-01T19:48:17Z
updated: 2026-12-01T19:48:17Z
asked: derived
---
# FIX: _served and _review_ask key a relaunched lane on the raw builder_returned stamp,…
## Raw request
> FIX: _served and _review_ask key a relaunched lane on the raw builder_returned stamp, not lanes._builder_returned: a relaunch is served by its stale return, not its tip (docstring says tip; re-asks still happen since the tip moves). Use _builder_returned at pilotsig._served and train._review_ask (T-6966 review)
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
- 2026-12-01T19:48:17Z created
## Follow-ups captured
