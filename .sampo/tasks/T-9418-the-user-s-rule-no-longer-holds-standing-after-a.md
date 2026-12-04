---
id: T-9418
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:15Z
updated: 2026-12-03T17:32:12Z
asked: derived
---
# The user's rule no longer holds: Standing: after a power cut resume from the last proven point; local AI never a…
## Raw request
> [steer-check 3cd2566f@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing: after a power cut resume from the last proven point; local AI never a…` has the check `python3 plugin/tests/run.py test_lanes.ResumeAfterPowerCut`, and at commit f25875b55e20 it fails: exit 1: run.py: no test matches test_lanes.ResumeAfterPowerCut. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-01T11:08:15Z created
- 2026-12-03T17:32:12Z dropped: duplicate of T-8323: its batch adds test_lanes.ResumeAfterPowerCut (T-7778); absent on trunk only until T-8323 lands
## Follow-ups captured
