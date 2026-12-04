---
id: T-8054
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T15:05:01Z
updated: 2026-11-29T15:05:01Z
asked: derived
inferred_deps: [T-5860]
inferred_why: T-5860: named in its request
---
# A headless claude's descendant that is orphaned and calls setsid leaves the ancestry…
## Raw request
> SECURITY: a headless claude's descendant that is orphaned and calls setsid leaves the ancestry walk and escapes confinement unless it unsets the env marker; match the run's process group or the killsafe registry (review of T-5860)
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
- 2026-11-29T15:05:01Z created
## Follow-ups captured
