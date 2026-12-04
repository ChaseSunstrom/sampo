---
id: T-9981
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/lane_overlap.py, plugin/tests/test_lane_overlap.py]
depends_on: []
source: discovered
created: 2026-12-02T08:58:17Z
updated: 2026-12-03T17:31:35Z
asked: derived
---
# FIX: lane_overlap.facts() misses a renamed file: git's rename detection lists only the…
## Raw request
> FIX: lane_overlap.facts() misses a renamed file: git's rename detection lists only the new name, so a brief scoped to the old name is not held by a lane that renamed it (DIFF lacks --no-renames; pre-existing for fm lane list too)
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
- 2026-12-02T08:58:17Z created
- 2026-12-03T17:31:35Z dropped: done on trunk: lane_overlap.py:23 DIFF carries --no-renames and :73 name list uses --no-renames, so a renamed file lists both names
## Follow-ups captured
