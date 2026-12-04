---
id: T-9972
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T08:43:10Z
updated: 2026-12-02T08:43:10Z
asked: derived
---
# FIX: _sweep swallows a SIGTERM: if _record_rows raises in the interrupt handler (a busy…
## Raw request
> FIX: _sweep swallows a SIGTERM: if _record_rows raises in the interrupt handler (a busy lock past the backoff), its LockTimeout replaces the SystemExit the sweep should exit with (T-7740 review edge) @plugin/lib/sampo/lanepilot.py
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
- 2026-12-02T08:43:10Z created
## Follow-ups captured
