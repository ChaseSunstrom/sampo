---
id: T-10252
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T23:01:45Z
updated: 2026-12-03T17:48:50Z
asked: derived
group: same test_serve HeldStartWaits red
---
# test_serve.HeldStartWaits fails on the base commit: a fresh start never happens after a…
## Raw request
> FIX: test_serve.HeldStartWaits fails on the base commit: a fresh start never happens after a pilot hold clears (AssertionError 0 != 1, 125 s wait)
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
- 2026-12-02T23:01:45Z created
- 2026-12-03T17:48:50Z dropped: duplicate of T-10008: HeldStartWaits red on trunk (active, urgent; still red now: lane not removed after refused start)
## Follow-ups captured
