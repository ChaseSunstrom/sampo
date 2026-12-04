---
id: T-8554
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T03:53:22Z
updated: 2026-12-03T17:54:17Z
asked: derived
---
# The queue runner's planning pass skips dep-blocked heads, remembers a failed plan…
## Raw request
> the queue runner's planning pass skips dep-blocked heads, remembers a failed plan attempt with a TTL so a run does not re-call Haiku for it, and lists tracked files with git ls-files -z so non-ASCII paths are read whole (rest of T-6880)
> (a follow-up captured on T-8329)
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
- 2026-11-30T03:53:22Z created
- 2026-12-03T17:54:17Z dropped: done on trunk: serve.py:1546 lists tracked files with git ls-files -z, :1549 _plan_failed_recently remembers a failed plan for PLAN_RETRY, :1843-1862 _plan_group skips tasks with open deps
## Follow-ups captured
