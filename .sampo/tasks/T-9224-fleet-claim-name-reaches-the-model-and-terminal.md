---
id: T-9224
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T04:13:21Z
updated: 2026-12-03T18:04:11Z
asked: derived
---
# Fleet claim name reaches the model and terminal: allowlist [A-Za-z0-9._@-] in fleet.py…
## Raw request
> fleet claim name reaches the model and terminal: allowlist [A-Za-z0-9._@-] in fleet.py _clean, not just control characters (T-3330 review, adversary LOW)
> (a follow-up captured on T-3330)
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
- 2026-12-01T04:13:21Z created
- 2026-12-03T18:04:11Z dropped: done on trunk: fleet.py:21 SAFE = [^A-Za-z0-9._:+-] and _clean (fleet.py:73) strips everything else from a remote claim field, not just control characters
## Follow-ups captured
