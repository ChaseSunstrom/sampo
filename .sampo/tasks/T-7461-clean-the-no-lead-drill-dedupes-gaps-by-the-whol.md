---
id: T-7461
type: CLEAN
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T20:24:47Z
updated: 2026-11-29T23:25:09Z
asked: derived
batched_in: T-8281
---
# CLEAN: the no-lead drill dedupes gaps by the whole normalized reason, so a random token…
## Raw request
> CLEAN: the no-lead drill dedupes gaps by the whole normalized reason, so a random token in a reason defeats dedupe; key on the stage and the first stable line. child_stops reads the whole ledger, so a concurrent drill's stops can suppress this one's close stop: scope it to this run's session. (T-5771 review, LOW)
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
- 2026-11-27T20:24:47Z created
- 2026-11-29T23:25:09Z batched into T-8281
## Follow-ups captured
