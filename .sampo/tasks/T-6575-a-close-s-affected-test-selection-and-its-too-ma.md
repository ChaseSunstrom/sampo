---
id: T-6575
type: PERFORMANCE
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-26T01:02:03Z
updated: 2026-11-26T01:50:34Z
asked: derived
batched_in: T-6703
---
# A close's affected-test selection and its 'too many to run' refusal use the file import…
## Raw request
> PERFORMANCE: a close's affected-test selection and its 'too many to run' refusal use the file import graph (lanes.py/cli.py edits select 60-83% of 614 test files, 4-6k recorded s) while run.py's cache already knows which classes ran each function (T-3603). Select and size the affected set from the function-level run cache, so a body-only change picks only the classes that ran the changed functions; the train gate (106 min for 7 lanes) uses the same selection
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
- 2026-11-26T01:02:03Z created
- 2026-11-26T01:50:34Z batched into T-6703
## Follow-ups captured
