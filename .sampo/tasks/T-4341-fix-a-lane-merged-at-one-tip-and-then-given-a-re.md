---
id: T-4341
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T17:21:52Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6743
---
# FIX: a lane merged at one tip and then given a review-fix commit is reported by the land…
## Raw request
> FIX: a lane merged at one tip and then given a review-fix commit is reported by the land only as 'left for a hand close: its audits predate the lane tip SHA: review it again'. Nothing says the lane's newest commit is not in the build branch, so the fixes of T-4221 (e630d3818) and T-4239 (11d3c90b4) sat unmerged for hours while both read as merged (2026-11-11; found only by asking git merge-base for each lane). Done when the land, lane list and the task's next action say 'N commit(s) on the lane are not merged' whenever a merged lane's tip is ahead of the build branch, and a hand close of such a task is refused with that line.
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
- 2026-11-11T17:21:52Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
