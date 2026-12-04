---
id: T-4369
type: SECURITY
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T19:14:30Z
updated: 2026-11-11T19:14:30Z
---
# FIX: Run.emit in sampo code does not strip terminal escapes from event text, so a note…
## Raw request
> FIX: Run.emit in sampo code does not strip terminal escapes from event text, so a note carrying model text (a plan title, a refusal quoting a verify) can drive the terminal that prints the events; _answer and T-4284's reason already make their text printable, emit itself should (noticed by T-4284's builder, not verified)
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
- 2026-11-11T19:14:30Z created
## Follow-ups captured
