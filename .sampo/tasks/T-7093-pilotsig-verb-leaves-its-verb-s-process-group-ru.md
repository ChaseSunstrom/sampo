---
id: T-7093
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T02:43:01Z
updated: 2026-11-27T02:43:01Z
asked: derived
inferred_deps: [T-7047]
inferred_why: T-7047: named in its request
---
# pilotsig._verb leaves its verb's process group running when wait() is interrupted…
## Raw request
> FIX: pilotsig._verb leaves its verb's process group running when wait() is interrupted (Ctrl-C or any error, not only the VERB_WALL_S timeout); the same gap T-7047 closed in lanepilot._accept. Test-first: a verb whose wait raises KeyboardInterrupt kills its group.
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
- 2026-11-27T02:43:01Z created
## Follow-ups captured
