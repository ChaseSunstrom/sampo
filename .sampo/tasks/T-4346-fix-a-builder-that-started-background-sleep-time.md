---
id: T-4346
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T17:38:07Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6664
---
# FIX: a builder that started background sleep timers is woken by each one after its final…
## Raw request
> FIX: a builder that started background sleep timers is woken by each one after its final report, and so is the session that launched it: T-4297's builder (2026-11-11) reported done, then four more times 'that notification is a finished sleep timer, the report stands', each wake re-reading its 47,000-token context and starting a turn in the parent. Done when the fm-builder and fm-reproducer agent texts say to wait in the foreground (never a background sleep or timer), a builder's brief says the same in its rules, and a PreToolUse check in a worker session refuses a background command that is only a sleep, naming the foreground wait.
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
- 2026-11-11T17:38:07Z created
- 2026-11-26T01:50:13Z batched into T-6664
## Follow-ups captured
