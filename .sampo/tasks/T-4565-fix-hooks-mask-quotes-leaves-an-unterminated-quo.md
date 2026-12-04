---
id: T-4565
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T15:16:52Z
updated: 2026-11-29T23:25:14Z
batched_in: T-8285
---
# FIX: hooks._mask_quotes leaves an unterminated quote unmasked, so a pipe after a stray…
## Raw request
> FIX: hooks._mask_quotes leaves an unterminated quote unmasked, so a pipe after a stray quote is read as a pipe inside the quote and a piped gate passes the refusal; test it and mask to the end of the line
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
- 2026-11-13T15:16:52Z created
- 2026-11-29T23:25:14Z batched into T-8285
## Follow-ups captured
