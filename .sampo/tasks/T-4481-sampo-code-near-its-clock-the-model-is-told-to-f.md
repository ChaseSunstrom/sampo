---
id: T-4481
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T13:27:12Z
updated: 2026-11-26T01:49:48Z
batched_in: T-6629
---
# Sampo code near its clock: the model is told to finish and answers each remaining step…
## Raw request
> sampo code near its clock: the model is told to finish and answers each remaining step with done 'not done, time ran out'; the harness accepts each as 'step finished' with no file changed for that step, runs the keep check per step and then three fix rounds on a verify that cannot pass. It should stop at the first such step as out of time, with the steps left named (exam cascade3 file-sharing: steps 4-10 'finished' in 30 seconds)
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
- 2026-11-12T13:27:12Z created
- 2026-11-26T01:49:48Z batched into T-6629
## Follow-ups captured
