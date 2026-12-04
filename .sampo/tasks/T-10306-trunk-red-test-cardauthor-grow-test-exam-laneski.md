---
id: T-10306
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T04:55:20Z
updated: 2026-12-03T08:20:04Z
asked: derived
trigger: trunk-red
trigger_key: cf5cbd48f128f62f
---
# Trunk red: test_cardauthor.Grow, test_exam.LanesKind
## Raw request
> Trunk red: test_cardauthor.Grow, test_exam.LanesKind
> 
> The repo-shape classes fail on trunk at 6cb83238f; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-03T04:55:20Z created
- 2026-12-03T08:20:04Z dropped: duplicate of T-10307: same trunk sha 6cb83238f, its classes (cardauthor.Grow, exam.LanesKind, both red on trunk now) are a subset of T-10307's
## Follow-ups captured
