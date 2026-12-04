---
id: T-9808
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:47:32Z
updated: 2026-12-02T00:47:32Z
asked: derived
inferred_deps: [T-6625]
inferred_why: T-6625: named in its request
---
# FIX: Guard: a python run in the same command as a write of a .py into the run folder…
## Raw request
> FIX: Guard: a python run in the same command as a write of a .py into the run folder imports it unjudged (printf 'x=1' > scratch.py && python3 -c 'import scratch'); the folder is listed once at guard time (T-6625 audit, adversary, plausible; not run)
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
- 2026-12-02T00:47:32Z created
## Follow-ups captured
