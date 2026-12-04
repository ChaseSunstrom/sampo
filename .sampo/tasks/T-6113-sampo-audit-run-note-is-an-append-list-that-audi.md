---
id: T-6113
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:08:10Z
updated: 2026-11-23T03:17:38Z
explore: true
asked: derived
---
# Sampo audit run --note is an append list that auditrun.run renders into the reviewer…
## Raw request
> SECURITY?: sampo audit run --note is an append list that auditrun.run renders into the reviewer prompt unguarded (not fenced as data), so text from findings or a lane could steer the reviewer; fence notes as data like the diff, test with a planted instruction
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
- 2026-11-23T03:08:10Z created
- 2026-11-23T03:17:38Z also: T-5707's pilot_note (lanepilot.py ~220: the fix delta and prior findings) is appended to every reviewer prompt in auditrun.run unfenced; fence it as data with the --note list
## Follow-ups captured
