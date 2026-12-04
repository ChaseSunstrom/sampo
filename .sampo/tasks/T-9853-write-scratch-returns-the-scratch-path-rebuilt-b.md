---
id: T-9853
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T02:33:49Z
updated: 2026-12-02T02:33:49Z
asked: derived
---
# write_scratch returns the scratch path rebuilt by name after the fd write; a same-user…
## Raw request
> FIX: write_scratch returns the scratch path rebuilt by name after the fd write; a same-user swap of .fm-scratch after the write makes the path resolve outside the repo (core.py write_scratch; check the returned path against the fd's inode)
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
- 2026-12-02T02:33:49Z created
## Follow-ups captured
