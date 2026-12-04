---
id: T-4474
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T13:02:34Z
updated: 2026-11-26T01:49:35Z
batched_in: T-6613
---
# A recovery brief tells a builder to git merge trunk or an earlier branch, which the…
## Raw request
> A recovery brief tells a builder to git merge trunk or an earlier branch, which the builder contract forbids; the T-4295 builder raised a flag and left the merge to the main thread: the brief should say the main thread merges, or recover should do the merge before it briefs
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
- 2026-11-12T13:02:34Z created
- 2026-11-26T01:49:35Z batched into T-6613
## Follow-ups captured
