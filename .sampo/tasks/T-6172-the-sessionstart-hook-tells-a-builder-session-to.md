---
id: T-6172
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:32:42Z
updated: 2026-11-26T01:50:00Z
asked: derived
batched_in: T-6644
---
# The SessionStart hook tells a builder session to run sampo task finish, which builders never do (they return a commit; the land closes)
## Raw request
> The SessionStart hook tells a builder session to run sampo task finish, which builders never do (they return a commit; the land closes)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a builder lane session's SessionStart and Next lines name no close verb (task finish, task done), and the lead's still do — verify with `python3 plugin/tests/run.py test_hooks -k BuilderNoClose`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: BuilderNoClose red on trunk  <- CURRENT
2. [ ] hooks.py SessionStart/Next: drop close verbs when the session is a lane builder (agent_type or lane worktree)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T04:32:42Z created
- 2026-11-26T01:50:00Z batched into T-6644
## Follow-ups captured
