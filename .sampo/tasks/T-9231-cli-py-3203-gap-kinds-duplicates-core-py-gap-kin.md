---
id: T-9231
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:14:15Z
updated: 2026-12-01T04:14:15Z
asked: derived
---
# cli.py:3203 `_GAP_KINDS` duplicates core.py `GAP_KINDS` as a separate table, so the two…
## Raw request
> cli.py:3203 `_GAP_KINDS` duplicates core.py `GAP_KINDS` as a separate table, so the two can drift. Also, trunk's serve.py:2088 backlog trigger ignores `deferred` (a past finding, still open)
> (a follow-up captured on T-3330)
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
- 2026-12-01T04:14:15Z created
## Follow-ups captured
