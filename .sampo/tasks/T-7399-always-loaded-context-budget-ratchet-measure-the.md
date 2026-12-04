---
id: T-7399
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T16:36:30Z
updated: 2026-11-29T23:25:20Z
asked: derived
batched_in: T-8291
---
# Always-loaded context budget ratchet: measure the bytes every session loads before its…
## Raw request
> PERF: always-loaded context budget ratchet: measure the bytes every session loads before its first prompt (CLAUDE.md files, rules, MEMORY.md index, SessionStart additionalContext) and fail the gate when it grows past the recorded baseline; today about 18 KB plus SessionStart, MEMORY.md index alone 11 KB (idea from LifeOS)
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
- 2026-11-27T16:36:30Z created
- 2026-11-29T23:25:20Z batched into T-8291
## Follow-ups captured
