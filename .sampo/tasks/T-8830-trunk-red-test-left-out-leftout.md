---
id: T-8830
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T13:17:11Z
updated: 2026-12-03T06:52:30Z
asked: derived
trigger: trunk-red
trigger_key: 4d57cbef715e1ce5
---
# Trunk red: test_left_out.LeftOut
## Raw request
> Trunk red: test_left_out.LeftOut
> 
> The repo-shape classes fail on trunk at 5d24e9737; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-30T13:17:11Z created
- 2026-12-03T06:52:30Z dropped: stale: test_left_out ran green on trunk 6cb83238f2 (5 tests OK, python3 plugin/tests/run.py test_left_out)
## Follow-ups captured
