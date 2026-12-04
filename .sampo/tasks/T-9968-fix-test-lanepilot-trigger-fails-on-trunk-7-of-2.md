---
id: T-9968
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T08:36:59Z
updated: 2026-12-03T17:51:33Z
asked: derived
inferred_deps: [T-5008]
inferred_why: T-5008: named in its request
---
# FIX: test_lanepilot_trigger fails on trunk (7 of 25 tests: 'unreadable' != 'queued',…
## Raw request
> FIX: test_lanepilot_trigger fails on trunk (7 of 25 tests: 'unreadable' != 'queued', 'absent', 'exception'); it fails with T-5008's change reverted too, so it is not from T-5008
> (a follow-up captured on T-5008)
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
- 2026-12-02T08:36:59Z created
- 2026-12-03T17:51:33Z dropped: stale: python3 -m unittest test_lanepilot_trigger on trunk now runs 133 tests, OK (the 7-of-25 failures are gone)
## Follow-ups captured
