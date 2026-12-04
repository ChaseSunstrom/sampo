---
id: T-3913
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T12:58:02Z
updated: 2026-11-26T01:50:14Z
batched_in: T-6667
---
# A one-test run (run.py -k X) waits up to ~100 s for a machine-wide CPU slot at load 27…
## Raw request
> A one-test run (run.py -k X) waits up to ~100 s for a machine-wide CPU slot at load 27 while its own work is 1-3 s of CPU; a run of one or two tests should take a slot without queueing behind full suites (or the pool should rank short runs first)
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
- 2026-11-08T12:58:02Z created
- 2026-11-26T01:50:14Z batched into T-6667
## Follow-ups captured
