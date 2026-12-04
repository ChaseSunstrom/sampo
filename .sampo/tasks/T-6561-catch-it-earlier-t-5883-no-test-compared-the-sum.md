---
id: T-6561
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T00:05:44Z
updated: 2026-12-02T18:03:34Z
asked: derived
done_in: T-6708
---
# Catch it earlier (T-5883): no test compared the summary's landed count with its Train…
## Raw request
> T-5883 (Land summary miscounts: 'Land: 74 lane(s) landed in 1 train(s)' after a 7-lane train (10:14:47 land.log, after the 10:05 restart)) wasn't caught before it shipped: no test compared the summary's landed count with its Train rows after a restart carried merged lanes in; SummaryCount now does.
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
- 2026-11-26T00:05:44Z created
- 2026-11-26T01:50:36Z batched into T-6708
- 2026-12-02T18:03:34Z done in T-6708 (batch)
## Follow-ups captured
