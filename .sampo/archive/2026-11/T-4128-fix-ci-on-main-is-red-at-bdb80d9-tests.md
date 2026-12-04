---
id: T-4128
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-10T14:47:58Z
updated: 2026-11-11T04:49:47Z
trigger: ci-red
trigger_key: 09aeed4b8bce88fb
---
# FIX: CI on main is red at bdb80d9 (tests)
## Raw request
> FIX: CI on main is red at bdb80d9 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/bdb80d92df813e73d421a6530106f91beda9cfa8
> CI-red: bdb80d92df813e73d421a6530106f91beda9cfa8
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
- 2026-11-10T14:47:58Z created
- 2026-11-11T04:49:47Z dropped: main's next CI run (d2d3566) is green; the red was a timing flake, captured separately
## Follow-ups captured
