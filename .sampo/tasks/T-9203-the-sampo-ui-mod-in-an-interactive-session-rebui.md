---
id: T-9203
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T03:07:19Z
updated: 2026-12-01T03:07:19Z
asked: derived
---
# The sampo-ui mod in an interactive session rebuilds fm ui --json about every 2 s at…
## Raw request
> PERF: the sampo-ui mod in an interactive session rebuilds fm ui --json about every 2 s at about 1.2 s CPU a build (60% of a core, 139 MB, seen 21:07 under claude --continue --remote-control), so one open session costs half a core all night; T-5789 cut it but not enough: rebuild only when its inputs change (state mtimes) and serve the cached JSON otherwise; measure cores before and after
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
- 2026-12-01T03:07:19Z created
## Follow-ups captured
