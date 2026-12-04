---
id: T-4555
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T08:34:58Z
updated: 2026-11-26T01:50:14Z
batched_in: T-6667
---
# PERF: a test run's deadline counts the time it waits for a CPU slot, so a run ends 'at…
## Raw request
> PERF: a test run's deadline counts the time it waits for a CPU slot, so a run ends 'at its deadline' with classes never started (2026-11-12: exit 124 after 527 s waiting, zero tests run; a hold check with two classes not run after 52 min). T-4536 bounded small runs' waits only; for large runs start the deadline when the first slot is granted, with a separate cap on the wait that the caller's timeout knows about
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
- 2026-11-13T08:34:58Z created
- 2026-11-26T01:50:14Z batched into T-6667
## Follow-ups captured
