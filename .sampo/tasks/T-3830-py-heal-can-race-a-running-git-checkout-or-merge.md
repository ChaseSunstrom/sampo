---
id: T-3830
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T04:23:24Z
updated: 2026-11-26T01:50:26Z
batched_in: T-6687
---
# py.heal can race a running git checkout or merge: an empty-in-transit file whose index…
## Raw request
> py.heal can race a running git checkout or merge: an empty-in-transit file whose index entry still equals HEAD is replaced with HEAD's blob mid-write (plugin/lib/sampo/py.py heal, SessionStart in hooks.py); skip while .git has an index.lock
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
- 2026-11-08T04:23:24Z created
- 2026-11-26T01:50:26Z batched into T-6687
## Follow-ups captured
