---
id: T-9896
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T04:25:48Z
updated: 2026-12-03T17:41:03Z
asked: derived
inferred_deps: [T-8558]
inferred_why: T-8558: named in its request
---
# test_lanepilot_trigger: 9 LanePilot tests red on a clean HEAD too (not from T-8558): the…
## Raw request
> FIX: test_lanepilot_trigger: 9 LanePilot tests red on a clean HEAD too (not from T-8558): the pilot stubs and report events fail, so the module's unittest run is red. Verify: python3 -m unittest plugin.tests.test_lanepilot_trigger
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
- 2026-12-02T04:25:48Z created
- 2026-12-03T17:41:03Z dropped: stale: python3 -m unittest plugin.tests.test_lanepilot_trigger runs 133 tests OK on trunk now (run.py also OK)
## Follow-ups captured
