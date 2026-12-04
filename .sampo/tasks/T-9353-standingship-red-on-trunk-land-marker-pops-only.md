---
id: T-9353
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T09:10:33Z
updated: 2026-12-03T17:59:53Z
asked: derived
---
# StandingShip red on trunk: _land_marker pops only the FOREMAN_ name (mirror_env folds…
## Raw request
> StandingShip red on trunk: _land_marker pops only the FOREMAN_ name (mirror_env folds SAMPO_ at import, 80eb6c0909/de82a0960e), but test_the_marker_is_taken_in_both_spellings asserts both spellings are gone from the env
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
- 2026-12-01T09:10:33Z created
- 2026-12-03T17:59:53Z dropped: done on trunk: release.py:82 _land_marker pops every name in c.LAND_SHIP_ENV_NAMES (T-9318); test_train.StandingShip.test_the_marker_is_taken_in_both_spellings_and_never_reaches_a_task_grants_ship_in_line green alone
## Follow-ups captured
