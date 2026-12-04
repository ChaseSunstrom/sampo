---
id: T-4944
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T03:22:02Z
updated: 2026-11-26T01:49:51Z
batched_in: T-6633
---
# - `core.py:830` removes stamp files older than 7 days only when a switch prompt is…
## Raw request
> - `core.py:830` removes stamp files older than 7 days only when a switch prompt is handled. A lone stamp directory can grow if no switch is ever typed. Prune in `stamp_typed
> (a follow-up captured on T-3288)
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
- 2026-11-18T03:22:02Z created
- 2026-11-26T01:49:51Z batched into T-6633
## Follow-ups captured
