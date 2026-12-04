---
id: T-4342
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T17:23:46Z
updated: 2026-11-26T01:50:17Z
batched_in: T-6671
---
# FIX: a criterion's -k filter that is part of the test module's name selects every test…
## Raw request
> FIX: a criterion's -k filter that is part of the test module's name selects every test in it (python3 plugin/tests/run.py test_big_turn -k turn ran all 13 tests for each of T-4223's three criteria, 2026-11-11), so the criterion proves the module, not what it names. Done when sampo task ac add and the plan check warn 'the filter -k K matches the module name: it selects every test' and name a test-name filter, and run.py --last or the evidence line says how many tests a filter selected of how many.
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
- 2026-11-11T17:23:46Z created
- 2026-11-26T01:50:17Z batched into T-6671
## Follow-ups captured
