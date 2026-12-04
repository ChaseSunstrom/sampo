---
id: T-9047
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T20:03:19Z
updated: 2026-11-30T21:00:01Z
asked: derived
done_in: T-9049
---
# A throughput ratchet at merge: the land and the gates refuse a merge that slows a…
## Raw request
> PERF: a throughput ratchet at merge: the land and the gates refuse a merge that slows a pipeline stage (queue, plan, build, review, fix, accept, land, close) past its recorded median by more than a set margin, measured from the lane ledger like the cost ratchet; T-6859 and T-8885 alarm after the fact, nothing stops the regression from landing (builder-done to trunk median 69.37 h, p90 193.62 h today)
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
- 2026-11-30T20:03:19Z created
- 2026-11-30T20:03:29Z batched into T-9049
- 2026-11-30T21:00:01Z done in T-9049 (batch)
## Follow-ups captured
