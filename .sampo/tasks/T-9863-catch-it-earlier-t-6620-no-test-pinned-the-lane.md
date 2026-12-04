---
id: T-9863
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T02:53:06Z
updated: 2026-12-03T17:59:51Z
asked: derived
---
# Catch it earlier (T-6620): No test pinned the lane-merge lease check, the train wait or…
## Raw request
> T-6620 (Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…) wasn't caught before it shipped: No test pinned the lane-merge lease check, the train wait or the dirty-dependency case, so each defect shipped until its own red test was written.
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
- 2026-12-02T02:53:06Z created
- 2026-12-03T17:59:51Z dropped: done on trunk: T-6620 landed (f4f7f2e0d4 lane lease, train wait and dirty-dependency guards) with the red tests the capture says were missing; nothing further asked
## Follow-ups captured
