---
id: T-6944
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T20:20:31Z
updated: 2026-11-30T05:33:33Z
asked: derived
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
done_in: T-8319
---
# Compact family() keeps a secret that appears in a command name; redact it like other…
## Raw request
> SECURITY: compact family() keeps a secret that appears in a command name; redact it like other secrets (noticed by T-6149)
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
- 2026-11-26T20:20:31Z created
- 2026-11-29T23:25:53Z batched into T-8319
- 2026-11-30T05:33:33Z done in T-8319 (batch)
## Follow-ups captured
