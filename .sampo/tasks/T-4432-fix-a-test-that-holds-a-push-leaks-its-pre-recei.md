---
id: T-4432
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T04:14:42Z
updated: 2026-12-03T17:30:36Z
done_in: T-4720
---
# FIX: a test that holds a push leaks its pre-receive hook: 91 '/bin/sh hooks/pre-receive'…
## Raw request
> FIX: a test that holds a push leaks its pre-receive hook: 91 '/bin/sh hooks/pre-receive' processes from deleted test temp dirs (origin.git) were still alive and spinning about 15 hours after their runs, together about a core; the test (test_land_ship's held-push fixture is the suspect) must end its hook at teardown and the runner must kill a job's leftover process group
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
- 2026-11-12T04:14:42Z created
- 2026-12-03T17:30:36Z done in T-4720
## Follow-ups captured
