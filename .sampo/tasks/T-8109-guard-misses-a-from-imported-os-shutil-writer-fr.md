---
id: T-8109
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T17:25:47Z
updated: 2026-11-29T17:25:47Z
asked: derived
inferred_deps: [T-6625]
inferred_why: T-6625: named in its request
---
# Guard misses a from-imported os/shutil writer: from os import remove;…
## Raw request
> SECURITY: guard misses a from-imported os/shutil writer: from os import remove; remove('{fhome}/state/projects/x/meta') is allowed (the alias set comes only from Assign). Predates T-6625; T-4736 class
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
- 2026-11-29T17:25:47Z created
## Follow-ups captured
