---
id: T-4305
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T16:47:12Z
updated: 2026-11-28T11:45:43Z
done_in: T-6736
---
# FIX: detached ship leftovers from the T-4239 fix (its builder's notes): the first…
## Raw request
> FIX: detached ship leftovers from the T-4239 fix (its builder's notes): the first marker-lock acquire in _ship_child is unguarded (an OSError there ends the child with no record); in the unlocked path a ship request arriving between the marker read and the finally can be lost.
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
- 2026-11-11T16:47:12Z created
- 2026-11-26T01:50:51Z batched into T-6736
- 2026-11-28T11:45:43Z done in T-6736 (batch)
## Follow-ups captured
