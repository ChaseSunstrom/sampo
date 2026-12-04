---
id: T-8630
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:01:23Z
updated: 2026-11-30T06:01:23Z
asked: derived
inferred_deps: [T-8339]
inferred_why: T-8339: named in its request
---
# The gate cargo folder's size cache is keyed on the folder's mtime: a folder whose 3 s…
## Raw request
> FIX: the gate cargo folder's size cache is keyed on the folder's mtime: a folder whose 3 s dir_bytes walk times out is kept forever (kith reached 39 GB), and every run pays the walk again (T-8339 review)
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
- 2026-11-30T06:01:23Z created
## Follow-ups captured
