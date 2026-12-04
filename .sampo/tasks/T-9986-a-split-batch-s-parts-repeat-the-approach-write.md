---
id: T-9986
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T09:20:45Z
updated: 2026-12-02T09:20:45Z
asked: derived
inferred_deps: [T-9975]
inferred_why: T-9975: named in its request
---
# A split batch's parts repeat the approach 'write the failing tests for all N members',…
## Raw request
> FIX: a split batch's parts repeat the approach 'write the failing tests for all N members', so planners add every member's criteria to each part: part 1 of T-9975 (9484 chars) and T-9978 (11032) went over the 8000 cap again and duplicated part 2's members. Each part's repeated approach should name only its own members.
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
- 2026-12-02T09:20:45Z created
## Follow-ups captured
