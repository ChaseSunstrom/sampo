---
id: T-8748
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T09:19:22Z
updated: 2026-12-03T17:46:47Z
asked: derived
---
# The user's rule no longer holds: Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…
## Raw request
> [steer-check e6ebe9ac@8241f8d35dc6] fm genesis steer (T-2350): the user's rule `Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…` has the check `python3 plugin/tests/run.py test_find`, and at commit 8241f8d35dc6 it fails: exit 1: FAILED (1 classes: test_verifying.Independent). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-30T09:19:22Z created
- 2026-12-03T17:46:47Z dropped: stale: python3 plugin/tests/run.py test_find test_verifying is OK on trunk now (142 tests, test_verifying.Independent green)
## Follow-ups captured
