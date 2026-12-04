---
id: T-10303
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T04:48:02Z
updated: 2026-12-03T08:13:03Z
asked: derived
trigger: trunk-red
trigger_key: 6d031f5816e496d2
---
# Trunk red: test_cardauthor.Grow
## Raw request
> Trunk red: test_cardauthor.Grow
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
- 2026-12-03T04:48:02Z created
- 2026-12-03T08:13:03Z dropped: duplicate of T-10307: same trunk sha 6cb83238f, its one class (test_cardauthor.Grow, red on trunk now) is a subset of T-10307's
## Follow-ups captured
