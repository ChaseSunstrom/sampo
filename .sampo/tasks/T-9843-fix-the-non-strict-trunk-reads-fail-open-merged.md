---
id: T-9843
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T01:56:20Z
updated: 2026-12-02T01:56:20Z
asked: derived
---
# FIX: the non-strict trunk reads fail open: _merged_among's git log -2000 window…
## Raw request
> FIX: the non-strict trunk reads fail open: _merged_among's git log -2000 window (lanes.py _merged_in_head, hand-close deps; big.py:1077) reads a git timeout as nothing merged, so a merged task can be queued again. The strict read is fixed in T-9304 (it raises instead).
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
- 2026-12-02T01:56:20Z created
## Follow-ups captured
