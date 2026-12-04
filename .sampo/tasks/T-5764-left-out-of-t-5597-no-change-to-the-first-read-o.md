---
id: T-5764
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T08:16:33Z
updated: 2026-11-26T01:51:36Z
carried_from: T-5597
carried_line: no change to the first-read outline text, allow_large or the range reads. the 330 whole-file reads over 8 kb and the builder compactions they cause (~1.4m a day) are the motive and the figure to re-measure, not a number a test asserts.
batched_in: T-6820
---
# Left out of T-5597: No change to the first-read outline text, allow_large or the range…
## Raw request
> Left out of T-5597 (Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…): No change to the first-read outline text, allow_large or the range reads. The 330 whole-file Reads over 8 KB and the builder compactions they cause (~1.4M a day) are the motive and the figure to re-measure, not a number a test asserts.
> 
> The request asked for this: "cuts builder compactions (~1.4M a day)"
> The plan put it under Non-goals, so T-5597 closed without it. Build it, or drop it on purpose.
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
- 2026-11-22T08:16:33Z created
- 2026-11-26T01:51:36Z batched into T-6820
## Follow-ups captured
