---
id: T-4421
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T00:12:51Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6743
---
# FIX: a task focused after its lane's commit records base_tree at the tip, so sampo check…
## Raw request
> FIX: a task focused after its lane's commit records base_tree at the tip, so sampo check --affected finds no changed file and runs only the four held classes (T-4416: two 'green' hand checks in 59 s and 15 s that tested nothing of the change); the check should say 'no changed file since the base' instead of passing, and accept should refuse a clean run whose selection is only the held classes when the lane's diff against the trunk is not empty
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
- 2026-11-12T00:12:51Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
