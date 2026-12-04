---
id: T-4578
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T17:24:52Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6743
---
# FIX: a repo-shape red from a module outside the four held classes (test_rename_scan,…
## Raw request
> FIX: a repo-shape red from a module outside the four held classes (test_rename_scan, test_fast_equiv, other test_docs classes) can be cleared by a later clean hold run that never ran that module, and the other shape modules are skipped when the check child restarts (reviewer of T-4563, train.py; as on the trunk before); also the shape stage and long check test the lane's working tree, not the tip commit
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
- 2026-11-13T17:24:52Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
