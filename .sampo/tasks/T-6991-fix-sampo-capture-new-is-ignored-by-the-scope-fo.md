---
id: T-6991
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:11:42Z
updated: 2026-12-01T04:13:35Z
asked: derived
---
# FIX: sampo capture --new is ignored by the scope fold: a discovered capture naming a…
## Raw request
> FIX: sampo capture --new is ignored by the scope fold: a discovered capture naming a file in an open task's scope is appended to that task's follow-ups even with --new (the T-5865 -z sweep and a FULL_GATE finding both landed in T-6355, an unrelated headless_run task). --new must file a task on every fold path; a fold by scope alone should also need a topic match.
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
- 2026-11-26T23:11:42Z created
## Follow-ups captured
