---
id: T-6557
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T23:57:55Z
updated: 2026-11-26T01:49:47Z
asked: derived
group: linked-test selection too broad or empty
batched_in: T-6628
---
# The linked-test selection names a test class with no tests of its own (test_ship_waits_for_ship::ShipFixture), so run.py says no test matches and a close whose linked set includes it is refused
## Raw request
> The linked-test selection names a test class with no tests of its own (test_ship_waits_for_ship::ShipFixture), so run.py says no test matches and a close whose linked set includes it is refused
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the linked set never names a class without test methods — verify with `python3 plugin/tests/run.py test_close_affected`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red test then skip methodless base classes in the selection  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T23:57:55Z created
- 2026-11-26T01:49:47Z batched into T-6628
## Follow-ups captured
