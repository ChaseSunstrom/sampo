---
id: T-3939
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T16:41:50Z
updated: 2026-11-26T01:50:34Z
batched_in: T-6703
---
# The affected check of a hub-file change can't finish under load: lanes.py selects 269…
## Raw request
> The affected check of a hub-file change can't finish under load: lanes.py selects 269 test modules (T-3280's builder: exit 124, 1349 classes reported failed), cli.py/core.py similar; a builder's affected check should run the classes that reach the changed functions (the T-3593 coverage map at function level, or the direct test file plus callers' tests) and leave the full set to the train gate, which already runs it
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
- 2026-11-08T16:41:50Z created
- 2026-11-26T01:50:34Z batched into T-6703
## Follow-ups captured
