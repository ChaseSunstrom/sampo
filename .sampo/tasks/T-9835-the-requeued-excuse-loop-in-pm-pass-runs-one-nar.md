---
id: T-9835
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T01:31:32Z
updated: 2026-12-02T01:31:32Z
asked: derived
inferred_deps: [T-9594]
inferred_why: T-9594: named in its request
---
# The requeued excuse loop in _pm_pass runs one narrowed worktree test per pending record…
## Raw request
> PERFORMANCE: the requeued excuse loop in _pm_pass runs one narrowed worktree test per pending record (_pm_excused, _pm_failed_at); a 600-record backlog costs 600 narrowed runs. Find a design that keeps the trunk-red excuse exact with fewer runs (T-9594 review)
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
- 2026-12-02T01:31:32Z created
## Follow-ups captured
