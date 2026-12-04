---
id: T-9973
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T08:43:32Z
updated: 2026-12-02T08:44:50Z
asked: derived
---
# FIX: _sweep swallows a SIGTERM: if _record_rows raises in the interrupt handler (a busy…
## Raw request
> FIX: _sweep swallows a SIGTERM: if _record_rows raises in the interrupt handler (a busy lock past the backoff), its LockTimeout replaces the SystemExit the sweep should exit with (T-7740 review edge) @plugin/lib/sampo/lanepilot.py
> (a follow-up captured on T-7740)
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
- 2026-12-02T08:43:32Z created
- 2026-12-02T08:44:50Z dropped: duplicate of T-9972 (same edge, captured twice by the follow settlement)
## Follow-ups captured
