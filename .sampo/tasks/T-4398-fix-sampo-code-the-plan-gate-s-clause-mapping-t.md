---
id: T-4398
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T21:36:32Z
updated: 2026-11-26T01:50:56Z
batched_in: T-6746
---
# FIX: sampo code: the plan gate's clause mapping (T-4363) is lost when the plan is…
## Raw request
> FIX: sampo code: the plan gate's clause mapping (T-4363) is lost when the plan is re-planned: exam s8-051 goal-c-0b1e05 mapped 'Get these helpers to a finished state I could release' to criterion 1 and wrote a criterion for 'decide what that takes', then a re-plan (a verify that already passed) made fresh criteria and sampo focus refused both clauses again, ending the run; the mapping is redone for each plan the gate is shown (bounded per plan, not per run), and T-4386's not-proven start names only the clauses no criterion of the final plan covers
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
- 2026-11-11T21:36:32Z created
- 2026-11-26T01:50:56Z batched into T-6746
## Follow-ups captured
