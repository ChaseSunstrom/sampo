---
id: T-9714
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:17:14Z
updated: 2026-12-03T18:03:20Z
asked: derived
---
# Trunk red: T-8849 andon tests expect an accepted close with an open ANDON.md, but…
## Raw request
> trunk red: T-8849 andon tests expect an accepted close with an open ANDON.md, but T-9061's close gate (train.py andon gap) refuses it
> (a follow-up captured on T-5955)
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
- 2026-12-01T22:17:14Z created
- 2026-12-03T18:03:20Z dropped: stale: test_lanepilot_fix (the T-8849 andon tests) runs OK alone on trunk; the close gate andon gap (train.py:8012) and the tests agree
## Follow-ups captured
