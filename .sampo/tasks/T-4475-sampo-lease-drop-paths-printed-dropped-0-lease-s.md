---
id: T-4475
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T13:02:43Z
updated: 2026-11-30T09:36:42Z
done_in: T-6725
---
# Sampo lease drop <paths> printed 'Dropped 0 lease(s)' after a builder's leases had…
## Raw request
> sampo lease drop <paths> printed 'Dropped 0 lease(s)' after a builder's leases had already cleared: say they were already gone, or check whether drop misses explicit paths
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
- 2026-11-12T13:02:43Z created
- 2026-11-12T13:31:02Z seen again by the T-4252 builder: lease drop says 0 right after lease take on the same files; check the ::* form
- 2026-11-26T01:50:45Z batched into T-6725
- 2026-11-30T09:36:42Z done in T-6725 (batch)
## Follow-ups captured
