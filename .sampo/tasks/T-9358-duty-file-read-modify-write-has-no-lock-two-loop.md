---
id: T-9358
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T09:17:23Z
updated: 2026-12-03T17:59:59Z
asked: derived
---
# Duty file read-modify-write has no lock: two loopback starts can drop a record…
## Raw request
> Duty file read-modify-write has no lock: two loopback starts can drop a record (shadow.py _duty_open/_duty_close)
> (a follow-up captured on T-7362)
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
- 2026-12-01T09:17:23Z created
- 2026-12-03T17:59:59Z dropped: done on trunk: shadow.py _duty_open (line ~396) and _duty_close (line 404) both run their read-modify-write under _duty_lock()
## Follow-ups captured
