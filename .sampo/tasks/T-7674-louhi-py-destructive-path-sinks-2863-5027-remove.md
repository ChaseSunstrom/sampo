---
id: T-7674
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-28T10:47:23Z
updated: 2026-11-29T23:27:58Z
asked: derived
batched_in: T-8423
---
# louhi.py destructive path sinks (2863, 5027) remove a path built from s["id"]; an empty…
## Raw request
> SECURITY: louhi.py destructive path sinks (2863, 5027) remove a path built from s["id"]; an empty id would remove the run folder. Verify louhi.py:522 rejects empty ids; guard if not.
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
- 2026-11-28T10:47:23Z created
- 2026-11-29T23:27:58Z batched into T-8423
## Follow-ups captured
