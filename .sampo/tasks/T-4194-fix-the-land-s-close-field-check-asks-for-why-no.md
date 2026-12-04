---
id: T-4194
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T06:23:48Z
updated: 2026-11-26T01:50:43Z
batched_in: T-6722
---
# FIX: the land's close-field check asks for why-not-caught in words that point at a flag:…
## Raw request
> FIX: the land's close-field check asks for why-not-caught in words that point at a flag: an M/L FIX lane with a WHY-NOT-CAUGHT line in its Close fields is still told 'why-not-caught missing' at every accept and land (T-4138, T-4175, 2026-11-11), because close_fields has no such key and the close reads the brief's 'Why not caught' section; accept the line in Close fields and name the section in the refusal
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
- 2026-11-11T06:23:48Z created
- 2026-11-26T01:50:43Z batched into T-6722
## Follow-ups captured
