---
id: T-9989
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/serve.py]
depends_on: []
source: discovered
created: 2026-12-02T09:43:09Z
updated: 2026-12-02T09:43:09Z
asked: derived
inferred_deps: [T-9350]
inferred_why: T-9350: named in its request
---
# FIX: the serial-path skip message in serve.py (the 'waits on … (open); skipped' line)…
## Raw request
> FIX: the serial-path skip message in serve.py (the 'waits on … (open); skipped' line) names _open_dep, which ignores the stack cover T-9350 added to _gate_deps; name the dep _gate_deps holds instead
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
- 2026-12-02T09:43:09Z created
## Follow-ups captured
