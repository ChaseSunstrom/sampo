---
id: T-8012
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T11:20:59Z
updated: 2026-11-29T23:25:18Z
asked: derived
batched_in: T-8289
---
# Sweep the other unguarded b.meta["lane"] reads that can KeyError on a lane-less brief…
## Raw request
> sweep the other unguarded b.meta["lane"] reads that can KeyError on a lane-less brief (core.py ~9474/9498, serve.py ~1522/1533, doctor.py ~3460, pilotsig.py ~1227, recover.py ~247): guard each or prove its filter, one test per real path (found by the T-7987 builder)
> (a follow-up captured on T-7987)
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
- 2026-11-29T11:20:59Z created
- 2026-11-29T23:25:18Z batched into T-8289
## Follow-ups captured
