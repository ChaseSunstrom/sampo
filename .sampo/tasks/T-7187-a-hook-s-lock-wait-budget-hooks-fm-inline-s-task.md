---
id: T-7187
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:15:53Z
updated: 2026-11-29T23:25:05Z
asked: derived
batched_in: T-8277
---
# A hook's lock-wait budget: hooks._fm_inline's task call and focus each wait up to SLACK…
## Raw request
> FIX: a hook's lock-wait budget: hooks._fm_inline's task call and focus each wait up to SLACK s, so a 3-request hook under a held lock can reach ~5.2 s against the 5 s harness kill; pass the remaining budget and skip focus under ~1.2 s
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
- 2026-11-27T06:15:53Z created
- 2026-11-29T23:25:05Z batched into T-8277
## Follow-ups captured
