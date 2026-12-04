---
id: T-5757
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:57Z
updated: 2026-11-29T16:37:48Z
done_in: T-6807
---
# A builder's lane lands before its review: T-5725 trained at 01:46 2026-11-22 with five…
## Raw request
> A builder's lane lands before its review: T-5725 trained at 01:46 2026-11-22 with five MEDIUM review findings not yet sent to its builder, so the review's fixes ride a second train and trunk carries the flaws between. For M/L lanes: hold the lane until it is accepted while its review is running (an fm-reviewer is live on it, or audits/ID.review.md is newer than the builder's return), else land it and mark the close 'review owed'.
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
- 2026-11-26T01:51:29Z batched into T-6807
- 2026-11-29T16:37:48Z done in T-6807 (batch)
## Follow-ups captured
