---
id: T-7585
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T05:22:29Z
updated: 2026-11-29T23:27:13Z
asked: derived
batched_in: T-8385
---
# test_hooks LockBusy flakes: the test writes time.time()-75 with :.1f, so a rounded-down…
## Raw request
> FIX: test_hooks LockBusy flakes: the test writes time.time()-75 with :.1f, so a rounded-down stamp reads 74.96 and fails held>=75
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
- 2026-11-28T05:22:29Z created
- 2026-11-29T23:27:13Z batched into T-8385
## Follow-ups captured
