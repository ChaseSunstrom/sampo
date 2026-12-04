---
id: T-9439
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T12:57:33Z
updated: 2026-12-01T12:57:33Z
asked: derived
inferred_deps: [T-6760]
inferred_why: T-6760: named in its request
---
# _busy_dirs() returns [] when lsof -d cwd fails: tidy's _in_use reads that as nothing…
## Raw request
> _busy_dirs() returns [] when lsof -d cwd fails: tidy's _in_use reads that as nothing busy; should be None and keep every lane (pre-existing, lanes.py _busy_dirs, found in T-6760 audit)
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
- 2026-12-01T12:57:33Z created
## Follow-ups captured
