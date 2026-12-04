---
id: T-8872
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T15:30:48Z
updated: 2026-12-03T18:01:01Z
asked: derived
trigger: trunk-red
trigger_key: b48c6492e574ee0f
---
# Trunk red: test_left_out.LeftOut, test_serve.Run
## Raw request
> Trunk red: test_left_out.LeftOut, test_serve.Run
> 
> The repo-shape classes fail on trunk at 3883a1140; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-30T15:30:48Z created
- 2026-12-03T18:01:01Z dropped: stale: test_left_out and test_serve.Run green on trunk edfdf46c83 (run.py OK)
## Follow-ups captured
