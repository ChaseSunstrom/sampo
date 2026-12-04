---
id: T-7437
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T18:53:04Z
updated: 2026-11-27T18:53:04Z
asked: derived
---
# Sampo cpu cap covers only the lead's own scope: the runner's builders (sampo-run-*), the…
## Raw request
> sampo cpu cap covers only the lead's own scope: the runner's builders (sampo-run-*), the live page and other Sampo units escape it. Make one cap cover all of a project's Sampo work together (affinity to half the physical cores with their SMT siblings, or a shared slice), re-applied as units restart; ~/.cache/claude-ops/scripts/cpu_half.py is the working prototype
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
- 2026-11-27T18:53:04Z created
## Follow-ups captured
