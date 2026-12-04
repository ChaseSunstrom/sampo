---
id: T-9663
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T20:22:09Z
updated: 2026-12-03T18:01:10Z
asked: derived
---
# Pilot: a fix round focuses the lane's task before the builder edits (T-7385 wording),…
## Raw request
> FEATURE: pilot: a fix round focuses the lane's task before the builder edits (T-7385 wording), with a light focus that does not reopen done tasks or pause others (cli.cmd_focus does both)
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
- 2026-12-01T20:22:09Z created
- 2026-12-03T18:01:10Z dropped: done on trunk: the pilot's fix session edits its lane without focus or reopening: hooks._drive_lane_brief (hooks.py:6405-6436) admits the pilot marker for a lane task in DRIVE_LANE_STATUSES (done, blocked, planned, deferred, captured); lanepilot never calls cmd_focus (T-6521/T-7309/T-7964, T-7385 done)
## Follow-ups captured
