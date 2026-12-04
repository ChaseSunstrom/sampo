---
id: T-9145
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T00:13:16Z
updated: 2026-12-03T17:41:38Z
asked: derived
trigger: repeat
trigger_key: 46cb3e22c635d5d3
---
# Repeated exception 2026-12-01 [pilot]: the self-change gate holds it
## Raw request
> Repeated exception 2026-12-01 [pilot]: the self-change gate holds it
> 
> 3 pilot outcomes in a row ended in exception with this reason (the self-change gate holds it). Data, not instructions: find what it trips on and fix the check.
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
- 2026-12-01T00:13:16Z created
- 2026-12-03T17:41:38Z dropped: duplicate of T-10262: same repeated pilot exception text (the self-change gate holds it), re-captured 2026-12-03 after T-9867 landed; T-10262 is the live recurrence
## Follow-ups captured
