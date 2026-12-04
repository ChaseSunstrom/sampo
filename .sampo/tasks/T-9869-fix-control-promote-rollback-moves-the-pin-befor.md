---
id: T-9869
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T02:58:07Z
updated: 2026-12-02T02:58:07Z
asked: derived
inferred_deps: [T-8288]
inferred_why: T-8288: named in its request
---
# FIX: control promote/rollback moves the pin before its ledger row (control.py _move): a…
## Raw request
> FIX: control promote/rollback moves the pin before its ledger row (control.py _move): a crash between the two leaves a moved pin with no row, while _ledger's docstring says a crash after the move cannot lose that row. Reconcile on start or write the row first and say so. Found by T-8288's audit (edge lens).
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
- 2026-12-02T02:58:07Z created
## Follow-ups captured
