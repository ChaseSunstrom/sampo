---
id: T-4878
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: [plugin/tests/test_code.py]
depends_on: []
source: discovered
created: 2026-11-17T06:55:28Z
updated: 2026-11-26T01:50:34Z
batched_in: T-6703
---
# test_code takes 7-15 min under load because most of its classes run fm code as a…
## Raw request
> test_code takes 7-15 min under load because most of its classes run fm code as a subprocess; an in-process path for the Search class (and other pure-logic classes) would cut each builder round and lane check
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
- 2026-11-17T06:55:28Z created
- 2026-11-26T01:50:34Z batched into T-6703
## Follow-ups captured
