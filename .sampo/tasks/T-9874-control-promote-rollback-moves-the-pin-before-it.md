---
id: T-9874
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T03:07:25Z
updated: 2026-12-02T03:10:49Z
asked: derived
---
# Control promote/rollback moves the pin before its ledger row (control.py _move): a crash…
## Raw request
> control promote/rollback moves the pin before its ledger row (control.py _move): a crash between the two leaves a moved pin with no row, while _ledger's docstring says a crash after the move cannot lose that row. Reconcile on start or write the row first and say so. Found by T-8288's audit (edge lens).
> (a follow-up captured on T-8288)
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
- 2026-12-02T03:07:25Z created
- 2026-12-02T03:10:49Z dropped: duplicate of T-9869 (pin written before ledger row; same fix)
## Follow-ups captured
