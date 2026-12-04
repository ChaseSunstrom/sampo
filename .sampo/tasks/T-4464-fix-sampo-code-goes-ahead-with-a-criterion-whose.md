---
id: T-4464
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: [T-4386]
source: discovered
created: 2026-11-12T10:54:35Z
updated: 2026-11-26T01:50:56Z
batched_in: T-6746
---
# FIX: sampo code goes ahead with a criterion whose verify already passes before any work…
## Raw request
> FIX: sampo code goes ahead with a criterion whose verify already passes before any work when the one re-plan still has it: _plan_problem's 'already passes' line is neither 'refused' nor a criterion flaw, so make_plan keeps the plan and _start_task only notes it. Seen pilot1e symptom-invoice-totals 2026-11-12: criterion 2 ('float(' not in the file and 'Decimal' in it) passed at the before-verify, criterion 1 was a text match on the test file, the run closed done with 1 of 9 hidden checks (false done; pilot1d 5 of 9). After T-4386 lands: return the already-passes line as a criterion flaw so it is set aside or re-asked like any other, and never close FIX or FEATURE work on criteria that all passed before the work. #T-4386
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
- 2026-11-12T10:54:35Z created
- 2026-11-26T01:50:56Z batched into T-6746
## Follow-ups captured
