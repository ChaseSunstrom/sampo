---
id: T-8784
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T10:35:37Z
updated: 2026-12-03T17:56:48Z
asked: derived
---
# Catch it earlier (T-6838): test_map_room.MapRoom would have caught it; the trunk run was…
## Raw request
> T-6838 (Batch: Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi…) wasn't caught before it shipped: test_map_room.MapRoom would have caught it; the trunk run was red before the lane reached it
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
- 2026-11-30T10:35:37Z created
- 2026-12-03T17:56:48Z dropped: done on trunk: test_map_room.MapRoom exists and is green (8 tests OK); the capture's own text says it catches the red
## Follow-ups captured
