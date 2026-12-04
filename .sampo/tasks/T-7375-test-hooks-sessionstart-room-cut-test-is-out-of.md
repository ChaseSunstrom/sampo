---
id: T-7375
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T14:34:00Z
updated: 2026-12-03T17:33:33Z
asked: derived
---
# test_hooks SessionStart room-cut test is out of date in this lane: the lane's…
## Raw request
> FIX: test_hooks SessionStart room-cut test is out of date in this lane: the lane's _leads_note has the T-7279 half-room code, its test is the older version; trunk's T-7358 test fix is not in the lane (11 commits behind)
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
- 2026-11-27T14:34:00Z created
- 2026-12-03T17:33:33Z dropped: done on trunk: T-7358 (20c3315682) fixed the room-cut test; plugin/tests/test_hooks.py:1480-1493 holds the T-7279-sized version
## Follow-ups captured
