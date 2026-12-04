---
id: T-6085
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T01:59:39Z
updated: 2026-11-26T01:50:32Z
asked: derived
batched_in: T-6699
---
# PERF: after T-6064 every Read past a session's first goes from sampo-fast to the Python…
## Raw request
> PERF: after T-6064 every Read past a session's first goes from sampo-fast to the Python hook (~15-30 ms each) while the read store exists; mirror the dedupe check in sampo-fast (parse the store natively) so repeat-read notes stay native, measured with the hook bench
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
- 2026-11-23T01:59:39Z created
- 2026-11-26T01:50:32Z batched into T-6699
## Follow-ups captured
