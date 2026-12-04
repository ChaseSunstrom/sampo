---
id: T-8780
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T10:31:32Z
updated: 2026-11-30T10:31:32Z
asked: derived
inferred_deps: [T-4349]
inferred_why: T-4349: named in its request
---
# FIX: sync_lane leaves MERGE_HEAD in the lane when an exception (not a PolicyError) fires…
## Raw request
> FIX: sync_lane leaves MERGE_HEAD in the lane when an exception (not a PolicyError) fires after merge --no-commit, e.g. in _sync_resolve's read or write; wrap the merge in try/except BaseException that aborts and re-raises (T-4349 review, edge)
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
- 2026-11-30T10:31:32Z created
## Follow-ups captured
