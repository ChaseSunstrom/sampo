---
id: T-5755
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:57Z
updated: 2026-11-30T03:10:26Z
done_in: T-8294
---
# Sampo misses: the report cache stats every brief path on each status call (about 3,400…
## Raw request
> sampo misses: the report cache stats every brief path on each status call (about 3,400 briefs) and its cold path is unmeasured; measure p50 cold and warm at today's brief count and bound the stat pass (T-5712 residual)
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
- 2026-11-22T08:14:57Z created
- 2026-11-29T23:25:24Z batched into T-8294
- 2026-11-30T03:10:26Z done in T-8294 (batch)
## Follow-ups captured
