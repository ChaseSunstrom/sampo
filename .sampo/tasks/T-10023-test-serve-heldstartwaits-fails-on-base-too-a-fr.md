---
id: T-10023
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T11:48:11Z
updated: 2026-12-03T17:46:38Z
asked: derived
---
# test_serve HeldStartWaits fails on base too: a fresh start waits for a pilot hold, then…
## Raw request
> FIX: test_serve HeldStartWaits fails on base too: a fresh start waits for a pilot hold, then never starts within 120 s after it clears (125 s, deterministic alone)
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
- 2026-12-02T11:48:11Z created
- 2026-12-03T17:46:38Z dropped: duplicate of T-10008: same HeldStartWaits red (a start held by a pilot round never starts once the hold clears), T-10008 is active with a lane
## Follow-ups captured
