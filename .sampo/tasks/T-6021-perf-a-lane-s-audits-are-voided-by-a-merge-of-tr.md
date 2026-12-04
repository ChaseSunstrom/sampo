---
id: T-6021
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-6025]
source: discovered
created: 2026-11-22T22:53:00Z
updated: 2026-11-30T04:44:07Z
asked: derived
done_in: T-8299
---
# PERF: a lane's audits are voided by a merge of trunk into the lane (conflict…
## Raw request
> PERF: a lane's audits are voided by a merge of trunk into the lane (conflict resolution), so the lead re-types every audit to re-accept (T-6006, T-6011 today): carry the audits over when the lane's own patch is unchanged (git range-diff or patch-ids of the lane's commits vs the audited tip) and the merge only resolved conflicts; re-review only the resolved hunks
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
- 2026-11-22T22:53:00Z created
- 2026-11-22T23:48:08Z set depends_on=['T-6025']
- 2026-11-29T23:25:29Z batched into T-8299
- 2026-11-30T04:44:07Z done in T-8299 (batch)
## Follow-ups captured
