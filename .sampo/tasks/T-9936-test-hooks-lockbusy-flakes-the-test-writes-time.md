---
id: T-9936
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T06:50:59Z
updated: 2026-12-03T17:43:01Z
asked: derived
---
# test_hooks LockBusy flakes: the test writes time.time()-75 with :.1f, so held can read…
## Raw request
> test_hooks LockBusy flakes: the test writes time.time()-75 with :.1f, so held can read 74.99 and fail the >= 75 check (test_hooks.py:6985)
> (a follow-up captured on T-6845)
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
- 2026-12-02T06:50:59Z created
- 2026-12-03T17:43:01Z dropped: done on trunk: plugin/tests/test_hooks.py:8178 writes time.time()-75 with :.6f (full precision) and asserts with delta=1 at :8185
## Follow-ups captured
