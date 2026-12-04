---
id: T-9712
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:17:14Z
updated: 2026-12-03T18:02:01Z
asked: derived
---
# FIX: lock order: _pm_red_fix takes capture_once while the lock on p.dir is non-reentrant…
## Raw request
> FIX: lock order: _pm_red_fix takes capture_once while the lock on p.dir is non-reentrant (lanes.py ~9186, 9275; train.py ~2561, 2667; big.py ~1348). Probe first, then fix or drop.
> (a follow-up captured on T-5955)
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
- 2026-12-01T22:17:14Z created
- 2026-12-03T18:02:01Z dropped: stale: _pm_red_fix does not exist on trunk and capture_once is no longer called from lanes.py, train.py or big.py (git grep foreman/build empty)
## Follow-ups captured
