---
id: T-9422
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:15Z
updated: 2026-12-03T17:32:24Z
asked: derived
---
# The user's rule no longer holds: Standing: genesis MUST no spend cap on building and proving; the usage-cap lift…
## Raw request
> [steer-check 675a91dc@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing: genesis MUST no spend cap on building and proving; the usage-cap lift…` has the check `python3 plugin/tests/run.py test_standing_steers.SteerRows`, and at commit f25875b55e20 it fails: exit 1: run.py: no test matches test_standing_steers.SteerRows. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-03T17:32:24Z dropped: duplicate of T-9034: steer rows with no repo check get a real check or retire (SteerRows class does not exist; T-8424 recorded these as pending T-9034)
## Follow-ups captured
