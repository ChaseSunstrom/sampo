---
id: T-7219
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T07:20:02Z
updated: 2026-11-29T23:27:02Z
asked: derived
batched_in: T-8376
---
# The queue runner's resume prompt strips apostrophes from the park reason (regex in…
## Raw request
> the queue runner's resume prompt strips apostrophes from the park reason (regex in serve._prompt), so test_serve DeadEndResume fails on d234b9fbc and on T-7148; decide whether ' is safe in an argv prompt, then keep the text or update the test
> (a follow-up captured on T-7148)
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
- 2026-11-27T07:20:02Z created
- 2026-11-29T23:27:02Z batched into T-8376
## Follow-ups captured
