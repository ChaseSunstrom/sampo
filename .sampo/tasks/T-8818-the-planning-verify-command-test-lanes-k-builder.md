---
id: T-8818
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T12:24:11Z
updated: 2026-12-03T17:36:14Z
asked: derived
inferred_deps: [T-8561]
inferred_why: T-8561: named in its request
---
# The planning verify command 'test_lanes -k BuilderChecklist' matches no test (class…
## Raw request
> FIX: the planning verify command 'test_lanes -k BuilderChecklist' matches no test (class removed; last seen T-8561 de6df1c7c9); repoint or drop it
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
- 2026-11-30T12:24:11Z created
- 2026-12-03T17:36:14Z dropped: done on trunk: test_lanes -k BuilderChecklist matches 4 tests and passes (plugin/tests/test_lanes.py:3206 and :14164 both define BuilderChecklist); the verify command is valid again
## Follow-ups captured
