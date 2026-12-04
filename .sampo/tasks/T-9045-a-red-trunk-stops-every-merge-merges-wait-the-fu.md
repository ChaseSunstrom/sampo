---
id: T-9045
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T20:01:15Z
updated: 2026-11-30T21:00:01Z
asked: derived
done_in: T-9049
---
# A red trunk stops every merge ('merges wait: the full suite is red on a landed merge:…
## Raw request
> PERF: a red trunk stops every merge ('merges wait: the full suite is red on a landed merge: T-3923') but nothing files or launches the fix: T-8892 sat captured 4 h while all landing stopped. The stop should start a builder on the red classes at once, and name the commit that turned each red, not a merge 3,188 commits old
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
- 2026-11-30T20:01:15Z created
- 2026-11-30T20:03:29Z batched into T-9049
- 2026-11-30T21:00:01Z done in T-9049 (batch)
## Follow-ups captured
