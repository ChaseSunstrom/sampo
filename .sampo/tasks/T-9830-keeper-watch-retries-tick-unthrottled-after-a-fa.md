---
id: T-9830
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T01:26:59Z
updated: 2026-12-02T01:26:59Z
asked: derived
inferred_deps: [T-9121]
inferred_why: T-9121: named in its request
---
# keeper.watch retries tick() unthrottled after a failure (T-9121 builder noticed,…
## Raw request
> keeper.watch retries tick() unthrottled after a failure (T-9121 builder noticed, keeper.py ~231): throttle the retry so a failing tick cannot spin a core
> (a follow-up captured on T-9121)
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
- 2026-12-02T01:26:59Z created
## Follow-ups captured
