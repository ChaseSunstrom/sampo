---
id: T-9607
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T17:35:52Z
updated: 2026-12-03T17:40:22Z
asked: derived
inferred_deps: [T-9594]
inferred_why: T-9594: named in its request
---
# FIX: test_postmerge PmShapeFirst fails on the base commit f2316e74e7 too (4 of 13:…
## Raw request
> FIX: test_postmerge PmShapeFirst fails on the base commit f2316e74e7 too (4 of 13: timed-out alone rerun tests expect a full-suite fallthrough; found while closing T-9594)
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
- 2026-12-01T17:35:52Z created
- 2026-12-03T17:40:22Z dropped: duplicate of T-9603: same PmShapeFirst 4-test red on trunk (still red: run.py test_postmerge -k PmShapeFirst fails 4); T-9603 and T-10007 carry it
## Follow-ups captured
