---
id: T-7788
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: [T-7964]
source: discovered
created: 2026-11-29T00:27:46Z
updated: 2026-12-02T03:09:39Z
asked: derived
done_in: T-8288
---
# The pilot fix-session gate passes only done/blocked lanes, but the pilot also reviews…
## Raw request
> FIX: the pilot fix-session gate passes only done/blocked lanes, but the pilot also reviews planned, deferred and captured lanes (finished_lanes drops only dropped), so those fix sessions are refused. Decide which statuses pass and align the gate with finished_lanes, with a test per status.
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
- 2026-11-29T00:27:46Z created
- 2026-11-29T09:04:49Z set depends_on=['T-7964']
- 2026-11-29T23:25:17Z batched into T-8288
- 2026-12-02T03:09:39Z done in T-8288 (batch)
## Follow-ups captured
