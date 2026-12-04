---
id: T-7139
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T04:38:59Z
updated: 2026-11-29T23:26:42Z
asked: derived
inferred_deps: [T-6967]
inferred_why: T-6967: named in its request
batched_in: T-8362
---
# pilotsig._stuck dedupes on the reason alone ('cap'), so a conflict cap report hides a…
## Raw request
> pilotsig._stuck dedupes on the reason alone ('cap'), so a conflict cap report hides a later changes_asked cap report for the same brief; key the dedupe on reason+cause (found by T-6967's builder)
> (a follow-up captured on T-6967)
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
- 2026-11-27T04:38:59Z created
- 2026-11-29T23:26:42Z batched into T-8362
## Follow-ups captured
