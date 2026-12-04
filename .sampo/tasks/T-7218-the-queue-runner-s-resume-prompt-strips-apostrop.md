---
id: T-7218
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T07:19:48Z
updated: 2026-11-30T04:00:11Z
asked: derived
done_in: T-8329
---
# The queue runner's resume prompt strips apostrophes from the park reason (regex in…
## Raw request
> FIX: the queue runner's resume prompt strips apostrophes from the park reason (regex in serve._prompt), so test_serve DeadEndResume fails on d234b9fbc and on T-7148; decide whether ' is safe in an argv prompt, then keep the text or update the test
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
- 2026-11-27T07:19:48Z created
- 2026-11-29T23:26:05Z batched into T-8329
- 2026-11-30T04:00:11Z done in T-8329 (batch)
## Follow-ups captured
