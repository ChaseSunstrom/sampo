---
id: T-7812
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T01:55:25Z
updated: 2026-11-30T03:10:26Z
asked: derived
done_in: T-8294
---
# PERF: concerns.fold recomputes each done lane's rev-list and status on every call with…
## Raw request
> PERF: concerns.fold recomputes each done lane's rev-list and status on every call with no cache (about 1.9 s warm on this project); cache it on the lane tip the way finished.json does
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
- 2026-11-29T01:55:25Z created
- 2026-11-29T23:25:24Z batched into T-8294
- 2026-11-30T03:10:26Z done in T-8294 (batch)
## Follow-ups captured
